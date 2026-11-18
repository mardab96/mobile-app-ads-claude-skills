---
name: day-7-retention-by-campaign-app-ads
description: Compares Day 7 retention across Google Ads and Meta Ads campaigns for a mobile app, using matured install cohorts only, with the retention.py helper and the T04 and T05 rules. Use when someone types "day 7 retention by campaign", "which campaign retains users", "D7 retention by source", or "retention differs by campaign". Not for the share of installs that pay; use install-to-paid-by-campaign-app-ads.
---

# Day 7 Retention By Campaign

## Use this skill when

A buyer suspects some campaigns bring users who leave in the first week. This skill counts a cohort only when day 7 is fully in the data (T04), compares each campaign with the account figure, and flags a weak campaign under T05. It compares within one operating system first, because iOS and Android users can retain differently.

Common requests:

- "Day 7 retention by campaign."
- "Which campaign retains users best?"
- "D7 retention by source."
- "Retention differs by campaign. Which ones should I question?"

Send these jobs to another skill:

- Installs that turn into paid: `install-to-paid-by-campaign-app-ads`.
- Where new users leave inside the app: `onboarding-drop-off-finder-app-ads`.
- A budget decision: `scale-or-hold-decision-app-ads`.
- Counts that do not match across tools: `ad-platform-vs-store-count-check-app-ads`.

## Required input

Work from pasted exports and screenshots. No live account access is needed. If an input is missing, stop that finding, name the missing input, return `needs_data`, and do not estimate. A count below a volume floor returns `needs_data` (T01).

### Required

- CSV with columns `campaign`, `install_date`, `installs`, `d7_retained`. One row per campaign and install date. For a weekly cohort, put the last install day of the week in `install_date`, so the whole cohort has matured; daily rows avoid the problem. `d7_retained` is the number of users from that cohort who were active on day 7.
- Export date (`--as-of`).
- MMP or Firebase definition of an active user on day 7.

### Optional

- Operating system per campaign name, so iOS and Android are read apart.
- Pools (`--pool`) and a window (`--window-days`) for small accounts.

Export route:

1. In the MMP or Firebase, open the retention report by campaign and install date.
2. Choose the day 7 column and export the user counts, not percentages.
3. Save as CSV with the template header.
4. No MMP: for Google Android campaigns, the likely route to check is a GA4 cohort exploration by first user campaign, with the retention metric, where GA4 carries the campaign. A Firebase retention report split by campaign: menu path not verified, so ask for a plain table of users by install date and day 7 activity if you cannot find it. For Meta, read account level only: day 7 retained users by install date, with no campaign split. Tag every number `possible` at most.
5. Interim weekly Meta signal, no MMP: compare Meta's account total of start-trial (or purchase) events with RevenueCat trial starts for the same dates (T06). If they agree within T06, rank Meta ad sets on Meta-reported start-trial or purchase events, tagged `hypothesis`. Allowed use: creative or ad-set refresh decisions only, never a budget cut or raise. If T06 fails, no ranking.

See `../app-ads-shared/references/getting-your-data.md`.

## Analysis workflow

Read `../app-ads-shared/references/thresholds.md` before step 1.

1. State the export date and the active-user definition. A definition that differs between campaigns is `needs_data`.
2. Run the helper:
   `python3 "<skill-dir>/../app-ads-shared/scripts/retention.py" "<absolute path to your retention CSV>" --as-of <export date>`
3. Check the `maturity_rule` line. A cohort younger than the T04 age is reported as immature and not counted.
4. Read each campaign's Day 7 retention and label. A campaign under the T04 install floor is `insufficient_volume` and returns `needs_data`.
5. Flag a campaign as weak when its retention is at or under the T05 ratio of the account figure. Account figure: the `account` line covers every row in the file, so it is an all-OS rate. Write "all-OS fallback" beside it when no per-OS account rate is given. For a per-OS account rate, run the helper once on a file that holds one OS only.
6. Compare campaigns of the same operating system first. A weak iOS campaign beside a strong Android campaign is an operating system question.
7. For a small account, rerun with `--window-days 90` and pools of the same platform, OS, and intent (T18).
8. Fill the decision table and route the weak campaign.

## Decision rules

