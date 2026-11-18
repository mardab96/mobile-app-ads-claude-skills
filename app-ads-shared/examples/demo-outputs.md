# Demo outputs

Synthetic samples only. Every block below is a real run of a helper against the files in `examples/data/`, from the pack root. Commands show the repository path. Inside an installed skill, the form is `python3 "<skill-dir>/../app-ads-shared/scripts/<name>.py" "<absolute path to your CSV>"`.

## Cost Per Paying User

```bash
python3 app-ads-shared/scripts/cpu.py app-ads-shared/examples/data/cpu_campaigns.csv --window-days 30
```

```text
campaign	spend	installs	paying_users	cost_per_install	cost_per_paying	install_to_paid	T01_label
google_app_android_prospecting	9600.00	6400	128	1.50	75.00	2.0%	ok
google_app_ios_prospecting	7200.00	2400	72	3.00	100.00	3.0%	ok
meta_app_ios_prospecting	7000.00	3000	40	2.33	175.00	1.3%	ok
meta_app_android_prospecting	4400.00	4000	44	1.10	100.00	1.1%	ok
meta_app_ios_retargeting	1800.00	450	14	4.00	128.57	3.1%	insufficient_volume
unattributed	0.00	900	40	n/a	n/a	4.4%	unattributed
account	30000.00	17150	338	1.75	88.76	2.0%	ok
maturity:	not_checked. Pass --trial-days, --as-of and --window-end to check that recent installs had time to pay (T02).
blended:	Account line counts 40 unattributed or organic paying users with no cost, so its cost per paying user is blended. Attributed only: 100.67 on 298 paying users (T17).
window_rule:	the file covers 30 days
T18:	Some campaigns are under the T01 floor and the window is under 90 days. Re-export 90 days, or pool same-platform, same-OS, same-intent campaigns with --pool.
os	spend	installs	paying_users	cost_per_install	cost_per_paying	spend_share	paying_share	measurement	T25_label
android	14000.00	10400	172	1.35	81.40	46.7%	57.7%	full	lower_cost
ios	16000.00	5850	126	2.74	126.98	53.3%	42.3%	modelled	higher_cost
os_ratio:	ios cost per paying user divided by android cost per paying user = 1.56 (T25)
os_excluded:	40 paying users in unattributed rows are not in this table (T17). By os: ios 40.
t17_os:	android 0 of 172 paying users (0.0%); ios 40 of 166 paying users (24.1%, at or above T17). Judge a campaign on the share of its own operating system (T17). Unattributed rows with no os value fall back to the account-wide T17 line, which is possible at most.
measurement:	At least one row is modelled or skan_only, so part of its paying users is estimated. Tag the gap hypothesis, not confirmed. No range is computed (T25).
T17:	unattributed paying users are at least 10% of the total, so they can change a campaign ranking. Google App campaigns and Meta app ads attribute themselves, so check the MMP network integration for each, the cost and campaign name mapping, the ATT opt-in rate, and the SKAdNetwork setup. Organic paying users are labeled organic and are not counted here.
read:	Cost per install is a diagnostic. Judge a campaign on cost per paying user, and only when T01 is met.
```

Meta iOS prospecting has the cheapest iOS install at 2.33 but pays 175.00 per paying user, the highest line. Every iOS row is `modelled`, so that figure is a hypothesis and any iOS ranking is provisional. Retargeting has 14 paying users, under the T01 floor, so its 128.57 is arithmetic only. A `t17_os` line shows where the unattributed users sit: all 40 are iOS rows, 24.1% of iOS paying users, at or above T17, and 0.0% on Android. So iOS rankings are provisional, and the Android campaigns are not blocked by them. Fix that in the MMP, not in an install link. A `blended:` line says the account figure of 88.76 includes 40 paying users with no cost. Quote 100.67 for paid traffic.

## Small account: too few paying users per campaign

Three Google Android prospecting campaigns have 8, 7, and 6 paying users. They share a platform, an operating system, and an intent, so pool them (T18) and use a 90-day file:

```bash
python3 app-ads-shared/scripts/cpu.py app-ads-shared/examples/data/small_account.csv --window-days 90 --pool google_app_android_prospecting=google_app_android_prospecting_a,google_app_android_prospecting_b,google_app_android_prospecting_c
```

```text
campaign	spend	installs	paying_users	cost_per_install	cost_per_paying	install_to_paid	T01_label
google_app_android_prospecting	2250.00	1620	21	1.39	107.14	1.3%	pooled
meta_app_android_prospecting	1200.00	900	9	1.33	133.33	1.0%	insufficient_volume
meta_app_android_retargeting	300.00	150	3	2.00	100.00	2.0%	insufficient_volume
account	3750.00	2670	33	1.40	113.64	1.2%	ok
maturity:	not_checked. Pass --trial-days, --as-of and --window-end to check that recent installs had time to pay (T02).
window_rule:	the file covers 90 days
pool:	google_app_android_prospecting = google_app_android_prospecting_a, google_app_android_prospecting_b, google_app_android_prospecting_c. A pooled line cannot be split back out (T18).
os	spend	installs	paying_users	cost_per_install	cost_per_paying	spend_share	paying_share	measurement	T25_label
android	3750.00	2670	33	1.40	113.64	100.0%	100.0%	full	not_compared
os_ratio:	n/a (T25: both systems are needed, and each must meet the T01 floor)
read:	Cost per install is a diagnostic. Judge a campaign on cost per paying user, and only when T01 is met.
```

Verdict: the pooled Google line has 21 paying users at 107.14 and may be compared. Both Meta lines stay `needs_data`. Before the pool, none of the three Google campaigns could be judged. This file has no iOS rows, so the operating system table prints no ratio.

## No Paid MMP: Account Rows

Two rows, `account_ios` and `account_android`, built from RevenueCat paying users by install cohort and OS, counted by day 30, plus platform spend by OS. The "First hour, no MMP" block in `copy-paste-prompts.md` shows how to pull them. The window is 28 days, 2026-09-19 to 2026-10-16.

```bash
python3 app-ads-shared/scripts/cpu.py app-ads-shared/examples/data/account_cpu.csv --window-days 28 --trial-days 7 --as-of 2026-11-16 --window-end 2026-10-16 --payer-day 30
```

```text
campaign	spend	installs	paying_users	cost_per_install	cost_per_paying	install_to_paid	T01_label
account_ios	6000.00	2400	30	2.50	200.00	1.2%	ok
account_android	4000.00	3600	50	1.11	80.00	1.4%	ok
account	10000.00	6000	80	1.67	125.00	1.3%	ok
maturity:	ok. Spend window ends 2026-10-16; latest allowed end is 2026-10-17 (30 days, because payers are counted by day 30, before 2026-11-16, T02). Count paying users by install cohort for the same dates.
account_rows:	An account_ row includes organic paying users, so it is not paid-only. Read it as possible at most (getting-your-data.md).
window_rule:	the file covers 28 days
os	spend	installs	paying_users	cost_per_install	cost_per_paying	spend_share	paying_share	measurement	T25_label
android	4000.00	3600	50	1.11	80.00	40.0%	62.5%	full	lower_cost
ios	6000.00	2400	30	2.50	200.00	60.0%	37.5%	full	higher_cost
os_ratio:	ios cost per paying user divided by android cost per paying user = 2.50 (T25)
read:	Cost per install is a diagnostic. Judge a campaign on cost per paying user, and only when T01 is met.
```

Blended cost is 125.00 per paying user: 200.00 on iOS and 80.00 on Android, a ratio of 2.50. Organic payers sit inside these rows, so the cost reads low and stays `possible`, as the `account_rows:` line says. Both rows are `full` because RevenueCat counts are billing totals, not attribution. The iOS and Android gap is all-in, so call it a `hypothesis` (T25). Meta per campaign stays `needs_data`. Next step: compare 125.00 with what one payer is worth, using the "What a payer is worth" paragraph in `copy-paste-prompts.md`.

## Install To Paid By Campaign

```bash
python3 app-ads-shared/scripts/conversion_rate.py app-ads-shared/examples/data/conversion_cohorts.csv --as-of 2026-11-16 --trial-days 7
```

