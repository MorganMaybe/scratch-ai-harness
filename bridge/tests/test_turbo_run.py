"""Turbo / headless-run tooling: offline tests.

``tools/turbo_run.py`` builds the ``#turbo`` and ``#run`` requests for the image
and decodes and diffs ``#run`` replies. The image side
(``image/39b_turbo.st``, ``39c_virtual_clock.st``, ``39d_fast_reporters.st``)
cannot run here, so the last group of tests pins the contract between the two
statically: field order, load order and the hooks that keep turbo accurate.
"""

from __future__ import annotations

import importlib.util
import re
import sys
from pathlib import Path

import pytest
from harness.protocol import parse_literal
from harness.smalltalk import Sym, to_literal

_REPO_ROOT = Path(__file__).resolve().parents[2]
_IMAGE = _REPO_ROOT / "image"


def _load(name: str):
    path = _REPO_ROOT / "tools" / f"{name}.py"
    spec = importlib.util.spec_from_file_location(f"{name}_tool", path)
    module = importlib.util.module_from_spec(spec)
    assert spec is not None and spec.loader is not None
    sys.modules[spec.name] = module
    try:
        spec.loader.exec_module(module)
    finally:
        sys.modules.pop(spec.name, None)
    return module


tr = _load("turbo_run")


# --- key spec ---------------------------------------------------------------


def test_tap_holds_for_one_round():
    assert tr.parse_key_spec("30:space") == [
        [30, Sym("down"), "space"],
        [31, Sym("up"), "space"],
    ]


def test_hold_release_and_aliases():
    events = tr.parse_key_spec("10:+right, 40:-RIGHT ,5:a")
    assert events == [
        [5, Sym("down"), "a"],
        [6, Sym("up"), "a"],
        [10, Sym("down"), "right arrow"],
        [40, Sym("up"), "right arrow"],
    ]


def test_release_sorts_before_press_in_the_same_round():
    events = tr.parse_key_spec("5:+a,5:-b")
    assert [e[1] for e in events] == [Sym("up"), Sym("down")]


@pytest.mark.parametrize("spec", ["space", "x:space", "0:space", "3:enter", "3:any", "3:+"])
def test_bad_key_specs(spec):
    with pytest.raises(tr.RunSpecError):
        tr.parse_key_spec(spec)


def test_empty_key_spec():
    assert tr.parse_key_spec(None) == []
    assert tr.parse_key_spec("") == []


# --- checkpoints and requests -------------------------------------------------


def test_checkpoints_always_include_the_last_round():
    assert tr.checkpoint_list(90) == [90]
    assert tr.checkpoint_list(90, "30, 10", 40) == [10, 30, 40, 80, 90]


@pytest.mark.parametrize("args", [(0,), (10, "11"), (10, "x"), (10, None, 0)])
def test_bad_checkpoints(args):
    with pytest.raises(tr.RunSpecError):
        tr.checkpoint_list(*args)


def test_run_request_literal_matches_runHeadless_layout():
    spec = tr.RunSpec(
        rounds=90,
        fps=30,
        seed=7,
        keys=tuple(tuple(k) for k in tr.parse_key_spec("3:space")),
        checkpoints=(30, 90),
        png="C:\\out\\stage.png",
        mode="turbo",
        fast=True,
    )
    literal = to_literal(spec.request())
    assert literal == (
        "#(#run 90 30 7 #(#(3 #down 'space') #(4 #up 'space')) #(30 90) "
        "'C:\\out\\stage.png' #turbo #on)"
    )
    # 39c checks req size >= 9.
    assert len(parse_literal(literal)) == 9


def test_run_request_defaults_and_unseeded():
    req = tr.RunSpec(rounds=5, seed=None, mode="normal", fast=False).request()
    assert req[3] is None
    assert req[5] == [5]
    assert req[7] == Sym("normal") and req[8] == Sym("off")
    with pytest.raises(tr.RunSpecError):
        tr.RunSpec(mode="warp").request()
    with pytest.raises(tr.RunSpecError):
        tr.RunSpec(fps=0).request()


@pytest.mark.parametrize(
    ("args", "expected"),
    [
        (("on",), "#(#turbo #on)"),
        (("status",), "#(#turbo #status)"),
        (("slice", "16"), "#(#turbo #slice 16)"),
        (("fast", "off"), "#(#turbo #fast #off)"),
        (("virtual", "on", 60), "#(#turbo #virtual #on 60)"),
        (("virtual", "off", 60), "#(#turbo #virtual #off)"),
    ],
)
def test_turbo_requests(args, expected):
    assert to_literal(tr.turbo_request(*args)) == expected


