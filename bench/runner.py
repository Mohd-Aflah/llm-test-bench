"""Running a suite and comparing two runs. Copyright (c) 2026 Mohammed Aflah. MIT Licence."""

import json
import re
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from .checks import mark
from .models import Model
from .stats import chance_of_luck, likely_range, percentile
from .suite import Suite

Run = dict[str, Any]


def run_suite(
    suite: Suite,
    model: Model,
    model_name: str,
    prompt_name: str,
    progress: Callable[[str], None] = lambda _: None,
) -> Run:
    if prompt_name not in suite.prompts:
        raise ValueError(f"The suite has no prompt called {prompt_name}. It has {', '.join(suite.prompts)}")
    results = []
    for case in suite.cases:
        row = {"id": case.id, "group": case.group, "input": case.input}
        try:
            reply = model.ask(suite.prompts[prompt_name], case.input, suite.max_tokens)
        except Exception as error:  # noqa: BLE001 - one failed call should not lose the rest of the run
            row |= {"passed": False, "problems": [f"call failed: {type(error).__name__}"], "error": True}
            row |= {"reply": "", "seconds": 0.0, "tokens_in": 0, "tokens_out": 0, "cost": 0.0}
        else:
            passed, problems = mark(reply.text, case.check)
            row |= {"passed": passed, "problems": problems, "error": False}
            row |= {"reply": reply.text, "seconds": round(reply.seconds, 3), "cost": reply.cost}
            row |= {"tokens_in": reply.tokens_in, "tokens_out": reply.tokens_out}
        results.append(row)
        progress(f"{'pass' if row['passed'] else 'FAIL'}  {case.id}  {'; '.join(row['problems'])}")
    return {
        "suite": suite.name,
        "fingerprint": suite.fingerprint,
        "model": model_name,
        "prompt": prompt_name,
        "prompt_text": suite.prompts[prompt_name],
        "when": datetime.now(UTC).isoformat(timespec="seconds"),
        "results": results,
    }


def summary(run: Run) -> dict[str, Any]:
    rows = run["results"]
    answered = [r for r in rows if not r["error"]]
    costs = [r["cost"] for r in answered]
    times = [r["seconds"] for r in answered]
    passed = sum(r["passed"] for r in rows)
    groups: dict[str, list[int]] = {}
    for row in rows:
        tally = groups.setdefault(row["group"], [0, 0])
        tally[0] += row["passed"]
        tally[1] += 1
    return {
        "passed": passed,
        "total": len(rows),
        "range": likely_range(passed, len(rows)),
        "errors": len(rows) - len(answered),
        "groups": groups,
        "seconds_middle": percentile(times, 0.5),
        "seconds_slow": percentile(times, 0.95),
        "cost": None if None in costs else sum(costs),
    }


def compare(before: Run, after: Run) -> dict[str, Any]:
    if before["fingerprint"] != after["fingerprint"]:
        raise ValueError("These runs used different questions or rules, so they cannot be compared")
    old = {r["id"]: r["passed"] for r in before["results"]}
    new = {r["id"]: r["passed"] for r in after["results"]}
    fixed = [i for i in new if new[i] and not old[i]]
    broken = [i for i in new if old[i] and not new[i]]
    luck = chance_of_luck(len(fixed), len(broken))
    if luck >= 0.05:
        verdict = "no clear difference"
    else:
        verdict = "better" if len(fixed) > len(broken) else "worse"
    return {"fixed": fixed, "broken": broken, "chance_of_luck": luck, "verdict": verdict}


def file_name(run: Run) -> str:
    model = re.split(r"[:/]", run["model"])[-1]
    return re.sub(r"[^a-z0-9.]+", "-", f"{run['suite']}-{model}-{run['prompt']}".lower()).strip("-") + ".json"


def save(run: Run, folder: Path) -> Path:
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / file_name(run)
    path.write_text(json.dumps(run, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return path


def load(path: str | Path) -> Run:
    return json.loads(Path(path).read_text(encoding="utf-8"))
