# Output standard

Every output separates supplied evidence from an explanation. A missing export, screenshot, or setting becomes `needs_data`; it never becomes a made-up fact.

## Evidence tags

- `ads_export`
- `mmp_export`
- `store_export`
- `revenue_export`
- `analytics_export`
- `skan_export`
- `screenshot`
- `page_text`
- `test_log`
- `change_log`
- `hypothesis`
- `needs_data`

## Verdict vocabulary

Use only these labels for a finding or recommendation:

| Label | Meaning |
|---|---|
| `confirmed` | Direct supplied evidence establishes the finding. |
| `likely` | Pattern fits and stronger alternatives were checked, but no direct confirmation exists. |
| `possible` | Pattern is compatible with more than one explanation. |
| `needs_data` | A required source, setting, date range, or denominator is missing. A helper label `within_noise` (the T26 noise floor) or a blank matured revenue cell also gives `needs_data`. |
| `monitor` | Evidence is mature enough to watch, but does not justify an action. |
| `hold` | Do not advance a live change until a stated prerequisite is met. |
| `approval_needed` | Recommendation is ready for a named human decision. |

Helper labels such as `insufficient_volume`, `weak_d7_retention`, `window_too_short`, `mostly_null`, `no_paying_users`, `organic`, `skan_only`, `on_pace`, or `behind_pace` are inputs to a verdict. They are not verdicts. Each skill maps its helper labels to one verdict from this table. `no_paying_users` (a campaign with spend and no paying user) maps to `needs_data` until the window or the paying-user count is checked. `on_pace` and `behind_pace` map to `monitor`, with the evidence tag `hypothesis`.

Budget decisions use an action word next to the verdict. `cut` and `scale` are action labels, not verdicts, and each always carries the verdict `approval_needed`. A held decision carries `hold`. A decision that lacks an input carries `needs_data`.

A finding that rests on a platform figure whose source page was not read (T11, T12, T13, T22, T29 in `thresholds.md`) is `possible` at most. It is never `confirmed`.

Severity is `low`, `medium`, `high`, or `critical`. Confidence is `low`, `medium`, or `high`. Business impact is `spend`, `installs`, `paying_users`, `revenue`, `profit`, `measurement`, or `client_trust`.

## Measurement labels

An iOS row in a helper file carries one `measurement` label. A blank cell is read as `unknown`, never as `full`.

| Label | Meaning | Verdict ceiling |
|---|---|---|
| `full` | Every user of the campaign is counted deterministically in the paying-user and revenue figures, for example a store receipt count, account totals, or Android. A cohort of ATT-consented iOS users only is `modelled`, because it holds part of the campaign's payers while spend covers all users. | Any verdict the evidence supports. |
| `modelled` | Part of the count is estimated or partial, for example an MMP model, an ad platform model, or an ATT-consented-only iOS cohort. | `possible`, with the evidence tag `hypothesis`. |
| `skan_only` | A cohort revenue row with only SKAdNetwork postbacks. They carry no revenue by day (T19). A paying-user count on a cost row is the MMP's estimate, so that row is `modelled`. | No payback verdict. `needs_data`. |
| `unknown` | Nobody stated how the count was measured, or the cell is blank. | `possible` at most. Ask for the source. |

## Required decision table

| Finding | Evidence | Verdict | Severity | Confidence | Business impact | Next step |
|---|---|---|---|---|---|---|

## Failure modes

Reject an output that treats installs or platform conversions as paying users, calls tracking broken from cost alone, counts install cohorts that have not had time to mature, compares unmatched reporting sources, reads SKAdNetwork or modelled iOS numbers as exact, uses gross revenue where net revenue belongs, or promises a live result. Recommendations stop at an approval-ready action.
