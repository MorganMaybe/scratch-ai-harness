"""Shared helpers for the dialect context-pack examples and their JSON twins.

Every change-set example in the packs listed in :data:`PACKS` is written in
the Scratch-Python dialect; the JSON block below each example is generated
from it by ``tools/render_pack_json.py``.  This module owns the parts both the generator
and the validator need:

* the per-pack SETUP changes the examples assume (sprites, global/local
  variables and lists, in creation order);
* extraction of the python fences and the generated JSON twins;
* :func:`setup_context`, which applies the SETUP through the normal
  validate/compile simulation path so a fence can be transpiled exactly like a
  model reply.

Stdlib only: the tooling is imported by ``bridge/tests`` through
``importlib`` just like ``tools/ladder.py``.
"""

from __future__ import annotations

import importlib.util
import re
import sys
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from types import SimpleNamespace
from typing import Any, Callable

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "bridge" / "src"))

from harness.block_ir import Change, ChangeSet  # noqa: E402
from harness.changeset import compile_changeset  # noqa: E402
from harness.context import ProjectContext, SpriteContext  # noqa: E402
from harness.validator import validate_changeset  # noqa: E402

#: Comment line that separates a hand-written python example from its twin.
TWIN_MARKER = (
    "<!-- generated from the python example above by "
    "tools/render_pack_json.py; edit the python, not this -->"
)

PYTHON_FENCE_RE = re.compile(r"```python\n(.*?)```", re.S)
JSON_FENCE_RE = re.compile(r"```json\n(.*?)```", re.S)
TWIN_RE = re.compile(
    r"\n" + re.escape(TWIN_MARKER) + r"\n```json\n.*?```", re.S
)


@dataclass(frozen=True)
class PackSpec:
    """One context pack with change-set examples."""

    name: str
    #: Changes the examples assume but do not create, top-down.
    setup: tuple[dict[str, Any], ...] = ()
    #: Sprite names other examples create, added as symbols when transpiling a
    #: fence out of order (the validator still sees only ``setup`` + examples).
    ambient_sprites: tuple[str, ...] = ()


def _var(name: str, initial: Any = 0, target: str | None = None) -> dict[str, Any]:
    """A SETUP ``create_variable``: global, or sprite-local when ``target``."""
    change: dict[str, Any] = {"action": "create_variable", "name": name, "initial": initial}
    if target:
        change.update(scope="sprite", target=target)
    else:
        change["scope"] = "global"
    return change


def _list(name: str, items: list[Any] | None = None, target: str | None = None) -> dict[str, Any]:
    """A SETUP ``create_list``: global, or sprite-local when ``target``."""
    change: dict[str, Any] = {"action": "create_list", "name": name, "items": list(items or [])}
    if target:
        change.update(scope="sprite", target=target)
    else:
        change["scope"] = "global"
    return change


def _sprite(name: str, *costumes: str, **props: Any) -> dict[str, Any]:
    """A SETUP ``create_sprite`` from library costume paths."""
    change: dict[str, Any] = {
        "action": "create_sprite",
        "name": name,
        "costumes": [{"library": path} for path in costumes],
    }
    change.update(props)
    return change


def _backdrop(library: str, select: bool = True) -> dict[str, Any]:
    """A SETUP ``set_backdrop``."""
    return {"action": "set_backdrop", "library": library, "select": select}


def _costume(target: str, library: str) -> dict[str, Any]:
    """A SETUP ``add_costume`` (not selected)."""
    return {"action": "add_costume", "target": target, "library": library, "select": False}


