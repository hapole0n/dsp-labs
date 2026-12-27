"""dsplab claims, dsplab results, dsplab alias, dsplab filter."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

from . import __version__, claims, fir, sampling, windows


def _claims(args: argparse.Namespace) -> None:
    chosen = [c for c in claims.CLAIMS if not args.which or c.id in args.which or c.lab in args.which]
    if not chosen:
        sys.exit(f"no statement {' '.join(args.which)}, try 7b or 7b.4")
    for c in chosen:
        print(f"{c.id}  {c.verdict.upper()}")
        print(f"  2024: {c.said if args.pl else c.said_en}")
        print(f"  now:  {claims.found(c, c.run(), 'pl' if args.pl else 'en')}\n")
    if not args.which:
        n = claims.count()
        print(f"{len(claims.CLAIMS)} statements: {n['right']} right, {n['partly']} partly right, {n['wrong']} wrong")


def _results(args: argparse.Namespace) -> None:
    root = Path(args.folder)
    results = claims.run_all()
    out = {"version": __version__, "count": claims.count(), "claims": results}
    (root / "results.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    (root / "docs").mkdir(exist_ok=True)
    for language, name in (("en", "claims.md"), ("pl", "claims.pl.md")):
        (root / "docs" / name).write_text(claims.table(results, language), encoding="utf-8", newline="\n")
    print(f"{root / 'results.json'}, docs/claims.md, docs/claims.pl.md")


def _alias(args: argparse.Namespace) -> None:
    seen = sampling.alias(args.f, args.fs)
    way = "stands still" if seen == 0 else "forwards" if seen > 0 else "backwards"
    if abs(seen) == args.fs / 2:
        way = "jumps from one side to the other, the direction cannot be seen"
    print(f"{args.f:g} Hz with {args.fs:g} samples per second looks like {abs(seen):g} Hz, {way}")


def _filter(args: argparse.Namespace) -> None:
    make = {"lowpass": fir.lowpass, "highpass": fir.highpass, "bandpass": fir.bandpass, "bandstop": fir.bandstop}[
        args.kind
    ]
    wanted = 1 if args.kind.endswith(("lowpass", "highpass")) else 2
    if len(args.cut) != wanted:
        sys.exit(f"{args.kind} needs {wanted} frequencies")
    try:
        h = make(args.order, *[c / (args.fs / 2) for c in args.cut], args.window)
    except ValueError as error:
        sys.exit(str(error))
    f = np.linspace(0, 1, 11)
    for x, g in zip(f, np.abs(windows.response(h, f)), strict=True):
        print(f"{x * args.fs / 2:10.1f} Hz  gain {g:8.4f}")


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(prog="dsplab", description=__doc__)
    p.add_argument("--version", action="version", version=__version__)
    sub = p.add_subparsers(required=True)
    c = sub.add_parser("claims", help="the statements of 2024 and what the experiments show")
    c.add_argument("which", nargs="*", help="a lab (7b) or a statement (7b.4), nothing means all")
    c.add_argument("--pl", action="store_true", help="in Polish, with the words of the reports")
    c.set_defaults(run=_claims)
    r = sub.add_parser("results", help="run everything, write results.json and docs/claims.md")
    r.add_argument("--folder", default=".", help="root of the repository")
    r.set_defaults(run=_results)
    a = sub.add_parser("alias", help="what a tone looks like after sampling")
    a.add_argument("f", type=float, help="frequency in Hz")
    a.add_argument("fs", type=float, help="samples per second")
    a.set_defaults(run=_alias)
    f = sub.add_parser("filter", help="gain of a windowed FIR filter")
    f.add_argument("kind", choices=["lowpass", "highpass", "bandpass", "bandstop"])
    f.add_argument("cut", type=float, nargs="+", help="one or two frequencies in Hz")
    f.add_argument("--order", type=int, default=120)
    f.add_argument("--fs", type=float, default=5000)
    f.add_argument("--window", choices=windows.NAMES, default="hamming")
    f.set_defaults(run=_filter)
    args = p.parse_args(argv)
    args.run(args)


if __name__ == "__main__":
    main()
