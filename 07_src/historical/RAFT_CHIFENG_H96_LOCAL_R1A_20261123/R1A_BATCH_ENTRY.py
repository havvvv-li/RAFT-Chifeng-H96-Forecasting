"""Run the one signed R1-A campaign and stop at the review boundary."""
import argparse
from pathlib import Path
from src.r1a_campaign import campaign


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--grant-id", required=True)
    args = parser.parse_args()
    audit = campaign(args.grant_id, Path(__file__).resolve().parent)
    print(f"R1-A audit: {audit}")


if __name__ == "__main__":
    main()

