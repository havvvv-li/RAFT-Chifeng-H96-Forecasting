"""Public entry point prioritizes the gate before importing or allocating model data."""
import argparse
from pathlib import Path

from src.runner import require_preparation_scope, run_synthetic
from src.plan import Fit


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--scope", default="PREPARATION_ONLY")
    parser.add_argument("--authorization-file")
    parser.add_argument("--output")
    parser.add_argument("--grant-id")
    parser.add_argument("--stage")
    parser.add_argument("--fit")
    args = parser.parse_args()
    if args.scope == "real" and args.grant_id and args.stage and args.fit and not args.authorization_file:
        from src.authorization import load_preflight
        load_preflight(args.grant_id, Path(__file__).resolve().parent, args.stage, args.fit)
        raise PermissionError("PREPARATION_ONLY: grant verified; real execution is disabled")
    require_preparation_scope(args.scope, args.authorization_file)
    if any((args.grant_id, args.stage, args.fit)):
        parser.error("Formal preflight options are unavailable in synthetic scope")
    if not args.output:
        parser.error("Synthetic output directory is required")
    run_synthetic(Fit("Uni-Wind", 96, 20, 0), args.output)


if __name__ == "__main__":
    main()

