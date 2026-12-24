#!/usr/bin/env python3
"""Install To Paid By Campaign helper (thresholds T02, T03, T17, T18).

Input CSV columns: campaign, install_date, installs, paying_users. One row per
campaign and install date (daily rows, or weekly cohorts dated by their last install day). paying_users is
the number of installs from that row that have paid at least once as of the
export. Headers are case-insensitive, and a semicolon delimiter works. A blank
campaign is read as unattributed (T17): its line is labeled unattributed and
never ranked. When unattributed paying users are at least 10% of all paying
users, a T17 line says so. A campaign named organic gets its own row labeled
organic: it is never ranked and stays out of the account rate that T03 reads.
Dates may be YYYY-MM-DD or carry a time;
MM/DD/YYYY needs --us-dates. Ages are counted in whole days.
A cohort row is matured when its age on --as-of is at least --trial-days plus
--billing-lag-days (default 7). Immature rows are excluded from both the
numerator and the denominator and reported separately.
Small account mode (T18): --pool name=a,b (repeatable) merges campaigns of the
same platform, the same operating system, and the same intent into one line
labeled pooled, and --window-days N keeps only cohorts in the N days that end
on the last matured date.
--payer-day D (30, 90, 180 or 365) states that paying_users counts payers by day D
after install, as the cost per paying user helper does (T09). A row is then
matured only when its age is at least D days, when D is longer than the trial plus
billing lag, so every campaign has had the same time to pay (T02, T03).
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
    t17_line,
)

MIN_MATURED = 500  # T02, matured installs per campaign
WEAK_RATIO = 0.5   # T03, campaign rate at most half of the account rate


def rate_text(value):
    return "n/a" if value is None else f"{value:.2%}"


def count(value, column):
    number = num(value, count=True)
    if number != int(number):
        raise ValueError(f"{column} must be a whole number, got {value!r}")
    return int(number)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("csv_file")
    parser.add_argument("--trial-days", type=int, required=True)
    parser.add_argument("--as-of", required=True, help="export date, YYYY-MM-DD")
    parser.add_argument("--billing-lag-days", type=int, default=7)
    parser.add_argument("--pool", action="append", default=[], help="name=campaign_a,campaign_b (T18)")
    parser.add_argument("--window-days", type=int, help="T18 window of install dates ending on the last matured date")
    parser.add_argument("--us-dates", action="store_true", help="read dates as MM/DD/YYYY")
    parser.add_argument("--payer-day", type=int, choices=(30, 90, 180, 365), help="paying_users counts payers by this day after install (T09)")
    args = parser.parse_args()
    if args.trial_days < 0 or args.billing_lag_days < 0:
        print("ERROR: trial and lag days must be zero or more", file=sys.stderr)
        return 2
    if args.window_days is not None and args.window_days < 1:
        print("ERROR: window-days must be 1 or more", file=sys.stderr)
        return 2
    try:
        as_of = parse_day(args.as_of, args.us_dates)
        rows = read_table(args.csv_file, ["campaign", "install_date", "installs", "paying_users"])
        pools = parse_pools(args.pool)
        check_pool_members(pools, [name_or_unattributed(r["campaign"]) for r in rows])
    except (OSError, ValueError) as error:
        print("ERROR: needs_data:", error, file=sys.stderr)
        return 2
    cutoff = max(args.trial_days + args.billing_lag_days, args.payer_day or 0)
    line = as_of - datetime.timedelta(days=cutoff)
    start = line - datetime.timedelta(days=args.window_days - 1) if args.window_days else None
    stats = {}
    try:
        for row in rows:
            raw_name = name_or_unattributed(row["campaign"])
            name = pools.get(raw_name, raw_name)
            day = parse_day(row["install_date"], args.us_dates)
            installs = count(row["installs"], "installs")
            paying = count(row["paying_users"], "paying_users")
            if day > as_of:
                raise ValueError("install date after as-of date")
            if paying > installs:
                raise ValueError(f"{raw_name}: more paying users than installs on {day.isoformat()}")
            if start is not None and not (start <= day <= line):
                continue
            entry = stats.setdefault(name, {"installs": 0, "matured": 0, "paid": 0})
            entry["installs"] += installs
            if (as_of - day).days >= cutoff:
                entry["matured"] += installs
                entry["paid"] += paying
    except ValueError as error:
        print(f"ERROR: needs_data: invalid row ({error})", file=sys.stderr)
        return 2
    if not stats:
        print(f"ERROR: needs_data: no installs dated {start.isoformat()}..{line.isoformat()}", file=sys.stderr)
        return 2
    pool_names = set(pools.values())
    paid_stats = {k: v for k, v in stats.items() if k != ORGANIC}
    matured_all = sum(v["matured"] for v in paid_stats.values())
    paid_all = sum(v["paid"] for v in paid_stats.values())
    account_rate = paid_all / matured_all if matured_all else None
    print("campaign\tinstalls\tmatured\timmature\tpaying_users\tinstall_to_paid\tlabel")
    for name, v in stats.items():
        rate = v["paid"] / v["matured"] if v["matured"] else None
        if name == ORGANIC:
            tag = "organic"
        elif name == UNATTRIBUTED:
            tag = UNATTRIBUTED
        elif v["matured"] < MIN_MATURED:
            tag = "insufficient_volume"
        elif account_rate and rate <= WEAK_RATIO * account_rate:
            tag = "weak_install_to_paid"
        else:
            tag = "pooled" if name in pool_names else "ok"
        print(f"{name}\t{v['installs']}\t{v['matured']}\t{v['installs'] - v['matured']}\t{v['paid']}\t{rate_text(rate)}\t{tag}")
    total = sum(v["installs"] for v in paid_stats.values())
    print(f"account\t{total}\t{matured_all}\t{total - matured_all}\t{paid_all}\t{rate_text(account_rate)}\t-")
    if ORGANIC in stats:
        print("organic_rule:\tOrganic is outside the account line and never ranked. The account line counts paid and unattributed rows only.")
    print(f"maturity_rule:\tcohort age >= {cutoff} days as of {as_of.isoformat()} ({args.trial_days} trial days + {args.billing_lag_days} billing lag days" + (f", or the payer day {args.payer_day} when longer)" if args.payer_day else ")"))
    if start is not None:
        print(f"window_rule:\tcohorts dated {start.isoformat()}..{line.isoformat()} ({args.window_days} days, ending on the last matured date)")
    for pool in sorted(pool_names):
        members = [m for m, p in pools.items() if p == pool]
        print(f"pool:\t{pool} = {', '.join(members)}. A pooled line cannot be split back out (T18).")
    note = t17_line((stats.get(UNATTRIBUTED) or {"paid": 0})["paid"], paid_all)
    if note:
        print(note)
    print("read:\tInstall to paid counts only matured cohorts. Immature installs are not failures yet.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
