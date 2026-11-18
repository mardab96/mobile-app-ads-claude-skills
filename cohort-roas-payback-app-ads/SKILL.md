---
name: cohort-roas-payback-app-ads
description: Reads return on ad spend by install cohort at day 7, 30, 90, and 180 for a mobile app, nets out store fees and refunds, and says whether each campaign cohort has paid back, using the roas_horizon.py helper and T09. Use when someone types "cohort ROAS", "when does this campaign pay back", "ROAS by install cohort", or "payback by campaign". Not for cost per paying user alone; use cost-per-paying-user-app-ads.
---

# Cohort ROAS Payback

## Use this skill when

A buyer wants to know whether the money spent on a campaign comes back as revenue, and when. This skill follows one install cohort per row through day 7, 30, 90, and 180, and day 365 when you add it. It uses net revenue, not gross, and treats a horizon that has not matured as unknown, never zero (T09). You can set your own ROAS target and payback day, read the affordable cost per paying user, and get an early read of a young cohort (T30).

Common requests:

- "Cohort ROAS by campaign."
- "When does this campaign pay back?"
- "ROAS by install cohort for last spring."
- "Payback by campaign: is Meta iOS ever going to earn its spend back?"

Send these jobs to another skill:

- Cost of one paying user: `cost-per-paying-user-app-ads`.
- A budget decision: `scale-or-hold-decision-app-ads`.
- Retention by campaign: `day-7-retention-by-campaign-app-ads`.
- Counts that disagree: `ad-platform-vs-store-count-check-app-ads`.

## Required input

Work from pasted exports and screenshots. No live account access is needed. If an input is missing, stop that finding, name the missing input, return `needs_data`, and do not estimate. A count below a volume floor returns `needs_data` (T01).

### Required

- CSV with columns `campaign`, `cohort_end`, `spend`, `paying_users`, and cumulative revenue as `revenue_d7`, `revenue_d30`, `revenue_d90`, `revenue_d180`. Add `revenue_d365` for a 365 day payback. One row per campaign cohort. `cohort_end` is the last install date in the cohort. A weekly or monthly cohort matures N days after its last install day, so use daily rows when you need an earlier read. `revenue_dN` is read as in-app purchase revenue. If the app also earns ad revenue, give `iap_revenue_dN` and `ad_revenue_dN` instead.
- Columns `os` and `measurement` (`full`, `modelled`, `skan_only`, or `unknown`) on every row of an app that runs on iOS. A blank `measurement` on an iOS row is read as `unknown`, never as `full`.
- Export date (`--as-of`).
- Net share (`--net-share`): the share of in-app purchase revenue you keep after the store fee and refunds. It is not applied to ad revenue, which has no store fee. State where the figure comes from.

### Optional

- Blank cells for horizons that have not matured. `--target-roas` and `--payback-day` (30, 90, 180, or 365) when your plan differs from the T09 defaults. Columns `paying_users_d30`, `paying_users_d90`, `paying_users_d180`, and `paying_users_d365`: payers counted by that day, which the affordable cost needs. `--cpu-horizon` (30, 90, 180, or 365) picks which of them the affordable cost divides by (see step 6).

Export route:

1. In the MMP, export cumulative revenue by install cohort for 7, 30, 90, and 180 days. RevenueCat splits revenue by campaign only when an MMP or an ad network integration sends it the attribution, so the MMP export stays the source here and RevenueCat checks the total.
2. Add spend per campaign for the same install dates from the ad exports.
3. Build the CSV from the template.
4. No MMP: export RevenueCat new paying users and revenue by install week at account and OS level, and build rows named `account_ios` and `account_android`, in their own file. Tag the result `possible`, because organic payers and their revenue sit in the row, so its ROAS is higher than paid-only ROAS. A `paid_back` label on an account row is not proof the ads paid back: subtract an organic baseline first. Baseline means the revenue one install-week cohort earns by day N with no paid spend. Take it from install weeks before paid ads, or from organic installs, and subtract its revenue at day N from each account cohort's revenue at day N. See `getting-your-data.md` for the definition and the method. Without a baseline, use the platform test in `scale-or-hold-decision-app-ads`. Per-campaign payback for Meta stays `needs_data` without MMP attribution.

