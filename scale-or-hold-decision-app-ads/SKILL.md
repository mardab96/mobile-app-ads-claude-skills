---
name: scale-or-hold-decision-app-ads
description: Decides whether a mobile app campaign on Google Ads or Meta Ads can take more budget, using eight gates over volume, paid rate, retention, payback, next-dollar cost, measurement, delivery, and step size, with the cpu.py compare mode. Use when someone types "can I raise the budget", "should we scale this campaign", "is it safe to scale", or "can we afford to scale this app campaign". Not for a first look at costs; use cost-per-paying-user-app-ads.
---

# Scale Or Hold Decision

## Use this skill when

A buyer wants to raise a daily budget, a bid, or a target and needs a decision that survives scrutiny. This skill walks one campaign through eight gates. A gate that cannot be evaluated is `needs_data`, never a pass. No single threshold approves a budget change.

Common requests:

- "Can I raise the budget on this campaign?"
- "Should we scale Meta Android?"
- "Is it safe to scale Google iOS this month?"
- "Can we afford to scale this app campaign?"

Send these jobs to another skill:

- Cost per paying user first look: `cost-per-paying-user-app-ads`.
- Payback detail: `cohort-roas-payback-app-ads`.
- Count gaps: `ad-platform-vs-store-count-check-app-ads`.
- A creative problem: `meta-creative-fatigue-check-app-ads`.
- Choosing the bid event: `bid-event-picker-app-ads`.

Small account? Read these five lines first.

- Run the T26 pre-check before anything else: the spend change divided by your affordable cost is the paying users you expect to gain or lose. Compare it with the noise floor.
- If one T15 step cannot clear the floor, the readable tests are two consecutive steps read together, which can support a scale, or a pause of one platform for 28 days or more, which supports keep or cut only.
- A pause loses about the saved spend divided by your affordable cost in paying users, and the first 7 days after the resume are learning (T13). It needs its own approval. A pause measures the average cost of the platform's whole budget, and the next dollar costs more, so a pause read never supports a scale step.
- With no MMP, use the "No MMP, platform level" table and verdict order row 6 below. Expect `needs_data` until a test is read.
- Gates 2 and 3 may be waived in writing at platform level. Write the waiver in the gate table.

## Required input

Work from pasted exports and screenshots. No live account access is needed. If an input is missing, stop that finding, name the missing input, return `needs_data`, and do not estimate. A count below a volume floor returns `needs_data` (T01).

### Required

- Two campaign CSVs, or with no MMP two `all_paid` period files (see Optional), from equal periods around the last budget change, both with columns `campaign`, `spend`, `installs`, `new_paying_users`. Each period covers at least the T26 length. Paying users are counted by install cohort, and by a stated day after install: the payer day (30, 90, 180, or 365), the same day you use for the ceiling below. Both spend windows must end at least the trial length plus 7 days of billing lag before the export date, and at least the payer day before it when that is longer (T02). Pass `--trial-days`, `--as-of`, `--window-end`, and `--payer-day`.
- Each campaign's own affordable cost per paying user, with its source: net revenue per paying user at your payback day divided by your target ROAS, with payers counted by the same payer day as the cost (T09). `cohort-roas-payback-app-ads` prints one per cohort and a pooled value when run with `--cpu-horizon <payer day>`. A ceiling on a different payer day than the cost is a different number, and the gate reads it as `needs_data`.
- Proposed new budget, bid, or target, and the date of the last change.

### Optional

- Outputs from `install-to-paid-by-campaign-app-ads`, `day-7-retention-by-campaign-app-ads`, and `cohort-roas-payback-app-ads` for the same campaign.
- Count check results and the bid event in use.
- No MMP, Meta per campaign: paying users are `needs_data`, so gates 1, 4, and 6 cannot be evaluated for a Meta campaign. Run a platform-level test instead.
- No MMP, the test: use `all_paid` period files with `--stepped-spend BEFORE AFTER`, as in `getting-your-data.md`. Then the 10% rule and the cost use the stepped platform's own spend (T26).
- No MMP, volume: a single T15 step is often unreadable at a small account's volume. Use the readable routes in T26: two consecutive T15 steps read together for a scale, or a pause or holdout of one platform for 28 days or more for keep or cut only.
- No MMP, gate 4: a platform test from two consecutive steps (a spend increase) that reads `within_affordable` passes gate 4 at `possible`, because its incremental cost counts only paying users the spend change added or removed (paid-only). A pause read supports keep or cut only and never passes gate 4 for a scale. Account payback from `account_ios` and `account_android` rows includes organic revenue, so it passes gate 4 only after an organic baseline is subtracted (one definition and the method are in `getting-your-data.md`).
- No MMP, the result: a pass of the platform gate set (the "No MMP, platform level" table below, verdict order row 6), with gates 4 and 5 read from two consecutive steps (a spend increase), gives `scale` with `approval_needed`, capped at `possible` and sized within T15. A pause read supports keep or cut only. It never names a campaign. An MMP user with `modelled` or `unknown` iOS rows can use the same account rows for an iOS step.

