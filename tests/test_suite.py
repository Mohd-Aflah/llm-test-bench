"""Suite files: what is refused, and when two runs count as the same test."""

import re
from pathlib import Path

import pytest

from bench.cli import main
from bench.suite import Suite, SuiteError

ROOT = Path(__file__).parents[1]
HEAD = "name: x\nprompts: {a: b}\n"
CASE = "- {id: q, input: Add 2 and 2, check: {number: 4}}\n"


def write(tmp_path, cases, head=HEAD):
    path = tmp_path / "s.yaml"
    path.write_text(head + "cases:\n" + cases, encoding="utf-8")
    return path


@pytest.mark.parametrize(
    "second",
    [
        "- {id: r, input: i}",
        "- {id: r, check: {equals: a}}",
        "- {id: r, inptu: i, check: {equals: a}}",
        "- only some text",
    ],
)
def test_a_case_with_a_missing_or_misspelt_field_is_explained(tmp_path, capsys, second):
    path = write(tmp_path, CASE + second)
    with pytest.raises(SuiteError, match="Case 2 .*id, input and check"):
        Suite.load(path)
    assert main(["run", str(path), "--model", "local:x"]) == 2
    assert "Case 2 " in capsys.readouterr().err


def test_the_fingerprint_follows_the_tasks_and_their_rules(tmp_path):
    first = Suite.load(write(tmp_path, CASE))
    changes = [
        "- {id: r, input: Add 2 and 2, check: {number: 4}}\n",
        "- {id: q, input: Add 2 and 3, check: {number: 4}}\n",
        "- {id: q, input: Add 2 and 2, check: {number: 5}}\n",
        CASE + "- {id: r, input: i, check: {equals: a}}\n",
    ]
    prints = {Suite.load(write(tmp_path, cases)).fingerprint for cases in changes}
    assert len(prints) == 4
    assert first.fingerprint not in prints


def test_another_prompt_or_name_keeps_the_fingerprint(tmp_path):
    """Two prompts must stay comparable, or the tool could not say which one is better."""
    first = Suite.load(write(tmp_path, CASE))
    other = Suite.load(write(tmp_path, CASE, "name: y\nprompts: {c: d, e: f}\n"))
    assert other.fingerprint == first.fingerprint


def test_the_example_in_the_documentation_loads(tmp_path):
    text = (ROOT / "docs/DOCUMENTATION.md").read_text(encoding="utf-8")
    example = re.search(r"## Writing a suite\s+```yaml\n(.*?)```", text, re.DOTALL)[1]
    path = tmp_path / "example.yaml"
    path.write_text(example, encoding="utf-8")
    suite = Suite.load(path)
    assert [case.id for case in suite.cases] == ["refund-days"]
    assert suite.cases[0].check == {"contains": "5", "max_words": 30}