#: The genre/project-type packs. Each SETUP only creates what that pack's
#: examples use; media paths must exist in the real library and in the test
#: fixture (``bridge/tests/conftest.py``).
_NEW_PACKS: dict[str, PackSpec] = {
    "maze-topdown": PackSpec(
        name="maze-topdown",
        setup=(
            _var("won"),
            _list("wall_x", [0, 0, -230, 230, -60]),
            _list("wall_y", [170, -170, 0, 0, 40]),
            _list("wall_dir", [90, 90, 0, 0, 0]),
            _list("wall_size", [400, 400, 300, 300, 150]),
            _sprite("Player", "Animals/mouse1.png", size=40, rotation_style="left-right"),
            _sprite("Wall", "Geometry/line.png"),
            _sprite("Door", "Geometry/line.png"),
            _sprite("Key", "GameItems/key1.png", size=60),
            _sprite("Goal", "Food/bananas1.png", size=50),
            _sprite("Ghost", "Enemies/ghost1.png", size=50),
            _var("i", 1, target="Wall"),
        ),
    ),
    "board-puzzle": PackSpec(
        name="board-puzzle",
        setup=(
            _var("turn", "X"),
            _var("winner", ""),
            _var("moves"),
            _var("first_face"),
            _var("busy"),
            _var("pairs"),
            _list("board", ["-"] * 9),
            _list("lines", ["123", "456", "789", "147", "258", "369", "159", "357"]),
            _list("deck"),
            _sprite("Mark", "Letters/Block/x.png", "Letters/Block/o.png", size=150),
            _sprite("Card", "UI/button.gif", "Letters/Block/a.png", "Letters/Block/b.png"),
            _costume("Card", "Letters/Block/c.png"),
            _costume("Card", "Letters/Block/d.png"),
            *(_var(name, target="Mark") for name in ("col", "row", "cell", "k", "trio", "a", "b", "c")),
            *(_var(name, target="Card") for name in ("face", "done", "slot", "i", "j", "tmp")),
        ),
    ),
    "clicker-idle": PackSpec(
        name="clicker-idle",
        setup=(
            _var("coins"),
            _var("per_click", 1),
            _var("per_second"),
            _var("click_cost", 10),
            _var("auto_cost", 25),
            _sprite("Cookie", "Food/fortune_cookie.gif", x=-100, size=120),
            _sprite("ClickUpgrade", "UI/button.gif", x=130, y=60),
            _sprite("AutoUpgrade", "UI/button.gif", x=130, y=-40),
        ),
    ),
    "shooter-arcade": PackSpec(
        name="shooter-arcade",
        setup=(
            _backdrop("Space/stars.gif"),
            _var("score"),
            _var("lives", 3),
            _var("wave", 1),
            _var("alive"),
            _sprite("Ship", "Players/robot1.png", y=-130, size=50),
            _sprite("Bullet", "Geometry/line.png", size=15, visible=False),
            _sprite("Enemy", "Enemies/monster1-a.png", "Enemies/monster1-b.png", size=50, visible=False),
            _var("next_shot", target="Bullet"),
            _var("hp", 1, target="Enemy"),
        ),
    ),
    "racing": PackSpec(
        name="racing",
        setup=(
            _var("laps"),
            _var("halfway"),
            _var("lap_time"),
            _var("best_lap"),
            _list("wp_x", [120, 190, 220, 190, 120, -120, -190, -220, -190, -120]),
            _list("wp_y", [100, 70, 0, -70, -100, -100, -70, 0, 70, 100]),
            _sprite("Painter", "Geometry/line.png", visible=False),
            _sprite("Finish", "Geometry/line.png", y=100, direction=0),
            _sprite("Marker", "Geometry/line.png", visible=False),
            _sprite("Car", "Transport/car1.png", x=-40, y=100, size=30),
            _sprite("Rival", "Transport/car2.png", x=-40, y=80, size=30),
            _var("speed", target="Car"),
            _var("wp", 1, target="Rival"),
        ),
    ),
    "typing-reaction": PackSpec(
        name="typing-reaction",
        setup=(
            _var("score"),
            _var("misses"),
            _var("best"),
            _var("whacks"),
            _var("playing"),
            _var("waiting"),
            _var("pos", 1),
            _var("lit"),
            _list("words", ["apple", "river", "planet", "zebra", "orange"]),
            _list("hole_x", [-150, 0, 150, -150, 0, 150]),
            _list("hole_y", [40, 40, 40, -80, -80, -80]),
            _list("seq"),
            _sprite("Typist", "Players/gobo1.gif", y=-100),
            _sprite("Light", "UI/button.gif", "UI/buttonPressed.gif", size=150),
            _sprite("Mole", "Animals/mouse1.png", size=60, visible=False),
            _sprite("Pad", "UI/button.gif", size=80, visible=False),
            _var("word", "", target="Typist"),
            *(_var(name, target="Light") for name in ("go_time", "early", "start", "reaction")),
            _var("hole", 1, target="Mole"),
            _var("pad", target="Pad"),
        ),
    ),
    "animation": PackSpec(
        name="animation",
        setup=(
            _backdrop("Performance/spotlight-stage.jpg"),
            _var("walking"),
            _sprite(
                "Boy",
                "People/boy4-walking-a.gif",
                "People/boy4-walking-b.gif",
                "People/boy4-walking-c.gif",
                x=-280,
                y=-60,
            ),
            _costume("Boy", "People/boy4-walking-d.gif"),
            _sprite(
                "Cassy",
                "People/cassy-dancing-1.gif",
                "People/cassy-dancing-2.gif",
                "People/cassy-dancing-3.gif",
                x=100,
                y=-50,
            ),
            _costume("Cassy", "People/cassy-dancing-4.gif"),
        ),
    ),
    "dialogue-story": PackSpec(
        name="dialogue-story",
        setup=(
            _backdrop("Outdoors/school1.gif"),
            _backdrop("Nature/forest.jpg", select=False),
            _backdrop("Indoors/hall.jpg", select=False),
            _var("chapter", 1),
            _var("line", 1),
            _var("player_name", ""),
            _list("who", ["Mia", "Leo", "Mia"]),
            _list(
                "said",
                [
                    "Did you hear about the old path?",
                    "The one past the school?",
                    "Let's find out where it goes!",
                ],
            ),
            _sprite("Mia", "Players/girl1-standing.gif", x=-120, y=-60, rotation_style="left-right"),
            _sprite("Leo", "People/boy2.gif", x=120, y=-60, rotation_style="left-right"),
            _var("ok", target="Mia"),
        ),
    ),
    "quiz": PackSpec(
        name="quiz",
        setup=(
            _backdrop("Indoors/chalkboard.jpg"),
            _var("score"),
            _var("q", 1),
            _var("picked"),
            _list(
                "questions",
                [
                    "What is the capital of France?",
                    "How many legs does a spider have?",
                    "What planet do we live on?",
                ],
            ),
            _list("answers", ["Paris", "8", "Earth"]),
            _list("order"),
            _list("mc_questions", ["Biggest ocean?", "Fastest land animal?", "Frozen water is..."]),
            _list("opt_a", ["Atlantic", "Cheetah", "Steam"]),
            _list("opt_b", ["Pacific", "Horse", "Rain"]),
            _list("opt_c", ["Indian", "Snail", "Ice"]),
            _list("right", [2, 1, 3]),
            _sprite("Host", "Players/womanwaving.png", x=-120, y=-40),
            _sprite("Choice", "UI/button.gif", x=140, visible=False),
            _var("n", 1),
            _var("choice", target="Choice"),
            _var("a", target="Host"),
            _var("b", target="Host"),
        ),
    ),
    "music": PackSpec(
        name="music",
        setup=(
            _var("note_i", 1),
            _var("step", 1),
            _list("scale", [60, 62, 64, 65, 67, 69, 71, 72]),
            _list("song_notes", [60, 60, 67, 67, 69, 69, 67, 0, 65, 65, 64, 64, 62, 62, 60]),
            _list(
                "song_beats",
                [0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 1, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 1],
            ),
            _list("kick", [1, 0, 0, 0, 1, 0, 0, 0]),
            _list("snare", [0, 0, 1, 0, 0, 0, 1, 0]),
            _list("hat", [1, 1, 1, 1, 1, 1, 1, 1]),
            _sprite("Key", "UI/button.gif", y=-100, size=60, visible=False),
            _sprite("Drums", "Instruments/drum1.gif", "Instruments/drum2.gif", x=150, y=80),
            _var("note", 60, target="Key"),
            _var("k", 1, target="Key"),
        ),
    ),
    "paint-art": PackSpec(
        name="paint-art",
        setup=(
            _var("brush_hue"),
            _var("brush_shade", 50),
            _var("brush_size", 6),
            _sprite("Brush", "Geometry/arrow1-a.png", size=30, visible=False),
            _sprite("Mirror", "Geometry/arrow1-a.png", size=30, visible=False),
            _sprite("Spiro", "Geometry/arrow1-a.png", size=30, visible=False),
            _var("slot", 1, target="Brush"),
            _var("h", target="Brush"),
            _var("step", 2, target="Spiro"),
        ),
    ),
    "simulation": PackSpec(
        name="simulation",
        setup=(
            _var("rabbits"),
            _var("foxes"),
            _sprite("Ball", "Sports/beachball1.png", size=30, visible=False),
            _sprite("Sun", "Sports/basketball.png", size=60),
            _sprite("Planet", "Sports/tennisball.png", x=150, size=40),
            _sprite("Rabbit", "Animals/rabbit1.png", size=30, visible=False),
            _sprite("Fox", "Animals/fox1.png", size=35, visible=False),
            _sprite("Plotter", "Geometry/arrow1-a.png", visible=False),
            _var("vx", target="Ball"),
            _var("vy", target="Ball"),
            *(_var(name, target="Planet") for name in ("vx", "vy", "dx", "dy", "d")),
            _var("energy", 100, target="Fox"),
            _var("t", -230, target="Plotter"),
        ),
    ),
    "virtual-pet": PackSpec(
        name="virtual-pet",
        setup=(
            _backdrop("Indoors/bedroom1.gif"),
            _var("full", 80),
            _var("happy", 80),
            _var("energy", 80),
            _var("asleep"),
            _var("age"),
            _sprite("Pet", "Animals/dog2-a.png", "Animals/dog2-b.png", "Animals/dog2-c.png", y=-40),
            _sprite("FeedButton", "UI/button.gif", x=-150, y=-150),
            _sprite("PlayButton", "UI/button.gif", y=-150),
            _sprite("SleepButton", "UI/button.gif", x=150, y=-150),
            _sprite("Food", "Food/bananas1.png", size=50, visible=False),
        ),
    ),
    "ui-tools": PackSpec(
        name="ui-tools",
        setup=(
            _var("clicks"),
            _var("value"),
            _var("display", ""),
            _var("stored"),
            _var("op", ""),
            _list("keys", ["7", "8", "9", "/", "4", "5", "6", "*", "1", "2", "3", "-", "C", "0", "=", "+"]),
            _sprite("Button", "UI/button.gif", "UI/buttonPressed.gif", y=120),
            _sprite("Target", "Scenery/rock.png", x=150, y=-100),
            _sprite("Piece", "Animals/butterfly2.png", x=-150, y=-100, size=60),
            _sprite("Knob", "Sports/tennisball.png", x=-100, y=-150, size=40),
            _sprite("Key", "UI/button.gif", size=50, visible=False),
            _sprite("Clock", "Geometry/arrow1-a.png", visible=False),
            _var("ox", target="Piece"),
            _var("oy", target="Piece"),
            _var("key_i", 1, target="Key"),
            _var("k", "", target="Key"),
        ),
    ),
    "dress-up": PackSpec(
        name="dress-up",
        setup=(
            _backdrop("Indoors/clothing-store.jpg"),
            _sprite("Model", "Players/girl3-standing.gif", x=-40, y=-40),
            _sprite("Hair", "Clothing/hair1.gif", "Clothing/hair2.gif", x=-40, y=30),
            _sprite(
                "Glasses",
                "Clothing/sunglassF1.png",
                "Clothing/sunglassF2.png",
                "Clothing/sunglassF3.png",
                x=170,
                y=100,
            ),
            _costume("Glasses", "Clothing/sunglassF4.png"),
            _sprite(
                "Hat",
                "Clothing/partyhat1.png",
                "Clothing/partyhat2.png",
                "Clothing/partyhat3.png",
                x=-40,
                y=55,
            ),
            _costume("Hat", "Clothing/wizardhat.png"),
            _sprite("Shuffle", "UI/button.gif", x=170, y=-140),
            _var("worn", target="Glasses"),
        ),
    ),
}


