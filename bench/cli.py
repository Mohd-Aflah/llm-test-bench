"""The command line. Copyright (c) 2026 Mohammed Aflah. MIT Licence."""

import argparse
import json
import sys
from pathlib import Path

from .models import open_model
from .runner import compare, load, run_suite, save, summary
from .suite import Suite


def describe(run: dict) -> str:
    s = summary(run)
    low, high = s["range"]
    cost = "price unknown" if s["cost"] is None else f"${s['cost']:.4f}"
    return (
        f"{run['model']} with '{run['prompt']}': {s['passed']}/{s['total']} passed "
        f"(likely {low:.0%} to {high:.0%}), typical {s['seconds_middle']:.1f} s, slow {s['seconds_slow']:.1f} s, {cost}"
    )


def chance(luck: float) -> str:
    """Two digits are enough, and a very small chance is never written as 0."""
    return "below 0.01%" if luck < 0.0001 else f"{float(f'{luck * 100:.2g}'):g}%"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="bench", description="Compare language models and prompts.")
    commands = parser.add_subparsers(dest="command", required=True)

    run = commands.add_parser("run", help="run a suite and save the result")
    run.add_argument("suite")
    run.add_argument("--model", required=True, help="local:NAME or claude:NAME")
    run.add_argument(
        "--prompt", action="append", help="which prompt to use; repeat for several (default: all)"
    )
    run.add_argument("--out", default="runs", type=Path)

    diff = commands.add_parser("compare", help="compare two saved runs")
    diff.add_argument("before")
    diff.add_argument("after")
    diff.add_argument(
        "--fail-if-worse", action="store_true", help="exit with 1 when the second run is clearly worse"
    )

    export = commands.add_parser(
        "export", help="write the dashboard's data to a file, for a site with no server"
    )
    export.add_argument("file", type=Path)
    export.add_argument("--runs", default="runs", type=Path)

    serve = commands.add_parser("serve", help="start the web API")
    serve.add_argument("--port", default=8000, type=int)
    args = parser.parse_args(argv)

    try:
        if args.command == "run":
            suite = Suite.load(args.suite)
            model = open_model(args.model)
            for prompt in args.prompt or suite.prompts:
                result = run_suite(suite, model, args.model, prompt, print)
                print(describe(result), "saved to", save(result, args.out), flush=True)
        elif args.command == "compare":
            before, after = load(args.before), load(args.after)
            change = compare(before, after)
            print(describe(before), describe(after), sep="\n")
            print(f"Fixed: {', '.join(change['fixed']) or 'none'}")
            print(f"Broken: {', '.join(change['broken']) or 'none'}")
            luck = chance(change["chance_of_luck"])
            print(f"Verdict: {change['verdict']} (luck alone would do this {luck} of the time)")
            return int(args.fail_if_worse and change["verdict"] == "worse")
        elif args.command == "export":
            from .api import report

            args.file.parent.mkdir(parents=True, exist_ok=True)
            args.file.write_text(json.dumps(report(args.runs), ensure_ascii=False), encoding="utf-8")
        else:
            import uvicorn

            uvicorn.run("bench.api:app", host="127.0.0.1", port=args.port)
    except (ValueError, OSError) as error:
        print(error, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
