---
name: weekly-app-ads-readout-app-ads
description: Builds a one-page Monday readout for a mobile app running Google Ads and Meta Ads, from the week's exports, listing what changed, what is trustworthy, and up to three decisions for approval, and switches to small account mode (T18) for any campaign under the T01 floor. Use when someone types "weekly app ads readout", "Monday app ads report", "what changed in our app ads this week", or "one page summary of our app campaigns". Not for a single budget decision; use scale-or-hold-decision-app-ads.
---

# Weekly App Ads Readout

## Use this skill when

A buyer wants one page each Monday that says what changed, which numbers can be trusted, and what to decide this week. This skill runs the other skills' checks in a fixed order and stops at three decisions. Small account mode (T18) switches on per campaign: a campaign that misses T01 in the normal window gets the T18 window and pools before the readout says anything about it. Campaigns that meet T01 keep their own line. One readout covers one app, so a studio with several apps runs it once per app.

Common requests:

- "Weekly app ads readout."
- "Monday app ads report for the client."
- "What changed in our app ads this week?"
- "One page summary of our app campaigns."

Send these jobs to another skill:

- A single budget decision: `scale-or-hold-decision-app-ads`.
- A count mismatch in detail: `ad-platform-vs-store-count-check-app-ads`.
- Creative detail: `meta-creative-fatigue-check-app-ads` or `google-app-asset-review-app-ads`.
- Payback detail: `cohort-roas-payback-app-ads`.

## Required input

Work from pasted exports and screenshots. No live account access is needed. If an input is missing, stop that finding, name the missing input, return `needs_data`, and do not estimate. A count below a volume floor returns `needs_data` (T01).

### Required

- Campaign CSV with columns `campaign`, `spend`, `installs`, `new_paying_users` for your normal window. Paying users are counted by install cohort, and the spend window ends at least the trial length plus 7 days of billing lag before the export date (T02). Re-export the T18 window for campaigns that miss T01. For a change line, add a second CSV: the previous matured window of equal length, ending one window earlier and passing the same maturity rule. Do not use a CSV of the last few days, because those installs have not had time to pay.
- Change log: every budget, bid, creative, event, or store change of the last 14 days, with dates.
- Paying-user source: the MMP for per-campaign counts. RevenueCat and store totals check the account line only. RevenueCat splits by campaign only when an MMP or an ad network integration sends it attribution.
- No paid MMP: use the account rows `account_ios` and `account_android` (RevenueCat paying users by install cohort and OS, counted by your payer day, and ad-platform spend by OS), with `measurement` set to `full` because they are billing data. Keep the confidence tag at `possible`.
  - Organic payers sit in those rows, so the OS table built from them is all-in and its T25 gap is a `hypothesis`. Subtract an organic baseline before you read their payback (see `cohort-roas-payback-app-ads`).
  - Add Google Android campaign rows from GA4 or Firebase where it carries the campaign, and `all_paid` rows for the T26 compare.
  - Keep three kinds of file apart: account rows, Google Android campaign rows, and the two `all_paid` period files. Never mix them in one file, because `cpu.py` exits 2 on a mixed file.
  - Meta campaign rows stay `needs_data` for paying users. Details are in `getting-your-data.md`.
- Cohort revenue CSV for the Payback block (`roas_cohorts.csv` columns). Spend and paying users share one window. Cohort revenue uses matured cohorts, so its window is older. Both T26 periods go in the change log.

### Optional

- Output of the other skills' helpers for the same period.
- Store and ad platform install totals for a count check.
- All-spend payback, for every user, MMP or not: the RevenueCat account rows `account_ios` and `account_android` for the same install week (or store-console revenue totals by OS and install week), in their own file with the `roas_cohorts.csv` columns. Spend is all paid spend on that OS, so it covers Meta iOS spend that is `skan_only` per campaign. No MMP: `account_` rows, `possible` at most; needs an organic baseline. Subtract the organic baseline from the revenue first (see `cohort-roas-payback-app-ads`). Tag the line `possible`. With neither source, this line is `needs_data`.

Export route:

1. Export the campaign table from Google Ads, Meta Ads Manager, and the MMP. Match rows on the exact campaign name, the date, and the OS (see the joining note in `getting-your-data.md`). Without a paid MMP, build the rows from the no-MMP route in that file.
2. Fill the change log by hand from the account history.
3. Build the CSV from the template.

