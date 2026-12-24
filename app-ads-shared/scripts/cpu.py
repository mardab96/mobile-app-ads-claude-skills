#!/usr/bin/env python3
"""Cost Per Paying User helper (thresholds T01, T17, T18, T25, T26).

Input CSV columns: campaign, spend, installs, new_paying_users. One row per
campaign for the period. Optional columns: os (ios or android) and
measurement (full, modelled, or unknown; skan_only is for cohort revenue rows). A blank measurement on an iOS
row is read as unknown, never as full. Headers are case-insensitive, and
a semicolon delimiter works. Spend written with a decimal comma ("1.200,50")
needs --decimal-comma; a semicolon file with such a cell turns it on by itself.
A blank campaign is read as unattributed (T17), and so is any row with zero spend
and paying users. A campaign named organic is labeled organic: its paying users
are counted but never ranked and never counted toward T17. Unattributed paying
users are counted but never ranked, they print n/a for cost, and they stay out of
the operating system table. When they are at least 10% of all paying users, a T17
line says so.
Prints spend, installs, new paying users, cost per install, cost per paying
user, and a raw install-to-paid share for each campaign, with a T01 label.
Install-to-paid here counts every install in the period, recent ones included.
Use the install-to-paid helper for matured cohorts.
A file with an os column adds a second table by operating system (T25): the
share of spend against the share of paying users, the cost ratio, and a
measurement note. The ratio prints only when both systems have enough paying
users (T01). No range is computed for modelled or skan_only rows: tag the gap
hypothesis.
--pool name=a,b (repeatable) merges campaigns of the same platform, the same
operating system, and the same intent into one line labeled pooled (T18).
--window-days N states how many days the file covers. Below T01, a window under
90 days prints a T18 widen line.
--compare previous.csv --window-days N adds the T26 incremental table. Both
files must cover the same N days, and N must be at least 14.
--affordable-cost X sets the highest cost per paying user you can afford for every
campaign. Repeat it as campaign=X to give one campaign its own value. Cohort ROAS
Payback derives it. The cost and the ceiling must count payers by the same day
(T09): if this file counts payers by day 30, pass the ceiling printed with
--cpu-horizon 30. It labels each incremental cost against its ceiling.
--trial-days N, --as-of DATE and --window-end DATE check that the spend window
ended at least N plus 7 days of billing lag before the export date (T02). Count
paying users by install cohort for the same dates. --compare needs them, and
needs --payer-day, because payers counted to the export date favour the older
period.
--payer-day D (30, 90, 180 or 365) states that new_paying_users counts payers by
day D after install. The window must then end at least D days before the export
date when D is longer than the trial plus billing lag (T02, T09).
An incremental cost is read only when the extra paying users reach the T26 noise
floor, 2 times the square root of the paying users of both periods added.
Below 1 times that square root the label is within_noise, and the next-dollar
cost is not read. From 1 to 2 times that square root (half the floor up to the
floor) the label is weak_gain: the cost is printed and the read is possible at
most. At or above the floor the cost is read. A spend decrease is read the same way: the label
and the cost use the paying users lost and the dollars saved (a pause or a
holdout). The paying users must be at least the T01 floor in the period with
more spend.
--stepped-spend BEFORE AFTER is for a team with no campaign-level payers: the
row named all_paid then judges the step on the stepped platform's own spend, and
its cost uses that platform's spend change, not the total (T26).
When unattributed rows carry an os value, a t17_os line gives the unattributed
share per operating system, and os_excluded names the count per system (T17).
The input files are left unchanged.
"""
import argparse
import datetime
import math
import sys

sys.dont_write_bytecode = True
from app_ads_common import (  # noqa: E402
    ORGANIC,
    T17_SHARE,
    UNATTRIBUTED,
    check_pool_members,
    money_mode,
    name_or_unattributed,
    num,
    parse_day,
    parse_pools,
    read_table,
    t17_line,
)

