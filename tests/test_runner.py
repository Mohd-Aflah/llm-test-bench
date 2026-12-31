"""Summing up a run, comparing two runs, and what the command line says about them."""

from pathlib import Path
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from bench import api, cli
from bench.models import ClaudeModel, Reply
from bench.runner import compare, file_name, run_suite, save, summary
from bench.suite import Case, Suite


def row(id, passed, seconds=1.0, cost=0.0, group="Sums", error=False):
    return {"id": id, "group": group, "passed": passed, "seconds": seconds, "cost": cost, "error": error}


def run(rows, fingerprint="same", model="local:x/one", prompt="short"):
    return {
        "suite": "Office tasks",
        "fingerprint": fingerprint,
        "model": model,
        "prompt": prompt,
        "results": rows,
    }


def marks(passed, start=0):
    return [row(f"t{start + number}", mark) for number, mark in enumerate(passed)]


def test_summary_counts_by_kind_and_times_only_the_calls_that_answered():
    rows = [
        row("a", True, 1.0, 0.002),
        row("b", False, 3.0, 0.004),
        row("c", True, 2.0, 0.001, group="Rules"),
        row("d", False, 0.0, 0.0, group="Rules", error=True),
    ]
    s = summary(run(rows))
    assert (s["passed"], s["total"], s["errors"]) == (2, 4, 1)
    assert s["groups"] == {"Sums": [1, 2], "Rules": [1, 2]}
    # The failed call took no time. Counting its 0.0 would pull the typical time down to 1.5.
    assert s["seconds_middle"] == 2.0
    assert s["seconds_slow"] == pytest.approx(2.9)
    assert s["cost"] == pytest.approx(0.007)


def test_one_unknown_price_makes_the_whole_cost_unknown():
    assert summary(run([row("a", True, cost=0.002), row("b", True, cost=None)]))["cost"] is None
    assert summary(run([row("a", True, cost=None, error=True), row("b", True, cost=0.002)]))["cost"] == 0.002


def test_compare_lists_what_changed_and_ignores_what_did_not():
    before = run(marks([True, True, False, False, True]))
    after = run(marks([True, False, True, False, True]))
    change = compare(before, after)
    assert (change["fixed"], change["broken"]) == (["t2"], ["t1"])
    assert (change["chance_of_luck"], change["verdict"]) == (1, "no clear difference")


def test_a_difference_is_named_only_below_five_percent():
    """Five tasks gained and none lost is a 6% chance of luck. Six and none is 3%."""
    before = run(marks([False] * 6))
    assert compare(before, run(marks([True] * 5 + [False])))["verdict"] == "no clear difference"
    assert compare(before, run(marks([True] * 6)))["verdict"] == "better"
    assert compare(run(marks([True] * 6)), before)["verdict"] == "worse"


def test_a_failed_call_counts_as_a_wrong_answer():
    before = run(marks([True] * 6))
    rows = marks([False] * 6)
    for failed in rows:
        failed["error"] = True
    assert compare(before, run(rows))["broken"] == [f"t{number}" for number in range(6)]


def test_the_file_name_comes_from_suite_model_and_prompt():
    named = file_name(run([], model="local:Qwen/Qwen2.5-0.5B-Instruct", prompt="short"))
    assert named == "office-tasks-qwen2.5-0.5b-instruct-short.json"
    assert (Path("runs") / named).name == named
    odd = file_name(run([], model="claude:../../Up & Away", prompt="a/b\\c"))
    assert odd == "office-tasks-up-away-a-b-c.json"


class Echo:
    """Answers every task with the same text, at a known price."""

    def __init__(self, text="4", cost=0.001):
        self.text, self.cost, self.asked = text, cost, []

    def ask(self, prompt, text, max_tokens):
        self.asked.append((prompt, text, max_tokens))
        return Reply(self.text, 0.5, 10, 2, self.cost)


SUITE = Suite(
    "Small",
    {"short": "Do it.", "long": "Do it with care."},
    [Case("two", "Add 1 and 1", {"number": 2}), Case("four", "Add 2 and 2", {"number": 4}, "Sums")],
    max_tokens=30,
    fingerprint="abc",
)


def test_a_run_sends_the_chosen_prompt_and_the_limit_and_marks_each_reply():
    model = Echo()
    done = run_suite(SUITE, model, "local:x/echo", "long")
    assert model.asked == [("Do it with care.", "Add 1 and 1", 30), ("Do it with care.", "Add 2 and 2", 30)]
    assert [(r["id"], r["group"], r["passed"], r["problems"]) for r in done["results"]] == [
        ("two", "general", False, ["expected 2, got 4"]),
        ("four", "Sums", True, []),
    ]
    assert (done["fingerprint"], done["prompt"], done["prompt_text"]) == ("abc", "long", "Do it with care.")


