#!/usr/bin/env python3
"""Onboarding Drop-Off Finder helper (threshold T16).

Input CSV columns: stage, previous, current. One row per funnel stage, in
funnel order from the first stage (install) to the last (paid). previous and
current are the number of different users who reached the stage in the earlier
and the later period. Use two periods of equal length, and one source, one
operating system, or all traffic per file, never a mix. Headers are
case-insensitive, and a semicolon delimiter works.
For each step from one stage to the next the helper prints the step conversion
in both periods and the relative change. A step is judged only when at least
100 users enter it and at least 30 users reach it in both periods (T16);
otherwise it is labeled needs_data. A judged step is worse when its conversion
fell by at least 10% relative (T16), better when it rose by at least 10%, and
stable otherwise. The bottleneck is the worse step with the largest relative
fall. A later stage count above an earlier one is an error.
The input file is left unchanged.
"""
import argparse
import sys

sys.dont_write_bytecode = True
from app_ads_common import num, read_table  # noqa: E402

MIN_ENTER = 100    # T16
MIN_REACH = 30     # T16
MOVE = 0.10        # T16, relative change in step conversion


def count(value, column):
    number = num(value, count=True)
    if number != int(number):
        raise ValueError(f"{column} must be a whole number, got {value!r}")
    return int(number)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("csv_file")
    args = parser.parse_args()
    try:
        rows = read_table(args.csv_file, ["stage", "previous", "current"])
        stages = []
        for row in rows:
            name = (row["stage"] or "").strip()
            if not name:
                raise ValueError("a stage name is blank")
            stages.append((name, count(row["previous"], "previous"), count(row["current"], "current")))
        if len(stages) < 2:
            raise ValueError("need at least two stages")
        for (a, a_prev, a_cur), (b, b_prev, b_cur) in zip(stages, stages[1:]):
            if b_prev > a_prev or b_cur > a_cur:
                raise ValueError(f"stage {b} has more users than stage {a}")
    except (OSError, ValueError) as error:
        print("ERROR: needs_data:", error, file=sys.stderr)
        return 2
    print("step\tenter_prev\treach_prev\tconv_prev\tenter_cur\treach_cur\tconv_cur\trelative_change\tlabel")
    judged = []
    for (a, a_prev, a_cur), (b, b_prev, b_cur) in zip(stages, stages[1:]):
        conv_prev = b_prev / a_prev if a_prev else None
        conv_cur = b_cur / a_cur if a_cur else None
        enough = min(a_prev, a_cur) >= MIN_ENTER and min(b_prev, b_cur) >= MIN_REACH
        if not enough or not conv_prev:
            tag, change = "needs_data", None
        else:
            change = conv_cur / conv_prev - 1
            if change <= -MOVE:
                tag = "worse"
                judged.append((change, f"{a}_to_{b}"))
            elif change >= MOVE:
                tag = "better"
            else:
                tag = "stable"
        shown = "n/a" if change is None else f"{change:+.1%}"
        pct = lambda v: "n/a" if v is None else f"{v:.1%}"  # noqa: E731
        print(f"{a}_to_{b}\t{a_prev}\t{b_prev}\t{pct(conv_prev)}\t{a_cur}\t{b_cur}\t{pct(conv_cur)}\t{shown}\t{tag}")
    first, last = stages[0], stages[-1]
    whole_prev = last[1] / first[1] if first[1] else None
    whole_cur = last[2] / first[2] if first[2] else None
    pct = lambda v: "n/a" if v is None else f"{v:.2%}"  # noqa: E731
    print(f"whole_funnel\t{first[1]}\t{last[1]}\t{pct(whole_prev)}\t{first[2]}\t{last[2]}\t{pct(whole_cur)}\t-\t-")
    if judged:
        change, step = min(judged)
        print(f"bottleneck:\t{step} ({change:+.1%} relative, T16)")
    else:
        print("bottleneck:\tnone; no judged step fell by the T16 margin")
    print("read:\tA step is judged only with at least 100 users entering and 30 reaching it in both periods (T16). Use two periods of equal length.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