#: Only packs with change-set examples are listed; pen-3d has none.
PACKS: dict[str, PackSpec] = {
    "games": PackSpec(
        name="games",
        setup=(
            {"action": "create_variable", "name": "vy", "scope": "global", "initial": 0},
            {"action": "create_variable", "name": "score", "scope": "global", "initial": 0},
            {"action": "create_variable", "name": "game_over", "scope": "global", "initial": 0},
            {"action": "create_variable", "name": "scored", "scope": "global", "initial": 0},
            {
                "action": "create_sprite",
                "name": "Cat",
                "costumes": [{"library": "Animals/dove1-a.png"}],
            },
            {
                "action": "create_sprite",
                "name": "Ground",
                "costumes": [{"library": "Scenery/rock.png"}],
                "x": 0,
                "y": -150,
                "size": 100,
            },
            {
                "action": "create_sprite",
                "name": "Platform1",
                "costumes": [{"library": "Scenery/rock.png"}],
                "x": -80,
                "y": -30,
                "size": 120,
            },
            {
                "action": "create_sprite",
                "name": "Platform2",
                "costumes": [{"library": "Scenery/rock.png"}],
                "x": 90,
                "y": 40,
                "size": 120,
            },
            {
                "action": "create_sprite",
                "name": "Bird",
                "costumes": [
                    {"library": "Animals/dove1-a.png"},
                    {"library": "Animals/dove1-b.png"},
                ],
                "x": -120,
                "y": 0,
            },
        ),
        ambient_sprites=("Pipe",),
    ),
    "clones": PackSpec(
        name="clones",
        setup=(
            {"action": "create_variable", "name": "score", "scope": "global", "initial": 0},
            {
                "action": "create_sprite",
                "name": "Player",
                "costumes": [{"library": "Animals/bat1-a.png"}],
            },
            {
                "action": "create_sprite",
                "name": "Crab",
                "costumes": [
                    {"library": "Animals/bat1-a.png"},
                    {"library": "Animals/bat1-b.png"},
                ],
            },
            {
                "action": "create_sprite",
                "name": "Bullet",
                "costumes": [{"library": "Geometry/line.png"}],
            },
            {
                "action": "create_sprite",
                "name": "Spark",
                "costumes": [{"library": "Animals/bat1-a.png"}],
            },
            {
                "action": "create_sprite",
                "name": "Tile",
                "costumes": [{"library": "Geometry/line.png"}],
            },
            {
                "action": "create_sprite",
                "name": "Coin",
                "costumes": [{"library": "Scenery/rock.png"}],
            },
            {
                "action": "create_variable",
                "name": "speed",
                "scope": "sprite",
                "target": "Crab",
                "initial": 0,
            },
            {
                "action": "create_variable",
                "name": "is_clone",
                "scope": "sprite",
                "target": "Spark",
                "initial": 0,
            },
        ),
    ),
    "scenes": PackSpec(
        name="scenes",
        setup=(
            {"action": "create_variable", "name": "scene", "scope": "global", "initial": 1},
            {"action": "create_variable", "name": "score", "scope": "global", "initial": 0},
            {"action": "create_variable", "name": "lives", "scope": "global", "initial": 3},
            {"action": "set_backdrop", "library": "Space/stars.gif", "select": True},
            {"action": "set_backdrop", "library": "Space/moon.jpg", "select": False},
            {
                "action": "create_sprite",
                "name": "PlayButton",
                "costumes": [{"library": "Geometry/line.png"}],
            },
            {
                "action": "create_sprite",
                "name": "Message",
                "costumes": [{"library": "Animals/dove1-a.png"}],
            },
            {
                "action": "create_sprite",
                "name": "Player",
                "costumes": [{"library": "Animals/bat1-a.png"}],
            },
            {
                "action": "create_sprite",
                "name": "Rock",
                "costumes": [{"library": "Scenery/rock.png"}],
            },
        ),
    ),
    "scrolling": PackSpec(
        name="scrolling",
        setup=(
            {"action": "create_variable", "name": "cam_x", "scope": "global", "initial": 0},
            {"action": "create_variable", "name": "player_x", "scope": "global", "initial": 0},
            {"action": "create_variable", "name": "spawn_index", "scope": "global", "initial": 0},
            {"action": "create_list", "name": "map", "scope": "global", "items": [1, 0, 1, 1, 0]},
            {
                "action": "create_sprite",
                "name": "Player",
                "costumes": [{"library": "Animals/bat1-a.png"}],
            },
            {
                "action": "create_sprite",
                "name": "Tile",
                "costumes": [{"library": "Geometry/line.png"}],
            },
            {
                "action": "create_variable",
                "name": "tile_x",
                "scope": "sprite",
                "target": "Tile",
                "initial": 0,
            },
        ),
    ),
    **_NEW_PACKS,
}