Export route:

1. Export both periods from the ad platform and the MMP, with matching dates and paying-user sources.
2. Build one CSV per period from the template.

See `../app-ads-shared/references/getting-your-data.md`.

## Analysis workflow

Read `../app-ads-shared/references/thresholds.md` before step 1.

1. State the campaign, the proposed change, the date of the last significant edit, and the campaign's own affordable cost with its source and its payer day. A missing affordable cost is `needs_data` for gate 5. Decide a campaign against its own value, and use the pooled value only for the account line.
2. Run the helper for the second period against the first:
   `python3 "<skill-dir>/../app-ads-shared/scripts/cpu.py" "<absolute path to your current period CSV>" --window-days 30 --compare "<absolute path to your previous period CSV>" --affordable-cost <pooled value> --affordable-cost <campaign>=<its own value> --trial-days <trial days> --as-of <export date> --window-end <last spend day> --payer-day <payer day>`
3. Check the volume T26 requires before you read anything: from your own paying users per period, say whether one T15 step can clear the noise floor. If it cannot, name the T26 route you used (28-day periods, two consecutive steps read together, or a pause, which supports keep or cut only), and never read a single step that is too small to clear the floor. Read the compare table: spend change, paying-user change, incremental cost per paying user, and its label. Map the label to gate 5 with the label table below. A change under the T26 step is not read, and neither is a gain under the noise floor (`within_noise`).
4. Evaluate gates 1 to 8 below for the campaign. Take upstream results from the other skills, and mark a gate you cannot evaluate as `needs_data`.
5. Apply the verdict order below, top row first: `needs_data`, then the cut action, then `hold`, then the scale action. Do not average gates. A `maturity:` line that is not `ok` makes gate 5 `needs_data`.
6. For Google, check the proposed daily budget against T29 and the event volume against T12. For Meta, check the events of the ad set against T13 after the last edit.
7. Cap the proposed step under T15. Name the earliest date to read that step: the last day of the after-period (at least 14 days, T26), plus the longer of the trial length plus 7 days (T02) and the payer day the cost file counts by (T09). A second step before that date stacks on the first, so say so.
8. Fill the gate table and the budget table, then the decision table.

## Decision rules

Thresholds live in `../app-ads-shared/references/thresholds.md`.

Script contract for the compare mode: input is the current CSV, `--compare` previous CSV, `--affordable-cost` (a number for every campaign, or `campaign=number`, repeatable), `--window-days`, and `--trial-days`, `--as-of`, `--window-end`, and `--payer-day` together. `--compare` without `--payer-day` exits with code 2, because payers counted to the export date favour the older period. `--stepped-spend BEFORE AFTER` is for the `all_paid` route only: it reads the row named `all_paid` on the stepped platform's own spend. Output columns are `campaign`, `spend_change`, `paying_change`, `incremental_cost_per_paying`, `T26_label`. A change under the T26 step prints `needs_data`. A period with more spend that is under T01 prints `insufficient_volume`. Paying users gained or lost under 1 times the square root of both periods' paying users print `within_noise` and no cost. From 1 to 2 times that square root they print `weak_gain` with the cost. At or above 2 times it (the T26 floor) the cost is read. A spend decrease reads the cost per paying user lost. With a window that ends too late, every label prints `needs_data` (T02).

