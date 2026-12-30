# Better or just lucky? A paired test for choosing a small language model and a prompt

Mohammed Aflah, 2026. Technical report, not peer reviewed.

## Abstract

Teams often pick a language model or a prompt after trying a few examples. With few examples the winner may be ahead by luck. This report describes a small test bench that gives every candidate the same tasks, marks each reply by fixed rules in ordinary code, and compares two candidates only on the tasks where they differ, with McNemar's exact test. It was used on three open models and two prompts with 40 office tasks. Qwen2.5 1.5B with a one-line prompt passed 34 of 40 (95% range 71 to 93%). The larger SmolLM2 1.7B passed 19 with the same prompt, and the difference is clear (p = 0.0003). A more detailed prompt made both Qwen models worse: the 1.5B model lost 11 tasks and gained none (p = 0.001). SmolLM2 did not change in total. The same tests also show that many gaps prove nothing: 21 against 19 passes gives p = 0.81. Forty short English tasks written by one person say little about other work. The contribution is the method and its honest reading, not a ranking of models.

## Introduction

Small open language models run on an ordinary computer and cost nothing per call. Which one should be used, and with which prompt? Public rankings answer this for general tests, not for the work at hand. The practical way is to write down one's own tasks and try them.

Two mistakes are easy to make. The first is to mark replies by feeling, so the same reply can get a different mark on another day. The second is to trust a small gap. With 40 tasks, two equally good candidates will rarely have the same score.

This report asks:

1. Which of three small models does best on simple office tasks?
2. Does a longer, more careful prompt help?
3. Which of the gaps are larger than luck explains?

All methods used are known. The project puts them into one tool that refuses unfair comparisons and says "no clear difference" when that is the result.

## Related work

HELM showed the value of testing many models under the same conditions and on more than one measure [1]. IFEval uses instructions that a program can check, such as a limit on words [2]. The rules here follow the same idea. Another way is to let a strong model judge the replies. Zheng et al. study this and describe its biases [3]. It was not used here, because the tasks have answers that code can check.

McNemar described the test for two proportions measured on the same subjects [4]. Dietterich recommended it for comparing two classifiers that can be run only once [5], and Dror et al. discuss the choice of significance tests for language tasks [6]. Miller argues that evaluations of language models should report error bars and use paired differences [7].

That small changes in a prompt can change results strongly is known from Sclar et al., who varied only the formatting [8].

## Data

The suite `suites/office-tasks.yaml` holds 40 tasks in four groups of ten.

| Group | Example of what is asked |
|---|---|
| Extract facts | Return the order number and city from a message as JSON |
| Sort messages | Choose one of billing, delivery, technical |
| Do sums | The price of a desk after a discount |
| Follow rules | At most 12 words, or say "Not stated" when a fact is missing |

All tasks, names and messages were written for this project and are invented. They are in English. The file is under the MIT licence of the repository. There is no split into training and test parts, since nothing is trained. The tasks were not kept secret from the author, who also wrote the prompts.

The two prompts are:

- **short:** "Do what the user asks."
- **detailed:** five sentences. They ask for the answer only, for JSON with exactly the named fields, for one item from a list, and for the reply "Not stated" when the text does not contain the answer.

## Method

**Marking.** Each task has one or more rules, and a reply passes only if it meets all of them.

| Rule | Passes when |
|---|---|
| `equals` | The reply is this text. Capitals, outer quotes and a final full stop are ignored |
| `contains`, `excludes` | It has, or does not have, these words |
| `matches` | It fits a regular expression |
| `number` | The last number in the reply is the answer, so working may come before it |
| `max_words` | It is no longer than this |
| `json_fields` | It is a JSON object with these values. A code fence around it is allowed |

**Range of a pass rate.** The 95% Wilson range [9] for k passes in n tasks, with p = k / n and z = 1.96:

```
( p + z^2/(2n)  +-  z * sqrt( p(1-p)/n + z^2/(4n^2) ) ) / ( 1 + z^2/n )
```

**Comparing two runs.** Let b be the number of tasks that only the first run passes, and c the number that only the second passes. If both were equally good, each such task would be a fair coin toss. With m = b + c,

```
p = min( 1, 2 * sum over k = 0 .. min(b, c) of C(m, k) / 2^m )
```

Below 0.05 the tool says "better" or "worse", otherwise "no clear difference". Tasks that both pass or both fail do not count.

