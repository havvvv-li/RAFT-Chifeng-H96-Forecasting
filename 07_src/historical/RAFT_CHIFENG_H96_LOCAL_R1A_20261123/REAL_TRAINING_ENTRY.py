"""Formal development fit entry with mandatory Ed25519 grant."""
import argparse
from pathlib import Path

from src.formal_runner import run_signed_fit


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--grant-id", required=True)
    parser.add_argument("--stage", required=True)
    parser.add_argument("--fit", required=True)
    args = parser.parse_args()
    result = run_signed_fit(args.grant_id, args.stage, args.fit, Path(__file__).resolve().parent)
    print(f"Completed registered development fit in {result}")


if __name__ == "__main__":
    main()

