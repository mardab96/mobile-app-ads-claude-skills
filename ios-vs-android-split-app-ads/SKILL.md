---
name: ios-vs-android-split-app-ads
description: Compares iOS and Android cost per paying user, spend share, and paying-user share for a mobile app on Google Ads and Meta Ads, flags a gap under T25, and says how much of the iOS side is modelled, using the cpu.py operating system table. Use when someone types "iOS vs Android", "which platform pays better", "iOS costs more than Android", or "split spend by operating system". Not for the postback schema itself; use skadnetwork-conversion-value-check-app-ads.
---

# iOS vs Android Split

## Use this skill when

A buyer wants to know whether iOS or Android earns the spend. This skill compares the two sides by cost per paying user and by their share of spend and of paying users (T25). Each side needs the T01 floor. When iOS rows are modelled or SKAdNetwork only, the gap is a `hypothesis` and no range is computed, because part of the iOS paying users is estimated.

Common requests:

- "iOS vs Android: where should the money go?"
- "Which platform pays better?"
- "iOS costs more than Android. Is that real?"
- "Split spend by operating system."

Send these jobs to another skill:

- Postbacks and conversion values: `skadnetwork-conversion-value-check-app-ads`.
- Cost per campaign: `cost-per-paying-user-app-ads`.
- Payback by campaign: `cohort-roas-payback-app-ads`.
- A budget move between the two: `scale-or-hold-decision-app-ads`.

## Required input

Work from pasted exports and screenshots. No live account access is needed. If an input is missing, stop that finding, name the missing input, return `needs_data`, and do not estimate. A count below a volume floor returns `needs_data` (T01).

### Required

- CSV with columns `campaign`, `spend`, `installs`, `new_paying_users`, `os`, `measurement`. `os` is `ios` or `android` on every row that has spend. `measurement` is on every iOS row: `full`, `modelled`, or `unknown`. `skan_only` belongs to cohort revenue rows, not cost rows. A blank value on an iOS row is read as `unknown`. Paying users per campaign come from the MMP.
- Trial length, the export date, and the last spend day, for the maturity check (T02).
- Date range, currency, and the paying-user source.

### Optional

- A payback result for each side from `cohort-roas-payback-app-ads`, and the iOS store total (T07). A shift between sides needs both before it can leave `needs_data`.

Export route:

1. Build the campaign CSV as in `cost-per-paying-user-app-ads`.
2. Add `os` from the MMP platform column, or from the campaign name.
3. Add `measurement` from the MMP report type: `full`, `modelled`, or `unknown` when you cannot tell (see `getting-your-data.md`). A cost row with postbacks only and no paying-user count is labelled `unknown`, and its campaign verdict is `needs_data`.

See `../app-ads-shared/references/getting-your-data.md`.

## Analysis workflow

Read `../app-ads-shared/references/thresholds.md` before step 1.

1. State the date range, the currency, and the paying-user source. Rows with no operating system are excluded. Unattributed paying users (T17) and rows named `organic` are also left out of the table. Counts for both sit on the `os_excluded` and `os_organic` lines. Name all counts.
2. Run the helper and read its operating system table:
   `python3 "<skill-dir>/../app-ads-shared/scripts/cpu.py" "<absolute path to your campaign CSV>" --window-days 30 --trial-days <trial days> --as-of <export date> --window-end <last spend day> --payer-day <payer day>`
3. Check each side against the T01 floor. A side under it is `insufficient_volume` and returns `needs_data`, and the ratio prints `n/a` (T25).
4. Read the cost ratio and the gap between spend share and paying-user share against T25.
5. Read the `measurement` column. A blank `measurement` on an iOS row is read as `unknown`, never as `full`. When iOS rows are `modelled` or `unknown`, tag the iOS gap `hypothesis` (verdict `possible`), compute no range, and check the iOS total against the store count (T07). A paying-user count that comes from the MMP's model, or from ATT-consented users only, is partial: label that row `modelled`, because consented users hold only part of the campaign's payers while spend covers all users (T09). Do not put `skan_only` on a cost row, because it belongs to cohort revenue rows, and `cpu.py` prints a warning when it sees one. An `unknown` campaign is `needs_data` for ranking, the same rule as `cost-per-paying-user-app-ads`.
6. Compare same-intent campaigns across the two systems only. Retargeting against prospecting is not a comparison.
7. Check whether the gap holds for both platforms (Google and Meta) separately. A gap on one platform only is a campaign question.
8. Fill the decision table. An `unknown` iOS side makes the budget shift `needs_data`: read payback per side and the T07 store total first. A `modelled` iOS side may pass at `possible`, tagged `hypothesis`: when the T07 store total is checked and Cohort ROAS Payback reads `paid_back` (or `slow_payback` with cash to wait) on both sides, propose one step within T15, verdict `approval_needed`, and run Scale Or Hold for the campaign (its gate 4 reads a `modelled` row the same way). Only with a `full` iOS side is the shift `likely`. A second route works with or without an MMP: RevenueCat iOS paying users by install week, plus iOS spend, run as in `getting-your-data.md`. Run its pre-check first: one T15 step is often unreadable at a small account's volume, so use a readable test from T26. Two consecutive steps read together (a spend increase) can support an iOS step. A pause of one platform's iOS spend for 28 days or more supports keep or cut only, because it measures the average cost of the whole iOS budget. It is billing data, so an iOS step from the two-step route can reach `approval_needed`, capped at `possible`.

