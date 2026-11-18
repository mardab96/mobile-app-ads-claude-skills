# Copy-paste prompts

One prompt for each of the 20 skills. Run them in Claude Code after the documented install. Replace the bracketed parts, and attach the files or give an absolute path, such as `~/.claude/skills/app-ads-shared/examples/data/cpu_campaigns.csv`.

Helpers run from the skill's own folder. Each `SKILL.md` gives the command in this form, where `<skill-dir>` is the folder that holds that `SKILL.md`:

```text
python3 "<skill-dir>/../app-ads-shared/scripts/cpu.py" "<absolute path to your CSV>"
```

Quote every path, so folders with spaces still work. Remove names, emails, phone numbers, and device IDs from every file before you attach it. If a prompt says "run the helper", the skill supplies the exact command. Money columns may carry commas and a currency symbol, fractions may be percents, date columns may carry a time, and files separated by semicolons are read as they are. Money written with a decimal comma ("1.200,50") needs the `--decimal-comma` flag, and a semicolon file with such a cell turns it on by itself.

Blank CSV templates for the helpers that read a file are in `app-ads-shared/templates/`. Find the weekly routine in the last section, "Monday routine".

## Cost Per Paying User

```text
Use Cost Per Paying User for mobile app ads.
Attached: CSV with campaign, spend, installs, new_paying_users for [dates], currency [USD]. Paying users are counted by install cohort from the MMP. Organic purchasers sit in a row named organic. iOS rows carry os and measurement. Account total from [RevenueCat or store], for the count check: [number].
Trial length: [days]. Export date: [YYYY-MM-DD]. Last spend day in the window: [YYYY-MM-DD]. Payers counted by day [30, 90, 180, 365, or not by a fixed day].
Unknown-campaign paying users: [count or none].
Run the helper with --trial-days, --as-of, and --window-end, and add --payer-day when payers are counted by a fixed day. Return cost per paying user per campaign and for the account, the T01 labels, the unattributed share against T17 (organic left out), the blended line when unattributed or organic payers exist, and what to check next in the MMP. If a campaign is below the volume floor, use a 90-day window and pool same-platform, same-OS, same-intent campaigns (small account mode), name each pool member with an ios or android word or an os column, and say what is pooled. No paid MMP: send account rows from RevenueCat by OS, and treat every figure as possible.
```

## Install To Paid By Campaign

```text
Use Install To Paid By Campaign for mobile app ads.
Attached: CSV with campaign, install_date, installs, paying_users, one row per campaign and install date. A weekly cohort carries its last install day.
Trial length: [days]. Export date: [YYYY-MM-DD]. Billing lag: [days or default].
Run the helper with --trial-days and --as-of, plus --payer-day when payers are counted by a fixed day.
Return the install-to-paid rate on matured installs per campaign, the immature count, weak campaigns under T03, and the checks to run before any change.
```

## Day 7 Retention By Campaign

```text
Use Day 7 Retention By Campaign for mobile app ads.
Attached: CSV with campaign, install_date, installs, d7_retained from [MMP or Firebase]. A weekly cohort carries its last install day. Active-user definition: [text].
Export date: [YYYY-MM-DD].
Run the helper with --as-of.
Return Day 7 retention on matured cohorts per campaign, weak campaigns under T05 compared within one operating system first, and the skill to route to.
```

## Cohort ROAS Payback

