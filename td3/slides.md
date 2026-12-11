---
marp: true
title: TD 3 - DIA6 Group 4 - Which configuration for a revenue figure shown to the customer?
paginate: true
---

# 1. The models compared (20 revenue questions, TD 1 + day model)

| Q | Family | 120b | 20b | north | qwen | dots | day (replay) |
|---|---|---|---|---|---|---|---|
| C01, C03-C06, C12-C14 | F1, F3 | ok | ok | ok | ok | ok | ok |
| C02 | F2 | ok | **x** (0) | **x** | ok | **x** | ok |
| C07 | F1 | ok | ok | ok | ok | - (invalid SQL) | ok |
| C08, C11 | F2 | ok | ok | **x** | ok | **x** | ok |
| C09 | F2 | ok | ok | **x** (0) | **x** (0) | **x** | ok |
| C10 | F2b | ok | ok | - (invalid SQL) | ok | ok | ok |
| C15, C16 | F4 | ok | ok | ok | **x** | **x** | ok |
| C17 | F4 | **x** | ok | **x** | **x** | ok | ok |
| C18 | F4 | ok | ok | ok | ok | **x** | **x** |
| C19 | F4 | ok | ok | **x** | **x** | ok | **x** |
| C20 | F1 | ok | ok | ok | - (2 x HTTP 429) | ok | ok |
| **Right of 20** | | **19** | **19** | 13 | 14 | 12 | 18 |

**Cause of the failures:** almost all are the **age convention** (F2, F2b, F4): reversed year difference, missing birthday correction, an exact-birthday filter. Plus 2 invalid SQL and 1 rate limit. Periods and product lists (F1, F3): no wrong value.

**Dated price per paid route** (Groq Developer, 2026-12-02, console.groq.com/docs/models, USD per million in / out): 120b 0.33 / 0.71 (was 0.15 / 0.60), 20b 0.17 / 0.36 (was 0.075 / 0.30), qwen 0.80 / 4.00. north, dots, day model: **no paid route of the same model, N/A**. The day model is not served by any endpoint.

Sources: `td1/traces-td1.csv`, `td3/traces-day-model.csv`, `td3/day-prices.csv`; `python td3/cd_td3.py table`.

---

# 2. The quorum and the wrong consensus (k = 2 of n = 3)

| | TD 2 panel: 120b, north, qwen | Panel with the day model: 120b, 20b, day |
|---|---|---|
| Right / wrong / no answer | 17 / **1** / 2 of 20 | **20 / 0 / 0** of 20 |
| Abstentions | C17, C19 (three different values) | none |
| Wrong consensus | **C09: north = 0, qwen = 0** (reference 487,980) | none (C02, C17, C18, C19: one member wrong, outvoted) |

**The wrong consensus (real case, C09).** Two models from different families both return 0 with **different faulty SQL**. north forgets the reference year; qwen computes the age at the order date. Both selections are empty, and 0 is a plausible value (it is the right answer to C06 and C14). k = 2 accepts it. Diversity of families did not prevent it: the errors are correlated on the age convention.

**What would have detected it:** a deterministic check against the validated SQL template of the family (`script#script`, 0 USD). Or a delta query showing that the empty selection excludes the 6 customers who are 25 (TD 2, Pair B). More voters do not help: under 3-of-5, the wrong consensus moves to C02.

**Why the day panel does better:** its three members err on **different** questions (120b on C17, 20b on C02, day on C18 and C19), so a wrong value never gets 2 votes. That is an observation on 20 questions, not a guarantee, and the day model is a replay that cannot be deployed.

Sources: `python td3/cd_td3.py votes`; `td2/B-consensus/shared-wrong-values.md`.

---

# 3. Recommended configuration: routing rule + deterministic check

**Use case:** revenue figure shown to a partner in a B2B portal. **Error = 40 USD** (dispute handling + goodwill), **abstention = 2 USD** (analyst answers by hand). These are group assumptions, not validated by a business.

**Configuration:** F2 (age on a reference date) to gpt-oss-120b; F1, F2b, F3, F4 to gpt-oss-20b (TD 2 choice of model). Before display, the value is compared with the validated SQL template of the family. If they disagree, the figure is not shown (abstention). **Change to the TD 2 rule:** this check replaces the TD 2 2-of-3 quorum on F1/F3 for a customer figure (the quorum reached a wrong consensus on C09).

| Per question (USD ex tax) | API equivalent | Real spend | Right / wrong / none | Total with E and A |
|---|---:|---:|---|---:|
| **Routing rule (recommended)** | **0.00023954** | **0** (free tier, 2026-10-21) | 20 / 0 / 0 of 20 | **0.00024** |
| gpt-oss-20b alone | 0.00020536 | 0 | 19 / 1 / 0 of 20 | 2.0002 |
| 2-of-3 quorum of TD 2 | N/A (north unpriced) | 0 | 17 / 1 / 2 of 20 | N/A (at least 2.20) |

- **Tipping point:** routing beats 20b alone as soon as an error costs more than **0.00068 USD**. If the 120b is withdrawn, the rule abstains on F2: tipping point **8.00 USD**, cost of the withdrawal **+0.40 USD per question**.
- **Interval:** 0 wrong of 20 is compatible with up to **16.1 %** wrong (Wilson 95 %). At that bound the risk is 6.45 USD per question, and routing is still the cheapest line. The check is what protects the figure.
- **Not covered:** 20 questions of one bench, not real traffic; the rule is in-sample; the check is the reference SQL here and only covers known question shapes in production; the day model is a replay; no general error rate, no ranking, no guarantee from a quorum.

Every figure on this slide: `td3/slide3-sources.md`.
