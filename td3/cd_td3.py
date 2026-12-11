"""TD 3 - configuration table, decision and analysis (sub-group DIA6 - Group 4).

Standard library only. Run from the repository root:

    python td3/cd_td3.py table                                   # td3/configuration-table.csv (15:30 table)
    python td3/cd_td3.py table --withdrawn openai/gpt-oss-120b   # td3/modified-case-table.csv (Step 5)
    python td3/cd_td3.py decision                                # Step 2: total cost per question
    python td3/cd_td3.py decision --withdrawn openai/gpt-oss-120b
    python td3/cd_td3.py analysis                                # Step 3: tipping points, Wilson intervals
    python td3/cd_td3.py hand                                    # the call computed by hand in td3/README.md
    python td3/cd_td3.py votes                                   # per-question decisions of both quorums
    python td3/cd_td3.py traces                                  # td3/traces-td3.csv: TD 1 traces + day model

Inputs (exact file names):
    td1/traces-td1.csv           TD 1 traces, every attempt (scored runs only: traces-A/B/C/D-corrected/E)
    td1/reference-td1.csv        the 20 references
    td3/traces-day-model.csv     day model, 20 replay lines (file of the day, unchanged)
    td3/day-prices.csv           dated prices of the day (file of the day, unchanged)

Rules applied (assignment TD 3, Step 1, and td1/methode-cout-en.md):
    - every attempt counts in `attempts`, retries included; a quorum counts every member, the routing
      rule counts the model it calls on each question;
    - a refused call (HTTP 429/401/404, or a network error with no counter) is an access failure: cost 0 when it
      has an HTTP status, N/A when it has neither status nor counter; it is not a known-usage attempt;
    - API equivalent = (input x input price + output x output price) / 1e6; Groq counts reasoning inside
      tokens_completion, so tokens_reasoning is never added (it is <= tokens_completion on every line);
    - a missing price or counter is N/A, never 0 (a line with no costed attempt has no known subtotal either); a line with any N/A attempt has a N/A total and a labelled
      known subtotal; real spend is a separate column and is never added to the API equivalent;
    - a member with no value stays in n and does not vote; a quorum abstains when no value reaches k votes;
    - modified case: the simulated HTTP 404 calls keep the nature of the traces they replace (real), as
      modified-case-en.md says to start again from the traces; trace_file names them "simulated 404".
"""
import argparse
import csv
import math
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TRACES_TD1 = ROOT / "td1" / "traces-td1.csv"
REFERENCES = ROOT / "td1" / "reference-td1.csv"
DAY_TRACES = ROOT / "td3" / "traces-day-model.csv"
DAY_PRICES = ROOT / "td3" / "day-prices.csv"

M120, M20 = "openai/gpt-oss-120b", "openai/gpt-oss-20b"
NORTH, QWEN, DOTS = "cohere/north-mini-code:free", "qwen/qwen3.8-27b", "dots-studio/dots-3-note-preview:free"
DAY = "inclusionai/ling-3.0-flash-sante:free"

# scored TD 1 run of each model (traces-E-Mathias.csv is the unscored second E run, left out)
SCORED = {M120: "traces-A.csv", M20: "traces-B.csv", NORTH: "traces-C.csv",
          QWEN: "traces-D-corrected.csv", DOTS: "traces-E.csv"}

# real spend evidence (no call is made today; replay lines are not consumption of the day)
SPEND_EVIDENCE = {
    M120: "gpt-oss-120b: Groq free tier, personal key, calls of 2026-10-21 (date_utc in traces-A.csv; "
          "td1/five-model-summary-en.csv, access_used); cost_native empty",
    M20: "gpt-oss-20b: Groq free tier, personal key, calls of 2026-10-21 (date_utc in traces-B.csv; "
         "td1/five-model-summary-en.csv, access_used); cost_native empty",
    QWEN: "qwen3.8-27b: Groq free tier, personal key, calls of 2026-10-21 (date_utc in traces-D-corrected.csv; "
          "td1/five-model-summary-en.csv, access_used); cost_native empty",
    NORTH: "north: OpenRouter :free route with provider.max_price=0, calls of 2026-10-21 "
           "(date_utc in traces-C.csv); cost_native=0 on every line",
    DOTS: "dots: OpenRouter :free route with provider.max_price=0, calls of 2026-10-21 "
          "(date_utc in traces-E.csv); cost_native=0 on every line",
    DAY: "day model: replay of the 2026-09-25 pilot run (date_utc in td3/traces-day-model.csv), cost_native=0, "
         ":free route; no consumption today",
}

