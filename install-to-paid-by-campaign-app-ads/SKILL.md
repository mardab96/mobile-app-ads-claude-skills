---
name: install-to-paid-by-campaign-app-ads
description: Shows which Google Ads and Meta Ads campaigns send mobile app installs that turn into paying users, using matured install cohorts only, with the conversion_rate.py helper and the T02 and T03 rules. Use when someone types "install to paid by campaign", "which campaign installs convert to paid", "installs are not turning into subscribers", or "install to subscriber rate". Not for cost per paying user; use cost-per-paying-user-app-ads.
---

# Install To Paid By Campaign

## Use this skill when

A buyer sees installs but few paying users and wants to know which campaign sends the installs that pay. This skill counts an install only once it is old enough to have paid (T02), compares each campaign with the account rate, and flags a weak campaign under T03. Young installs are not failures yet.

Common requests:

- "Install to paid by campaign."
- "Which campaign installs convert to paid?"
- "Installs are not turning into subscribers."
- "Is Meta iOS worse than Google at getting people to pay?"

Send these jobs to another skill:

- Cost of one paying user: `cost-per-paying-user-app-ads`.
- Users who stay after a week: `day-7-retention-by-campaign-app-ads`.
- Users who leave before the paywall: `onboarding-drop-off-finder-app-ads`.
- Paywall offer itself: `paywall-offer-review-app-ads`.

## Required input

Work from pasted exports and screenshots. No live account access is needed. If an input is missing, stop that finding, name the missing input, return `needs_data`, and do not estimate. A count below a volume floor returns `needs_data` (T01).

### Required

- CSV with columns `campaign`, `install_date`, `installs`, `paying_users`. One row per campaign and install date. For a weekly cohort, put the last install day of the week in `install_date`, so the whole cohort has matured; daily rows avoid the problem. Paying users are the ones who paid from that install cohort, counted from the MMP. RevenueCat splits by campaign only when an MMP or an ad network integration sends it attribution, so it checks the total.
- Export date (`--as-of`).
- Trial length in days (`--trial-days`, 0 when there is no trial).

### Optional

- Billing lag in days beyond the default (`--billing-lag-days`).
- Pools of small campaigns (`--pool`) and a window (`--window-days`) for small accounts.

Export route:

1. In the MMP, open the cohort report, group by campaign and install date, and add installs and the purchase or subscription event.
2. Keep the cohort rows. Do not collapse them into one total.
3. Save as CSV with the template header.
4. No MMP: build rows named `account_ios` and `account_android` in their own file, from RevenueCat new paying users by install week plus store installs. For Google Android per campaign, use the GA4 first-user campaign export where GA4 carries the campaign, in a separate file. Meta per campaign stays `needs_data`. Tag every number `possible` at most.
5. Interim weekly Meta signal, no MMP: compare Meta's account total of start-trial (or purchase) events with RevenueCat trial starts for the same dates (T06). If they agree within T06, rank Meta ad sets on Meta-reported start-trial or purchase events, tagged `hypothesis`. Allowed use: creative or ad-set refresh decisions only, never a budget cut or raise. If T06 fails, no ranking.

See `../app-ads-shared/references/getting-your-data.md`.

## Analysis workflow

Read `../app-ads-shared/references/thresholds.md` before step 1.

1. State the export date, the trial length, and the paid event. A missing trial length is `needs_data`.
2. Run the helper:
   `python3 "<skill-dir>/../app-ads-shared/scripts/conversion_rate.py" "<absolute path to your cohort CSV>" --as-of <export date> --trial-days <trial days>`
3. Check the `maturity_rule` line. Only cohorts at least as old as the trial plus the billing lag are counted (T02). Immature installs appear in their own column. When your paying users are counted by a fixed day N (30, 90, 180, or 365), add `--payer-day N`: a cohort then needs to be at least N days old, when that is longer.
4. Read each campaign's rate and label. A campaign under the T02 volume floor is `insufficient_volume` and returns `needs_data`.
5. Flag a campaign as weak when its rate is at or under the T03 ratio of the account rate and it meets T02. Account rate: the `account` line covers every row in the file, so it is an all-OS rate. Write "all-OS fallback" beside it when no per-OS account rate is given. For a per-OS account rate, run the helper once on a file that holds one OS only.
6. For a small account, rerun with `--window-days 90` and `--pool name=a,b` for campaigns of the same platform, same OS, and same intent (T18). Never pool retargeting with prospecting.
7. Apply T17 to the `unattributed` row.
8. Fill the decision table and route the weak campaign.

