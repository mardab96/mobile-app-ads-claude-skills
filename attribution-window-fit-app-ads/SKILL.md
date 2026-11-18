---
name: attribution-window-fit-app-ads
description: Checks whether the attribution or conversion window of a mobile app campaign on Google Ads or Meta Ads is long enough for how fast users really pay, using install and first purchase dates with the window_fit.py helper and T10 and T11. Use when someone types "is our attribution window too short", "how long after install do people pay", "purchases arrive after the window", or "conversion window setting". Not for a count gap between tools; use ad-platform-vs-store-count-check-app-ads.
---

# Attribution Window Fit

## Use this skill when

A buyer sees the ad platform report fewer purchases than the MMP or the store, and suspects users pay later than the window. This skill measures how long after install users pay and says which window lengths would miss too many of them (T10). Google also gives a window length for in-app actions in campaigns that bid toward a return on ad spend (T11).

Common requests:

- "Is our attribution window too short?"
- "How long after install do people pay?"
- "Purchases arrive after the window. Which window should we read?"
- "Conversion window setting: is it a problem?"

Send these jobs to another skill:

- A count gap between tools: `ad-platform-vs-store-count-check-app-ads`.
- Payback by cohort: `cohort-roas-payback-app-ads`.
- iOS postbacks: `skadnetwork-conversion-value-check-app-ads`.
- Event accuracy: `in-app-event-audit-app-ads`.

## Required input

Work from pasted exports and screenshots. No live account access is needed. If an input is missing, stop that finding, name the missing input, return `needs_data`, and do not estimate. A count below a volume floor returns `needs_data` (T01).

### Required

- CSV with columns `install_date`, `paid_date`. One row per paying user, with no user ID, name, or device ID.
- Export date (`--as-of`).
- Window settings in use: a screenshot of the Google Ads conversion action settings and the Meta attribution setting.
- Windows to test (`--window-days`, repeatable).

### Optional

- Operating system, if you want iOS and Android read apart. Export them as two files.

Export route:

1. In the MMP, export purchase events with the install date and the purchase date.
2. Remove user IDs. Keep the two dates only.
3. Export at least four months of history, because shares come from older installs only.
4. No MMP: export RevenueCat customers with the first-seen date as a stand-in for the install date, and the first paid date. A first-seen date can run a little after the real install. See the no paid MMP route in `getting-your-data.md`.

See `../app-ads-shared/references/getting-your-data.md`.

## Analysis workflow

Read `../app-ads-shared/references/thresholds.md` before step 1.

1. State the export date, the paid event, and the current window settings. Missing settings are `needs_data` for the recommendation.
2. Run the helper with the windows you want tested:
   `python3 "<skill-dir>/../app-ads-shared/scripts/window_fit.py" "<absolute path to your paid dates CSV>" --as-of <export date> --window-days <days> --window-days <days> --window-days <days>`
3. Read the `censoring` line. Only installs old enough for the full window are used (T10). Only payers are listed, so recent installs look faster than they are. Days are counted from the install by the helper, but a platform window starts at the click or the view. You therefore need a window a little longer than the printed number.
4. Read the share of users who pay on install day, the median days, and the 80th percentile.
5. Read each window's verdict. `window_too_short` means more than the T10 share of payers arrive after it.
6. Check the Google in-app window against T11. A window above the T11 advice is a finding for ROAS bidding, but T11 is unverified platform guidance, so read the window in your own account first and keep the verdict at `possible`.
7. For Meta, name which window the ad set reports and which you read. Do not compare a 1-day number with a 7-day number.
8. Fill the decision table with the shortest window that fits, and what it means for the counts you compared.

## Decision rules

Thresholds live in `../app-ads-shared/references/thresholds.md`.

Script contract: input is the CSV, `--as-of`, optional `--window-days` (repeatable), `--cohort-cutoff-days`, and `--us-dates`. Output columns are `paying_users`, `used`, `paid_day0_share`, `median_days`, `p80_days`, then a table of `window_days`, `later_than_window`, `verdict`, and a `window_rule` line.