@pytest.mark.parametrize(
    "args", [("warp",), ("slice",), ("slice", "0"), ("slice", "x"), ("fast", "yes"), ("on", "1")]
)
def test_bad_turbo_requests(args):
    with pytest.raises(tr.RunSpecError):
        tr.turbo_request(*args)


# --- reply decoding and diff ----------------------------------------------------

_REPLY = (
    "#(#run 90 412 true false nil 'C:\\out\\stage.png' #("
    "#(30 2 #("
    "#('Stage' true false 0 0 90 100 true 100 1 #(#('score' 3)) #(#('log' #('a' 2))))"
    " #('Cat' false false #(#float '12.5') -40 90 100 true 100 2 #(#('vy' #(#float '-0.5'))) #())"
    "))"
    " #(90 1 #("
    "#('Stage' true false 0 0 90 100 true 100 1 #(#('score' 9)) #(#('log' #('a' 2 'b'))))"
    " #('Cat' false true 0 0 90 50 false 40 1 #() #())"
    "))))"
)


def test_decode_run_reply():
    run = tr.decode_run_reply(parse_literal(_REPLY))
    assert run["rounds"] == 90 and run["wall_ms"] == 412
    assert run["seeded"] is True and run["stopped_early"] is False and run["error"] is None
    first, last = run["snapshots"]
    stage, cat = first["targets"]
    assert stage["stage"] and stage["vars"] == {"score": 3} and stage["lists"] == {"log": ["a", 2]}
    assert cat["x"] == 12.5 and cat["y"] == -40 and cat["vars"] == {"vy": -0.5}
    assert last["targets"][1]["clone"] is True and last["targets"][1]["visible"] is False


def test_decode_rejects_other_replies():
    with pytest.raises(ValueError):
        tr.decode_run_reply(parse_literal("#(#info 1)"))


def test_diff_identical_and_changed():
    a = tr.decode_run_reply(parse_literal(_REPLY))
    b = tr.decode_run_reply(parse_literal(_REPLY))
    assert tr.diff_runs(a, b) == []
    b["snapshots"][0]["targets"][1]["x"] = 13.0
    b["snapshots"][1]["targets"][0]["vars"]["score"] = 8
    diffs = tr.diff_runs(a, b)
    assert len(diffs) == 2
    assert "round 30: sprite Cat [#1] x: 12.5 vs 13.0" in diffs[0]
    assert "var 'score': 9 vs 8" in diffs[1]


def test_diff_reports_missing_snapshots_and_round_counts():
    a = tr.decode_run_reply(parse_literal(_REPLY))
    b = tr.decode_run_reply(parse_literal(_REPLY))
    b["rounds"] = 30
    b["snapshots"].pop()
    diffs = tr.diff_runs(a, b)
    assert diffs[0] == "rounds run: 90 vs 30"
    assert "round 90: snapshot only in first run" in diffs[1]


def test_summarize_mentions_speed_and_limits():
    run = tr.decode_run_reply(parse_literal(_REPLY))
    text = tr.summarize(run, 30)
    assert "simulated=3.00s" in text and "wall=412ms" in text and "x real time" in text
    run["stopped_early"] = True
    assert "stopped early" in tr.summarize(run, 30)


# --- image contract (static) -------------------------------------------------------


def _read(name: str) -> str:
    return (_IMAGE / name).read_text(encoding="utf-8")


def _method(text: str, header: str) -> str:
    start = text.index(f"compile: '{header}")
    end = text.index("' classified:", start)
    return text[start:end]


def test_bootstrap_loads_turbo_files_before_release():
    boot = _read("00_bootstrap.st")
    order = [boot.index(f"''{n}''") for n in (
        "29_clean_image.st", "31_block_gaps.st", "32_hats.st", "36_chat_ui_scratch.st",
        "39b_turbo.st", "39c_virtual_clock.st", "39d_fast_reporters.st", "40_release_image.st",
    )]
    assert order == sorted(order)
    release = (_REPO_ROOT / "tools" / "make_release_image.ps1").read_text(encoding="utf-8")
    assert release.index('"39d_fast_reporters.st"') < release.index('"40_release_image.st"')


def test_turbo_files_pass_check_st():
    check = _load("check_st")
    for name in ("39b_turbo.st", "39c_virtual_clock.st", "39d_fast_reporters.st", "36_chat_ui_scratch.st"):
        text = _read(name)
        problems = check.Checker(text, name).scan()
        for selector, method, line in check.split_embedded(text):
            problems += check.Checker(method, f"{name}:{line} [{selector}]").scan()
        assert problems == [], problems


def test_headless_target_fields_match_decoder():
    body = _method(_read("39c_virtual_clock.st"), "headlessTarget:")
    # One add: per field in the record, inside the final OrderedCollection.
    record = body[body.index("^ (OrderedCollection new"):]
    assert record.count("add:") == len(tr.TARGET_FIELDS)