# TD 2 routing rule (td2/C-routing/routing-rule.md, section 2; code td2/C-routing/atelier-routage.py)
FAMILY = {"C01": "F1", "C04": "F1", "C05": "F1", "C06": "F1", "C07": "F1", "C20": "F1",
          "C02": "F2", "C08": "F2", "C09": "F2", "C11": "F2", "C10": "F2b",
          "C03": "F3", "C12": "F3", "C13": "F3", "C14": "F3",
          "C15": "F4", "C16": "F4", "C17": "F4", "C18": "F4", "C19": "F4"}
ROUTE_FIRST = {"F1": M20, "F2": M120, "F2b": M20, "F3": M20, "F4": M20}
# fallback when the first model is unavailable (same rule): only free models that were 100 % on the family
ROUTE_FALLBACK = {"F1": [M120, QWEN, NORTH], "F2": [], "F2b": [M120, QWEN, DOTS],
                  "F3": [M120, QWEN, NORTH, DOTS], "F4": []}

CASES = [f"C{i:02d}" for i in range(1, 21)]
N = 20
REFUSED = {"401", "404", "429"}

COLUMNS = ["configuration", "panel", "threshold", "nature", "attempts", "access_failures",
           "known_usage_attempts", "costed_attempts", "input_tokens", "output_tokens",
           "api_equivalent_usd_ex_tax", "known_subtotal_usd_ex_tax", "api_equivalent_per_question_usd_ex_tax",
           "actual_spend_usd_ex_tax", "actual_spend_evidence", "correct", "incorrect", "abstentions",
           "price_date", "price_source", "trace_file", "limitations"]


# ---------------------------------------------------------------- loading
def read_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def load_prices():
    prices = {}
    for r in read_csv(DAY_PRICES):
        try:
            p_in, p_out = float(r["input_usd_per_million"]), float(r["output_usd_per_million"])
        except ValueError:
            p_in = p_out = None
        prices[r["model_id"]] = {"in": p_in, "out": p_out, "date": r["price_date"],
                                 "source": r["price_source"], "route": r["paid_route"]}
    return prices


def load_attempts():
    """model -> case -> list of attempt rows (file order = chronological order)."""
    by_file = {v: k for k, v in SCORED.items()}
    out = {m: {c: [] for c in CASES} for m in list(SCORED) + [DAY]}
    for r in read_csv(TRACES_TD1):
        m = by_file.get(r["source_file"])
        if m:
            r["_file"] = "td1/traces-td1.csv (source_file " + r["source_file"] + ")"
            out[m][r["case_id"]].append(r)
    for r in read_csv(DAY_TRACES):
        r["_file"] = "td3/traces-day-model.csv"
        out[DAY][r["case_id"]].append(r)
    return out


def references():
    return {r["case_id"]: r["revenue_cents"] for r in read_csv(REFERENCES)}


def withdraw(attempts, model):
    """Modified case: every call to `model` fails with HTTP 404, no answer, no token, no cost."""
    if not model:
        return attempts
    synthetic = {c: [{"http_status": "404", "error": "HTTP 404: model withdrawn (modified-case-en.md)",
                      "tokens_prompt": "", "tokens_completion": "", "verdict": "not_executed",
                      "value": "", "nature": "real", "_file": "modified-case-en.md (simulated 404)"}]
                 for c in CASES}
    return {**attempts, model: synthetic}


# ---------------------------------------------------------------- one attempt
def is_refused(a):
    st = a.get("http_status", "")
    return st in REFUSED or (st == "" and a.get("error", "") != "" and a.get("tokens_prompt", "") == "")


