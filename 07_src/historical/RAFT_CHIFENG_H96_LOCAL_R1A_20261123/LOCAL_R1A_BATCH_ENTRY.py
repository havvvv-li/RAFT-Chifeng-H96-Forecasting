"""Researcher-run local R1-A entry, independent of the signed production entry."""
import argparse
import json
from pathlib import Path

from src.local_r1a import campaign


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--preflight", action="store_true", help="Validate only; do not create outputs or fit")
    args = parser.parse_args()
    result = campaign(Path(__file__).resolve().parent, preflight_only=args.preflight)
    print(json.dumps(result, ensure_ascii=True) if args.preflight else str(result))


if __name__ == "__main__":
    main()

