---
name: in-app-event-audit-app-ads
description: Audits the in-app events a mobile app sends to its MMP, Firebase, Google Ads, and Meta, comparing the SDK count of each event with the backend count using count_check.py and T08, and checking names, duplicates, and revenue values. Use when someone types "audit our in-app events", "is the purchase event firing twice", "are our events counted right", or "which events do we track". Not for a count gap between ad platform and store; use ad-platform-vs-store-count-check-app-ads.
---

# In-App Event Audit

## Use this skill when

A buyer bids on in-app events and does not trust the counts. This skill compares each event's SDK count with the backend count for the same dates (T08), then checks names, funnel order, firing rules, and revenue values from a pasted event list. Treat the backend count as the source of truth.

Common requests:

- "Audit our in-app events."
- "Is the purchase event firing twice?"
- "Are our events counted right?"
- "Which events do we track, and which ones can we bid on?"

Send these jobs to another skill:

- Install and paying counts across ad platform, MMP, and store: `ad-platform-vs-store-count-check-app-ads`.
- Meta-specific event setup: `meta-app-events-check-app-ads`.
- Which event to bid toward: `bid-event-picker-app-ads`.
- iOS conversion values: `skadnetwork-conversion-value-check-app-ads`.

## Required input

Work from pasted exports and screenshots. No live account access is needed. If an input is missing, stop that finding, name the missing input, return `needs_data`, and do not estimate. A count below a volume floor returns `needs_data` (T01).

### Required

- CSV with columns `event`, `sdk_count`, `backend_count`. One row per event for identical dates and time zone. Take the backend count from your own database or the store.
- Event list screenshot or text from Firebase or the MMP, with the event names in funnel order.
- Date range and time zone.

### Optional

- Rule that fires each event, in plain words, written by whoever built it.
- Revenue and currency parameters on purchase events.

Export route:

1. In Firebase or the MMP, export the event counts by event name for the date range.
2. From your backend, count the same actions for the same range.
3. Build the CSV from the template.

See `../app-ads-shared/references/getting-your-data.md`.

## Analysis workflow

Read `../app-ads-shared/references/thresholds.md` before step 1.

1. Align the dates and the time zone between the SDK export and the backend count. A mismatch is `needs_data`.
2. List every event in funnel order and mark the ones a campaign bids toward.
3. Run the helper:
   `python3 "<skill-dir>/../app-ads-shared/scripts/count_check.py" "<absolute path to your events CSV>" --events`
4. Read each event's SDK-to-backend ratio against T08. `over_counting` points to duplicate sends. `under_counting` points to lost events.
5. An event whose smaller count is under the T01 floor is `insufficient_volume` and returns `needs_data`.
6. For each event outside T08, trace the firing path: where in the code the event fires, whether it fires on a retry or a restore, and whether a server event duplicates the SDK event.
7. Check names and revenue values: one name per action, the same name on iOS and Android, a currency on every revenue event.
8. Fill the decision table. Put events that bid toward conversions first.

## Decision rules

Thresholds live in `../app-ads-shared/references/thresholds.md`.

Script contract: input is the CSV and the `--events` flag. Required columns are `event`, `sdk_count`, `backend_count`. Output columns are `event`, `sdk_count`, `backend_count`, `sdk_to_backend`, `T08_label`, and an `event_rule` line.

| Label | Meaning | Verdict | Next step |
|---|---|---|---|
| `within_band` | Ratio inside T08 | `confirmed` as arithmetic | Eligible as a bid event if volume allows |
| `over_counting` | SDK count above the T08 band | `likely` duplicate sends | Trace retries, restores, and SDK plus server sends |
| `under_counting` | SDK count below the T08 band | `likely` lost events | Trace consent, offline queue, and SDK version |
| `insufficient_volume` | Smaller count under T01 | `needs_data` | Widen the dates |

| Pattern | Verdict | Next step |
|---|---|---|
| Purchase event over-counts | `likely`; revenue and bids are inflated | Fix before any bid change |
| Event name differs on iOS and Android | `confirmed` from the event list | Rename, then re-audit |
| Revenue event has no currency | `confirmed` | Add the currency parameter |
| Bid event is under-counting | `likely` | `bid-event-picker-app-ads` after the fix |

## Output format

Use labels and tags from `../app-ads-shared/references/output-standard.md`.

```markdown
## In-app event audit: [app], [dates], [time zone]
Sources: [SDK source] against [backend source]
Command run: [exact command]

### Per event
| Event | SDK | Backend | Ratio | Label | Bid event for |
|---|---|---|---|---|---|

### Decision table
| Finding | Evidence | Verdict | Severity | Confidence | Business impact | Next step |
|---|---|---|---|---|---|---|

### Data gaps
[missing inputs and the verdict each would firm up]
```

## Practical example

Illustrative only: numbers come from the synthetic sample `examples/data/event_counts.csv`. Block below: excerpt of the helper output, not every row of the file.

```text
event sdk_count backend_count sdk_to_backend T08_label
onboarding_complete 3900 5200 0.75 under_counting
trial_started 1500 1450 1.03 within_band
purchase 420 300 1.40 over_counting
purchase_restored 12 12 1.00 insufficient_volume
```

Purchase shows 420 in the SDK against 300 in the backend, a ratio of 1.40, outside T08, so duplicates are likely. Onboarding under-counts at 0.75. Trial started is inside the band. Restored purchase has 12 events, under T01, so it returns `needs_data`. Recommendation: fix the purchase event before any campaign bids toward it, and trace onboarding.

## Common failure modes

- Trusting the SDK count when the backend disagrees.
- Auditing one platform and calling the event verified.
- Comparing counts from different time zones.
- Counting a restored purchase as a new purchase.
- Bidding toward an event that over-counts.

## Route to next

Counts across tools: `ad-platform-vs-store-count-check-app-ads`. Meta setup: `meta-app-events-check-app-ads`. Bid event: `bid-event-picker-app-ads`.

## Guardrails

- Never change a live account, budget, bid, tag, page, price, or form.
- Never invent numbers. Missing data becomes `needs_data`.
- End in an approval-ready recommendation for a named human decision.
- Never treat the SDK count as truth when the backend count disagrees.
- Never present an `insufficient_volume` line as a finding.
- Never request or echo names, emails, or phone numbers. Ask for them removed before per-customer rows are pasted.
- If the product is not a mobile app (web-only SaaS, ecommerce, or lead-gen), say so and stop.
