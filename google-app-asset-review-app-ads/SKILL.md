---
name: google-app-asset-review-app-ads
description: Reviews the asset report export of a Google Ads app campaign for a mobile app, checking text asset minimums, image and video coverage, and which assets have earned a judgment, using T22, T23, and T24. Use when someone types "review our Google app assets", "which app campaign assets are weak", "asset report review", or "headlines and videos for app campaign". Not for Meta ads; use meta-creative-fatigue-check-app-ads.
---

# Google App Asset Review

## Use this skill when

A Google Ads app campaign builds its ads from assets: headlines, descriptions, images, and videos. Nobody can open the account from here, so this skill works from the asset report you export. It checks coverage against the minimums (T22, T23), and it judges an asset's rating only after it has had enough impressions and enough time (T24).

Common requests:

- "Review our Google app assets."
- "Which app campaign assets are weak?"
- "Asset report review before we add new creative."
- "Headlines and videos for the app campaign: what is missing?"

Send these jobs to another skill:

- Meta creative wear-out: `meta-creative-fatigue-check-app-ads`.
- Ad promise against the store: `ad-to-store-promise-match-app-ads`.
- Which event the campaign bids toward: `bid-event-picker-app-ads`.
- Campaign result: `cost-per-paying-user-app-ads`.

## Required input

Work from pasted exports and screenshots. No live account access is needed. If an input is missing, stop that finding, name the missing input, return `needs_data`, and do not estimate. A count below a volume floor returns `needs_data` (T01). Asset impressions follow T24, not T01.

### Required

- Asset report export for one app campaign: asset type, asset text or file name, performance rating as the report shows it, impressions, and the date the asset was added.
- Export date.
- Campaign goal: installs, in-app actions, or return on ad spend.

### Optional

- Cost per paying user for the campaign, from `cost-per-paying-user-app-ads`.
- A note on which assets are reused from the store listing.

Export route:

1. In Google Ads, open the app campaign and its asset report.
2. Show the performance rating, impressions, and asset type, and download the table.
3. Note the date each asset was added, because the report may not show it.

See `../app-ads-shared/references/getting-your-data.md`.

## Analysis workflow

Read `../app-ads-shared/references/thresholds.md` before step 1.

1. State the export date and the campaign goal.
2. Count the text assets. A campaign needs at least the T22 headlines and descriptions. Fewer is a finding.
3. Count images and videos. Below the T23 coverage is thin coverage. This pack does not state platform maximums, so read them in your account.
4. For each asset, check impressions and days running against T24. An asset below either line returns `needs_data` for its rating.
5. Read the rating of each judged asset as the report shows it. Group the lowest-rated judged assets by type.
6. Check variety: assets that say the same thing, and promises that are missing against `ad-to-store-promise-match-app-ads`.
7. Check that no asset makes a claim the app cannot back.
8. Fill the decision table. Replacing or adding assets is an approval-ready action. Never recommend removing an asset that has not earned a judgment.

## Decision rules

Thresholds live in `../app-ads-shared/references/thresholds.md`.

Checklist contract: input is the exported asset table. No helper runs. Coverage is read against T22 and T23, and each asset is `judged` or `not_judged` under T24.

| Result | Meaning | Verdict | Next step |
|---|---|---|---|
| `coverage_ok` | At least the T22 text assets and the T23 image and video coverage | `possible`, because T22 is unverified platform guidance | Check the minimums in the current Google Ads UI, then review variety |
| `thin_text` | Below the T22 minimum | `possible`, because T22 is unverified platform guidance | Check the minimum in the current Google Ads UI, then add text assets for approval |
| `thin_media` | Below the T23 coverage | `likely` limited creative variety | Add images or video for approval |
| `not_judged` | Asset under the T24 impressions or days | `needs_data` | Wait, and do not remove it |
| `judged_low` | Lowest rating, judged under T24 | `likely` a weak asset | Replace for approval |

| Pattern | Verdict | Next step |
|---|---|---|
| Many assets `not_judged` | `needs_data` | Read again after the T24 period |
| Several assets repeat one message | `possible` low variety | Add a different promise |
| Low-rated assets share one theme | `possible` that theme does not land | Propose a different angle |

## Output format

Use labels and tags from `../app-ads-shared/references/output-standard.md`.

```markdown
## Google app asset review: [campaign], goal [goal], as of [date]
Evidence: ads_export, [screenshots]

### Coverage
| Asset type | Count | Requirement | Result |
|---|---|---|---|

### Assets
| Asset | Type | Rating | Impressions | Days running | T24 status |
|---|---|---|---|---|---|

### Decision table
| Finding | Evidence | Verdict | Severity | Confidence | Business impact | Next step |
|---|---|---|---|---|---|---|

### Data gaps
[missing inputs and the verdict each would firm up]
```

## Practical example

Illustrative only: this report is invented to show the shape. It is not data from a real app.

```text
Text assets: 2 headlines, 1 description
Images: 2
Videos: 0
Headline "Get fit fast": 4300 impressions, 21 days, rating Low
Video: none uploaded
New headline "15-minute workouts": 310 impressions, 3 days, rating Pending
```

This campaign has exactly the T22 text minimum, fewer than the T23 images, and no video, so media coverage is thin. Headline "Get fit fast" has passed T24 and is rated low, so `judged_low` is `likely`. A new headline is under T24 and returns `needs_data`. Recommendation: for approval, add images and a video, replace the low headline with a different promise, and leave the new headline running.

## Common failure modes

- Removing an asset before it has had enough impressions.
- Adding many near-identical headlines.
- Reading a rating as a cost per paying user.
- Quoting a platform maximum from memory.
- Judging an asset from a different campaign.

## Route to next

Meta: `meta-creative-fatigue-check-app-ads`. Promise: `ad-to-store-promise-match-app-ads`. Bid event: `bid-event-picker-app-ads`. Campaign cost: `cost-per-paying-user-app-ads`.

## Guardrails

- Never change a live account, budget, bid, tag, page, price, or form.
- Never invent numbers. Missing data becomes `needs_data`.
- End in an approval-ready recommendation for a named human decision.
- Never judge an asset before T24 is met.
- Never state a platform limit that is not in the exported report or in `thresholds.md`.
- Never request or echo names, emails, or phone numbers. Ask for them removed before per-customer rows are pasted.
- If the product is not a mobile app (web-only SaaS, ecommerce, or lead-gen), say so and stop.