| T26 label | Gate 5 result |
|---|---|
| `within_affordable` | Pass. On a spend decrease: the spend you removed was buying paying users under the ceiling, so do not cut it |
| `over_affordable` | Fail once: `hold`. Failed in two consecutive T26 comparisons, both above the noise floor: a cut condition. On a spend decrease: the removed spend cost more per paying user lost than you can afford, which supports a cut |
| `weak_gain` | Pass at `possible` only when the printed cost is at or under the ceiling, `hold` when it is over. Never a cut condition |
| `no_extra_paying` | Fail: `hold`, spend rose and paying users did not |
| `no_paying_lost` | A spend decrease lost no paying users: `possible` that the spend was not buying any, and a reason to read again before a cut |
| `no_ceiling_given` | Cannot be evaluated: `needs_data`, no affordable cost was passed |
| `insufficient_volume` | Cannot be evaluated: `needs_data` (T01) |
| `within_noise` | Cannot be evaluated: `needs_data`, the paying users gained or lost are under 1 times the square root of both periods' paying users (T26) |
| `needs_data` | Cannot be evaluated: the spend change was under the T26 minimum, or the `maturity:` line is not `ok` (T02) |

| Gate | Pass condition | If failed | If it cannot be evaluated | Next step |
|---|---|---|---|---|
| 1 Volume | Campaign meets T01 in both periods | `needs_data` (T01) | `needs_data` | Widen under T18 |
| 2 Paid rate | Not weak under T03 | `hold` | `needs_data` | `install-to-paid-by-campaign-app-ads` |
| 3 Retention | Not weak under T05 | `hold` | `needs_data` | `day-7-retention-by-campaign-app-ads` |
| 4 Payback | Newest cohort of the campaign whose payback day has matured (T09) is `paid_back`, or `slow_payback` with cash to wait stated as yes, on a `full` row, or on a `modelled` row at `possible` at most | `hold` when the newest cohort is `behind`, `not_paid_back`, or `slow_payback` with no cash to wait | `needs_data` when the newest cohort is `open`, `insufficient_volume`, `skan_only`, or `unknown` | `cohort-roas-payback-app-ads` |
| 5 Next dollar | `within_affordable` (T26), or `weak_gain` at or under the ceiling at `possible`, against a ceiling counted on the same payer day as the cost | See the label table | `needs_data` | Run a readable test (T26), then read again |
| 6 Measurement | For the campaign's own OS: counts inside T06 and T07, and the unattributed share under T17 on that OS (organic is outside T17). Account-wide share is a `possible` fallback only when the unattributed rows carry no `os`. For an iOS campaign, its own row is labelled and not `skan_only` or `unknown`, and iOS is not `mostly_null` (T20). Another OS or another campaign does not fail this gate | `hold` | `needs_data` | `ad-platform-vs-store-count-check-app-ads` |
| 7 Delivery | Event volume meets T12 (Google) or T13 (Meta). For Google the daily budget also meets T29 (this register has no Meta budget rule). These platform figures are unverified, so a pass is `possible` at most and the result is never `confirmed` | `hold` | `needs_data` | `bid-event-picker-app-ads` |
| 8 Step size | Proposed step within T15 | Reduce the step, then re-gate | `needs_data` | Resize, then re-gate |

Gate 4 notes:

- `modelled` row, for example an iOS campaign measured by an MMP model: the same labels pass at `possible`, tagged `hypothesis`, and any step stays within T15. A failure on a `modelled` row is `hold`, never a cut.
- No MMP: a T26 platform test from two consecutive steps that reads `within_affordable` passes at `possible`. A pause read never passes this gate for a scale. An account row's `paid_back` alone passes only after an organic baseline is subtracted.
- Newer cohort: a newer cohort of the same campaign with a `behind_pace` early read (T30) is named in the gate 4 note and keeps confidence at `possible`. Two or more such cohorts are `hold`.
- Cut condition: all three parts are needed. (a) `behind` or `not_paid_back` on each of the two newest payback-matured cohorts, on `full` rows only. (b) Current-period cost per paying user for the campaign, counted on the same payer day as its ceiling, is above its own affordable cost. (c) For a `behind` cohort, a stated cash rule says there is no cash to wait, because `behind` can still turn into `slow_payback` before the last horizon matures. Missing any one part is `hold`.
- Cannot be evaluated, also: a blank matured cell, an unstated cash rule on a `slow_payback` read, or no-MMP data with neither a platform test read nor an organic baseline.

Gates 2 and 3 note: the helper's account rate covers every row in the file, so it is an all-OS rate. Write "all-OS fallback" beside the gate when no per-OS account rate is given (T03, T05). Run the helper once per OS file for a per-OS rate.

No MMP, platform level. When the only readable test is on `all_paid` rows, judge the stepped platform with this gate set in place of the campaign gates (verdict order row 6). Every pass is `possible` at most.

