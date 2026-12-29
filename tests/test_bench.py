import json
from pathlib import Path
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from bench import api
from bench.checks import mark, read_json
from bench.cli import main
from bench.models import ClaudeModel, Reply, open_model
from bench.runner import compare, load, run_suite, save, summary
from bench.stats import chance_of_luck, likely_range, percentile
from bench.suite import Suite, SuiteError

ROOT = Path(__file__).parents[1]


@pytest.mark.parametrize(
    ("reply", "rules", "passed"),
    [
        ("Billing.", {"equals": "billing"}, True),
        ("not spam", {"equals": "spam"}, False),
        ("10 x 45 = 450, so 450 rupees", {"number": 450}, True),
        ("The total is 4,300.", {"number": 4300}, True),
        ("450 split by 8", {"number": 450}, False),
        ("none", {"number": 1}, False),
        ('```json\n{"n": 5, "c": "Kochi"}\n```', {"json_fields": {"n": 5, "c": "kochi"}}, True),
        ('Here it is: {"n": 5}', {"json_fields": {"n": 5}}, False),
        ('{"ok": 1}', {"json_fields": {"ok": True}}, False),
        ("{}", {"json_fields": {"phone": None}}, True),
        ("[1]", {"json_fields": {"n": 1}}, False),
        ("I am sorry", {"excludes": "sorry"}, False),
        ("one two three", {"max_words": 2}, False),
        ("late by a day", {"contains": ["late", "day"], "max_words": 4}, True),
    ],
)
def test_marking(reply, rules, passed):
    assert mark(reply, rules)[0] is passed


def test_only_a_code_fence_is_forgiven_around_json():
    assert read_json('```\n{"a": 1}\n```') == {"a": 1}
    with pytest.raises(json.JSONDecodeError):
        read_json('{"a": 1} hope this helps')


def test_statistics_match_published_examples():
    assert likely_range(81, 263) == pytest.approx((0.2553, 0.3662), abs=5e-4)
    assert likely_range(0, 0) == (0, 1)
    assert chance_of_luck(1, 9) == pytest.approx(22 / 1024)
    assert chance_of_luck(0, 0) == 1
    assert chance_of_luck(3, 3) == 1
    assert percentile([4, 1, 3, 2], 0.5) == 2.5


class Fake:
    def __init__(self, wrong=()):
        self.wrong = wrong

    def ask(self, prompt, text, max_tokens):
        if "crash" in self.wrong and "Three invoices" in text:
            raise TimeoutError
        return Reply("Not stated." if self.wrong != "all" else "no idea", 1.0, 10, 2, 0.001)


@pytest.fixture
def suite():
    return Suite.load(ROOT / "suites/office-tasks.yaml")


def test_run_keeps_going_after_a_failed_call(suite):
    run = run_suite(suite, Fake(("crash",)), "fake", "short")
    s = summary(run)
    assert (s["passed"], s["total"], s["errors"]) == (2, 40, 1)
    assert s["cost"] == pytest.approx(0.039)
    assert sum(total for _, total in s["groups"].values()) == 40


def test_compare_and_gate(suite, tmp_path, capsys):
    good = run_suite(suite, Fake(), "good", "short")
    bad = json.loads(json.dumps(good))
    for row in good["results"][:12]:
        row["passed"] = True
    assert compare(good, bad)["verdict"] == "worse"
    assert compare(bad, good)["verdict"] == "better"
    assert compare(good, good)["verdict"] == "no clear difference"
    bad["model"] = "bad"
    a, b = str(save(good, tmp_path)), str(save(bad, tmp_path))
    assert main(["compare", a, b, "--fail-if-worse"]) == 1
    assert main(["compare", b, a, "--fail-if-worse"]) == 0
    assert load(a) == good
    bad["fingerprint"] = "other"
    with pytest.raises(ValueError, match="cannot be compared"):
        compare(good, bad)


def test_suite_mistakes_are_explained(tmp_path):
    def attempt(text):
        path = tmp_path / "s.yaml"
        path.write_text(text)
        with pytest.raises(SuiteError) as error:
            Suite.load(path)
        return str(error.value)

    head = "name: x\nprompts: {a: b}\ncases:\n"
    assert "used twice" in attempt(head + "- {id: q, input: i, check: {equals: a}}\n" * 2)
    assert "unknown checks" in attempt(head + "- {id: q, input: i, check: {equalz: a}}")
    assert "never fail" in attempt(head + "- {id: q, input: i, check: {}}")
    assert "needs 'cases'" in attempt("name: x\nprompts: {a: b}")


def test_claude_cost_and_unknown_price():
    message = SimpleNamespace(
        stop_reason="end_turn",
        content=[SimpleNamespace(type="thinking"), SimpleNamespace(type="text", text=" Kochi ")],
        usage=SimpleNamespace(input_tokens=1_000_000, output_tokens=100_000),
    )
    client = SimpleNamespace(messages=SimpleNamespace(create=lambda **_: message))
    reply = ClaudeModel("claude-opus-5-6", client).ask("p", "q", 50)
    assert (reply.text, reply.cost) == ("Kochi", pytest.approx(6.0))
    assert ClaudeModel("some-new-model", client).ask("p", "q", 50).cost is None
    with pytest.raises(ValueError, match="local:NAME"):
        open_model("gpt")


def test_api_and_export(suite, tmp_path, monkeypatch):
    runs = tmp_path / "runs"
    monkeypatch.setattr(api, "RUNS", runs)
    save(run_suite(suite, Fake(), "local:x/fake", "short"), runs)
    save(run_suite(suite, Fake("all"), "local:x/fake", "detailed"), runs)
    client = TestClient(api.app)
    report = client.get("/api/report").json()
    assert [r["name"] for r in report["runs"]] == ["office-tasks-fake-detailed", "office-tasks-fake-short"]
    assert len(report["comparisons"]) == 2
    names = {"before": "office-tasks-fake-short", "after": "office-tasks-fake-detailed"}
    broken = ["rule-missing-price", "rule-missing-ceo"]
    assert client.get("/api/compare", params=names).json()["broken"] == broken
    assert client.get("/api/compare", params={**names, "after": "../../pyproject"}).status_code == 404
    out = tmp_path / "site/report.json"
    assert main(["export", str(out), "--runs", str(runs)]) == 0
    assert json.loads(out.read_text(encoding="utf-8")) == report