**Fingerprint.** A hash over the tasks and rules is stored with each run. Runs with different fingerprints are not compared.

## Experiments

| Item | Setting |
|---|---|
| Models | Qwen2.5 0.5B Instruct and 1.5B Instruct [10], SmolLM2 1.7B Instruct [11] |
| Software | Transformers [12] on PyTorch, 32-bit numbers, no graphics card |
| Choice of words | Always the likeliest token, no repetition penalty |
| Longest reply | 400 tokens. No reply reached it |
| Computer | GitHub runner, one model per job |
| Date | 29 December 2026 |

Three models with two prompts give six runs and 240 replies. No call failed. The two prompts also serve as each other's baseline: the short one is the simplest prompt that makes sense.

**A correction before these runs.** In the first run some right answers were marked wrong. One task did not say that the order number had to be a number, a length limit cut off longer working, and in one sum the last number in a right reply was not the answer. The wording of 11 tasks and the length limit were changed, and all models were run again on the new tasks. The first results are not used here.

## Results

**All six runs**

| Model | Prompt | Passed | 95% range | Middle time |
|---|---|---|---|---|
| Qwen2.5 1.5B | short | 34 of 40 | 71 to 93% | 2.7 s |
| Qwen2.5 1.5B | detailed | 23 of 40 | 42 to 71% | 2.0 s |
| Qwen2.5 0.5B | short | 21 of 40 | 37 to 67% | 0.7 s |
| SmolLM2 1.7B | short | 19 of 40 | 33 to 63% | 2.3 s |
| SmolLM2 1.7B | detailed | 19 of 40 | 33 to 63% | 2.1 s |
| Qwen2.5 0.5B | detailed | 10 of 40 | 14 to 40% | 1.2 s |

**Passes by group, out of 10**

| Model | Prompt | Extract | Sort | Sums | Rules |
|---|---|---|---|---|---|
| Qwen2.5 1.5B | short | 9 | 8 | 8 | 9 |
| Qwen2.5 1.5B | detailed | 9 | 5 | 1 | 8 |
| Qwen2.5 0.5B | short | 7 | 5 | 2 | 7 |
| Qwen2.5 0.5B | detailed | 5 | 1 | 0 | 4 |
| SmolLM2 1.7B | short | 7 | 3 | 5 | 4 |
| SmolLM2 1.7B | detailed | 8 | 3 | 1 | 7 |

![The six runs with their ranges, as the site shows them](pictures/results.png)

**Selected comparisons**

| First | Second | Only first passes | Only second passes | p |
|---|---|---|---|---|
| Qwen 1.5B short | Qwen 1.5B detailed | 11 | 0 | 0.001 |
| Qwen 0.5B short | Qwen 0.5B detailed | 14 | 3 | 0.013 |
| SmolLM2 short | SmolLM2 detailed | 5 | 5 | 1.0 |
| Qwen 1.5B short | SmolLM2 short | 16 | 1 | 0.0003 |
| Qwen 1.5B short | Qwen 0.5B short | 15 | 2 | 0.002 |
| Qwen 0.5B short | SmolLM2 short | 10 | 8 | 0.81 |

Six runs give 15 possible pairs. Eight have p below 0.05. With the strict Bonferroni limit of 0.05 / 15 = 0.0033, six remain. The effect of the prompt on the 0.5B model is not among them, while the effect on the 1.5B model is.

**Where the detailed prompt fails.** With it, the 1.5B model answered "Not stated" to six of the ten sums, although each task contains all the numbers. For three other sums it gave a wrong number. In total it wrote 263 tokens with the detailed prompt and 893 with the short one.

## Discussion

The detailed prompt was meant to help, and its instructions are sensible one by one. Two of them seem to have hurt. The permission to say "Not stated" was used for sums that could be solved. The order to give only the answer removed the working that the model wrote with the short prompt. The replies fit both explanations, but the parts of the prompt were not tested one at a time, so the shares are unknown.

For SmolLM2 the total hid a change. It passed four fewer sums, but three more tasks on following rules and one more on extraction. A look at the groups is therefore worth more than the total, though ten tasks per group are too few for a test.

The model with the most parameters did not win. This holds for these two families, this size and these tasks. It is no statement about the models in general, and both have newer versions or larger sisters.

