"""The project-type context packs: indexed, routed, and with valid examples.

Every pack with change-set examples is replayed through the real
validate/compile path (``tools/validate_packs.py``), so a pack can never teach
the model a change set the bridge would reject.  The index checks keep the
pack directory, the two core guides and the eager router in step.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest

from harness.changeset import compile_changeset
from harness.context import ProjectContext
from harness.context_doc import (
    available_context_packs,
    load_context_doc,
    load_context_pack,
    reset_context_doc_cache,
)
from harness.eager import _PACK_PATTERNS, _PACK_PRIORITY, suggest_packs
from harness.lints import lint_changeset
from harness.validator import validate_changeset

_REPO_ROOT = Path(__file__).resolve().parents[2]
_TOOLS_DIR = _REPO_ROOT / "tools"

PROJECT_TYPE_PACKS = (
    "animation",
    "board-puzzle",
    "clicker-idle",
    "dialogue-story",
    "dress-up",
    "maze-topdown",
    "music",
    "paint-art",
    "quiz",
    "racing",
    "shooter-arcade",
    "simulation",
    "typing-reaction",
    "ui-tools",
    "virtual-pet",
)


def _load_tool(name: str):
    path = _TOOLS_DIR / f"{name}.py"
    spec = importlib.util.spec_from_file_location(f"pack_tool_{name}", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    try:
        spec.loader.exec_module(module)
    finally:
        sys.modules.pop(spec.name, None)
    return module


validate_packs = _load_tool("validate_packs")
EXAMPLE_PACKS = sorted(validate_packs.pe.PACKS)


@pytest.mark.parametrize("pack", EXAMPLE_PACKS)
def test_pack_examples_validate_and_compile(pack):
    changeset, twins = validate_packs.pack_changes(pack)
    assert twins, f"{pack} has no examples"
    issues = validate_changeset(changeset, ProjectContext.demo())
    assert not issues, [str(issue) for issue in issues]
    compile_changeset(changeset, ProjectContext.demo())


@pytest.mark.parametrize("pack", PROJECT_TYPE_PACKS)
def test_project_type_pack_examples_are_lint_clean(pack):
    changeset, _ = validate_packs.pack_changes(pack)
    assert lint_changeset(changeset, ProjectContext.demo()) == []


@pytest.mark.parametrize("pack", PROJECT_TYPE_PACKS)
def test_project_type_pack_is_indexed_everywhere(pack):
    reset_context_doc_cache()
    packs = available_context_packs()
    assert pack in packs and packs[pack], f"{pack} needs a '> Use when:' line"
    assert pack in validate_packs.pe.PACKS
    assert f"`{pack}`" in load_context_doc()
    dsl_doc = (_REPO_ROOT / "SCRATCH_AI_DSL_CONTEXT.md").read_text(encoding="utf-8")
    assert f"`{pack}`" in dsl_doc
    readme = (_REPO_ROOT / "context" / "README.md").read_text(encoding="utf-8")
    assert f"`{pack}.md`" in readme
    # Both dialects render: python for dsl mode, the generated twins for json.
    assert "```python" in load_context_pack(pack, generator="dsl")
    assert "```json" in load_context_pack(pack, generator="json")


def test_every_pack_is_routable():
    reset_context_doc_cache()
    names = set(available_context_packs())
    assert names <= set(_PACK_PRIORITY)
    assert set(_PACK_PATTERNS) == set(_PACK_PRIORITY)


@pytest.mark.parametrize(
    "request_text, expected",
    [
        ("a maze game where a mouse finds the exit", "maze-topdown"),
        ("make tic tac toe", "board-puzzle"),
        ("a memory matching cards game", "board-puzzle"),
        ("a cookie clicker with upgrades", "clicker-idle"),
        ("a space shooter with waves of enemies", "shooter-arcade"),
        ("a top down racing game with laps", "racing"),
        ("a typing speed test", "typing-reaction"),
        ("whack a mole", "typing-reaction"),
        ("make an animation of two characters dancing", "animation"),
        ("an interactive choose your own adventure story", "dialogue-story"),
        ("a quiz about animals with 5 questions", "quiz"),
        ("make a piano I can play", "music"),
        ("a drum beat maker", "music"),
        ("a paint program with a colour palette", "paint-art"),
        ("draw a spirograph", "paint-art"),
        ("a solar system simulation", "simulation"),
        ("predator prey ecosystem", "simulation"),
        ("a virtual pet dog I can feed", "virtual-pet"),
        ("a calculator app", "ui-tools"),
        ("drag and drop the fruit into the basket", "ui-tools"),
        ("a dress up game with hats", "dress-up"),
        ("make a character creator", "dress-up"),
    ],
)
def test_project_type_requests_route_to_their_pack(request_text, expected):
    picked = suggest_packs(request_text, available_context_packs())
    assert picked and picked[0] == expected, picked


@pytest.mark.parametrize(
    "request_text",
    [
        "Draw a square",
        "make the cat move 10 steps",
        "rotate the arrow 15 degrees",
        "change the backdrop to the beach",
        "a fish tank with 5 fish swimming",
    ],
)
def test_plain_requests_pick_no_project_type_pack(request_text):
    picked = suggest_packs(request_text, available_context_packs())
    assert not set(picked) & set(PROJECT_TYPE_PACKS), picked


@pytest.mark.parametrize(
    "request_text", ["a 10 question quiz", "a race with 3 laps", "play 8 notes"]
)
def test_counted_units_do_not_route_to_clones(request_text):
    assert "clones" not in suggest_packs(request_text, available_context_packs())