```text
Use Cohort ROAS Payback for mobile app ads.
Attached: CSV with campaign, cohort_end, spend, paying_users, paying_users_d30, paying_users_d90, paying_users_d180, paying_users_d365 (only if you have it), os, measurement (full, modelled, skan_only, or unknown), and revenue_d7, revenue_d30, revenue_d90, revenue_d180, revenue_d365 (or iap_revenue_dN and ad_revenue_dN when you have ad revenue). Blank cells are horizons that have not matured. cohort_end is the last install day of each cohort.
Export date: [YYYY-MM-DD]. Net share after store fees on in-app purchases only: [fraction, and where it comes from]. Target ROAS: [number, or use the default]. Payback day: [30, 90, 180, or 365, or use the default]. Payers in my cost file are counted by day: [30, 90, 180, or 365].
Run the helper with --as-of and --net-share, add --target-roas and --payback-day when I gave them, and set --cpu-horizon to the day my cost file counts payers by (never later than the payback day).
Return ROAS by horizon per cohort, the T09 label, the affordable cost per paying user on the same horizon as the revenue, the early read with its hypothesis tag, the date each open horizon matures, and the campaigns that need a hold. Give a skan_only cohort no payback label. If I sell both annual and monthly plans, say how plan mix could move the day 90 read. If a row is an account total, say it includes organic revenue and subtract my organic baseline: [baseline cohort revenue at day 7, 30, 90, 180 per install week, or none; if none, account payback stays possible and a platform pause is the paid-only answer for keep or cut].
```

## Ad Platform vs Store Count Check

```text
Use Ad Platform vs Store Count Check for mobile app ads.
Attached: CSV with source, platform_reported, mmp_count, store_count for the same dates, time zone [tz]. Counting: [installs or paying users].
Attribution windows: [settings].
Run the helper.
Return each row's label, the likeliest reasons in order, and what data would confirm them. Say which iOS counts are modelled.
```

## Scale Or Hold Decision

```text
Use Scale Or Hold Decision for [campaign].
Attached: two campaign CSVs from equal periods around the last budget change, and outputs from Cost Per Paying User, Install To Paid By Campaign, Day 7 Retention By Campaign, and Cohort ROAS Payback.
Affordable cost per paying user for each campaign: [amount, and its source, ideally from Cohort ROAS Payback run with --cpu-horizon set to the day my cost file counts payers by]. Proposed step: [percent]. Last budget change: [date]. Cash to wait for slow payback: [yes or no]. Trial length: [days]. Export date: [YYYY-MM-DD]. Last spend day of the current period: [YYYY-MM-DD]. Payers counted by day: [30, 90, 180, or 365].
Run the helper with --compare, one --affordable-cost per campaign (campaign=amount), and --trial-days, --as-of, --window-end, and --payer-day (required for --compare). Both periods must pass the maturity rule.
Return the gate table, every failed gate, the verdict in the order needs_data, cut, hold, scale (cut and scale are actions that carry approval_needed), and an approval-ready step or a hold with its prerequisite. A gain under 1 times the square root of both periods' paying users reads within_noise and needs_data. From 1 to 2 times that square root it reads weak_gain, possible at most. Before you read a step, say whether one T15 step can clear the floor at my volume. If it cannot, name the T26 route I can use: 28 day periods, two consecutive steps read together, or a pause. A pause read supports keep or cut only, and a scale step comes only from two consecutive steps. If I have no MMP, use the platform-level test: all_paid rows with --stepped-spend and my account rows, capped at possible, with no campaign named.
```

## Weekly App Ads Readout

```text
Use Weekly App Ads Readout.
Week or matured window: [dates]. Comparison: the previous matured window of equal length, [dates]. Time zone: [tz]. Goal: [cost per paying user or payback target]. Trial length: [days]. Export date: [YYYY-MM-DD]. Last spend day: [YYYY-MM-DD].
Attached: Google Ads and Meta Ads exports, MMP export of new paying users by campaign counted by install cohort (RevenueCat or store totals only for the account line), cohort revenue by campaign for the Payback block, the change log, tracking notes.
Run cpu.py with --trial-days, --as-of, and --window-end (and --payer-day when payers are counted by a fixed day), and roas_horizon.py with --as-of and --net-share (and --cpu-horizon on the same day). Write a readout for the owner or the client: what changed, numbers you can trust, numbers you cannot trust yet, a Payback block, and at most three decisions with owners. Switch to small account mode (T18) for any campaign under the T01 floor.
```

## In-App Event Audit

```text
Use In-App Event Audit.
Attached: CSV with event, sdk_count, backend_count for [dates], time zone [tz], the event list from [Firebase or MMP] in funnel order.
Run the helper with --events.
Return each event's ratio against T08, whether it over- or under-counts, the firing path to trace first, and which events campaigns bid toward.
```

## Bid Event Picker