The practical lesson is about reading. A table with 21 against 19 passes looks like an order of merit, and the paired test says there is none. A release check that stops only on a clear loss will also miss small losses. With 40 tasks that cannot be avoided, only stated.

## Limits

- 40 tasks show only large differences. A gap of three or four tasks usually proves nothing.
- The tasks are short, in English, and written by the same person who wrote the prompts.
- Many pairs were compared. The main text says which results survive a strict correction.
- Tasks in one group resemble each other, while the test treats them as independent.
- Fixed rules cannot judge tone or good writing. They can also fail a reply that a person would accept: "The price is not stated." failed, because the task asked for the exact words "Not stated".
- Each model was run once per prompt with the likeliest words. How results vary with random choice was not measured.
- Times come from a shared computer without a graphics card, and each model ran in its own job, so they are rough.
- The connection to a Claude model is tested against a stand-in and has not been run with a real key.

## Ethics and safe use

No personal data are used. A pass rate on this suite is not a sign that a model is safe or fit for customers. One task checks that a model does not follow an order hidden in a message, and one task cannot show resistance to such attacks.

The server of the tool only reads results and has no login. It should not be put on a public address with private results.

## Reproducing this work

With Python 3.11 or newer:

```
pip install -e .[local]
bench run suites/office-tasks.yaml --model local:Qwen/Qwen2.5-1.5B-Instruct
bench compare runs/office-tasks-qwen2.5-1.5b-instruct-detailed.json runs/office-tasks-qwen2.5-1.5b-instruct-short.json
```

Every reply, mark, reason and time is in the six files in `runs`. All tables here can be computed from them, and pairs not shown in the text can be compared the same way. The workflow `.github/workflows/measure.yml` runs all models again when the tasks change.

Two things are not fixed. The packages have only lower limits (`torch>=2.4`, `transformers>=4.45`), and the exact revision of each model is not recorded. A later run may therefore differ in single replies.

## References

1. P. Liang, R. Bommasani, T. Lee, and others. Holistic Evaluation of Language Models. Transactions on Machine Learning Research, 2023. https://arxiv.org/abs/2211.09110
2. J. Zhou, T. Lu, S. Mishra, S. Brahma, S. Basu, Y. Luan, D. Zhou, L. Hou. Instruction-Following Evaluation for Large Language Models. 2023. https://arxiv.org/abs/2311.07911
3. L. Zheng, W.-L. Chiang, Y. Sheng, and others. Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena. 2023. https://arxiv.org/abs/2306.05685
4. Q. McNemar. Note on the Sampling Error of the Difference Between Correlated Proportions or Percentages. Psychometrika 12(2), 153-157, 1947. https://doi.org/10.1007/BF02295996
5. T. G. Dietterich. Approximate Statistical Tests for Comparing Supervised Classification Learning Algorithms. Neural Computation 10(7), 1895-1923, 1998. https://doi.org/10.1162/089976698300017197
6. R. Dror, G. Baumer, S. Shlomov, R. Reichart. The Hitchhiker's Guide to Testing Statistical Significance in Natural Language Processing. ACL 2018, 1383-1392. https://doi.org/10.18653/v1/P18-1128
7. E. Miller. Adding Error Bars to Evals: A Statistical Approach to Language Model Evaluations. 2024. https://arxiv.org/abs/2411.00640
8. M. Sclar, Y. Choi, Y. Tsvetkov, A. Suhr. Quantifying Language Models' Sensitivity to Spurious Features in Prompt Design or: How I learned to start worrying about prompt formatting. 2023. https://arxiv.org/abs/2310.11324
9. E. B. Wilson. Probable Inference, the Law of Succession, and Statistical Inference. Journal of the American Statistical Association 22(158), 209-212, 1927. https://doi.org/10.1080/01621459.1927.10502953
10. A. Yang and others (Qwen team). Qwen2.5 Technical Report. 2024. https://arxiv.org/abs/2412.15115
11. L. Ben Allal, A. Lozhkov, E. Bakouch, and others. SmolLM2: When Smol Goes Big. Data-Centric Training of a Small Language Model. 2025. https://arxiv.org/abs/2502.02737
12. T. Wolf, L. Debut, V. Sanh, and others. HuggingFace's Transformers: State-of-the-art Natural Language Processing. 2019. https://arxiv.org/abs/1910.03771