MIN_PAYING = 20          # T01, new paying users per campaign
SMALL_WINDOW = 90        # T18, days
OS_COST_RATIO = 1.5      # T25, cost per paying user ratio between operating systems
OS_SHARE_GAP = 0.15      # T25, spend share against paying share
MIN_PERIOD_DAYS = 14     # T26
MIN_STEP = 0.10          # T26, spend change between the two periods
NOISE_SIGMA = 2          # T26, extra paying users against the square root of both periods added
WEAK_SIGMA = 1           # T26, the weak_gain band starts at this multiple of the same root
BILLING_LAG = 7         # T02, days of billing lag after a trial
PAYER_DAYS = (30, 90, 180, 365)  # T09


def money(value):
    return "n/a" if value is None else f"{value:.2f}"


def share_text(value):
    return "n/a" if value is None else f"{value:.1%}"


def count(value, decimal_comma, column):
    number = num(value, decimal_comma, count=True)
    if number != int(number):
        raise ValueError(f"{column} must be a whole number, got {value!r}")
    return int(number)


def parse_ceilings(specs, stats):
    """Return (default ceiling, {campaign: ceiling}) from --affordable-cost values X or campaign=X."""
    default = None
    per_campaign = {}
    for spec in specs:
        name, sep, value = spec.rpartition("=")
        try:
            number = float(value)
        except ValueError:
            raise ValueError(f"affordable-cost must be a number or campaign=number, got {spec!r}")
        if number <= 0:
            raise ValueError("affordable-cost must be above zero")
        if not sep:
            default = number
            continue
        name = name.strip()
        if name not in stats:
            raise ValueError(f"affordable-cost names {name!r}, which is not in the file; names found: {', '.join(sorted(stats))}")
        per_campaign[name] = number
    return default, per_campaign


def label_for(name, paying, pooled=False):
    if name in (UNATTRIBUTED, ORGANIC):
        return name
    if paying == 0:
        return "no_paying_users"
    if paying < MIN_PAYING:
        return "insufficient_volume"
    return "pooled" if pooled else "ok"


def row_kind(name):
    lowered = name.lower()
    if lowered.startswith("account_"):
        return "account"
    if lowered.startswith("all_paid"):
        return "all_paid"
    return "campaign"


