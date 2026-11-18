---
name: store-listing-review-app-ads
description: Reviews the App Store and Google Play listing text and screenshots of a mobile app against what paid traffic needs to see in the first seconds, from pasted listing text and screenshot captions, with a checklist and no scoring. Use when someone types "review our store listing", "does the app store page convert", "screenshots and title review", or "improve our store page". Not for matching one ad to the page; use ad-to-store-promise-match-app-ads.
---

# Store Listing Review

## Use this skill when

Paid installs land on the store page, and the page decides whether they install. This skill reads the pasted listing text and the screenshot captions for what a first-time visitor can learn in a few seconds. It is a checklist. It has no conversion rate, and it never promises one.

Common requests:

- "Review our store listing."
- "Does the app store page convert? What is weak?"
- "Screenshots and title review for iOS and Google Play."
- "Improve our store page before we raise spend."

Send these jobs to another skill:

- One ad against the page: `ad-to-store-promise-match-app-ads`.
- What happens after install: `onboarding-drop-off-finder-app-ads`.
- Paywall: `paywall-offer-review-app-ads`.
- Link from the ad: `deep-link-check-app-ads`.

## Required input

Work from pasted exports and screenshots. No live account access is needed. If an input is missing, stop that finding, name the missing input, return `needs_data`, and do not estimate. A count below a volume floor returns `needs_data` (T01). A listing review is a text check, so T01 does not apply to it.

### Required

- For iOS: app name, subtitle, the first lines of the description, and the text on each screenshot in order.
- For Google Play: app name, short description, the first lines of the long description, and the text on each screenshot in order.
- One-line offer paid ads make to this audience.

### Optional

- Ratings and review count as shown, and the latest review themes.
- A store-listing conversion export, only as context.

Export route:

1. Copy the text from each store page as a visitor sees it.
2. Write the screenshot captions in order, and note anything an image shows without words.
3. Paste both platforms into the review.

See `../app-ads-shared/references/getting-your-data.md`.

## Analysis workflow

Read `../app-ads-shared/references/thresholds.md` before step 1.

1. State the audience, the main job the app does for them, and the paid offer. Missing audience or offer is `needs_data`.
2. Check the name and the subtitle or short description. A visitor should learn what the app does and for whom, in plain words.
3. Check the first two lines of the long description, because many visitors read nothing more.
4. Read the first three screenshots in order. Each should show one outcome, and the first should show the main one (T28 uses the same first three).
5. Check price and trial wording against the paywall. A visitor should not meet a surprise price.
6. Check that iOS and Google Play tell the same story, unless the product differs.
7. Check claims: every claim must be something the app does today.
8. Fill the decision table. Rewrite lines are suggestions for approval, not publishing. When ads promise something the main page does not lead with, suggest an iOS Custom Product Page or a Google Play custom store listing for that campaign, and check the current options in the store console.

## Decision rules

Thresholds live in `../app-ads-shared/references/thresholds.md`.

Checklist contract: input is pasted text. No helper runs. Each check is `present`, `weak`, or `missing`, from what you can quote.

| Check | `present` when | Verdict if `weak` or `missing` |
|---|---|---|
| What the app does | Name or subtitle says it in plain words | `likely` visitors miss the point |
| Who it is for | Audience is named in the first lines | `possible` |
| Outcome in screenshot 1 | First screenshot shows the main outcome | `likely` |
| Proof or social signal | Ratings, numbers, or a credible mention, as supplied | `possible` |
| Price and trial clarity | Wording matches the paywall | `confirmed` if the texts differ |
| Cross-store consistency | iOS and Google Play tell the same story | `possible` |
| Claims the app cannot back | None found | `confirmed` if one is found |

| Pattern | Verdict | Next step |
|---|---|---|
| Ads promise one thing, page leads with another | `likely` | `ad-to-store-promise-match-app-ads` |
| Page is strong, installs do not pay | `possible` | `install-to-paid-by-campaign-app-ads` |
| Screenshots are feature lists with no outcome | `likely` | Propose a caption rewrite for approval, or a custom page for the campaign |

## Output format

Use labels and tags from `../app-ads-shared/references/output-standard.md`.

```markdown
## Store listing review: [app], [stores], [date]
Audience: [text] | Paid offer: [text]
Evidence: page_text, [screenshots]

### Checklist
| Check | iOS | Google Play | Evidence quote |
|---|---|---|---|

### Decision table
| Finding | Evidence | Verdict | Severity | Confidence | Business impact | Next step |
|---|---|---|---|---|---|---|

### Suggested rewrites (for approval)
[one line each, tied to a finding]

### Data gaps
[missing inputs and the verdict each would firm up]
```

## Practical example

Illustrative only: this listing is invented to show the shape. It is not data from a real app.

```text
Name: FitPlan: Workouts
Subtitle: Get fit
Screenshot 1: "Welcome to FitPlan"
Screenshot 2: "10 workout types"
Screenshot 3: "Track your progress"
Paid offer: 15-minute home workouts for busy parents
```

Subtitle says "Get fit", so it names neither the 15-minute format nor the audience. Screenshot 1 is a welcome line and shows no outcome. Screenshot 2 is a feature count. So the `what the app does` check is `weak`, the `outcome in screenshot 1` check is `missing`, and the paid offer is not on the page, which is `likely` to lose visitors. Recommendation: propose a subtitle and screenshot 1 caption that carry the 15-minute home workout offer, then route to `ad-to-store-promise-match-app-ads`.

## Common failure modes

- Rewriting the page without knowing the paid offer.
- Judging a page from the icon alone.
- Treating a rating as a conversion rate.
- Making iOS and Google Play identical when the product differs.
- Adding claims the app cannot back.

## Route to next

Promise match: `ad-to-store-promise-match-app-ads`. Paywall: `paywall-offer-review-app-ads`. Onboarding: `onboarding-drop-off-finder-app-ads`. Links: `deep-link-check-app-ads`.

## Guardrails

- Never change a live account, budget, bid, tag, page, price, or form.
- Never invent numbers. Missing data becomes `needs_data`.
- End in an approval-ready recommendation for a named human decision.
- Never promise a conversion lift from a rewrite.
- Never state a store limit from memory.
- Never request or echo names, emails, or phone numbers. Ask for them removed before per-customer rows are pasted.
- If the product is not a mobile app (web-only SaaS, ecommerce, or lead-gen), say so and stop.
