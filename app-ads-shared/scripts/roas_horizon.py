#!/usr/bin/env python3
"""Cohort ROAS Payback helper (thresholds T01, T09, T30).

Input CSV columns: campaign, cohort_end, spend, paying_users, and revenue for
the horizons 7, 30, 90, and 180 days (365 is optional). One row per campaign
cohort. Optional columns: os (ios or android), measurement (full, modelled,
skan_only, or unknown), and paying_users_d30, paying_users_d90,
paying_users_d180, paying_users_d365 (payers counted by that day). A blank
measurement on an iOS row is read as unknown, never as full.
cohort_end is the last install date in the cohort. spend is the ad spend for
the cohort's install dates. Revenue is cumulative by day N after install. Give
it as revenue_dN (treated as in-app purchase revenue), or split it into
iap_revenue_dN and optional ad_revenue_dN. Leave a revenue cell blank when it
is not available. Headers are case-insensitive, and a semicolon delimiter
works. Spend and revenue written with a decimal comma ("1.200,50") need
--decimal-comma; a semicolon file with such a cell turns it on by itself. Dates
may be YYYY-MM-DD or carry a time; MM/DD/YYYY needs --us-dates.
--net-share is the share of in-app purchase revenue you keep after store fees
and refunds, for example 0.85. It is an input, never a threshold. It is not
applied to ad revenue, which carries no store fee. Spend and revenue must use
one currency.
--target-roas sets the ROAS you need (default from T09) and --payback-day sets
the horizon you need it by: 30, 90, 180, or 365 (default from T09). The ceiling is
day 180, or day 365 when the file has a day 365 column or --payback-day is 365.
A revenue horizon is used only when cohort_end plus N days is on or before
--as-of. A filled cell on a horizon that has not matured is ignored and listed.
ROAS is net revenue divided by spend. A cohort needs at least 20 paying users
(T01) to be judged.
affordable_cost is the net revenue per paying user at the payback day, divided by
the target ROAS. Net revenue is taken at the payback day, and payers are counted
by --cpu-horizon (30, 90, 180 or 365; default 30; never after the payback day).
Pass the day by which the paying users in your cost per paying user file were
counted, so the cost and its ceiling use the same payers (T09). Without the
paying_users_dN column for that day it falls back to paying_users counted to the
export date, which lowers the value, and says so. Use it as --affordable-cost in
the cost per paying user helper.
A skan_only cohort never gets a payback verdict: SKAdNetwork postbacks end by day
35 and carry no revenue by day (T19), so its revenue cells are ignored and listed.
Rows labeled modelled or unknown print their numbers but stay out of the pooled
affordable cost, and their payback is a hypothesis.
An early read (T30) projects the payback day ROAS of a young cohort from its day
7 ROAS, using only matured cohorts measured full or not given. It is a
hypothesis, not a result.
Rows named account_ hold all-in account totals, so the helper adds an
account_rows line: organic revenue and organic payers sit in them, and their
payback and pooled affordable value stay possible at most until an organic
baseline is subtracted.
The input file is left unchanged.
"""
import argparse
import datetime
import statistics
import sys

sys.dont_write_bytecode = True
from app_ads_common import money_mode, num, os_of, parse_day, read_table  # noqa: E402