See `../app-ads-shared/references/getting-your-data.md`.

## Analysis workflow

Read `../app-ads-shared/references/thresholds.md` before step 1.

1. State the export date, the currency, and the net share with its source. A missing net share is `needs_data`. Use the split columns when ad revenue is part of the app's income.
2. Run the helper:
   `python3 "<skill-dir>/../app-ads-shared/scripts/roas_horizon.py" "<absolute path to your cohort revenue CSV>" --as-of <export date> --net-share <net share>`
3. To judge against another ROAS target or payback day, add `--target-roas` and `--payback-day`. Read each row's ROAS at each horizon. A horizon shown as `immature` has not had time to mature, and a filled cell on it is ignored with a note.
4. Read the label. `paid_back` means ROAS reached the target by the payback day. `slow_payback` means by the last horizon only: day 180, or day 365 when you give it (T09).
5. For a cohort that is `behind` or `open`, write what it needs: the day it must reach the target, and the date that horizon matures.
6. Derive the affordable cost per paying user: net revenue per paying user at the payback day divided by the target ROAS (T09). Your cost figure counts payers by some day, such as day 30. Divide by payers counted by that same day: pass `--cpu-horizon 30` for a cost file counted by day 30, and give `paying_users_d30`. A ceiling on another day is a different number. Without the column the helper falls back to `paying_users` counted to the export date, says so in the `affordable` line, and the value reads too low. Per cohort, read the `affordable_cost` column. For all matured cohorts of measured rows, read the `affordable` line. Pass a campaign's own value to `cpu.py` as `--affordable-cost campaign=value`, with `--payer-day` set to the same day.
7. For a cohort whose day 7 has matured and whose payback day has not, read the `early_read` table. It is a `hypothesis` (T30), never a result. A `behind_pace` cohort gets a check date, not a cut.
8. A row under the T01 floor is `insufficient_volume` and returns `needs_data`. Do not mix cohorts of different ages in one verdict. Quote the cohort end date beside every line.
9. A `skan_only` cohort gets no payback verdict: the helper ignores its revenue cells and lists them, because SKAdNetwork postbacks end by day 35 and carry no revenue by day (T19). Judge iOS payback from account totals first, with an organic baseline subtracted, at `possible`. An ATT consented MMP cohort is a `possible` read only, because it holds part of the campaign's payers while spend covers all users. A `modelled` or `unknown` row prints its numbers but its verdict is `possible`, never `confirmed`, and it stays out of the pooled affordable cost.
10. Read the plan mix. Annual and monthly plans pay on different clocks. A cohort with many annual buyers shows most of its revenue on day 7 or day 30, then goes flat. A cohort of monthly buyers builds slowly and may still be rising at day 90. Ask for the plan mix of each cohort. When the mix changed between cohorts, compare cohorts only within the same mix, or read the revenue split by plan. A day 7 early read (T30) is the least reliable when the mix differs, so tag it `hypothesis` and say so. Never apply a mix assumption you were not given.
11. Fill the decision table. A `not_paid_back` campaign gets a hold on new spend and a route to retention and promise checks. It is a cut condition only under gate 4 of `scale-or-hold-decision-app-ads`. That gate reads `behind` or `not_paid_back` on the newest payback-matured cohort as `hold`. It needs three things for a cut: `behind` or `not_paid_back` on each of the two newest such cohorts, on `full` rows, the campaign's current cost per paying user above its own affordable cost, and, for a `behind` cohort, a stated cash rule with no cash to wait. A campaign with no matured cohort yet may get one test step within T15 at `hypothesis`, verdict `approval_needed`, only when at least two cohorts have an `on_pace` early read (T30) and the other gates pass. Otherwise it is `hold` until the payback day matures. A `paid_back` or `slow_payback` result on a `modelled` row can pass gate 4 at `possible`.

