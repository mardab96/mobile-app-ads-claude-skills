#!/usr/bin/env python3
"""Day 7 Retention By Campaign helper (thresholds T04, T05, T18).

Input CSV columns: campaign, install_date, installs, d7_retained. One row per
campaign and install date (daily rows, or weekly cohorts dated by their last install day). d7_retained is
the number of installs from that row that were active on day 7, using the
definition your MMP or Firebase uses. Do not mix definitions in one file.
Headers are case-insensitive, and a semicolon delimiter works. A blank campaign
is read as unattributed: its line is labeled unattributed and never ranked. A
campaign named organic gets its own row labeled organic: it is never ranked and
stays out of the account figure that T05 reads.
Dates may be YYYY-MM-DD or carry a time; MM/DD/YYYY needs --us-dates.
A cohort row is matured when its age on --as-of is at least 8 days (T04).
Immature rows are excluded from both the numerator and the denominator and
reported separately. A campaign needs at least 300 matured installs (T04) to be
ranked. A campaign is weak when its Day 7 retention is at most 75% of the
account figure (T05).
Small account mode (T18): --pool name=a,b (repeatable) merges campaigns of the
same platform, the same operating system, and the same intent into one line
labeled pooled, and --window-days N keeps only cohorts in the N days that end
on the last matured date.
The input file is left unchanged.
"""
import argparse
import datetime
import sys

sys.dont_write_bytecode = True
from app_ads_common import (  # noqa: E402
    UNATTRIBUTED,
    ORGANIC,
    check_pool_members,
    name_or_unattributed,
    num,
    parse_day,
    parse_pools,
    read_table,
)

MATURE_DAYS = 8     # T04, cohort age in days
MIN_MATURED = 300   # T04, matured installs per campaign
WEAK_RATIO = 0.75   # T05, campaign Day 7 retention against the account figure


def rate_text(value):
    return "n/a" if value is None else f"{value:.1%}"


def count(value, column):
    number = num(value, count=True)
    if number != int(number):
        raise ValueError(f"{column} must be a whole number, got {value!r}")
    return int(number)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("csv_file")
    parser.add_argument("--as-of", required=True, help="export date, YYYY-MM-DD")
    parser.add_argument("--pool", action="append", default=[], help="name=campaign_a,campaign_b (T18)")
    parser.add_argument("--window-days", type=int, help="T18 window of install dates ending on the last matured date")
    parser.add_argument("--us-dates", action="store_true", help="read dates as MM/DD/YYYY")
    args = parser.parse_args()
    if args.window_days is not None and args.window_days < 1:
        print("ERROR: window-days must be 1 or more", file=sys.stderr)
        return 2
    try:
        as_of = parse_day(args.as_of, args.us_dates)
        rows = read_table(args.csv_file, ["campaign", "install_date", "installs", "d7_retained"])
        pools = parse_pools(args.pool)
        check_pool_members(pools, [name_or_unattributed(r["campaign"]) for r in rows])
    except (OSError, ValueError) as error:
        print("ERROR: needs_data:", error, file=sys.stderr)
        return 2
    line = as_of - datetime.timedelta(days=MATURE_DAYS)
    start = line - datetime.timedelta(days=args.window_days - 1) if args.window_days else None
    stats = {}
    try:
        for row in rows:
            raw_name = name_or_unattributed(row["campaign"])
            name = pools.get(raw_name, raw_name)
            day = parse_day(row["install_date"], args.us_dates)
            installs = count(row["installs"], "installs")
            kept = count(row["d7_retained"], "d7_retained")
            if day > as_of:
                raise ValueError("install date after as-of date")
            if kept > installs:
                raise ValueError(f"{raw_name}: more retained users than installs on {day.isoformat()}")
            if start is not None and not (start <= day <= line):
                continue
            entry = stats.setdefault(name, {"installs": 0, "matured": 0, "kept": 0})
            entry["installs"] += installs
            if (as_of - day).days >= MATURE_DAYS:
                entry["matured"] += installs
                entry["kept"] += kept
    except ValueError as error:
        print(f"ERROR: needs_data: invalid row ({error})", file=sys.stderr)
        return 2
    if not stats:
        print(f"ERROR: needs_data: no installs dated {start.isoformat()}..{line.isoformat()}", file=sys.stderr)
        return 2
    pool_names = set(pools.values())
    paid_stats = {k: v for k, v in stats.items() if k != ORGANIC}
    matured_all = sum(v["matured"] for v in paid_stats.values())
    kept_all = sum(v["kept"] for v in paid_stats.values())
    account_rate = kept_all / matured_all if matured_all else None
    print("campaign\tinstalls\tmatured\timmature\td7_retained\td7_retention\tlabel")
    for name, v in stats.items():
        rate = v["kept"] / v["matured"] if v["matured"] else None
        if name == ORGANIC:
            tag = "organic"
        elif name == UNATTRIBUTED:
            tag = UNATTRIBUTED
        elif v["matured"] < MIN_MATURED:
            tag = "insufficient_volume"
        elif account_rate and rate <= WEAK_RATIO * account_rate:
            tag = "weak_d7_retention"
        else:
            tag = "pooled" if name in pool_names else "ok"
        print(f"{name}\t{v['installs']}\t{v['matured']}\t{v['installs'] - v['matured']}\t{v['kept']}\t{rate_text(rate)}\t{tag}")
    total = sum(v["installs"] for v in paid_stats.values())
    print(f"account\t{total}\t{matured_all}\t{total - matured_all}\t{kept_all}\t{rate_text(account_rate)}\t-")
    if ORGANIC in stats:
        print("organic_rule:\tOrganic is outside the account line and never ranked. The account line counts paid and unattributed rows only.")
    print(f"maturity_rule:\tcohort age >= {MATURE_DAYS} days as of {as_of.isoformat()} (T04)")
    if start is not None:
        print(f"window_rule:\tcohorts dated {start.isoformat()}..{line.isoformat()} ({args.window_days} days, ending on the last matured date)")
    for pool in sorted(pool_names):
        members = [m for m, p in pools.items() if p == pool]
        print(f"pool:\t{pool} = {', '.join(members)}. A pooled line cannot be split back out (T18).")
    print("read:\tDay 7 retention counts only matured cohorts. Compare campaigns of the same operating system first, because iOS and Android users can retain differently.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
