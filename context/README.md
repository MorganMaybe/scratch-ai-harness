# Context packs

Optional, lazily loaded model context. The always-on guide is
`../SCRATCH_AI_CONTEXT.md`; specialized detail lives here so the core prompt
stays small.

The model requests a pack by returning:

```json
{ "load_context": ["clones"], "reason": "the user wants particle clones" }
```

instead of a change set. The bridge appends the pack to the system prompt and
asks for the change set again. Each pack extends the prompt budget by its own
size, so it does not displace the core guide. Requests for unknown names are
repaired; packs are never loaded twice in one turn.

Examples are written in the Scratch-Python dialect (`generator = dsl`); each
one has a generated JSON twin for `generator = json`, so the bridge shows the
model only the dialect it is expected to write.

| Pack | Use when |
|---|---|
| `clones.md` | any scene with three or more similar things (the default over copy-pasted sprites); spawners, particles, grids, collectibles; exact clone semantics |
| `scenes.md` | multiple screens: title/menu/play/game over, rooms, story pages; a global `scene` number and a `scene_changed` broadcast |
| `games.md` | score/HUD, game over and reset, platformer and flappy physics, prop art |
| `scrolling.md` | side-scrolling levels, camera-follow, parallax, tiled maps |
| `pen-3d.md` | 3D projection and meshes in Scratch, multiple drawer sprites, depth effects, pen/frame limits |
| `maze-topdown.md` | mazes, dungeons, top-down RPG movement: wall sprites, move-test-undo collisions, keys and doors, ghosts |
| `board-puzzle.md` | tic-tac-toe, connect four, memory/matching cards, sliding puzzles: board lists, click-to-cell, turns, win checks |
| `clicker-idle.md` | clicker / idle / tycoon economies: rising upgrade prices, income per second, readable balances |
| `shooter-arcade.md` | shooters: aiming, fire cooldowns, bullet and enemy clones with hit points, waves, the hit handshake |
| `racing.md` | top-down driving: speed and friction, pen-drawn tracks, laps and checkpoints, lap timer, waypoint rival |
| `typing-reaction.md` | typing tests, reaction time, whack-a-mole, Simon: random delays, `timer()` scoring, `ask` typing |
| `animation.md` | cartoons, skits, dances, music videos: `broadcast_and_wait` director timeline, walk cycles, fades |
| `dialogue-story.md` | conversations, choose-your-own-adventure, chatbots: dialogue lists, player's name, validated choices |
| `quiz.md` | quizzes, trivia, flash cards, math practice, multiple choice: question/answer lists, literal `ask` prompts |
| `music.md` | pianos, drum pads, songs, beat sequencers: notes/drums/tempo, songs as lists, parallel parts |
| `paint-art.md` | paint programs and generative pen art: mouse brush, palette, sizes, eraser, mirror, spirographs |
| `simulation.md` | gravity and bounces, orbits, predator/prey populations, live graphs, other science models |
| `virtual-pet.md` | tamagotchi-style pets: need meters on a clock, care buttons, moods, an ending |
| `ui-tools.md` | apps and widgets: hover/press buttons, drag and drop, sliders, calculator keypad, clocks, stopwatches |
| `dress-up.md` | dress-up and character creators: clothing slots anchored to a character, layers, random outfits |

Add a new pack by dropping `<name>.md` in this folder and adding one line to the
context-pack index near the top of `SCRATCH_AI_CONTEXT.md` (and the pack list in
`SCRATCH_AI_DSL_CONTEXT.md`). The loader discovers the file automatically;
unknown names still fail validation. To have the bridge include it eagerly, add
its keywords to `_PACK_PATTERNS` and its name to `_PACK_PRIORITY` in
`bridge/src/harness/eager.py`.

A pack with `python` examples also needs a `PackSpec` in
`tools/pack_examples.py` (the sprites, variables and lists the examples assume),
with any library paths it uses added to the media fixture in
`bridge/tests/conftest.py`. Then regenerate the JSON twins and check them:

    python tools/render_pack_json.py
    python tools/validate_packs.py
