"""CLI for vendor-faithful synthetic fixtures.

Usage:
    python -m osil_telemetry.vendors --vendor servicenow --out data/fixtures/servicenow
    python -m osil_telemetry.vendors --vendor datadog --out data/fixtures/datadog --days 30
"""
import argparse
import os

from osil_telemetry.vendors import VENDORS, generate


def main() -> None:
    ap = argparse.ArgumentParser(description="Generate vendor-faithful synthetic OSIL fixtures")
    ap.add_argument("--vendor", required=True, choices=sorted(VENDORS))
    ap.add_argument("--out", required=True, help="output directory for the fixture CSVs")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--months", type=int, default=3, help="servicenow: months of history")
    ap.add_argument("--days", type=int, default=30, help="datadog: days of alert history")
    args = ap.parse_args()

    os.makedirs(args.out, exist_ok=True)
    kwargs = {"months": args.months} if args.vendor == "servicenow" else {"days": args.days}
    written = generate(args.vendor, args.out, seed=args.seed, **kwargs)
    print(f"{args.vendor}: wrote {len(written)} file(s) to {args.out}/")
    for path in written:
        print(f"  - {path}")


if __name__ == "__main__":
    main()
