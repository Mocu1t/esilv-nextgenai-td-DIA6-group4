# Review C - Pair C recomputes one cost line of Pair A

Line reviewed: **configuration 6, routing rule of TD 2** (`td3/configuration-table.csv`, line 7). Push one commit before the review and one after.

| Item | Content |
|---|---|
| Reviewers (names) | _Pair C members, to fill in_ |
| Item recomputed | API equivalent of line 6 (0.004791 USD ex tax, 0.00023954 per question), tokens 12,814 in / 4,799 out, 20 attempts, 20 right / 0 wrong / 0 none |
| How | By hand from the trace tokens, without the script. Calls of the rule (`td2/C-routing/routing-rule.md` section 2): gpt-oss-120b on F2 (C02, C08, C09, C11), gpt-oss-20b on the 16 other questions. Tokens read in `td1/traces-td1.csv`: 120b lines 12, 35, 41, 53; 20b lines 121, 126, 137, 142, 147, 152, 167, 178, 182, 188, 194, 202, 209, 218, 231, 240. Prices `td3/day-prices.csv` lines 2 and 3 (2026-12-02). |
| Computation | 120b: 4 x 632 = 2,528 in; 513 + 299 + 308 + 252 = 1,372 out; 2,528 x 0.33 + 1,372 x 0.71 = 834.24 + 974.12 = 1,808.36. 20b: 12,814 - 2,528 = 10,286 in; 5,358 - (381 + 511 + 529 + 510) = 3,427 out; 10,286 x 0.17 + 3,427 x 0.36 = 1,748.62 + 1,233.72 = 2,982.34. Total (1,808.36 + 2,982.34) / 1,000,000 = **0.00479070 USD**; / 20 = **0.00023954 USD** per question. |
| Result obtained vs result in the file | Same: 0.004791 and 0.00023954. Tokens 12,814 / 4,799 match. Right / wrong / none 20 / 0 / 0 matches `model-question-comparison-en.csv` (20b correct on its 16 questions, 120b correct on F2). |
| Findings | 1. None of the 120b questions of the rule is C07, so the C07 timeout (N/A) does not affect line 6. This is why line 6 is complete while line 2 is N/A; the README should say it. 2. `tokens_reasoning` is not added (Groq counts it inside `tokens_completion`; reasoning <= completion on every line): checked, not double counted. 3. _Pair C to add its own findings._ |
| Fixes made (file, commit) | Finding 1: `td3/README.md` now states why line 6 is complete, and line 6 `limitations` says it (commit "TD3: fixes after review"). Other fixes: _to fill in_ |

Checklist (Step 4): prices dated and sourced, the two updated prices are the day's; right + wrong + no answer = 20 on each line, cost divided by 20; conclusions limited to the 20 questions; the customer use case keeps a check, fallback included; line 6 matches the rule on each question; an abstention is not a detected error, and k is not the number of votes obtained.
