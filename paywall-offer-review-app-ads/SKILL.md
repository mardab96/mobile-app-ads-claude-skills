---
name: paywall-offer-review-app-ads
description: Reviews the paywall text, prices, trial wording, and plan layout of a mobile app against what a paid visitor needs to say yes, from a pasted screenshot or text, with a checklist and no scoring, and ties it to the install-to-paid evidence. Use when someone types "review our paywall", "paywall offer check", "trial offer not converting", or "is our subscription offer clear". Not for the steps before the paywall; use onboarding-drop-off-finder-app-ads.
---

# Paywall Offer Review

## Use this skill when

Users reach the paywall and do not start the trial or pay. This skill reads the paywall text as a first-time paid visitor would. It checks that the price, the trial, the renewal, and the benefit are clear and match the ad and the listing. It is a checklist, and it never promises a conversion lift. Test results need their own export.

Common requests:

- "Review our paywall."
- "Paywall offer check before we scale."
- "The trial offer is not converting."
- "Is our subscription offer clear?"

Send these jobs to another skill:

- Steps before the paywall: `onboarding-drop-off-finder-app-ads`.
- Ad promise against the store: `ad-to-store-promise-match-app-ads`.
- Install-to-paid by campaign: `install-to-paid-by-campaign-app-ads`.
- Listing: `store-listing-review-app-ads`.

## Required input

Work from pasted exports and screenshots. No live account access is needed. If an input is missing, stop that finding, name the missing input, return `needs_data`, and do not estimate. A count below a volume floor returns `needs_data` (T01). A paywall review is a text check, so T01 does not apply to the checklist.

### Required

- A screenshot or the full text of each paywall variant: headline, benefits, plans, prices, trial wording, renewal wording, button text, and the dismiss and restore options.
- Offer the ad makes, in one line.
- Whether a free trial exists, and how long it lasts.

### Optional

- Install-to-paid by campaign from `install-to-paid-by-campaign-app-ads`.
- Step conversion into the paywall and out of it, from `onboarding-drop-off-finder-app-ads`.

Export route:

1. Capture each paywall variant as users see it, on iOS and Android.
2. Paste the visible text next to each screenshot.
3. Add the matured install-to-paid result, if you have it.

See `../app-ads-shared/references/getting-your-data.md`.

## Analysis workflow

Read `../app-ads-shared/references/thresholds.md` before step 1.

1. State who reaches this paywall and what the ad promised them. An unknown audience is `needs_data`.
2. Check that the headline names the benefit in plain words.
3. Check the price: the amount, the billing period, and what is charged after any trial, all visible without scrolling.
4. Check the trial wording: its length, when it ends, and how to cancel.
5. Check that the plans are easy to compare, and that the default choice is stated.
6. Check the way out: a visible dismiss option and a restore purchase option.
7. Check the offer against the ad and the listing. A trial in the ad and none on the paywall is a mismatch (see `ad-to-store-promise-match-app-ads`).
8. When you have the matured install-to-paid by campaign (T02, T03), say which campaigns reach the paywall and do not pay. Fill the decision table. Store policy wording on subscriptions is not checked here: read each store's own guidelines before shipping a change.

## Decision rules

Thresholds live in `../app-ads-shared/references/thresholds.md`.

Checklist contract: input is pasted text or a screenshot. No helper runs. Each check is `present`, `weak`, or `missing`, from what you can quote.

| Check | `present` when | Verdict if `weak` or `missing` |
|---|---|---|
| Benefit headline | A plain benefit is stated | `likely` visitors do not see why to pay |
| Price clarity | Amount and period are visible together, from the full-screen capture; a cropped screenshot is `needs_data` | `confirmed` if hidden or split |
| Trial and renewal wording | Length, end, and renewal are stated | `confirmed` if absent |
| Plan comparison | Plans are comparable at a glance | `possible` |
| Exit and restore | Dismiss and restore are visible | `confirmed` if absent |
| Match with the ad | Ad's offer appears here | `confirmed` mismatch if not |

| Pattern | Verdict | Next step |
|---|---|---|
| Strong text, weak install-to-paid on one campaign | `possible` | `ad-to-store-promise-match-app-ads` |
| Price appears only after the button press | `confirmed` | Propose showing it on the paywall for approval |
| Paywall is clear and a step before it fails (T16) | `likely` the flow before it | `onboarding-drop-off-finder-app-ads` |

## Output format

Use labels and tags from `../app-ads-shared/references/output-standard.md`.

```markdown
## Paywall review: [app], [variant], [platform], [date]
Offer in the ad: [text] | Trial: [length or none]
Evidence: screenshot, page_text

### Checklist
| Check | Label | Quote |
|---|---|---|

### Decision table
| Finding | Evidence | Verdict | Severity | Confidence | Business impact | Next step |
|---|---|---|---|---|---|---|

### Suggested changes (for approval)
[one line each, tied to a finding]

### Data gaps
[missing inputs and the verdict each would firm up]
```

## Practical example

Illustrative only: this paywall is invented to show the shape. It is not data from a real app.

```text
Headline: Get FitPlan Pro
Plans: Monthly; Yearly (best value)
Button: Continue
Trial text: none
Ad offer: free 7-day trial
```

Headline names a product tier and no benefit, so the check is `weak`. Paywall shows no trial and no price next to the button, while the ad offered a free 7-day trial. That mismatch is `confirmed`. Recommendation: for approval, add the benefit, the trial length, the price after the trial, and a restore option, then route the ad offer to `ad-to-store-promise-match-app-ads`.

## Common failure modes

- Judging a paywall without knowing what the ad promised.
- Reading one variant and assuming the others match.
- Hiding the renewal price and calling it clean.
- Treating a checklist pass as a conversion result.
- Testing several changes at once and learning nothing.

## Route to next

Steps before the paywall: `onboarding-drop-off-finder-app-ads`. Promise: `ad-to-store-promise-match-app-ads`. Campaign quality: `install-to-paid-by-campaign-app-ads`. Listing: `store-listing-review-app-ads`.

## Guardrails

- Never change a live account, budget, bid, tag, page, price, or form.
- Never invent numbers. Missing data becomes `needs_data`.
- End in an approval-ready recommendation for a named human decision.
- Never promise a conversion lift from a wording change.
- Never state a store subscription rule from memory.
- Never request or echo names, emails, or phone numbers. Ask for them removed before per-customer rows are pasted.
- If the product is not a mobile app (web-only SaaS, ecommerce, or lead-gen), say so and stop.