| Gate | Platform-level definition | If failed | If it cannot be evaluated |
|---|---|---|---|
| 1 Volume | T26 volume pre-check reads readable on the `all_paid` rows: both periods meet T01 and the paying users the change should add or remove clear the T26 noise floor | `needs_data` | `needs_data` |
| 2 Paid rate | Per OS, from the `account_ios` and `account_android` rows: not weak under T03. Waived at platform level when you have no account rows, and the waiver is written in the gate table | `hold` | waived in writing |
| 3 Retention | Per OS, from the same account rows: not weak under T05. Waived at platform level when you have no retention read, and the waiver is written in the gate table | `hold` | waived in writing |
| 4 Payback | As the gate 4 row above: the T26 test from two consecutive steps (a spend increase) reads `within_affordable`, at `possible`. A pause read does not pass this gate for a scale | `hold` | `needs_data` |
| 5 Next dollar | T26 compare of two consecutive steps on the stepped platform's own spend: `within_affordable`, or `weak_gain` at or under the ceiling. A pause read supports keep or cut only | See the label table | `needs_data` |
| 6 Measurement | For each OS the platform serves: with an MMP, ad-platform counts against the MMP and the MMP against the store, inside T06 and T07. With no MMP, compare Firebase or GA4 paying events against RevenueCat new paying users for T06, and store first-time downloads against Firebase first opens for T07, and put Firebase `first_open` in the `mmp_count` column for the count check. Ad-platform purchases are never compared with RevenueCat totals, because those totals include organic payers | `hold` | `needs_data` |
| 7 Delivery | As the gate 7 row above | `hold` | `needs_data` |
| 8 Step size | As the gate 8 row above | Reduce the step, then re-gate | `needs_data` |

| Order | Action and verdict | Condition |
|---|---|---|
| 1 | `needs_data` | A gate the verdict leans on cannot be evaluated. A cut leans on gate 1 and the gate that triggers it, and nothing else. `hold` and the scale action lean on all eight gates, or the no-MMP platform gate set (row 6), except gate 4 for a young campaign (row 5) |
| 2 | Action `cut`, verdict `approval_needed` | Gate 1 passes, and gate 4 meets all three parts of its cut condition on `full` rows, or gate 5 failed in two consecutive T26 comparisons that were both above the noise floor. A reduction within T15 |
| 3 | `hold` | No cut condition, and at least one gate failed. Name every failed gate |
| 4 | Action `scale`, verdict `approval_needed` | All eight gates pass. One step. Confidence is `possible` when gate 5 passed on `weak_gain`, when gate 4 passed on a `modelled` row or names a newer `behind_pace` cohort, or when gate 7 rests on unverified platform figures |
| 5 | Action `scale` as a test step, verdict `approval_needed`, evidence `hypothesis` | Young campaign: no cohort has matured its payback day, but at least two cohorts have an `on_pace` early read (T30), and gates 1, 2, 3, 5, 6, 7, and 8 pass. One step within T15, then read it again once a cohort matures. With fewer than two `on_pace` cohorts the answer is `hold` until the payback day matures |
| 6 | Action `scale`, verdict `approval_needed`, evidence `possible` | No MMP, platform level: all eight platform-level gates pass, with gates 4 and 5 read from two consecutive steps (a spend increase), and gates 2 and 3 read at `possible` or waived in writing. One step on that platform within T15, no campaign named, never `confirmed`. A pause read gives `hold` or a cut, never a scale. A failed platform gate gives `hold`, and a gate that cannot be evaluated gives `needs_data`, as in rows 1 and 3 |

## Output format

Use labels and tags from `../app-ads-shared/references/output-standard.md`.

```markdown
## Scale or hold: [campaign], [platform and OS], [dates]
Proposed change: [text] | Last edit: [date] | Affordable cost: [value] ([source])
Command run: [exact command]

### Gates
| Gate | Result | Evidence | If failed |
|---|---|---|---|

### Where the next budget goes
[needs_data, hold, cut, or scale, with the gates that set it]

### Decision table
| Finding | Evidence | Verdict | Severity | Confidence | Business impact | Next step |
|---|---|---|---|---|---|---|

### Approval-ready recommendation
[one action, its size under T15, and the earliest date of the next step]
```

## Practical example

Illustrative only: numbers come from the synthetic samples `cpu_campaigns.csv` and `cpu_previous.csv`. Both cost files count payers by day 30.

