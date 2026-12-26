# Mobile App Ads Claude Skills

Full guide: [20 Free Claude Skills for Mobile App Ads](https://adlume.co/blog/mobile-app-ads-claude-skills/) on the AdLume blog.

Twenty Claude Skills for the most common problems of a mobile app that buys installs and paying users on Google Ads and Meta Ads:

- Installs do not pay.
- Retention differs by campaign.
- Measurement after ATT, SKAdNetwork, and AdAttributionKit is partial.
- Your ad platform, the MMP or Firebase, and the app stores disagree on counts.
- Nobody can say whether to scale or hold.

Each skill reads an export from your ad account, your MMP or Firebase, your store consoles, or your subscription tool, and says what to fix. None of them changes anything. Every output ends in a recommendation that a human approves.

**Who this is for:** user acquisition managers, in-house marketers, founders, and agencies or freelancers who run paid acquisition for an app that sells subscriptions or in-app purchases. Skills and thresholds are the same for all of them.

Open source, MIT licensed. No live account access is needed.

## What the numbers mean

- **Paying users, not installs.** An install counts only once it is old enough to have paid (T02). A gain in paying users counts only when it clears the noise floor (T26). Under 1 times the square root of both periods' paying users the label is `within_noise`. From 1 to 2 times that square root it is `weak_gain`, `possible` at most. At or above 2 times it, the cost is read. At a small account's volume one 20% step often cannot clear the floor, so the pack offers three readable routes: 28 day periods, two consecutive steps read together, or a pause. A pause supports keep or cut only, and a scale step comes only from two consecutive steps. Flags and edge cases are in each skill.
- **Modelled numbers are hypotheses.** Where Apple or the MMP models iOS, the iOS gap is tagged a hypothesis and no range is printed. A `skan_only` cohort has no revenue by day and never gets a payback verdict. Unattributed paying users are judged per operating system (T17). A high zero share in SKAdNetwork values is normal. A schema is thin only when it has too few distinct non-zero values (T21).
- **No paid MMP?** Eight skills work fully without one: Ad to Store Promise Match, Onboarding Drop-Off Finder, Paywall Offer Review, Store Listing Review, Deep Link Check, Meta Creative Fatigue Check, Google App Asset Review, and In-App Event Audit (In-App Event Audit uses RevenueCat or your backend as the count source).
- **What the money skills can still say.** They use the no-MMP route in `app-ads-shared/references/getting-your-data.md`: account rows from RevenueCat or a GA4 first-user campaign export, Google Android per campaign where GA4 or Firebase carry the campaign, and a platform-level budget test with a volume pre-check. Account rows include organic revenue, so payback needs an organic baseline. Every no-MMP number is `possible` at most, and Meta per campaign stays `needs_data`.
- **At your volume, read money monthly.** When one T15 step cannot clear the T26 floor, read money decisions monthly on 28-day periods (T26). If a 28-day period still holds under about 220 paying users, use a readable T26 route instead: two consecutive steps read together, or a pause of one platform. A pause supports keep or cut only. Use the weekly readout for tracking, creative, and funnel checks.

If you have too few paying users per campaign, you get a wider window and pooling (T18). Same-platform, same-OS, and same-intent campaigns are pooled into one line labeled `pooled`, and any line still below the floor gets `needs_data` (T01). A pooled line that clears the floor may be compared and ranked. Weekly App Ads Readout leads with it.

## What is inside

- 20 skills, one folder each, named `<job>-app-ads`.
- 10 Python helpers (standard library only, no network) for the jobs where a model should not eyeball arithmetic: cost per paying user (also the iOS versus Android table and the cost of the next dollar), install-to-paid cohorts, Day 7 retention, cohort ROAS payback, platform versus MMP versus store counts (also SDK versus backend event counts), the bid event picker, SKAdNetwork postback checks, attribution window fit, onboarding step drop-off, and Meta creative fatigue.
- One shared folder, `app-ads-shared`, with the threshold register, the evidence standard, the data-export guide, sample data, and copy-paste prompts.

## Install

```bash
git clone https://github.com/mardab96/mobile-app-ads-claude-skills.git
mkdir -p ~/.claude/skills
cp -r mobile-app-ads-claude-skills/*-app-ads mobile-app-ads-claude-skills/app-ads-shared ~/.claude/skills/
```

Restart Claude Code. Each skill calls its helpers through `../app-ads-shared/`, so copy the shared folder with them.

Supported surface: Claude Code on macOS and Linux. On Windows, use WSL. Native Windows is untested: use `python` or `py -3` for `python3`, and `%USERPROFILE%\.claude\skills` for the skills folder. Uploading a single skill folder to claude.ai breaks the shared helpers and threshold reads, because each skill looks for `../app-ads-shared/`.

To check the install end to end in a throwaway home folder, run `sh mobile-app-ads-claude-skills/app-ads-shared/scripts/verify_install.sh mobile-app-ads-claude-skills 20`. It prints a line that starts with PASS.

## How to use a skill

1. Export the data the skill asks for. `app-ads-shared/references/getting-your-data.md` shows where each export lives.
2. Attach the file to Claude and name the skill, for example: "Use Cost Per Paying User. Attached: campaign spend, installs, and new paying users for October."
3. Read the verdict labels. `confirmed` means supplied evidence settles it. `likely` and `possible` are weaker. `hypothesis` is an evidence tag for a guess to test. `needs_data` means something is missing, and the skill tells you what. `hold`, `cut`, and `scale` are actions, and a `cut` or `scale` always carries `approval_needed`, so a human decides. The full set and the assignment rules are in `app-ads-shared/references/output-standard.md`.

Ready-made prompts for all 20 skills are in `app-ads-shared/examples/copy-paste-prompts.md`, which ends with a one-page Monday routine: exports in a fixed order, then one prompt. Blank CSV headers for the helpers that read a file are in `app-ads-shared/templates/`. `app-ads-shared/references/getting-your-data.md` has a column-mapping table for Google Ads, Meta, the main MMPs, and the stores.

## Start here

| # | Skill | You give it | It tells you |
|---|---|---|---|
| 1 | Cost Per Paying User | Spend, installs, and new paying users by campaign (CSV) | What each campaign pays for one paying user, and what the blend hides |
| 2 | Install To Paid By Campaign | Installs and paying users by campaign and install date (CSV) | Which campaigns send installs that pay, on matured installs only |
| 3 | Day 7 Retention By Campaign | Installs and Day 7 retained users by campaign and install date (CSV) | Which campaigns bring users who stay |
| 4 | Cohort ROAS Payback | Spend and cumulative revenue by cohort (CSV), with payers by horizon, `os`, and `measurement`, net share, optional target ROAS and payback day | Whether each cohort paid back at your target and day, the affordable cost per paying user on the same horizon, and an early read tagged as a hypothesis. A `skan_only` cohort is `needs_data` |
| 5 | Ad Platform vs Store Count Check | Platform, MMP, and store counts by source (CSV) | Where the numbers disagree and why |
| 6 | Scale Or Hold Decision | Two equal periods, affordable cost, outputs of skills 1 to 5 | Whether a budget increase is supported |
| 7 | Weekly App Ads Readout | A week of exports and the change log | A readout for the owner or the client, in small account mode (T18) for any campaign under the T01 floor |
| 8 | In-App Event Audit | SDK and backend event counts (CSV) | Whether in-app events fire once and correctly |
| 9 | Bid Event Picker | Event counts and paying users per event (CSV) | Which event to bid toward and a first target range |
| 10 | Meta App Events Check | Events Manager counts and screenshots | Duplicates, missing events, and learning volume |
| 11 | SKAdNetwork Conversion Value Check | Postbacks by campaign, window, and value (CSV) | Whether iOS data can separate buyers from non-buyers |
| 12 | iOS vs Android Split | Campaign rows with operating system (CSV) | Which side earns the spend, with the iOS gap tagged a hypothesis when iOS is modelled |
| 13 | Attribution Window Fit | Install and first purchase dates (CSV), window settings | Whether the window is shorter than the time users take to pay |
| 14 | Deep Link Check | A pasted test log of four cases | Whether the ad link lands on the intended screen |
| 15 | Store Listing Review | Store listing text and screenshot captions | Clarity, proof, and price findings for a paid visitor |
| 16 | Ad to Store Promise Match | Ad text and store listing text | Promises the page does not keep |
| 17 | Onboarding Drop-Off Finder | Stage counts for two periods | One step: the one that lost the most |
| 18 | Paywall Offer Review | Paywall screenshots and text | Price, trial, and offer gaps against the ad |
| 19 | Google App Asset Review | Asset report export | Missing and weak assets, and which have earned a judgment |
| 20 | Meta Creative Fatigue Check | Daily ad rows (CSV) | Which ads show fatigue and what else to rule out |

All 20 work from a pasted export, a screenshot, a test log, or page text. None needs live access to an account.

## Quick start packs

- **Is paid working?** Run 1, 2, 3, then 4. If the MMP holds no campaign on many paying users, per-campaign results will say `unattributed`. Use the account line as the headline, and check the MMP: the network integration for Google App campaigns and Meta app ads, the cost and campaign name mapping, and the ATT and SKAdNetwork share (T17).
- **No paid MMP (RevenueCat or Firebase)?** Start with the "First hour, no MMP" block in `app-ads-shared/examples/copy-paste-prompts.md`: four exports (spend by OS, store first-time downloads by OS, RevenueCat paying users by install cohort and OS counted by day 30, and RevenueCat customers first seen at least 90 days ago with their first 90 days of revenue as the yardstick) give your blended cost per paying user at `possible`, and the store, offer, and deep link checklist skills need no export. Payback and the pause test come later from the full pull list (about half a day, an estimate). On a small account, budget answers come monthly on 28-day periods (T26). Under about 220 new paying users per 28 days, expect a keep-or-cut answer from a 28-day pause of one platform, not a scale-up answer. Two consecutive steps read together are the other route (T26). Meta per campaign stays `needs_data`. For a weekly Meta signal, compare Meta's account total of start-trial events with RevenueCat trial starts (T06). If they agree, ad sets can be ranked on Meta-reported start-trial events as a `hypothesis`, for creative or ad-set refresh decisions only, never a budget cut or raise.
- **Fix measurement.** Run 5, 8, 10, 11, 13, then 14.
- **Fix the store, the offer, and onboarding.** Run 16, 15, 17, then 18.
- **Weekly rhythm.** Run 7 on Monday (the Monday routine in the prompts file). It includes a Payback block from Cohort ROAS Payback, so spend and paying users share one window, cohort revenue uses matured cohorts, and the change log covers both periods. It ends with a Google against Meta and iOS against Android roll-up. Run 12 when iOS and Android diverge, and 6 before any budget change.

## What they do not do

- They do not change campaigns, budgets, bids, tags, SDK settings, store pages, prices, or forms.
- They do not promise results.
- They do not treat a platform conversion or an install as a paying user, or as profit.
- They do not give legal advice on tracking consent.

## Thresholds

Every numeric rule lives in `app-ads-shared/references/thresholds.md`, with a unit and a tag: `[heuristic]` is this pack's working rule, `[platform guidance]` is a number the platform documents, with its source and check date. Skills cite a T-ID, so you change a rule in one place.

## FAQ

**Does it work for Advantage+ app campaigns or Google app campaigns?** Yes. Both campaign types hide placements and audiences, so the skills mark that detail `needs_data` and do not estimate it. Cost per paying user, retention, and payback work from an MMP export, or at account level from RevenueCat (see the no-MMP route).

**Does it work for web-to-app flows?** Partly. Deep Link Check, Ad to Store Promise Match, and the count checks cover the handoff from an ad or web page to the store and the app. Page content itself is not reviewed.

**Does it work for ecommerce, web-only SaaS, or lead-gen accounts?** No. A skill says so and stops.

**What if I have few paying users?** Below the T01 floor a skill returns `needs_data`. Small account mode (T18) widens the window and pools same-platform, same-OS, same-intent campaigns with `--pool` and `--window-days`. Weekly App Ads Readout uses it by default.

**I have no paid MMP. What works?** Account level. Export RevenueCat paying users by install week and OS, add spend from the ad platforms, and run the helpers on account rows, in their own file. A budget step on one platform is read on two `all_paid` period files, using that platform's own spend change (`--stepped-spend`), and is `possible` at most. Google Android can go per campaign when GA4 or Firebase carry the campaign. Meta per campaign is `needs_data`. A platform purchase count is never a paying user count. Under a small account's volume, where one T15 step cannot clear the T26 floor, read money decisions monthly on 28-day periods. Use the weekly readout for tracking, creative, and funnel checks.

**Is a low retargeting cost real?** Not on its own. Retargeting reaches people who were already likely to pay, so it can look cheap without adding paying users. Scale Or Hold Decision will not rank or scale one on its cost alone. Leave a random share of the audience out as a holdout, and compare paying users between the exposed and held-out groups.

**Can I use it for Apple Search Ads, TikTok, or other networks?** Not covered. This pack has no checks for Apple Search Ads, TikTok Ads, LinkedIn Ads, or any other network.

**What about SEO, Google Business Profile, or Amazon?** Not covered.

**Does it read live iOS postbacks?** No. It reads a postback export from your MMP. Postback counts are not user counts, and the pack says so in its outputs.

**Windows?** See the install note above.

## Next step

These skills judge a snapshot you export by hand. Lumy is an AI agent that manages your ad campaigns in Slack. He works on the same areas: your site and offer, tracking, Google Ads, and Meta Ads. He connects to your Google Ads and Meta Ads accounts, checks them every 30 minutes, 24/7, and every change needs your approval.

Start a 7-day free trial of Lumy: https://app.adlume.co

Card required. 7 days free, then $89 a month or $828 a year. Cancel anytime.

## License

MIT. See `LICENSE`. Changes are in `CHANGELOG.md`. Notes for agents are in `AGENTS.md`.
