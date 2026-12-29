"""Read-only web API for the dashboard. Copyright (c) 2026 Mohammed Aflah. MIT Licence."""

import os
from itertools import permutations
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles

from .runner import compare, load, summary

RUNS = Path(os.environ.get("BENCH_RUNS", "runs"))
app = FastAPI(title="LLM Test Bench", version="1.0.0")


def report(folder: Path) -> dict:
    """Everything the dashboard shows. Runs are only paired when they used the same questions and rules."""
    runs = [{"name": p.stem, **load(p)} for p in sorted(folder.glob("*.json"))]
    pairs = {
        f"{a['name']}|{b['name']}": compare(a, b)
        for a, b in permutations(runs, 2)
        if a["fingerprint"] == b["fingerprint"]
    }
    return {"runs": [{**run, "summary": summary(run)} for run in runs], "comparisons": pairs}


@app.get("/api/report")
def get_report() -> dict:
    return report(RUNS)


@app.get("/api/compare")
def compare_runs(before: str, after: str) -> dict:
    """Only names found by listing the folder can be opened, so a request cannot reach other files."""
    known = {p.stem: p for p in RUNS.glob("*.json")}
    if before not in known or after not in known:
        raise HTTPException(404, "No run has that name")
    try:
        return compare(load(known[before]), load(known[after]))
    except ValueError as error:
        raise HTTPException(409, str(error)) from error


if Path("web/dist").is_dir():
    app.mount("/", StaticFiles(directory="web/dist", html=True))
