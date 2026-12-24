#!/usr/bin/env python3
"""Bid Event Picker helper (thresholds T01, T12, T13, T15, T29).

Input CSV columns: event, funnel_order, events_30d, users_30d, paying_users_30d.
One row per in-app event for the last 30 days. funnel_order is a whole number
where a higher number is closer to payment (install 1, signup 2, trial 3,
purchase 4). users_30d is the number of different users who did the event.
paying_users_30d is how many of those users have paid. Headers are
case-insensitive, and a semicolon delimiter works.
--platform google or meta is required.
google: an event passes when different users per day, per campaign, reach 10
(T12). meta: an event passes when events in 7 days, per ad set, reach 50 (T13).
--splits N is the number of campaigns (google) or ad sets (meta) that would
share the volume. The default is 1.
The helper picks the deepest event that passes. Rows with fewer than 20 users
(T01) are labeled insufficient_volume and never picked.
--spend X (spend for the same 30 days) adds the observed cost per event.
--affordable-cost X (the highest cost per paying user you can afford) adds a
ceiling cost per event: the affordable cost times the paying users per event
(the event's paying users divided by its events, so a repeated event is not
counted as a user).
The first target range runs from the observed cost per event up to that cost
plus the T15 step, and never above the ceiling.
--daily-budget X is the total daily budget. It is divided by --splits, and the
budget of one campaign (google) or ad set (meta) is checked against 10 times
the target cost per event (T29).
The input file is left unchanged.
"""
import argparse
import sys

sys.dont_write_bytecode = True
from app_ads_common import num, read_table  # noqa: E402

MIN_USERS = 20        # T01
GOOGLE_USERS_DAY = 10  # T12, different users per day per campaign
META_EVENTS_WEEK = 50  # T13, events in 7 days per ad set
STEP = 0.20           # T15, largest single move
BUDGET_MULTIPLE = 10  # T29, daily budget over target cost per event


def count(value, column):
    number = num(value, count=True)
    if number != int(number):
        raise ValueError(f"{column} must be a whole number, got {value!r}")
    return int(number)


def money(value):
    return "n/a" if value is None else f"{value:.2f}"


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("csv_file")
    parser.add_argument("--platform", choices=["google", "meta"], required=True)
    parser.add_argument("--splits", type=int, default=1)
    parser.add_argument("--spend", type=float)
    parser.add_argument("--affordable-cost", type=float)
    parser.add_argument("--daily-budget", type=float)
    args = parser.parse_args()
    if args.splits < 1:
        print("ERROR: splits must be 1 or more", file=sys.stderr)
        return 2
    for name in ("spend", "affordable_cost", "daily_budget"):
        value = getattr(args, name)
        if value is not None and value <= 0:
            print(f"ERROR: {name.replace('_', '-')} must be above zero", file=sys.stderr)
            return 2
    try:
        rows = read_table(args.csv_file, ["event", "funnel_order", "events_30d", "users_30d", "paying_users_30d"])
        events = []
        for row in rows:
            name = (row["event"] or "").strip()
            if not name:
                raise ValueError("an event name is blank")
            order = count(row["funnel_order"], "funnel_order")
            total = count(row["events_30d"], "events_30d")
            users = count(row["users_30d"], "users_30d")
            paying = count(row["paying_users_30d"], "paying_users_30d")
            if paying > users:
                raise ValueError(f"{name}: more paying users than users")
            if users > total:
                raise ValueError(f"{name}: more users than events")
            events.append({"event": name, "order": order, "events": total, "users": users, "paying": paying})
    except (OSError, ValueError) as error:
        print("ERROR: needs_data:", error, file=sys.stderr)
        return 2
    for item in events:
        if args.platform == "google":
            item["volume"] = item["users"] / 30 / args.splits
            item["passes"] = item["volume"] >= GOOGLE_USERS_DAY
        else:
            item["volume"] = item["events"] * 7 / 30 / args.splits
            item["passes"] = item["volume"] >= META_EVENTS_WEEK
        item["rate"] = item["paying"] / item["users"] if item["users"] else None
        item["thin"] = item["users"] < MIN_USERS
    passing = [i for i in events if i["passes"] and not i["thin"]]
    picked = max(passing, key=lambda i: i["order"]) if passing else None
    unit = "users_per_day_per_campaign" if args.platform == "google" else "events_per_7_days_per_ad_set"
    print(f"event\tfunnel_order\tevents_30d\tusers_30d\tpaying_share\t{unit}\tlabel")
    for item in sorted(events, key=lambda i: i["order"]):
        if item["thin"]:
            tag = "insufficient_volume"
        elif item is picked:
            tag = "pick"
        elif item["passes"]:
            tag = "passes_volume"
        else:
            tag = "too_thin"
        rate = "n/a" if item["rate"] is None else f"{item['rate']:.1%}"
        print(f"{item['event']}\t{item['order']}\t{item['events']}\t{item['users']}\t{rate}\t{item['volume']:.1f}\t{tag}")
    threshold = "10 users per day per campaign (T12)" if args.platform == "google" else "50 events in 7 days per ad set (T13)"
    print(f"volume_rule:\t{args.platform} needs {threshold}; splits={args.splits}")
    if picked is None:
        print("target:\tneeds_data: no event passes the volume rule. Use the most frequent event now, pool campaigns, or widen the window.")
        print("read:\tPick the deepest event that passes volume. Re-run when a deeper event grows.")
        return 0
    observed = args.spend / picked["events"] if args.spend else None
    ceiling = args.affordable_cost * picked["paying"] / picked["events"] if args.affordable_cost and picked["paying"] and picked["events"] else None
    low = high = None
    if observed is None:
        tag = "no_spend_given"
    elif ceiling is None:
        tag = "no_ceiling_given"
    elif observed > ceiling:
        tag = "over_ceiling"
    else:
        low = observed
        high = min(ceiling, observed * (1 + STEP))
        tag = "range_ok"
    print("target_event\tobserved_cost_per_event\tceiling_cost_per_event\tfirst_target_low\tfirst_target_high\tlabel")
    print(f"{picked['event']}\t{money(observed)}\t{money(ceiling)}\t{money(low)}\t{money(high)}\t{tag}")
    if args.daily_budget is not None:
        basis = high if high is not None else observed
        if basis is None:
            print("budget_check:\tneeds_data: give --spend so a target cost per event exists (T29).")
        else:
            need = BUDGET_MULTIPLE * basis
            share = args.daily_budget / args.splits
            unit_name = "campaign" if args.platform == "google" else "ad set"
            verdict = "ok" if share >= need else "too_small"
            note = "" if args.platform == "google" else "; hypothesis: T29 is Google guidance"
            print(f"budget_check:\tdaily budget {args.daily_budget:.2f} over {args.splits} {unit_name}(s) is {share:.2f} per {unit_name}, against {need:.2f} (10 times the top of the target cost per event, T29): {verdict}{note}")
    print("read:\tThe target moves by no more than 20% in one step (T15). Cost per event is a bid input; cost per paying user is the judge.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
