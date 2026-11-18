---
name: meta-app-events-check-app-ads
description: Checks that Meta Ads receives the right in-app events from a mobile app, comparing the Events Manager count of each event with the backend count using count_check.py and T08, and reading event names, duplicate sends, and learning volume against T13. Use when someone types "check our Meta app events", "Events Manager shows the wrong purchase count", "is Meta getting our purchase event", or "Meta app event setup". Not for Google conversion actions; use bid-event-picker-app-ads.
---

# Meta App Events Check

## Use this skill when

Meta Ads Manager reports purchases or trials that do not match the backend, or an ad set stalls in learning. This skill compares the Events Manager count of each event with the backend count (T08), looks for duplicate sends from the app SDK and the Conversions API, and checks that the event an ad set bids toward has enough volume (T13).

Common requests:

- "Check our Meta app events."
- "Events Manager shows the wrong purchase count."
- "Is Meta getting our purchase event?"
- "Meta app event setup review before we launch."

Send these jobs to another skill:

- Events sent to the MMP or Firebase: `in-app-event-audit-app-ads`.
- Choosing a bid event: `bid-event-picker-app-ads`.
- iOS conversion values: `skadnetwork-conversion-value-check-app-ads`.
- Creative performance: `meta-creative-fatigue-check-app-ads`.

## Required input

Work from pasted exports and screenshots. No live account access is needed. If an input is missing, stop that finding, name the missing input, return `needs_data`, and do not estimate. A count below a volume floor returns `needs_data` (T01).

### Required

- CSV with columns `event`, `sdk_count`, `backend_count`. For this skill `sdk_count` is the count Events Manager shows for the event. `backend_count` comes from your own database for the same dates and time zone.
- Screenshot of the Events Manager overview and event list for the app.
- Which event each ad set bids toward.

### Optional

- Screenshot of the Diagnostics tab.
- Whether the Conversions API is connected alongside the app SDK, and whether events share an event ID for deduplication.

Export route:

1. In Events Manager, select the app and capture the event list and counts for the date range.
2. From the backend, count the same actions for the same range.
3. Build the CSV from the template.

See `../app-ads-shared/references/getting-your-data.md`.

## Analysis workflow

Read `../app-ads-shared/references/thresholds.md` before step 1.

1. Match dates and time zone between Events Manager and the backend. A mismatch is `needs_data`.
2. List the events Meta receives and map each name to a standard event or a custom event. One action must not arrive under two names.
3. Run the helper:
   `python3 "<skill-dir>/../app-ads-shared/scripts/count_check.py" "<absolute path to your events CSV>" --events`
4. Read each ratio against T08. A purchase ratio above the band with both the SDK and the Conversions API connected points to missing deduplication.
5. An event under the T01 floor is `insufficient_volume` and returns `needs_data`.
6. For each ad set, read the bid event's events per 7 days since the last significant edit against T13. Below it, the ad set may stay in learning.
7. On iOS, note that some events are modelled or limited. Read the gap as `possible` modelling, not as an error, and tag it `hypothesis` (T25 uses the same rule).
8. Fill the decision table and name which event each ad set should bid toward.

## Decision rules

Thresholds live in `../app-ads-shared/references/thresholds.md`.

Script contract: see `in-app-event-audit-app-ads`. Input is the CSV and `--events`. Output columns are `event`, `sdk_count`, `backend_count`, `sdk_to_backend`, `T08_label`, and an `event_rule` line.

| Label | Meaning | Verdict | Next step |
|---|---|---|---|
| `within_band` | Ratio inside T08 | `confirmed` as arithmetic | Eligible as a bid event if T13 volume allows |
| `over_counting` | Meta count above the T08 band | `likely` duplicate sends | Check event ID deduplication between SDK and server |
| `under_counting` | Meta count below the T08 band | `likely` lost events | Check consent, SDK version, and iOS limits |
| `insufficient_volume` | Smaller count under T01 | `needs_data` | Widen the dates |

| Pattern | Verdict | Next step |
|---|---|---|
| SDK and Conversions API both on, no shared event ID | `likely` duplicate counts | Add the shared ID, then re-check |
| Bid event under T13 per ad set | `possible` stuck learning | `bid-event-picker-app-ads` for a shallower event |
| One action under two event names | `confirmed` from the event list | Pick one name and retire the other |

## Output format

Use labels and tags from `../app-ads-shared/references/output-standard.md`.

```markdown
## Meta app events: [app], [dates], [time zone]
Sources: Events Manager against [backend source]
Command run: [exact command]

### Per event
| Event | Events Manager | Backend | Ratio | Label | Ad sets bidding toward it |
|---|---|---|---|---|---|

### Decision table
| Finding | Evidence | Verdict | Severity | Confidence | Business impact | Next step |
|---|---|---|---|---|---|---|

### Data gaps
[missing inputs and the verdict each would firm up]
```

## Practical example

Illustrative, hand-built: numbers come from the Google sample file `examples/data/event_counts.csv`, read as Events Manager against backend counts. Block below: excerpt of the helper output, not every row of the file.

```text
event sdk_count backend_count sdk_to_backend T08_label
signup_completed 5200 5100 1.02 within_band
trial_started 1500 1450 1.03 within_band
purchase 420 300 1.40 over_counting
```

Purchase shows 420 in Events Manager against 300 in the backend, a ratio of 1.40, outside T08. If both the SDK and the Conversions API are connected without a shared event ID, duplicate counting is the likely cause. Trial started is inside the band. In the synthetic sample `bid_events.csv`, trial started has 350.0 events per 7 days across the account (1500 in 30 days). That figure is invented sample data, not a platform number. It is 175.0 per ad set when two ad sets share it (`bid_event.py --splits 2`), above T13. T13 is unverified platform guidance, so this is `possible` at most: trust the learning status Ads Manager shows for each ad set. Recommendation: add event ID deduplication to purchase, and let ad sets bid toward trial started meanwhile.

## Common failure modes

- Comparing Events Manager with the MMP and calling the gap an error.
- Sending the same purchase from the SDK and the server with no event ID.
- Using a custom event name where a standard event exists.
- Bidding toward an event that cannot reach the T13 volume.
- Reading iOS gaps as exact.

## Route to next

Event accuracy: `in-app-event-audit-app-ads`. Bid event: `bid-event-picker-app-ads`. Creative: `meta-creative-fatigue-check-app-ads`.

## Guardrails

- Never change a live account, budget, bid, tag, page, price, or form.
- Never invent numbers. Missing data becomes `needs_data`.
- End in an approval-ready recommendation for a named human decision.
- Never treat Events Manager as the source of truth over the backend.
- Never present an `insufficient_volume` line as a finding.
- Never request or echo names, emails, or phone numbers. Ask for them removed before per-customer rows are pasted.
- If the product is not a mobile app (web-only SaaS, ecommerce, or lead-gen), say so and stop.
