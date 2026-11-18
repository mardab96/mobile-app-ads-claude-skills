---
name: onboarding-drop-off-finder-app-ads
description: Finds the onboarding step of a mobile app where paid users leave, comparing two equal periods of step counts from install to first payment with the onboarding_steps.py helper and the materiality rule in T16. Use when someone types "where do users drop in onboarding", "onboarding funnel drop off", "users leave before signup", or "find the onboarding bottleneck". Not for the paywall wording; use paywall-offer-review-app-ads.
---

# Onboarding Drop-Off Finder

## Use this skill when

Installs hold steady and payments fall, or one campaign's installs never pay. This skill compares two equal periods of users at each onboarding step, from install to first payment, and names the step where conversion fell the most. A step counts only when enough users pass through it in both periods (T16).

Common requests:

- "Where do users drop in onboarding?"
- "Onboarding funnel drop off, this month against last month."
- "Users leave before signup. Which step?"
- "Find the onboarding bottleneck."

Send these jobs to another skill:

- Paywall step in detail: `paywall-offer-review-app-ads`.
- Which campaigns send weak installs: `install-to-paid-by-campaign-app-ads`.
- Whether users return: `day-7-retention-by-campaign-app-ads`.
- First screen after the ad: `deep-link-check-app-ads`.

## Required input

Work from pasted exports and screenshots. No live account access is needed. If an input is missing, stop that finding, name the missing input, return `needs_data`, and do not estimate. A count below a volume floor returns `needs_data` (T01).

### Required

- CSV with columns `stage`, `previous`, `current`. One row per stage in order, from `install` to `paid`. `previous` and `current` are user counts at the stage for two periods of equal length.
- Two date ranges, the trial length, and the export date.
- A short description of each stage, so that stage names are unambiguous.

### Optional

- Screen recordings or screenshots of the changed screens.
- Release log for the two periods.

Export route:

1. In Firebase or the MMP, build a funnel with one step per stage and export unique users for each period.
2. Keep the stage order.
3. Build the CSV from the template.

See `../app-ads-shared/references/getting-your-data.md`.

## Analysis workflow

Read `../app-ads-shared/references/thresholds.md` before step 1.

1. Confirm the two periods have equal length and no holiday in only one. A mismatch is `needs_data`. Confirm that users of the latest period are old enough to have paid: the install date plus the trial length plus 7 days of billing lag must fall before the export date (T02). A `trial_started_to_paid` or `paid` step from a period that has not matured is `needs_data`, never `worse`, because a young cohort has not had time to convert.
2. Confirm each stage counts unique users, not events.
3. Run the helper:
   `python3 "<skill-dir>/../app-ads-shared/scripts/onboarding_steps.py" "<absolute path to your funnel CSV>"`
4. Read each step's conversion in both periods and the relative change.
5. Apply the T16 floors. A step that fails them returns `needs_data`, even if its change looks large.
6. Read the bottleneck line. It names the step with the largest fall that meets T16.
7. Compare the date of the fall with the release log and with campaign changes. A fall that starts on a release date is `likely` a product cause.
8. Fill the decision table. A change to the flow is an approval-ready action for the product owner.

## Decision rules

Thresholds live in `../app-ads-shared/references/thresholds.md`.

Script contract: input is the CSV. Required columns are `stage`, `previous`, `current`. Output columns are `step`, `enter_prev`, `reach_prev`, `conv_prev`, `enter_cur`, `reach_cur`, `conv_cur`, `relative_change`, `label`, then a `whole_funnel` line and a `bottleneck` line.

| Label | Meaning | Verdict | Next step |
|---|---|---|---|
| `worse` | Meets T16 and the fall is at least the T16 relative change | `likely` a bottleneck | Check the release log and the screen |
| `stable` | Meets T16, no material fall | `confirmed` as arithmetic | No action |
| `better` | Meets T16 and conversion rose | `confirmed` as arithmetic | Note what changed |
| `needs_data` | Below the T16 floors in either period | `needs_data` | Widen the periods |

| Pattern | Verdict | Next step |
|---|---|---|
| Bottleneck is the step before the paywall | `likely` | `paywall-offer-review-app-ads` |
| Bottleneck right after install | `possible` a promise mismatch | `ad-to-store-promise-match-app-ads` |
| Fall starts on a release date | `likely` a product cause | Name the release and the screen |
| Whole funnel falls but no step passes T16 | `needs_data` | Widen the periods |

## Output format

Use labels and tags from `../app-ads-shared/references/output-standard.md`.

```markdown
## Onboarding drop-off: [app], [previous range] against [current range]
Evidence: analytics_export, [release log]
Command run: [exact command]

### Per step
| Step | Previous conv | Current conv | Change | Label |
|---|---|---|---|---|

### Decision table
| Finding | Evidence | Verdict | Severity | Confidence | Business impact | Next step |
|---|---|---|---|---|---|---|

### Data gaps
[missing inputs and the verdict each would firm up]
```

## Practical example

Illustrative only: numbers come from the synthetic sample `examples/data/onboarding_funnel.csv`.

```text
step enter_prev reach_prev conv_prev enter_cur reach_cur conv_cur relative_change label
install_to_app_open 10000 8800 88.0% 10400 9000 86.5% -1.7% stable
app_open_to_signup_completed 8800 3600 40.9% 9000 3500 38.9% -4.9% stable
signup_completed_to_trial_started 3600 900 25.0% 3500 700 20.0% -20.0% worse
trial_started_to_paid 900 360 40.0% 700 280 40.0% +0.0% stable
whole_funnel 10000 360 3.60% 10400 280 2.69% - -
bottleneck: signup_completed_to_trial_started (-20.0% relative, T16)
```

Conversion from signup to trial start fell from 25.0% to 20.0%, a relative change of -20.0%, and both periods meet T16. Other steps moved less than the T16 fall. Step `trial_started_to_paid` reads as `stable` only when both periods have matured under T02. Recommendation: have the product owner review the screen between signup and trial start, and route to `paywall-offer-review-app-ads`.

## Common failure modes

- Comparing periods of unequal length.
- Counting events where unique users belong.
- Blaming the last step because it has the lowest rate.
- Ranking a step with too few users.
- Crediting a fall to ads when a release shipped the same day.

## Route to next

Paywall: `paywall-offer-review-app-ads`. Campaign quality: `install-to-paid-by-campaign-app-ads`. Promise: `ad-to-store-promise-match-app-ads`. Retention: `day-7-retention-by-campaign-app-ads`.

## Guardrails

- Never change a live account, budget, bid, tag, page, price, or form.
- Never invent numbers. Missing data becomes `needs_data`.
- End in an approval-ready recommendation for a named human decision.
- Never rank a step that fails T16.
- Never present a funnel step as a cause without a release or campaign check.
- Never request or echo names, emails, or phone numbers. Ask for them removed before per-customer rows are pasted.
- If the product is not a mobile app (web-only SaaS, ecommerce, or lead-gen), say so and stop.
