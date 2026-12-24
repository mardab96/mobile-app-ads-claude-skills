#!/usr/bin/env python3
"""Ad Platform vs Store Count Check helper (thresholds T01, T06, T07, T08).

Default mode. Input CSV columns: source, mmp_count, and optional platform_reported
and store_count. One row per source and operating system, for the same dates. A
source is a name such as google_ads_android or meta_ads_ios. The counts are
installs, or new paying users, but never a mix in one file. Leave
platform_reported blank on a total row, and store_count blank on a row when the
store cannot separate that source.
Prints the ratio of the ad platform count to the MMP or Firebase count and
labels it against the T06 band. When store_count is filled, it prints the ratio
of the MMP count to the store count and labels it against the T07 band.
A row whose smaller count is under 20 (T01) is labeled insufficient_volume.

--events mode. Input CSV columns: event, sdk_count, backend_count. One row per
in-app event for the same dates. backend_count is the count from the source of
truth, such as RevenueCat or store receipts for purchases, or your own
database for signups. Prints sdk_count divided by backend_count and labels it
against the T08 band: over_counting above the band (duplicates), and
under_counting below it (lost events).

Headers are case-insensitive, and a semicolon delimiter works. Counts may carry
thousands commas. The input file is left unchanged.
"""
import argparse
import sys

sys.dont_write_bytecode = True
from app_ads_common import num, read_table  # noqa: E402

MIN_COUNT = 20                 # T01, counted units in the smaller of two counts
PLATFORM_BAND = (0.75, 1.25)   # T06, ad platform count over MMP count
STORE_BAND = (0.75, 1.25)      # T07, MMP count over store count
EVENT_BAND = (0.80, 1.20)      # T08, SDK event count over backend count


def count(value, column):
    number = num(value, count=True)
    if number != int(number):
        raise ValueError(f"{column} must be a whole number, got {value!r}")
    return int(number)


def ratio_text(value):
    return "n/a" if value is None else f"{value:.2f}"


def band_label(value, band, low_name, high_name):
    if value < band[0]:
        return low_name
    if value > band[1]:
        return high_name
    return "within_band"


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("csv_file")
    parser.add_argument("--events", action="store_true", help="compare in-app events with a backend count (T08)")
    args = parser.parse_args()
    try:
        if args.events:
            rows = read_table(args.csv_file, ["event", "sdk_count", "backend_count"])
        else:
            rows = read_table(args.csv_file, ["source", "mmp_count"])
    except (OSError, ValueError) as error:
        print("ERROR: needs_data:", error, file=sys.stderr)
        return 2
    try:
        if args.events:
            print("event\tsdk_count\tbackend_count\tsdk_to_backend\tT08_label")
            for row in rows:
                name = (row["event"] or "").strip()
                if not name:
                    raise ValueError("an event name is blank")
                sdk = count(row["sdk_count"], "sdk_count")
                backend = count(row["backend_count"], "backend_count")
                if min(sdk, backend) < MIN_COUNT:
                    tag, ratio = "insufficient_volume", (sdk / backend if backend else None)
                else:
                    ratio = sdk / backend
                    tag = band_label(ratio, EVENT_BAND, "under_counting", "over_counting")
                print(f"{name}\t{sdk}\t{backend}\t{ratio_text(ratio)}\t{tag}")
            print("event_rule:\tthe SDK count over the backend count must sit between 0.80 and 1.20 (T08).")
            print("read:\tThe backend count is the source of truth. over_counting points to duplicate events. under_counting points to lost events.")
            return 0
        print("source\tplatform_reported\tmmp_count\tstore_count\tplatform_to_mmp\tmmp_to_store\tT06_label\tT07_label")
        for row in rows:
            name = (row["source"] or "").strip()
            if not name:
                raise ValueError("a source name is blank")
            platform_text = (row.get("platform_reported") or "").strip()
            platform = count(platform_text, "platform_reported") if platform_text else None
            mmp = count(row["mmp_count"], "mmp_count")
            store_text = (row.get("store_count") or "").strip()
            store = count(store_text, "store_count") if store_text else None
            if platform is None:
                first, first_tag = None, "no_platform_count"
            elif min(platform, mmp) < MIN_COUNT:
                first, first_tag = (platform / mmp if mmp else None), "insufficient_volume"
            else:
                first = platform / mmp
                first_tag = band_label(first, PLATFORM_BAND, "platform_under", "platform_over")
            if store is None:
                second, second_tag = None, "no_store_count"
            elif min(mmp, store) < MIN_COUNT:
                second, second_tag = (mmp / store if store else None), "insufficient_volume"
            else:
                second = mmp / store
                second_tag = band_label(second, STORE_BAND, "mmp_under", "mmp_over")
            print(f"{name}\t{platform if platform is not None else 'n/a'}\t{mmp}\t{store if store is not None else 'n/a'}\t{ratio_text(first)}\t{ratio_text(second)}\t{first_tag}\t{second_tag}")
    except ValueError as error:
        print(f"ERROR: needs_data: invalid row ({error})", file=sys.stderr)
        return 2
    print("band_rule:\tplatform_to_mmp must sit between 0.75 and 1.25 (T06); mmp_to_store between 0.75 and 1.25 (T07).")
    print("read:\tA gap outside the band is a measurement question first. Check dates, time zone, attribution windows, and iOS modelling before you change a bid.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