## Decision rules

Thresholds live in `../app-ads-shared/references/thresholds.md`.

Script contract: input is the CSV, `--as-of`, `--net-share`, optional `--target-roas`, `--payback-day`, `--cpu-horizon`, `--us-dates`, and `--decimal-comma`. Output columns are `campaign`, `cohort_end`, `spend`, `paying_users`, `roas_d7`, `roas_d30`, `roas_d90`, `roas_d180`, `payback`, `label`, `affordable_cost`, `measurement`, then a `payback_rule` line, an `affordable` line, a `measurement` line for modelled or unknown rows, an `early_read` line with its own table, and an `ignored` or `skan_only` line when cells were left out. A `roas_d365` column appears when the file has day 365 data or the payback day is 365.

| Label | Meaning | Verdict | Next step |
|---|---|---|---|
| `paid_back` | ROAS reached the target by the payback day (T09) | `confirmed` as arithmetic on a `full` row, `possible` on a `modelled`, `unknown`, `account_` or `all_paid` row | Eligible for a scale check |
| `slow_payback` | ROAS reached the target only by the last horizon (T09) | `confirmed` as arithmetic on a `full` row, `possible` on a `modelled`, `unknown`, `account_` or `all_paid` row | Scale only if your cash allows the wait |
| `behind` | Payback day matured and ROAS below the target (T09), last horizon not matured | `monitor` here. Gate 4 of `scale-or-hold-decision-app-ads` reads it on the newest matured cohort as `hold` | Name the date the last horizon matures |
| `not_paid_back` | Last horizon matured and ROAS below the target (T09) | `confirmed` as arithmetic on a `full` row, `possible` on a `modelled`, `unknown`, `account_` or `all_paid` row | Hold new spend, route to retention. A cut only under scale-or-hold gate 4 |
| `open` | Payback day not matured | `needs_data` | Wait for the horizon |
| `needs_data` | Payback day, or the last horizon, has matured but its cell is blank | `needs_data` | Fill the missing cell from the MMP |
| `insufficient_volume` | Below the T01 floor | `needs_data` | Widen the cohort |
| `skan_only` | Measurement is `skan_only`, so revenue by day is not available (T19) | `needs_data` | Account totals first, then an ATT consented MMP cohort at `possible` |
| `on_pace` (early read) | Day 7 ROAS at or above the needed day 7 ROAS (T30) | `monitor`, evidence tag `hypothesis` | Check again when the payback day matures |
| `behind_pace` (early read) | Day 7 ROAS below the needed day 7 ROAS (T30) | `monitor`, evidence tag `hypothesis` | Name a check date, do not cut on this alone |
| `no_reference` (early read) | Too few matured reference cohorts (T30) | `needs_data` | Wait for older cohorts |

| Pattern | Verdict | Next step |
|---|---|---|
| Net share is a guess | `needs_data` | Take it from the store and refund reports |
| Cohort is iOS and `skan_only`, or has no `measurement` | `needs_data` for payback | `skadnetwork-conversion-value-check-app-ads`, then account totals, or an ATT consented MMP cohort at `possible` |
| `not_paid_back` and weak retention | `likely` | `day-7-retention-by-campaign-app-ads` |

## Output format

Use labels and tags from `../app-ads-shared/references/output-standard.md`.

```markdown
## Cohort ROAS payback: [app], [currency], as of [date], net share [value] ([source])
Command run: [exact command]

### Per cohort
| Campaign | Cohort end | Spend | Paying | ROAS d7 | d30 | d90 | d180 | Label | Affordable cost | Measurement |
|---|---|---|---|---|---|---|---|---|---|---|

### Decision table
| Finding | Evidence | Verdict | Severity | Confidence | Business impact | Next step |
|---|---|---|---|---|---|---|

### Data gaps
[missing inputs and the verdict each would firm up]
```