```text
Use Bid Event Picker.
Attached: CSV with event, funnel_order, events_30d, users_30d, paying_users_30d for 30 days.
Platform: [google or meta]. Campaigns or ad sets sharing the volume: [number]. Spend over the 30 days: [amount]. Affordable cost per paying user: [amount]. Planned daily budget: [amount]. Counts are non-organic users the MMP credits to this platform.
Run the helper. If the file has an event time from install, also run Attribution Window Fit and drop any event whose 80th percentile time from install is longer than the platform window (T10). No paid MMP: counts come from GA4 or Firebase and are possible at most.
Return the event to bid toward under T12 or T13, the first target range within T15, and the budget check under T29 for Google (the daily budget is divided by the number of campaigns). Say if a value-bidding step is worth testing later, tagged hypothesis, starting from the required day 7 ROAS in the payback early read.
```

## Meta App Events Check

```text
Use Meta App Events Check.
Attached: CSV with event, sdk_count (the Events Manager count), backend_count for [dates], time zone [tz]; Events Manager screenshots (overview, event list, diagnostics).
SDK and Conversions API both connected: [yes or no]. Shared event ID: [yes, no, or unknown].
Run the helper with --events.
Return duplicate or missing events against T08, the bid event per ad set against T13, and what to test first.
```

## SKAdNetwork Conversion Value Check

```text
Use SKAdNetwork Conversion Value Check.
Attached: CSV with campaign, window, conversion_value, postbacks for [dates], null rows included. Our schema: [which values mean signup, trial, purchase].
Run the helper with --purchase-from set to the lowest purchase value.
Return null and thin-schema labels per campaign under T20 and T21, what each campaign can and cannot show, and an approval-ready schema change.
```

## iOS vs Android Split

```text
Use iOS vs Android Split.
Attached: CSV with campaign, spend, installs, new_paying_users, os, and measurement (full, modelled, or unknown) for [dates]. A blank measurement on an iOS row is read as unknown. A paying-user count that is the MMP's estimate is modelled.
Run the helper and read its operating system table.
Return cost per paying user and spend and paying-user shares per side under T25, the unattributed users left out, and the iOS gap tagged as a hypothesis with no range. Say if the two sides carry a different mix of prospecting and retargeting. If iOS is modelled or unknown, mark the budget shift needs_data and say to read payback per side and the iOS store total (T07) first. Or, with RevenueCat iOS paying users by install week and iOS spend, read one step under T26 and cap it at possible. Otherwise give one budget shift within T15 for approval.
```

## Attribution Window Fit

```text
Use Attribution Window Fit.
Attached: CSV with install_date and paid_date for paying users, no user IDs; screenshots of the Google Ads conversion window and the Meta attribution setting. Export date: [YYYY-MM-DD].
Windows to test: [days, for example 1, 7, 30].
Run the helper with --as-of and one --window-days per window.
Return days from install to payment, the share paying later than each window under T10, the Google window against T11, and the window to read for decisions.
```

## Deep Link Check

```text
Use Deep Link Check.
Attached: my test log with one row per case (iOS installed, iOS not installed, Android installed, Android not installed): link, first screen, screen after open, intended screen, campaign ID seen. App version: [version].
Return each case as lands or fails under T27, the likeliest cause, and the owner for each fix. If a case is missing, say so.
```

## Store Listing Review

```text
Use Store Listing Review.
Attached: listing text for iOS and Google Play (name, subtitle or short description, first description lines, screenshot captions in order).
Audience: [who]. Paid offer: [one line].
Return the checklist with quotes, findings as hypotheses, and suggested rewrites for approval.
```

## Ad to Store Promise Match

```text
Use Ad to Store Promise Match.
Attached: ad text for [campaign] (headline, description, offer) and the listing text for [iOS or Google Play] with screenshot captions in order.
Optional: install-to-paid and Day 7 retention by campaign.
Return each promise labelled match, weak_match, or missing under T28, ranked by the weakest campaign, and an approval-ready change, including a custom store page where it fits.
```

## Onboarding Drop-Off Finder

