# Changelog

## [1.0.2] - 2026-12-26

### Changed

- The README now shows the current Lumy offer: a 7-day free trial. The skills did not change.

## [1.0.1] - 2026-12-24

### Fixed

- Scripts now stop instead of guessing when a count has a dot between thousands, such as `5.000` installs, and ask you to remove the dot. Before, they read 5 installs instead of 5000.

## [1.0.0] - 2026-11-17

Initial release.

### Added

- Twenty data-first skills for the person who runs Google Ads and Meta Ads for a mobile app that sells subscriptions or in-app purchases.
- Shared evidence standard, data-export guide, and single-home threshold register (T01 to T30), with platform-guidance numbers tied to a source and a check date, or marked as needing a check in the current console.
- Ten Python standard-library helpers: cost per paying user (with an iOS versus Android table and a compare mode for the cost of the next dollar), install-to-paid cohorts, Day 7 retention, cohort ROAS payback (with your own ROAS target and payback day, in-app purchase and ad revenue kept apart, and an early read tagged as a hypothesis), platform versus MMP versus store counts (and SDK versus backend event counts), bid event picker, SKAdNetwork postback checks, attribution window fit, onboarding step drop-off, and Meta creative fatigue.
- Small account mode: `--window-days` and `--pool` in the helpers that take them, and a `pooled` label.
- Header-only CSV templates, synthetic sample data, real helper output demos, copy-paste prompts with a Monday routine, a validator, self-tests, and an install verification script.

### Correctness checks

- Cost and rate helpers count only installs old enough to have paid (the trial length plus billing lag, or the payer day you state). A compare run without the maturity flags is `needs_data`. An unmatured horizon is unknown, never zero.
- Zero paying users give an undefined cost, never an apparent improvement. A campaign under the volume floor (T01) returns `needs_data`, and small account mode pools campaigns of one platform, one OS, and one intent.
- Unattributed and organic paying users are kept apart. Unattributed share (T17) is read per operating system.
- Postback counts are never read as user counts. Rows measured `modelled` or `unknown` give hypotheses with no range, and a `skan_only` cohort gets no payback verdict.
- Affordable cost divides revenue and payers on the same horizon, and a decision uses the campaign's own value.
- Incremental cost (T26) is read only above a noise floor. Under 1 times the square root of both periods' paying users the label is `within_noise`. From 1 to 2 times it is `weak_gain`, `possible` at most. At or above the floor the cost is read.
- Scale Or Hold cuts only when gate 4 meets all three parts of its cut condition on `full` cohorts, or gate 5 fails in two consecutive T26 comparisons above the noise floor. One failing cohort is `hold`. A `modelled` row can pass gate 4 at `possible`. Cut and scale always carry an approval step.
- No paid MMP route: account rows from RevenueCat, Google Android per campaign through GA4 or Firebase, a platform budget test with a volume pre-check, and an organic baseline before account payback counts. Every number is `possible` at most, and Meta per campaign stays `needs_data`. `cpu.py` stops with exit code 2 when one file mixes account rows with campaign rows.
- Platform figures not verified against the platform page (T11, T12, T13, T22, T29) are `possible` at most.
- Validation fails when a skill, the README, the agent notes, or the prompts name a skill that does not exist.

### Guardrails

- No live platform access is required.
- No skill changes ads, budgets, bids, tracking, SDK settings, store pages, or pricing. Every output stops at a recommendation a human approves.
- Apple Search Ads, TikTok, and other networks are not covered.
