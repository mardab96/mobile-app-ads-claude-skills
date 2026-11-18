---
name: bid-event-picker-app-ads
description: Picks the in-app event a Google Ads or Meta Ads campaign for a mobile app should bid toward, from event volume per day or per ad set against the platform guidance, and sets a first target and budget check, using the bid_event.py helper with T12, T13, T15, and T29. Use when someone types "which event should we bid on", "what should the campaign bid toward", "should we bid on installs or purchases", or "pick the in-app action for the campaign". Not for checking whether an event counts correctly; use in-app-event-audit-app-ads.
---

# Bid Event Picker

## Use this skill when

A buyer chooses between installs, signups, trials, and purchases as the event a campaign bids toward. This skill picks the deepest event that still has enough volume for the platform to learn (T12 for Google, T13 for Meta). It sets a first target no more than one step away from today's cost (T15) and checks the budget (T29).

Common requests:

- "Which event should we bid on?"
- "What should the campaign bid toward, trial start or purchase?"
- "Should we bid on installs or purchases?"
- "Pick the in-app action for the campaign."

Send these jobs to another skill:

- Whether the event counts correctly: `in-app-event-audit-app-ads`.
- Meta event naming and duplicates: `meta-app-events-check-app-ads`.
- Whether to raise a budget: `scale-or-hold-decision-app-ads`.
- iOS conversion values from postbacks: `skadnetwork-conversion-value-check-app-ads`.

## Required input

Work from pasted exports and screenshots. No live account access is needed. If an input is missing, stop that finding, name the missing input, return `needs_data`, and do not estimate. A count below a volume floor returns `needs_data` (T01).

### Required

- CSV with one row per event in funnel order: columns `event`, `funnel_order`, `events_30d`, `users_30d`, `paying_users_30d`. Count only events and users the MMP credits to the paid campaigns of this one platform. Organic users and other networks inflate the volume and the pick. `paying_users_30d` counts the users of that event who also paid, from the MMP. It is shown as a paying share in the output.
- Platform (`--platform google` or `--platform meta`).
- Number of campaigns or ad sets the volume is split over (`--splits`).

### Optional

- Spend over the same 30 days (`--spend`), your affordable cost per paying user (`--affordable-cost`), and the planned daily budget (`--daily-budget`) for the target and the budget check.
- For the pick, a two-column file `install_date,event_date` (the first time each user did the event), to check the platform window (T10).

Export route:

1. From Firebase or the MMP, export event counts and unique users per event for 30 days, filtered to non-organic installs from this platform's campaigns.
2. From the MMP, find the share of each event's users who pay. RevenueCat splits by campaign only when an MMP or an ad network integration sends it attribution, so the MMP stays the source here.
3. Build the CSV from the template.
4. No paid MMP: take event counts and unique users from GA4 or Firebase, filtered to the platform's campaigns where they carry the campaign. Mark every result `possible`. For Meta, counts per ad set stay `needs_data` unless Events Manager shows them. See the no paid MMP route in `getting-your-data.md`.

See `../app-ads-shared/references/getting-your-data.md`.

## Analysis workflow

Read `../app-ads-shared/references/thresholds.md` before step 1.

1. Confirm the events pass `in-app-event-audit-app-ads` (T08). An event that over-counts cannot be picked.
2. State the platform, the splits, and the 30-day window.
3. Run the helper:
   `python3 "<skill-dir>/../app-ads-shared/scripts/bid_event.py" "<absolute path to your events CSV>" --platform <google or meta> --splits <ad sets or campaigns> --spend <30 day spend> --affordable-cost <affordable cost> --daily-budget <daily budget>`
4. Read each event's volume against the platform rule: users per day per campaign for Google (T12), events per 7 days per ad set for Meta (T13).
5. Read the pick: the deepest event that passes volume. Deeper events marked `too_thin` stay candidates for later.
6. Check the pick against the platform's attribution window. Run `window_fit.py` on the two-date file for the pick, with `event_date` in the `paid_date` column and the window the campaign uses. When its 80th percentile days from install is longer than that window (T10), the platform will not credit most of those events. Drop the pick and take the next shallower event that passes volume and fits the window.
7. For the pick, read the first target range. It sits within one T15 step of today's cost per event, and under the ceiling set by your affordable cost.
8. For Google, read the budget check against T29. `--daily-budget` is divided by `--splits`, so the check covers the budget of one campaign, not the account total. A campaign budget under the multiple is a finding. T29 is a Google rule. `bid_event.py` prints the same line for Meta ad sets, but read it there as a `hypothesis`, not a platform rule.
9. Think about value bidding last. Google target ROAS and Meta value optimization bid toward purchase value instead of an event count. This pack does not verify their minimum volumes, so treat a switch as a later, `possible` step and only once purchases pass the volume rule. If you try it, the first target ROAS is a `hypothesis`. Start from the `required_d7` figure in the `early_read` table of `cohort-roas-payback-app-ads`, when the platform counts a 7 day window. That figure is net of your net share. When the platform receives gross purchase value, divide it by your net share first (for example 0.23 divided by 0.85 is 0.27). Move the target by no more than one T15 step at a time. Judge it by cost per paying user and payback, never by the platform's ROAS alone.
10. Fill the decision table with the pick, the first target, and the next review date.

