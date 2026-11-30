# Turbo execution for the 1.4 harness — scope

**Status:** T0–T3 are implemented in `image/39b_turbo.st`,
`image/39c_virtual_clock.st`, `image/39d_fast_reporters.st`, the rail's
**Turbo** button and `tools/ai_control.py turbo` / `run` (§9). They have **not
been run in an image yet**: the research container has no Squeak VM, so the
code was written against the Scratch 1.4 source (`src/Scratch.changes` in
`scratchfoundation/Scratch_1.4`) and checked statically only. Run the §7 probes
and the §9 live checklist before relying on it. T4 (segment compiler) is not
started.

**Goal:** run projects much faster than stock 1.4 (TurboWarp-like), **without
changing what a project computes**. Speed is a means; accuracy of execution is the
constraint.

---

## 0. TL;DR

1. **Scratch 1.4 already has a turbo mode.** It's hidden in *Edit → Set Single
   Stepping → Turbo speed*, which sets `ScratchProcess blockHighlightMSecs: 0`.
   `ScratchStageMorph>>stepProcesses` then jumps to `stepProcessesTurbo`, which
   repeats full scheduling rounds for 100 ms before giving the World a cycle. It
   keeps the 1.4 yield points and round-robin order exactly. It's the same idea as
   Scratch 3 / TurboWarp turbo mode.
2. **The normal-mode slowness is mostly rendering, not interpreting.** In normal
   mode (`BlockHighlightMSecs = 1`), `ScratchProcess>>evaluateCommandFor:` calls
   `World displayWorldSafely` **after every command block**, so the whole Morphic
   world is redrawn per block, plus one scheduling round per World cycle.
3. **Rendering is logically decoupled from execution in 1.4.** `touching`, `touching
   color` and `color is touching` draw into offscreen Forms (`drawOn:` /
   `patchAt:withoutWatchersAnd:andNothingAbove:`), not the Display. Pen trails go
   to `penTrailsForm` after every command via `updateTrailsForm`, whatever the
   display is doing. So skipping redraws doesn't change results. Only **wall-clock
   reads** can make turbo diverge from normal mode.
4. TurboWarp's speed comes from two separate things. A **scheduler** keeps running
   rounds inside a frame until a redraw is needed or the time budget runs out. A
   **compiler** turns scripts into JS generator functions with the *same* yield
   points. We can copy both ideas. The compiler is the big, risky one; the
   scheduler changes are cheap.
5. **The best accuracy lever for 1.4 is something TurboWarp doesn't need: a virtual
   clock.** Make `wait`, `glide`, `timer`, note/drum/rest durations and say/think
   timers read a clock that advances a fixed `dt` per scheduling round. Then turbo
   is a *deterministic* emulation of 1.4 at N rounds per second, as fast as the CPU
   allows. That's also exactly what the harness wants for automated "run the
   generated project and check it" turns.

Recommended order: **T0 expose turbo → T1 fix turbo's rough edges → T2 virtual
clock + headless run command → T3 frameless reporter evaluation → (maybe) T4
segment compiler.** Every tier is gated by the differential trace test in §6.

---

## 1. How Scratch 1.4 executes a project

### 1.1 The loop

```text
World cycle (Squeak Morphic)
  └─ ScratchFrameMorph>>step            stepTime ^ 0  ("every screen update cycle")
       ├─ viewBlocksAndScripts check, Sensor processOSMenuEvents, updateToolButtons
       ├─ processWhenConditions         (disabled: `true ifTrue: [^ self]`)
       ├─ processKeyboardEvents         key hats, Enter → shoutGo, Esc
       ├─ workPane stepProcesses        ◀── the interpreter
       └─ flagButton on/off
  └─ Morphic display update (damage rects)
```

`ScratchStageMorph>>stepProcesses` (jm 12/12/2008):

```smalltalk
sensorBoard processIncomingData.
ScratchProcess blockHighlightMSecs = 0 ifTrue: [^ self stepProcessesTurbo].
inProcessStep ifTrue: [^ self].
...
self processesToRun do: [:p | p runStepFor: self].   "one round"
self removeTerminatedProcesses.
```

A **round** = every running process gets one `runStepFor:`. That runs
`evaluateFor:` until `readyToYield` is set. Processes run in `runningBlocks`
order, which is start order. A restarted hat keeps its slot (`startProcessFor:`
only `addLast:`s new top blocks).

