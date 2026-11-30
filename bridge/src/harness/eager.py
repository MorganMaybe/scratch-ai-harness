"""Eager context: send on attempt 1 what the model would otherwise ask for.

The lazy protocol (``load_context`` / ``load_sprite``) costs a full model
round trip per load, and a model that skips the load and replaces a script
blind costs a *replace echo* round trip instead.  Measured live, a revision
spent 2-3 extra attempts that way.  The bridge already holds every AI-owned
script body and knows the pack index, so it can include both up front:

* **Sprite bodies** - every sprite with AI-owned, decompilable scripts is
  rendered in the generator's detail format, highest priority first (named in
  the request, named in the most recent history turns, the selected target),
  until :data:`EAGER_DETAIL_CHARS` is spent.  Sprites that do not fit stay in
  the lazy index, so nothing becomes unreachable.
* **Context packs** - a conservative keyword router maps the request (and the
  last remembered request, for referential follow-ups such as "add enemies to
  it") onto at most :data:`EAGER_MAX_PACKS` packs.

Everything here is deterministic and pure: no model call, no I/O beyond the
pack index the caller passes in.  ``eager_context = off`` restores the
lazy-only behaviour.
"""

from __future__ import annotations

import re
from typing import Any, Callable, Iterable

from .context import ProjectContext

#: Character budget for eagerly included sprite bodies.  The dialect renders
#: roughly 25-40 chars per block, so this covers ~300-450 blocks: a whole
#: typical project.  Larger projects keep their lowest-priority sprites lazy.
EAGER_DETAIL_CHARS = 14000

#: Packs are 4-8k chars in the dialect (pen-3d ~18k); two is the same cap the
#: lazy protocol enforces per load.
EAGER_MAX_PACKS = 2

