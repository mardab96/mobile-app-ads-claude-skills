# Notes for agents

This pack holds 20 skills for the most common problems of a mobile app that buys installs and paying users on Google Ads and Meta Ads: installs that do not pay, retention that differs by campaign, partial measurement after ATT, SKAdNetwork, and AdAttributionKit, and counts that disagree across the ad platform, the MMP, and the stores. Read this file before you pick a skill.

Who this is for: user acquisition managers, in-house marketers, founders, and agencies or freelancers. Use the same skills and the same thresholds for all of them.

## Composition

- Skill folders end in `-app-ads`. Each holds one `SKILL.md`.
- `app-ads-shared/` holds the helpers (`scripts/`), blank CSV headers (`templates/`), the threshold register and the evidence standard (`references/`), and the sample data and prompts (`examples/`).
- Skills resolve shared files as `../app-ads-shared/...`. Install the shared folder next to the skills or the paths break.
- Every number that decides an action lives in `references/thresholds.md`. Cite the T-ID. Do not copy the number into an answer without the T-ID.
- Supported surface is Claude Code. A single skill folder uploaded alone to claude.ai loses the shared helpers and thresholds.

## Choosing a skill

| If the user says | Start with |
|---|---|
| "What does a paying user cost", "our CPI looks fine but nobody pays" | `cost-per-paying-user-app-ads` |
| "Which campaign installs convert", "installs do not turn into subscribers" | `install-to-paid-by-campaign-app-ads` |
| "Retention differs by campaign" | `day-7-retention-by-campaign-app-ads` |
| "When does it pay back", "ROAS by cohort" | `cohort-roas-payback-app-ads` |
| "The platform, the MMP, and the store disagree" | `ad-platform-vs-store-count-check-app-ads` |
| "Can we scale", "can we afford to scale" | `scale-or-hold-decision-app-ads`, after skills 1 to 5 |
| "Weekly report", "we have very few paying users" | `weekly-app-ads-readout-app-ads`, which switches to small account mode (T18) for any campaign under the T01 floor; helpers take `--window-days 90` and `--pool` |
| "Events are duplicated" or "events look wrong" | `in-app-event-audit-app-ads`, then `meta-app-events-check-app-ads` for Meta |
| "Which event should we bid on" | `bid-event-picker-app-ads` |
| "iOS data is mostly null", "conversion values" | `skadnetwork-conversion-value-check-app-ads` |
| "iOS costs more than Android" | `ios-vs-android-split-app-ads` |
| "The window is too short", "purchases arrive late" | `attribution-window-fit-app-ads` |
| "The ad opens the wrong screen" | `deep-link-check-app-ads` |
| "The ad says one thing and the store another" | `ad-to-store-promise-match-app-ads`, then `store-listing-review-app-ads` |
| "Users leave before the paywall" | `onboarding-drop-off-finder-app-ads`, then `paywall-offer-review-app-ads` |
| "Our Google assets are weak" | `google-app-asset-review-app-ads` |
| "Meta ads are tired" | `meta-creative-fatigue-check-app-ads` |

When the request does not map to one skill, run `cost-per-paying-user-app-ads` first and follow its route.

## Judging a mobile app account

