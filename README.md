# LLM Test Bench

Which language model and prompt should you use? This gives each one the same 40 office tasks, marks every reply by fixed rules, and says whether the winner really is better or was just lucky.

![Three models and two prompts, with the likely range of each](docs/pictures/results.png)

**Live:** https://testbench.aflah.xyz/ · **Documentation:** https://testbench.aflah.xyz/documentation/ · **Paper:** [docs/PAPER.md](docs/PAPER.md)

| Every task and reply with its mark | Two runs compared, dark theme | Documentation in the site |
|---|---|---|
| ![Every task and reply with its mark](docs/pictures/cases.png) | ![Two runs compared, dark theme](docs/pictures/compare-dark.png) | ![Documentation in the site](docs/pictures/documentation.png) |

## Features

- Compares models and prompts on quality, speed and cost
- Marks replies with ordinary code, not with another model, so the same reply always gets the same mark
- Tells a real difference from luck, using an exact paired test
- Shows every task, reply and reason for failing
- Runs open models on your own computer, or Claude through its API
- Can stop a release: `bench compare old.json new.json --fail-if-worse` exits with an error when quality drops

## Run it

The [live demo](https://testbench.aflah.xyz/) shows the saved results.

To test models yourself, you need Python 3.11 or newer:

```bash
pip install -e .[local]
bench run suites/office-tasks.yaml --model local:Qwen/Qwen2.5-0.5B-Instruct
bench compare runs/office-tasks-qwen2.5-0.5b-instruct-short.json runs/office-tasks-qwen2.5-0.5b-instruct-detailed.json
```

To test a Claude model, which costs money:

```bash
pip install -e .[claude]
ant auth login   # or set ANTHROPIC_API_KEY, ant CLI: https://platform.claude.com/docs/en/cli-sdks-libraries/cli/quickstart
bench run suites/office-tasks.yaml --model claude:claude-opus-5-6
```

To open the dashboard on your own results, you also need Node.js 20 or newer:

```bash
cd web && npm install && npm run build && cd ..
bench serve
```

Then open http://localhost:8000.

## Results

40 tasks for each row, run on GitHub on 29 December 2026. The range is where the true pass rate probably lies (95%).

| Model | Prompt | Passed | Likely range | Typical time |
|---|---|---|---|---|
| Qwen2.5 1.5B | short | **34 of 40** | 71% to 93% | 2.7 s |
| Qwen2.5 1.5B | detailed | 23 of 40 | 42% to 71% | 2.0 s |
| Qwen2.5 0.5B | short | 21 of 40 | 37% to 67% | 0.7 s |
| SmolLM2 1.7B | short | 19 of 40 | 33% to 63% | 2.3 s |
| SmolLM2 1.7B | detailed | 19 of 40 | 33% to 63% | 2.1 s |
| Qwen2.5 0.5B | detailed | 10 of 40 | 14% to 40% | 1.2 s |

- **The longer prompt made both Qwen models worse.** It tells the model to say "Not stated" when a fact is missing, and the 1.5B model then said so for sums it could do. With the short prompt it passed 11 more tasks and lost none. Luck alone would do that about 1 time in 1,000.
- **The biggest model did not win.** SmolLM2 has 1.7 billion parameters and Qwen2.5 1.5 billion. With the short prompt, Qwen passed 16 tasks that SmolLM2 failed, and SmolLM2 passed 1 that Qwen failed.
- **Many gaps mean nothing.** 34 against 19 is a real difference. 21 against 19 is not.

## Test it

```bash
pip install -e .[dev]
pytest
cd web && npm install && npm test
```

## How it works

![Architecture of LLM Test Bench](docs/architecture.svg)

1. A suite is a YAML file with prompts, tasks and the rules each reply must meet.
2. Every model gets every task. Local models always pick the likeliest word, so a run can be repeated.
3. Each reply is checked by rules such as exact text, the final number, JSON fields or a word limit.
4. Two runs are compared on the tasks where they differ, with McNemar's exact test. Below a 5% chance of luck, the change is called better or worse. Otherwise it says there is no clear difference.

GitHub runs the models again whenever the tasks change, and saves the results in `runs`.

## Limits

- 40 tasks can only show large differences. A gap of 3 or 4 tasks usually proves nothing
- Comparing many pairs raises the chance that one looks better by luck
- The tasks are short, in English and written by me, so test your own work before choosing a model
- Fixed rules suit answers that can be checked. They cannot judge tone or good writing
- Times come from a shared GitHub computer with no graphics card, so only compare them with each other
- The Claude connection is tested against a stand-in and has not been run with a real API key
- Prices are typed into `bench/models.py` and can go out of date
- The default Claude model, Claude Opus 5.6, needs 30-day data retention on the API account

## Documentation

| Page | What it answers |
|---|---|
| [Overview](https://testbench.aflah.xyz/documentation/overview/) | What the test bench does and how a reply is marked. |
| [Run it](https://testbench.aflah.xyz/documentation/run/) | Test open models on your own computer, or Claude through its API. |
| [Write a suite](https://testbench.aflah.xyz/documentation/suite/) | Put your own tasks, prompts and marking rules in one file. |
| [Results](https://testbench.aflah.xyz/documentation/results/) | Three models and two prompts on 40 tasks, what the numbers mean, and one correction. |
| [Comparing two runs](https://testbench.aflah.xyz/documentation/comparing/) | How the tool tells a real difference from luck. |
| [Code and tests](https://testbench.aflah.xyz/documentation/code/) | Where everything is and how to test it. |
| [Limits and licence](https://testbench.aflah.xyz/documentation/limits/) | What the results do not show, and whose work is used. |
| [Research paper](https://testbench.aflah.xyz/documentation/paper/) | Question, method, data, results, failures and references. |

The pages are built from this file and [docs/DOCUMENTATION.md](docs/DOCUMENTATION.md) by `node site/build.mjs`, and the tests fail when they are out of date.

## Credits

- Typeface [Public Sans](https://github.com/uswds/public-sans), SIL Open Font Licence, and icons from [Phosphor](https://phosphoricons.com), MIT
- [Qwen2.5](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct) by Alibaba Cloud, Apache 2.0
- [SmolLM2](https://huggingface.co/HuggingFaceTB/SmolLM2-1.7B-Instruct) by Hugging Face, Apache 2.0
- [Transformers](https://github.com/huggingface/transformers), [PyTorch](https://pytorch.org), [FastAPI](https://fastapi.tiangolo.com) and [React](https://react.dev)
- All tasks, names and messages are invented

## Support

Questions or bugs: [support@aflah.xyz](mailto:support@aflah.xyz)

## Licence and copyright

Copyright © 2026 Mohammed Aflah ([aflah.xyz](https://aflah.xyz)). Released under the [MIT Licence](LICENSE). Third-party parts keep their own licences.