def load(rows, pools, decimal_flag):
    decimal_comma = money_mode(rows, decimal_flag, ["spend"])
    named = [name_or_unattributed(row["campaign"]) for row in rows]
    kinds = {row_kind(n) for n in named if n not in (UNATTRIBUTED, ORGANIC)}
    if len(kinds) > 1:
        raise ValueError("this file mixes account_ or all_paid rows with campaign rows, or account_ rows with all_paid rows, which would count the same spend and paying users twice; keep account rows, campaign rows, and all_paid period rows in separate files")
    stats = {}
    by_os = {}
    extra = {"reclassified": [], "os_excluded": 0, "os_organic": 0, "excluded_by_os": {}, "organic_by_os": {}}
    for row in rows:
        raw_name = name_or_unattributed(row["campaign"])
        spend = num(row["spend"], decimal_comma)
        installs = count(row["installs"], decimal_comma, "installs")
        paying = count(row["new_paying_users"], decimal_comma, "new_paying_users")
        if paying > installs:
            raise ValueError(f"{raw_name}: more paying users than installs")
        moved = raw_name not in (UNATTRIBUTED, ORGANIC) and spend == 0 and paying > 0
        if moved:
            extra["reclassified"].append(raw_name)
        name = UNATTRIBUTED if moved else pools.get(raw_name, raw_name)
        entry = stats.setdefault(name, {"spend": 0.0, "installs": 0, "paying": 0})
        entry["spend"] += spend
        entry["installs"] += installs
        entry["paying"] += paying
        system = (row.get("os") or "").strip().lower()
        if system:
            if system not in ("ios", "android"):
                raise ValueError(f"os must be ios or android, got {system!r}")
            measure = (row.get("measurement") or "").strip().lower()
            if not measure:
                measure = "unknown" if system == "ios" else "full"
            if measure not in ("full", "modelled", "skan_only", "unknown"):
                raise ValueError(f"measurement must be full, modelled, skan_only or unknown, got {measure!r}")
            if name == ORGANIC:
                extra["os_organic"] += paying
                extra["organic_by_os"][system] = extra["organic_by_os"].get(system, 0) + paying
                continue
            if name == UNATTRIBUTED:
                extra["os_excluded"] += paying
                extra["excluded_by_os"][system] = extra["excluded_by_os"].get(system, 0) + paying
                continue
            os_entry = by_os.setdefault(system, {"spend": 0.0, "installs": 0, "paying": 0, "measure": set()})
            os_entry["spend"] += spend
            os_entry["installs"] += installs
            os_entry["paying"] += paying
            os_entry["measure"].add(measure)
    return stats, by_os, extra


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("csv_file", help="CSV path, or - to read the file from stdin")
    parser.add_argument("--pool", action="append", default=[], help="name=campaign_a,campaign_b (T18)")
    parser.add_argument("--window-days", type=int, help="days the file covers")
    parser.add_argument("--compare", help="previous period CSV with the same columns (T26)")
    parser.add_argument("--affordable-cost", action="append", default=[], help="X, or campaign=X (repeatable)")
    parser.add_argument("--trial-days", type=int, help="trial length in days (T02)")
    parser.add_argument("--as-of", help="export date, YYYY-MM-DD (T02)")
    parser.add_argument("--window-end", help="last day of the spend window, YYYY-MM-DD (T02)")
    parser.add_argument("--payer-day", type=int, choices=PAYER_DAYS, help="new_paying_users counts payers by this day after install (T09)")
    parser.add_argument("--stepped-spend", type=float, nargs=2, metavar=("BEFORE", "AFTER"), help="one platform's own spend before and after the step, for the all_paid row (T26)")
    parser.add_argument("--decimal-comma", action="store_true", help="spend is written 1.200,50")
    args = parser.parse_args()
    if args.window_days is not None and args.window_days < 1:
        print("ERROR: window-days must be 1 or more", file=sys.stderr)
        return 2
    if args.compare and (args.window_days is None or args.window_days < MIN_PERIOD_DAYS):
        print("ERROR: needs_data: --compare needs --window-days of at least 14 (T26) for both periods", file=sys.stderr)
        return 2
    if args.compare and not args.payer_day:
        print("ERROR: --compare needs --payer-day (30, 90, 180 or 365) with --trial-days, --as-of and --window-end, because payers counted to the export date make the older period look better (T09)", file=sys.stderr)
        return 2
    if args.stepped_spend and (not args.compare or args.stepped_spend[0] <= 0 or args.stepped_spend[1] < 0):
        print("ERROR: --stepped-spend needs --compare, a BEFORE above 0 and an AFTER of 0 or more (T26)", file=sys.stderr)
        return 2
    if args.payer_day and (args.trial_days is None or args.as_of is None or args.window_end is None):
        print("ERROR: --payer-day needs --trial-days, --as-of and --window-end (T02)", file=sys.stderr)
        return 2
    given = (args.trial_days, args.as_of, args.window_end)
    maturity_ok = None
    if any(v is not None for v in given):
        if any(v is None for v in given):
            print("ERROR: --trial-days, --as-of and --window-end go together (T02)", file=sys.stderr)
            return 2
        if args.trial_days < 0:
            print("ERROR: trial-days must be 0 or more", file=sys.stderr)
            return 2
        try:
            as_of = parse_day(args.as_of)
            window_end = parse_day(args.window_end)
        except ValueError as error:
            print("ERROR: needs_data:", error, file=sys.stderr)
            return 2
        lag = max(args.trial_days + BILLING_LAG, args.payer_day or 0)
        latest = as_of - datetime.timedelta(days=lag)
        maturity_ok = window_end <= latest
        rule = (f"{args.trial_days} trial days plus {BILLING_LAG} billing lag days before {as_of}" if not args.payer_day or args.payer_day <= args.trial_days + BILLING_LAG else f"{args.payer_day} days, because payers are counted by day {args.payer_day}, before {as_of}")
        if maturity_ok:
            maturity_line = f"maturity:\tok. Spend window ends {window_end}; latest allowed end is {latest} ({rule}, T02). Count paying users by install cohort for the same dates."
        else:
            maturity_line = f"maturity:\tneeds_data. Spend window ends {window_end}, after the latest allowed end {latest} ({rule}, T02). Recent installs have not had time to pay, so cost per paying user and incremental cost read too high. Re-export with an earlier window end."
    else:
        maturity_line = "maturity:\tnot_checked. Pass --trial-days, --as-of and --window-end to check that recent installs had time to pay (T02)."
    try:
        first = read_table(args.csv_file, ["campaign", "spend", "installs", "new_paying_users"])
        os_hint = {name_or_unattributed(r["campaign"]): (r.get("os") or "").strip().lower() for r in first if (r.get("os") or "").strip()}
        pools = parse_pools(args.pool, os_hint)
        check_pool_members(pools, [name_or_unattributed(r["campaign"]) for r in first])
        stats, by_os, extra = load(first, pools, args.decimal_comma)
        previous = load(read_table(args.compare, ["campaign", "spend", "installs", "new_paying_users"]), pools, args.decimal_comma)[0] if args.compare else None
        default_ceiling, ceilings = parse_ceilings(args.affordable_cost, stats)
    except (OSError, ValueError) as error:
        print("ERROR: needs_data:", error, file=sys.stderr)
        return 2
    pool_names = set(pools.values())
    print("campaign\tspend\tinstalls\tpaying_users\tcost_per_install\tcost_per_paying\tinstall_to_paid\tT01_label")
    spend_all = installs_all = paying_all = 0
    for name, v in stats.items():
        spend_all += v["spend"]
        installs_all += v["installs"]
        paying_all += v["paying"]
        if name in (UNATTRIBUTED, ORGANIC):
            per_install = per_paying = None
        else:
            per_install = v["spend"] / v["installs"] if v["installs"] else None
            per_paying = v["spend"] / v["paying"] if v["paying"] else None
        rate = v["paying"] / v["installs"] if v["installs"] else None
        print(f"{name}\t{v['spend']:.2f}\t{v['installs']}\t{v['paying']}\t{money(per_install)}\t{money(per_paying)}\t{share_text(rate)}\t{label_for(name, v['paying'], name in pool_names)}")
    account_per_install = spend_all / installs_all if installs_all else None
    account_per_paying = spend_all / paying_all if paying_all else None
    account_rate = paying_all / installs_all if installs_all else None
    only_all_paid = len(stats) == 1 and row_kind(next(iter(stats))) == "all_paid"
    if not only_all_paid:
        print(f"account\t{spend_all:.2f}\t{installs_all}\t{paying_all}\t{money(account_per_install)}\t{money(account_per_paying)}\t{share_text(account_rate)}\t{label_for('account', paying_all)}")
    print(maturity_line)
    if any(row_kind(n) == "account" for n in stats):
        print("account_rows:\tAn account_ row includes organic paying users, so it is not paid-only. Read it as possible at most (getting-your-data.md).")
    if any(row_kind(n) == "all_paid" for n in stats):
        print("all_paid_rows:\tAn all_paid row built from RevenueCat or store counts includes organic paying users, so it is not paid-only. Read it as possible at most, unless the count is a paid-only MMP export (getting-your-data.md).")
    side = sum(stats[k]["paying"] for k in (UNATTRIBUTED, ORGANIC) if k in stats)
    if side:
        attributed = paying_all - side
        print(f"blended:\tAccount line counts {side} unattributed or organic paying users with no cost, so its cost per paying user is blended. Attributed only: {money(spend_all / attributed if attributed else None)} on {attributed} paying users (T17).")
    if extra["reclassified"]:
        print(f"reclassified:\t{', '.join(extra['reclassified'])} have zero spend and paying users, so they are counted as unattributed (T17).")
    if args.window_days:
        print(f"window_rule:\tthe file covers {args.window_days} days")
        small = [n for n, v in stats.items() if n not in (UNATTRIBUTED, ORGANIC) and v["paying"] < MIN_PAYING]
        if small and args.window_days < SMALL_WINDOW:
            print("T18:\tSome campaigns are under the T01 floor and the window is under 90 days. Re-export 90 days, or pool same-platform, same-OS, same-intent campaigns with --pool.")
    for pool in sorted(pool_names):
        members = [m for m, p in pools.items() if p == pool]
        print(f"pool:\t{pool} = {', '.join(members)}. A pooled line cannot be split back out (T18).")
    if by_os:
        print("os\tspend\tinstalls\tpaying_users\tcost_per_install\tcost_per_paying\tspend_share\tpaying_share\tmeasurement\tT25_label")
        os_spend = sum(v["spend"] for v in by_os.values())
        os_paying = sum(v["paying"] for v in by_os.values())
        costs = {}
        for system in sorted(by_os):
            v = by_os[system]
            costs[system] = v["spend"] / v["paying"] if v["paying"] else None
        comparable = set(by_os) == {"ios", "android"} and all(v["paying"] >= MIN_PAYING for v in by_os.values())
        ratio = costs["ios"] / costs["android"] if comparable else None
        for system in sorted(by_os):
            v = by_os[system]
            spend_share = v["spend"] / os_spend if os_spend else None
            paying_share = v["paying"] / os_paying if os_paying else None
            per_install = v["spend"] / v["installs"] if v["installs"] else None
            measure = "+".join(sorted(v["measure"]))
            if v["paying"] < MIN_PAYING:
                tag = "insufficient_volume"
            elif not comparable:
                tag = "not_compared"
            elif ratio >= OS_COST_RATIO or ratio <= 1 / OS_COST_RATIO:
                tag = "higher_cost" if costs[system] == max(costs.values()) else "lower_cost"
            elif abs(spend_share - paying_share) >= OS_SHARE_GAP:
                tag = "share_gap"
            else:
                tag = "balanced"
            print(f"{system}\t{v['spend']:.2f}\t{v['installs']}\t{v['paying']}\t{money(per_install)}\t{money(costs[system])}\t{share_text(spend_share)}\t{share_text(paying_share)}\t{measure}\t{tag}")
        if ratio is not None:
            print(f"os_ratio:\tios cost per paying user divided by android cost per paying user = {ratio:.2f} (T25)")
        else:
            print("os_ratio:\tn/a (T25: both systems are needed, and each must meet the T01 floor)")
        if extra["os_excluded"]:
            split = ", ".join(f"{k} {v}" for k, v in sorted(extra["excluded_by_os"].items()))
            print(f"os_excluded:\t{extra['os_excluded']} paying users in unattributed rows are not in this table (T17). By os: {split}.")
            parts = []
            for system in sorted(set(by_os) | set(extra["excluded_by_os"])):
                unattributed = extra["excluded_by_os"].get(system, 0)
                total = by_os.get(system, {"paying": 0})["paying"] + unattributed + extra["organic_by_os"].get(system, 0)
                share = unattributed / total if total else None
                flag = ", at or above T17" if share is not None and share >= T17_SHARE else ""
                parts.append(f"{system} {unattributed} of {total} paying users ({share_text(share)}{flag})")
            print("t17_os:\t" + "; ".join(parts) + ". Judge a campaign on the share of its own operating system (T17). Unattributed rows with no os value fall back to the account-wide T17 line, which is possible at most.")
        if extra["os_organic"]:
            print(f"os_organic:\t{extra['os_organic']} organic paying users are not in this table and not counted toward T17.")
        if any(m & {"modelled", "skan_only"} for m in (v["measure"] for v in by_os.values())):
            print("measurement:\tAt least one row is modelled or skan_only, so part of its paying users is estimated. Tag the gap hypothesis, not confirmed. No range is computed (T25).")
        if any("skan_only" in v["measure"] for v in by_os.values()):
            print("skan_only_cost_row:\tA cost row is labeled skan_only. That label belongs to cohort revenue rows, not cost rows. Relabel the row modelled or unknown (T09).")
        if any("unknown" in v["measure"] for v in by_os.values()):
            print("measurement_unknown:\tAn iOS row has no measurement value, so it is read as unknown, not full. Label each iOS row full or modelled, and tag the iOS gap hypothesis until then (T25).")
    if previous is not None:
        print("campaign\tspend_change\tpaying_change\tincremental_cost_per_paying\tT26_label")
        names = [n for n in stats if n not in (UNATTRIBUTED, ORGANIC) and n in previous]
        rows_out = [(n, stats[n], previous[n]) for n in names]
        prev_attr = {k: v for k, v in previous.items() if k not in (UNATTRIBUTED, ORGANIC)}
        cur_attr = {k: v for k, v in stats.items() if k not in (UNATTRIBUTED, ORGANIC)}
        if args.stepped_spend:
            if "all_paid" not in names:
                print("ERROR: needs_data: --stepped-spend reads the row named all_paid, and it is missing from one of the files (T26)", file=sys.stderr)
                return 2
            rows_out = [row for row in rows_out if row[0] == "all_paid"]
        else:
            rows_out.append((
                "account",
                {"spend": sum(v["spend"] for v in cur_attr.values()), "paying": sum(v["paying"] for v in cur_attr.values())},
                {"spend": sum(v["spend"] for v in prev_attr.values()), "paying": sum(v["paying"] for v in prev_attr.values())},
            ))
        for name, now, before in rows_out:
            if args.stepped_spend and name == "all_paid":
                base, step = args.stepped_spend[0], args.stepped_spend[1] - args.stepped_spend[0]
            else:
                base, step = before["spend"], now["spend"] - before["spend"]
            change = now["paying"] - before["paying"]
            gain = change if step > 0 else -change
            volume = now["paying"] if step > 0 else before["paying"]
            noise = math.sqrt(now["paying"] + before["paying"])
            cost = None
            if base <= 0 or abs(step) / base < MIN_STEP:
                tag = "needs_data"
            elif volume < MIN_PAYING:
                tag = "insufficient_volume"
            elif gain <= 0:
                tag = "no_extra_paying" if step > 0 else "no_paying_lost"
            elif gain < WEAK_SIGMA * noise:
                tag = "within_noise"
            else:
                cost = abs(step) / gain
                ceiling = ceilings.get(name, default_ceiling)
                if gain < NOISE_SIGMA * noise:
                    tag = "weak_gain"
                elif ceiling is None:
                    tag = "no_ceiling_given"
                else:
                    tag = "within_affordable" if cost <= ceiling else "over_affordable"
            if maturity_ok is not True and tag not in ("needs_data", "insufficient_volume"):
                tag = "needs_data"
            pct = f"{step / base:+.1%}" if base else "n/a"
            print(f"{name}\t{pct}\t{change:+d}\t{money(cost)}\t{tag}")
        unmatched = sorted(n for n in set(stats) | set(previous) if n not in (UNATTRIBUTED, ORGANIC) and (n in stats) != (n in previous))
        if unmatched:
            print(f"unmatched:\t{', '.join(unmatched)} appear in one period only. Their spend and paying users sit in the account row, and they get no campaign read (T26).")
        if not args.stepped_spend:
            print("compare_scope:\tthe account row adds every attributed campaign in each period, including campaigns listed as unmatched. Unattributed and organic rows are left out of both periods, so it is not the whole account (T17).")
        print(f"compare_rule:\tboth periods cover {args.window_days} days, the spend change must be at least 10% up or down, and the paying users gained or lost must clear the T26 noise floor (2 times the square root of the paying users of both periods added). Below 1 times that square root the label is within_noise. From 1 to 2 times it the label is weak_gain, possible at most. At or above the floor the cost is read. A spend decrease reads the cost per paying user lost.")
        if args.stepped_spend:
            print(f"stepped_spend:\tthe all_paid row uses the stepped platform's own spend, {args.stepped_spend[0]:.2f} to {args.stepped_spend[1]:.2f}, for the spend change and the cost (T26).")
    note = t17_line((stats.get(UNATTRIBUTED) or {"paying": 0})["paying"], paying_all)
    if note:
        print(note)
    print("read:\tCost per install is a diagnostic. Judge a campaign on cost per paying user, and only when T01 is met.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
