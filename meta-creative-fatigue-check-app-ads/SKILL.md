---
name: meta-creative-fatigue-check-app-ads
description: Flags Meta Ads creatives for a mobile app that may be wearing out, by comparing two weekly windows of daily impressions, clicks, and frequency per ad with the fatigue.py helper and the T14 rule. Use when someone types "are my Meta app ads fatigued", "creative fatigue", "frequency is rising and CTR is falling", or "should we refresh Meta app creative". Not for Google assets; use google-app-asset-review-app-ads.
---

# Meta Creative Fatigue Check

## Use this skill when

A Meta app campaign slows and a buyer suspects the creative. This skill compares two weekly windows for each ad. An ad is a fatigue candidate when frequency rose and click-through fell together, and both windows have enough impressions (T14). A candidate is a prompt to review the ad, not a verdict.

Common requests:

- "Are my Meta app ads fatigued?"
- "Creative fatigue check for the last two weeks."
- "Frequency is rising and CTR is falling."
- "Should we refresh Meta app creative?"

Send these jobs to another skill:

- Google asset review: `google-app-asset-review-app-ads`.
- Ad against store promise: `ad-to-store-promise-match-app-ads`.
- Event and learning setup: `meta-app-events-check-app-ads`.
- A budget decision: `scale-or-hold-decision-app-ads`.

## Required input

Work from pasted exports and screenshots. No live account access is needed. If an input is missing, stop that finding, name the missing input, return `needs_data`, and do not estimate. A count below a volume floor returns `needs_data` (T01). Impression counts follow T14, not T01.

### Required

- CSV with columns `date`, `ad`, `impressions`, `clicks`, `frequency`. One row per ad per day, covering the two windows in T14 with no missing days.
- Ad set and audience size of each ad, in a short note.
- Log of edits, budget changes, and new ads in the two windows.

### Optional

- Cost per install and cost per paying user per ad from your MMP.
- Window-level frequency from Ads Manager for each candidate.

Export route:

1. In Ads Manager, use the Breakdowns menu, **By time**, **Day**, at ad level.
2. Add impressions, link clicks, and frequency, then export.
3. Build the CSV from the template.

See `../app-ads-shared/references/getting-your-data.md`.

## Analysis workflow

Read `../app-ads-shared/references/thresholds.md` before step 1.

1. State the two windows and check for gaps in the daily rows. Missing days are `needs_data`.
2. Check the edit log. A new ad, a budget change, or an audience edit in the window can move frequency on its own.
3. Run the helper:
   `python3 "<skill-dir>/../app-ads-shared/scripts/fatigue.py" "<absolute path to your daily ads CSV>"`
4. Read each ad's impressions in both windows. An ad under the T14 floor is `insufficient_window` and returns `needs_data`.
5. Read click-through and frequency in both windows. A candidate needs both moves together (T14).
6. Confirm each candidate with the window-level frequency from Ads Manager. Daily-row frequency near 1.0 to 1.2 is normal.
7. Check audience size and seasonality before blaming the creative.
8. Fill the decision table. Pausing or replacing an ad is an approval-ready action, tied to T15 if budget moves with it.

## Decision rules

Thresholds live in `../app-ads-shared/references/thresholds.md`.

Script contract: input is the CSV and optional `--us-dates`. Required columns are `date`, `ad`, `impressions`, `clicks`, `frequency`. It uses the most recent days, as the two windows in T14. A missing day makes an ad `insufficient_window`. Output columns are `ad`, `prior_impr`, `recent_impr`, `prior_ctr`, `recent_ctr`, `prior_freq`, `recent_freq`, `T14_label`, after a `windows` line.

| Label | Meaning | Verdict | Next step |
|---|---|---|---|
| `fatigue_candidate` | Both windows meet T14 and frequency rose while CTR fell by the T14 amounts | `possible`, `likely` after window-level confirmation | Review the ad and plan a refresh |
| `no_signal` | Meets T14, no fatigue pattern | `confirmed` as arithmetic | Keep running |
| `insufficient_window` | Under the T14 impressions in a window | `needs_data` | Wait or widen the windows |

| Pattern | Verdict | Next step |
|---|---|---|
| Candidate and a recent audience edit | `possible` | Wait and read again after the T15 gap |
| Candidate and a rising cost per paying user | `likely` | Propose a refresh for approval |
| All ads fall together | `possible` a market or tracking cause | `ad-platform-vs-store-count-check-app-ads` |

## Output format

Use labels and tags from `../app-ads-shared/references/output-standard.md`.

```markdown
## Meta creative fatigue: [campaign], [two windows]
Evidence: ads_export, [Ads Manager window frequency]
Command run: [exact command]

### Per ad
| Ad | Impressions (prior, recent) | CTR (prior, recent) | Frequency (prior, recent) | Label |
|---|---|---|---|---|

### Decision table
| Finding | Evidence | Verdict | Severity | Confidence | Business impact | Next step |
|---|---|---|---|---|---|---|

### Data gaps
[missing inputs and the verdict each would firm up]
```

## Practical example

Illustrative only: numbers come from the synthetic sample `examples/data/fatigue_daily.csv`.

```text
windows: prior 2026-11-03..2026-11-09 recent 2026-11-10..2026-11-16
ad prior_impr recent_impr prior_ctr recent_ctr prior_freq recent_freq T14_label
video_pain_point_a 10500 10500 1.20% 0.80% 1.30 1.80 fatigue_candidate
carousel_features_b 14000 14000 1.20% 1.20% 1.25 1.27 no_signal
static_offer_c 1400 1400 1.50% 1.00% 1.10 1.30 insufficient_window
```

Video ad CTR fell from 1.20% to 0.80% while frequency rose from 1.30 to 1.80, and both windows pass the T14 impressions, so it is a fatigue candidate. Carousel shows no signal. Static also fell, but it has too few impressions in each window, so it returns `needs_data`. Recommendation: confirm the video ad's frequency in Ads Manager, then propose a fresh angle for approval.

## Common failure modes

- Reading daily frequency near 1.0 as high.
- Flagging an ad with too few impressions.
- Blaming creative when an audience edit reset delivery.
- Pausing a candidate with no replacement ready.
- Comparing ads from different audiences.

## Route to next

Google assets: `google-app-asset-review-app-ads`. Promise: `ad-to-store-promise-match-app-ads`. Events: `meta-app-events-check-app-ads`. Budget: `scale-or-hold-decision-app-ads`.

## Guardrails

- Never change a live account, budget, bid, tag, page, price, or form.
- Never invent numbers. Missing data becomes `needs_data`.
- End in an approval-ready recommendation for a named human decision.
- Never call an ad fatigued from one metric alone.
- Never act on a candidate before the window-level check.
- Never request or echo names, emails, or phone numbers. Ask for them removed before per-customer rows are pasted.
- If the product is not a mobile app (web-only SaaS, ecommerce, or lead-gen), say so and stop.