## Decision rules

Thresholds live in `../app-ads-shared/references/thresholds.md`.

Script contract: input is the cohort CSV, `--as-of`, `--trial-days`, optional `--billing-lag-days`, `--payer-day`, `--pool`, `--window-days`, and `--us-dates`. Output columns are `campaign`, `installs`, `matured`, `immature`, `paying_users`, `install_to_paid`, `label`, plus an `account` line and the `maturity_rule` line. Paying users are counted from matured cohorts only.

| Label | Meaning | Verdict | Next step |
|---|---|---|---|
| `ok` | Meets T02, not weak under T03 | `confirmed` as arithmetic when you state the row is `full`; `possible` when you state it is `modelled`, `unknown`, `account_` or `all_paid` | Compare with cost per paying user |
| `weak_install_to_paid` | Meets T02 and at or under the T03 ratio | `likely` that the campaign sends low-intent installs | Check the ad promise, then onboarding |
| `insufficient_volume` | Below the T02 floor | `needs_data` | Widen the window or pool under T18 |
| `pooled` | Same-platform, same-OS, same-intent campaigns summed | `confirmed` as arithmetic when you state the row is `full`; `possible` when you state it is `modelled`, `unknown`, `account_` or `all_paid` | Report as one line |
| `unattributed` | Blank campaign | `needs_data` for ranking | Apply T17 |

Every iOS row is `possible` at most unless you state it is `full`. This helper does not read `os` or `measurement`, so you label each row in your answer.

| Pattern | Verdict | Next step |
|---|---|---|
| Weak rate, ad promise differs from the store page | `likely` mismatch | `ad-to-store-promise-match-app-ads` |
| Weak rate, steep onboarding fall | `possible` | `onboarding-drop-off-finder-app-ads` |
| Weak rate on one OS only | `possible` measurement gap | `ios-vs-android-split-app-ads` |

## Output format

Use labels and tags from `../app-ads-shared/references/output-standard.md`.

```markdown
## Install to paid by campaign: [app], [dates], trial [days], as of [date]
Paid event: [name] | Source: [MMP]
Command run: [exact command]

### Per campaign
| Campaign | Matured installs | Immature | Paying | Rate | Label |
|---|---|---|---|---|---|

### Decision table
| Finding | Evidence | Verdict | Severity | Confidence | Business impact | Next step |
|---|---|---|---|---|---|---|

### Data gaps
[missing inputs and the verdict each would firm up]
```

## Practical example

Illustrative only: numbers come from the synthetic sample `examples/data/conversion_cohorts.csv`, with a 7-day trial.

```text
campaign installs matured immature paying_users install_to_paid label
meta_app_ios_prospecting 8100 7200 900 72 1.00% weak_install_to_paid
meta_app_ios_lookalike 360 270 90 10 3.70% insufficient_volume
account 24300 21550 2750 481 2.23% -
```

Meta iOS prospecting converts 1.00% of matured installs against 2.23% for the account, an all-OS fallback under T03 because the file holds no per-OS account rate, a ratio of 0.45, at or under the T03 line. Lookalike shows 3.70%, yet it has 270 matured installs, under the T02 floor, so it returns `needs_data`. Recommendation: send Meta iOS prospecting to `ad-to-store-promise-match-app-ads`, and keep the lookalike unranked.

## Common failure modes

- Counting installs from the last two weeks as non-payers.
- Ranking a campaign that has too few matured installs.
- Comparing an iOS campaign with an Android campaign without a note.
- Pooling retargeting with prospecting.
- Reading a high rate on a tiny campaign as proof.

## Route to next

Cost: `cost-per-paying-user-app-ads`. Retention: `day-7-retention-by-campaign-app-ads`. Promise mismatch: `ad-to-store-promise-match-app-ads`. Onboarding: `onboarding-drop-off-finder-app-ads`. Paywall: `paywall-offer-review-app-ads`.

## Guardrails

- Never change a live account, budget, bid, tag, page, price, or form.
- Never invent numbers. Missing data becomes `needs_data`.
- End in an approval-ready recommendation for a named human decision.
- Never count an immature install as a failure.
- Never present an `insufficient_volume` line as a finding.
- Never request or echo names, emails, or phone numbers. Ask for them removed before per-customer rows are pasted.
- If the product is not a mobile app (web-only SaaS, ecommerce, or lead-gen), say so and stop.
