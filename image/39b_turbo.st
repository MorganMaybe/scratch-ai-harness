"Turbo execution, tiers T0 and T1 of TURBO_SCOPE.md.

T0 - expose the turbo mode Scratch 1.4 already has. ScratchProcess
blockHighlightMSecs = 0 makes ScratchStageMorph stepProcesses run
stepProcessesTurbo: whole scheduling rounds back to back, with no
per-command World redraw and no unlight frames. Yield points and round-robin
order are unchanged, so a project computes the same thing; only how many
rounds fit between two screen updates changes. AIHarness turbo: true/false,
the rail Turbo button and ai_control.py turbo on/off drive it. Stock
installNewProject: resets the setting to 1 on every project open or New; the
wrapper below keeps turbo on across them.

T1 - make stock turbo behave like TurboWarp turbo mode:
  * the slice is AITurbo sliceMSecs (default 20) instead of 100, so the stage
    redraws and input hats run about 50 times a second instead of 10;
  * a slice ends early when every process is only waiting (wait until,
    broadcast and wait, ask, play sound until done, or a timed block whose
    deadline is past the slice end), instead of busy-spinning;
  * when-condition hats (32_hats.st) are polled before every round, as normal
    mode does, so turbo starts them at the same round boundaries;
  * runStepFor: records the current process in AITurbo instead of a
    SystemDictionary write per process per round.

Ending a slice early never changes the sequence of rounds, only how many run
before the World gets a cycle, so it is a speed heuristic, not a semantic
change.

State lives in one AIHarnessTurboState held by the global AITurbo. Methods
compiled after the global exists bind it as a literal association, which reads
as fast as a class variable.

Load after 29 (dev commands), 31 (runStepFor:, stopOtherScripts), 32 (when
hats) and 36 (rail), and before 39c, 39d and 40. Reloading 31 or 29 after this
file undoes parts of it: reload 39b, 39c and 39d afterwards."

Object subclass: #AIHarnessTurboState
    instanceVariableNames: 'sliceMSecs virtual clockMSecs dtMSecs current fastReporters heldKeys headless rounds deadline muted'
    classVariableNames: ''
    poolDictionaries: ''
    category: 'Scratch-AI'.