def attempt_cost(a, price):
    """(cost or None, input tokens or None, output tokens or None)."""
    if is_refused(a):
        return (0.0 if a.get("http_status") else None), 0, 0
    try:
        t_in, t_out = int(a["tokens_prompt"]), int(a["tokens_completion"])
    except (ValueError, KeyError):
        return None, None, None
    if price is None or price["in"] is None:
        return None, t_in, t_out
    return (t_in * price["in"] + t_out * price["out"]) / 1e6, t_in, t_out


def final_value(attempt_list):
    """Value of the last attempt, None when it produced no value (no call, refused, invalid SQL)."""
    if not attempt_list:
        return None
    last = attempt_list[-1]
    return last["value"] if last.get("verdict") in ("correct", "incorrect") else None


# ---------------------------------------------------------------- one configuration
def vote(values, k):
    """values: list of value-or-None for the n members. Returns the decided value or None (abstention)."""
    counts = Counter(v for v in values if v is not None)
    if not counts:
        return None
    best, nb = counts.most_common(1)[0]
    return best if nb >= k else None


def config_line(name, attempts, prices, refs, calls, decide, threshold, limitations):
    """calls: case -> list of models called; decide: case -> decided value or None."""
    tot = dict(attempts=0, access_failures=0, known=0, costed=0, t_in=0, t_out=0, cost=0.0, na=0)
    natures, files, models = set(), set(), set()
    for c in CASES:
        for m in calls[c]:
            models.add(m)
            for a in attempts[m][c]:
                tot["attempts"] += 1
                natures.add(a.get("nature", "real"))
                files.add(a["_file"])
                cost, t_in, t_out = attempt_cost(a, prices.get(m))
                if is_refused(a):
                    tot["access_failures"] += 1
                else:
                    tot["known"] += 1
                    tot["t_in"] += t_in or 0
                    tot["t_out"] += t_out or 0
                if cost is None:
                    tot["na"] += 1
                else:
                    tot["cost"] += cost
                    if not is_refused(a):
                        tot["costed"] += 1
    right = wrong = abst = 0
    for c in CASES:
        v = decide(c)
        if v is None:
            abst += 1
        elif v == refs[c]:
            right += 1
        else:
            wrong += 1
    assert right + wrong + abst == N, name
    complete = tot["na"] == 0
    ms = sorted(models)
    nat = sorted(natures)
    return {
        "configuration": name, "panel": " + ".join(ms), "threshold": threshold,
        "nature": " + ".join(nat),
        "attempts": tot["attempts"], "access_failures": tot["access_failures"],
        "known_usage_attempts": tot["known"], "costed_attempts": tot["costed"],
        "input_tokens": tot["t_in"], "output_tokens": tot["t_out"],
        "api_equivalent_usd_ex_tax": f"{tot['cost']:.6f}" if complete else "N/A",
        "known_subtotal_usd_ex_tax": "" if complete else (
            f"N/A (no costed attempt, coverage 0/{tot['known']} known-usage attempts)" if tot["costed"] == 0 else
            f"{tot['cost']:.6f} (known subtotal, coverage {tot['costed']}/{tot['known']} known-usage attempts; "
            f"{tot['na']} attempt(s) N/A)"),
        "api_equivalent_per_question_usd_ex_tax": f"{tot['cost'] / N:.8f}" if complete else "N/A",
        "actual_spend_usd_ex_tax": "0",
        "actual_spend_evidence": " | ".join(SPEND_EVIDENCE[m] for m in ms),
        "correct": right, "incorrect": wrong, "abstentions": abst,
        "price_date": " | ".join(f"{m}: {prices[m]['date']}" for m in ms),
        "price_source": " | ".join(f"{m}: {prices[m]['route']} ({prices[m]['source']})" for m in ms),
        "trace_file": " | ".join(sorted(files)),
        "limitations": limitations,
        "_cost": tot["cost"] if complete else None, "_known": tot["cost"] if tot["costed"] else None,
    }


