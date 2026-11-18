---
name: ad-platform-vs-store-count-check-app-ads
description: Compares install and paying-user counts from Google Ads and Meta Ads, the MMP or Firebase, and App Store Connect or Google Play Console for a mobile app, with the count_check.py helper and the T06 and T07 bands, and says which gap is a measurement question. Use when someone types "why do installs not match", "AppsFlyer says one number and Meta says another", "ad platform vs store installs", or "numbers do not match between Google Ads and the store". Not for a single event count against the backend; use in-app-event-audit-app-ads.
---

# Ad Platform vs Store Count Check

## Use this skill when

An ad platform, the MMP or Firebase, and the app store each report a different number of installs or paying users. This skill puts them side by side for the same dates and labels each gap against a band (T06 for platform against MMP, T07 for MMP against store). A gap outside the band is a measurement question to settle before any bid change.

Common requests:

- "Why do installs not match?"
- "AppsFlyer says one number and Meta says another."
- "Ad platform vs store installs for October."
- "Numbers do not match between Google Ads and the store."

Send these jobs to another skill:

- One in-app event against the backend: `in-app-event-audit-app-ads`.
- iOS postbacks and conversion values: `skadnetwork-conversion-value-check-app-ads`.
- Attribution window settings: `attribution-window-fit-app-ads`.
- Cost per paying user: `cost-per-paying-user-app-ads`.

## Required input

Work from pasted exports and screenshots. No live account access is needed. If an input is missing, stop that finding, name the missing input, return `needs_data`, and do not estimate. A count below a volume floor returns `needs_data` (T01).

### Required

- CSV with columns `source` and `mmp_count`. One row per source and operating system, such as `google_ads_android` or `meta_ads_ios`.
- Optional columns `platform_reported` and `store_count`. Leave `platform_reported` blank on a total row. Leave `store_count` blank when the store cannot separate the source.
- Same date range and time zone for every count. State whether counts are installs or new paying users, never a mix.

### Optional

- Attribution window settings of each source.
- A note on whether iOS counts are modelled or SKAdNetwork only.
- No MMP: put the Firebase `first_open` count in the `mmp_count` column, and store first-time downloads in `store_count`.

Export route:

1. Export installs by campaign from Google Ads and Meta Ads Manager.
2. Export installs by source and operating system from the MMP or Firebase.
3. From App Store Connect and Google Play Console, export total installs by platform for the same dates.

See `../app-ads-shared/references/getting-your-data.md`.

## Analysis workflow

Read `../app-ads-shared/references/thresholds.md` before step 1.

1. Match the date range and the time zone across all exports. A mismatch is `needs_data`.
2. Match the definition: installs against installs, or paying users against paying users.
3. Run the helper:
   `python3 "<skill-dir>/../app-ads-shared/scripts/count_check.py" "<absolute path to your counts CSV>"`
4. Read `platform_to_mmp` against the T06 band. A source outside it is `platform_over` or `platform_under`.
5. Read `mmp_to_store` against the T07 band on total rows only. Store totals include organic installs, so never compare one campaign with the store.
6. A row whose smaller count is under the T01 floor is `insufficient_volume` and returns `needs_data`.
7. For each gap outside a band, list the usual causes to check first: time zone, attribution window, view-through counting, modelled iOS numbers, reinstalls, and duplicate event sends.
8. Fill the decision table and route each gap.

## Decision rules

Thresholds live in `../app-ads-shared/references/thresholds.md`.

Script contract: input is the CSV path. Required columns are `source` and `mmp_count`. Output columns are `source`, `platform_reported`, `mmp_count`, `store_count`, `platform_to_mmp`, `mmp_to_store`, `T06_label`, `T07_label`, and a `band_rule` line.

| Label | Meaning | Verdict | Next step |
|---|---|---|---|
| `within_band` | Ratio inside the T06 or T07 band | `confirmed` as arithmetic | No measurement action |
| `platform_over` | Platform count above the T06 band | `likely` over-counting: view-through credit, a wider counting window, or modelled iOS installs | Compare the platform's counting definition with the MMP's, then `skadnetwork-conversion-value-check-app-ads` for iOS. Use `attribution-window-fit-app-ads` only for the reverse problem, purchases that arrive after the window |
| `platform_under` | Platform count below the T06 band | `possible` lost events or modelled gaps | `skadnetwork-conversion-value-check-app-ads` for iOS |
| `mmp_over` | MMP total above the T07 band | `possible` duplicate installs or a store filter | Check reinstalls and date alignment |
| `mmp_under` | MMP total below the T07 band | `possible` missing SDK installs | Check SDK coverage by version |
| `no_platform_count`, `no_store_count` | Count not supplied for that comparison | `needs_data` | Supply the count if the comparison matters |
| `insufficient_volume` | Smaller count under T01 | `needs_data` | Widen the dates |

## Output format

Use labels and tags from `../app-ads-shared/references/output-standard.md`.

```markdown
## Count check: [app], [dates], [time zone], counting [installs or paying users]
Command run: [exact command]

### Per source
| Source | Platform | MMP | Store | Platform to MMP | MMP to store | Labels |
|---|---|---|---|---|---|---|

### Decision table
| Finding | Evidence | Verdict | Severity | Confidence | Business impact | Next step |
|---|---|---|---|---|---|---|

### Data gaps
[missing inputs and the verdict each would firm up]
```

## Practical example

Illustrative only: numbers come from the synthetic sample `examples/data/platform_counts.csv`.

```text
source platform_reported mmp_count store_count platform_to_mmp mmp_to_store T06_label T07_label
google_ads_android 6900 6400 n/a 1.08 n/a within_band no_store_count
meta_ads_ios 5200 3000 n/a 1.73 n/a platform_over no_store_count
all_android_installs n/a 15900 17100 n/a 0.93 no_platform_count within_band
all_ios_installs n/a 11200 8600 n/a 1.30 no_platform_count mmp_over
```

Meta iOS reports 5200 installs against 3000 in the MMP, a ratio of 1.73, above the T06 band. Google Android sits inside the band at 1.08. Total iOS installs in the MMP are 11200 against 8600 in the store, a ratio of 1.30, above the T07 band. Both iOS gaps point the same way, so check view-through counting, modelled iOS installs, and reinstalls before any bid change. Recommendation: compare Meta's counting definition with the MMP's, and route Meta iOS to `skadnetwork-conversion-value-check-app-ads`.

## Common failure modes

- Comparing installs from one tool with paying users from another.
- Comparing one campaign with a store total that includes organic installs.
- Ignoring time zone differences between exports.
- Calling tracking broken from a gap alone.
- Using the ad platform count to compute cost per paying user.

## Route to next

Event counts: `in-app-event-audit-app-ads`. Attribution windows: `attribution-window-fit-app-ads`. iOS measurement: `skadnetwork-conversion-value-check-app-ads`. Cost: `cost-per-paying-user-app-ads`.

## Guardrails

- Never change a live account, budget, bid, tag, page, price, or form.
- Never invent numbers. Missing data becomes `needs_data`.
- End in an approval-ready recommendation for a named human decision.
- Never call a gap an error before dates, time zone, and definitions match.
- Never use a platform-reported count as a paying user.
- Never request or echo names, emails, or phone numbers. Ask for them removed before per-customer rows are pasted.
- If the product is not a mobile app (web-only SaaS, ecommerce, or lead-gen), say so and stop.
