---
name: cost-per-paying-user-app-ads
description: Works out what a mobile app pays for one new paying user, per Google Ads and Meta Ads campaign, with the cpu.py helper and the T01 volume floor, and shows which campaign carries the blended number. Use when someone types "what does a paying user cost", "cost per paying user by campaign", "our CPI looks fine but nobody pays", or "which campaign gets us paying users cheapest". Not for the install-to-paid rate; use install-to-paid-by-campaign-app-ads.
---

# Cost Per Paying User

## Use this skill when

A buyer needs the cost of one new paying user per campaign, counted from the MMP (or from RevenueCat account rows when there is no MMP) and not from the ad platform. This skill divides campaign spend by new paying users for matching dates. It applies T01 as a volume floor, keeps cost per install as a diagnostic only, checks that recent installs had time to pay (T02), and flags unattributed paying users under T17. An app paid mainly by ads has few paying users, so judge it on ROAS with `cohort-roas-payback-app-ads`.

Common requests:

- "What does a paying user cost?"
- "Cost per paying user by campaign for last month."
- "Our CPI looks fine but nobody pays."
- "Which campaign gets us paying users cheapest?"

Send these jobs to another skill:

- Share of installs that turn into paid: `install-to-paid-by-campaign-app-ads`.
- Platform and MMP disagree on counts: `ad-platform-vs-store-count-check-app-ads`.
- Months or days to earn the spend back: `cohort-roas-payback-app-ads`.
- iOS against Android: `ios-vs-android-split-app-ads`.
- A budget decision: `scale-or-hold-decision-app-ads`.

## Required input

Work from pasted exports and screenshots. No live account access is needed. If an input is missing, stop that finding, name the missing input, return `needs_data`, and do not estimate. A count below a volume floor returns `needs_data` (T01).

### Required

- With an MMP: CSV with columns `campaign`, `spend`, `installs`, `new_paying_users`. Paying users come from the MMP, counted by install date for the same dates as spend. RevenueCat and store counts are totals. RevenueCat splits by campaign only when an MMP or an ad network integration sends it the attribution, so the MMP stays the source of each campaign row, and RevenueCat checks the account line.
- No paid MMP: the same columns in two rows named `account_ios` and `account_android`, with `os` set to the system and `measurement` set to `full`. Paying users come first from the RevenueCat "Conversion to Paying" chart (30 day timeframe, split by store; names not verified). Fallback: RevenueCat customers first seen inside the window and first paid within 30 days of first seen, split by store. Installs are store first-time downloads by OS, and spend is Google Ads plus Meta Ads Manager spend by OS for the same days. Use `--payer-day 30`. Build the file with the "First hour, no MMP" block in `../app-ads-shared/examples/copy-paste-prompts.md`. Sample file: `../app-ads-shared/examples/data/account_cpu.csv`, with its output in `../app-ads-shared/examples/demo-outputs.md`. Result: a blended cost by OS, `possible` at most, because organic payers sit inside it. Meta per campaign stays `needs_data`.
- Date range, currency, and whether spend includes tax.
- Trial length in days, the export date, and the last day of the spend window. Spend must end at least the trial length plus 7 days of billing lag before the export date (T02), or recent installs have not had time to pay and every cost reads too high. If paying users are counted by a fixed day N after install (30, 90, 180, or 365), name N: the spend window then ends at least N days before the export date, and any affordable cost you compare with must count payers by the same day N (T09).
- Count of new paying users whose campaign is unknown (a blank campaign row is fine). Organic paying users go in a row named `organic`.

### Optional

- Columns `os` (ios or android) and `measurement` (`full`, `modelled`, or `unknown` for a paying-user count; `skan_only` is for cohort revenue rows, not cost rows), which add an operating system table. A blank `measurement` on an iOS row is read as `unknown`, never as `full`, so label every iOS row. A paying-user count that is the MMP's estimate is `modelled` (T09). A cost row with postbacks only and no paying-user count is labelled `unknown`, and its campaign verdict is `needs_data`.
- Days covered by the file, passed as `--window-days`.

Export route:

1. In Google Ads and Meta Ads Manager, export spend and installs per campaign for the date range.
2. From the MMP, export new paying users per campaign by install date for the same dates. RevenueCat can send purchases into the MMP. Use the RevenueCat dashboard only to check the total. With no MMP, use the RevenueCat "Conversion to Paying" chart first: it groups customers by the date they were first seen, so set the conversion timeframe to 30 days, split by store (platform), and export it. Chart and option names are not verified, so check them inside RevenueCat. Fallback: the customer list (first seen inside the window, first paid within 30 days of first seen, split by store). Last and weakest fallback: the plain new paying customers count, labelled "by payment date", which is not by install cohort and usually reads the cost low. Add the platform spend per OS from step 1.
3. Join on the campaign name and build the CSV from the template.

See `../app-ads-shared/references/getting-your-data.md`.

## Analysis workflow

Read `../app-ads-shared/references/thresholds.md` before step 1.