def build_table(withdrawn=None):
    prices, refs = load_prices(), references()
    att = withdraw(load_attempts(), withdrawn)
    val = {m: {c: final_value(att[m][c]) for c in CASES} for m in att}
    lines = []
    common = "20 questions of this bench only; no general error rate"
    wd = f"; {withdrawn} withdrawn: 1 refused call (HTTP 404, simulated from modified-case-en.md) per question" \
        if withdrawn else ""

    def single(name, m, lim):
        lines.append(config_line(name, att, prices, refs, {c: [m] for c in CASES}, lambda c: val[m][c],
                                 "1-of-1", lim + ("" if m != withdrawn else wd)))

    single("1. gpt-oss-20b alone", M20, common)
    single("2. gpt-oss-120b alone", M120,
           common if withdrawn == M120 else
           common + "; C07 first attempt = timeout after 45 s, no status and no counter: cost N/A")
    single("3. day model alone (ling-3.0-flash-sante:free)", DAY,
           common + "; replay of the 2026-09-25 pilot run, not consumption of the day; "
                    "no paid route and no endpoint serves this model on 2026-12-02: cost N/A, not deployable")
    for name, panel, lim in [
        ("4. 2-of-3 quorum of TD 2", [M120, NORTH, QWEN],
         "north has no documented paid price: N/A; qwen: 6 HTTP 429 (C16-C19 once, C20 twice; cost 0), "
         "C20 no value" + ("" if withdrawn == M120 else "; C07 timeout of 120b: N/A")),
        ("5. 2-of-3 quorum of the day", [M120, M20, DAY],
         "day model: no price, no endpoint (N/A, replay)" + ("" if withdrawn == M120 else "; C07 timeout of 120b: N/A"))]:
        lines.append(config_line(name, att, prices, refs, {c: panel for c in CASES},
                                 lambda c, p=panel: vote([val[m][c] for m in p], 2), "2-of-3",
                                 common + "; " + lim + (wd if withdrawn in panel else "")))

    # 6. routing rule: first model of the family; if it is unavailable, next eligible free model, else abstain
    calls, decided, notes = {}, {}, []
    for c in CASES:
        fam = FAMILY[c]
        chain = [ROUTE_FIRST[fam]] + ROUTE_FALLBACK[fam]
        calls[c], decided[c] = [], None
        for m in chain:
            calls[c].append(m)
            if m != withdrawn:
                decided[c] = val[m][c]
                break
        if decided[c] is None and withdrawn:
            notes.append(c)
    lim6 = common + "; rule fitted on these same TD 1 traces (in-sample)"
    if not withdrawn:
        lim6 += "; complete: the rule sends C07 to gpt-oss-20b, never to the 120b whose C07 first attempt timed out"
    if withdrawn:
        lim6 += (f"; {withdrawn} withdrawn: F2 has no eligible free fallback, the 120b refill and paid route "
                 f"are gone (404), so the rule abstains on {', '.join(notes)}")
    lines.append(config_line("6. routing rule of TD 2", att, prices, refs, calls, lambda c: decided[c],
                             "1 model per question", lim6))
    if withdrawn:
        for ln in lines:
            ln["configuration"] += " (modified case)"
    return lines, calls, val, refs


def write_table(lines, path):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS, extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        w.writerows(lines)


# ---------------------------------------------------------------- decision and analysis
def total_per_question(ln, e, a):
    """Total cost per question = calls/20 + wrong/20 x E + abstentions/20 x A. None when calls are N/A."""
    risk = ln["incorrect"] / N * e + ln["abstentions"] / N * a
    calls = None if ln["_cost"] is None else ln["_cost"] / N
    return calls, risk, (None if calls is None else calls + risk)


def wilson(k, n=N, z=1.96):
    p = k / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return max(0.0, centre - half), min(1.0, centre + half)


