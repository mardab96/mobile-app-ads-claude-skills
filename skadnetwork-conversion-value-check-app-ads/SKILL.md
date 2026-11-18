---
name: skadnetwork-conversion-value-check-app-ads
description: Checks whether iOS SKAdNetwork or AdAttributionKit postbacks for a mobile app can separate buyers from non-buyers, measuring null share, thin value schemas, and purchase share by campaign with the skan_check.py helper and T19 to T21. Use when someone types "check our conversion value", "SKAdNetwork schema", "why is iOS data mostly null", or "SKAN conversion values". Not for iOS against Android cost; use ios-vs-android-split-app-ads.
---

# SKAdNetwork Conversion Value Check

## Use this skill when

A buyer runs iOS campaigns and sees few or flat conversion values in the MMP. This skill reads postbacks by campaign and says whether the schema can tell buyers from non-buyers. Apple sends up to three postbacks per install. Only the first can carry a fine value, and a postback carries no value when crowd anonymity is too low (T19). AdAttributionKit follows the same multi-window idea.

Common requests:

- "Check our conversion value setup."
- "SKAdNetwork schema review."
- "Why is iOS data mostly null?"
- "SKAN conversion values: can we tell buyers apart?"

Send these jobs to another skill:

- iOS against Android cost: `ios-vs-android-split-app-ads`.
- Platform and MMP counts: `ad-platform-vs-store-count-check-app-ads`.
- Which event to bid toward: `bid-event-picker-app-ads`.
- Attribution windows for non-iOS users: `attribution-window-fit-app-ads`.

## Required input

Work from pasted exports and screenshots. No live account access is needed. If an input is missing, stop that finding, name the missing input, return `needs_data`, and do not estimate. A count below a volume floor returns `needs_data` (T01).

### Required

- CSV with columns `campaign`, `window`, `conversion_value`, `postbacks`. `window` is 1, 2, or 3 for the postback. `conversion_value` is a fine value from 0 to 63, a coarse value (`low`, `medium`, `high`), or blank for null.
- Your schema in plain words: which values mean a signup, a trial, or a purchase. Pass the lowest purchase value as `--purchase-from`.

### Optional

- A screenshot of the MMP conversion value mapping.
- Whether the SDK uses the lock window or an extended window.

Export route:

1. In the MMP, open the SKAdNetwork or AdAttributionKit report, group by campaign, window, and conversion value.
2. Export postback counts, including the null row.
3. Build the CSV from the template.
4. No MMP: without an MMP or a SKAdNetwork postback export, return `needs_data`. If the team can supply its conversion value schema from Firebase or Google Ads, or from the Meta SDK setup, check the schema only (what each value means and the lowest purchase value), labelled `possible`. Run no helper and rank no campaign from a schema.

See `../app-ads-shared/references/getting-your-data.md`.

## Analysis workflow

Read `../app-ads-shared/references/thresholds.md` before step 1.

1. State the schema and the lowest value that means a purchase. A missing schema is `needs_data` for the purchase share.
2. Check that the export includes null rows. Without them the null share is unknown, so return `needs_data`.
3. Run the helper:
   `python3 "<skill-dir>/../app-ads-shared/scripts/skan_check.py" "<absolute path to your postback CSV>" --purchase-from <lowest purchase value>`
4. Read each campaign's null share against T20. At or above it, the campaign is `mostly_null`: read it one level up, never rank it.
5. Read the distinct fine values against T21. A high zero share is normal, because most users never buy, so it is not a fault. A campaign is `thin_schema` when its fine values take fewer than two distinct non-zero values, or, with `--purchase-from`, when no fine value reaches the purchase value. Zero share and purchase share are printed to read, not to label.
6. A campaign with fewer postbacks than the T01 floor is `insufficient_volume` and returns `needs_data`.
7. Name what the first postback can and cannot say: only it carries a fine value, and later ones are coarse (T19).
8. Fill the decision table. A schema change is an approval-ready action, never a done change.

## Decision rules

Thresholds live in `../app-ads-shared/references/thresholds.md`.

