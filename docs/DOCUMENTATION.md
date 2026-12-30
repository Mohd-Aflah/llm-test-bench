# LLM Test Bench: documentation

## Files

| File | Purpose |
|---|---|
| `suites/office-tasks.yaml` | The 40 tasks, two prompts and the marking rules |
| `bench/checks.py` | The rules |
| `bench/stats.py` | Likely ranges and the luck test |
| `bench/models.py` | Local and Claude models |
| `bench/runner.py` | Runs a suite, sums it up and compares runs |
| `bench/api.py` | Read-only web API |
| `web/` | The React dashboard |
| `site/` | The menu, the page settings and the builder of the documentation pages |
| `docs/PAPER.md` | The research paper: question, method, data, results, limits and references |

## Writing a suite

```yaml
name: Support replies
prompts:
  current: Answer the customer.
cases:
  - id: refund-days
    group: Refunds
    input: How long do refunds take? Policy, 5 working days.
    check: {contains: "5", max_words: 30}
```

A reply passes only when it meets every rule.

| Rule | Passes when |
|---|---|
| `equals` | The reply is this text, or one of a list. Capitals, outer quotes and a final full stop are ignored |
| `contains`, `excludes` | It has, or does not have, these words |
| `matches` | It fits this regular expression |
| `number` | The last number in the reply is this one |
| `max_words` | It is no longer than this |
| `json_fields` | It is a JSON object with these values. A code fence around it is allowed |

## Why a paired test

Both runs answer the same tasks. Tasks that both pass or both fail say nothing about which is better, so only the others count. If two versions were equally good, each of those would be a coin toss. The test asks how often coin tosses would come out this uneven.

Runs made with different tasks or rules have different fingerprints, and the tool refuses to compare them.

## Safety

The server only reads results and listens on your own computer. It has no login, so do not put it on a public address with private results.

## A correction

In the first run some right answers were marked wrong. One task did not say that the order number had to be a number, a length limit cut off longer working, and in "6,800 rupees after a 15 percent discount" the last number is not the answer. The wording of 11 tasks and the length limit were corrected, and every model was run again on the corrected tasks. The first results are in the Git history and are not used here.

## Support

support@aflah.xyz

Copyright © 2026 Mohammed Aflah