See `../app-ads-shared/references/getting-your-data.md`.

## Analysis workflow

Read `../app-ads-shared/references/thresholds.md` before step 1.

1. State the period, the currency, and the paying-user source. Mark every number with its evidence tag. Name the reporting lag: the newest spend day sits at least the trial length plus 7 days before the export date (T02), or the payer day N before it when payback is counted by day N (T09). A readout always describes an older period than today. Cadence: when one T15 step cannot clear the T26 floor at your volume, read money decisions monthly on 28-day periods, and use the weekly readout for tracking, creative, and funnel checks. Add one week-over-week line under the Leadership headline: the cohorts that reached their payback day this week, with ROAS against target; the T30 early-read trend, tagged `hypothesis`; and, when nothing is readable, "no budget verdict this week, next readable date YYYY-MM-DD".
2. Run the cost view on the normal window:
   `python3 "<skill-dir>/../app-ads-shared/scripts/cpu.py" "<absolute path to your campaign CSV>" --window-days 30 --trial-days <trial days> --as-of <export date> --window-end <last spend day> --payer-day <payer day>`
   No paid MMP: run the command once per file, never on a mixed file.
   - First the account rows, then the Google Android rows.
   - For a budget move, run the pre-check first (spend change divided by the affordable cost against the T26 floor). If it says unreadable, say so and choose a readable route from T26: 28 day periods, two consecutive T15 steps, or a pause. A pause supports keep or cut only. A scale step comes only from two consecutive steps.
   - Then run `--compare` on two `all_paid` period files with `--stepped-spend` set to the stepped platform's before and after spend, and with `--trial-days`, `--as-of`, `--window-end`, and `--payer-day` (the day your payer counts are taken by; `--compare` exits 2 without it).
   - Write the result at platform level, `possible` at most. Meta campaign rows stay `needs_data`.
3. For campaigns that miss T01, run the T18 window and pool them under T18:
   `python3 "<skill-dir>/../app-ads-shared/scripts/cpu.py" "<absolute path to your long window campaign CSV>" --window-days 90 --trial-days <trial days> --as-of <export date> --window-end <last spend day> --payer-day <payer day> --pool google_android_pool=google_android_a,google_android_b`
4. List campaigns that meet T01 and campaigns that do not. Pooled lines are labelled `pooled`. A campaign that still misses T01 gets `needs_data`, never a rank.
5. Apply T17 to unattributed paying users (blank, restricted, or unknown rows only; rows labeled `organic` are outside T17) and say whether it makes the ranking provisional. Fix it in the MMP: check the network integration for Google App campaigns and Meta app ads, the cost and campaign name mapping, and the ATT and SKAdNetwork share. It is not an install-link fix.
6. Add one line per other check that you have inputs for: install-to-paid (T02, T03), Day 7 retention (T04, T05), counts (T06, T07), SKAdNetwork (T20, T21), the iOS gap (T25), and creative fatigue (T14). An iOS gap built on `modelled` rows is a `hypothesis`. Then add one roll-up line for Google against Meta and one for iOS against Android: spend, paying users, and the payback label of each side, from the same files. A side that misses T01 is `needs_data`.
7. Payback block: run `python3 "<skill-dir>/../app-ads-shared/scripts/roas_horizon.py" "<absolute path to your cohort revenue CSV>" --as-of <export date> --net-share <net share> --cpu-horizon <payer day>`. For each campaign, write the newest payback-matured cohort (horizon day 7, 30, 90, 180, or 365 when the file has it) with its label, plus the T30 early read for a young cohort.
   - A `skan_only` cohort gets `needs_data`, never a payback label. A `behind_pace` early read is `monitor`.
   - Payers counted to the export date and not by a fixed day: remove the `paying_users_dN` columns from the cohort file, so the ceiling uses `paying_users` and the helper prints a `fallback:` line. Otherwise keep `--cpu-horizon` equal to the payer day, because its default of 30 reads the `paying_users_d30` column.
   - Trend line per platform: the `roas_d7` of its 4 newest cohorts from the main table, next to the `required_d7` the `early_read` table prints, tagged `hypothesis` (T30). With fewer than 4 cohorts, say so and give no trend.
   All-spend payback line, once per OS: run `roas_horizon.py` on the account rows file with the same `--as-of` and `--net-share`, and write the newest payback-matured cohort per OS with its label and ROAS. Tag it `possible`, because the organic baseline is an estimate. Without a baseline, write `needs_data` for this line.
