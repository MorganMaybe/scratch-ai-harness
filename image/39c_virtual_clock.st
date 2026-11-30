"Virtual clock and headless runs, tier T2 of TURBO_SCOPE.md.

Every timing read a project can make goes through AITurbo clockMSecs:
  * applyTimedCommand (wait, glide, say/think for, play note/drum, rest),
  * the timer reporter and reset timer,
  * play sound until done (virtual mode only; uses the sound's length).
On the real clock (the default) clockMSecs is Time millisecondClockValue and
nothing changes. With the virtual clock on, the clock advances 1000/fps
milliseconds once per scheduling round (AITurbo tick in 39b), so a run is an
exact, repeatable emulation of 1.4 at fps rounds a second however fast the
host is.

Headless runs (AIHarness runHeadless:, ai_control.py run) press the green
flag, run N rounds on the virtual clock with no World cycles, inject scripted
key presses at round boundaries, and answer project-state snapshots plus an
optional stage PNG. The real keyboard is ignored while a run is active, the
random generator can be seeded, and play sound until done does not start
audio.

Order inside one headless round mirrors ScratchFrameMorph step: when hats,
then key events, then one round of every process.

Not virtualised: ask and wait (waits for typed input), mouse position and
button (live Sensor), and plain play sound (starts real audio, which does not
change project state).

Load after 39b (AITurbo, aiHeadlessRound) and 31 (keyPressed:, any key).
Reloading 31 after this file drops the headless key support: reload 39c."

Object subclass: #AIHarnessKeyEvent
    instanceVariableNames: 'ascii'
    classVariableNames: ''
    poolDictionaries: ''
    category: 'Scratch-AI'.

(Smalltalk at: #AIHarnessKeyEvent) compile: 'ascii: anInteger
    ascii := anInteger' classified: 'accessing'.

(Smalltalk at: #AIHarnessKeyEvent) compile: 'keyValue
    ^ ascii' classified: 'accessing'.

(Smalltalk at: #AIHarnessKeyEvent) compile: 'keyCharacter
    ^ Character value: ascii' classified: 'accessing'.

"--- timed blocks -----------------------------------------------------------"

"Stock body (jm) with the clock read through AITurbo, plus deadline notes for
the turbo slice in 39b. The first call always yields, as stock does, and is
due on the next round."
(Smalltalk at: #ScratchProcess) compile: 'applyTimedCommand
    | block arguments currentTime startTime args totalMSecs elapsedMSecs |
    block := stackFrame expression.
    arguments := stackFrame arguments.
    arguments size < block argumentCount ifTrue: [^ self evaluateNextArgument].
    arguments := block coerceArgs: arguments.
    currentTime := AITurbo clockMSecs.
    startTime := stackFrame startTime.
    startTime ifNil: [
        args := arguments asArray, (Array with: 0 with: nil).
        stackFrame startValue: (block receiver perform: block selector withArguments: args).
        stackFrame startTime: currentTime.
        AITurbo noteDeadline: currentTime.
        readyToYield := true.
        ^ self].
    totalMSecs := arguments last * 1000.
    block selector = #glideSecs:toX:y:elapsed:from: ifTrue: [totalMSecs := arguments first * 1000].
    block selector = #mwait:elapsed:from: ifTrue: [totalMSecs := arguments last].
    ((block selector = #drum:duration:elapsed:from:) or:
     [block selector = #noteOn:duration:elapsed:from:])
        ifTrue: [totalMSecs := (60000 * arguments second) / block receiver tempo].
    block selector = #rest:elapsed:from:
        ifTrue: [totalMSecs := (60000 * arguments first) / block receiver tempo].
    elapsedMSecs := currentTime - startTime.
    currentTime < startTime ifTrue: [elapsedMSecs := totalMSecs].
    args := arguments asArray, (Array with: elapsedMSecs with: stackFrame startValue).
    block receiver perform: block selector withArguments: args.
    elapsedMSecs < totalMSecs ifTrue: [
        AITurbo noteDeadline: startTime + totalMSecs.
        readyToYield := true.
        ^ self].
    self popStackFrame' classified: 'private-evaluation'.

"play sound until done: stock on the real clock; on the virtual clock it waits
for the sound's length in virtual time and does not start audio while muted
(headless)."
((Smalltalk at: #ScratchProcess) includesSelector: #baseTurboDoPlaySoundAndWait) ifFalse: [
    (Smalltalk at: #ScratchProcess) methodDict
        at: #baseTurboDoPlaySoundAndWait
        put: ((Smalltalk at: #ScratchProcess) methodDict at: #doPlaySoundAndWait)].
(Smalltalk at: #ScratchProcess) compile: 'doPlaySoundAndWait
    | block args snd start total frame |
    AITurbo virtual ifFalse: [^ self baseTurboDoPlaySoundAndWait].
    block := stackFrame expression.
    args := stackFrame arguments.
    args size = 0
        ifTrue: [
            snd := block receiver soundNamed: block args first ifAbsent: [^ self popStackFrame].
            AITurbo muted ifFalse: [snd playFromStart].
            start := AITurbo clockMSecs]
        ifFalse: [
            snd := args first.
            start := stackFrame startTime.
            start ifNil: [start := AITurbo clockMSecs]].
    total := [snd totalSeconds * 1000] ifError: [:e :r | 0].
    (AITurbo clockMSecs - start) >= total ifTrue: [^ self popStackFrame].
    self popStackFrameNoUnhightlight.
    frame := ScratchStackFrame new.
    frame expression: block.
    frame addArgument: snd.
    frame startTime: start.
    self pushStackFrame: frame.
    self pushStackFrame: (ScratchStackFrame new shouldYield: true)' classified: 'private-special forms'.

(Smalltalk at: #AIHarness) logLine: '39c timed blocks ok'.

"--- timer, keys, random ------------------------------------------------------"

(Smalltalk at: #ScriptableScratchMorph) compile: 'timer
    | now |
    now := AITurbo clockMSecs.
    TimerStartMSecs ifNil: [TimerStartMSecs := now].
    TimerStartMSecs > now ifTrue: [TimerStartMSecs := now].
    ^ (now - TimerStartMSecs) asFloat / 1000.0' classified: 'sensing ops'.

(Smalltalk at: #ScriptableScratchMorph) compile: 'timerReset
    TimerStartMSecs := AITurbo clockMSecs' classified: 'sensing ops'.

(Smalltalk at: #ScriptableScratchMorph) class compile: 'aiSetTimerStart: mSecs
    TimerStartMSecs := mSecs' classified: 'ai turbo'.

(Smalltalk at: #ScriptableScratchMorph) class compile: 'aiSeedRandom: anInteger
    "Replace the shared generator behind pick random with a seeded one."
    | gen seedValue |
    seedValue := (anInteger asNumber truncated abs \\ 2147483646) + 1.
    gen := [Random seed: seedValue] ifError: [:e :rcvr | nil].
    gen ifNil: [
        gen := [Random new seed: seedValue; yourself] ifError: [:e :rcvr | nil]].
    gen ifNil: [^ false].
    RandomGen := gen.
    ^ true' classified: 'ai turbo'.

(Smalltalk at: #ScriptableScratchMorph) class compile: 'aiUnseedRandom
    RandomGen := Random new' classified: 'ai turbo'.

(Smalltalk at: #ScriptableScratchMorph) compile: 'aiSensorKey: asciiValue
    "Held keys injected by a headless run, else the real keyboard."
    | held |
    held := AITurbo heldKeys.
    (held notNil and: [held includes: asciiValue]) ifTrue: [^ true].
    AITurbo headless ifTrue: [^ false].
    ^ Sensor keyPressed: asciiValue' classified: 'sensing ops'.

"keyPressed: from 31_block_gaps.st (with any), reading aiSensorKey:."
(Smalltalk at: #ScriptableScratchMorph) compile: 'keyPressed: keyName
    | ch |
    keyName asString = ''any'' ifTrue: [
        0 to: 255 do: [:i | (self aiSensorKey: i) ifTrue: [^ true]].
        ^ false].
    ch := self asciiFor: keyName.
    (self aiSensorKey: ch) ifTrue: [^ true].
    (ch between: $a asciiValue and: $z asciiValue) ifTrue: [
        ^ self aiSensorKey: ch - 32].
    (ch between: $A asciiValue and: $Z asciiValue) ifTrue: [
        ^ self aiSensorKey: ch + 32].
    ^ false' classified: 'sensing ops'.

(Smalltalk at: #AIHarness) logLine: '39c timer keys random ok'.

"--- AIHarness: clock switch and headless runs --------------------------------"

(Smalltalk at: #AIHarness) class compile: 'virtualClock: aBoolean
    "Switch clocks. The timer restarts at 0 on either switch; timed blocks in
    flight finish early, so switch while the project is stopped."
    | state |
    state := AITurbo.
    aBoolean == true
        ifTrue: [
            state virtual ifFalse: [
                state resetClock.
                state virtual: true.
                ScriptableScratchMorph aiSetTimerStart: 0]]
        ifFalse: [
            state virtual ifTrue: [
                state virtual: false.
                ScriptableScratchMorph aiSetTimerStart: Time millisecondClockValue]].
    ^ self' classified: 'turbo'.

(Smalltalk at: #AIHarness) class compile: 'applyHeadlessKeys: keys round: aRound stage: stage
    "keys is an Array of #(round #down|#up keyName). A down holds the key and
    fires when-key-pressed hats; an up releases it."
    | kind ascii evtClass |
    keys isEmpty ifTrue: [^ self].
    evtClass := Smalltalk at: #AIHarnessKeyEvent.
    keys do: [:ev |
        (ev at: 1) = aRound ifTrue: [
            kind := ev at: 2.
            ascii := stage asciiFor: (ev at: 3) asString.
            kind = #down ifTrue: [
                AITurbo holdKey: ascii.
                stage broadcastEventNamed: ''Scratch-KeyPressedEvent''
                    with: (evtClass new ascii: ascii)].
            kind = #up ifTrue: [AITurbo releaseKey: ascii]]].
    ^ self' classified: 'turbo'.

(Smalltalk at: #AIHarness) class compile: 'headlessValue: v
    "A literal-safe copy of a variable or list value. Non-integer numbers go
    as #(#float text) because the wire format has no exponent syntax."
    v ifNil: [^ nil].
    (v isKindOf: Boolean) ifTrue: [^ v].
    (v isKindOf: Integer) ifTrue: [^ v].
    (v isKindOf: Number) ifTrue: [
        ^ Array with: #float with: ([v asFloat printString] ifError: [:e :r | v printString])].
    (v isKindOf: String) ifTrue: [^ v asString].
    ^ [v asString] ifError: [:e :r | v printString]' classified: 'turbo'.

(Smalltalk at: #AIHarness) class compile: 'headlessTarget: m
    "#(name isStage isClone x y heading size visible ghost costume vars lists)"
    | isStage vars lists listNames |
    isStage := m isKindOf: ScratchStageMorph.
    listNames := [(m listVarNames) asArray collect: [:n | n asString]]
        ifError: [:e :r | #()].
    vars := OrderedCollection new.
    [m allVarNames asArray do: [:vName |
        (listNames includes: vName asString) ifFalse: [
            vars add: (Array
                with: vName asString
                with: (self headlessValue: ([m getVar: vName] ifError: [:e :r | nil])))]]]
        ifError: [:e :r | nil].
    lists := OrderedCollection new.
    listNames do: [:lName | | list |
        list := [m listNamed: lName ifNone: [nil]] ifError: [:e :r | nil].
        list ifNotNil: [
            lists add: (Array
                with: lName
                with: (([list asArray] ifError: [:e :r | #()])
                    collect: [:each | self headlessValue: each]))]].
    ^ (OrderedCollection new
        add: m objName asString;
        add: isStage;
        add: (isStage ifTrue: [false] ifFalse: [[m isClone == true] ifError: [:e :r | false]]);
        add: (isStage ifTrue: [0] ifFalse: [self headlessValue: ([m xpos] ifError: [:e :r | 0])]);
        add: (isStage ifTrue: [0] ifFalse: [self headlessValue: ([m ypos] ifError: [:e :r | 0])]);
        add: (isStage ifTrue: [90] ifFalse: [self headlessValue: ([m heading] ifError: [:e :r | 90])]);
        add: (isStage ifTrue: [100] ifFalse: [self headlessValue: ([m scale] ifError: [:e :r | 100])]);
        add: ([m isHidden not] ifError: [:e :r | true]);
        add: (self headlessValue: ([m visibility] ifError: [:e :r | 100]));
        add: ([m costumeIndex] ifError: [:e :r | 1]);
        add: vars asArray;
        add: lists asArray;
        yourself) asArray' classified: 'turbo'.

(Smalltalk at: #AIHarness) class compile: 'headlessSnapshot: aRound stage: stage
    "#(round runningProcesses #(targets)), stage first, then sprites in layer
    order (front to back), clones included."
    | targets |
    targets := OrderedCollection new.
    targets add: (self headlessTarget: stage).
    stage submorphs do: [:m |
        (m isKindOf: ScriptableScratchMorph) ifTrue: [
            targets add: (self headlessTarget: m)]].
    ^ Array
        with: aRound
        with: ([stage aiProcesses size] ifError: [:e :r | 0])
        with: targets asArray' classified: 'turbo'.

(Smalltalk at: #AIHarness) class compile: 'writeStagePNG: path stage: stage
    | form |
    (path isNil or: [path asString isEmpty]) ifTrue: [^ ''''].
    form := [stage stageShotSized: stage extent] ifError: [:e :r | nil].
    form ifNil: [^ ''error: stage shot''].
    [form writePNGFileNamed: path asString] ifError: [:e :r | ^ ''error: png''].
    ^ path asString' classified: 'turbo'.

"A headless run is split into begin / loop / end so no single embedded method
is large (SQUEAK_NOTES #35). begin answers the settings end restores."
(Smalltalk at: #AIHarness) class compile: 'headlessBegin: req
    | state saved |
    state := AITurbo.
    saved := Array
        with: ScratchProcess blockHighlightMSecs
        with: state fastReporters
        with: state virtual.
    ScratchProcess blockHighlightMSecs: ((req at: 8) = #normal ifTrue: [1] ifFalse: [0]).
    state fastReporters: (req at: 9) = #on.
    state fps: (req at: 3).
    self virtualClock: false.
    self virtualClock: true.
    state headless: true.
    state muted: true.
    state resetRounds.
    ^ saved' classified: 'turbo'.

(Smalltalk at: #AIHarness) class compile: 'headlessEnd: saved frame: frame seeded: seeded
    | state |
    state := AITurbo.
    [frame stopAll] ifError: [:e :r | nil].
    state releaseAllKeys.
    state headless: false.
    state muted: false.
    seeded ifTrue: [ScriptableScratchMorph aiUnseedRandom].
    self virtualClock: (saved at: 3).
    state fastReporters: (saved at: 2).
    ScratchProcess blockHighlightMSecs: (saved at: 1).
    ^ self' classified: 'turbo'.

(Smalltalk at: #AIHarness) class compile: 'headlessLoop: req frame: frame snapshots: snaps
    "Run the rounds. Answers #(roundsRun stoppedEarly error)."
    | stage rounds keys checkpoints t0 wall i done whenHats err stoppedEarly |
    stage := frame workPane.
    rounds := (((req at: 2) asNumber) max: 1) min: 1000000.
    keys := (req at: 5) ifNil: [#()].
    checkpoints := (req at: 6) ifNil: [#()].
    i := 0.
    err := nil.
    stoppedEarly := false.
    t0 := Time millisecondClockValue.
    [frame shoutGo.
     whenHats := stage aiHasWhenHats.
     done := false.
     [done] whileFalse: [
        i := i + 1.
        whenHats ifTrue: [frame processWhenConditions].
        self applyHeadlessKeys: keys round: i stage: stage.
        stage aiHeadlessRound.
        (checkpoints includes: i) ifTrue: [
            snaps add: (self headlessSnapshot: i stage: stage)].
        wall := Time millisecondClockValue - t0.
        "The dev server waits for this reply; keep its watchdog (16b) from
        reading a long run as a dead server."
        (i \\ 64) = 0 ifTrue: [
            Smalltalk at: #AIHarnessDevHeartbeat put: Time millisecondClockValue].
        i >= rounds ifTrue: [done := true].
        (wall > 60000 or: [wall < 0]) ifTrue: [done := true. stoppedEarly := true]]]
        ifError: [:e :r | err := e asString].
    ^ Array with: i with: stoppedEarly with: err' classified: 'turbo'.

(Smalltalk at: #AIHarness) class compile: 'runHeadless: req
    "req = #(#run rounds fps seed keys checkpoints pngPath mode fast).
    mode #turbo runs with blockHighlightMSecs 0; #normal runs the stock
    interpreter with per-command redraws, the accuracy reference. fast is
    #on/#off for the 39d reporter fast path. Answers
    #(#run roundsRun wallMSecs seeded stoppedEarly error png #(snapshots))."
    | frame stage saved seeded snaps t0 wall result i png |
    req size < 9 ifTrue: [^ ''error: run needs 8 arguments''].
    frame := self findFrame.
    frame ifNil: [^ ''error: no frame''].
    stage := frame workPane.
    saved := self headlessBegin: req.
    seeded := (req at: 4) notNil and: [ScriptableScratchMorph aiSeedRandom: (req at: 4)].
    snaps := OrderedCollection new.
    t0 := Time millisecondClockValue.
    result := self headlessLoop: req frame: frame snapshots: snaps.
    wall := Time millisecondClockValue - t0.
    i := result at: 1.
    (snaps isEmpty or: [snaps last first ~= i]) ifTrue: [
        snaps add: ([self headlessSnapshot: i stage: stage]
            ifError: [:e :r | Array with: i with: 0 with: #()])].
    png := [self writeStagePNG: (req at: 7) stage: stage] ifError: [:e :r | ''error: png''].
    self headlessEnd: saved frame: frame seeded: seeded.
    self logLine: ''run rounds='', i printString, '' wall='', wall printString,
        '' error='', (result at: 3) printString.
    ^ self literalFor: ((OrderedCollection new
        add: #run; add: i; add: wall; add: seeded; add: (result at: 2);
        add: (result at: 3); add: png; add: snaps asArray; yourself) asArray)' classified: 'turbo'.

(Smalltalk at: #AIHarness) logLine: '39c virtual clock loaded'.
Transcript show: '39c virtual clock loaded'; cr.