```text
Use Onboarding Drop-Off Finder.
Attached: CSV with stage, previous, current (unique users per stage) for [previous dates] and [current dates], equal lengths; release log.
Run the helper.
Return the step with the largest material fall under T16, the runner-up, the release or campaign change to check first, and the skill to route to.
```

## Paywall Offer Review

```text
Use Paywall Offer Review.
Attached: screenshots and text of each paywall variant on [iOS and Android]. Ad offer: [one line]. Trial: [length or none].
Optional: install-to-paid by campaign.
Return the checklist with quotes, ad-to-paywall mismatches, and suggested changes for approval. Do not promise a lift.
```

## Google App Asset Review

```text
Use Google App Asset Review.
Attached: asset report export for [campaign] with asset type, text or file name, rating, impressions, and date added. Export date: [YYYY-MM-DD]. Campaign goal: [installs, in-app actions, or return on ad spend].
Return coverage against T22 and T23, which assets have earned a judgment under T24, the weak ones, and additions or replacements for approval.
```

## Meta Creative Fatigue Check

```text
Use Meta Creative Fatigue Check.
Attached: daily CSV with date, ad, impressions, clicks, frequency for at least two full weekly windows.
Also: audience size, edits, budget changes, learning status.
Run the helper.
Return T14 labels, the frequency caveat, other explanations to rule out, a retained control ad, and an approval-ready refresh queue.
```

## Monday routine

One page, about an hour the first time on the MMP route, then about thirty minutes. Pull the exports in this order. Spend and paying users share one window, cohort revenue uses matured cohorts, time zone and currency match, and the spend window ends at least the trial length plus 7 days before the export date (T02). Then paste one prompt. No paid MMP? Use the pull list under the MMP prompt instead.

1. MMP: new paying users for one matured 30-day window, counted by install cohort, with install date, campaign, and OS. Its end date is at least the trial length plus 7 days before the export date (T02), or at least N days before it when you count payers by day N. Add the previous matured window of equal length for the change line. Organic purchasers in a row named organic. Remove names and device IDs. RevenueCat or store: account totals only, for the count check.
2. MMP or analytics: cumulative revenue by install cohort at day 7, 30, 90, and 180 by campaign, with payers by horizon and measurement per iOS row (the cohort ROAS file).
3. App Store Connect and Google Play Console: installs by day and platform for the same dated windows.
4. Google Ads: campaign table for the same dated windows (cost, installs, in-app actions).
5. Meta Ads Manager: campaign table for the same dated windows, with the attribution setting visible.
6. Each platform's change history for the week.
7. Optional, once a month: two equal periods around your last budget change, and a SKAdNetwork postback export.

Then run this one prompt:

```text
Use Weekly App Ads Readout for [app], week [dates], compared with [dates], time zone [tz], currency [USD].
Trial length: [days]. Export date: [YYYY-MM-DD]. Last spend day in the window: [YYYY-MM-DD]. Net share: [fraction, and where it comes from].
Attached: the exports above in that order, and the change log.
First run Cost Per Paying User (with --trial-days, --as-of, --window-end, and --payer-day when payers are counted by a fixed day), Cohort ROAS Payback, and Ad Platform vs Store Count Check on the attached files. Use small account mode for any campaign under the T01 floor.
Then write the readout: what changed, numbers I can trust, numbers I cannot trust yet, a Payback block with the latest matured horizon per campaign and the T30 early read, at most three decisions with owners, and data gaps.
If I want more budget this week, stop and run Scale Or Hold Decision instead, using the optional files from item 7.
```

No paid MMP? Use this variant. Do not read platform purchases as paying users.

First hour, no MMP. Four exports give you one number, the blended cost of a paying user by OS, plus one yardstick to judge it by. Under about 220 new paying users per 28 days, expect a keep-or-cut answer from a 28-day pause of one platform, not a scale-up answer. Pull these:

1. Google Ads and Meta Ads Manager: use 4 whole install weeks (28 days) and pull spend for exactly those 28 days, by OS. Add the two platforms together per OS.
2. App Store Connect and Google Play Console: first-time downloads by OS for the same days.
3. RevenueCat, first route: the "Conversion to Paying" chart. It groups customers by the date they were first seen, so it counts paying users by install cohort. Set the conversion timeframe to 30 days, split by store (platform), and export it (App Store is iOS, Play Store is Android). The chart name and option names are not verified, so check them inside RevenueCat. Fallback if you cannot find it: the customer list with first-seen date, first paid date, store, and revenue by date, names and IDs removed. Count customers first seen inside the same 28 days and first paid within 30 days of first seen, split by store. Last and weakest fallback: RevenueCat's plain new paying customers count, labelled "by payment date". It is not by install cohort. It counts payers who installed before the window and misses in-window installs that pay later, so it usually reads the cost low. Keep the line at `possible` on every route.
4. RevenueCat, the yardstick: customers first seen at least 90 days ago, with the same 30-day first-paid filter, and their revenue for their first 90 days. Use the same chart or customer list as step 3, with a first-seen window that is at least 90 days old. The menu path is not verified, so ask for a plain customer table if you cannot find it. It feeds "What a payer is worth" below. All four exports take about 60 to 75 minutes the first time, an estimate, not a timed run.

Put exports 1 to 3 in one file with the columns `campaign,os,measurement,spend,installs,new_paying_users`. Use two rows, `account_ios` and `account_android`, with `measurement` set to `full`. Export 4 stays outside this file. A sample file is `app-ads-shared/examples/data/account_cpu.csv`, and its real output is in `demo-outputs.md` under "No Paid MMP: Account Rows". Then run:

`python3 "<skill-dir>/../app-ads-shared/scripts/cpu.py" "<absolute path to your account rows CSV>" --window-days 28 --trial-days 7 --as-of <export date> --window-end <last spend day> --payer-day 30`

Set `--trial-days` to your own trial length. The last spend day is at least 30 days before the export date, because payers are counted by day 30 (T02). With the "by payment date" fallback, leave out `--payer-day 30`, and the last spend day is at least the trial length plus 7 days before the export date. Example: iOS spend 6000 with 30 paying users, and Android spend 4000 with 50 paying users, give 200.00, 80.00, and an account line of 125.00. That line is blended, so organic payers sit inside it and it reads low. It stays `possible`.

What a payer is worth. Take customers first seen in a window that is at least 90 days old, with the same filter (first paid within 30 days of first seen). Add their RevenueCat revenue for their first 90 days, multiply by your net share (store fee and refunds out, T09), and divide by the number of those customers. Then divide by the target ROAS, which is 1.00 unless you set another (T09). That is a slightly lower, safer version of the affordable cost `roas_horizon.py` prints with `--cpu-horizon 30`, because it leaves out revenue from users who first paid after day 30. It is net revenue at day 90 per payer counted by day 30, over the target ROAS. It is account-level and organic-inclusive, so it is `possible`, and an old cohort is a yardstick, not a forecast. Example with made-up numbers: 100 such customers paid 14000 in net revenue by day 90, so a payer is worth 140.00.

Read the hour in one sentence: your cost per paying user is below or above what a payer is worth. Above is the strong signal. Organic payers pull the blended line down, so if even that line is above what a payer is worth, paid costs too much. Next step: do not add budget. Run Store Listing Review, Ad to Store Promise Match, Paywall Offer Review, and Deep Link Check, which need no export, then the pause test. Below is the weaker outcome. Organic payers pull the blended line down, so a small margin below can mean nothing, and paid is not ruled out rather than shown to be affordable. Next step: run the full pull list below to get the organic baseline and the pause test before any budget change. In the example, 125.00 is below 140.00, so read it as the weaker outcome.

Full no-MMP pull list. Plan for about half a day the first time, because you build the files by hand. That is an estimate, not a timed run. Later runs take less, because the files exist. Keep each file kind apart, because `cpu.py` exits with code 2 on a mix.

