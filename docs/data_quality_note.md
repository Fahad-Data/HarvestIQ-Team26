# Data quality note | First slice | 2 January 2027

Team 26 • Restricted inputs stay outside Git. This audit covers December 2025 through November 2026. The client approved the November method only. Full review is pending. No member statement is authorised.

## Load reconciliation

All 12 monthly files loaded. The validation register accounts for 3,747 records once each. Of these, 3,679 loaded, zero received a separate corrected status and 68 were set aside. Reasons are mutually exclusive in this run.

- Exact duplicate copies beyond the first occurrence — 49.
- Test or demo markers — 19.
- Unexplained differences between input and output counts — 0.

Join on source file and CSV record. Data row 1 is CSV record 2 because the header occupies record 1. Independent rebuilds produced identical contents in the ten DuckDB tables and views checked.

| Month | Received | Loaded | Set aside | Unresolved purchase identities |
|---|---:|---:|---:|---:|
| 2025-12 | 252 | 244 | 8 | 1 |
| 2026-01 | 327 | 324 | 3 | 2 |
| 2026-02 | 327 | 319 | 8 | 1 |
| 2026-03 | 427 | 421 | 6 | 0 |
| 2026-04 | 371 | 367 | 4 | 1 |
| 2026-05 | 422 | 416 | 6 | 4 |
| 2026-06 | 371 | 367 | 4 | 1 |
| 2026-07 | 334 | 325 | 9 | 3 |
| 2026-08 | 268 | 264 | 4 | 1 |
| 2026-09 | 221 | 216 | 5 | 2 |
| 2026-10 | 197 | 191 | 6 | 1 |
| 2026-11 | 230 | 225 | 5 | 0 |
| Total | 3747 | 3679 | 68 | 17 |

## Validation checks on original records

Counts overlap. A flag alone does not discard a record. Review counts come from column_checks.csv before exclusions.

### TXN_NO
135 empty or repeated within a file. Keep distinct transactions even when a number repeats.

### TXN_DATE
0 invalid or outside the file month. Parse approved formats.

### TYPE
0 unrecognised. Map recorded aliases to buy or sell.

### PARTY_CODE
128 purchase codes missing before exclusions. Of 125 retained purchases missing a code, 108 resolved by a unique existing code for the same valid mobile number.

### PARTY_NAME
19 test markers. Never use a name as a matching key.

### MOBILE
17 missing both identifiers. The CEO acknowledged the list on 1 January. Keep these 17 purchases unresolved. Never expose names or phone numbers.

### VILLAGE
0 missing purchase villages. Use opaque labels.

### VARIETY
0 unrecognised labels. Preserve public source varieties separately.

### GRADE
0 unrecognised grades. Compare A with maximum, B with modal and C with minimum.

### QTY
0 invalid or nonpositive quantities.

### UNIT
0 unrecognised. Of retained rows, 1,690 quintal quantities were unchanged, 646 kg quantities divided by 100, 1,014 bag quantities multiplied by 0.50, 64 Deola Gonya purchases by 0.45 and 265 other Gonya quantities by 0.50. Flag 71 of these for missing centre.

### RATE
0 invalid or nonpositive rates. Multiply the 900 retained rates under 100 by 100 for INR per quintal.

### AMOUNT
0 invalid or nonpositive amounts. Preserve reported amounts and calculate quantity times normalised rate separately. Of 3,631 nonzero differences, 188 exceed 1% of computed value. No tolerance is assumed to be approved.

### MARKET
792 flags before exclusions. Keep the 779 retained purchases without a centre in an unknown group.

### PAY_DATE
292 flags before exclusions. Among retained purchases, 251 dates are missing and 30 predate the transaction. Do not count either as timely.

### REMARKS
0 test markers. Do not expose free text.

### CHAWL_NO
0 unexpected labels. Normalise 466 Chawl-4 labels to c4. Keep blank locations unassigned.

## November pilot and release gate

Both original exports documented by Yuvi matched their recorded SHA-256 digests after restoring line endings in memory. No source value was changed. The [verification script](../scripts/november.py) checks units, key uniqueness, date range, price order and the missing-date register.

| Market | Export rows | Observed days | Missing dates | November rows |
|---|---:|---:|---:|---:|
| Lasalgaon | 333 | 266 | 99 | 36 |
| Pimpalgaon Baswant | 370 | 289 | 76 | 40 |

A date with no observation does not establish a closure. Of 76 November bands, 55 were eligible. We used Local Red and Unhali (Rabi), excluded 20 Pole quotes without a confirmed mapping and withheld the one Red FAQ quote as instructed on 2 January. No prior-day substitution was used.

The join preserved all 225 distinct file and CSV record pairs. 107 purchases and 18 sales matched. The [findings](findings_report.md) account for all 100 unmatched transactions, including two B and two C purchases on 18 November. The method is approved for this first slice only.

Reproduce with the private validation register, column checks, outcome counts and coded measures. The 18 assumptions remain subject to the [decision log](decisions.md). Hold expansion pending written approval.