- Ceilings: from `roas_cohorts.csv` run with `--cpu-horizon 30`, on the same day: 117.84 pooled for the account line, 110.50 for Google Android, and 131.75 for Meta Android (its newest matured cohort is 2026-07-31).
- Maturity: this run passes `--trial-days 7 --as-of 2026-11-16 --window-end 2026-10-16 --payer-day 30`, so the `maturity:` line prints `ok`. Both periods cover 30 days, above the 28 days T26 prefers for a small account.
- Google Android change: two consecutive steps of 20% (each within T15) read together against the pre-change baseline, which is the T26 cumulative route, and it totals +44.0%. Before-period: 2026-08-10 to 2026-09-08. First step: 2026-09-09. Second step: 2026-09-16, the 7 days T15 requires after the first. After-period: 2026-09-17 to 2026-10-16, so the ramp days 2026-09-09 to 2026-09-16 sit in neither period.
- Planned baseline: budget has stayed flat since 2026-09-16, so that after-period is also the baseline for the planned steps below. A single 20% step would not clear the noise floor at this volume.
- Gates 2 and 3: `conversion_rate.py conversion_cohorts.csv --as-of 2026-11-16 --trial-days 7 --payer-day 30` and `retention.py retention_cohorts.csv --as-of 2026-11-16`. Gate 2 counts payers by day 30 to match the cost files, so Google Android reads 2.77% here. A plain `conversion_rate.py` demo run counts payers to the export date and reads 2.73%.
- Gate 6: `count_check.py platform_counts.csv`.
- Gate 7: `bid_event.py bid_events.csv --platform google --splits 2 --spend 21000 --affordable-cost 110 --daily-budget 700`. `bid_events.csv` is a separate sample period with its own 21000 Google spend, so its numbers do not tie to the cpu files.
- Stated inputs for Google Android: cash to wait for slow payback is yes (assumed for this example), the last budget change was 2026-09-16, and the proposed plan is two +20% steps on its daily budget, on 2026-11-17 and 2026-11-24.

```text
campaign spend_change paying_change incremental_cost_per_paying T26_label
google_app_android_prospecting +44.0% +32 91.66 within_affordable
meta_app_android_prospecting +10.0% +4 n/a within_noise
account +25.7% +45 136.29 weak_gain
```

| Gate | Google Android prospecting | Meta Android prospecting | Google iOS prospecting (`modelled`) |
|---|---|---|---|
| 1 Volume | Pass: 128 and 96 paying users | Pass: 44 and 40 paying users | Pass: 72 and 66 paying users |
| 2 Paid rate | Pass: 2.77% against the 2.24% all-OS account rate, a fallback with no per-OS rate given (from `conversion_rate.py --payer-day 30`: payers by day 30, so 2.24% and not the 2.23% of the 14-day rule), ratio 1.24, not weak (T03) | Pass: 2.33% against 2.24%, ratio 1.04 | Pass: 3.60% against 2.24%, ratio 1.61 |
| 3 Retention | Pass: 14.2% against the 13.3% all-OS account rate, a fallback with no per-OS rate given, ratio 1.07 (T05) | Pass: 12.7% against 13.3%, ratio 0.95 | Pass: 22.2% against 13.3%, ratio 1.67 |
| 4 Payback | Pass: `slow_payback` (1.17 on day 180) with cash to wait stated as yes. A newer cohort, 2026-10-25, is `behind_pace` on its early read (0.15 against 0.23 needed, projected 0.66 on day 90, a hypothesis under T30). That is one cohort, so gate 4 still passes and confidence stays `possible` | `hold`: newest matured cohort 2026-07-31 is `behind` (0.88 at day 90) and the older 2026-05-15 cohort is `not_paid_back` (0.62 at day 180), but its current cost is 100.00 per paying user, under its own affordable 131.75, and no cash rule is stated. No cut condition | `paid_back` (1.15 at day 90) on a `modelled` row: passes at `possible`, `hypothesis` |
| 5 Next dollar | Pass: `within_affordable`, 91.66 against its own 110.50 | `within_noise`: +4 paying users is under the T26 floor. `needs_data` | `within_noise`: +6 paying users is under the T26 floor. `needs_data` |
| 6 Measurement | Pass: unattributed 0 of 172 paying users on Android (T17), Google platform to MMP 1.08 (T06), all Android MMP to store 0.93 (T07) | Pass: same Android share, Meta platform to MMP 1.07 (T06), same store ratio | Own OS: 40 of 166 iOS paying users are unattributed (24.1%), at or above T17: `hold`. All iOS MMP to store is 1.30, outside T07 |
| 7 Delivery | Pass at `possible`: `trial_started` has 24.2 users per day per campaign (T12), and a daily budget of 350.00 per campaign is above the 168.00 multiple (T29). Both are unverified platform figures | `needs_data`, no event volume or daily budget given for this campaign | `needs_data`, no event volume or daily budget given for this campaign |
| 8 Step size | Pass: each +20% is within T15, the two steps are 7 days apart (2026-11-17 and 2026-11-24), and 2026-09-16, the last change, is 61 days before the export date | `needs_data`, no proposed step | `needs_data`, no proposed step |