8. Compare each change in the log with the movement after it. A change inside the T15 gap is `monitor`, because T15 sets the minimum time between steps.
9. Choose at most three decisions. Each names its owner and its first prerequisite.
10. Write the trust section: which numbers are confirmed, which are modelled, and which are `needs_data`.

## Decision rules

Thresholds live in `../app-ads-shared/references/thresholds.md`.

Script contract: see `cost-per-paying-user-app-ads` for `cpu.py` and `cohort-roas-payback-app-ads` for `roas_horizon.py`. This skill adds no helper of its own.

| Section | Rule | Verdict |
|---|---|---|
| Numbers you can trust | Meets T01, matched dates, source named, maturity `ok` (T02) | `confirmed` as arithmetic |
| Numbers you cannot trust yet | Below T01, unattributed share at T17 on that OS, `mostly_null` iOS (T20), an iOS ranking built on `modelled` rows, a maturity line that is not `ok` | `needs_data` |
| What changed | A logged change followed by a measured move | `likely`; `possible` when two changes overlap |
| Decisions | At most three, each with a prerequisite | `approval_needed` or `hold` |

| Pattern | Verdict | Next step |
|---|---|---|
| All campaigns under T01 after T18 | `needs_data` | Report arithmetic only and extend the window |
| A change inside the T15 gap | `monitor` | Read again after the T15 gap |
| A count outside T06 or T07 | `needs_data` for rankings | `ad-platform-vs-store-count-check-app-ads` |

## Output format

Use labels and tags from `../app-ads-shared/references/output-standard.md`.

```markdown
## Weekly readout: [app], week of [date], [currency]

### Leadership headline
Payback: [newest matured cohort, ROAS on its horizon day against the target, confirmed or possible]
Cost: [cost per paying user per OS against the most you can afford. The ceiling must come from the same OS and the same measurement base as the cost; an OS with no such cohorts reads "no ceiling yet". Confirmed or possible]
Decision: [the one decision for approval, its owner, confirmed or possible]
Week over week: [cohorts that reached their payback day this week with ROAS against target; T30 early-read trend, hypothesis; or "no budget verdict this week, next readable date YYYY-MM-DD"]

Window: [normal window; T18 window for campaigns under T01] | Source: [MMP]
Command run: [exact command]
Reading rule: cost and payback describe installs from the stated window. Only the T30 early read is fresh this week.

### One line per area
| Area | Finding | Evidence | Verdict |
|---|---|---|---|

### What changed
[logged changes and the movement after each]

### Decisions for approval (at most three)
| Decision | Owner | Prerequisite | Verdict |
|---|---|---|---|

### Numbers not to trust yet
[each item and the missing input]
```

## Practical example

Illustrative only: figures come from the synthetic samples `examples/data/cpu_campaigns.csv`, a 30-day export that stands in for the normal window, and `examples/data/roas_cohorts.csv` for the Payback block. This block shows the campaigns that carry a decision. Google iOS prospecting (modelled, 72 paying users at 100.00) is left out to keep the page short.