```text
campaign	installs	matured	immature	paying_users	install_to_paid	label
google_app_android_prospecting	6300	5600	700	153	2.73%	ok
google_app_ios_prospecting	3600	3200	400	112	3.50%	ok
meta_app_ios_prospecting	8100	7200	900	72	1.00%	weak_install_to_paid
meta_app_android_prospecting	5400	4800	600	112	2.33%	ok
meta_app_ios_lookalike	360	270	90	10	3.70%	insufficient_volume
unattributed	540	480	60	22	4.58%	unattributed
account	24300	21550	2750	481	2.23%	-
maturity_rule:	cohort age >= 14 days as of 2026-11-16 (7 trial days + 7 billing lag days)
read:	Install to paid counts only matured cohorts. Immature installs are not failures yet.
```

Meta iOS prospecting converts 1.00% of matured installs, under the T03 share of the account rate. Lookalike has 270 matured installs, under the T02 floor for matured installs, so it is `insufficient_volume` and returns `needs_data`.

## Day 7 Retention By Campaign

```bash
python3 app-ads-shared/scripts/retention.py app-ads-shared/examples/data/retention_cohorts.csv --as-of 2026-11-16
```

```text
campaign	installs	matured	immature	d7_retained	d7_retention	label
google_app_android_prospecting	6300	5600	700	793	14.2%	ok
google_app_ios_prospecting	3600	3200	400	709	22.2%	ok
meta_app_ios_prospecting	8100	7200	900	647	9.0%	weak_d7_retention
meta_app_android_prospecting	5400	4800	600	608	12.7%	ok
meta_app_ios_lookalike	360	270	90	54	20.0%	insufficient_volume
account	23760	21070	2690	2811	13.3%	-
maturity_rule:	cohort age >= 8 days as of 2026-11-16 (T04)
read:	Day 7 retention counts only matured cohorts. Compare campaigns of the same operating system first, because iOS and Android users can retain differently.
```

Meta iOS prospecting keeps 9.0% at day 7, against 22.2% for Google iOS. Compare within iOS first. That campaign is also weak on install-to-paid, so the two skills agree.

## Cohort ROAS Payback

```bash
python3 app-ads-shared/scripts/roas_horizon.py app-ads-shared/examples/data/roas_cohorts.csv --as-of 2026-11-16 --net-share 0.85
```

```text
campaign	cohort_end	spend	paying_users	roas_d7	roas_d30	roas_d90	roas_d180	payback	label	affordable_cost	measurement
google_app_android_prospecting	2026-05-15	12000.00	160	0.21	0.53	0.92	1.17	d180	slow_payback	110.50	full
google_app_ios_prospecting	2026-05-15	10000.00	120	0.32	0.77	1.15	1.45	d90	paid_back	143.44	modelled
meta_app_ios_prospecting	2026-05-15	9000.00	60	skan_only	skan_only	skan_only	skan_only	n/a	skan_only	n/a	skan_only
meta_app_android_prospecting	2026-05-15	9000.00	60	0.11	0.30	0.49	0.62	not_yet	not_paid_back	122.78	full
meta_app_android_prospecting	2026-07-31	6000.00	70	0.21	0.57	0.88	immature	not_yet	behind	131.75	full
meta_app_ios_retargeting	2026-07-31	2500.00	14	0.20	0.51	0.82	immature	not_yet	insufficient_volume	n/a	modelled
google_app_android_prospecting	2026-10-25	5000.00	40	0.15	immature	immature	immature	not_yet	open	n/a	full
payback_rule:	paid_back means ROAS reached 1.00 by day 90; slow_payback by day 180 (T09). net_share=0.85, applied to in-app purchase revenue only.
affordable:	117.84 per paying user, revenue at day 90 over payers counted by day 30, from 3 matured cohorts pooled across campaigns. Use it only for a cost whose payers were counted by day 30, and use a campaign's own row for a campaign decision (T09).
measurement:	Rows labeled modelled or unknown carry estimated revenue: google_app_ios_prospecting, meta_app_ios_retargeting. Read their payback as a hypothesis, not confirmed. They stay out of the pooled affordable cost.
early_read:	hypothesis (T30). Median day 90 to day 7 revenue ratio 4.33 from 3 matured cohorts. Day 90 ROAS is projected, not observed.
campaign	cohort_end	roas_d7	required_d7	projected_roas_d90	early_label
google_app_android_prospecting	2026-10-25	0.15	0.23	0.66	behind_pace
skan_only:	revenue cells ignored, because SKAdNetwork postbacks end by day 35 and carry no revenue by day (T19): meta_app_ios_prospecting d7, meta_app_ios_prospecting d30, meta_app_ios_prospecting d90, meta_app_ios_prospecting d180. Judge payback from account totals first. An ATT consented MMP cohort is a possible read only, because it holds part of the campaign's payers.
read:	ROAS here is net revenue over spend for the cohort's install dates. A blank or immature horizon is unknown, not zero.
```

