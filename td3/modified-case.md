# TD 3 - Step 5: modified case (gpt-oss-120b withdrawn)

**The fact** ([modified-case-en.md](modified-case-en.md), Friday 11/12/2026): the provider has withdrawn `openai/gpt-oss-120b`. Every call fails with HTTP 404, with no answer, no token and no cost. Prices of the day and the other models are unchanged. Our sub-group used this model in TD 1 (operator A), so it is the withdrawn model itself.

How we apply it: one refused call (HTTP 404) per question sent to the 120b. It counts in `attempts` and `access_failures`, not in `known_usage_attempts`, and costs 0 because it has an HTTP status. The 404 lines are **simulated** from the case, with no network call. In the column `nature` they keep the value of the traces they replace (`real`), since the case says to start again from the traces; `trace_file` names them "modified-case-en.md (simulated 404)" and `limitations` says so on each line concerned. The quorums keep n = 3 and k = 2, and the 120b gives no vote. The routing rule applies its own fallback.

Rebuild: `python td3/cd_td3.py table --withdrawn openai/gpt-oss-120b`, `python td3/cd_td3.py votes --withdrawn openai/gpt-oss-120b`, `python td3/cd_td3.py decision --withdrawn openai/gpt-oss-120b`. The 15:30 table [configuration-table.csv](configuration-table.csv) is left unchanged.

## 1. New table ([modified-case-table.csv](modified-case-table.csv))

| # | Configuration | Attempts | Access failures | Costed / known usage | API equivalent (USD ex tax) | Per question | Real spend | Right / wrong / no answer | 15:30 |
|---|---|---:|---:|---:|---:|---:|---:|---|---|
| 1 | gpt-oss-20b alone | 20 | 0 | 20/20 | 0.004107 | 0.00020536 | 0 | 19 / 1 / 0 of 20 | unchanged |
| 2 | gpt-oss-120b alone | 20 | **20** | 0/0 | **0.000000** | 0 | 0 | **0 / 0 / 20** of 20 | 19 / 1 / 0 |
| 3 | Day model alone | 20 | 0 | 0/20 | N/A | N/A | 0 | 18 / 2 / 0 of 20 | unchanged |
| 4 | 2-of-3 quorum of TD 2 | 65 | **26** | 19/39 | N/A (known subtotal 0.020242) | N/A | 0 | **10 / 1 / 9** of 20 | 17 / 1 / 2 |
| 5 | 2-of-3 quorum of the day | 60 | **20** | 20/40 | N/A (known subtotal 0.004107) | N/A | 0 | **17 / 0 / 3** of 20 | 20 / 0 / 0 |
| 6 | Routing rule of TD 2 | 20 | **4** | 16/16 | **0.002982** | **0.00014912** | 0 | **16 / 0 / 4** of 20 | 20 / 0 / 0 |

## 2. New decision (same use case: figure shown to the customer, E = 40 USD, A = 2 USD)

| Configuration | Right / wrong / no answer | Calls per question | Errors + abstentions per question | **Total per question** |
|---|---|---:|---:|---:|
| 1. gpt-oss-20b alone | 19 / 1 / 0 of 20 | 0.00020536 | 1/20 x 40 = 2.00 | **2.0002 USD** |
| 2. gpt-oss-120b alone | 0 / 0 / 20 of 20 | 0 | 20/20 x 2 = 2.00 | **2.0000 USD** (answers nothing) |
| 4. 2-of-3 quorum of TD 2 | 10 / 1 / 9 of 20 | N/A (known subtotal 0.00101212) | 2.00 + 0.90 = 2.90 | **N/A** (at least 2.9010) |
| 5. 2-of-3 quorum of the day | 17 / 0 / 3 of 20 | N/A (day model has no price; known subtotal 0.00020536) | 3/20 x 2 = 0.30 | **N/A** (at least 0.3002), and not deployable |
| 6. Routing rule of TD 2 | 16 / 0 / 4 of 20 | 0.00014912 | 4/20 x 2 = 0.40 | **0.4001 USD** |

Line 5's lower bound (0.3002 USD) is **below** the routing rule's 0.4001 USD: on these figures the day quorum would be cheaper. It is excluded only because it cannot run: no endpoint serves the day model (`day-prices.csv`, line 7), so its calls cannot be bought and its total stays N/A. Line 3 (day model alone) has no costed call at all: N/A, with 2 wrong of 20 (4.00 USD of errors per question).

Every figure of this decision is read in [modified-case-table.csv](modified-case-table.csv) and printed by `python td3/cd_td3.py decision --withdrawn openai/gpt-oss-120b`.

**Recommended: still the routing rule of TD 2 (line 6), with the deterministic check before display on every question** (it replaces the TD 2 quorum on F1/F3 for a customer figure, as stated in [decision.md](decision.md), section 3). On F2 (C02, C08, C09, C11), the rule's fallback applies. No other free model was 100 % on F2, and the 120b refill and paid route no longer exist (404), so the rule **abstains**: the question goes to an analyst (2 USD). The rule never falls back to gpt-oss-20b on F2, because the 20b was wrong there (C02). The check covers every model that answers: gpt-oss-20b on F1, F2b, F3 and F4.

The tipping point against 20b alone is now real. 0.00020536 + 1/20 x E = 0.00014912 + 4/20 x 2 gives **E\* = 8.00 USD**. Below 8 USD per error, 20b alone would be cheaper (it answers C02 wrong instead of abstaining on four questions). With E = 40 USD, routing stays cheaper. For a customer figure, 20b alone has no check, so it is not acceptable anyway.

## 3. What changed and why

- **Line 1 (20b alone) and line 3 (day model)** never call the 120b: unchanged.
- **Line 2 (120b alone)**: 20 refused calls, 0 tokens, a cost of 0 that is now **complete** (the C07 timeout of TD 1 is no longer called). It answers nothing: 20 abstentions of 20. A cheap line that does not deliver the service.
- **Line 4 (TD 2 quorum)**: only north and qwen vote, and both must agree. 7 more abstentions (C02, C08, C10, C11, C15, C16, C20), and the wrong consensus on C09 (both return 0) **remains**. Accepting a value needs both remaining members to agree, so a shared wrong value goes through as easily as before.
- **Line 5 (day quorum)**: 20b and the day model must agree. They disagree on C02, C18 and C19: 3 abstentions, still 0 wrong. Still N/A and not deployable (the day model has no endpoint).
- **Line 6 (routing rule)**: the four F2 questions get a 404 and then an abstention. The calls cost less (0.00014912 against 0.00023954 per question, since the 404s cost 0), but 4 abstentions of 20 cost 0.40 USD per question.
- **Does the recommendation change?** The configuration stays the same. Its outcome on F2 changes from answered to abstained.

**Cost of the withdrawal per question, for our use case** = new total of the recommendation - original total = 0.400149 - 0.000240 = **0.399909 USD per question**, about 0.40 USD. At 48,000 requests a year (course assumption), that is about 19,200 USD, almost all of it analyst time on age questions, not calls.

**Next step (not in the table, rule change to validate):** with the deterministic check applied before display, a gpt-oss-20b fallback on F2 becomes safe: a wrong value is caught and becomes an abstention. On these 20 questions, this would answer C08, C09 and C11 correctly and abstain only on C02. Computed by hand: 0.00020536 + 1/20 x 2 = **0.1002 USD per question**, a quarter of the cost of the withdrawal. The TD 2 rule forbids this fallback ("never fall back to a model that erred on the family") because it was written without a check. Changing it would need a new version of `routing-rule.md` and of the simulator.
