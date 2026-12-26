# -*- coding: utf-8 -*-
"""CLI: python -m vdiag <input.json> [--human] [--out result.json] [--case NAME]"""
import argparse
import json
import sys

from .core import diagnose


def _load(path):
    if path == "-":
        return json.load(sys.stdin)
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _cases(doc):
    if isinstance(doc, dict) and "cases" in doc:
        return doc["cases"], doc.get("title", doc.get("name", "unnamed"))
    return [doc], doc.get("title", doc.get("name", "unnamed"))


def _human(doc, results):
    print("=" * 78)
    print(doc.get("title", "V_diagnostic"))
    if doc.get("description"):
        print(doc["description"])
    print("=" * 78)
    for res in results:
        g = res["gates"]
        print(f"\n{res['name']}")
        print(f"  status      : {res['status']}")
        print(f"  V_diag      : {res['V_diag']:.4f}  (threshold {res['v_alpha_corrected']:.4f}, alpha={res['alpha']})")
        print(f"  chi2_pool   : {res['chi2_pool']:.2f}  (k={res['k']}, m={res['m_batches']}, n={res['n_total']})")
        print(f"  G1 BH-FDR   : {g['G1_BH_FDR']['status']} ({g['G1_BH_FDR']['rejected_batches']}/{g['G1_BH_FDR']['m_batches']} batches)")
        rval = g['G2_split_half_r']['r']
        print(f"  G2 split r  : {g['G2_split_half_r']['status']}" + (f" (r={rval})" if rval is not None else " (supply split_halves)"))
        print(f"  G3 V_norm   : {g['G3_V_norm']['status']}")
        print(f"  G4 mechanism: REQUIRES_EXTERNAL_M -> {g['G4_mechanism']['checklist']}")
        print(f"  top bins    : {[b['bin'] for b in res['top_contributing_bins']]}")
    print("\nNOTE: V_diag only flags that the assumed q is unreliable; it does not identify")
    print("the generating mechanism. G4 requires external mechanism facts and controls.")


def main(argv=None):
    p = argparse.ArgumentParser(
        prog="python -m vdiag",
        description="Oracle-free pre-flight null-distribution check for high-dimensional screening.",
    )
    p.add_argument("input", help="input JSON path, or '-' for stdin")
    p.add_argument("--case", help="run only the case whose name contains this substring")
    p.add_argument("--alpha", type=float, default=None, help="override significance level")
    p.add_argument("--rho", type=float, default=None, help="equicorrelation for design-effect correction")
    p.add_argument("--human", action="store_true", help="print human-readable summary")
    p.add_argument("--out", help="write full JSON result to this path")
    args = p.parse_args(argv)

    doc = _load(args.input)
    cases, title = _cases(doc)
    if args.case:
        cases = [c for c in cases if args.case in str(c.get("name", ""))]
        if not cases:
            p.error(f"no case matching --case {args.case!r}")

    results = [diagnose(c, alpha=args.alpha, rho=args.rho) for c in cases]
    out = {
        "title": title,
        "case_count": len(results),
        "results": results,
    }
    if args.human:
        _human(doc, results)
    else:
        print(json.dumps(out, ensure_ascii=False, indent=2))
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(out, f, ensure_ascii=False, indent=2)
        if args.human:
            print(f"\nsaved {args.out}")


if __name__ == "__main__":
    main()
