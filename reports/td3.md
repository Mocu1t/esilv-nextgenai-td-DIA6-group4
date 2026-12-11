# TD 3 report

Sub-group DIA6 - Group 4. Session of 11 December 2026. Entry point: [td3/README.md](../td3/README.md). **Draft started during the session; to finish before Sunday 13/12/2026, 23:59.**

## 1. Work attempted and completed

| Step | Pair | Status | Files |
|---|---|---|---|
| 1. Configuration table, six lines, one call by hand, trace table with the day model | A | Done | [configuration-table.csv](../td3/configuration-table.csv), [traces-td3.csv](../td3/traces-td3.csv), [cd_td3.py](../td3/cd_td3.py), [README.md](../td3/README.md) |
| 2. Use case, decision, three slides | B | Done | [decision.md](../td3/decision.md), [slides.md](../td3/slides.md) |
| 3. Tipping point, Wilson interval, limits | C | Done | [analysis.md](../td3/analysis.md) |
| 4. Cross-reviews and 15:30 commit | all | _to complete_ | [review-A.md](../td3/review-A.md), [review-B.md](../td3/review-B.md), [review-C.md](../td3/review-C.md) |
| 5. Modified case (gpt-oss-120b withdrawn) | all | Done | [modified-case.md](../td3/modified-case.md), [modified-case-table.csv](../td3/modified-case-table.csv) |
| 6. Figure-to-evidence links | all | Done, three links to be checked by another pair | [slide3-sources.md](../td3/slide3-sources.md) |

## 2. Results

- **Table** (20 questions, day prices of 2026-12-02): only two lines are fully costed, gpt-oss-20b alone (0.00020536 USD per question, 19 right of 20) and the routing rule (0.00023954 USD per question, 20 right of 20). The other four are N/A, each for a documented reason: the C07 timeout of the 120b, no paid route for north, no endpoint for the day model. Real spend is 0 everywhere (free tiers), in its own column.
- **Decision** (figure shown to the customer, E = 40 USD, A = 2 USD, group assumptions): TD 2 routing rule + deterministic check before display on every question (replacing the TD 2 quorum on F1/F3), 0.00024 USD per question. The cost of an error dominates the cost of calls by four orders of magnitude.
- **Modified case**: the rule abstains on the four F2 questions. The cost of the withdrawal is +0.40 USD per question, and the tipping point against 20b alone rises to 8.00 USD.

## 3. Observed causes and hypotheses

- Errors concentrate on the age convention (F2, F2b, F4), for every model including the day model (C18, C19). Hypothesis: the convention is underspecified in the prompt more than the models are weak.
- The day quorum (120b, 20b, day) is right on 20 of 20 because its members err on different questions. That is an observation, not a property, and the day model cannot be bought.
- The TD 2 quorum's wrong consensus (C09, two different faulty SQL returning 0) survives the withdrawal of the 120b.

## 4. Limitations

See [analysis.md, section 3](../td3/analysis.md#3-limits). **Replayed and synthetic data:** the 20 day-model lines are a replay of the 2026-09-25 pilot run. The 404 calls of the modified case are simulated from `modified-case-en.md`, with no network call. No API call was made during TD 3.

## 5. Contributions

| Member | TD 3 pair | Contribution |
|---|---|---|
| Raphael DEMOUGE | _to fill in_ | |
| Carl-Edouard AUDUSSEAU | _to fill in_ | |
| Grégoire LEGROS | _to fill in_ | |
| Aurelien PAYEN | _to fill in_ | |
| Thibault ALLORY | _to fill in_ | |
| Mathias COUDER | _to fill in_ | |

Coding assistance: `td3/cd_td3.py` and the first drafts of the TD 3 markdown files were written with an AI assistant (Claude). The prompts, as used, are kept in [td3/prompts-en.md](../td3/prompts-en.md).

## 6. Next steps

- Have a business owner validate E and A, and redo the decision with them.
- Validate the F2 fallback "gpt-oss-20b + deterministic check" (0.10 USD per question instead of 0.40 in the modified case) in `routing-rule.md` and in the simulator.
- Measure on real, independent questions, without references, by monitoring the check's disagreements in production.
