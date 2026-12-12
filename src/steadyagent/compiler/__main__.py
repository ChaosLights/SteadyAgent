"""CLI: python -m steadyagent.compiler --domain retail"""

from __future__ import annotations

import argparse
import sys

from loguru import logger

from steadyagent.compiler.compile import PolicyCompiler, write_outputs
from steadyagent.config import DEFAULT_COMPILER_MODEL


def main(argv=None) -> int:
    from steadyagent.utf8 import ensure_utf8_mode

    ensure_utf8_mode()
    ap = argparse.ArgumentParser(description="Compile a tau2 domain policy into executable checks.")
    ap.add_argument("--domain", required=True, help="tau2 domain, e.g. retail or airline")
    ap.add_argument("--model", default=DEFAULT_COMPILER_MODEL, help="Claude model for compiling")
    ap.add_argument("--tools", nargs="*", help="only compile these tools (debugging)")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--out-dir", default=None,
                    help="output folder (default compiled/); ensemble runs go to compiled/runs/<domain>/runK")
    args = ap.parse_args(argv)
    logger.remove()
    logger.add(sys.stderr, level="INFO")
    comp = PolicyCompiler(args.domain, model=args.model, workers=args.workers)
    cp = comp.run(only_tools=args.tools)
    from pathlib import Path

    paths = write_outputs(cp, comp.tests, *([Path(args.out_dir)] if args.out_dir else []))
    s = cp.stats
    print(f"Compiled {args.domain}: {s['rules']} rules, {s['conditions']} conditions {s['by_kind']}, "
          f"verified={s['verified']}, unverified={s['unverified']}, cost=${s['usage']['cost']:.3f}")
    for k, p in paths.items():
        print(f"  {k}: {p}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
