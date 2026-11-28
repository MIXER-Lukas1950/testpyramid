"""Command-line interface for testpyramid.

Examples:

    testpyramid scan tests/
    testpyramid scan tests/ --verbose
    testpyramid flakes --tests 10000 --rate 0.1
"""

import argparse
import sys
from pathlib import Path

from testpyramid import flakes, report
from testpyramid.classify import classify_path


def build_parser() -> argparse.ArgumentParser:
    """Create the argument parser with the scan and flakes commands."""
    parser = argparse.ArgumentParser(
        prog="testpyramid",
        description="Check a pytest suite against Google's test sizes and pyramid.",
    )
    commands = parser.add_subparsers(dest="command", required=True)

    scan = commands.add_parser("scan", help="classify the tests in a file or folder")
    scan.add_argument("path", type=Path, help="test file or folder to scan")
    scan.add_argument(
        "-v", "--verbose", action="store_true", help="explain the size of every test"
    )

    flake = commands.add_parser("flakes", help="estimate the cost of flaky tests")
    flake.add_argument("--tests", type=int, default=10_000, help="tests per run")
    flake.add_argument(
        "--rate", type=float, default=0.1, help="flaky rate per test, in percent"
    )
    flake.add_argument("--runs", type=int, default=1, help="suite runs per day")
    flake.add_argument(
        "--minutes", type=float, default=30, help="minutes to investigate one flake"
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    """Run the command named on the command line and return an exit code."""
    args = build_parser().parse_args(argv)
    if args.command == "scan":
        if not args.path.exists():
            print(f"error: {args.path} does not exist", file=sys.stderr)
            return 2
        print(report.render(classify_path(args.path), verbose=args.verbose))
        return 0
    estimate = flakes.FlakeEstimate(
        tests=args.tests,
        rate=args.rate / 100,
        runs_per_day=args.runs,
        minutes_per_flake=args.minutes,
    )
    print(flakes.render(estimate))
    return 0


if __name__ == "__main__":
    sys.exit(main())
