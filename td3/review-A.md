# Review A - Pair A recomputes one decision of Pair B

Decision reviewed: [decision.md](decision.md), section 2, the total cost per question of **line 1, gpt-oss-20b alone** (2.0002 USD), and the comparison with the recommended line 6 (0.00024 USD). Commit reviewed: `58550df`.

| Item | Content |
|---|---|
| Reviewers (names) | Carl-Edouard AUDUSSEAU (Pair A) |
| Item recomputed | Total per question of line 1: calls per question + (wrong / 20) x E + (abstentions / 20) x A, with E = 40 USD and A = 2 USD as written in decision.md section 1 |
| How | By hand and with a short independent script, not `cd_td3.py`. Tokens summed over the 20 cells of `source_file` `traces-B.csv` in `td1/traces-td1.csv` (`td1/traces-td1.csv` lines 121 to 240): 12,814 input, 5,358 output, `tokens_reasoning` not added. Prices `td3/day-prices.csv` line 3 (0.17 / 0.36, 2026-12-02). Wrong answers: the cells whose `verdict` is not `correct`. |
| Computation | Calls: (12,814 x 0.17 + 5,358 x 0.36) / 1,000,000 = (2,178.38 + 1,928.88) / 1,000,000 = 0.00410726 USD, / 20 = **0.00020536 USD per question**. Wrong: 1 of 20 (C02, value 0, reference 590,320), abstentions 0 of 20. Total: 0.00020536 + 1/20 x 40 + 0/20 x 2 = **2.000205 USD per question**. Same check on line 6: 0.0047907 / 20 = 0.00023954 + 0 + 0 = **0.00023954 USD**. |
| Result obtained vs result in the file | Same as decision.md (2.0002 and 0.00024) and as `python td3/cd_td3.py decision`. The "at least" values of lines 2 and 4 also check: 0.00037754 + 2.00 = 2.0004 and 0.00138966 + 2.20 = 2.2014. The decision follows from the cost of the error and the frequency of errors, not from the most powerful model. |
| Findings | 1. decision.md section 2, "Reading": "about 10,000 times the price of the calls" is rounded too far. 2 / 0.00020536 = **9,739**, so "about 9,700 times". 2. The customer use case keeps a deterministic check on every question, fallback included, and decision.md states that it replaces the TD 2 quorum on F1/F3: checked against `td2/C-routing/routing-rule.md` section 3. 3. Frequencies are written "x of 20" everywhere in the section. 4. E and A are labelled as group assumptions, not business figures: correct, and the sensitivity is in analysis.md. |
| Fixes made (file, commit) | Finding 1: decision.md now reads "about 9,700 times (2 / 0.00020536 = 9,739)" (commit "TD3: fixes after reviews A and B"). Findings 2 to 4: nothing to fix. |

Checklist (Step 4): prices dated and sourced, the two updated prices are the day's (0.17 / 0.36 and 0.33 / 0.71, 2026-12-02): yes. Right + wrong + no answer = 20 on each line, cost divided by 20: yes. Conclusions limited to the 20 questions: yes. The customer use case keeps a check, fallback included: yes. Line 6 matches the rule on each question: yes (F2 to 120b, other families to 20b). An abstention is not a detected error, and k is not the number of votes obtained: yes.