- Verdict, Google Android: it passes all eight gates, so verdict order row 4 decides it: action `scale`, verdict `approval_needed`, confidence `possible`. Confidence is `possible` and not `likely`, because gate 4 names a newer `behind_pace` cohort, gate 7 rests on unverified platform figures (T12 and T29), and the cash rule is an assumption of this example.
- Measurement plan: two +20% steps on its daily budget, 7 days apart, 350.00 to 420.00 on 2026-11-17, then 420.00 to 504.00 on 2026-11-24. Each step is within T15 and needs its own approval. Read them together as one cumulative change (+44.0%), which is the T26 route for two consecutive steps, against the baseline 2026-09-17 to 2026-10-16. Earlier steps of 2026-09-09 and 2026-09-16 sit inside that baseline level, so the read covers two steps, never three.
- Earliest read: the after-period starts the day after the second step, 2026-11-25, and runs 30 days to 2026-12-24. With payers counted by day 30, which is longer than the 7 day trial plus 7 days, the earliest read is 2027-01-23 (T15, T26, T09, T02). One 20% step alone does not clear the noise floor at this volume, so do not read the first step on its own.
- Google iOS: a `modelled` row can pass gate 4 at `possible`, but gate 5 is `needs_data` and gate 6 fails on its own 24.1% unattributed share, so it is `needs_data` too, and no iOS step is proposed.
- Meta Android: `needs_data`, because gates 5, 7, and 8 cannot be evaluated, and gate 4 is a `hold`, not a cut. Its newest cohorts are `behind` and `not_paid_back`, but it buys paying users at 100.00 against its own affordable 131.75, and its 2026-07-31 cohort could still reach `slow_payback` by day 180 (2027-01-27). Those 40 unattributed iOS paying users do not touch either Android campaign: they fail T17 for iOS only (24.1%).
- Account: reads `weak_gain` at 136.29, above the pooled ceiling, and it blends iOS rows that have no `full` payback (T19), so it is not a decision.
- Recommendation: approve the first +20% Google Android step for a named human, with the second step on 2026-11-24 as part of the same plan, and re-read Meta Android gate 4 when its 2026-07-31 cohort matures at day 180. If a second newer Google Android cohort also reads `behind_pace`, gate 4 becomes a `hold`.

## Common failure modes

- Reading the account line and scaling every campaign.
- Reading an incremental cost after a step under the T26 minimum.
- Scaling a campaign whose measurement is `mostly_null`.
- Raising a Meta budget in the learning phase after a major edit.
- Treating `slow_payback` as `paid_back` with no cash check.
- Stacking two budget steps inside the T15 gap.

## Route to next

Volume and cost: `cost-per-paying-user-app-ads`. Payback: `cohort-roas-payback-app-ads`. Measurement: `ad-platform-vs-store-count-check-app-ads`. Weekly summary: `weekly-app-ads-readout-app-ads`.

## Guardrails

- Never change a live account, budget, bid, tag, page, price, or form.
- Never invent numbers. Missing data becomes `needs_data`.
- End in an approval-ready recommendation for a named human decision.
- Never approve a step from one gate.
- Never read an incremental cost from a period shorter than the T26 length, or from a window that has not passed the T02 maturity rule.
- Never let an unverified platform figure (T11, T12, T13, T22, T29) carry a `confirmed` verdict.
- Never promise a result from the next step.
- Never request or echo names, emails, or phone numbers. Ask for them removed before per-customer rows are pasted.
- If the product is not a mobile app (web-only SaaS, ecommerce, or lead-gen), say so and stop.
