"""Helpers for ``ai_control.py turbo`` and ``ai_control.py run``.

Pure functions only: argument parsing for the headless run, the request the
image expects, decoding of its reply, and the snapshot diff used by
``run --compare``. The image side is ``image/39b_turbo.st`` and
``image/39c_virtual_clock.st``; the design is in ``TURBO_SCOPE.md``.

A headless run presses the green flag, then runs whole scheduling rounds on a
virtual clock (``1000 / fps`` ms per round) with no screen updates, injects
scripted keys at round boundaries, and answers snapshots of the project state
at the requested rounds.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from harness.smalltalk import Sym

# The key names Scratch 1.4 (plus 31_block_gaps.st) accepts, minus "any",
# which is a hat/sensing choice rather than a key that can be pressed.
NAMED_KEYS = ("space", "up arrow", "down arrow", "left arrow", "right arrow")
SINGLE_KEYS = tuple("abcdefghijklmnopqrstuvwxyz0123456789")

TURBO_ACTIONS = ("on", "off", "toggle", "status", "slice", "fast", "virtual")
RUN_MODES = ("turbo", "normal")

# Fields of one target in a snapshot, in the order 39c emits them.
TARGET_FIELDS = (
    "name",
    "stage",
    "clone",
    "x",
    "y",
    "direction",
    "size",
    "visible",
    "ghost",
    "costume",
    "vars",
    "lists",
)


class RunSpecError(ValueError):
    """A run argument that the image would reject or misread."""


def normalize_key(name: str) -> str:
    key = " ".join(name.strip().lower().split())
    aliases = {
        "up": "up arrow",
        "down": "down arrow",
        "left": "left arrow",
        "right": "right arrow",
    }
    key = aliases.get(key, key)
    if key in NAMED_KEYS or key in SINGLE_KEYS:
        return key
    raise RunSpecError(
        f"unknown key {name!r}: use a letter, a digit, space, or up/down/left/right arrow"
    )


def parse_key_spec(spec: str | None) -> list[list[Any]]:
    """Parse ``"30:space,60:+right,90:-right"`` into image key events.

    ``R:key`` taps the key: it is held during round R (when-key-pressed hats
    fire at R, ``key pressed?`` is true for that round) and released at R+1.
    ``R:+key`` presses and holds; ``R:-key`` releases. Rounds start at 1.
    The result is a list of ``[round, #down|#up, key]``, sorted by round with
    releases before presses in the same round.
    """
    events: list[tuple[int, int, str, str]] = []
    if not spec:
        return []
    for raw in spec.split(","):
        item = raw.strip()
        if not item:
            continue
        if ":" not in item:
            raise RunSpecError(f"key event {item!r} needs ROUND:KEY")
        round_text, key_text = item.split(":", 1)
        try:
            round_no = int(round_text.strip())
        except ValueError as exc:
            raise RunSpecError(f"key event {item!r}: round must be an integer") from exc
        if round_no < 1:
            raise RunSpecError(f"key event {item!r}: rounds start at 1")
        key_text = key_text.strip()
        if key_text.startswith("+"):
            events.append((round_no, 1, normalize_key(key_text[1:]), "down"))
        elif key_text.startswith("-") and len(key_text) > 1:
            events.append((round_no, 0, normalize_key(key_text[1:]), "up"))
        else:
            key = normalize_key(key_text)
            events.append((round_no, 1, key, "down"))
            events.append((round_no + 1, 0, key, "up"))
    events.sort(key=lambda e: (e[0], e[1]))
    return [[r, Sym(kind), key] for r, _order, key, kind in events]


def checkpoint_list(rounds: int, checkpoints: str | None = None, every: int | None = None) -> list[int]:
    """Rounds to snapshot: the explicit list, every Nth round, and the last round."""
    if rounds < 1:
        raise RunSpecError("rounds must be at least 1")
    picked: set[int] = {rounds}
    if checkpoints:
        for raw in checkpoints.split(","):
            raw = raw.strip()
            if not raw:
                continue
            try:
                value = int(raw)
            except ValueError as exc:
                raise RunSpecError(f"checkpoint {raw!r} is not an integer") from exc
            if not 1 <= value <= rounds:
                raise RunSpecError(f"checkpoint {value} is outside 1..{rounds}")
            picked.add(value)
    if every is not None:
        if every < 1:
            raise RunSpecError("--every must be at least 1")
        picked.update(range(every, rounds + 1, every))
    return sorted(picked)


@dataclass(frozen=True)
class RunSpec:
    rounds: int = 300
    fps: int = 30
    seed: int | None = 1
    keys: tuple[tuple[Any, ...], ...] = ()
    checkpoints: tuple[int, ...] = ()
    png: str = ""
    mode: str = "turbo"
    fast: bool = True

    def request(self) -> list[Any]:
        if self.mode not in RUN_MODES:
            raise RunSpecError(f"mode must be one of {RUN_MODES}")
        if not 1 <= self.fps <= 1000:
            raise RunSpecError("fps must be in 1..1000")
        return [
            Sym("run"),
            int(self.rounds),
            int(self.fps),
            self.seed,
            [list(k) for k in self.keys],
            list(self.checkpoints) or [int(self.rounds)],
            self.png,
            Sym(self.mode),
            Sym("on" if self.fast else "off"),
        ]


def turbo_request(action: str, value: str | None = None, fps: int | None = None) -> list[Any]:
    if action not in TURBO_ACTIONS:
        raise RunSpecError(f"turbo action must be one of {TURBO_ACTIONS}")
    parts: list[Any] = [Sym("turbo"), Sym(action)]
    if action == "slice":
        if value is None:
            raise RunSpecError("turbo slice needs milliseconds")
        try:
            ms = int(value)
        except ValueError as exc:
            raise RunSpecError("turbo slice needs an integer number of milliseconds") from exc
        if not 1 <= ms <= 1000:
            raise RunSpecError("turbo slice must be 1..1000 ms")
        parts.append(ms)
    elif action in ("fast", "virtual"):
        if value not in ("on", "off"):
            raise RunSpecError(f"turbo {action} needs on or off")
        parts.append(Sym(value))
        if action == "virtual" and value == "on" and fps is not None:
            parts.append(int(fps))
    elif value is not None:
        raise RunSpecError(f"turbo {action} takes no value")
    return parts


def _plain(value: Any) -> Any:
    if isinstance(value, Sym):
        return value.name
    if (
        isinstance(value, list)
        and len(value) == 2
        and isinstance(value[0], Sym)
        and value[0].name == "float"
    ):
        try:
            return float(value[1])
        except (TypeError, ValueError):
            return str(value[1])
    if isinstance(value, list):
        return [_plain(v) for v in value]
    return value


def _target(raw: list[Any]) -> dict[str, Any]:
    if len(raw) != len(TARGET_FIELDS):
        raise ValueError(f"target record has {len(raw)} fields, expected {len(TARGET_FIELDS)}")
    record = dict(zip(TARGET_FIELDS, raw))
    out: dict[str, Any] = {}
    for field in TARGET_FIELDS:
        if field == "vars":
            out["vars"] = {str(name): _plain(v) for name, v in record["vars"]}
        elif field == "lists":
            out["lists"] = {str(name): _plain(items) for name, items in record["lists"]}
        else:
            out[field] = _plain(record[field])
    return out


def decode_run_reply(reply: Any) -> dict[str, Any]:
    """Turn the parsed ``#(#run ...)`` literal into a JSON-ready dict."""
    if not isinstance(reply, list) or not reply or reply[0] != Sym("run") or len(reply) != 8:
        raise ValueError("not a #run reply")
    _, rounds, wall, seeded, stopped, error, png, snaps = reply
    snapshots = []
    for snap in snaps:
        round_no, processes, targets = snap
        snapshots.append(
            {
                "round": round_no,
                "processes": processes,
                "targets": [_target(t) for t in targets],
            }
        )
    return {
        "rounds": rounds,
        "wall_ms": wall,
        "seeded": bool(seeded),
        "stopped_early": bool(stopped),
        "error": error,
        "png": png or "",
        "snapshots": snapshots,
    }


def _label(target: dict[str, Any], index: int) -> str:
    kind = "stage" if target.get("stage") else ("clone" if target.get("clone") else "sprite")
    return f"{kind} {target.get('name')!s} [#{index}]"


def _diff_targets(round_no: int, ta: list[dict[str, Any]], tb: list[dict[str, Any]]) -> list[str]:
    out: list[str] = []
    if len(ta) != len(tb):
        out.append(f"round {round_no}: {len(ta)} targets vs {len(tb)}")
    for index, (x, y) in enumerate(zip(ta, tb)):
        for field in TARGET_FIELDS:
            if field in ("vars", "lists"):
                for key in sorted(set(x[field]) | set(y[field])):
                    left, right = x[field].get(key), y[field].get(key)
                    if left != right:
                        out.append(
                            f"round {round_no}: {_label(x, index)} {field[:-1]} {key!r}: "
                            f"{left!r} vs {right!r}"
                        )
            elif x[field] != y[field]:
                out.append(
                    f"round {round_no}: {_label(x, index)} {field}: {x[field]!r} vs {y[field]!r}"
                )
    return out


def diff_runs(a: dict[str, Any], b: dict[str, Any], limit: int = 50) -> list[str]:
    """Differences between two decoded runs, snapshot by snapshot.

    Exact comparison: under the virtual clock with the same seed and keys an
    accurate faster tier must reproduce the reference exactly. At most
    ``limit`` lines are returned.
    """
    out: list[str] = []
    if a.get("rounds") != b.get("rounds"):
        out.append(f"rounds run: {a.get('rounds')} vs {b.get('rounds')}")
    a_snaps = {s["round"]: s for s in a.get("snapshots", [])}
    b_snaps = {s["round"]: s for s in b.get("snapshots", [])}
    for round_no in sorted(set(a_snaps) | set(b_snaps)):
        sa, sb = a_snaps.get(round_no), b_snaps.get(round_no)
        if sa is None or sb is None:
            out.append(f"round {round_no}: snapshot only in {'first' if sb is None else 'second'} run")
            continue
        if sa["processes"] != sb["processes"]:
            out.append(f"round {round_no}: running processes {sa['processes']} vs {sb['processes']}")
        out.extend(_diff_targets(round_no, sa["targets"], sb["targets"]))
    return out[:limit]


def summarize(run: dict[str, Any], fps: int) -> str:
    rounds = run.get("rounds") or 0
    wall = run.get("wall_ms") or 0
    sim_s = rounds / fps if fps else 0.0
    speed = f"{(sim_s * 1000 / wall):.1f}x real time" if wall else "instant"
    parts = [
        f"rounds={rounds}",
        f"simulated={sim_s:.2f}s",
        f"wall={wall}ms",
        speed,
        f"seeded={'yes' if run.get('seeded') else 'no'}",
    ]
    if run.get("stopped_early"):
        parts.append("stopped early (60 s wall limit)")
    if run.get("error"):
        parts.append(f"error={run['error']}")
    if run.get("png"):
        parts.append(f"png={run['png']}")
    return " ".join(parts)