- A paying user confirmed by the MMP or the store is the unit of success. An install, a platform conversion, and an in-app event are earlier signals, not outcomes. Per-campaign paying users come from the MMP. RevenueCat splits by campaign only when an MMP or an ad network integration sends it attribution, so it gives account totals unless that is set up.
- A trial has a lag. Count an install in a paid rate only when it is old enough to have paid (T02). Recent installs are immature, not failed. Paying users are counted by install cohort, and `cpu.py` takes `--trial-days`, `--as-of`, and `--window-end` to check that the spend window ended the trial length plus 7 days before the export date. When payers are counted by a fixed day N (30, 90, 180, or 365), add `--payer-day N`: the window then ends at least N days before the export. A compare run without the flags is `needs_data`.
- Judge campaigns on cost per paying user, retention, and payback, not on cost per install.
- iOS numbers can be modelled or postback-based. A blank `measurement` on an iOS row is read as `unknown`. Tag an iOS gap a `hypothesis` when rows are `modelled` or `unknown`, and compute no range (T25). `skan_only` means a cohort has postbacks and no revenue by day: it never gets a payback verdict, and a campaign decision on it is `needs_data`. A paying-user count on a cost row that is the MMP's estimate is `modelled`, never `skan_only` (T09). Never rank a `mostly_null` campaign (T20). A high zero share of fine values is normal; a schema is `thin_schema` only under T21.
- A postback count is not a user count. Postbacks carry fine values only in the first window (T19).
- For events, the backend count is the source of truth (T08). A store or subscription tool total beats an ad platform count when they disagree.
- Compare an account with its own history. This pack ships no outside benchmarks.
- A web-only SaaS, an ecommerce, or a lead-gen account is not in scope. Say so and stop.
- Advantage+ and Google app campaigns hide placement and audience detail. Mark that spend `needs_data` rather than estimating it.
- A low retargeting cost can come with no added paying users. Ask for a holdout before ranking or scaling those lines.
- When many paying users have no stored campaign (T17), say how many are unattributed and mark rankings provisional. A blank campaign is read as `unattributed`. Organic paying users go in a row named `organic` and are outside T17. Fix a high share with an MMP check: network integration for Google App campaigns and Meta app ads, cost and campaign name mapping, and the ATT and SKAdNetwork share.
- Names `restricted`, `unknown`, `none`, and `(not set)`, in any letter case, are read as unattributed. When unattributed rows carry an `os` value, read T17 per operating system: `cpu.py` prints `os_excluded` and `t17_os`, and a campaign is judged on its own system. Account-wide share is a `possible` fallback only when no row has an `os` value.
- `cpu.py --compare` needs two equal periods around one budget change (T26), and it needs `--payer-day` with the maturity flags, because payers counted to the export date favour the older period (it exits with code 2 without it). Before and after ignores seasonality and is not incrementality; say so. It compares against an affordable cost, which comes from `cohort-roas-payback-app-ads` (T09), per campaign as `--affordable-cost campaign=value`. `roas_horizon.py` divides day-`--payback-day` revenue by payers counted by `--cpu-horizon` (default 30, and never later than the payback day). Use a ceiling only with a cost file whose payers were counted by the same day, and use the campaign's own value, not the pooled one. Payback days are 30, 90, 180, or 365.
- A paying-user gain under 1 times the square root of both periods' paying users added reads `within_noise` and gives `needs_data` (T26).
- From 1 to 2 times that square root the label is `weak_gain`: `possible` at most, with its cost printed, and it never carries a cut. At or above 2 times it (the T26 floor) the cost is read.
- A spend decrease is read as paying users lost. A cut that rests on two consecutive `over_affordable` reads needs both above the floor, and a named human approves the cut.
- Gate 4 of Scale Or Hold reads `behind` or `not_paid_back` on the newest payback-matured cohort as `hold`. A cut condition also needs the same on the second newest cohort, on `full` rows, the campaign's current cost above its own affordable cost, and no cash to wait for a `behind` cohort. A `modelled` row can pass gate 4 at `possible`, never a cut.
- A blank matured cohort cell gives `needs_data`. `conversion_rate.py` takes `--payer-day N` like `cpu.py`.
- No paid MMP: work at account level from RevenueCat by OS (rows `account_ios` and `account_android`), with platform spend. Google Android per campaign only when GA4 or Firebase carry the campaign. Meta per campaign is `needs_data`. Never read a platform purchase count or a SKAdNetwork postback count as paying users. Every such number is `possible` at most. See `app-ads-shared/references/getting-your-data.md`.
- No paid MMP, platform step: before any test, divide the spend change by the affordable cost and compare it with the T26 floor. If a single T15 step cannot clear it, say "unreadable at this volume" and use a T26 route: 28 day periods, two consecutive steps read together, or a pause of one platform. A pause read supports keep or cut only, because it measures the average cost of the platform's whole budget and the next dollar costs more. A scale step comes only from two consecutive steps (a spend increase).
- On an `all_paid` file the floor counts all paying users in the file, organic and the other platform included, so a pause is usually the readable route for a keep or cut question. Compare two `all_paid` period files with `--stepped-spend BEFORE AFTER`, so the 10% rule and the cost use the stepped platform's own spend.
- A `within_affordable` read passes gate 4 at `possible`, and supports a `possible` recommendation at platform level, never a named Meta campaign.
- For a no-MMP scale answer, use the "No MMP, platform level" gate set and verdict order row 6 in `scale-or-hold-decision-app-ads`, with gates 4 and 5 read from two consecutive steps. A pause or holdout of a whole platform is a planned test with its own approval, it supports keep or cut only, and the first 7 days after a resume are a learning period (T13, T15). Do not read cost from them.
- Keep account rows, Google Android campaign rows, and `all_paid` period files in separate files: `cpu.py` exits 2 on a mix. Account rows include organic revenue, so `paid_back` on them needs an organic baseline (one definition in `getting-your-data.md`).
- Eight skills need no MMP at all: store promise, onboarding, paywall, listing, deep link, fatigue, asset review, and event audit (event audit uses RevenueCat or your backend as the count source). RevenueCat iOS paying users by install week plus iOS spend give MMP users the same capped iOS step test.
- T11, T12, T13, T22, and T29 are platform figures that were not verified against the platform page. A finding that rests on one is `possible` at most. `cut` and `scale` are action labels that carry the verdict `approval_needed`.
- Helpers that read money take `--decimal-comma` for values like `1.200,50`; a semicolon file with such a cell turns it on by itself.
- Apple Search Ads, TikTok, LinkedIn Ads, SEO, and other networks are not covered.