HORIZONS = (7, 30, 90, 180, 365)  # T09
DEFAULT_TARGET = 1.0         # T09, ROAS
DEFAULT_PAYBACK = 90         # T09, days
MIN_PAYING = 20              # T01
MIN_REFERENCE = 3            # T30, matured cohorts


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("csv_file")
    parser.add_argument("--as-of", required=True, help="export date, YYYY-MM-DD")
    parser.add_argument("--net-share", type=float, required=True, help="share of in-app purchase revenue you keep, for example 0.85")
    parser.add_argument("--target-roas", type=float, default=DEFAULT_TARGET, help="ROAS you need")
    parser.add_argument("--payback-day", type=int, default=DEFAULT_PAYBACK, choices=(30, 90, 180, 365), help="day by which you need it")
    parser.add_argument("--cpu-horizon", type=int, default=30, choices=(30, 90, 180, 365), help="day by which the payers in your cost per paying user file were counted (T09)")
    parser.add_argument("--us-dates", action="store_true", help="read dates as MM/DD/YYYY")
    parser.add_argument("--decimal-comma", action="store_true", help="money is written 1.200,50")
    args = parser.parse_args()
    if not 0 < args.net_share <= 1:
        print("ERROR: net-share must be above 0 and at most 1", file=sys.stderr)
        return 2
    if args.target_roas <= 0:
        print("ERROR: target-roas must be above zero", file=sys.stderr)
        return 2
    if args.cpu_horizon > args.payback_day:
        print("ERROR: cpu-horizon cannot be later than payback-day (T09)", file=sys.stderr)
        return 2
    try:
        as_of = parse_day(args.as_of, args.us_dates)
        rows = read_table(args.csv_file, ["campaign", "cohort_end", "spend", "paying_users"])
        columns = set(rows[0])
        money_columns = ["spend"] + [c for h in HORIZONS for c in (f"revenue_d{h}", f"iap_revenue_d{h}", f"ad_revenue_d{h}") if c in columns]
        if len(money_columns) == 1:
            raise ValueError("needs revenue_dN, or iap_revenue_dN with optional ad_revenue_dN, for N = 7, 30, 90, 180 (365 optional); headers found: " + ", ".join(sorted(columns)))
        dc = money_mode(rows, args.decimal_comma, money_columns)
        long_file = args.payback_day == 365 or any(f"{p}revenue_d365" in columns for p in ("", "iap_", "ad_"))
        hz = HORIZONS if long_file else HORIZONS[:4]
        ceiling_day = hz[-1]
    except (OSError, ValueError) as error:
        print("ERROR: needs_data:", error, file=sys.stderr)
        return 2
    results = []
    ignored = []
    skan_ignored = []
    meta = {}
    try:
        for row in rows:
            name = (row["campaign"] or "").strip()
            if not name:
                raise ValueError("a campaign name is blank; payback needs a named cohort")
            end = parse_day(row["cohort_end"], args.us_dates)
            if end > as_of:
                raise ValueError(f"{name}: cohort_end after as-of date")
            spend = num(row["spend"], dc)
            paying = num(row["paying_users"], dc, count=True)
            system = (row.get("os") or "").strip().lower()
            if system and system not in ("ios", "android"):
                raise ValueError(f"{name}: os must be ios or android, got {system!r}")
            measure = (row.get("measurement") or "").strip().lower()
            if measure and measure not in ("full", "modelled", "skan_only", "unknown"):
                raise ValueError(f"{name}: measurement must be full, modelled, skan_only or unknown, got {measure!r}")
            system = system or os_of(name)
            if not measure:
                measure = "not_given" if system == "android" else "unknown"
            payers = {}
            for h in (30, 90, 180, 365):
                cell = (row.get(f"paying_users_d{h}") or "").strip()
                if cell:
                    payers[h] = num(cell, dc, count=True)
            if spend <= 0:
                raise ValueError(f"{name}: spend must be above zero")
            net = {}
            for h in hz:
                plain = (row.get(f"revenue_d{h}") or "").strip()
                iap = (row.get(f"iap_revenue_d{h}") or "").strip()
                ad = (row.get(f"ad_revenue_d{h}") or "").strip()
                if not (plain or iap or ad):
                    continue
                if measure == "skan_only":
                    skan_ignored.append(f"{name} d{h}")
                    continue
                if plain and (iap or ad):
                    raise ValueError(f"{name}: d{h} has revenue_d{h} and an iap or ad column; use one form")
                if (as_of - end).days < h:
                    ignored.append(f"{name} d{h}")
                    continue
                net[h] = (num(plain or iap, dc) if (plain or iap) else 0.0) * args.net_share + (num(ad, dc) if ad else 0.0)
            last = None
            for h in hz:
                if h in net:
                    if last is not None and net[h] < net[last]:
                        raise ValueError(f"{name}: cumulative revenue falls from d{last} to d{h}")
                    last = h
            results.append((name, end, spend, int(paying), net))
            meta[(name, end)] = (measure, payers)
    except ValueError as error:
        print(f"ERROR: needs_data: invalid row ({error})", file=sys.stderr)
        return 2
    day = args.payback_day
    cpu_h = args.cpu_horizon
    print("campaign\tcohort_end\tspend\tpaying_users\t" + "\t".join(f"roas_d{h}" for h in hz) + "\tpayback\tlabel\taffordable_cost\tmeasurement")
    pool_net = pool_paying = pool_count = fallback = 0
    estimated = []
    fallback_rows = []
    thin_rows = []
    for name, end, spend, paying, net in results:
        measure, payers = meta[(name, end)]
        roas = {h: net[h] / spend for h in net}
        first = next((h for h in hz if h in roas and roas[h] >= args.target_roas), None)
        matured = {h for h in hz if (as_of - end).days >= h}
        if measure == "skan_only":
            tag = "skan_only"
        elif paying < MIN_PAYING:
            tag = "insufficient_volume"
        elif first is not None and first <= day:
            tag = "paid_back"
        elif first is not None and first > day and day in matured and day not in roas:
            tag = "needs_data"
        elif first is not None:
            tag = "slow_payback"
        elif ceiling_day in roas:
            tag = "not_paid_back"
        elif (day in matured and day not in roas) or (ceiling_day in matured and ceiling_day not in roas):
            tag = "needs_data"
        elif day in roas:
            tag = "behind"
        else:
            tag = "open"
        if measure == "skan_only":
            cells = ["skan_only"] * len(hz)
            payback = "n/a"
        else:
            cells = [f"{roas[h]:.2f}" if h in roas else ("n/a" if h in matured else "immature") for h in hz]
            payback = f"d{first}" if first is not None else "not_yet"
        measured = measure in ("full", "not_given")
        if tag != "skan_only" and paying >= MIN_PAYING and day in net:
            used = payers.get(cpu_h)
            if used is None:
                used = paying
                fallback += 1 if measured else 0
                fallback_rows.append(f"{name} {end.isoformat()}")
            if used and used >= MIN_PAYING:
                affordable = f"{net[day] / used / args.target_roas:.2f}"
                if measured:
                    pool_net += net[day]
                    pool_paying += used
                    pool_count += 1
            else:
                affordable = "n/a"
                if used:
                    thin_rows.append(f"{name} {end.isoformat()} ({int(used)})")
        else:
            affordable = "n/a"
        if measure in ("modelled", "unknown"):
            estimated.append(name)
        print(f"{name}\t{end.isoformat()}\t{spend:.2f}\t{paying}\t" + "\t".join(cells) + f"\t{payback}\t{tag}\t{affordable}\t{measure}")
    print(f"payback_rule:\tpaid_back means ROAS reached {args.target_roas:.2f} by day {day}; slow_payback by day {ceiling_day} (T09). net_share={args.net_share:g}, applied to in-app purchase revenue only.")
    if pool_paying:
        basis = f"payers counted by day {cpu_h}" if not fallback else f"payers counted to the export date for {fallback} cohorts, which lowers the value"
        tail = f"A lower bound; add paying_users_d{cpu_h} before using it as --affordable-cost (T09)." if fallback else f"Use it only for a cost whose payers were counted by day {cpu_h}, and use a campaign's own row for a campaign decision (T09)."
        print(f"affordable:\t{pool_net / pool_paying / args.target_roas:.2f} per paying user, revenue at day {day} over {basis}, from {pool_count} matured cohorts pooled across campaigns. {tail}")
    else:
        print(f"affordable:\tn/a, no cohort meets T01 with day {day} matured.")
    if any(name.lower().startswith("account_") for name, *_ in results):
        print("account_rows:\tAn account_ row includes organic revenue and organic paying users, so its payback and the pooled affordable value above are all-in. Read them as possible at most until an organic baseline is subtracted (getting-your-data.md).")
    if estimated:
        print("measurement:\tRows labeled modelled or unknown carry estimated revenue: " + ", ".join(sorted(set(estimated))) + ". Read their payback as a hypothesis, not confirmed. They stay out of the pooled affordable cost.")
    if fallback_rows:
        print("fallback:\t" + ", ".join(fallback_rows) + f": no payers counted by day {cpu_h} in the file, so payers are counted to the export date and affordable_cost reads low (T09).")
    if thin_rows:
        print(f"thin_payers:\t" + ", ".join(thin_rows) + f": fewer than the T01 floor of paying users counted by day {cpu_h}, so affordable_cost is n/a and the row stays out of the pool (T01).")
    references = []
    for name, end, spend, paying, net in results:
        if paying >= MIN_PAYING and day in net and net.get(7) and meta[(name, end)][0] in ("full", "not_given"):
            references.append(net[day] / net[7])
    candidates = [r for r in results if 7 in r[4] and day not in r[4] and (as_of - r[1]).days < day]
    if not candidates:
        print(f"early_read:\tno cohort has day 7 matured and day {day} still open (T30).")
    else:
        multiplier = statistics.median(references) if len(references) >= MIN_REFERENCE else None
        if multiplier is None:
            print(f"early_read:\thypothesis (T30). Not enough matured reference cohorts ({len(references)}) to project day {day}.")
        else:
            print(f"early_read:\thypothesis (T30). Median day {day} to day 7 revenue ratio {multiplier:.2f} from {len(references)} matured cohorts. Day {day} ROAS is projected, not observed.")
        print(f"campaign\tcohort_end\troas_d7\trequired_d7\tprojected_roas_d{day}\tearly_label")
        for name, end, spend, paying, net in candidates:
            roas7 = net[7] / spend
            if paying < MIN_PAYING:
                cells = ["n/a", "n/a", "insufficient_volume"]
            elif multiplier is None:
                cells = ["n/a", "n/a", "no_reference"]
            else:
                required = args.target_roas / multiplier
                cells = [f"{required:.2f}", f"{roas7 * multiplier:.2f}", "on_pace" if roas7 >= required else "behind_pace"]
            print(f"{name}\t{end.isoformat()}\t{roas7:.2f}\t{cells[0]}\t{cells[1]}\t{cells[2]}")
    if ignored:
        print("ignored:\tfilled cells on horizons that have not matured: " + ", ".join(ignored))
    if skan_ignored:
        print("skan_only:\trevenue cells ignored, because SKAdNetwork postbacks end by day 35 and carry no revenue by day (T19): " + ", ".join(skan_ignored) + ". Judge payback from account totals first. An ATT consented MMP cohort is a possible read only, because it holds part of the campaign's payers.")
    print("read:\tROAS here is net revenue over spend for the cohort's install dates. A blank or immature horizon is unknown, not zero.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