| Label | Meaning | Verdict | Next step |
|---|---|---|---|
| `window_fits` | Late share at or under the T10 share | `confirmed` as arithmetic | Read counts inside this window |
| `window_too_short` | Late share above the T10 share | `likely` the ad platform misses payers | Read the longer window, and use MMP data for decisions |
| `insufficient_volume` | Fewer than T01 payers after the cutoff | `needs_data` | Export more history |

| Pattern | Verdict | Next step |
|---|---|---|
| Platform count below MMP, window too short | `likely` explains the gap | `ad-platform-vs-store-count-check-app-ads` for the rest |
| Median days large, trial users | `possible` the trial delays payment, and the window sits on the line when it equals the trial length (see Trial apps below) | `install-to-paid-by-campaign-app-ads` with the trial length, and `bid-event-picker-app-ads` for the trial start event |
| Google window above T11 | `possible`, because T11 is unverified platform guidance | Read the window in the current Google Ads UI, then propose a change for approval |

## Output format

Use labels and tags from `../app-ads-shared/references/output-standard.md`.

```markdown
## Attribution window fit: [app], as of [date], paid event [name]
Current windows: Google [setting], Meta [setting]
Command run: [exact command]

### Timing
| Payers used | Day 0 share | Median days | 80th percentile |
|---|---|---|---|

### Windows
| Window days | Paid later than the window | Verdict |
|---|---|---|

### Decision table
| Finding | Evidence | Verdict | Severity | Confidence | Business impact | Next step |
|---|---|---|---|---|---|---|

### Data gaps
[missing inputs and the verdict each would firm up]
```

## Practical example

Illustrative only: numbers come from the synthetic sample `examples/data/window_users.csv`, 40 paying users. This sample app has no free trial; with a 7-day trial expect a median near day 7 to 8.

```text
paying_users used paid_day0_share median_days p80_days
40 40 35.0% 3 12
window_days later_than_window verdict
1 57.5% window_too_short
7 30.0% window_too_short
30 5.0% window_fits
```

35.0% of payers pay on install day, the median is 3 days, and the 80th percentile is 12 days. A 1-day window misses 57.5% of payers and a 7-day window misses 30.0%, both above T10. A 30-day window misses 5.0% and fits. Recommendation: read the 30-day number from the MMP or the store for decisions, because an ad platform may not offer a window that long, and keep the 1-day number only for in-platform bidding signals.

Trial apps. First payment lands on or after the trial end, so compare each window with the trial length plus billing lag (T02), not with install day. With a 7 day trial, the first payment arrives on day 7 or later, which puts a 7 day click window right on the line: the 7 day row in the sample above still misses 30.0% of payers, and a trial app starts later than that. A platform that optimizes on the paid event under-credits trial payers, so its paid counts read low and its bidding learns from too few payers. Read the trial start as the signal the platform can see in time, pick it with `bid-event-picker-app-ads`, and judge payment from RevenueCat or the MMP at the longer window. Tag this `possible`, because your own window setting and the platform's rules are not checked here. Feed the helper the trial length as a window to test, for example 7 and 14.

## Common failure modes

- Judging windows from installs that are too young.
- Comparing a 1-day platform number with a 7-day one.
- Treating the window as the cause of every count gap.
- Exporting user IDs with the dates.
- Testing one window and calling the rest fine.

## Route to next

Count gap: `ad-platform-vs-store-count-check-app-ads`. Payback: `cohort-roas-payback-app-ads`. iOS: `skadnetwork-conversion-value-check-app-ads`.

## Guardrails

- Never change a live account, budget, bid, tag, page, price, or form.
- Never invent numbers. Missing data becomes `needs_data`.
- End in an approval-ready recommendation for a named human decision.
- Never state a platform's default window from memory.
- Never use installs younger than the cutoff to judge a window.
- Never request or echo names, emails, or phone numbers. Ask for them removed before per-customer rows are pasted.
- If the product is not a mobile app (web-only SaaS, ecommerce, or lead-gen), say so and stop.