#: Pack -> patterns.  Word-boundary regexes over the lower-cased request.  The
#: lists are deliberately narrow: a false positive costs a few thousand prompt
#: characters (cached after the first turn), a false negative only falls back
#: to the lazy protocol.
_PACK_PATTERNS: dict[str, tuple[str, ...]] = {
    "pen-3d": (
        r"3d",
        r"3-d",
        r"three[- ]dimension\w*",
        r"wire ?frames?",
        r"perspective",
        r"projection",
        r"cube",
        r"pyramid",
        r"mesh(es)?",
        r"polyhedr\w*",
        r"raycast\w*",
        r"ray ?tracing",
    ),
    "clones": (
        r"clones?",
        r"cloning",
        r"bullets?",
        r"projectiles?",
        r"lasers?",
        r"shoot\w*",
        r"particles?",
        r"spawn\w*",
        r"swarm",
        r"(rain|snow)(ing|fall)?",
        r"fireworks?",
        r"confetti",
        r"pipes?",
        r"asteroids?",
        r"enemies",
        r"crowds?",
        r"flocks?",
        r"herds?",
        r"schools? of",
        r"army",
        r"armies",
        r"waves? of",
        r"rows? of",
        r"grids? of",
        r"bricks",
        r"coins",
        r"snowflakes?",
        r"raindrops?",
        r"stars",
        r"meteors?",
        # "three crabs", "10 fish", "lots of trees": a crowd of one kind is
        # one template sprite plus clones.
        r"(?:three|four|five|six|seven|eight|nine|ten|twelve|twenty|"
        r"dozens?|hundreds?|[3-9]|[1-9]\d+)\s+(?:of\s+)?"
        r"(?!(?:steps?|seconds?|secs?|pixels?|px|degrees?|times?|percent|"
        r"points?|lives|levels?|frames?|blocks?|beats?|pages?|rooms?|"
        r"screens?|scenes?|chapters?|questions?|laps?|words?|notes?|"
        r"rounds?|%)\b)"
        r"(?:[a-z]+\s+)?[a-z]+",
        r"(?:many|several|lots of|a lot of|a bunch of|loads of|a few|some)"
        r"\s+(?:\w+\s+)?\w+s",
    ),
    "scrolling": (
        r"scroll\w*",
        r"side[- ]?scroller",
        r"parallax",
        r"camera",
        r"tile ?maps?",
        r"long level",
        r"endless runner",
        r"runner game",
    ),
    "scenes": (
        r"scenes?",
        r"screens?",
        r"title screen",
        r"menus?",
        r"main menu",
        r"start (screen|button|menu)",
        r"play button",
        r"play again",
        r"restart button",
        r"game over screen",
        r"(win|winning|victory|ending|end) screen",
        r"instructions? (screen|page)",
        r"cutscenes?",
        r"rooms",
        r"chapters?",
        r"story (pages?|book)",
        r"slides?(how)?",
        r"pages",
    ),
    "games": (
        r"games?",
        r"platformer",
        r"flappy",
        r"pong",
        r"breakout",
        r"snake",
        r"maze",
        r"dodge\w*",
        r"score",
        r"lives",
        r"health",
        r"game over",
        r"win(ning)?",
        r"lose",
        r"levels?",
        r"jump\w*",
        r"gravity",
        r"collect\w*",
        r"shooter",
        r"racing",
        r"clicker",
    ),
    # Project-type packs.  Each list names the genre and its signature
    # mechanics; generic words ("game", "score") stay with ``games``.
    "maze-topdown": (
        r"maze\w*",
        r"labyrinths?",
        r"dungeons?",
        r"top[- ]?down",
        r"overhead view",
        r"rpg",
        r"(?:4|8|four|eight)[- ]way",
        r"(?:locked )?doors? and keys?",
        r"keys? and (?:a )?(?:locked )?doors?",
    ),
    "board-puzzle": (
        r"tic[- ]?tac[- ]?toe",
        r"noughts and crosses",
        r"connect (?:four|4)",
        r"memory (?:game|match\w*|cards?)",
        r"match(?:ing)? (?:pairs|cards|game)",
        r"pairs game",
        r"concentration game",
        r"sliding (?:tile )?puzzle",
        r"15[- ]puzzle",
        r"board games?",
        r"card games?",
        r"chess",
        r"checkers",
        r"draughts",
        r"minesweeper",
        r"sudoku",
        r"puzzle game",
        r"turn[- ]based",
    ),
    "clicker-idle": (
        r"clicker",
        r"click(?:ing)? game",
        r"idle game",
        r"incremental",
        r"tycoon",
        r"upgrades?",
        r"(?:auto|passive) ?income",
        r"per second",
        r"prestige",
    ),
    "shooter-arcade": (
        r"shooter",
        r"shoot(?:ing|s)? (?:game|enemies|aliens|asteroids|monsters)",
        r"space ?invaders?",
        r"invaders",
        r"turrets?",
        r"tank (?:game|battle|shooter|war)s?",
        r"crosshairs?",
        r"aim(?:ing)?",
        r"enemy waves",
        r"waves of enemies",
        r"boss(?:es| fight)?",
        r"cooldown",
        r"hit ?points",
        r"health bars?",
    ),
    "racing": (
        r"racing",
        r"race ?(?:car|track|game|course)s?",
        r"racers?",
        r"karts?",
        r"laps?",
        r"lap tim\w*",
        r"finish line",
        r"driving",
        r"drive (?:a|the) car",
        r"steer\w*",
        r"cars?",
    ),
    "typing-reaction": (
        r"typing",
        r"type (?:the|each) (?:word|letter)s?",
        r"words per minute",
        r"wpm",
        r"reaction (?:time|test|game)",
        r"reflex\w*",
        r"whack[- ]a[- ]mole",
        r"simon(?: says)?",
        r"memory sequence",
        r"how fast can you",
    ),
    "animation": (
        r"animat\w*",
        r"cartoons?",
        r"short film",
        r"movie",
        r"music video",
        r"skit",
        r"dance (?:routine|party|off)",
        r"dancing",
        r"greeting card",
        r"birthday card",
        r"lip[- ]?sync",
        r"act(?:s)? out",
    ),
    "dialogue-story": (
        r"stor(?:y|ies)",
        r"conversations?",
        r"dialog(?:ue)?s?",
        r"talk(?:ing)? to each other",
        r"choose[- ]your[- ]own",
        r"adventure",
        r"chat ?bots?",
        r"talking (?:character|robot|cat|dog)",
        r"jokes?",
        r"knock[- ]knock",
        r"(?:ask|asks|asking) (?:for )?(?:my|the player'?s?|your) name",
    ),
    "quiz": (
        r"quiz\w*",
        r"trivia",
        r"questions?",
        r"flash ?cards?",
        r"multiple choice",
        r"times tables?",
        r"multiplication",
        r"math (?:practice|facts|game|test)",
        r"maths (?:practice|facts|game|test)",
        r"spelling",
        r"hangman",
        r"guess the (?:word|number|animal)",
    ),
    "music": (
        r"music\w*",
        r"songs?",
        r"melod(?:y|ies)",
        r"tunes?",
        r"piano",
        r"keyboard instrument",
        r"drums?",
        r"drum (?:kit|pads?|machine)",
        r"beat ?(?:maker|box|machine)",
        r"beats",
        r"sequencer",
        r"instruments?",
        r"xylophone",
        r"guitar",
        r"band",
        r"rhythm",
        r"notes",
        r"tempo",
    ),
    "paint-art": (
        r"paint\w*",
        r"drawing (?:app|program|tool|pad|game)",
        r"draw(?:ing)? with the mouse",
        r"doodl\w*",
        r"sketch\w*",
        r"etch[- ]a[- ]sketch",
        r"spirographs?",
        r"spirals?",
        r"kaleidoscopes?",
        r"symmetr\w*",
        r"mirror (?:drawing|brush|paint)",
        r"generative",
        r"fractals?",
        r"(?:pen|line|pixel) art",
        r"art",
        r"brush(?:es)?",
        r"colou?r (?:picker|palette)",
        r"palettes?",
        r"eraser",
    ),
    "simulation": (
        r"simulat\w*",
        r"physics",
        r"ecosystems?",
        r"predators?",
        r"prey",
        r"food chain",
        r"orbit\w*",
        r"planets?",
        r"solar system",
        r"pendulums?",
        r"springs?",
        r"bouncing balls?",
        r"projectiles? motion",
        r"cellular automat\w*",
        r"game of life",
        r"epidemic",
        r"infection",
        r"virus spread",
        r"population",
        r"random walk",
        r"brownian",
        r"graph(?:s|ing)?",
        r"experiment",
    ),
    "virtual-pet": (
        r"virtual pets?",
        r"tamagotchi",
        r"pet (?:game|simulator|sim)",
        r"(?:feed|take care of|look after) (?:the|my|a|your) \w+",
        r"hunger",
        r"happiness (?:meter|bar|level)",
        r"needs (?:meters?|bars?)",
    ),
    "ui-tools": (
        r"buttons?",
        r"hover\w*",
        r"drag(?:ging)?(?: and | ?& ?|-)drop",
        r"draggable",
        r"drag",
        r"sliders?",
        r"knobs?",
        r"calculators?",
        r"keypad",
        r"stopwatch",
        r"countdown",
        r"clock",
        r"alarm",
        r"counter",
        r"tally",
        r"dice",
        r"random (?:name|number) (?:picker|generator)",
        r"to[- ]?do list",
        r"(?:an? )?apps?",
        r"tool",
        r"widgets?",
    ),
    "dress-up": (
        r"dress(?:[- ]?up|ing up)",
        r"outfits?",
        r"clothes",
        r"clothing",
        r"wardrobe",
        r"fashion",
        r"make ?over",
        r"avatar (?:maker|creator|builder)",
        r"character (?:creator|maker|builder|customi[sz]\w*)",
        r"customi[sz]e (?:the|my|a|your) (?:character|avatar)",
        r"mix[- ]and[- ]match",
    ),
}