## Practical example

Illustrative only: numbers come from the synthetic sample `examples/data/roas_cohorts.csv`, with a net share of 0.85 and the default `--cpu-horizon 30`.

```text
campaign cohort_end spend paying_users roas_d7 roas_d30 roas_d90 roas_d180 payback label affordable_cost measurement
google_app_android_prospecting 2026-05-15 12000.00 160 0.21 0.53 0.92 1.17 d180 slow_payback 110.50 full
google_app_ios_prospecting 2026-05-15 10000.00 120 0.32 0.77 1.15 1.45 d90 paid_back 143.44 modelled
meta_app_ios_prospecting 2026-05-15 9000.00 60 skan_only skan_only skan_only skan_only n/a skan_only n/a skan_only
meta_app_android_prospecting 2026-05-15 9000.00 60 0.11 0.30 0.49 0.62 not_yet not_paid_back 122.78 full
meta_app_android_prospecting 2026-07-31 6000.00 70 0.21 0.57 0.88 immature not_yet behind 131.75 full
campaign cohort_end roas_d7 required_d7 projected_roas_d90 early_label
google_app_android_prospecting 2026-10-25 0.15 0.23 0.66 behind_pace
```

Google Android prospecting reached 1.17 only by day 180, so it is `slow_payback`, and its own affordable cost is 110.50 on payers counted by day 30. Google iOS prospecting reached 1.15 by day 90, but its row is `modelled`, so the verdict is `possible`, and its 143.44 stays out of the pooled affordable cost. Meta iOS prospecting is `skan_only`: its revenue cells are ignored and it has no payback verdict, so it is `needs_data`. Meta Android prospecting stood at 0.62 on a matured day 180 for the 2026-05-15 cohort and is `not_paid_back`, and its newer 2026-07-31 cohort is `behind` at 0.88 on day 90. Those are its two newest payback-matured cohorts, but that is not yet a cut. Gate 4 of `scale-or-hold-decision-app-ads` also compares the campaign's current cost with its own affordable cost (131.75 here), and the sample cost run prints 100.00 for Meta Android, so there is no cut condition. This skill does not cut. Scale Or Hold owns the cut, and a named human has to approve it. Google Android's cohort that ended 2026-10-25 shows 0.15 on day 7 against 0.23 needed. That early read is a `hypothesis` (T30), so it gets a check date, not a cut. Recommendation: hold new spend on Meta Android prospecting, route it to `day-7-retention-by-campaign-app-ads`, and send the gate 4 read to `scale-or-hold-decision-app-ads`. Ask for account totals before judging Meta iOS, and read an ATT consented cohort as a `possible` read only.

## Common failure modes

- Using gross revenue where net revenue belongs.
- Reading an immature horizon as zero.
- Mixing cohorts of different ages in one verdict.
- Quoting a payback date as a forecast.
- Leaving out refunds and store fees.

## Route to next

Cost: `cost-per-paying-user-app-ads`. Retention: `day-7-retention-by-campaign-app-ads`. Measurement on iOS: `skadnetwork-conversion-value-check-app-ads`. Budget decision: `scale-or-hold-decision-app-ads`.

## Guardrails

- Never change a live account, budget, bid, tag, page, price, or form.
- Never invent numbers. Missing data becomes `needs_data`.
- End in an approval-ready recommendation for a named human decision.
- Never promise a payback date.
- Never treat an immature horizon as a result.
- Never give a payback verdict to a `skan_only` cohort.
- Never request or echo names, emails, or phone numbers. Ask for them removed before per-customer rows are pasted.
- If the product is not a mobile app (web-only SaaS, ecommerce, or lead-gen), say so and stop.
