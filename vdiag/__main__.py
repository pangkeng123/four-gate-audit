# -*- coding: utf-8 -*-
"""CLI: python -m vdiag <input.json> [--human] [--out result.json] [--case NAME]

Public mode is oracle-free (G1-G3 only). Gate 4 is an external mechanism
judgment kept in a private local profile:
    python -m vdiag --init-profile
    python -m vdiag <input.json> --profile ~/.vdiag/g4_profile.json --show-g4
"""
import argparse
import json
import sys

from .core import diagnose
from .profile import init_profile, load_profile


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
        if "G4_mechanism" in g:
            print(f"  G4 mechanism: {g['G4_mechanism']['status']} (private profile)")
        if "profile_attached" in res:
            kn = res["manual_knobs"]
            print(f"  manual knobs: multiplier={kn['v_alpha_multiplier']} g2_r_min={kn['g2_r_min']} alpha={kn['alpha']}")
        print(f"  top bins    : {[b['bin'] for b in res['top_contributing_bins']]}")
    print("\nNOTE: V_diag only flags that the assumed q is unreliable; it does not identify")
    print("the generating mechanism.")


def main(argv=None):
    p = argparse.ArgumentParser(
        prog="python -m vdiag",
        description="Oracle-free pre-flight null-distribution check for high-dimensional screening.",
    )
    p.add_argument("input", nargs="?", help="input JSON path, or '-' for stdin")
    p.add_argument("--case", help="run only the case whose name contains this substring")
    p.add_argument("--alpha", type=float, default=None, help="override significance level")
    p.add_argument("--rho", type=float, default=None, help="equicorrelation for design-effect correction")
    p.add_argument("--human", action="store_true", help="print human-readable summary")
    p.add_argument("--out", help="write JSON result to this path")
    p.add_argument("--init-profile", nargs="?", const=True, default=None,
                   help="create a blank private profile at ~/.vdiag/g4_profile.json or PATH")
    p.add_argument("--profile", help="load a private local profile (manual knobs; G4 stays hidden by default)")
    p.add_argument("--show-g4", action="store_true", help="with --profile, include the G4 verdict (no M1-M4 text)")
    p.add_argument("--include-private", action="store_true", help="with --show-g4, include M1-M4 text in output")
    args = p.parse_args(argv)

    if args.init_profile:
        target = None if args.init_profile is True else args.init_profile
        path, created = init_profile(target)
        print(("created " if created else "exists: ") + path)
        return

    if not args.input:
        p.error("input is required unless --init-profile is used")

    profile = load_profile(args.profile) if args.profile else None
    doc = _load(args.input)
    cases, title = _cases(doc)
    if args.case:
        cases = [c for c in cases if args.case in str(c.get("name", ""))]
        if not cases:
            p.error(f"no case matching --case {args.case!r}")

    results = [diagnose(c, alpha=args.alpha, rho=args.rho, profile=profile,
                        show_g4=args.show_g4, include_private=args.include_private)
               for c in cases]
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
