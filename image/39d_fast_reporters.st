"Frameless reporter evaluation, tier T3 of TURBO_SCOPE.md.

Stock 1.4 evaluates every argument by pushing a ScratchStackFrame and going
back through evaluateFor:, evaluateCommandFor: and returnValueToParentFrame:,
once per number slot, variable and nested reporter. Reporters never yield in
1.4, so a whole argument tree can be computed in one recursive Smalltalk call
with the same result. aiFastValue: does that, using exactly the calls the
interpreter makes:
  * an ArgMorph answers  arg evaluate            (evaluateSelfEvaluating)
  * a reporter answers   block evaluateWithArgs:  (applyPrimitive) on an
    OrderedCollection of its arguments, evaluated left to right.
aiFastEligible: first checks the whole tree (no special forms, no timed
blocks, nothing that is not an ArgMorph or a CommandBlockMorph), so a tree is either
computed entirely by the fast path or entirely by the interpreter. A
half-evaluated tree would draw pick random twice.

The fast path is only taken in turbo mode (blockHighlightMSecs = 0) with
AITurbo fastReporters on (the default). In normal mode the stock interpreter
runs untouched, because it redraws after each reporter and single-stepping
highlights them; it is the accuracy reference for ai_control.py run
--compare.

Known visible difference: when a reporter raises an error, the error outline
goes on the command that owns the argument rather than on the reporter.

Hooks: evaluateNextArgument (command arguments and the conditions of repeat
until, wait until and forever if), and the condition or count of if, if else
and repeat, which stock pushes directly. Each body below is the stock method
with the argument push replaced by aiPushArgument:.

Load after 39b."

(Smalltalk at: #ScratchProcess) compile: 'aiFastEligible: anExpression
    anExpression isArgMorph ifTrue: [^ true].
    "isTimed and argumentCount are CommandBlockMorph protocol; reporters are
    CommandBlockMorph subclasses. Anything else goes to the interpreter."
    (anExpression isKindOf: CommandBlockMorph) ifFalse: [^ false].
    anExpression isSpecialForm ifTrue: [^ false].
    anExpression isTimed ifTrue: [^ false].
    1 to: anExpression argumentCount do: [:i |
        (self aiFastEligible: (anExpression argumentAt: i)) ifFalse: [^ false]].
    ^ true' classified: 'ai turbo'.

(Smalltalk at: #ScratchProcess) compile: 'aiFastValue: anExpression
    | args |
    anExpression isArgMorph ifTrue: [^ anExpression evaluate].
    args := OrderedCollection new.
    1 to: anExpression argumentCount do: [:i |
        args add: (self aiFastValue: (anExpression argumentAt: i))].
    ^ anExpression evaluateWithArgs: args' classified: 'ai turbo'.

(Smalltalk at: #ScratchProcess) compile: 'aiPushArgument: argExp
    "Add the value of argExp to the current frame now if it can be computed
    without frames, else push a frame for it as stock does."
    (BlockHighlightMSecs = 0 and: [
        AITurbo fastReporters and: [self aiFastEligible: argExp]])
        ifTrue: [
            stackFrame addArgument: (self aiFastValue: argExp).
            ^ self].
    ^ self pushStackFrame: (ScratchStackFrame new expression: argExp)' classified: 'ai turbo'.

(Smalltalk at: #ScratchProcess) compile: 'evaluateNextArgument
    "Evaluates the next argument of the command in expression. Requires that
    expression be a block that takes more args than are already evaluated in
    the current stack frame."
    self aiPushArgument:
        (stackFrame expression argumentAt: stackFrame arguments size + 1)' classified: 'private-evaluation'.

(Smalltalk at: #ScratchProcess) compile: 'doIf
    | block arguments |
    block := stackFrame expression.
    arguments := stackFrame arguments.
    arguments size = 0 ifTrue: [^ self aiPushArgument: (block argumentAt: 1)].
    self popStackFrame.
    arguments first ifFalse: [^ self].
    self pushStackFrame: (ScratchStackFrame new expression: block firstBlockList)' classified: 'private-special forms'.

(Smalltalk at: #ScratchProcess) compile: 'doIfElse
    | block arguments |
    block := stackFrame expression.
    arguments := stackFrame arguments.
    arguments size = 0 ifTrue: [^ self aiPushArgument: (block argumentAt: 1)].
    self popStackFrame.
    arguments first
        ifTrue: [self pushStackFrame: (ScratchStackFrame new expression: block trueBlockList)]
        ifFalse: [self pushStackFrame: (ScratchStackFrame new expression: block falseBlockList)]' classified: 'private-special forms'.

(Smalltalk at: #ScratchProcess) compile: 'doRepeat
    | arguments block counter frame |
    block := stackFrame expression.
    arguments := stackFrame arguments.
    arguments size < 1 ifTrue: [^ self aiPushArgument: (block argumentAt: 1)].
    counter := arguments first asNumberNoError.
    counter <= 0 ifTrue: [^ self popStackFrame].
    self popStackFrameNoUnhightlight.
    frame := ScratchStackFrame new
        expression: block;
        addArgument: counter - 1.
    self pushStackFrame: frame.
    self pushStackFrame: (ScratchStackFrame new shouldYield: true).
    self pushStackFrame: (ScratchStackFrame new expression: block firstBlockList)' classified: 'private-special forms'.

(Smalltalk at: #AIHarness) logLine: '39d fast reporters loaded'.
Transcript show: '39d fast reporters loaded'; cr.