def test_every_timing_read_goes_through_the_clock():
    clock = _read("39c_virtual_clock.st")
    for header in ("applyTimedCommand", "timer\n", "timerReset", "doPlaySoundAndWait"):
        body = _method(clock, header)
        assert "Time millisecondClockValue" not in body, header
        assert "AITurbo clockMSecs" in body, header


def test_fast_reporter_hooks_replace_every_argument_push():
    fast = _read("39d_fast_reporters.st")
    for header in ("evaluateNextArgument", "doIf\n", "doIfElse", "doRepeat"):
        body = _method(fast, header)
        assert "aiPushArgument:" in body, header
        assert "expression: argExp" not in body, header
    push = _method(fast, "aiPushArgument:")
    # Only in turbo, only when the whole tree qualifies.
    assert "BlockHighlightMSecs = 0" in push and "aiFastEligible:" in push


def test_turbo_rounds_tick_and_poll_when_hats():
    turbo = _read("39b_turbo.st")
    for header in ("stepProcesses\n", "stepProcessesTurbo", "aiHeadlessRound"):
        assert "AITurbo tick" in _method(turbo, header) or "state tick" in _method(turbo, header), header
    assert "frame processWhenConditions" in _method(turbo, "stepProcessesTurbo")
    assert "baseTurboInstallNewProject:" in _method(turbo, "installNewProject:")


def test_rail_button_selectors_exist():
    ui = _read("36_chat_ui_scratch.st")
    turbo = _read("39b_turbo.st")
    for selector in ("ensureTurboButton", "refreshTurboButton", "toggleTurboFromButton"):
        assert f"compile: '{selector}" in ui
    assert "#refreshTurboButton" in turbo
    assert re.search(r"class compile: 'toggleTurbo\b", turbo)


# --- ai_control wiring ----------------------------------------------------------


def _control(monkeypatch, replies):
    sys.path.insert(0, str(_REPO_ROOT / "tools"))
    try:
        control = _load("ai_control")
    finally:
        sys.path.remove(str(_REPO_ROOT / "tools"))
    sent = []

    def fake_request(parts, timeout=180.0):
        sent.append(to_literal(parts))
        return replies.pop(0)

    monkeypatch.setattr(control, "request", fake_request)
    return control, sent


def _args(**overrides):
    import argparse

    base = {
        "rounds": 90, "fps": 30, "seed": 1, "no_seed": False, "keys": "3:space",
        "checkpoints": "30", "every": None, "png": None, "mode": "turbo",
        "no_fast": False, "compare": False, "out": None, "as_json": False,
    }
    base.update(overrides)
    return argparse.Namespace(**base)


_OK = "ok project"


def test_run_compare_identical_exits_zero(monkeypatch, capsys):
    control, sent = _control(monkeypatch, [_OK, _OK, _REPLY, _OK, _REPLY, _OK])
    with pytest.raises(SystemExit) as done:
        control.headless_run(_args(compare=True))
    assert done.value.code == 0
    # save once, then reopen that copy before each run and after the last.
    kinds = [s.split()[1] if s.startswith("#(#project") else s.split()[0] for s in sent]
    assert kinds == ["#save", "#open", "#(#run", "#open", "#(#run", "#open"]
    assert "#normal #off" in sent[2] and "#turbo #on" in sent[4]
    assert "#(30 90)" in sent[2] and "#(#(3 #down 'space') #(4 #up 'space'))" in sent[2]
    assert "identical at 2 checkpoint(s)" in capsys.readouterr().out


def test_run_compare_stops_when_the_project_cannot_be_saved(monkeypatch, capsys):
    control, sent = _control(monkeypatch, ["error: no frame"])
    with pytest.raises(SystemExit) as done:
        control.headless_run(_args(compare=True))
    assert done.value.code == 1 and len(sent) == 1
    assert "project save failed" in capsys.readouterr().out


def test_run_compare_difference_exits_one(monkeypatch, capsys):
    changed = _REPLY.replace("#('score' 9)", "#('score' 8)")
    control, _ = _control(monkeypatch, [_OK, _OK, _REPLY, _OK, changed, _OK])
    with pytest.raises(SystemExit) as done:
        control.headless_run(_args(compare=True))
    assert done.value.code == 1
    assert "DIFFERENT at 1 point(s)" in capsys.readouterr().out


def test_run_prints_final_state_and_image_errors(monkeypatch, capsys):
    control, _ = _control(monkeypatch, [_REPLY, "error: no frame"])
    control.headless_run(_args())
    out = capsys.readouterr().out
    assert "rounds=90" in out and "var score = 9" in out and "Cat (clone)" in out
    with pytest.raises(SystemExit):
        control.headless_run(_args())
    assert "error: no frame" in capsys.readouterr().out
