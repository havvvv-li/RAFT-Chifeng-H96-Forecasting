"""Public entry point prioritizes the gate before importing or allocating model data."""
import argparse

from src.runner import require_preparation_scope, run_synthetic
from src.plan import Fit


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--scope", default="PREPARATION_ONLY")
    parser.add_argument("--authorization-file")
    parser.add_argument("--output")
    args = parser.parse_args()
    require_preparation_scope(args.scope, args.authorization_file)
    if not args.output:
        parser.error("Synthetic output directory is required")
    run_synthetic(Fit("Uni-Wind", 96, 20, 0), args.output)


if __name__ == "__main__":
    main()