Thresholds live in `../app-ads-shared/references/thresholds.md`.

Script contract: input is the CSV, `--as-of`, optional `--pool`, `--window-days`, and `--us-dates`. Output columns are `campaign`, `installs`, `matured`, `immature`, `d7_retained`, `d7_retention`, `label`, with an `account` line and a `maturity_rule` line.

| Label | Meaning | Verdict | Next step |
|---|---|---|---|
| `ok` | Meets T04, not weak under T05 | `confirmed` as arithmetic when you state the row is `full`; `possible` when you state it is `modelled`, `unknown`, `account_` or `all_paid` | Compare with install-to-paid |
| `weak_d7_retention` | Meets T04 and at or under the T05 ratio | `likely` that the campaign brings users who do not stay | Check the ad promise and the first session |
| `insufficient_volume` | Below the T04 install floor | `needs_data` | Widen the window or pool under T18 |
| `pooled` | Pooled under T18 | `confirmed` as arithmetic when you state the row is `full`; `possible` when you state it is `modelled`, `unknown`, `account_` or `all_paid` | Report as one line |

Every iOS row is `possible` at most unless you state it is `full`. This helper does not read `os` or `measurement`, so you label each row in your answer.

| Pattern | Verdict | Next step |
|---|---|---|
| Weak retention, high install-to-paid | `possible` that users pay early and leave | `paywall-offer-review-app-ads` |
| Weak retention and weak install-to-paid | `likely` low-intent traffic | `ad-to-store-promise-match-app-ads` |
| Weak retention on one creative angle | `possible` | `meta-creative-fatigue-check-app-ads` for the Meta ads in that campaign |

## Output format

Use labels and tags from `../app-ads-shared/references/output-standard.md`.

```markdown
## Day 7 retention by campaign: [app], [dates], as of [date]
Active-user definition: [text] | Source: [MMP or Firebase]
Command run: [exact command]

### Per campaign
| Campaign | Matured installs | Immature | Retained | D7 retention | Label |
|---|---|---|---|---|---|

### Decision table
| Finding | Evidence | Verdict | Severity | Confidence | Business impact | Next step |
|---|---|---|---|---|---|---|

### Data gaps
[missing inputs and the verdict each would firm up]
```

## Practical example

Illustrative only: numbers come from the synthetic sample `examples/data/retention_cohorts.csv`.

```text
campaign installs matured immature d7_retained d7_retention label
google_app_ios_prospecting 3600 3200 400 709 22.2% ok
meta_app_ios_prospecting 8100 7200 900 647 9.0% weak_d7_retention
meta_app_ios_lookalike 360 270 90 54 20.0% insufficient_volume
account 23760 21070 2690 2811 13.3% -
```

Meta iOS prospecting keeps 9.0% of users to day 7. Google iOS prospecting keeps 22.2%, in the same operating system. Account retention is 13.3%, an all-OS fallback under T05 because the file holds no per-OS account rate, so Meta iOS sits at a ratio of 0.67, under the T05 line. Lookalike shows 20.0% on 270 matured installs, under the T04 floor, so it returns `needs_data`. Recommendation: route Meta iOS prospecting to `ad-to-store-promise-match-app-ads`.

## Common failure modes

- Counting a cohort whose day 7 is still open.
- Comparing iOS with Android and calling it a campaign effect.
- Using percentages from the MMP without the user counts behind them.
- Ranking a campaign with too few matured installs.
- Reading Day 7 retention as revenue.

## Route to next

Install-to-paid: `install-to-paid-by-campaign-app-ads`. Onboarding: `onboarding-drop-off-finder-app-ads`. Promise mismatch: `ad-to-store-promise-match-app-ads`. Paywall: `paywall-offer-review-app-ads`.

## Guardrails

- Never change a live account, budget, bid, tag, page, price, or form.
- Never invent numbers. Missing data becomes `needs_data`.
- End in an approval-ready recommendation for a named human decision.
- Never count an immature cohort.
- Never present an `insufficient_volume` line as a finding.
- Never request or echo names, emails, or phone numbers. Ask for them removed before per-customer rows are pasted.
- If the product is not a mobile app (web-only SaaS, ecommerce, or lead-gen), say so and stop.