1. State the date range, currency, tax treatment, and the paying-user definition. If spend and user dates differ, stop with `needs_data`. Confirm that the window ends at least the trial length plus 7 days of billing lag before the export date (T02); if it does not, the maturity line prints `needs_data` and a compare run labels every incremental cost `needs_data`.
2. Confirm every per-campaign paying-user count comes from the MMP. Store and RevenueCat counts are totals that check the account line. An ad platform conversion is never a paying user. With no MMP, the `account_` rows come from RevenueCat, `cpu.py` prints an `account_rows:` line for them, and every reading stays `possible` at most.
3. Keep unknown-campaign users as an `unattributed` row with zero spend. A named row with zero spend and paying users is read the same way and listed in a `reclassified` line. Paying users in a row named `organic` keep the `organic` label: they are counted, never ranked, and never counted toward T17. Never spread either row across campaigns.
4. Run the helper:
   `python3 "<skill-dir>/../app-ads-shared/scripts/cpu.py" "<absolute path to your campaign CSV>" --window-days 30 --trial-days <trial days> --as-of <export date> --window-end <last spend day> --payer-day <payer day>`
   Use `--payer-day <payer day>` whenever new_paying_users counts payers by a fixed day. Drop it only when payers are counted to the export date. Pool names need an OS: an `ios` or `android` word in the name, or an `os` column, for example `--pool meta_android_pool=meta_android_a,meta_android_b`.
5. Read each campaign's cost per paying user and its T01 label. A campaign labelled `insufficient_volume` returns `needs_data`: show its arithmetic, and do not rank it. When most campaigns fail T01, widen to 90 days and pool under T18 with `--pool name=campaign_a,campaign_b`. Pooling reads the platform from the first word of each name (`google_`, `meta_`), so rename members in the export if they do not start that way.
6. Read cost per install as a diagnostic. A low CPI with a high cost per paying user means the installs do not pay.
7. Apply T17 to the `unattributed` row only. At or above the T17 share, rankings are provisional. Google App campaigns and Meta app ads attribute themselves, so the remedy is in the MMP: check the network integration for each, the cost and campaign name mapping, the ATT opt-in rate, and the SKAdNetwork setup. An install-link fix does not apply to them. When unattributed or organic paying users exist, a `blended:` line states that the account line carries paying users with no cost, so its cost per paying user is lower than the paid-only figure. It gives the attributed-only figure beside it. Quote that one for paid traffic.
   Campaign names `restricted`, `unknown`, `none`, and `(not set)`, in any letter case, count as unattributed. When the unattributed rows carry an `os` value, `cpu.py` prints `os_excluded` and `t17_os` per operating system. Read T17 on the campaign's own system, and use the account-wide share only as a `possible` fallback.
8. Fill the decision table and route each open question.

## Decision rules

Thresholds live in `../app-ads-shared/references/thresholds.md`.

Script contract: input is the CSV path, optional `--window-days`, `--pool` (repeatable), `--compare`, `--affordable-cost` (a number, or `campaign=number`, repeatable), and `--trial-days`, `--as-of` and `--window-end` together. `--payer-day` (30, 90, 180, or 365) needs those three, is required with `--compare`, and sets the latest allowed window end to the payer day before the export date when that is longer than the trial plus 7 days (T02, T09). Required columns are `campaign`, `spend`, `installs`, `new_paying_users`. Headers are case-insensitive, dashes and spaces become underscores, and a comma or semicolon delimiter is detected. Money may carry commas, spaces, and a currency symbol. A blank cell, `NaN`, `--`, or a European decimal comma exits with code 2 unless `--decimal-comma` is set. Output columns are `campaign`, `spend`, `installs`, `paying_users`, `cost_per_install`, `cost_per_paying`, `install_to_paid`, `T01_label`, plus an `account` line, a `maturity:` line, and a `blended:` line when unattributed or organic paying users exist. Cost per install, cost per paying user, and install-to-paid on the account line share one base: all spend and all installs.

A `--compare` run reads a spend step between two periods. That is the job of `scale-or-hold-decision-app-ads`, which holds the labels and the T26 routes.

| T01 label | Meaning | Verdict | Next step |
|---|---|---|---|
| `ok` | Campaign meets the T01 floor | `confirmed` as arithmetic on a `full` row, `possible` on a `modelled`, `unknown`, `account_` or `all_paid` row | Compare campaigns of the same platform and operating system |
| `insufficient_volume` | Below the T01 floor | `needs_data`, arithmetic only | Widen the window or pool under T18 |
| `no_paying_users` | Zero paying users in the window | `needs_data` (T01) | Widen the window under T18 |
| `pooled` | Same-platform, same-OS, same-intent campaigns summed under T18 | `confirmed` as arithmetic on a `full` row, `possible` on a `modelled`, `unknown`, `account_` or `all_paid` row | Report as one line; it cannot be split back out |
| `unattributed` | Blank campaign, or zero spend with paying users | `needs_data` for its cost | Apply T17, then check the MMP integration and cost mapping |
| `organic` | Row named `organic` | Counted, never ranked, outside T17 | Report it beside the paid rows |

