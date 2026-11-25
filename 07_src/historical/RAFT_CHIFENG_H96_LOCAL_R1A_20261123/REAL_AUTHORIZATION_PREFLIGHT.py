"""Verify a development-fit grant without opening data or creating output."""
import argparse
from pathlib import Path

from src.authorization import AuthorizationDenied, load_preflight


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--grant-id", required=True)
    parser.add_argument("--stage", required=True)
    parser.add_argument("--fit", required=True)
    args = parser.parse_args()
    try:
        grant = load_preflight(args.grant_id, Path(__file__).resolve().parent, args.stage, args.fit)
    except AuthorizationDenied as error:
        parser.exit(2, f"{error}\n")
    print(f"Authorization metadata verified for {grant['grant_id']}; PREPARATION_ONLY, execution disabled.")


if __name__ == "__main__":
    main()

