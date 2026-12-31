"""Loading test suites. Copyright (c) 2026 Mohammed Aflah. MIT Licence."""

import hashlib
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from .checks import CHECKS


class SuiteError(ValueError):
    """The suite file has a mistake that its author can fix."""


@dataclass(frozen=True)
class Case:
    id: str
    input: str
    check: dict[str, Any]
    group: str = "general"


@dataclass(frozen=True)
class Suite:
    name: str
    prompts: dict[str, str]
    cases: list[Case]
    max_tokens: int = 200
    fingerprint: str = field(default="", compare=False)

    @staticmethod
    def load(path: str | Path) -> "Suite":
        try:
            data = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
        except yaml.YAMLError as error:
            raise SuiteError(f"{path} is not valid YAML: {error}") from error
        for key in ("name", "prompts", "cases"):
            if not isinstance(data, dict) or not data.get(key):
                raise SuiteError(f"{path} needs '{key}'")

        cases = []
        for number, case in enumerate(data["cases"], 1):
            try:
                cases.append(Case(**case))
            except TypeError as error:
                raise SuiteError(
                    f"Case {number} in {path} needs id, input and check, and may have group, but nothing else"
                ) from error
        ids = [c.id for c in cases]
        if repeated := {i for i in ids if ids.count(i) > 1}:
            raise SuiteError(f"These case ids are used twice: {', '.join(sorted(repeated))}")
        for case in cases:
            if not case.check:
                raise SuiteError(f"Case {case.id} has no check, so it could never fail")
            if unknown := set(case.check) - set(CHECKS):
                raise SuiteError(f"Case {case.id} uses unknown checks: {', '.join(sorted(unknown))}")

        # Runs are only comparable when the questions and rules were the same.
        content = json.dumps([[c.id, c.input, c.check] for c in cases], sort_keys=True, ensure_ascii=False)
        return Suite(
            data["name"],
            data["prompts"],
            cases,
            data.get("max_tokens", 200),
            hashlib.sha256(content.encode()).hexdigest()[:12],
        )
