# -*- coding: utf-8 -*-
"""Convert digit-root history into a vdiag input JSON.

Three input modes are accepted:

  --from-results   per-match result JSON (list of {date, score_odds, goals_odds, ...}),
                   with dr(odds) applied to odds and counts binned by date;
                   emits holdout plus single-day regime-shift cases.

  CSV  (one period per row, first column is the period label):
      period,1,2,3,4,5,6,7,8,9
      2026-11-20,0,1,0,0,1,0,0,3,2
      ...

  JSON:
      {"periods": [{"label": "2026-11-20", "counts": [0,1,0,0,1,0,0,3,2]}, ...],
       "baseline": [optional list of k counts or probabilities]}

The assumed null q is estimated from the baseline periods (all periods by default),
or taken from --baseline / the JSON "baseline" field. Use --holdout N to estimate q
from the earlier periods and test only the last N periods (recommended: avoids an
in-sample baseline that partly contains the signal being tested).

Examples:
  python tools/make_digitroot_example.py --input my_100_periods.csv --holdout 20
  python tools/make_digitroot_example.py --input my_100_periods.json --out examples/digitroot_drift.json
"""
import argparse
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def dr(s):
    """Digital root of an odds string (digits only, decimal point removed)."""
    s = str(s).replace(",", "").replace(".", "")
    n = sum(int(c) for c in s if c.isdigit())
    while n >= 10:
        n = sum(int(c) for c in str(n))
    return n


def build_from_results(path, holdout_days=6, kinds=("score", "goal")):
    """Bin per-match odds roots by date and emit holdout + single-day alarm cases."""
    rows = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    fields = {"score": "score_odds", "goal": "goals_odds"}
    cases = []
    for kind in kinds:
        field = fields[kind]
        by_day = defaultdict(Counter)
        for r in rows:
            v = r.get(field)
            if v in (None, "", 0):
                continue
            by_day[r["date"]][dr(v)] += 1
        days = sorted(by_day)
        if len(days) <= holdout_days:
            raise ValueError("need more dates than holdout_days")
        base = Counter()
        for d in days[:-holdout_days]:
            base.update(by_day[d])
        q = [base[i] / sum(base.values()) for i in range(1, 10)]
        q_round = [round(x, 8) for x in q]
        test_days = days[-holdout_days:]
        batches = [{"label": d, "counts": [by_day[d][i] for i in range(1, 10)]}
                   for d in test_days]
        half = len(batches) // 2
        cases.append({
            "name": f"{kind}_odds_root_holdout{holdout_days}",
            "k": 9, "alpha": 0.05, "q": q_round, "batches": batches,
            "split_halves": {"A": batches[:half], "B": batches[half:]},
            "notes": f"Baseline q from {len(days) - holdout_days} earlier dates "
                     f"({sum(base.values())} matches); tested on last {holdout_days} dates "
                     f"({sum(b['counts'][i] for b in batches for i in range(9))} matches). "
                     "Bins are odds digital roots 1..9 (dr(odds)); batches are dates.",
        })
        # Strongest single-day deviation against the same baseline (thesis: single-day
        # regime shifts can break q even when multi-day aggregates stay compatible).
        def _v(c):
            n = sum(c)
            chi2 = sum(((c[i] - n * q[i]) / (n * q[i]) ** 0.5) ** 2 for i in range(9))
            return (chi2 / 8.0) ** 0.5
        v_alpha = 1.3923  # sqrt(chi2_{8,0.95}/8)
        best = max(((d, [by_day[d][i] for i in range(1, 10)]) for d in days),
                   key=lambda x: _v(x[1]))
        day, counts = best
        cases.append({
            "name": f"single_day_shift_{kind}_{day}",
            "k": 9, "alpha": 0.05, "q": q_round,
            "batches": [{"label": day, "counts": counts}],
            "notes": f"Single date {day} with the largest pooled deviation against the same "
                     "historical baseline q; v_alpha = 1.3923 for k=9, alpha=0.05. "
                     "Illustrates a one-day regime shift, not a forward prediction.",
        })
    return {
        "title": "Digit-root baseline drift (real odds-root bins)",
        "description": "Real binned counts from per-match odds; digital root is taken on "
                       "odds (dr(odds)), bins 1..9, batches by date. Baseline q is estimated "
                       "from earlier dates only (holdout). V_diag flags whether the assumed "
                       "historical baseline q is reliable; it does not predict future dates.",
        "source": "per-match settled-odds archive (local file: " + Path(path).name + ")",
        "baseline_derivation": f"empirical odds-root distribution from first "
                               f"{len(days) - holdout_days} dates; holdout={holdout_days} dates",
        "cases": cases,
    }


