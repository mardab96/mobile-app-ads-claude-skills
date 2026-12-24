#!/usr/bin/env python3
"""SKAdNetwork Conversion Value Check helper (thresholds T01, T19, T20, T21).

Input CSV columns: campaign, window, conversion_value, postbacks. One row per
campaign, postback window, and conversion value, from your MMP or ad network
SKAdNetwork report. window is 1, 2, or 3 (the first, second, or third postback;
T19 lists the day ranges). conversion_value is a fine value from 0 to 63, a
coarse value (low, medium, high), or blank or null when the postback carried no
value. postbacks is the count. Headers are case-insensitive, and a semicolon
delimiter works. A blank campaign is read as unattributed.
Per campaign the helper prints the share of postbacks with a null value (T20),
the share of fine values that equal 0, the number of distinct fine values
used, and, with --purchase-from N, the share of fine values at or above N,
where N is the lowest fine value your schema maps to a purchase. A high zero
share is normal: value 0 means no event in the first window.
A fine value above 63 is an error (T19). A fine value in window 2 or 3 is
labeled fine_in_later_window, because only the first postback carries a fine
value (T19). A campaign with fewer than 20 postbacks (T01) is labeled
insufficient_volume. A campaign with fewer than two distinct non-zero fine values, or with --purchase-from and no fine value at or above N, is labeled thin_schema (T21).
The input file is left unchanged.
"""
import argparse
import sys

sys.dont_write_bytecode = True
from app_ads_common import UNATTRIBUTED, name_or_unattributed, num, read_table  # noqa: E402

MIN_POSTBACKS = 20    # T01
FINE_MAX = 63         # T19
NULL_SHARE = 0.40     # T20

COARSE = {"low", "medium", "high"}


def parse_value(text):
    cleaned = (text or "").strip().lower()
    if cleaned in ("", "null", "none", "n/a"):
        return "null", None
    if cleaned in COARSE:
        return "coarse", cleaned
    number = num(cleaned)
    if number != int(number) or int(number) > FINE_MAX:
        raise ValueError(f"fine conversion value must be a whole number from 0 to 63, got {text!r}")
    return "fine", int(number)


def share(part, whole):
    return "n/a" if not whole else f"{part / whole:.1%}"


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("csv_file")
    parser.add_argument("--purchase-from", type=int, help="lowest fine value that means a purchase in your schema")
    args = parser.parse_args()
    if args.purchase_from is not None and not 0 <= args.purchase_from <= FINE_MAX:
        print("ERROR: purchase-from must be from 0 to 63 (T19)", file=sys.stderr)
        return 2
    try:
        rows = read_table(args.csv_file, ["campaign", "window", "conversion_value", "postbacks"])
        stats = {}
        for row in rows:
            name = name_or_unattributed(row["campaign"])
            window = (row["window"] or "").strip()
            if window not in ("1", "2", "3"):
                raise ValueError(f"window must be 1, 2 or 3, got {window!r}")
            kind, value = parse_value(row["conversion_value"])
            posts = num(row["postbacks"], count=True)
            if posts != int(posts):
                raise ValueError("postbacks must be a whole number")
            entry = stats.setdefault(name, {"total": 0, "null": 0, "coarse": 0, "fine": 0, "zero": 0, "purchase": 0, "values": set(), "late_fine": 0})
            entry["total"] += int(posts)
            if kind == "null":
                entry["null"] += int(posts)
            elif kind == "coarse":
                entry["coarse"] += int(posts)
            else:
                entry["fine"] += int(posts)
                entry["values"].add(value)
                if value == 0:
                    entry["zero"] += int(posts)
                if args.purchase_from is not None and value >= args.purchase_from:
                    entry["purchase"] += int(posts)
                if window != "1":
                    entry["late_fine"] += int(posts)
    except (OSError, ValueError) as error:
        print("ERROR: needs_data:", error, file=sys.stderr)
        return 2
    columns = "campaign\tpostbacks\tnull_share\tfine_share\tcoarse_share\tzero_share_of_fine\tdistinct_fine_values"
    columns += "\tpurchase_share_of_fine\tlabel" if args.purchase_from is not None else "\tlabel"
    print(columns)
    totals = {"total": 0, "null": 0, "coarse": 0, "fine": 0, "zero": 0, "purchase": 0}
    values = set()
    for name, v in stats.items():
        for key in totals:
            totals[key] += v[key]
        values |= v["values"]
        print(line(name, v, args, label_for(name, v, args.purchase_from)))
    print(line("account", dict(totals, values=values), args, "-"))
    print("skan_rule:\tfine values run 0 to 63 and only the first postback carries one; low crowd anonymity gives a null value (T19).")
    print("read:\tA null share at or above 40% (T20) means campaign-level SKAdNetwork numbers are too thin to rank. Read them one level up.")
    return 0


def label_for(name, v, purchase_from=None):
    if name == UNATTRIBUTED:
        return UNATTRIBUTED
    if v["total"] < MIN_POSTBACKS:
        return "insufficient_volume"
    if v["late_fine"]:
        return "fine_in_later_window"
    if v["null"] / v["total"] >= NULL_SHARE:
        return "mostly_null"
    if v["fine"] and (len(v["values"] - {0}) < 2 or (purchase_from is not None and v["purchase"] == 0)):
        return "thin_schema"
    return "ok"


def line(name, v, args, tag):
    cells = [
        name,
        str(v["total"]),
        share(v["null"], v["total"]),
        share(v["fine"], v["total"]),
        share(v["coarse"], v["total"]),
        share(v["zero"], v["fine"]),
        str(len(v["values"])),
    ]
    if args.purchase_from is not None:
        cells.append(share(v["purchase"], v["fine"]))
    cells.append(tag)
    return "\t".join(cells)


if __name__ == "__main__":
    sys.exit(main())