### 1.2 Where a 1.4 process yields

| Construct | Yield behaviour (source) |
|---|---|
| `forever`, `forever if` | yield frame pushed after every iteration (`doForever`, `doForeverIf`) |
| `repeat n` | yield after every iteration (`doRepeat`) |
| `repeat until` | yield after every iteration (`doUntil:`) |
| `wait until` | yield each time the condition is false (`doWaitUntil`) |
| `broadcast and wait` | yield while any started process is running (`doBroadcastAndWait`) |
| timed commands: `wait`, `glide`, `say/think for`, `play note/drum`, `rest` | first call records `startTime` and **always yields once, even for `wait 0`**; then yields until elapsed ≥ total (`applyTimedCommand`) |
| straight-line commands, `if`, `if/else`, all reporters | **never yield** |

There are no custom blocks in 1.4, so there's no "run without screen refresh"
and no warp mode. That makes things simpler than TurboWarp: the yield set above is
complete and fixed.

### 1.3 Normal mode: why it's slow

`ScratchProcess>>evaluateCommandFor:`

```smalltalk
BlockHighlightMSecs > 1 ifTrue: [expression litUp: true].
...
self applyPrimitive.
aStageMorph ifNotNil: [
    aStageMorph updateTrailsForm.
    BlockHighlightMSecs = 1 ifTrue: [  "normal (non-turbo) mode; redraw after each cmd"
        World displayWorldSafely]].
```

So stock normal mode does a **full world display after every command block**,
and only **one round per World cycle**. A `forever { move 1; turn 1 }` sprite pays
two display passes per iteration. On top of that, the Morphic cycle steps the
whole UI, which for us includes the chat rail and the dev dispatcher.

`popStackFrame` also pushes an extra "unlight" frame per command when
`BlockHighlightMSecs > 0`, so normal mode allocates about twice the stack frames
turbo does.

`ScratchFrameMorph stepTime` is 0, so 1.4 has **no fixed frame rate**. Its normal
speed is whatever this machine's redraw cost allows, plus any Morphic
inter-cycle pause (`MinCycleLapse` exists in this image family; value and use are
**probe**). So "1.4-accurate speed" is already machine-dependent. What *can* be
held fixed is the sequence of rounds. That's the accuracy definition used below
(§5).

### 1.4 Built-in turbo

`ScratchStageMorph>>stepProcessesTurbo` (jm 6/4/2009):

```smalltalk
sliceMSecs _ 100.
startMSecs _ Time millisecondClockValue.
[[now _ Time millisecondClockValue.
  runningBlocks size > 0 and: [(now >= startMSecs) and: [(now - startMSecs) < sliceMSecs]]]
    whileTrue: [
        self processesToRun do: [:p | (proc _ p) runStepFor: self].
        self removeTerminatedProcesses]
] ifError: [proc errorFlag: true].
```

Properties:

- **Same yields, same order, whole rounds only.** The time check is between
  rounds, never inside one. Scheduling semantics match normal mode exactly.