_COMPILED: dict[str, re.Pattern[str]] = {
    name: re.compile(r"\b(?:" + "|".join(patterns) + r")\b")
    for name, patterns in _PACK_PATTERNS.items()
}

#: When more than ``EAGER_MAX_PACKS`` match, the more specialised pack wins:
#: 3D and scrolling change the whole architecture; then the project-type
#: packs, most specific genre first (each one carries its own reset/score
#: rules); scenes the screen structure; ui-tools the generic widget
#: mechanics; clones the spawn pattern; and games is the broadest checklist.
_PACK_PRIORITY = (
    "pen-3d",
    "scrolling",
    "board-puzzle",
    "racing",
    "shooter-arcade",
    "maze-topdown",
    "clicker-idle",
    "typing-reaction",
    "virtual-pet",
    "dress-up",
    "quiz",
    "music",
    "dialogue-story",
    "animation",
    "paint-art",
    "simulation",
    "scenes",
    "ui-tools",
    "clones",
    "games",
)


def _pack_hits(text: str) -> dict[str, int]:
    lowered = (text or "").lower()
    hits: dict[str, int] = {}
    for name, pattern in _COMPILED.items():
        count = len(pattern.findall(lowered))
        if count:
            hits[name] = count
    return hits


def suggest_packs(
    request: str,
    available: Iterable[str],
    *,
    previous_request: str = "",
    limit: int = EAGER_MAX_PACKS,
) -> list[str]:
    """The packs a request's wording points at, most specialised first.

    ``previous_request`` is the most recent remembered user request.  It only
    contributes when the current request matched nothing itself, so a short
    follow-up ("make them faster") inherits the scene's packs while a new
    topic is routed on its own words.
    """
    names = {str(name) for name in available}
    hits = _pack_hits(request)
    if not hits and previous_request:
        hits = _pack_hits(previous_request)
    chosen = [name for name in _PACK_PRIORITY if name in hits and name in names]
    return chosen[: max(0, int(limit))]