## Decision rules

Thresholds live in `../app-ads-shared/references/thresholds.md`.

Script contract: input is the CSV, `--platform`, optional `--splits`, `--spend`, `--affordable-cost`, `--daily-budget`. `--daily-budget` is the total, and the budget check prints the per-campaign share after dividing by `--splits`. Ceiling per event is the affordable cost times paying users divided by events, so a repeated event is not counted as a user. Output columns are `event`, `funnel_order`, `events_30d`, `users_30d`, `paying_share`, a per-platform volume column, and `label`. Labels are `pick`, `passes_volume`, `too_thin`, and `insufficient_volume`. A target table follows with the label `range_ok`, `over_ceiling`, `no_ceiling_given`, or `no_spend_given`. Headers are matched without regard to case, and a blank cell exits with code 2. On Meta the `budget_check` line ends with the hypothesis note, because T29 is Google guidance.

| Label | Meaning | Verdict | Next step |
|---|---|---|---|
| `pick` | Deepest event that passes the platform volume rule | `possible` best bid event, because T12 and T13 are unverified platform guidance | Set the first target within T15 and check the learning status in the platform |
| `passes_volume` | Shallower event that also passes | `possible` fallback | Keep as a fallback if the pick under-delivers |
| `too_thin` | Fails the platform volume rule | `needs_data` | Revisit when volume grows |
| `insufficient_volume` | Fewer users than the T01 floor | `needs_data`, never picked | Widen the window or the sources |
| `range_ok` | First target within T15 and under the ceiling | `approval_needed` | Name the target and the review date |
| `over_ceiling` | Today's cost per event is already above the ceiling | `likely` that bidding toward this event loses money | Set no target. Fix the funnel or the offer first |
| `no_ceiling_given` | Spend given, affordable cost missing | `needs_data` | Add the affordable cost from `cohort-roas-payback-app-ads` |
| `no_spend_given` | Spend not supplied | `needs_data` | Add spend and the affordable cost |

| Pattern | Verdict | Next step |
|---|---|---|
| Pick has a low `paying_share` | `possible` that bids toward a weak signal | Compare with the next deeper event |
| Daily budget under the T29 multiple | `possible` under-funded, because T29 is unverified platform guidance | Raise within T15 or pick a shallower event |
| Event counts fail T08 | `needs_data` | `in-app-event-audit-app-ads` |
| 80th percentile days from install is longer than the window (T10) | `possible` that the platform undercounts the event | Take the next shallower event that fits |

## Output format

Use labels and tags from `../app-ads-shared/references/output-standard.md`.

```markdown
## Bid event: [app], [platform], [splits] [campaigns or ad sets], 30 days
Command run: [exact command]

### Events
| Event | Volume | Paying share | Label |
|---|---|---|---|

### First target and budget
[target range, ceiling, T15 step, T29 check]

### Decision table
| Finding | Evidence | Verdict | Severity | Confidence | Business impact | Next step |
|---|---|---|---|---|---|---|

### Approval-ready recommendation
[pick, first target, review date]
```

## Practical example

Illustrative only: numbers come from the synthetic sample `examples/data/bid_events.csv`, for Google with 2 campaigns.

```text
event funnel_order events_30d users_30d paying_share users_per_day_per_campaign label
signup_completed 2 6400 6100 8.2% 101.7 passes_volume
trial_started 4 1500 1450 34.5% 24.2 pick
purchase 5 520 500 100.0% 8.3 too_thin
```

Trial started has 24.2 users per day per campaign, above T12, so it is the pick. Purchase has 8.3, under T12, so it is `too_thin` and stays a later candidate. First target runs from 14.00 to 16.80 per trial start, inside one T15 step. A daily budget of 700.00 over 2 campaigns is 350.00 per campaign, above the T29 multiple of 168.00, which is 10 times the top of that range. Recommendation: bid toward trial started and review purchase when volume allows.

## Common failure modes

- Bidding toward purchase with too few daily users and stalling delivery.
- Bidding toward installs because it is easy, then wondering why installs do not pay.
- Splitting volume across many campaigns and failing the volume rule on each.
- Moving the target more than one T15 step at a time.
- Picking an event that over-counts.

## Route to next

Event accuracy: `in-app-event-audit-app-ads`. Meta setup: `meta-app-events-check-app-ads`. Budget: `scale-or-hold-decision-app-ads`.

## Guardrails

- Never change a live account, budget, bid, tag, page, price, or form.
- Never invent numbers. Missing data becomes `needs_data`.
- End in an approval-ready recommendation for a named human decision.
- Never pick an event that fails T08 or the platform volume rule.
- Never present cost per event as cost per paying user.
- Never request or echo names, emails, or phone numbers. Ask for them removed before per-customer rows are pasted.
- If the product is not a mobile app (web-only SaaS, ecommerce, or lead-gen), say so and stop.