```text
Leadership headline
Payback: Meta Android 2026-07-31 cohort is at 0.88 on day 90 against 1.00 needed, behind, confirmed as arithmetic
Cost: Android 81.40 per paying user against 117.84 you can afford, possible. iOS: no ceiling yet, its cohorts are modelled
Decision: check the MMP network integration and cost mapping for the 40 unattributed paying users, owner: [name], possible
Week over week: no cohort in the sample file reached its payback day this week. Google Android 2026-10-25 early read 0.15 against 0.23 needed, behind_pace, hypothesis
Window: 30 days. Campaigns under T01 need the T18 window before they get a line.
Reading rule: cost and payback describe installs from the stated window. Only the T30 early read is fresh this week.
Account: spend 30000.00, 338 paying users, cost per paying 100.67 attributed-only on 298 paying users (88.76 blended, including 40 unattributed)
Google Android prospecting: 75.00 per paying user, full measurement, meets T01, confirmed as arithmetic
Meta iOS prospecting: 175.00 per paying user, meets T01, modelled: a ranking is a hypothesis, and a gap against Android is a hypothesis (T25)
Meta iOS retargeting: 14 paying users, below T01, needs_data
Unattributed: 40 of 338 paying users, above the T17 line, all on iOS (24.1% of iOS paying users, 0.0% of Android), so iOS rankings are provisional and Android rankings are not blocked by it
Roll-up, platform (prospecting only): Google 16800.00 spend, 200 paying, 84.00 per paying user. Meta prospecting 11400.00 spend, 84 paying, 135.71 per paying user. Meta retargeting (1800.00 spend, 14 paying, below T01) is left out. Payback, newest payback-matured cohort: Google Android 2026-05-15 slow_payback; Meta Android 2026-07-31 behind (2026-05-15 not_paid_back)
Roll-up, system (prospecting only): iOS 14200.00 spend, 112 paying, 126.79 (modelled, hypothesis). Android 14000.00 spend, 172 paying, 81.40 (full)
Reporting lag: the spend window ends 2026-10-16, 31 days before the 2026-11-16 export (payers counted by day 30, which is longer than the 7 trial days plus 7 billing lag days, T02)
Numbers not to trust yet: Meta iOS rows (modelled, hypothesis), and Meta iOS retargeting (14 paying users, below T01), which needs a re-export over the T18 window
Payback uses the newest cohort whose day 90 has matured (here 2026-05-15 for Google Android and 2026-07-31 for Meta Android); this week's spend shows up only in the T30 early read, as a hypothesis.
Payback: Meta Android 2026-07-31 cohort 0.88 on day 90, behind, hold under gate 4 in Scale Or Hold (current cost 100.00 against its own affordable 131.75, so no cut condition; the older 2026-05-15 cohort is not_paid_back); Google Android 2026-10-25 early read 0.15 against 0.23 needed, behind_pace, hypothesis (T30), monitor; Meta iOS cohort skan_only, needs_data
All-spend payback (possible; the sample account file `examples/data/account_cohorts.csv` stands for RevenueCat or store totals, which are billing data, so its rows are tagged `full`. It is built as if the organic baseline were already subtracted, so no further subtraction is shown here. Its iOS spend includes the Meta iOS spend that is skan_only per campaign, and its revenue is the billing total, not an attribution): iOS 2026-05-15 cohort slow_payback, 1.06 on day 180 (spend 19000.00); Android 2026-05-15 cohort not_paid_back, 0.94 on day 180 (spend 21000.00). In your own file, subtract the organic baseline first (`getting-your-data.md`, RevenueCat section); until then this line is possible at most
Trend (hypothesis, T30), roas_d7 of the newest cohorts in the file: Google Android 2026-05-15 0.21, 2026-10-25 0.15 against 0.23 needed. Meta Android 2026-05-15 0.11, 2026-07-31 0.21. Two cohorts per platform, fewer than 4, so no trend yet
Decisions: 1 check the MMP network integration and cost mapping for the unattributed paying users, 2 send Meta Android prospecting to Scale Or Hold for gate 4 once its 2026-07-31 cohort reaches day 180 (no cut condition now), owner: [name], 3 check the iOS total against the store count (T07)
```

Google Android's arithmetic is confirmed. Meta iOS prospecting and retargeting are `needs_data` or a hypothesis. Unattributed users sit on iOS, so iOS rankings are provisional and Android rankings are not. Recommendation: approve the MMP integration check first. Meta Android is a hold, not a cut, because its current cost is under its own affordable cost, and its July cohort could still reach `slow_payback`.

## Common failure modes

- Writing more than three decisions.
- Ranking campaigns that fail T01.
- Calling a move in the last 7 days a trend.
- Skipping the change log and crediting a bid change for a seasonal move.
- Mixing paying users from two sources in one table.

## Route to next

Budget decision: `scale-or-hold-decision-app-ads`. Counts: `ad-platform-vs-store-count-check-app-ads`. Creative: `meta-creative-fatigue-check-app-ads`. Payback: `cohort-roas-payback-app-ads`.

## Guardrails

- Never change a live account, budget, bid, tag, page, price, or form.
- Never invent numbers. Missing data becomes `needs_data`.
- End in an approval-ready recommendation for a named human decision.
- Never write a decision that lacks a prerequisite.
- Never present a pooled line as a single campaign.
- Never request or echo names, emails, or phone numbers. Ask for them removed before per-customer rows are pasted.
- If the product is not a mobile app (web-only SaaS, ecommerce, or lead-gen), say so and stop.
