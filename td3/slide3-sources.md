# TD 3 - Step 6: every figure of slide 3 and its evidence

Commands run from the repository root. Line numbers: `td3/configuration-table.csv` (line 1 = header, line 2 = configuration 1, ..., line 7 = configuration 6), `td3/day-prices.csv` (line 1 = header), `td1/traces-td1.csv` (physical line where the cell's record starts; the SQL spans several lines).

| # | Figure (name, value, unit) | Evidence | Inputs |
|---|---|---|---|
| 0 | Configuration: TD 2 model choice + deterministic check on every question (replaces the TD 2 quorum on F1/F3) | [decision.md](decision.md) section 3 | `td2/C-routing/routing-rule.md` section 3, `checks_for` in `td2/C-routing/atelier-routage.py` |
| 1 | Cost of an error E = 40 USD | Group assumption, [decision.md](decision.md) section 1 | 30 min of account manager at about 50 USD/h + about 15 USD goodwill; not validated by a business |
| 2 | Cost of an abstention A = 2 USD | Group assumption, [decision.md](decision.md) section 1 | about 3 min of analyst; same value as the course's worked example |
| 3 | Routing rule, API equivalent per question = 0.00023954 USD ex tax | `configuration-table.csv` line 7, column `api_equivalent_per_question_usd_ex_tax`; `python td3/cd_td3.py table` | Total 0.004791 / 20. gpt-oss-20b on 16 questions: `td1/traces-td1.csv` lines 121, 126, 137, 142, 147, 152, 167, 178, 182, 188, 194, 202, 209, 218, 231, 240 (10,286 in / 3,427 out), at `day-prices.csv` line 3 (0.17 / 0.36, 2026-12-02). gpt-oss-120b on F2 (C02, C08, C09, C11): lines 12, 35, 41, 53 (2,528 in / 1,372 out), at `day-prices.csv` line 2 (0.33 / 0.71, 2026-12-02) |
| 4 | Routing rule, real spend = 0 USD | `configuration-table.csv` line 7, `actual_spend_evidence` | Groq free tier, calls of 2026-10-21 (`date_utc` of `td1/traces-td1.csv` lines 12, 35, 41, 53 and 121 to 240), `td1/five-model-summary-en.csv` column `access_used`; `cost_native` empty in the traces |
| 5 | Routing rule, 20 right / 0 wrong / 0 none of 20 | `configuration-table.csv` line 7; per question: `td1/model-question-comparison-en.csv` lines 22, 24 to 28, 31, 33 to 41 (gpt-oss-20b on C01, C03 to C07, C10, C12 to C20) and lines 3, 9, 10, 12 (gpt-oss-120b on C02, C08, C09, C11), all `correct` | Rule: `td2/C-routing/routing-rule.md` section 2; families: `td3/cd_td3.py` `FAMILY` |
| 6 | Routing rule, total per question = 0.00024 USD | `python td3/cd_td3.py decision`, line 6 | 0.00023954 + 0/20 x 40 + 0/20 x 2 |
| 7 | 20b alone, API equivalent per question = 0.00020536 USD | `configuration-table.csv` line 2 | `td1/traces-td1.csv` lines 121 to 240 (source_file `traces-B.csv`, 20 cells, 12,814 in / 5,358 out) at `day-prices.csv` line 3 |
| 7b | 20b alone, real spend = 0 USD | `configuration-table.csv` line 2, `actual_spend_evidence` | Groq free tier, calls of 2026-10-21 (`date_utc` of `td1/traces-td1.csv` lines 121 to 240), `td1/five-model-summary-en.csv` column `access_used`; `cost_native` empty |
| 8 | 20b alone, 19 / 1 / 0 of 20 | `configuration-table.csv` line 2 | Wrong: C02, `td1/traces-td1.csv` line 132, value 0 against reference 590,320 (`td1/reference-td1.csv` C02) |
| 9 | 20b alone, total per question = 2.0002 USD | `python td3/cd_td3.py decision`, line 1 | 0.00020536 + 1/20 x 40 |
| 10 | TD 2 quorum, API equivalent N/A | `configuration-table.csv` line 5, `known_subtotal_usd_ex_tax` (0.027793, coverage 39/59) | north: `day-prices.csv` line 5, no paid route of the same model; 120b C07 timeout `td1/traces-td1.csv` line 30, no status, no counter |
| 10b | TD 2 quorum, real spend = 0 USD | `configuration-table.csv` line 5, `actual_spend_evidence` | 120b and qwen: Groq free tier, calls of 2026-10-21 (`td1/five-model-summary-en.csv`, `access_used`; `cost_native` empty); north: OpenRouter `:free` route, `provider.max_price=0`, calls of 2026-10-21, `cost_native` = 0 |
| 11 | TD 2 quorum, 17 / 1 / 2 of 20, "at least 2.20" | `configuration-table.csv` line 5; `python td3/cd_td3.py votes` (C09 wrong, C17, C19 abstain) | 1/20 x 40 + 2/20 x 2 = 2.20, plus a known call subtotal of 0.00138966 per question |
| 12 | Tipping point routing vs 20b = 0.00068 USD per error | `python td3/cd_td3.py analysis`, "Tipping point 1"; [analysis.md](analysis.md) section 1 | (0.00023954 - 0.00020536) x 20 / 1 |
| 13 | Tipping point if 120b withdrawn = 8.00 USD per error | `python td3/cd_td3.py analysis`, "Tipping point 2"; [modified-case.md](modified-case.md) | `modified-case-table.csv` lines 2 and 7: 0.00020536 + E/20 = 0.00014912 + 4/20 x 2 |
| 14 | Cost of the withdrawal = +0.40 USD per question | [modified-case.md](modified-case.md) section 3; `python td3/cd_td3.py decision --withdrawn openai/gpt-oss-120b` | 0.400149 - 0.000240 = 0.399909 |
| 15 | Wilson upper bound, 0 wrong of 20 = 16.1 % | `python td3/cd_td3.py analysis`, "Wilson"; [analysis.md](analysis.md) section 2 | n = 20, z = 1.96, p = 0 |
| 16 | Risk at the upper bound = 6.45 USD per question | `python td3/cd_td3.py analysis`, "Sensitivity", line 6 | 0.161 x 40 + 0/20 x 2 |

Three links checked by a member of another pair: **Carl-Edouard AUDUSSEAU (Pair A)**, on commit `94250a1`.

| Figure # | Link followed | Value found | Result |
|---|---|---|---|
| 3 | `td3/configuration-table.csv` line 7, column `api_equivalent_per_question_usd_ex_tax` | `6. routing rule of TD 2`, 0.00023954 | found, same value as slide 3 |
| 8 | `td1/traces-td1.csv` line 132 | cell `groq:openai/gpt-oss-20b:C02`, value 0, reference 590320, verdict `incorrect` | found: the 1 wrong of 20 of gpt-oss-20b alone |
| 15 | `python td3/cd_td3.py analysis`, section "Wilson" | "0 wrong of 20: 0.0 % to 16.1 %" | found, same value as slide 3 |