def cmd_decision(args):
    lines, *_ = build_table(args.withdrawn)
    e, a = args.error_cost, args.abstention_cost
    print(f"Use case: revenue figure shown to the customer. Error E = {e} USD, abstention A = {a} USD.")
    print("total per question = calls/20 + wrong/20 x E + abstentions/20 x A (USD ex tax)\n")
    print(f"{'configuration':58} {'right/wrong/abst':>17} {'calls/question':>16} {'risk/question':>14} {'total':>12}")
    for ln in lines:
        calls, risk, tot = total_per_question(ln, e, a)
        cs = "N/A" if calls is None else f"{calls:.8f}"
        ts = "N/A" if tot is None else f"{tot:.6f}"
        if calls is None and ln["_known"] is not None:
            ts += f" (at least: known call subtotal {ln['_known'] / N:.8f}/q + risk {risk:.4f})"
        elif calls is None:
            ts += f" (no costed call; risk part {risk:.4f})"
        print(f"{ln['configuration']:58} {ln['correct']:>5}/{ln['incorrect']}/{ln['abstentions']:<9} "
              f"{cs:>16} {risk:>14.6f} {ts}")


def cmd_analysis(args):
    e, a = args.error_cost, args.abstention_cost
    base, *_ = build_table()
    mod, *_ = build_table(M120)
    l1, l6 = base[0], base[5]
    print("== Tipping point 1 (15:30 table): line 1 (20b alone) vs line 6 (routing rule); moving number E")
    dc = (l6["_cost"] - l1["_cost"]) / N
    dw = (l1["incorrect"] - l6["incorrect"]) / N
    da = (l6["abstentions"] - l1["abstentions"]) / N
    e_star = (dc + da * a) / dw
    print(f"  extra calls of routing per question = {l6['_cost'] / N:.8f} - {l1['_cost'] / N:.8f} = {dc:.8f} USD")
    print(f"  routing avoids {l1['incorrect'] - l6['incorrect']} wrong of 20, adds "
          f"{l6['abstentions'] - l1['abstentions']} abstentions of 20")
    print(f"  ({l1['incorrect'] - l6['incorrect']}/20) x E = {dc:.8f} + ({l6['abstentions'] - l1['abstentions']}/20) x {a}"
          f"  =>  E* = {e_star:.6f} USD per error")
    m1, m6 = mod[0], mod[5]
    print("\n== Tipping point 2 (modified case): line 1 (20b alone) vs line 6 (routing, abstains on F2); moving number E")
    dc2 = (m1["_cost"] - m6["_cost"]) / N
    e2 = (m6["abstentions"] - m1["abstentions"]) * a / (m1["incorrect"] - m6["incorrect"]) - dc2 * N / (
        m1["incorrect"] - m6["incorrect"])
    print(f"  calls per question: 20b alone {m1['_cost'] / N:.8f}, routing {m6['_cost'] / N:.8f}")
    print(f"  20b alone: {m1['incorrect']} wrong, {m1['abstentions']} abst of 20; routing: {m6['incorrect']} wrong, "
          f"{m6['abstentions']} abst of 20")
    print(f"  {m1['_cost'] / N:.8f} + ({m1['incorrect']}/20) E = {m6['_cost'] / N:.8f} + ({m6['abstentions']}/20) x {a}"
          f"  =>  E* = {e2:.4f} USD per error")
    print("\n== Wilson 95 % intervals on 20 questions (z = 1.96)")
    for k in range(0, 4):
        lo, hi = wilson(k)
        print(f"  {k} wrong of 20: {lo * 100:.1f} % to {hi * 100:.1f} %")
    print("\n== Sensitivity: error cost per question at the observed frequency and at the upper bound "
          f"(E = {e} USD, A = {a} USD)")
    for ln in base:
        lo, hi = wilson(ln["incorrect"])
        calls = "N/A" if ln["_cost"] is None else f"{ln['_cost'] / N:.8f}"
        obs = ln["incorrect"] / N * e + ln["abstentions"] / N * a
        up = hi * e + ln["abstentions"] / N * a
        print(f"  {ln['configuration']:48} wrong {ln['incorrect']} of 20 -> upper {hi * 100:.1f} %;"
              f" calls/q {calls}; total/q observed {obs:.4f} + calls, at upper bound {up:.4f} + calls")


