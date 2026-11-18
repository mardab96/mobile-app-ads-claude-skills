---
name: ad-to-store-promise-match-app-ads
description: Checks that the promise in a Google Ads or Meta Ads ad for a mobile app shows up on the App Store or Google Play listing where a visitor will see it, from pasted ad text and listing text, using the placement rule in T28. Use when someone types "does the ad match the store page", "ad to store promise", "message match between ad and listing", or "the ad says one thing and the store says another". Not for the listing alone; use store-listing-review-app-ads.
---

# Ad to Store Promise Match

## Use this skill when

An ad promises something and the store page says something else. Installs rise, payments do not, and the weak campaigns are the ones whose ads promise a different thing. This skill takes one promise per ad and checks whether the visitor meets it in the name, the subtitle or short description, the first two description lines, and one of the first three screenshots (T28).

Common requests:

- "Does the ad match the store page?"
- "Ad to store promise check for the new Meta video."
- "Message match between the ad and the listing."
- "The ad says one thing and the store says another."

Send these jobs to another skill:

- Listing on its own: `store-listing-review-app-ads`.
- Which campaigns send weak installs: `install-to-paid-by-campaign-app-ads`.
- Screen after the tap: `deep-link-check-app-ads`.
- Creative wear-out: `meta-creative-fatigue-check-app-ads`.

## Required input

Work from pasted exports and screenshots. No live account access is needed. If an input is missing, stop that finding, name the missing input, return `needs_data`, and do not estimate. A count below a volume floor returns `needs_data` (T01). A promise match is a text check, so T01 does not apply to it.

### Required

- Ad text as shown: headline, description or primary text, and the offer, for each ad under review. For video, the spoken or captioned promise.
- Listing text for the platform the ad sends people to: name, subtitle or short description, first description lines, and screenshot captions in order.
- Which campaign each ad runs in.

### Optional

- Install-to-paid and Day 7 retention by campaign, to rank which mismatch to fix first.

Export route:

1. In Google Ads, export the asset report for the app campaign. In Ads Manager, copy the ad text.
2. Copy the store page text as a visitor sees it.
3. Paste both into the review.

See `../app-ads-shared/references/getting-your-data.md`.

## Analysis workflow

Read `../app-ads-shared/references/thresholds.md` before step 1.

1. Write each ad's promise as one plain sentence: who it is for and what they get. An ad with no clear promise is `needs_data`.
2. Search the name and the subtitle or short description for that promise (T28).
3. Search the first two lines of the long description.
4. Search the first three screenshots in order. A match needs the promise in at least one of them (T28).
5. Label the match: `match` when it meets T28, `weak_match` when it appears but does not meet T28 (in one of the two places only, or only deeper in the listing), `missing` when it is absent.
6. Check the price and trial wording in the ad against the listing and the paywall.
7. If you have campaign results, put the mismatches in order of the campaigns with the weakest install-to-paid (T03) or Day 7 retention (T05).
8. Fill the decision table. Changing the ad or the listing is an approval-ready action. When a promise is `missing`, name the lower-risk route as well: an iOS Custom Product Page or a Google Play custom store listing that carries the promise, so the main listing stays as it is. Check the current options in the store console.

## Decision rules

Thresholds live in `../app-ads-shared/references/thresholds.md`.

Checklist contract: input is pasted text. No helper runs. A promise is `match`, `weak_match`, or `missing` under T28.

| Label | Meaning | Verdict | Next step |
|---|---|---|---|
| `match` | In the text placements and in a first-three screenshot | `confirmed` from the quoted text | No change on this evidence |
| `weak_match` | Present, but not in both T28 places, or only deeper in the listing | `likely` visitors will not see it | Move the promise up, or change the ad |
| `missing` | Absent from the listing | `confirmed` from the quoted text | Change the ad or the listing for approval |
| `needs_data` | Ad text, listing text, or screenshots not supplied | `needs_data` | Name the missing item |

| Pattern | Verdict | Next step |
|---|---|---|
| `missing` and weak install-to-paid | `likely` the mismatch costs paying users | Fix first, then re-read after a clean period |
| Ad offers a trial, listing shows a price only | `confirmed` mismatch | Align the wording with the paywall |
| `match` but weak retention | `possible` the product misses the promise | `onboarding-drop-off-finder-app-ads` |

## Output format

Use labels and tags from `../app-ads-shared/references/output-standard.md`.

```markdown
## Ad to store promise match: [app], [platform], [date]
Evidence: page_text, [ad text source]

### Promise by ad
| Ad | Campaign | Promise | Name or subtitle | First two lines | Screenshot 1 to 3 | Label |
|---|---|---|---|---|---|---|

### Decision table
| Finding | Evidence | Verdict | Severity | Confidence | Business impact | Next step |
|---|---|---|---|---|---|---|

### Data gaps
[missing inputs and the verdict each would firm up]
```

## Practical example

Illustrative only: this ad and listing are invented to show the shape. They are not data from a real app.

```text
Ad promise: free 7-day trial of a 15-minute home workout plan
Name: FitPlan: Workouts
Subtitle: Get fit
First two lines: Welcome to FitPlan. Millions of workouts.
Screenshots 1 to 3: Welcome; 10 workout types; Track your progress
```

Nothing in the name, the subtitle, the first two lines, or the first three screenshots mentions the trial or the 15-minute format. So the label is `missing`. Visitors who tapped for a free trial of short workouts meet a generic page. No install-to-paid data is in this example, so a weak rate is only `possible` for this campaign. Recommendation: for approval, test an iOS Custom Product Page or a Google Play custom store listing that carries the offer in the subtitle and screenshot 1, then read install-to-paid for the campaign after a clean period.

## Common failure modes

- Checking the ad against the long description only.
- Writing a promise with no audience.
- Matching the ad to a listing for the wrong platform.
- Fixing the page and leaving the ad's price wording unchanged.
- Judging a promise on one screenshot beyond the first three.

## Route to next

Listing review: `store-listing-review-app-ads`. Campaign quality: `install-to-paid-by-campaign-app-ads`. Onboarding: `onboarding-drop-off-finder-app-ads`. Creative: `meta-creative-fatigue-check-app-ads`.

## Guardrails

- Never change a live account, budget, bid, tag, page, price, or form.
- Never invent numbers. Missing data becomes `needs_data`.
- End in an approval-ready recommendation for a named human decision.
- Never call a promise matched from a placement outside T28.
- Never promise that a fix improves paid rates.
- Never request or echo names, emails, or phone numbers. Ask for them removed before per-customer rows are pasted.
- If the product is not a mobile app (web-only SaaS, ecommerce, or lead-gen), say so and stop.