def read_rows(path):
    text = Path(path).read_text(encoding="utf-8-sig").strip()
    if path.lower().endswith(".json"):
        data = json.loads(text)
        rows = [(r["label"], [float(x) for x in r["counts"]]) for r in data["periods"]]
        baseline = data.get("baseline")
        return rows, baseline
    reader = csv.reader(text.splitlines())
    header = next(reader)
    rows = []
    for line in reader:
        if not line or not any(x.strip() for x in line):
            continue
        label = line[0].strip()
        counts = [float(x) for x in line[1:]]
        rows.append((label, counts))
    return rows, None


def summarize(counts_list):
    k = len(counts_list[0])
    acc = [0.0] * k
    for c in counts_list:
        if len(c) != k:
            raise ValueError("all rows must have the same number of bins")
        if any(x < 0 for x in c):
            raise ValueError("counts must be non-negative")
        for i, x in enumerate(c):
            acc[i] += x
    total = sum(acc)
    if total <= 0:
        raise ValueError("baseline counts sum to zero")
    return [x / total for x in acc]


def build(rows, baseline, source_label, holdout=0, k_override=None):
    if not rows:
        raise ValueError("no periods found")
    k = k_override or len(rows[0][1])
    for label, c in rows:
        if len(c) != k:
            raise ValueError(f"row {label} has {len(c)} bins, expected {k}")

    if baseline is not None:
        q = [float(x) for x in baseline]
        if len(q) != k:
            raise ValueError("baseline length must equal k")
        baseline_desc = "supplied baseline"
        test_rows = rows
    elif holdout > 0:
        if holdout >= len(rows):
            raise ValueError("holdout must be smaller than the number of periods")
        q = summarize([c for _, c in rows[:-holdout]])
        baseline_desc = f"empirical baseline from first {len(rows) - holdout} periods"
        test_rows = rows[-holdout:]
    else:
        q = summarize([c for _, c in rows])
        baseline_desc = ("in-sample baseline from ALL periods (warning: the tested periods "
                         "contribute to q; prefer --holdout N or an external baseline)")
        test_rows = rows

    batches = [{"label": label, "counts": [int(x) if x.is_integer() else x for x in c]}
               for label, c in test_rows]
    half = len(batches) // 2
    split_halves = {"A": batches[:half], "B": batches[half:]} if half >= 1 else None

    case = {
        "name": "digitroot_baseline_drift",
        "k": k,
        "alpha": 0.05,
        "q": [round(x, 8) for x in q],
        "batches": batches,
        "notes": f"Baseline q: {baseline_desc}. Tested periods: {len(batches)}. "
                 "Batches are independent periods; split_halves divides them by period "
                 "order, not by bin position.",
    }
    if split_halves:
        case["split_halves"] = split_halves

    return {
        "title": "Digit-root baseline drift (binned period counts)",
        "description": "Empirical baseline q vs binned period counts. V_diag flags whether "
                       "the assumed historical baseline q is reliable for these periods; "
                       "it does not predict future periods or identify a mechanism.",
        "source": source_label,
        "baseline_derivation": baseline_desc,
        "cases": [case],
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input", help="CSV or JSON file with binned period counts")
    ap.add_argument("--from-results", help="per-match result JSON; computes dr(odds) and bins by date")
    ap.add_argument("--holdout-days", type=int, default=6,
                    help="for --from-results: days held out for testing (default 6)")
    ap.add_argument("--kind", choices=("score", "goal", "both"), default="both",
                    help="for --from-results: which odds column to root")
    ap.add_argument("--out", default="examples/digitroot_drift.json", help="output JSON path")
    ap.add_argument("--holdout", type=int, default=0,
                    help="for --input: use last N periods as test batches, baseline from earlier periods")
    ap.add_argument("--k", type=int, default=None, help="number of bins (auto-detected)")
    args = ap.parse_args()

    if args.from_results:
        kinds = ("score", "goal") if args.kind == "both" else (args.kind,)
        doc = build_from_results(args.from_results, args.holdout_days, kinds)
    elif args.input:
        rows, baseline = read_rows(args.input)
        doc = build(rows, baseline, str(args.input), args.holdout, args.k)
    else:
        ap.error("provide --input or --from-results")
    out = Path(args.out)
    if not out.is_absolute():
        out = ROOT / out
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {out}  k={doc['cases'][0]['k']}  batches={len(doc['cases'][0]['batches'])}")
    print(f"baseline: {doc['baseline_derivation']}")


if __name__ == "__main__":
    main()