| Pattern | Verdict | Next step |
|---|---|---|
| Spend and user dates or currency differ | `needs_data` | Re-export matched windows |
| Paying users come from an ad platform | `needs_data` | Replace with MMP counts, or with RevenueCat account rows when there is no MMP |
| No MMP, account rows | `possible` at most | Blended cost by OS; Meta per campaign stays `needs_data` |
| Unattributed users reach the T17 share | `needs_data` for ranking | Check the MMP network integrations, cost mapping, ATT opt-in rate, and SKAdNetwork setup |
| `maturity:` line is `needs_data` or `not_checked` | `needs_data` for any incremental cost | Re-export with an earlier window end (T02) |
| Low CPI, high cost per paying user | `likely` that installs do not pay | `install-to-paid-by-campaign-app-ads` |
| An iOS row has no `measurement`, or has no paying-user count (postbacks only) | `needs_data` for ranking that row | Label it, then `skadnetwork-conversion-value-check-app-ads` |
| A campaign row is `modelled` | `possible` that cost is overstated or understated, and a ranking on it is a `hypothesis` | `skadnetwork-conversion-value-check-app-ads` |
| App earns mainly from ad revenue | `needs_data` for cost per paying user as a verdict | Judge on ROAS: `cohort-roas-payback-app-ads` |

## Output format

Use labels and tags from `../app-ads-shared/references/output-standard.md`.

```markdown
## Cost per paying user: [app], [currency], [dates], tax [included/excluded]
User source: [MMP / RevenueCat account rows] | Unattributed: [count] | Organic: [count] | Maturity: [ok / needs_data / not_checked]
Command run: [exact command]

### Per campaign
| Campaign | Spend | Installs | Paying | Cost per paying | Cost per install | T01 label |
|---|---|---|---|---|---|---|

### Decision table
| Finding | Evidence | Verdict | Severity | Confidence | Business impact | Next step |
|---|---|---|---|---|---|---|

### Data gaps
[missing exports or settings, and the verdict each would firm up]

### Approval-ready recommendation
[one action, its owner, and its prerequisite]
```

## Practical example

Illustrative only: numbers come from the synthetic sample `examples/data/cpu_campaigns.csv`, a 30-day export.

```text
campaign spend installs paying_users cost_per_install cost_per_paying install_to_paid T01_label
google_app_android_prospecting 9600.00 6400 128 1.50 75.00 2.0% ok
google_app_ios_prospecting 7200.00 2400 72 3.00 100.00 3.0% ok
meta_app_ios_prospecting 7000.00 3000 40 2.33 175.00 1.3% ok
meta_app_android_prospecting 4400.00 4000 44 1.10 100.00 1.1% ok
meta_app_ios_retargeting 1800.00 450 14 4.00 128.57 3.1% insufficient_volume
unattributed 0.00 900 40 n/a n/a 4.4% unattributed
account 30000.00 17150 338 1.75 88.76 2.0% ok
```

Meta iOS prospecting shows 175.00 per paying user against 75.00 for Google Android. Its row carries `modelled` in the `measurement` column of `cpu_campaigns.csv`: the 40 paying users are the MMP's estimate, never postback counts turned into users. Every iOS row in the file is `modelled`, so any iOS ranking is a `hypothesis`. Android rows are `full` and are not held back by that. Its cost per install of 2.33 looks ordinary. Retargeting has 14 paying users, under the T01 floor, so its 128.57 stays arithmetic. Unattributed users are 40 of 338 overall, but they all sit on iOS: `t17_os` shows 24.1% of iOS paying users, at or above T17, and 0.0% of Android. So iOS campaign rankings are provisional and Android rankings are not blocked. Both networks attribute themselves, so the next step for iOS is to check the MMP integrations, cost mapping, ATT opt-in rate, and SKAdNetwork setup, then route to `install-to-paid-by-campaign-app-ads`. This file counts payers by day 30. Run with `--trial-days 7 --as-of 2026-11-16 --window-end 2026-10-16 --payer-day 30` and the `maturity:` line prints `ok`.

## Common failure modes

- Counting installs or platform conversions as paying users.
- Printing 0 for a campaign with no paying users.
- Spreading unattributed users across campaigns by spend share.
- Ranking campaigns on a line labelled `insufficient_volume`.
- Judging a campaign by cost per install alone.
- Mixing dates, currencies, or tax treatment between spend and the MMP.

## Route to next

Install-to-paid rate: `install-to-paid-by-campaign-app-ads`. Count gaps: `ad-platform-vs-store-count-check-app-ads`. Payback: `cohort-roas-payback-app-ads`. Operating system gap: `ios-vs-android-split-app-ads`. Budget decision: `scale-or-hold-decision-app-ads`.

## Guardrails

- Never change a live account, budget, bid, tag, page, price, or form.
- Never invent numbers. Missing data becomes `needs_data`.
- End in an approval-ready recommendation for a named human decision.
- Never use a platform-reported conversion as a paying user.
- Never present an `insufficient_volume` line as a finding.
- Never present cost per paying user as profit or payback.
- Never request or echo names, emails, or phone numbers. Ask for them removed before per-customer rows are pasted.
- If the product is not a mobile app (web-only SaaS, ecommerce, or lead-gen), say so and stop.
