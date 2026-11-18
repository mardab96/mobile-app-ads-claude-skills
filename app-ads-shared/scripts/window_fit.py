#!/usr/bin/env python3
"""Attribution Window Fit helper (thresholds T01, T10).

Input CSV columns: install_date, paid_date. One row per paying user, with the
date of the install and the date of the first purchase (the first payment, not
a trial start). Remove
every user ID, name, and email before you paste. paid_date must not be after
--as-of and must not be before install_date. Headers are case-insensitive, and
a semicolon delimiter works. Dates may carry a time; MM/DD/YYYY needs --us-dates.
Prints the number of paying users, the share who paid on the install day, the
median, and the 80th-percentile (nearest rank) install-to-paid days.
--window-days N (repeatable) adds the T10 check for each window: the share of
paying users who paid later than N days after the install, and a verdict.
Read each N from the conversion window setting of the campaign (Google Ads
in-app action window, or the Meta attribution setting).
The file lists paying users only, so recent installs look faster than they are:
users who will pay later are not in it yet (right-censoring). The median, the
80th percentile, and the T10 share therefore use only installs dated on or before
--as-of minus --cohort-cutoff-days (default 90, T10). A censoring line reports
how many users that leaves. Fewer than 20 users (T01) gives needs_data.
The helper counts days from the install. A platform window starts at the click or
the view, which comes before the install, so the window you need is a little longer
than the printed days.
The input file is left unchanged.
"""
import argparse
import datetime
import math
import statistics
import sys

sys.dont_write_bytecode = True
from app_ads_common import parse_day, read_table  # noqa: E402

MIN_USERS = 20     # T01
LATE_SHARE = 0.20  # T10
CUTOFF_DAYS = 90   # T10


def nearest_rank(values, share):
    ordered = sorted(values)
    return ordered[max(math.ceil(share * len(ordered)) - 1, 0)]


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("csv_file")
    parser.add_argument("--as-of", required=True, help="export date, YYYY-MM-DD")
    parser.add_argument("--window-days", type=int, action="append", default=[], help="a conversion window in days (T10)")
    parser.add_argument("--cohort-cutoff-days", type=int, default=CUTOFF_DAYS)
    parser.add_argument("--us-dates", action="store_true", help="read dates as MM/DD/YYYY")
    args = parser.parse_args()
    if any(w < 0 for w in args.window_days) or args.cohort_cutoff_days < 0:
        print("ERROR: windows and the cutoff must be zero or more days", file=sys.stderr)
        return 2
    try:
        as_of = parse_day(args.as_of, args.us_dates)
        rows = read_table(args.csv_file, ["install_date", "paid_date"])
        gaps = []
        for row in rows:
            install = parse_day(row["install_date"], args.us_dates)
            paid = parse_day(row["paid_date"], args.us_dates)
            if paid < install:
                raise ValueError("paid date before install date")
            if paid > as_of:
                raise ValueError("paid date after as-of date")
            gaps.append((install, (paid - install).days))
    except (OSError, ValueError) as error:
        print("ERROR: needs_data:", error, file=sys.stderr)
        return 2
    cutoff = as_of - datetime.timedelta(days=args.cohort_cutoff_days)
    usable = [days for install, days in gaps if install <= cutoff]
    print("paying_users\tused\tpaid_day0_share\tmedian_days\tp80_days")
    if len(usable) < MIN_USERS:
        print(f"{len(gaps)}\t{len(usable)}\tn/a\tn/a\tn/a")
        print(f"censoring:\tonly {len(usable)} paying users have installs dated on or before {cutoff.isoformat()}; T01 needs 20.")
        print("verdict:\tneeds_data")
        return 0
    day0 = sum(1 for d in usable if d == 0) / len(usable)
    print(f"{len(gaps)}\t{len(usable)}\t{day0:.1%}\t{statistics.median(usable):.0f}\t{nearest_rank(usable, 0.80)}")
    print(f"censoring:\tinstalls dated on or before {cutoff.isoformat()} ({args.cohort_cutoff_days} days before as-of, T10); {len(gaps) - len(usable)} newer paying users left out.")
    if args.window_days:
        print("window_days\tlater_than_window\tverdict")
        for window in sorted(set(args.window_days)):
            late = sum(1 for d in usable if d > window) / len(usable)
            verdict = "window_too_short" if late > LATE_SHARE else "window_fits"
            print(f"{window}\t{late:.1%}\t{verdict}")
        print("window_rule:\twindow_too_short when more than 20% of paying users pay after the window (T10).")
    print("read:\tPlatforms count a purchase only inside the window. Purchases after it appear in your MMP or store data and not in the ad platform.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
