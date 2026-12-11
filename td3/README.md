# TD 3 - Quantify, choose, present (11 December 2026)

Assignment: [enonce-td3-en](https://storage.googleapis.com/docs.g.quanticfactory.io/ESILV/next-generation-ai/latest/students/kit-td1/enonce-td3-en.html) (the copy in `td1/enonce-td3-en.md` is the older kit version). Files of the day: [td3-day](https://storage.googleapis.com/docs.g.quanticfactory.io/ESILV/next-generation-ai/latest/students/td3-day/index.html). Report: [reports/td3.md](../reports/td3.md).

## Files

| File | Content | Pair |
|---|---|---|
| [day-prices.csv](day-prices.csv) | Dated prices of the day (file of the day, unchanged) | given |
| [traces-day-model.csv](traces-day-model.csv), [.jsonl](traces-day-model.jsonl) | Day model `inclusionai/ling-3.0-flash-sante:free`, 20 replay lines (files of the day, unchanged) | given |
| [modified-case-en.md](modified-case-en.md) | The modified case of the day (unchanged) | given |
| [cd_td3.py](cd_td3.py) | Computes the table, the decision, the analysis, the vote decisions | A |
| [traces-td3.csv](traces-td3.csv) | The trace table of TD 3: the 106 attempts of the five scored TD 1 runs plus the 20 day-model lines (`python td3/cd_td3.py traces`) | A |
| [configuration-table.csv](configuration-table.csv) | The configuration table, six lines. Kept as committed at 15:30 (commit `3cc1078874ff5e319facc214200bfe8fbcc80338`) | A |
| [decision.md](decision.md) | Use case, cost of an error and of an abstention, decision | B |
| [slides.md](slides.md) | The three slides | B |
| [analysis.md](analysis.md) | Tipping points, Wilson intervals, limits | C |
| [review-A.md](review-A.md), [review-B.md](review-B.md), [review-C.md](review-C.md) | Cross-reviews | all |
| [modified-case.md](modified-case.md), [modified-case-table.csv](modified-case-table.csv) | Step 5: `openai/gpt-oss-120b` withdrawn | all |
| [slide3-sources.md](slide3-sources.md) | Step 6: one line per figure of slide 3 | all |

## Rebuild from a fresh clone (no network, no key)

From the repository root, Python 3.10 or later, standard library only:

```bash
git clone https://github.com/Mocu1t/esilv-nextgenai-td-DIA6-group4
cd esilv-nextgenai-td-DIA6-group4
python td3/cd_td3.py table                                       # writes td3/configuration-table.csv
python td3/cd_td3.py table --withdrawn openai/gpt-oss-120b       # writes td3/modified-case-table.csv
python td3/cd_td3.py traces                                      # writes td3/traces-td3.csv (TD 1 traces + day model)
python td3/cd_td3.py votes                                       # per-question decisions of both quorums
python td3/cd_td3.py decision                                    # total cost per question (E = 40, A = 2 USD)
python td3/cd_td3.py decision --withdrawn openai/gpt-oss-120b
python td3/cd_td3.py analysis                                    # tipping points, Wilson intervals, sensitivity
python td3/cd_td3.py hand                                        # the call computed by hand below
```

Inputs read: `td1/traces-td1.csv` (scored runs `traces-A`, `traces-B`, `traces-C`, `traces-D-corrected`, `traces-E`; the unscored second E run is left out), `td1/reference-td1.csv`, `td3/traces-day-model.csv`, `td3/day-prices.csv`. `git diff --exit-code td3/*.csv` after the two `table` commands shows that the committed tables are the ones the script prints.

## The configuration table

| # | Configuration | Attempts | Access failures | Costed / known usage | Tokens in / out | API equivalent (USD ex tax) | Per question | Real spend | Right / wrong / no answer |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | gpt-oss-20b alone | 20 | 0 | 20/20 | 12,814 / 5,358 | 0.004107 | 0.00020536 | 0 | 19 / 1 / 0 of 20 |
| 2 | gpt-oss-120b alone | 21 | 1 | 20/20 | 12,814 / 4,679 | N/A (known subtotal 0.007551) | N/A | 0 | 19 / 1 / 0 of 20 |
| 3 | Day model alone | 20 | 0 | 0/20 | 12,958 / 2,527 | N/A (no price) | N/A | 0 | 18 / 2 / 0 of 20 |
| 4 | 2-of-3 quorum of TD 2 (120b, north, qwen) | 66 | 7 | 39/59 | 35,976 / 9,986 | N/A (known subtotal 0.027793) | N/A | 0 | 17 / 1 / 2 of 20 |
| 5 | 2-of-3 quorum of the day (120b, 20b, day) | 61 | 1 | 40/60 | 38,586 / 12,564 | N/A (known subtotal 0.011658) | N/A | 0 | 20 / 0 / 0 of 20 |
| 6 | Routing rule of TD 2 | 20 | 0 | 20/20 | 12,814 / 4,799 | 0.004791 | 0.00023954 | 0 | 20 / 0 / 0 of 20 |

Full columns, price dates and sources, evidence of the real spend: [configuration-table.csv](configuration-table.csv). Prices: Groq Developer, 2 December 2026 (`day-prices.csv`): gpt-oss-120b 0.33 / 0.71, gpt-oss-20b 0.17 / 0.36 (both updated from the kit's 5 October prices), qwen3.8-27b 0.80 / 4.00 USD per million input / output tokens. North, dots and the day model have no documented paid route of the exact same model: N/A.

Why some totals are N/A:

- **Line 2**: the first attempt on C07 timed out after 45 s with no HTTP status and no token counter, so its cost is unknown (the call may have consumed tokens). Upper bound, using the C07 retry's 638 input tokens and the 1,024-token output cap: (638 x 0.33 + 1,024 x 0.71) / 1,000,000 = 0.000938 USD, so the line lies between 0.007551 and 0.008489 USD.
- **Line 3**: no paid route, so no known subtotal either (no costed attempt, coverage 0/20), and on 2 December 2026 no endpoint serves the day model at all: it cannot be bought, so it cannot be deployed.
- **Lines 4 and 5** inherit the N/A of north (no paid price), of the day model and of the C07 timeout.
- **Line 6** calls the same model on every question as in TD 2: the rule picks the cheapest paid route among eligible models, and the day prices keep the order 20b < 120b < qwen (0.000709, 0.001387 and 0.005696 USD on the envelope of 2,000 input + 1,024 output tokens; review C, finding 3).
- **Line 6** is complete: the rule sends C07 (family F1) to gpt-oss-20b, never to the 120b, so the C07 timeout is not one of its calls. The 120b only gets C02, C08, C09 and C11, each answered in one attempt.

**Real spend** is 0 on every line, with dated evidence in the column `actual_spend_evidence`: the Groq calls (120b, 20b, qwen) and the OpenRouter calls (north, dots) all ran on 2026-10-21 (`date_utc` of their traces) on free plans (Groq free tier, `td1/five-model-summary-en.csv` column `access_used`; OpenRouter `:free` routes with `provider.max_price=0` and `cost_native` = 0). The day-model lines are a replay of 2026-09-25, with no consumption today.

No model was replaced in TD 1: the five kit models were used, plus the day model.

## One call computed by hand (Step 1)

Question **C01** (revenue of the orders from 2026-03-01 to 2026-06-01), model **`groq:openai/gpt-oss-20b`**, trace `td1/traces-td1.csv`, cell `groq:openai/gpt-oss-20b:C01`:

- input tokens: **638**, output tokens: **144**. The 56 reasoning tokens are already counted inside `tokens_completion` by Groq, so they are not added;
- prices: **0.17** USD per million input, **0.36** USD per million output, Groq Developer, 2026-12-02, https://console.groq.com/docs/models (`td3/day-prices.csv`, line 3);
- (638 x 0.17 + 144 x 0.36) / 1,000,000 = (108.46 + 51.84) / 1,000,000 = **0.00016030 USD ex tax**.
- Real spend: 0, because the call ran on the Groq free tier on 2026-10-21 (`date_utc` of the trace; `td1/five-model-summary-en.csv`, column `access_used`). `cost_native` is empty in the trace and stays empty.

`python td3/cd_td3.py hand` prints the same result.

## Counting rules applied

- Every attempt counts, retries included. A quorum counts each member on each question. The routing rule counts the model it calls on each question.
- A refused call (HTTP 429/401/404, or a network error with no counter) is an access failure. It costs 0 when it has an HTTP status and N/A when it has neither status nor counter, and it is not a known-usage attempt. Coverage = costed attempts / known-usage attempts.
- A missing price or counter is N/A, never 0. A line with an N/A attempt has an N/A total and a labelled known subtotal. A line with no costed attempt (day model) has no known subtotal: N/A.
- Real spend and the API equivalent are never added together.
- No answer = no value from the model (call refused, invalid SQL). For a quorum, it is a question where no value reaches k = 2 votes: a member without a value stays in n and does not vote.
- The day-model lines are a **replay** of the 2026-09-25 pilot run: they keep its counters and are not consumption of the day.
- The trace table of TD 3 is `td3/traces-td3.csv`: the day-model lines are added to the scored TD 1 traces (`source_file` = `td3/traces-day-model.csv`). The script reads the same two files directly.