- No per-command redraw, no unlight frames (`BlockHighlightMSecs > 0` is false).
- Pen trails still update per command (`updateTrailsForm` isn't gated).
- **Rough edges:**
  - The display and the input hats (`processKeyboardEvents`, clicks, the green
    flag) run only between slices, so you get about 10 fps on screen and up to
    100 ms of input latency.
  - It **busy-spins** for the whole slice even when every process is just waiting
    out a `wait 1`. That re-evaluates `wait until` conditions thousands of times
    for nothing.
  - `processesToRun` is rebuilt every round. That's two collection allocations
    plus a `World activeHand submorphs` check, and the
    `includesReceiver:` filter it feeds is dead code anyway (SQUEAK_NOTES #46).
  - `removeTerminatedProcesses` allocates `new: 100` every round.
  - The harness override of `runStepFor:` (`image/31_block_gaps.st`) does
    `Smalltalk at: #AIcurrentProcess put: self` per process per round, which is a
    SystemDictionary write in the hottest loop.
- The setting is a class variable, so it survives in a saved image, but
  `ScratchFrameMorph>>installNewProject:` resets it to 1, so **every project
  open or New turns turbo off**.

### 1.5 What's display-independent (why turbo is safe)

| Feature | Implementation | Depends on Display? |
|---|---|---|
| `touching sprite` | both sprites `drawOn:` 2-bit Forms over the intersection (`ScratchSpriteMorph>>touching:`, harness override in `33_clones.st`) | no |
| `touching color`, `color touching color` | sprite mask ∧ `owner patchAt:withoutWatchersAnd:andNothingAbove:` (renders stage + trails offscreen) | no |
| pen | `penUpOrDownChangeFor:` records the position; `updateTrailsForm` after each command draws into `penTrailsForm` | no |
| `stamp` | draws into `penTrailsForm` directly | no |
| `key pressed?` | `InputSensor keystate`/`keydowns` arrays | no, but they're updated by event polling (§5) |
| mouse x/y, mouse down | live `Sensor` | no, but wall-time sampled |
| `timer`, `wait`, `glide`, note/drum/rest, say-for | `Time millisecondClockValue` | **wall clock** |
| `play sound until done` | real audio `isPlaying` | **wall clock (audio device)** |
| `ask and wait` | prompter + keyboard events | user time |

---

## 2. How TurboWarp does it

All paths are in `TurboWarp/scratch-vm`.

### 2.1 Scheduler (`src/engine/sequencer.js`, inherited from Scratch 3)

```js
const WORK_TIME = 0.75 * this.runtime.currentStepTime;   // 75% of a frame
while (threads.length > 0 &&
       numActiveThreads > 0 &&
       this.timer.timeElapsed() < WORK_TIME &&
       (this.runtime.turboMode || !this.runtime.redrawRequested)) {
    // one round: step every thread once
}
```

- **A yield is not a frame.** In normal mode Scratch 3 keeps running rounds in the
  same frame until some block calls `runtime.requestRedraw()` (anything visual on
  a visible target) or 75 % of the frame budget is spent. Loops that only touch
  variables run many iterations per frame.
- **Turbo mode just ignores `redrawRequested`.** Rounds continue until the time
  budget runs out, and then one render happens, so the display stays at the frame
  rate.
- **`numActiveThreads`:** threads parked in `STATUS_YIELD_TICK` (waits) don't
  count, so a frame where everything is waiting ends at once instead of spinning.
- Rounds are atomic here too. `currentMSecs` is updated once per `stepThreads`,
  which gives Scratch-2-style time sampling.

### 2.2 Compiler (`src/compiler/`)

`irgen.js` (blocks → IR) → `iroptimizer.js` (type inference: number / string /
boolean / "always NaN-free" etc.) → `jsgen.js` (IR → JS source) → `jsexecute.js`
(runtime helpers). Each script becomes a **JS generator function**, so a Scratch
yield is a literal `yield;`:

```js
yieldNotWarp ()        { if (!this.isWarp) this.source += 'yield;\n'; }
yieldStuckOrNotWarp () { this.isWarp ? 'if (isStuck()) yield;' : 'yield;' }   // warp timer, 500 ms
```

Why it stays accurate:

- **Yield points are generated exactly where the interpreter yields.** Loops end
  in `yieldLoop()`, waits keep their tick semantics, and warp (custom blocks "run
  without screen refresh") uses the 500 ms `isStuck()` timer instead of a frame.
- **The same runtime primitives are used** for anything with side effects
  (rendering, sensing, sound). The compiler only inlines things whose semantics it
  reproduces exactly (arithmetic with Scratch's casting rules, variable access,
  control flow). It specializes by inferred type but keeps Scratch casting on the
  generic path.
- **Graceful fallback:** blocks the compiler doesn't know run through
  `compat-blocks.js` (the interpreter's block functions called from compiled
  code). A script that fails to compile runs in the plain interpreter.
- Options that *do* change behaviour (60 fps, interpolation, infinite clones,
  removed fencing, removed misc limits, warp timer) are **opt-in per project**.
  The default is "behave like Scratch".

### 2.3 What carries over to 1.4

| TurboWarp idea | 1.4 analogue | Carries over? |
|---|---|---|
| Turbo mode (ignore redraw requests, time budget) | `stepProcessesTurbo` | **already there**, needs tuning |
| Redraw-only-when-needed in normal mode | drop the per-command `displayWorldSafely` | possible, but it changes the *visible* stepping (§5.3) |
| `numActiveThreads` early frame end | "did any process do non-wait work this round?" | yes, T1 |
| Compile to generators | Squeak 2.8 has no generators/closures; need state-machine methods or green Processes | hard, T4 |
| Type-specialized arithmetic | must match 1.4's own coercion (`asNumberNoError`, `coerceArgs:`) | only after T4 |
| Warp timer | 1.4 has no warp | n/a |
| Fixed frame budget (`currentStepTime`) | 1.4 has none | replace with virtual clock (T2) |

---

## 3. Tiers

### T0 — expose the built-in turbo (hours, ~zero risk)

- Add `AIHarness turbo: aBoolean` → `ScratchProcess blockHighlightMSecs: (aBoolean ifTrue: [0] ifFalse: [1])`.
- Add a rail toggle next to Run/Stop, and `tools/ai_control.py turbo on|off|status`.
- Re-assert the harness setting after `installNewProject:` (which resets it to 1)
  and at image startup.
- Accuracy: identical round sequence (§1.4). Divergence comes only from wall-clock
  reads.

### T1 — make turbo behave like TurboWarp's (a day or two, low risk)

A harness override of `stepProcessesTurbo` (new `image/41_turbo.st`). Sketch, not
yet compiled:

```smalltalk
stepProcessesTurbo
    | start procs proc worked |
    inProcessStep ifTrue: [^ self].
    inProcessStep := true.
    start := Time millisecondClockValue.
    [[runningBlocks size > 0 and: [(Time millisecondClockValue - start) between: 0 and: AITurboSliceMSecs - 1]]
        whileTrue: [
            procs := self processesToRun.            "one copy per round, as stock"
            AITurboWorked := false.                  "set by any non-wait evaluation"
            procs do: [:p | (proc := p) runStepFor: self].
            self removeTerminatedProcesses.
            AITurboWorked ifFalse: [^ inProcessStep := false]]   "all waiting: let the World run"
    ] ifError: [proc errorFlag: true].
    inProcessStep := false
```

- `AITurboSliceMSecs` defaults to about 16 to 20 ms instead of 100. That gives
  smooth display and input with about the same throughput, because a World cycle
  without per-command redraws is cheap. Tune it with the probes.
- Idle detection: set the worked flag in `evaluateCommandFor:`/`applyPrimitive`,
  but **not** in `applyTimedCommand` while it's still waiting, `doWaitUntil` with
  a false condition, or `doBroadcastAndWait` while it's still waiting. This
  mirrors `numActiveThreads`. It's safe under the wall clock because a round where
  every process only waited changes nothing except RNG draws inside `wait until`
  conditions, and those are nondeterministic in real time anyway. (Under the
  virtual clock, T2 uses deadline skipping instead.)
- Swap `Smalltalk at: #AIcurrentProcess put:` for a class variable on
  `ScratchProcess`.
- Optionally cache `processesToRun`, rebuilding it only when `runningBlocks`
  changes. Keep the copy-per-round semantics, since processes stop themselves
  mid-round.

### T2 — virtual clock + headless runs (a few days, medium risk, the biggest accuracy win)

Add `ScratchProcess class>>clockMSecs`: it returns `Time millisecondClockValue`
in real mode, or `AIVirtualMSecs` in virtual mode. Advance `AIVirtualMSecs` by
`1000 / fps` **once per round**. Route every timing read through it:

- `applyTimedCommand` (wait, glide, say/think for, note, drum, rest, mwait)
- timer reporter / `timerReset` (`TimerStartMSecs`)
- the say/think bubble timers, if they're clocked separately (**probe**)
- `play sound until done`: wait for the sound's duration in virtual time instead
  of `isPlaying`, and mute or skip audio in headless runs
- `ask and wait`: answer from a scripted queue in headless mode

In virtual mode **turbo becomes exact**. A project run with `fps = 30` takes the
same steps as a 1.4 machine that happens to manage 30 rounds per second, however
fast the host is. Run it twice and you get the same result, if `pick random` is
seeded (`Random` seed hook, **probe**). In idle stretches the clock can jump
straight to the earliest pending deadline, which is accurate because nothing but
time can change state then.

Harness payoff, `tools/ai_control.py run`:

```text
python tools/ai_control.py run --rounds 900 --fps 30 --seed 1 \
       --keys "30:space,60:right_down,90:right_up" --mouse "..." \
       --snapshot out/run.json --png out/stage.png
```

This presses the green flag, runs N rounds in virtual time with scripted input
injected at given rounds (into `InputSensor keystate` plus a synthetic
`Scratch-KeyPressedEvent` broadcast), then returns the variables, lists, sprite
x/y/dir/costume/visibility, said text and a stage PNG (`stageShotSized:`).
That's how the bridge could *test* generated projects ("after 3 s the score is >
0", "the ball reaches the paddle") instead of trusting the code. Ten simulated
seconds take well under one real second in turbo (**probe** for real numbers).

### T3 — cheaper interpreter, same semantics (a week, medium risk)

Profile first (`MessageTally spyOn:` around a turbo slice, **probe**). Likely wins,
in order:

1. **Evaluate reporter trees recursively in one Smalltalk call.** Reporters never
   yield in 1.4 (§1.2), yet each argument and nested reporter pushes a
   `ScratchStackFrame` and goes back through the `evaluateFor:` dispatch. Add a
   reporter fast path: when a command's argument is a reporter tree, compute it
   with `ReporterBlockMorph>>aiEval` (recursive `evaluateWithArgs:` over the same
   `coerceArgs:` path). Keep the interpreter path for anything not on a
   whitelist, and when the error catcher needs block attribution.
2. **Straight-line command runs.** Consecutive non-special, non-timed commands
   could run in a tight loop inside `evaluateSequence`, without a frame per
   command. Every command still runs `updateTrailsForm` after it, so pen
   behaviour is preserved.
3. Remove per-round allocations (T1).

Any reimplementation must call the **same primitive selectors with the same
coerced arguments**. This tier changes how often the frame machinery runs, never
what a block does.

### T4 — a segment compiler (weeks, high risk; only if T3 isn't enough)

This is the TurboWarp-style compiler adapted to Squeak 2.8. There are no
generators, and blocks aren't re-entrant closures, so:

- Compile each **yield-free segment** (a run of commands, `if`/`if-else`
  nests, all reporters) into a method on a generated class
  (`AICompiledScripts>>seg123: receiver proc: p`), built from Smalltalk source
  and `compile:`d. It sends exactly the selectors the blocks send.
- Leave loops, waits, broadcast-and-wait and timed blocks to the existing
  interpreter, which calls compiled segments as leaf frames. This is the
  TurboWarp `compat-blocks` idea run backwards, and it keeps every yield point by
  construction.
- Invalidate on any block edit (the harness already tracks change sets; stock
  edits need a `BlockMorph` changed hook) and on project load. Recompile lazily.
  Fall back to interpreting while a script is being edited.
- Squeak Processes (green threads) per script with a Semaphore handoff at yields
  would allow whole-script compilation. They aren't recommended: there's a real
  context switch per yield, harder stop/error semantics, and clone counts up to
  300.

Not worth porting: type inference. 1.4's coercion rules (`asNumberNoError`, string
or number `=`, `/` and `mod` edge cases) would all have to be re-derived and
tested. The win is small next to removing frame dispatch.

### Don't (without an explicit "fast but inexact" switch)

- Removing loop-end yields, or "warp everything". It changes interleaving, so any
  two scripts sharing state race differently.
- A fixed 60 fps cadence presented as "accurate". 1.4 has no canonical frame rate;
  pick one *explicitly* via the virtual clock.
- Splitting a round across slices.

---

## 4. Normal mode without per-command redraws?

You could also make *normal* mode cheaper: one round per World cycle (exact
1.4 interleaving at "native" pace), with the display at the end of the round
instead of after each command. Logic results are unchanged (§1.5), but the
**visible** behaviour changes: stock 1.4 shows intermediate states inside a loop
iteration, like flicker from `hide … show` or a sprite jumping through two `go to`s.
Some 1.4 projects (accidentally) rely on that flicker. Keep stock normal mode as
the reference and make this a third "fast normal" setting, if it's wanted at all.

## 5. What "accurate" means here

### 5.1 Definition

A run is **accurate** if, for the same inputs presented at the same rounds and
the same virtual clock, it produces the same **round trace**: per round, the
ordered list of processes stepped, the blocks each one executed, and the project
state after the round (variables, lists, sprite state, pen-trail hash). Stock
normal mode with a real clock is the reference. Because its own pace varies by
machine, the reference is "stock normal mode under the virtual clock" (§6).

### 5.2 Remaining divergence sources

| Source | Mitigation |
|---|---|
| wall-clock reads | T2 virtual clock |
| input sampled at World cycles; keystate filled by event polling | inject input at round boundaries (headless) or keep slices short (interactive) |
| `pick random` | seedable RNG in headless mode |
| real audio duration | virtual-duration mode |
| per-command redraw-visible states | only matters to a human watching; not part of state |
| harness additions (clones, `stopOtherScripts`, …) | they run in the same interpreter; trace test covers them |

### 5.3 Interactive vs headless

- **Interactive turbo** (T0/T1, real clock) is "TurboWarp turbo mode": fast,
  scheduling-exact, but timing-dependent projects run at a different effective
  speed, which is what users expect from turbo.
- **Headless turbo** (T2, virtual clock) is exact and deterministic. Use it for
  the harness's verification runs and for the accuracy tests themselves.

## 6. Verification plan

1. **Trace recorder.** Wrap `runStepFor:` (already overridden in
   `31_block_gaps.st`) to append `(round, topBlock id, blocks executed)` and, at
   round end, a state hash. Turn it on with a flag.
2. **Corpus.** Use the shipped `Projects/` samples, `bridge/examples/` scenes, the
   ladder projects (`tools/ladder.py`) and targeted micro-projects: two scripts
   racing on a shared variable, `wait 0` in a loop, broadcast-and-wait fan-out,
   pen spirals, `touching color` collisions, clones (create, delete, 300 cap),
   `stop all`, `stop script` inside nested loops, and a script that errors
   (`errorFlag`).
3. **Diff matrix.** Use stock normal, T1 turbo, T3 and T4, all under the virtual
   clock with a fixed seed and scripted input. Traces must be **byte-identical**
   for N rounds. Any diff is a bug in the faster tier, never "close enough".
4. **Speed.** Measure rounds per second and wall time for a fixed number of
   rounds, per tier, on the same corpus.
5. Add it to CI as a Python driver over the dev control server (8767), like
   the existing `ai_control.py` tests, on the Windows runner that has the VM.

## 7. Probes to run first (dev image)

These are things the source suggests but that need confirming in *our* image.
Keep each one on a single line, per HANDOFF.

- Startup value: `ScratchProcess blockHighlightMSecs` (expect 1).
- World pacing: browse `WorldMorph>>doOneCycle` / `interCyclePause:` and check
  `MinCycleLapse`. Does it cap normal mode's World cycles?
- Rounds per second in normal mode vs `blockHighlightMSecs: 0`. Count rounds with
  a temp counter in `stepProcesses`, on a `forever { change x by 1 }` project and
  a 20-sprite pen project.
- `MessageTally spyOn: [stage stepProcessesTurbo]` on a busy project, to find the
  T3 targets.
- Whether the say/think-for bubbles and the `timer` have clock reads outside
  `applyTimedCommand` / `TimerStartMSecs`.
- Whether `ScratchThread` (a 2005 flat-array interpreter in the changes file) is
  still in the shipped image. It's historical precedent, not something to revive.

## 8. Proposed files

| File | Content |
|---|---|
| `image/41_turbo.st` | T0 toggle + T1 `stepProcessesTurbo` override, slice and idle detection, `AIcurrentProcess` as a class var |
| `image/42_virtual_clock.st` | T2 clock routing, seed hook, headless input queue |
| `image/43_fast_reporters.st` | T3 reporter fast path |
| `tools/ai_control.py` | `turbo`, `run` (headless virtual-clock run + snapshot), `trace` |
| `tools/trace_diff.py` | §6 diff matrix |
| rail | Turbo toggle (release image too) |

---

## 9. Implementation (T0–T3)

Load order: `39b` → `39c` → `39d`, after `39_ui_reload.st` and before
`40_release_image.st` (in `00_bootstrap.st` and `tools/make_release_image.ps1`).

| Tier | Where | What it does |
|---|---|---|
| T0 | `39b`, `36` (rail), `ai_control.py turbo` | `AIHarness turbo:` sets `blockHighlightMSecs` 0/1. A **Turbo on / Turbo off** button sits between Undo and Send. A wrapper on `installNewProject:` keeps turbo on across project open and New. The Edit menu's single-stepping menu still works, and the button label shows the live setting. |
| T1 | `39b` | `stepProcessesTurbo` override: 20 ms slice (`turbo slice N`). The slice ends early when every process is waiting and no timed block is due before the slice ends. When-condition hats are polled before every round in the slice. `runStepFor:`/`stopOtherScripts` keep the current process in `AITurbo` instead of a global. |
| T2 | `39c`, `ai_control.py run` | `AITurbo clockMSecs` behind every timed block, the timer and play-sound-until-done. The virtual clock adds `1000/fps` ms per round (`turbo virtual on --fps 30` interactively). `runHeadless:` does the headless run with seeded `pick random`, scripted keys, snapshots and a PNG. |
| T3 | `39d` | `aiFastValue:` computes a whole argument tree in one recursive call when it has no special forms or timed blocks. It's on only in turbo and on by default (`turbo fast off`), and hooked into `evaluateNextArgument`, `doIf`, `doIfElse`, `doRepeat`. |

All state is in one `AIHarnessTurboState` held by the global `AITurbo`. The
turbo on/off switch itself is still `ScratchProcess blockHighlightMSecs`, so the
stock menu and the harness agree.

### Commands

```text
python tools\ai_control.py turbo on | off | toggle | status
python tools\ai_control.py turbo slice 16
python tools\ai_control.py turbo fast off
python tools\ai_control.py turbo virtual on --fps 30
python tools\ai_control.py run --rounds 900 --fps 30 --seed 1 --keys "30:space,60:+right,120:-right" --every 300 --png C:\tmp\stage.png
python tools\ai_control.py run --rounds 300 --compare
```

`run --compare` saves the project to a temporary `.sb` file and reopens that
copy before each run, because the 1.4 green flag doesn't reset variables, lists
or sprites. It runs the same rounds, seed and keys twice. The first run is
stock normal mode (the reference interpreter, with per-command redraws and fast
reporters off); the second is the candidate (`--mode turbo`, fast reporters
unless `--no-fast`). It diffs every checkpoint and exits 1 on any difference.
That is the §6 diff test, applied to a whole project state instead of a
per-round trace.

### Decisions made while implementing

- **Fast reporters only in turbo.** Normal mode stays byte-for-byte stock,
  because it's the reference for `--compare` and it redraws/highlights per
  reporter.
- **Eligibility is checked before evaluating.** A tree is computed entirely by
  the fast path or entirely by the interpreter. A partial fast evaluation that
  fell back halfway would draw `pick random` twice.
- **Idle exit counts timed waits as waiting only when they aren't due inside
  the slice.** A `wait 0` or `wait 0.01` loop keeps turbo throughput, and a
  `wait 1` no longer busy-spins the CPU.
- **Headless round order mirrors `ScratchFrameMorph step`:** when hats, key
  events, then the round. The clock ticks at the start of the round in every
  mode.
- **A headless run is capped at 60 s wall time** and refreshes the dev
  server's heartbeat while it runs. A plain `run` leaves the project stopped
  in its end state; `--compare` reopens the saved copy at the end.

### Known gaps

- Mouse position and button are not scripted; `ask and wait` waits for real
  input. Runs using either are not deterministic.
- Plain `play sound` still starts audio in headless runs.
- With fast reporters, an error in a reporter outlines the owning command
  rather than the reporter.
- Switching clocks restarts the timer and ends timed blocks in flight. Switch
  while the project is stopped.
- Reloading `31_block_gaps.st` or `29_clean_image.st` after these files
  undoes their overrides of `runStepFor:`, `stopOtherScripts`, `keyPressed:`
  and `handleDevCommand:`. Reload 39b–39d afterwards.

### Live checklist (dev image)

1. `python tools\ai_control.py bootstrap` (or load 36, 39b, 39c, 39d) logs
   `39b turbo loaded`, `39c virtual clock loaded`, `39d fast reporters loaded`,
   and `turbo status` answers `turbo=off highlight=1 slice=20 fast=on ...`.
2. The rail shows **Turbo off** between Undo and Send. Click it: **Turbo on**,
   and `turbo status` agrees. File → New keeps it on.
3. Pick a project with a `forever { move 1; turn 1 }` sprite and a pen. In
   turbo it should run many times faster with smooth (not 10 fps) redraws. A
   project whose loops all `wait 1` should leave the CPU mostly idle.
4. Key hats and `key pressed?` respond with no visible lag in turbo.
5. `run --rounds 300 --compare` on: the square example, a clone spawner, a
   `broadcast and wait` fan-out, a `repeat until` with `pick random`, a
   `touching color` collision, and a `timer` hat. All should print
   `identical`, with a speedup line.
6. `run --rounds 90 --fps 30 --png ...` on a 3-second `glide` ends exactly at
   the glide target; `timer` reads `3.0` at round 90.
7. Rebuild the release image. The Turbo button works there, and there's still
   no control server.