def cmd_hand(_args):
    prices, att = load_prices(), load_attempts()
    a = att[M20]["C01"][-1]
    p = prices[M20]
    t_in, t_out = int(a["tokens_prompt"]), int(a["tokens_completion"])
    print(f"gpt-oss-20b, C01: {t_in} input x {p['in']} + {t_out} output x {p['out']} USD per million")
    print(f"= ({t_in * p['in']:.2f} + {t_out * p['out']:.2f}) / 1,000,000 = {(t_in * p['in'] + t_out * p['out']) / 1e6:.8f} USD ex tax"
          f"  (price {p['route']}, {p['date']}, {p['source']}; tokens_reasoning {a['tokens_reasoning']} already "
          f"inside tokens_completion)")


def cmd_traces(_args):
    """td3/traces-td3.csv: the scored TD 1 traces plus the 20 day-model lines (one trace table, Step 1)."""
    by_file = set(SCORED.values())
    rows = [r for r in read_csv(TRACES_TD1) if r["source_file"] in by_file]
    for r in read_csv(DAY_TRACES):
        r["source_file"] = "td3/traces-day-model.csv"
        rows.append(r)
    out = ROOT / "td3" / "traces-td3.csv"
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"written: {out.relative_to(ROOT)} ({len(rows)} attempts: "
          f"{len(rows) - 20} scored TD 1 + 20 day model)")


def cmd_votes(args):
    _, _, val, refs = build_table(args.withdrawn)
    short = {M120: "120b", M20: "20b", NORTH: "north", QWEN: "qwen", DAY: "day"}
    for title, panel in [("TD 2 quorum (120b, north, qwen)", [M120, NORTH, QWEN]),
                         ("quorum of the day (120b, 20b, day)", [M120, M20, DAY])]:
        print(f"== {title}, k = 2" + (f", {args.withdrawn} withdrawn" if args.withdrawn else ""))
        for c in CASES:
            vs = [val[m][c] if m != args.withdrawn else None for m in panel]
            d = vote(vs, 2)
            verdict = "abstain" if d is None else ("correct" if d == refs[c] else "WRONG CONSENSUS")
            print(f"  {c} ref {refs[c]:>8}: " + ", ".join(f"{short[m]}={v}" for m, v in zip(panel, vs))
                  + f" -> {verdict}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["table", "decision", "analysis", "hand", "votes", "traces"])
    ap.add_argument("--withdrawn", default=None, help="model id withdrawn (modified case), e.g. openai/gpt-oss-120b")
    ap.add_argument("--out", default=None)
    ap.add_argument("--error-cost", type=float, default=40.0, help="USD per wrong figure (td3/decision.md)")
    ap.add_argument("--abstention-cost", type=float, default=2.0, help="USD per abstention (td3/decision.md)")
    args = ap.parse_args()
    if args.command == "table":
        lines, *_ = build_table(args.withdrawn)
        out = Path(args.out) if args.out else ROOT / "td3" / (
            "modified-case-table.csv" if args.withdrawn else "configuration-table.csv")
        write_table(lines, out)
        for ln in lines:
            print(f"{ln['configuration']:58} att {ln['attempts']:>3} fail {ln['access_failures']:>2} "
                  f"costed {ln['costed_attempts']:>3}/{ln['known_usage_attempts']:<3} "
                  f"tok {ln['input_tokens']:>6}/{ln['output_tokens']:<6} "
                  f"API {ln['api_equivalent_usd_ex_tax']:>9} per q {ln['api_equivalent_per_question_usd_ex_tax']:>11} "
                  f"R/W/A {ln['correct']}/{ln['incorrect']}/{ln['abstentions']}")
        print(f"written: {out.relative_to(ROOT)}")
    else:
        {"decision": cmd_decision, "analysis": cmd_analysis, "hand": cmd_hand, "votes": cmd_votes,
         "traces": cmd_traces}[args.command](args)


if __name__ == "__main__":
    sys.exit(main())