## Live-action boundary

- Never change a campaign, budget, bid, conversion action, tag, SDK setting, store page, price, or form.
- Never upload conversions or send events.
- Never paste or request user personal data. Ask for exports with names, emails, phone numbers, and device IDs removed.
- Every recommendation ends in `approval_needed`, `hold`, `monitor`, or `needs_data`, as defined in `references/output-standard.md`.
- If an input is missing, stop that finding, name the missing input, return `needs_data`, and do not estimate. A count below a volume floor returns `needs_data` (T01).

## Using the helpers

- `<skill-dir>` means the folder that holds the `SKILL.md` you are following. Run a helper in this form, with every path quoted:
  `python3 "<skill-dir>/../app-ads-shared/scripts/cpu.py" "<absolute path to your CSV>"`
- Helpers use the standard library and no network, and they leave input files unchanged.
- Money columns may carry commas, spaces, and a currency symbol. Fractions may be percents such as `80%`. Date columns may carry a time; `MM/DD/YYYY` dates need `--us-dates`. Semicolon-separated files and differently cased headers are read as they are, and an error lists the headers it found.
- A missing, blank, or non-numeric value exits with code 2 and a `needs_data` message. Do not fill the gap with an assumption. Ask for the data.
- Blank CSV headers for each helper that reads a file are in `app-ads-shared/templates/`. There are ten helpers: `cpu`, `conversion_rate`, `retention`, `roas_horizon`, `count_check`, `bid_event`, `skan_check`, `window_fit`, `onboarding_steps`, and `fatigue`.
- `scripts/validate-skills.py` checks the skills. `scripts/selftest.py` checks the helpers. `scripts/verify_install.sh` checks an install.

## Changing the pack

Add a skill by copying a folder, renaming it with the `-app-ads` suffix, and updating the count in `README.md`, `CHANGELOG.md`, and the `verify_install.sh` call. Add its prompt to `app-ads-shared/examples/copy-paste-prompts.md` under a heading that matches its title. Run the validator and the self-test before you commit.