Google Android needed until day 180 and has its own affordable cost of 110.50, which divides day 90 revenue by payers counted by day 30. Google iOS paid back by day 90, but its rows are `modelled`, so read that as a hypothesis. Meta Android prospecting is at 0.62 after 180 days for the May cohort (`not_paid_back`), and its newer July cohort is `behind` at 0.88 on day 90. A cut would also need its current cost above its own affordable cost of 131.75, and the cost run prints 100.00, so this is a hold. Gate 4 in Scale Or Hold Decision owns that call, and a human approves any cut. Meta iOS cohort rows are `skan_only`: SKAdNetwork postbacks carry no revenue by day, so they get no payback verdict. Newest Google Android cohort is `behind_pace` on its early read, a hypothesis and not an observed result. In the weekly readout, `behind_pace` maps to `monitor`. An immature horizon is unknown, never zero. Defaults are a target of 1.00, day 90, and `--cpu-horizon 30`. Set your own with `--target-roas`, `--payback-day`, and `--cpu-horizon`.

## Ad Platform vs Store Count Check

```bash
python3 app-ads-shared/scripts/count_check.py app-ads-shared/examples/data/platform_counts.csv
```

```text
source	platform_reported	mmp_count	store_count	platform_to_mmp	mmp_to_store	T06_label	T07_label
google_ads_android	6900	6400	n/a	1.08	n/a	within_band	no_store_count
meta_ads_android	4300	4000	n/a	1.07	n/a	within_band	no_store_count
google_ads_ios	2900	2400	n/a	1.21	n/a	within_band	no_store_count
meta_ads_ios	5200	3000	n/a	1.73	n/a	platform_over	no_store_count
all_android_installs	n/a	15900	17100	n/a	0.93	no_platform_count	within_band
all_ios_installs	n/a	11200	8600	n/a	1.30	no_platform_count	mmp_over
band_rule:	platform_to_mmp must sit between 0.75 and 1.25 (T06); mmp_to_store between 0.75 and 1.25 (T07).
read:	A gap outside the band is a measurement question first. Check dates, time zone, attribution windows, and iOS modelling before you change a bid.
```

Meta iOS reports 5200 installs against 3000 in the MMP. That ratio is outside T06, so check the windows and iOS modelling before any bid change. MMP also reports more iOS installs than the store, outside T07.

## Scale Or Hold Decision

```bash
python3 app-ads-shared/scripts/cpu.py app-ads-shared/examples/data/cpu_campaigns.csv --window-days 30 --compare app-ads-shared/examples/data/cpu_previous.csv --affordable-cost 117.84 --affordable-cost google_app_android_prospecting=110.50 --affordable-cost meta_app_android_prospecting=131.75 --trial-days 7 --as-of 2026-11-16 --window-end 2026-10-16 --payer-day 30
```

Campaign and OS tables match the first block. Pooled affordable cost of 117.84 and the two per-campaign values come from the Cohort ROAS Payback block above, counted on payers by day 30, the same day the cost file counts them. With `--payer-day 30` the spend window must end 30 days before `--as-of`, so the maturity check passes only on that date. A compare table and a maturity line are new:

```text
maturity:	ok. Spend window ends 2026-10-16; latest allowed end is 2026-10-17 (30 days, because payers are counted by day 30, before 2026-11-16, T02). Count paying users by install cohort for the same dates.
campaign	spend_change	paying_change	incremental_cost_per_paying	T26_label
google_app_android_prospecting	+44.0%	+32	91.66	within_affordable
google_app_ios_prospecting	+20.0%	+6	n/a	within_noise
meta_app_ios_prospecting	+27.3%	+2	n/a	within_noise
meta_app_android_prospecting	+10.0%	+4	n/a	within_noise
meta_app_ios_retargeting	+5.9%	+1	n/a	needs_data
account	+25.7%	+45	136.29	weak_gain
compare_scope:	the account row adds every attributed campaign in each period, including campaigns listed as unmatched. Unattributed and organic rows are left out of both periods, so it is not the whole account (T17).
compare_rule:	both periods cover 30 days, the spend change must be at least 10% up or down, and the paying users gained or lost must clear the T26 noise floor (2 times the square root of the paying users of both periods added). Below 1 times that square root the label is within_noise. From 1 to 2 times it the label is weak_gain, possible at most. At or above the floor the cost is read. A spend decrease reads the cost per paying user lost.
```

Google Android bought 32 more paying users for 91.66 each, inside its own affordable cost of 110.50. That gain clears the T26 noise floor, which is 2 times the square root of the 224 paying users in both periods, about 30. That step is +44.0%: two consecutive 20% steps, each within T15, read together against the pre-change baseline (the T26 cumulative route). A single 20% step would not have cleared the floor at this volume. Every other campaign line gained fewer paying users than 1 times the square root of its two periods, so it reads `within_noise` and no cost is printed. Retargeting moved spend by less than the T26 step, so it returns `needs_data`. Account gained 45 paying users, between 1 and 2 times the square root (23.5 to 46.9), so it reads `weak_gain`: its cost of 136.29 is printed, and it is `possible` at most and never carries a cut. The `compare_scope` line says why this is not the whole account: unattributed and organic rows are out of both periods. A compare run needs `--trial-days`, `--as-of`, `--window-end`, and `--payer-day` together, and exits 2 without them. Every label here is a gate 5 input, not a verdict. Scale Or Hold Decision weighs it with seven other gates. Google Android passes all eight and reaches `scale` with `approval_needed` at `possible`. Meta Android's two payback-matured cohorts are `behind` and `not_paid_back`, but its current cost is under its own affordable cost, so gate 4 is a `hold`, not a cut. A named human has to approve any budget change.

## In-App Event Audit

```bash
python3 app-ads-shared/scripts/count_check.py app-ads-shared/examples/data/event_counts.csv --events
```

```text
event	sdk_count	backend_count	sdk_to_backend	T08_label
signup_completed	5200	5100	1.02	within_band
onboarding_complete	3900	5200	0.75	under_counting
trial_started	1500	1450	1.03	within_band
purchase	420	300	1.40	over_counting
purchase_restored	12	12	1.00	insufficient_volume
event_rule:	the SDK count over the backend count must sit between 0.80 and 1.20 (T08).
read:	The backend count is the source of truth. over_counting points to duplicate events. under_counting points to lost events.
```

`purchase` is counted 1.40 times in the SDK for each backend purchase, so duplicates are likely. `onboarding_complete` is under-counted. Both sit outside T08.

## Meta App Events Check

Same helper, with the Events Manager count in the `sdk_count` column:

```bash
python3 app-ads-shared/scripts/count_check.py app-ads-shared/examples/data/event_counts.csv --events
```

Output is the block above. Read `over_counting` on `purchase` as a possible duplicate between the SDK and the Conversions API when both are connected and no shared event ID is set.

## Bid Event Picker

```bash
python3 app-ads-shared/scripts/bid_event.py app-ads-shared/examples/data/bid_events.csv --platform google --splits 2 --spend 21000 --affordable-cost 110 --daily-budget 700
```

