# TD 3 - Step 3: analysis (Pair C)

Figures printed by `python td3/cd_td3.py analysis` (from the repository root). Use case and costs: [decision.md](decision.md) (E = 40 USD per wrong figure, A = 2 USD per abstention).

## 1. Tipping point

**Configurations compared**: A = line 1, `gpt-oss-20b` alone; B = line 6, routing rule of TD 2. These are the two lines of the table that are fully costed and deployable. **Moving number**: the cost of an error E.

- B costs more per question in calls: 0.00023954 - 0.00020536 = **0.00003417 USD**. It sends the four F2 questions to gpt-oss-120b, whose day prices (0.33 / 0.71) are about twice those of gpt-oss-20b (0.17 / 0.36).
- B avoids **1 wrong answer of 20** (C02: gpt-oss-20b returned 0 instead of 590,320). It adds **0 abstentions of 20**.
- Equation: 1/20 x E = 0.00003417 + 0/20 x 2, so **E\* = 0.00068 USD per error**.

Below 0.00068 USD per error, 20b alone is cheaper. Above it, the routing rule is cheaper. An error on a figure shown to a customer costs far more than 0.07 cent, so the routing rule wins for any plausible E. The decision does not depend on our 40 USD assumption.

**With the check on both sides (review B, finding 1).** In the modified case, 20b alone + deterministic check turns its C02 error into an abstention: 0 wrong and 1 abstention of 20, so 0.00020536 + 1/20 x 2 = 0.1002 USD per question, against 0.4001 for the routing rule (0 wrong, 4 abstentions). Both have 0 wrong, so E no longer separates them; with the cost of an abstention A as the moving number, 0.000205363 + A/20 = 0.000149117 + 4A/20 gives **A\* = 0.000375 USD**: 20b + check is cheaper for any realistic A. This supports the next step of [modified-case.md](modified-case.md) (a 20b fallback on F2 once the check is in place), which needs a change to the TD 2 rule. On the 15:30 table the same comparison gives 0.1002 for 20b + check against 0.00024 for routing, so the recommendation there does not change.

A tipping point with a real trade-off appears in the modified case (the 120b withdrawn, see [modified-case.md](modified-case.md)). There, the routing rule abstains on the four F2 questions, and the tipping point against 20b alone is **E\* = 8.00 USD**.

## 2. Uncertainty: 95 % Wilson interval on 20 questions

Formula with n = 20, z = 1.96, p = observed share of wrong answers: centre = (p + z²/2n) / (1 + z²/n), half-width = z x √(p(1 - p)/n + z²/4n²) / (1 + z²/n).

| Wrong of 20 | Observed | 95 % interval | Configurations |
|---:|---:|---|---|
| 0 | 0 % | 0.0 % to 16.1 % | 5 (day quorum), 6 (routing rule) |
| 1 | 5 % | 0.9 % to 23.6 % | 1 (20b), 2 (120b), 4 (TD 2 quorum) |
| 2 | 10 % | 2.8 % to 30.1 % | 3 (day model) |
| 3 | 15 % | 5.2 % to 36.0 % | (none) |

**Decision rechecked at the upper bound** (E = 40, A = 2), error and abstention cost per question, before calls:

| Configuration | At the observed frequency | At the upper bound |
|---|---:|---:|
| 1. gpt-oss-20b alone | 2.00 USD | 0.236 x 40 = 9.45 USD |
| 4. 2-of-3 quorum of TD 2 | 2.20 USD | 9.45 + 0.20 = 9.65 USD |
| 6. Routing rule | 0.00 USD | 0.161 x 40 = 6.45 USD |

At the upper bound, the routing rule stays the cheapest deployable line (6.45 + 0.00024 USD). **The recommendation holds**, but the interval shows that 0 wrong of 20 does not mean "no error". Up to 16 % wrong answers is compatible with what we saw. The deterministic check before display is what keeps the residual risk acceptable.

The intervals of lines 1 and 6 overlap widely (0.9 % to 23.6 % against 0 % to 16.1 %). Twenty questions cannot show that the routing rule is more accurate than 20b alone in general. They only show that it was on these questions.

## 3. Limits

1. **The twenty questions are not independent and not drawn from real traffic.** They are variations on five families (period, age on a reference date, age at the order, product list, combinations), and several share the same age convention. One misunderstood convention produces correlated errors (C02, C08, C09, C11 for north and dots).
2. **References exist only on this test bench.** In production there is no answer key. The deterministic check of the decision is the reference SQL here, so it is right by construction. In production it only covers question shapes with a validated template.
3. **The day-model lines are replayed** (pilot run of 2026-09-25, `nature = replay`). They are not consumption of the day, and they were not run on our accounts or with our call parameters. The prompts are the same as ours (the 20 `prompt_sha256` match those of `td1/traces-td1.csv`). The model has no endpoint today, so the result cannot be reproduced.
4. **Twenty questions give no general error rate, no permanent ranking and no error bound guaranteed by a quorum.** The TD 2 quorum reached a wrong consensus (C09: north and qwen both returned 0).
5. **The routing rule is in-sample**: it was chosen on the same TD 1 traces it is scored on.
6. **One run per model at temperature 0.** The second dots run disagreed with the first on 7 questions of 20 (TD 1): one run does not measure a model's variability.
7. **Costs**: the API equivalent assumes plain text, with no context cache, tool billing or volume discount. The C07 timeout of the 120b is N/A (bounded at 0.000938 USD). North, dots and the day model have no price. E and A are group assumptions.