def test_an_unknown_prompt_is_refused_before_any_call():
    model = Echo()
    with pytest.raises(ValueError, match="no prompt called polite. It has short, long"):
        run_suite(SUITE, model, "local:x/echo", "polite")
    assert model.asked == []


@pytest.fixture
def bench(tmp_path, monkeypatch):
    """The command line with a stand-in model, and a suite file to run."""
    monkeypatch.setattr(cli, "open_model", lambda name: Echo())
    path = tmp_path / "small.yaml"
    path.write_text(
        "name: Small\nprompts: {short: Do it., long: Do it with care.}\ncases:\n"
        "- {id: two, input: Add 1 and 1, check: {number: 2}}\n"
        "- {id: four, input: Add 2 and 2, check: {number: 4}}\n",
        encoding="utf-8",
    )
    return path


def test_the_command_line_runs_every_prompt_unless_one_is_chosen(bench, tmp_path, capsys):
    out = tmp_path / "out"
    assert cli.main(["run", str(bench), "--model", "local:x/echo", "--out", str(out)]) == 0
    assert sorted(p.name for p in out.iterdir()) == ["small-echo-long.json", "small-echo-short.json"]
    assert "1/2 passed (likely 9% to 91%), typical 0.5 s, slow 0.5 s, $0.0020" in capsys.readouterr().out
    only = tmp_path / "only"
    assert (
        cli.main(["run", str(bench), "--model", "local:x/echo", "--prompt", "long", "--out", str(only)]) == 0
    )
    assert [p.name for p in only.iterdir()] == ["small-echo-long.json"]


def test_the_command_line_explains_mistakes_and_exits_with_two(bench, tmp_path, capsys):
    assert cli.main(["run", str(bench), "--model", "local:x/echo", "--prompt", "polite"]) == 2
    assert "no prompt called polite" in capsys.readouterr().err
    assert cli.main(["run", str(tmp_path / "missing.yaml"), "--model", "local:x/echo"]) == 2
    assert cli.main(["compare", str(tmp_path / "a.json"), str(tmp_path / "b.json")]) == 2
    one = save(run(marks([True]), fingerprint="one"), tmp_path)
    other = save(run(marks([True]), fingerprint="other", prompt="long"), tmp_path)
    capsys.readouterr()
    assert cli.main(["compare", str(one), str(other), "--fail-if-worse"]) == 2
    assert "cannot be compared" in capsys.readouterr().err


def test_the_command_line_never_writes_a_small_chance_as_nothing(tmp_path, capsys):
    """Eleven tasks gained and none lost: luck would do that about 1 time in 1,000, not never."""
    before = save(run(marks([False] * 11), prompt="detailed"), tmp_path)
    after = save(run(marks([True] * 11)), tmp_path)
    assert cli.main(["compare", str(before), str(after)]) == 0
    said = capsys.readouterr().out
    assert "Verdict: better (luck alone would do this 0.098% of the time)" in said
    assert "0/11 passed (likely 0% to 26%)" in said
    assert "11/11 passed (likely 74% to 100%)" in said


@pytest.mark.parametrize(
    ("luck", "words"),
    [(1, "100%"), (0.8145, "81%"), (0.0127, "1.3%"), (2 / 2**11, "0.098%"), (2 / 2**20, "below 0.01%")],
)
def test_a_chance_is_written_with_two_digits(luck, words):
    assert cli.chance(luck) == words


def test_the_page_refuses_to_compare_runs_of_different_tasks(tmp_path, monkeypatch):
    monkeypatch.setattr(api, "RUNS", tmp_path)
    save(run(marks([True]), fingerprint="one"), tmp_path)
    save(run(marks([True]), fingerprint="other", prompt="long"), tmp_path)
    page = TestClient(api.app)
    names = {"before": "office-tasks-one-short", "after": "office-tasks-one-long"}
    refused = page.get("/api/compare", params=names)
    assert (refused.status_code, "cannot be compared" in refused.json()["detail"]) == (409, True)
    assert api.report(tmp_path)["comparisons"] == {}


def test_a_refusal_from_claude_is_marked_as_one():
    """A refusal can come with part of an answer. That part must not be marked."""
    message = SimpleNamespace(
        stop_reason="refusal",
        content=[SimpleNamespace(type="text", text="billing")],
        usage=SimpleNamespace(input_tokens=10, output_tokens=2),
    )
    sent = {}
    client = SimpleNamespace(messages=SimpleNamespace(create=lambda **call: sent.update(call) or message))
    reply = ClaudeModel("claude-haiku-5-5", client).ask("Sort it.", "I was charged twice.", 50)
    assert reply.text == "[declined to answer]"
    assert reply.cost == pytest.approx((10 * 0.10 + 2 * 0.50) / 1e6)
    assert (sent["model"], sent["system"], sent["messages"]) == (
        "claude-haiku-5-5",
        "Sort it.",
        [{"role": "user", "content": "I was charged twice."}],
    )