Script contract: input is the CSV and `--purchase-from`. Output columns are `campaign`, `postbacks`, `null_share`, `fine_share`, `coarse_share`, `zero_share_of_fine`, `distinct_fine_values`, `purchase_share_of_fine`, `label`, plus an `account` line and the `skan_rule` line. `distinct_fine_values` counts every different fine value seen, and 0 counts as one of them.

| Label | Meaning | Verdict | Next step |
|---|---|---|---|
| `ok` | Null share under T20 and schema not thin | `confirmed` as arithmetic | Read as a share of postbacks, not as a count of buyers |
| `mostly_null` | Null share at or above T20 | `likely` too little crowd anonymity at campaign level | Read one level up, for example per ad network |
| `thin_schema` | Fewer than two distinct non-zero fine values, or no fine value at the purchase value (T21) | `likely` the schema cannot separate buyers | Propose a schema with more steps |
| `insufficient_volume` | Postbacks under T01 | `needs_data` | Widen the dates |
| `fine_in_later_window` | A fine value appears in postback window 2 or 3 (T19) | `needs_data`, only the first postback carries a fine value | Check the window column of the export and the MMP mapping |
| `unattributed` | Blank campaign | `needs_data` | Fix campaign IDs |

| Pattern | Verdict | Next step |
|---|---|---|
| Every campaign `mostly_null` | `likely` spend is too fragmented | Merge campaigns of the same intent |
| `thin_schema` and a bid event of install | `possible` | `bid-event-picker-app-ads` |
| A cost file row built from postback-derived paying users | `possible` it is estimated: label it `modelled`, a `hypothesis` under T25 | `cost-per-paying-user-app-ads` and `ios-vs-android-split-app-ads` |

## Output format

Use labels and tags from `../app-ads-shared/references/output-standard.md`.

```markdown
## SKAdNetwork check: [app], [dates], schema [text]
Source: [MMP] | Purchase values from: [value]
Command run: [exact command]

### Per campaign
| Campaign | Postbacks | Null | Fine | Coarse | Zero share | Label |
|---|---|---|---|---|---|---|

### Decision table
| Finding | Evidence | Verdict | Severity | Confidence | Business impact | Next step |
|---|---|---|---|---|---|---|

### Data gaps
[missing inputs and the verdict each would firm up]
```

## Practical example

Illustrative only: numbers come from the synthetic sample `examples/data/skan_postbacks.csv`, with purchases from value 31.

```text
campaign postbacks null_share fine_share coarse_share zero_share_of_fine distinct_fine_values purchase_share_of_fine label
meta_app_ios_prospecting 3330 41.4% 49.5% 9.0% 72.7% 3 9.1% mostly_null
google_app_ios_prospecting 2230 10.8% 76.2% 13.0% 52.9% 4 17.6% ok
meta_app_ios_lookalike 920 6.5% 93.5% 0.0% 93.0% 2 0.0% thin_schema
meta_app_ios_retargeting 15 33.3% 66.7% 0.0% 100.0% 1 0.0% insufficient_volume
```

Meta iOS prospecting has 41.4% null postbacks, at or above T20, so it is read one level up. Lookalike has 93.0% zeros, which alone would be normal, but its fine values hold only one non-zero value (10), so its schema cannot separate buyers (T21). Retargeting has 15 postbacks, under T01, so it returns `needs_data`. Recommendation: propose a schema with more steps and merge small iOS campaigns of the same intent.

## Common failure modes

- Reading a null postback as a user who did not buy.
- Ranking campaigns that are `mostly_null`.
- Treating coarse values as fine values.
- Quoting SKAdNetwork counts as exact paying users.
- Exporting postbacks with the null rows removed.

## Route to next

Operating system gap: `ios-vs-android-split-app-ads`. Counts: `ad-platform-vs-store-count-check-app-ads`. Bid event: `bid-event-picker-app-ads`. Cost: `cost-per-paying-user-app-ads`.

## Guardrails

- Never change a live account, budget, bid, tag, page, price, or form.
- Never invent numbers. Missing data becomes `needs_data`.
- End in an approval-ready recommendation for a named human decision.
- Never present a postback count as a user count.
- Never present an `insufficient_volume` line as a finding.
- Never request or echo names, emails, or phone numbers. Ask for them removed before per-customer rows are pasted.
- If the product is not a mobile app (web-only SaaS, ecommerce, or lead-gen), say so and stop.