## Decision rules

Thresholds live in `../app-ads-shared/references/thresholds.md`.

Script contract: see `cost-per-paying-user-app-ads`. Its operating system table has columns `os`, `spend`, `installs`, `paying_users`, `cost_per_install`, `cost_per_paying`, `spend_share`, `paying_share`, `measurement`, `T25_label`, followed by an `os_ratio` line, an `os_excluded` line and a `t17_os` line when unattributed paying users exist, a `measurement` line when a row is `modelled`, and a `skan_only_cost_row` warning when a cost row carries that label.

| T25 label | Meaning | Verdict | Next step |
|---|---|---|---|
| `higher_cost` | Cost ratio meets T25 and this side costs more | `likely` that this side is less efficient when both sides are `full`. `possible` with the evidence tag `hypothesis` when either side is `modelled` or `unknown` (T25) | Both sides `full`: test a shift within T15. A `modelled` iOS side with the T07 store total checked and payback read as `paid_back` (or `slow_payback` with cash to wait) on both sides: one T15 step at `possible`, `approval_needed`. An `unknown` iOS side, or no payback read: `needs_data` for the shift |
| `lower_cost` | Cost ratio meets T25 and this side costs less | `likely` when both sides are `full`. `possible` with the evidence tag `hypothesis` when either side is `modelled` or `unknown` (T25) | Same line as above |
| `share_gap` | Cost ratio is under T25, but spend share and paying-user share differ by the T25 gap | `possible` | Read payback before any shift |
| `balanced` | Neither T25 test is met | `confirmed` as arithmetic | No shift on this evidence |
| `insufficient_volume` | A side under T01 | `needs_data` | Widen the dates or pool under T18 |
| `not_compared` | This side meets T01 but the other side is missing from the file or under T01 | `needs_data` | Add the other operating system, or widen the dates |

| Pattern | Verdict | Next step |
|---|---|---|
| iOS rows are `modelled` | `possible` that iOS paying users are estimated | `skadnetwork-conversion-value-check-app-ads` |
| Gap on Meta only | `possible` a campaign issue | `install-to-paid-by-campaign-app-ads` |
| Gap and weak payback on the costly side | `likely` | `cohort-roas-payback-app-ads`, then `scale-or-hold-decision-app-ads` |

## Output format

Use labels and tags from `../app-ads-shared/references/output-standard.md`.

```markdown
## iOS vs Android: [app], [dates], [currency]
Source: [MMP] | iOS measurement: [full, modelled, or unknown]
Command run: [exact command]

### Operating system table
| OS | Spend | Paying | Cost per paying | Spend share | Paying share | Label |
|---|---|---|---|---|---|---|

### Decision table
| Finding | Evidence | Verdict | Severity | Confidence | Business impact | Next step |
|---|---|---|---|---|---|---|

### Data gaps
[missing inputs and the verdict each would firm up]
```

## Practical example

Illustrative only: numbers come from the synthetic sample `examples/data/cpu_campaigns.csv`, a 30-day export.

```text
os spend installs paying_users cost_per_install cost_per_paying spend_share paying_share measurement T25_label
android 14000.00 10400 172 1.35 81.40 46.7% 57.7% full lower_cost
ios 16000.00 5850 126 2.74 126.98 53.3% 42.3% modelled higher_cost
os_ratio: ios cost per paying user divided by android cost per paying user = 1.56 (T25)
os_excluded: 40 paying users in unattributed rows are not in this table (T17). By os: ios 40.
```

iOS takes 53.3% of spend and 42.3% of paying users, and costs 126.98 per paying user against 81.40 on Android, a ratio of 1.56, at or above T25. Here iOS includes one retargeting row and Android has none, so this table mixes intents. With iOS prospecting only, the cost is 126.79 (14200 over 112) and the ratio is still 1.56, so the verdict holds. All the iOS rows are `modelled`, so the iOS gap is a `hypothesis` and no range is computed. Recommendation: the shift is `needs_data` for now, because the T07 store total for iOS is not checked and iOS payback is not read on both sides. Once both are in and both sides read `paid_back`, one T15 step from iOS to Android prospecting may be proposed at `possible` for human approval, and read after the T26 period. With an `unknown` iOS side it would stay `needs_data`.

## Common failure modes

- Reading a modelled iOS number as exact.
- Comparing iOS retargeting with Android prospecting.
- Moving a large share of spend in one step.
- Calling iOS bad because it costs more, with no payback check.
- Dropping rows with no operating system and hiding it.

## Route to next

Postbacks: `skadnetwork-conversion-value-check-app-ads`. Payback: `cohort-roas-payback-app-ads`. Budget: `scale-or-hold-decision-app-ads`.

## Guardrails

- Never change a live account, budget, bid, tag, page, price, or form.
- Never invent numbers. Missing data becomes `needs_data`.
- End in an approval-ready recommendation for a named human decision.
- Never present a modelled iOS cost as exact.
- Never move budget on one operating system comparison alone.
- Never request or echo names, emails, or phone numbers. Ask for them removed before per-customer rows are pasted.
- If the product is not a mobile app (web-only SaaS, ecommerce, or lead-gen), say so and stop.
