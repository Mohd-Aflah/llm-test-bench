"""Rules that decide whether a reply passes. Copyright (c) 2026 Mohammed Aflah. MIT Licence.

Every rule is ordinary code, so the same reply always gets the same mark.
"""

import json
import re
from collections.abc import Callable
from typing import Any

Result = tuple[bool, str]  # passed, and the reason when it did not


def _plain(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip().strip(".\"'").casefold()


def equals(reply: str, want: str | list[str]) -> Result:
    accepted = [want] if isinstance(want, str) else want
    ok = _plain(reply) in {_plain(w) for w in accepted}
    return ok, f"expected exactly {' or '.join(accepted)}"


def contains(reply: str, want: str | list[str]) -> Result:
    missing = [w for w in ([want] if isinstance(want, str) else want) if _plain(w) not in _plain(reply)]
    return not missing, f"missing {', '.join(missing)}"


def excludes(reply: str, banned: str | list[str]) -> Result:
    found = [w for w in ([banned] if isinstance(banned, str) else banned) if _plain(w) in _plain(reply)]
    return not found, f"should not say {', '.join(found)}"


def matches(reply: str, pattern: str) -> Result:
    return re.search(pattern, reply) is not None, f"does not match {pattern}"


def number(reply: str, want: float) -> Result:
    """The last number in the reply must be the answer, so working shown before it is allowed."""
    found = re.findall(r"-?\d[\d,]*(?:\.\d+)?", reply)
    if not found:
        return False, "no number in the reply"
    last = float(found[-1].replace(",", ""))
    return abs(last - want) <= max(1e-6, abs(want) * 1e-6), f"expected {want:g}, got {last:g}"


def max_words(reply: str, limit: int) -> Result:
    count = len(reply.split())
    return count <= limit, f"{count} words, limit {limit}"


def read_json(reply: str) -> Any:
    """Reads JSON, allowing only the code fence that many models add."""
    fenced = re.fullmatch(r"\s*```(?:json)?\s*(.*?)\s*```\s*", reply, re.DOTALL)
    return json.loads(fenced.group(1) if fenced else reply)


def json_fields(reply: str, want: dict[str, Any]) -> Result:
    try:
        data = read_json(reply)
    except json.JSONDecodeError:
        return False, "not valid JSON"
    if not isinstance(data, dict):
        return False, "not a JSON object"
    wrong = [k for k, v in want.items() if not _same(data.get(k), v)]
    return not wrong, f"wrong value for {', '.join(wrong)}"


def _same(got: Any, want: Any) -> bool:
    if isinstance(got, bool) or isinstance(want, bool):
        return got is want
    if isinstance(got, str) and isinstance(want, str):
        return _plain(got) == _plain(want)
    return got == want


CHECKS: dict[str, Callable[[str, Any], Result]] = {
    "equals": equals,
    "contains": contains,
    "excludes": excludes,
    "matches": matches,
    "number": number,
    "max_words": max_words,
    "json_fields": json_fields,
}


def mark(reply: str, rules: dict[str, Any]) -> tuple[bool, list[str]]:
    """Applies every rule. The reply passes only if all of them do."""
    problems = []
    for name, want in rules.items():
        passed, reason = CHECKS[name](reply, want)
        if not passed:
            problems.append(reason)
    return not problems, problems