def pack_spec(name: str) -> PackSpec:
    """Look up one pack spec, rejecting packs without change-set examples."""
    text = name.strip().lower()
    if text not in PACKS:
        raise KeyError(f"no change-set examples for pack {name!r}")
    return PACKS[text]


def pack_path(name: str) -> Path:
    """Filesystem path of a pack markdown file."""
    return ROOT / "context" / f"{pack_spec(name).name}.md"


def read_pack(name: str) -> str:
    """Read a pack with its newlines untouched."""
    return pack_path(name).read_text(encoding="utf-8")


def python_fences(text: str) -> list[str]:
    """Every ```python fence body in a pack, in document order."""
    return PYTHON_FENCE_RE.findall(text)


def json_fences(text: str) -> list[str]:
    """Every ```json fence body in a pack, in document order."""
    return JSON_FENCE_RE.findall(text)


def strip_twins(text: str) -> str:
    """Remove every marker-comment + JSON twin pair, leaving the python."""
    return TWIN_RE.sub("", text)


def render_example_json(python_source: str, pack_name: str) -> list[dict[str, Any]]:
    """Transpile one python fence into its JSON change objects.

    One change stays one object; a fence that (like the multi-script clone
    examples) yields several changes becomes an array.
    """
    from harness.dsl import transpile

    changeset = transpile(
        python_source,
        setup_context(pack_name),
        check_names=False,
    )
    return list(changeset.to_dict()["changes"])


