# TD 3 - Prompts as used

**Model calls.** No model was called for the SQL questions during TD 3. The day-model lines are a replay supplied by the instructors (`td3/traces-day-model.csv`), and the 404 calls of the modified case are simulated from `td3/modified-case-en.md`.

**Coding assistance.** Claude (Anthropic), 11 December 2026, in one chat session. It wrote `td3/cd_td3.py` and the first drafts of the TD 3 markdown files, then fixed them after a review. Every figure is printed by `cd_td3.py` from the traces. The use-case costs (E = 40 USD, A = 2 USD) were proposed by the assistant and kept by the group. Below are the prompts as typed, in order (the four files of the day were also attached as files in the chat).

## 1. Prompts typed in the chat (verbatim)

1.
   ```text
   https://storage.googleapis.com/docs.g.quanticfactory.io/ESILV/next-generation-ai/latest/students/kit-td1/enonce-td3-en.html

   https://github.com/Mocu1t/esilv-nextgenai-td-DIA6-group4
   ```
2.
   ```text
   The four files of the day are at this address from 13:30: `https://storage.googleapis.com/docs.g.quanticfactory.io/ESILV/next-generation-ai/latest/students/td3-day/index.html`.
   ```
3.
   ```text
   Let's also not push anything to the git hub for now. I'm only working on Pair C work and teamates are working on A and B. Prepare them as well in case I need it but show me only part C when you are done.
   ```
4. The four files of the day attached, with no text: `modified-case-en.md`, `traces-day-model.jsonl`, `traces-day-model.csv`, `day-prices.csv`.
5.
   ```text
   Push the updated files on to the github and aurelienpayen on them
   ```
   Answers to the assistant's two questions: push route "I'll reconnect GitHub"; aurelienpayen "Co-author".
6.
   ```text
   try now
   ```
   (twice)
7.
   ```text
   Do everything yourself on my computer. You are allowed to open apps and run command lines (ask me before running them with yes/no)
   ```
8.
   ```text
   yes
   ```
   ```text
   yes, don't ask me for permission anymore
   ```
9.
   ```text
   Also run the work for Pair A (Step 1): the calls, the tokens, the coverage and the two cost columns of each configuration, at the prices of the day
   ```
10.
    ```text
    Run a sub agent to check the github for improvement on your work
    ```
11.
    ```text
    Fix all of the issues that you found (if there is a thing to change because of disparities such as the 0.0007 instead of 0.00068, edit the td3 instead of the others td).
    ```

## 2. Prompt of the review sub-agent (written by the assistant, prompt 10)

A second Claude instance reviewed the pushed repository (commit `922bccb`), read-only. Its brief: check each step against the online TD 3 assignment; recompute every line of both tables, both quorums, the routing choices, the tipping points and the Wilson intervals with its own script (not `cd_td3.py`); check every figure and link of `slide3-sources.md`, `slides.md` and `decision.md`; run the README rebuild commands from a fresh clone and confirm `git diff` is empty; check consistency between the documents; look for the em dash character; report a prioritized list (errors costing marks, gaps against the assignment, smaller improvements). Its findings and the fixes are in the commit that follows it (message "TD3: fixes after review").
