# TD 3 - Step 2: use case and decision (Pair B)

Figures printed by `python td3/cd_td3.py decision` (from the repository root). Table: [configuration-table.csv](configuration-table.csv).

## 1. Use case

**A revenue figure shown to the customer.** A B2B partner portal shows each partner the revenue excluding VAT of its orders (periods, product lists, age segments), as in the twenty questions. The figure is read by the customer, who may act on it (reorders, disputes).

| Cost | Value | Where it comes from |
|---|---:|---|
| One wrong figure shown (error E) | **40 USD** | **Group assumption, not supplied by a business.** About 30 minutes of an account manager handling the dispute and correcting the figure (about 50 USD per hour, loaded), plus a goodwill gesture of about 15 USD. In a company, the business owner of the portal supplies this figure. |
| One question without an answer (abstention A) | **2 USD** | **Group assumption.** The figure is not shown, an analyst answers manually, about 3 minutes. It is the same value as the course's worked example. |

E and A are inputs of the script (`--error-cost`, `--abstention-cost`). [analysis.md](analysis.md) shows the range of E over which the decision holds.

## 2. Total cost per question

Total cost per question = cost of calls per question + (wrong / 20) x E + (abstentions / 20) x A. The cost of calls is the API equivalent at the Groq Developer prices of 2026-12-02. Real spend is 0 on every line (free tier, see the table) and is kept in its own column, never added.

| Configuration | Right / wrong / no answer | Calls per question (API equivalent) | Real spend per question | Errors + abstentions per question | **Total per question** |
|---|---|---:|---:|---:|---:|
| 1. gpt-oss-20b alone | 19 / 1 / 0 of 20 | 0.00020536 | 0 | 1/20 x 40 = 2.00 | **2.0002 USD** |
| 2. gpt-oss-120b alone | 19 / 1 / 0 of 20 | N/A (known subtotal 0.00037754) | 0 | 2.00 | **N/A** (at least 2.0004) |
| 4. 2-of-3 quorum of TD 2 | 17 / 1 / 2 of 20 | N/A (known subtotal 0.00138966) | 0 | 2.00 + 2/20 x 2 = 2.20 | **N/A** (at least 2.2014) |
| 5. 2-of-3 quorum of the day | 20 / 0 / 0 of 20 | N/A (day model has no price; known subtotal 0.00058290) | 0 | 0 | **N/A** (at least 0.00058), and not deployable |
| 6. Routing rule of TD 2 | 20 / 0 / 0 of 20 | 0.00023954 | 0 | 0 | **0.00024 USD** |

Line 3 (day model alone, 18 / 2 / 0 of 20) carries 4.00 USD of errors per question before any call cost, and it has no price: its total is N/A, with no known call subtotal (no costed attempt).

All figures of this table are printed by `python td3/cd_td3.py decision` and read in [configuration-table.csv](configuration-table.csv). Real spend is 0 on every line, with its dated evidence in the column `actual_spend_evidence` (free plans, calls of 2026-10-21; day model replayed).

**Reading.** On this bench the cost of calls is negligible compared with the cost of an error: one wrong figure in 20 costs 2 USD per question, about 9,700 times the price of the calls (2 / 0.00020536 = 9,739). The decision is therefore driven by the frequency of errors read in the traces, not by the price of the models. Line 5 also has 0 wrong of 20, and its known lower bound (0.00058 USD per question) is above the routing rule's 0.00024 anyway. It is not recommended because the day model cannot be bought: no endpoint serves it on 2026-12-02 (`day-prices.csv`, line 7), so its cost is N/A and the configuration cannot run in production.

## 3. Recommended configuration

**Routing rule of TD 2 (line 6) + deterministic check before display.**

**Change to the TD 2 rule, stated.** For a figure shown to the customer, the TD 2 rule ([routing-rule.md](../td2/C-routing/routing-rule.md), section 3; `checks_for` in [atelier-routage.py](../td2/C-routing/atelier-routage.py)) requires a 2-of-3 quorum of distinct families on F1 and F3, and a deterministic check on F2, F2b and F4. We keep the TD 2 choice of model per question (line 6 of the table) but **replace the 2-of-3 quorum on F1/F3 with the deterministic check**, so every question gets one call plus the check. The assignment accepts a quorum or a deterministic check. We prefer the check because the quorum can reach a wrong consensus (C09 in TD 2), and because the quorum would add two calls per F1/F3 question (10 questions of 20) that line 6 does not count.

- **Calls**: one call per question. F2 (age on a reference date) goes to `groq:openai/gpt-oss-120b`. F1, F2b, F3 and F4 go to `groq:openai/gpt-oss-20b` ([td2/C-routing/routing-rule.md](../td2/C-routing/routing-rule.md)).
- **Check**: a figure shown to a customer needs a quorum or a deterministic check. The rule's own table already requires a deterministic check on F2, F2b and F4 for this use. We apply it on **every** question, F1 and F3 included (instead of the TD 2 quorum, see above), fallback model included: the generated SQL's value is compared with the validated SQL template of the family (`script#script` of the portfolio, local, 0 USD API). If the two disagree, the figure is not shown, and the question counts as an abstention (2 USD).
- **Observed**: 20 right, 0 wrong, 0 abstentions **of 20**. That is an observation of this exercise on 20 questions, not an error rate. 0 wrong of 20 is compatible with a true rate of up to 16.1 % (Wilson, [analysis.md](analysis.md)).
- **Cost per question**: 0.00023954 USD API equivalent; 0 USD real spend (Groq free tier, calls of 2026-10-21). At 48,000 requests a year (20 people x 10 per day x 20 days x 12 months, the course assumption), the calls would cost about 11.50 USD API equivalent. The risk term at the Wilson upper bound is 6.45 USD per question (see [analysis.md](analysis.md)), so the check, not the model, is what protects the figure.
- **Why not the cheapest line (20b alone)?** It is 0.00003 USD cheaper per question but got 1 wrong of 20 (C02, a plausible value of 0). With E = 40 USD, that costs 2 USD per question. Routing is better as soon as an error costs more than 0.00068 USD (tipping point in [analysis.md](analysis.md)). The comparison is also fair with the check on both sides: 20b alone + check turns its C02 error into an abstention (19 / 0 / 1 of 20), so 0.00020536 + 1/20 x 2 = 0.1002 USD per question, still above the routing rule's 0.00024.

## 4. What this decision does not cover

- E and A are group assumptions. The business has not validated them.
- On this bench the "deterministic check" is the reference SQL itself, so it is right by construction. In production, it only covers question shapes for which a validated template exists. A new question shape has no check and needs a quorum or human review.
- The routing rule was fitted on the same TD 1 traces it is scored on (in-sample). 20 right of 20 is optimistic.
- Twenty questions from one test bench, not real traffic: they give no general error rate, no permanent ranking and no error bound guaranteed by the quorum ([analysis.md](analysis.md), section 3).