1. RevenueCat: new paying users by install week, split by OS, for one matured 28 or 30 day window and the window before it. It fills `new_paying_users` on the rows `account_ios` and `account_android` (file columns `campaign,os,measurement,spend,installs,new_paying_users`, with `os` set and `measurement` set to `full`).
2. RevenueCat: cumulative revenue by install week at day 7, 30, 90, and 180, by OS, with paying users by those days. It fills the cohort file (`roas_cohorts.csv` columns), one row per OS and install week, named `account_ios` or `account_android`.
3. Google Ads and Meta Ads Manager: spend by date and OS for both windows. It fills `spend` on the account rows. Note each platform's own spend, because the pause test needs it.
4. App Store Connect and Google Play Console: installs by day and platform for the same windows. It fills `installs` on the account rows.
5. Google Android only, if GA4 or Firebase carries the campaign: paying users by first-user campaign, plus Google Ads spend per campaign. It fills its own campaign file, one row per campaign, named `google_<campaign>`. Skip it when GA4 does not carry the campaign. Meta campaigns stay `needs_data`.
6. Only for a pause test: two `all_paid` files, a before file and an after file, one row each, with total spend, total installs, and RevenueCat new paying users. Count the paying users by install (first-seen) cohort and by day 30 for a 7 day trial: first from the "Conversion to Paying" chart with a 30 day timeframe (names not verified), or from the customer list with first-seen and first-paid dates as the fallback. RevenueCat's plain new paying customers count is not by install cohort, so do not use it for the pause test. Add the stepped platform's own spend for each period, for `--stepped-spend BEFORE AFTER`.
7. Each platform's change history for both windows.

Run the routes in this order. First, the account-row cost (items 1, 3, and 4 with `cpu.py`), which answers what a paying user costs you. Alongside it, the checklist skills that need no export: Store Listing Review, Ad to Store Promise Match, Paywall Offer Review, and Deep Link Check. Onboarding Drop-Off Finder needs one Firebase funnel export. Last, the pause test (item 6), and only when the T26 pre-check says it is readable and a named human has approved it, because a pause costs that platform's paying users for the window.

```text
Use Weekly App Ads Readout for [app], matured window [dates], compared with [dates], time zone [tz], currency [USD], with no paid MMP.
Trial length: [days]. Export date: [YYYY-MM-DD]. Last spend day in the window: [YYYY-MM-DD]. Net share: [fraction, and where it comes from]. Payers counted by day: [30, 90, 180, 365, or not by a fixed day].
Inputs: RevenueCat paying users by install week and OS (rows account_ios and account_android, measurement full, billing data), Ads Manager and Google Ads spend only, and GA4 or Firebase paying users by first-user campaign for Google Android only, if the campaign is carried there. Cohort revenue by horizon in the roas_cohorts columns. Meta campaigns stay needs_data per campaign.
Run cpu.py on the account rows with --window-days, --trial-days, --as-of, and --window-end (and --payer-day), and roas_horizon.py with --as-of and --net-share (required), and --cpu-horizon when I count payers by a fixed day. Tag every no-MMP number possible.
For a budget step, first say whether one T15 step can clear the T26 floor at my volume. On an all_paid file the floor counts every paying user in the file, organic and the other platform included, so a pause is often the readable route for a keep or cut question. If one step cannot clear it, use 28 day periods, two consecutive steps read together, or a pause of one platform. A pause read supports keep or cut only. A scale step comes only from two consecutive steps, a spend increase. Then run cpu.py after.csv --window-days 28 --compare before.csv --stepped-spend [platform spend before] [platform spend after] --trial-days [days] --as-of [export date] --window-end [last spend day of the after period] --payer-day 30 on the two all_paid rows. The all_paid paying users are RevenueCat new paying users counted by install (first-seen) cohort and by day 30, taken first from the Conversion to Paying chart with a 30 day timeframe (names not verified), or from the customer list with first-seen and first-paid dates as the fallback. Read it under T26 with its noise floor, and say it is possible, not confirmed. Judge the step with the No MMP, platform level gate set in Scale Or Hold Decision, and say which of gates 2 and 3 you waived. After a pause, treat the first 7 days of the resume as learning and do not read cost from them. Account rows include organic revenue, so subtract my organic baseline: [baseline cohort revenue at day 7, 30, 90, 180 per install week, or none; if none, account payback stays possible and a platform pause is the paid-only answer for keep or cut].
```