def _mentions(text: str, name: str) -> bool:
    if not text or not name:
        return False
    return (
        re.search(r"(?<![\w-])" + re.escape(name.lower()) + r"(?![\w-])", text.lower())
        is not None
    )


def _editable(sprite: Any) -> bool:
    return any(script.owned and script.tuples for script in sprite.scripts)


def eager_sprites(
    context: ProjectContext,
    request: str,
    render: Callable[[str], str],
    *,
    recent_text: str = "",
    budget_chars: int | None = None,
) -> list[str]:
    """Sprite names whose exact bodies should ride attempt 1, in prompt order.

    ``render(name)`` returns the rendered detail for one sprite (the agent
    passes its mode-aware renderer).  Priority: sprites the request names,
    sprites the recent history names, the selected target, then the rest in
    project order.  A sprite that does not fit the remaining budget is
    skipped (a smaller, lower-priority one may still fit).
    """
    if budget_chars is None:
        budget_chars = EAGER_DETAIL_CHARS
    candidates = [
        name for name, sprite in context.sprites.items() if _editable(sprite)
    ]
    if not candidates:
        return []

    def rank(name: str) -> tuple[int, int]:
        order = candidates.index(name)
        if _mentions(request, name):
            return (0, order)
        if _mentions(recent_text, name):
            return (1, order)
        if name == context.target:
            return (2, order)
        return (3, order)

    chosen: list[str] = []
    used = 0
    for name in sorted(candidates, key=rank):
        try:
            size = len(render(name))
        except Exception:  # pragma: no cover - exotic live tuples
            continue
        if size <= 0 or used + size > budget_chars:
            continue
        chosen.append(name)
        used += size + 2
    return chosen