@lru_cache(maxsize=1)
def _context_after_apply() -> Callable[[ProjectContext, Any], ProjectContext]:
    """The ladder tool's applied-context simulation, imported by path.

    It is the one existing helper that turns a compiled change set into the
    project snapshot the image would send back, so the packs reuse it instead
    of inventing a second apply path.
    """
    path = ROOT / "tools" / "ladder.py"
    spec = importlib.util.spec_from_file_location("pack_examples_ladder", path)
    if spec is None or spec.loader is None:
        raise ImportError(f"cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    # Dataclass introspection looks modules up by __name__ while executing.
    sys.modules[spec.name] = module
    try:
        spec.loader.exec_module(module)
    finally:
        sys.modules.pop(spec.name, None)
    return module.context_after_apply


def setup_context(name: str) -> ProjectContext:
    """Apply a pack's SETUP to ``ProjectContext.demo()`` and return it.

    The SETUP is validated and compiled exactly like a model turn, then the
    compiled changes are replayed through the ladder's applied-context helper.
    Ambient sprites that the pack's own examples create are added as symbol
    placeholders so any fence can be transpiled on its own (they carry no
    scripts, costumes or variables).
    """
    spec = pack_spec(name)
    demo = ProjectContext.demo()
    changeset = ChangeSet(
        summary=f"{spec.name} pack setup",
        changes=[Change.from_dict(item) for item in spec.setup],
        notes="",
    )
    issues = validate_changeset(changeset, demo)
    if issues:
        raise ValueError(
            f"{spec.name} SETUP failed validation: " + "; ".join(issues)
        )
    compiled = compile_changeset(changeset, demo)
    applied = _context_after_apply()(
        demo, SimpleNamespace(compiled=compiled)
    )
    for sprite_name in spec.ambient_sprites:
        applied.sprites.setdefault(sprite_name, SpriteContext(name=sprite_name))
    return applied