(Smalltalk at: #AIHarnessTurboState) compile: 'initialize
    sliceMSecs := 20.
    virtual := false.
    clockMSecs := 0.
    dtMSecs := 100 / 3.
    current := nil.
    fastReporters := true.
    heldKeys := nil.
    headless := false.
    rounds := 0.
    deadline := nil.
    muted := false' classified: 'initialization'.

(Smalltalk at: #AIHarnessTurboState) compile: 'sliceMSecs
    ^ sliceMSecs ifNil: [20]' classified: 'accessing'.

(Smalltalk at: #AIHarnessTurboState) compile: 'sliceMSecs: aNumber
    sliceMSecs := (aNumber asNumber max: 1) min: 1000' classified: 'accessing'.

(Smalltalk at: #AIHarnessTurboState) compile: 'current
    ^ current' classified: 'accessing'.

(Smalltalk at: #AIHarnessTurboState) compile: 'current: aProcess
    current := aProcess' classified: 'accessing'.

(Smalltalk at: #AIHarnessTurboState) compile: 'fastReporters
    ^ fastReporters == true' classified: 'accessing'.

(Smalltalk at: #AIHarnessTurboState) compile: 'fastReporters: aBoolean
    fastReporters := aBoolean == true' classified: 'accessing'.

(Smalltalk at: #AIHarnessTurboState) compile: 'rounds
    ^ rounds ifNil: [0]' classified: 'accessing'.

(Smalltalk at: #AIHarnessTurboState) compile: 'resetRounds
    rounds := 0' classified: 'accessing'.

"--- clock (used by 39c; real time unless virtual) ----------------------"

(Smalltalk at: #AIHarnessTurboState) compile: 'virtual
    ^ virtual == true' classified: 'clock'.

(Smalltalk at: #AIHarnessTurboState) compile: 'virtual: aBoolean
    virtual := aBoolean == true' classified: 'clock'.

(Smalltalk at: #AIHarnessTurboState) compile: 'fps: aNumber
    "Virtual milliseconds per round. Kept exact as a Fraction; clockMSecs
    answers whole milliseconds like the real clock."
    dtMSecs := 1000 / ((aNumber asNumber max: 1) min: 1000) rounded' classified: 'clock'.

(Smalltalk at: #AIHarnessTurboState) compile: 'fps
    ^ (1000 / (dtMSecs ifNil: [100 / 3])) rounded' classified: 'clock'.

(Smalltalk at: #AIHarnessTurboState) compile: 'resetClock
    clockMSecs := 0' classified: 'clock'.

(Smalltalk at: #AIHarnessTurboState) compile: 'clockMSecs
    virtual == true ifFalse: [^ Time millisecondClockValue].
    ^ clockMSecs truncated' classified: 'clock'.

(Smalltalk at: #AIHarnessTurboState) compile: 'tick
    "Called once at the start of every scheduling round."
    rounds := (rounds ifNil: [0]) + 1.
    deadline := nil.
    virtual == true ifTrue: [clockMSecs := clockMSecs + dtMSecs]' classified: 'clock'.

(Smalltalk at: #AIHarnessTurboState) compile: 'noteDeadline: mSecs
    "A timed block yielded this round and finishes at mSecs."
    (deadline isNil or: [mSecs < deadline]) ifTrue: [deadline := mSecs]' classified: 'clock'.

(Smalltalk at: #AIHarnessTurboState) compile: 'nothingDueBefore: mSecs
    "True when no timed block that yielded this round finishes before mSecs.
    Waits with no known deadline (wait until, ask, sound) count as not due."
    deadline isNil ifTrue: [^ true].
    ^ deadline >= mSecs' classified: 'clock'.

"--- headless input (used by 39c) ----------------------------------------"

(Smalltalk at: #AIHarnessTurboState) compile: 'headless
    ^ headless == true' classified: 'headless'.

(Smalltalk at: #AIHarnessTurboState) compile: 'headless: aBoolean
    headless := aBoolean == true.
    headless ifFalse: [heldKeys := nil]' classified: 'headless'.

(Smalltalk at: #AIHarnessTurboState) compile: 'heldKeys
    ^ heldKeys' classified: 'headless'.

(Smalltalk at: #AIHarnessTurboState) compile: 'holdKey: asciiValue
    heldKeys ifNil: [heldKeys := Set new].
    heldKeys add: asciiValue' classified: 'headless'.

(Smalltalk at: #AIHarnessTurboState) compile: 'releaseKey: asciiValue
    heldKeys ifNil: [^ self].
    heldKeys remove: asciiValue ifAbsent: [nil]' classified: 'headless'.

(Smalltalk at: #AIHarnessTurboState) compile: 'releaseAllKeys
    heldKeys := nil' classified: 'headless'.

(Smalltalk at: #AIHarnessTurboState) compile: 'muted
    ^ muted == true' classified: 'headless'.

(Smalltalk at: #AIHarnessTurboState) compile: 'muted: aBoolean
    muted := aBoolean == true' classified: 'headless'.

"A fresh state object on every load, so a reshaped class never leaves nil
fields. The slice, fast-reporter and virtual-clock settings go back to their
defaults; the turbo on/off setting itself lives in ScratchProcess and is kept."
Smalltalk at: #AITurbo put: (Smalltalk at: #AIHarnessTurboState) new initialize.

(Smalltalk at: #AIHarness) logLine: '39b turbo state ok'.

"--- process: current process and wait detection -------------------------"

"Same body as 31_block_gaps.st, without the global write."
(Smalltalk at: #ScratchProcess) compile: 'runStepFor: aStageMorph
    | expr |
    AITurbo current: self.
    readyToYield := false.
    [readyToYield or: [stackFrame isNil]] whileFalse: [
        self evaluateFor: aStageMorph].
    readyToTerminate ifTrue: [
        [stackFrame isNil] whileFalse: [
            expr := stackFrame expression.
            (expr isKindOf: BlockMorph) ifTrue: [expr litUp: false].
            self popStackFrame]]' classified: 'entry points'.

(Smalltalk at: #ScratchProcess) compile: 'aiIsWaiting
    "After runStepFor: returns: true when this process yielded inside a
    wait (timed block, wait until, broadcast and wait, ask, play sound until
    done) rather than at the end of a loop iteration."
    | e sel |
    stackFrame ifNil: [^ false].
    stackFrame startTime notNil ifTrue: [^ true].
    e := stackFrame expression.
    (e isKindOf: CommandBlockMorph) ifFalse: [^ false].
    sel := e selector.
    ^ (sel == #doWaitUntil) or: [
        (sel == #doBroadcastAndWait) or: [
            (sel == #doAsk) or: [sel == #doPlaySoundAndWait]]]' classified: 'ai turbo'.

"stopOtherScripts from 31_block_gaps.st, reading the current process from
AITurbo."
(Smalltalk at: #ScriptableScratchMorph) compile: 'stopOtherScripts
    | stage current |
    stage := self ownerThatIsA: ScratchStageMorph.
    stage ifNil: [^ self].
    current := AITurbo current.
    stage aiProcesses copy do: [:p |
        (p ~~ current and: [
            p aiTopBlock notNil and: [p aiTopBlock scriptOwner == self]])
            ifTrue: [p stop]]' classified: 'ai blocks'.

Smalltalk at: #AIcurrentProcess put: nil.

(Smalltalk at: #AIHarness) logLine: '39b process hooks ok'.

"--- stage: rounds ----------------------------------------------------------"

(Smalltalk at: #ScratchStageMorph) compile: 'aiHasWhenHats
    "True if any object has a when-condition hat (32_hats.st polls those
    from ScratchFrameMorph processWhenConditions)."
    | hatClass |
    hatClass := Smalltalk at: #WhenHatBlockMorph ifAbsent: [nil].
    hatClass ifNil: [^ false].
    (self scripts detect: [:h | h isKindOf: hatClass] ifNone: [nil])
        ifNotNil: [^ true].
    self submorphsDo: [:m |
        (m isKindOf: ScriptableScratchMorph) ifTrue: [
            (m scripts detect: [:h | h isKindOf: hatClass] ifNone: [nil])
                ifNotNil: [^ true]]].
    ^ false' classified: 'ai turbo'.

"Normal mode: the stock body plus one clock tick per round (a no-op on the
real clock)."
(Smalltalk at: #ScratchStageMorph) compile: 'stepProcesses
    | proc |
    sensorBoard processIncomingData.
    ScratchProcess blockHighlightMSecs = 0 ifTrue: [^ self stepProcessesTurbo].
    inProcessStep ifTrue: [^ self].
    inProcessStep := true.
    AITurbo tick.
    ScratchFrameMorph useErrorCatcher
        ifTrue: [
            [self processesToRun do: [:p | (proc := p) runStepFor: self]]
                ifError: [:e :r | proc ifNotNil: [proc errorFlag: true]]]
        ifFalse: [
            self processesToRun do: [:p | p runStepFor: self]].
    self removeTerminatedProcesses.
    inProcessStep := false' classified: 'scratch processes/events'.

"Turbo: whole rounds until the slice is spent or everything is waiting.
ScratchFrameMorph step already ran when hats and keys for the first round;
later rounds in the slice poll when hats themselves, as normal mode would."
(Smalltalk at: #ScratchStageMorph) compile: 'stepProcessesTurbo
    | state slice start now proc frame whenHats first allWaiting |
    inProcessStep ifTrue: [^ self].
    inProcessStep := true.
    state := AITurbo.
    slice := state sliceMSecs.
    frame := self ownerThatIsA: ScratchFrameMorph.
    whenHats := frame notNil and: [[self aiHasWhenHats] ifError: [:e :r | false]].
    first := true.
    start := Time millisecondClockValue.
    proc := nil.
    [[now := Time millisecondClockValue.
      runningBlocks size > 0 and: [(now >= start) and: [(now - start) < slice]]]
        whileTrue: [
            (first not and: [whenHats]) ifTrue: [
                proc := nil.
                frame processWhenConditions].
            first := false.
            state tick.
            allWaiting := true.
            self processesToRun do: [:p |
                (proc := p) runStepFor: self.
                allWaiting ifTrue: [p aiIsWaiting ifFalse: [allWaiting := false]]].
            self removeTerminatedProcesses.
            (allWaiting and: [state virtual not and: [
                state nothingDueBefore: start + slice]])
                ifTrue: [start := now - slice]]
    ] ifError: [:e :r | proc ifNotNil: [proc errorFlag: true]].
    inProcessStep := false' classified: 'scratch processes/events'.

"One round with no slicing and no World cycle, for headless runs (39c)."
(Smalltalk at: #ScratchStageMorph) compile: 'aiHeadlessRound
    | proc |
    proc := nil.
    inProcessStep := true.
    AITurbo tick.
    [self processesToRun do: [:p | (proc := p) runStepFor: self]]
        ifError: [:e :r | proc ifNotNil: [proc errorFlag: true]].
    self removeTerminatedProcesses.
    inProcessStep := false.
    ^ runningBlocks size' classified: 'ai turbo'.

(Smalltalk at: #AIHarness) logLine: '39b stage rounds ok'.

"--- keep turbo across project open / New -----------------------------------"

((Smalltalk at: #ScratchFrameMorph) includesSelector: #baseTurboInstallNewProject:) ifFalse: [
    (Smalltalk at: #ScratchFrameMorph) methodDict
        at: #baseTurboInstallNewProject:
        put: ((Smalltalk at: #ScratchFrameMorph) methodDict at: #installNewProject:)].
(Smalltalk at: #ScratchFrameMorph) compile: 'installNewProject: newWorkpane
    "Stock installNewProject: sets blockHighlightMSecs to 1; keep turbo on."
    | wasTurbo result |
    wasTurbo := ScratchProcess blockHighlightMSecs = 0.
    result := self baseTurboInstallNewProject: newWorkpane.
    wasTurbo ifTrue: [ScratchProcess blockHighlightMSecs: 0].
    ^ result' classified: 'menu/button actions'.

"--- AIHarness API --------------------------------------------------------"

(Smalltalk at: #AIHarness) class compile: 'turboOn
    ^ ScratchProcess blockHighlightMSecs = 0' classified: 'turbo'.

(Smalltalk at: #AIHarness) class compile: 'turbo: aBoolean
    ScratchProcess blockHighlightMSecs: (aBoolean == true ifTrue: [0] ifFalse: [1]).
    self refreshTurboButton.
    self logLine: ''turbo '', (aBoolean == true ifTrue: [''on''] ifFalse: [''off'']).
    ^ self turboStatus' classified: 'turbo'.

(Smalltalk at: #AIHarness) class compile: 'toggleTurbo
    ^ self turbo: self turboOn not' classified: 'turbo'.

(Smalltalk at: #AIHarness) class compile: 'refreshTurboButton
    | pane |
    pane := Smalltalk at: #AIHarnessChat ifAbsent: [nil].
    pane ifNil: [^ self].
    [pane perform: #refreshTurboButton] ifError: [:e :r | nil].
    ^ self' classified: 'turbo'.

(Smalltalk at: #AIHarness) class compile: 'onOff: aBoolean
    ^ aBoolean == true ifTrue: [''on''] ifFalse: [''off'']' classified: 'turbo'.

(Smalltalk at: #AIHarness) class compile: 'turboStatus
    | state |
    state := AITurbo.
    ^ ''turbo='', (self onOff: self turboOn),
        '' highlight='', ScratchProcess blockHighlightMSecs printString,
        '' slice='', state sliceMSecs printString,
        '' fast='', (self onOff: state fastReporters),
        '' virtual='', (self onOff: state virtual),
        '' fps='', state fps printString,
        '' rounds='', state rounds printString' classified: 'turbo'.

(Smalltalk at: #AIHarness) class compile: 'aiTurboDevCommand: req
    "Answer a reply for the turbo/run commands, or nil for anything else."
    | kind sub arg |
    kind := req at: 1.
    kind = #run ifTrue: [^ self perform: #runHeadless: with: req].
    kind = #turbo ifFalse: [^ nil].
    sub := req size >= 2 ifTrue: [req at: 2] ifFalse: [#status].
    arg := req size >= 3 ifTrue: [req at: 3] ifFalse: [nil].
    sub = #on ifTrue: [^ self turbo: true].
    sub = #off ifTrue: [^ self turbo: false].
    sub = #toggle ifTrue: [^ self toggleTurbo].
    sub = #status ifTrue: [^ self turboStatus].
    sub = #slice ifTrue: [
        arg ifNil: [^ ''error: turbo slice needs milliseconds''].
        AITurbo sliceMSecs: arg.
        ^ self turboStatus].
    sub = #fast ifTrue: [
        AITurbo fastReporters: (arg = #on).
        ^ self turboStatus].
    sub = #virtual ifTrue: [
        (arg = #on) ifTrue: [
            req size >= 4 ifTrue: [AITurbo fps: (req at: 4)].
            self perform: #virtualClock: with: true]
            ifFalse: [self perform: #virtualClock: with: false].
        ^ self turboStatus].
    ^ ''error: unknown turbo command''' classified: 'turbo'.

"Wrap the dev command handler from 29_clean_image.st. The base copy is only
refreshed when the installed handler is not already this wrapper, so a reload
of 39b does not wrap itself."
(Smalltalk at: #AIHarness) class compile: 'installTurboDevHook
    | cls src |
    cls := (Smalltalk at: #AIHarness) class.
    src := [(cls sourceCodeAt: #handleDevCommand:) asString] ifError: [:e :r | ''''].
    (src findString: ''aiTurboDevCommand'') = 0 ifTrue: [
        cls methodDict
            at: #baseTurboHandleDevCommand:
            put: (cls methodDict at: #handleDevCommand:)].
    cls compile: ''handleDevCommand: req
    | reply |
    reply := self aiTurboDevCommand: req.
    reply ifNotNil: [^ reply].
    ^ self baseTurboHandleDevCommand: req'' classified: ''dev server''.
    ^ ''ok turbo dev hook''' classified: 'turbo'.

(Smalltalk at: #AIHarness) perform: #installTurboDevHook.
(Smalltalk at: #AIHarness) perform: #refreshTurboButton.

(Smalltalk at: #AIHarness) logLine: '39b turbo loaded'.
Transcript show: '39b turbo loaded'; cr.