```text
event	funnel_order	events_30d	users_30d	paying_share	users_per_day_per_campaign	label
install	1	14000	14000	3.6%	233.3	passes_volume
signup_completed	2	6400	6100	8.2%	101.7	passes_volume
paywall_viewed	3	5200	4000	12.5%	66.7	passes_volume
trial_started	4	1500	1450	34.5%	24.2	pick
purchase	5	520	500	100.0%	8.3	too_thin
volume_rule:	google needs 10 users per day per campaign (T12); splits=2
target_event	observed_cost_per_event	ceiling_cost_per_event	first_target_low	first_target_high	label
trial_started	14.00	36.67	14.00	16.80	range_ok
budget_check:	daily budget 700.00 over 2 campaign(s) is 350.00 per campaign, against 168.00 (10 times the top of the target cost per event, T29): ok
read:	The target moves by no more than 20% in one step (T15). Cost per event is a bid input; cost per paying user is the judge.
```

Purchase is the deepest event but gets 8.3 users per day per campaign, under T12. `trial_started` is the deepest event that passes. This same file on Meta picks `purchase` on volume alone. Before you use that pick, check that people complete the event inside the platform window: drop any event whose 80th percentile time from install is longer than the window (T10, `window_fit.py`).

```bash
python3 app-ads-shared/scripts/bid_event.py app-ads-shared/examples/data/bid_events.csv --platform meta --splits 2 --spend 21000 --affordable-cost 110
```

```text
event	funnel_order	events_30d	users_30d	paying_share	events_per_7_days_per_ad_set	label
install	1	14000	14000	3.6%	1633.3	passes_volume
signup_completed	2	6400	6100	8.2%	746.7	passes_volume
paywall_viewed	3	5200	4000	12.5%	606.7	passes_volume
trial_started	4	1500	1450	34.5%	175.0	passes_volume
purchase	5	520	500	100.0%	60.7	pick
volume_rule:	meta needs 50 events in 7 days per ad set (T13); splits=2
target_event	observed_cost_per_event	ceiling_cost_per_event	first_target_low	first_target_high	label
purchase	40.38	105.77	40.38	48.46	range_ok
read:	The target moves by no more than 20% in one step (T15). Cost per event is a bid input; cost per paying user is the judge.
```

## SKAdNetwork Conversion Value Check

```bash
python3 app-ads-shared/scripts/skan_check.py app-ads-shared/examples/data/skan_postbacks.csv --purchase-from 31
```

```text
campaign	postbacks	null_share	fine_share	coarse_share	zero_share_of_fine	distinct_fine_values	purchase_share_of_fine	label
meta_app_ios_prospecting	3330	41.4%	49.5%	9.0%	72.7%	3	9.1%	mostly_null
google_app_ios_prospecting	2230	10.8%	76.2%	13.0%	52.9%	4	17.6%	ok
meta_app_ios_lookalike	920	6.5%	93.5%	0.0%	93.0%	2	0.0%	thin_schema
meta_app_ios_retargeting	15	33.3%	66.7%	0.0%	100.0%	1	0.0%	insufficient_volume
unattributed	100	0.0%	100.0%	0.0%	100.0%	1	0.0%	unattributed
account	6595	25.5%	65.5%	8.9%	69.7%	4	10.4%	-
skan_rule:	fine values run 0 to 63 and only the first postback carries one; low crowd anonymity gives a null value (T19).
read:	A null share at or above 40% (T20) means campaign-level SKAdNetwork numbers are too thin to rank. Read them one level up.
```

Meta iOS prospecting is `mostly_null` under T20, so do not rank it. Lookalike is `thin_schema` under T21: 93.0% of its fine values are zero, which is normal on its own, but only one non-zero value (10) appears, so the schema cannot separate buyers. These are postback counts, not users.

## iOS vs Android Split

Operating system table is in the first block. This same helper prints it:

```text
os	spend	installs	paying_users	cost_per_install	cost_per_paying	spend_share	paying_share	measurement	T25_label
android	14000.00	10400	172	1.35	81.40	46.7%	57.7%	full	lower_cost
ios	16000.00	5850	126	2.74	126.98	53.3%	42.3%	modelled	higher_cost
os_ratio:	ios cost per paying user divided by android cost per paying user = 1.56 (T25)
measurement:	At least one row is modelled or skan_only, so part of its paying users is estimated. Tag the gap hypothesis, not confirmed. No range is computed (T25).
```

