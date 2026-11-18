---
name: deep-link-check-app-ads
description: Reads a pasted test log of an ad deep link on iOS and Android, with the app installed and not installed, and says whether each case lands on the intended screen, using the four-case matrix in T27. Use when someone types "do our deep links work", "deep link test", "ad opens the wrong screen", or "deferred deep link check" for a mobile app. Not for the store page text; use store-listing-review-app-ads.
---

# Deep Link Check

## Use this skill when

An ad for a mobile app opens the wrong screen, drops the user on the home page, or loses the campaign link. Nobody can test live accounts from here, so this skill reads a test log you fill in by hand on real devices. A link passes only when all four cases land on the intended screen (T27).

Common requests:

- "Do our deep links work?"
- "Deep link test results for the October ad."
- "The ad opens the wrong screen."
- "Deferred deep link check after the SDK update."

Send these jobs to another skill:

- Text and screenshots on the store page: `store-listing-review-app-ads`.
- Ad promise against the store page: `ad-to-store-promise-match-app-ads`.
- Campaign pass-through and install counts: `ad-platform-vs-store-count-check-app-ads`.
- Users who leave in onboarding: `onboarding-drop-off-finder-app-ads`.

## Required input

Work from pasted exports and screenshots. No live account access is needed. If an input is missing, stop that finding, name the missing input, return `needs_data`, and do not estimate. A count below a volume floor returns `needs_data` (T01). A deep link test is a case count, so T01 does not apply to it.

### Required

- A test log with one row per case: `case`, `os`, `app_installed`, `link`, `first_screen` (where the tap lands: the app screen when installed, the store when not), `after_open_screen` (the screen on the first open of the app, after the install when it was missing), `intended_screen`, `campaign_id_seen`.
- All four T27 cases: iOS installed, iOS not installed, Android installed, Android not installed.
- Exact link tested and its source ad.

### Optional

- Screen recordings or screenshots of each case.
- MMP link template and the app link or URL scheme configuration.

Export route:

1. Take a clean device for each case. For the not-installed case, remove the app first.
2. Tap the ad link, record where it lands, and open the app after the install.
3. Fill the log by hand, one row per case.

See `../app-ads-shared/references/getting-your-data.md`.

## Analysis workflow

Read `../app-ads-shared/references/thresholds.md` before step 1.

1. Confirm all four cases are in the log. A missing case is `needs_data` for the whole link, not a pass.
2. For each installed case, check that `first_screen` equals `intended_screen`.
3. For each not-installed case, check that `first_screen` is the store, and that `after_open_screen` equals `intended_screen` (T27).
4. Check that the campaign ID reached the app or the MMP in every case where the link is yours to control: a web-to-app link, a QR code, or an owned deep link. Google App campaigns and Meta app ads attribute through the MMP network integration, not through an install link, so a lost ID there is an integration question for the MMP (T17).
5. Check the fallback: what a user sees on a device with no app and no store, such as a desktop.
6. Group failures by cause: link format, app link or scheme setup, deferred link handling, or a redirect that strips parameters.
7. Name which case fails, the screen reached instead, and who can fix it.
8. Fill the decision table. A fixed link needs a new run of all four cases.

## Decision rules

Thresholds live in `../app-ads-shared/references/thresholds.md`.

Checklist contract: input is the pasted test log. No helper runs. Each case is `lands` or `fails`. A link is `pass` only when all four cases land on the intended screen (T27).

| Result | Meaning | Verdict | Next step |
|---|---|---|---|
| `pass` | All four cases land on the intended screen | `confirmed` for the tested device and app version | Re-test after each SDK or link change |
| `fail` | One or more cases miss the intended screen | `confirmed` for each failing case | Name the failing case and the screen reached |
| `incomplete` | Fewer than four cases logged | `needs_data` | Run the missing cases |
| `id_lost` | Campaign ID did not arrive in a landing case | `confirmed` from the log | Fix pass-through on owned links. For ad-network traffic, check the MMP network integration and mapping |

| Pattern | Verdict | Next step |
|---|---|---|
| Installed case fails, not-installed passes | `likely` app link or scheme setup | Check the link configuration |
| Not-installed case fails on first open | `likely` deferred link handling | Check the SDK deferred link callback |
| Lands on the home screen with no ID | `likely` a redirect strips parameters | Test the link without the tracking redirect |
| One OS fails | `confirmed` for that OS | Fix that OS only, then run all four again |

## Output format

Use labels and tags from `../app-ads-shared/references/output-standard.md`.

```markdown
## Deep link check: [app], [app version], link [link], tested [date]
Evidence: test_log, [screenshots if any]

### Cases
| Case | OS | App installed | First screen | After open screen | Intended | Result | Campaign ID seen |
|---|---|---|---|---|---|---|---|

### Decision table
| Finding | Evidence | Verdict | Severity | Confidence | Business impact | Next step |
|---|---|---|---|---|---|---|

### Data gaps
[cases not run and what each would settle]
```

## Practical example

Illustrative only: this log is invented to show the shape. It is not data from a real app.

```text
case os app_installed first_screen after_open_screen intended_screen result campaign_id_seen
1 ios yes onboarding onboarding onboarding lands yes
2 ios no store onboarding onboarding lands yes
3 android yes home screen home screen onboarding fails no
4 android no store home screen onboarding fails no
```

Both iOS cases land. Both Android cases reach the home screen and lose the campaign ID, so the link fails T27 on Android. If the ID is lost on a link you own, installs from it cannot be matched to the click. For ad-network traffic, a lost ID is an MMP integration question (T17). Recommendation: send the Android link configuration to the developer, then run all four cases again.

## Common failure modes

- Testing only one device and calling the link fine.
- Skipping the not-installed case, where most ad clicks land.
- Testing with a tracking redirect removed and then shipping the redirected link.
- Calling a link fixed after re-testing one case.
- Ignoring the campaign ID in the landing case.

## Route to next

Store page text: `store-listing-review-app-ads`. Promise match: `ad-to-store-promise-match-app-ads`. Counts: `ad-platform-vs-store-count-check-app-ads`. Onboarding: `onboarding-drop-off-finder-app-ads`.

## Guardrails

- Never change a live account, budget, bid, tag, page, price, or form.
- Never invent numbers. Missing data becomes `needs_data`.
- End in an approval-ready recommendation for a named human decision.
- Never call a link a pass from fewer than four cases.
- Never judge a link from a desktop browser test.
- Never request or echo names, emails, or phone numbers. Ask for them removed before per-customer rows are pasted.
- If the product is not a mobile app (web-only SaaS, ecommerce, or lead-gen), say so and stop.