iOS takes 53.3% of spend and 42.3% of paying users, and costs 1.56 times as much per paying user. Here iOS includes one retargeting row and Android has none, so this table mixes intents. Prospecting only gives 126.79 against 81.40, still 1.56. All the iOS rows are `modelled`, so the finding is a `hypothesis`, with no range. Do not shift budget yet: the shift is `needs_data` until payback per side and the iOS store total (T07) are read. Once iOS is `full`, propose a shift within T15, not a switch.

## Attribution Window Fit

```bash
python3 app-ads-shared/scripts/window_fit.py app-ads-shared/examples/data/window_users.csv --as-of 2026-11-16 --window-days 1 --window-days 7 --window-days 30
```

```text
paying_users	used	paid_day0_share	median_days	p80_days
40	40	35.0%	3	12
censoring:	installs dated on or before 2026-08-18 (90 days before as-of, T10); 0 newer paying users left out.
window_days	later_than_window	verdict
1	57.5%	window_too_short
7	30.0%	window_too_short
30	5.0%	window_fits
window_rule:	window_too_short when more than 20% of paying users pay after the window (T10).
read:	Platforms count a purchase only inside the window. Purchases after it appear in your MMP or store data and not in the ad platform.
```

Users pay a median of 3 days after install, and 30.0% pay after day 7. A 1-day or 7-day window drops them from the ad platform's count. A 30-day window fits (T10).

## Onboarding Drop-Off Finder

```bash
python3 app-ads-shared/scripts/onboarding_steps.py app-ads-shared/examples/data/onboarding_funnel.csv
```

```text
step	enter_prev	reach_prev	conv_prev	enter_cur	reach_cur	conv_cur	relative_change	label
install_to_app_open	10000	8800	88.0%	10400	9000	86.5%	-1.7%	stable
app_open_to_signup_completed	8800	3600	40.9%	9000	3500	38.9%	-4.9%	stable
signup_completed_to_trial_started	3600	900	25.0%	3500	700	20.0%	-20.0%	worse
trial_started_to_paid	900	360	40.0%	700	280	40.0%	+0.0%	stable
whole_funnel	10000	360	3.60%	10400	280	2.69%	-	-
bottleneck:	signup_completed_to_trial_started (-20.0% relative, T16)
read:	A step is judged only with at least 100 users entering and 30 reaching it in both periods (T16). Use two periods of equal length.
```

Fall sits between signup and trial start: 25.0% to 20.0%.

## Meta Creative Fatigue Check

```bash
python3 app-ads-shared/scripts/fatigue.py app-ads-shared/examples/data/fatigue_daily.csv
```

```text
windows:	prior 2026-11-03..2026-11-09	recent 2026-11-10..2026-11-16
ad	prior_impr	recent_impr	prior_ctr	recent_ctr	prior_freq	recent_freq	T14_label
video_pain_point_a	10500	10500	1.20%	0.80%	1.30	1.80	fatigue_candidate
carousel_features_b	14000	14000	1.20%	1.20%	1.25	1.27	no_signal
static_offer_c	1400	1400	1.50%	1.00%	1.10	1.30	insufficient_window
read:	A candidate is a prompt to review the ad, not a verdict. Check audience size, edits, and seasonality first.
note:	Daily-row frequency near 1.0 to 1.2 is normal. A 25% rise on that base is small in absolute terms, so confirm it with window-level frequency in Ads Manager.
```

Video ad is a candidate: CTR fell from 1.20% to 0.80% and frequency rose from 1.30 to 1.80. Static ad has too few impressions in each window, so it gets no call.

## Skills with no helper

Deep Link Check, Store Listing Review, Ad to Store Promise Match, Paywall Offer Review, and Google App Asset Review work from pasted text, a test log, or an asset report. Their worked examples sit in each `SKILL.md`, and the prompts file has a ready prompt for each. Weekly App Ads Readout is not on this list: it runs `cpu.py` and `roas_horizon.py`, so its examples come from those helpers.
