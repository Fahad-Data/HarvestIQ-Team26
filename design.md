# HarvestIQ Release 1.0 - Design Document

**Client:** Girna Valley Farmer Producer Company Ltd.
**Responds to:** BRD LV/DEL/BRD/2026-151 v1.0 (14 Dec 2026)
**Team:** Team No 26 | **Owner:** Fahad-Data
**Version:** 0.7 approved for the first slice only | **Date:** 17 Dec 2026

Client answers dated 15 Dec and pending proposals are recorded in [the decision log](docs/decisions.md). The client requested explicit attribution of each proposed assumption on 16 Dec. Only the first data slice may proceed. Each baseline rule names its source: a BRD section or requirement (R1 to R23), a business rule (Rule 1 to 6, BRD section 11), an open point (OP1 to OP6, BRD section 15), or our own first profile of the twelve files (marked "Profile"). Client decisions override earlier proposals. Where the BRD leaves a point open, this document says so and proposes a handling for the client to approve.

---

## Client review | 17 December

This revision follows Swati's replies to v0.5 and v0.6. Use simple English now. Marathi comes later. Swati approved the first slice only at 10:17 am on 17 Dec. Report any file load failures in the next client update.

- Compare **every purchase** with Lasalgaon on the same day (grade A maximum, B modal, C minimum). Use Pimpalgaon only for sales there. Compare Direct exports with the **Lasalgaon maximum on the sale date**.
- Use the buy point for sack weight. Deola Gonya sacks weigh 45 kg. All other sacks weigh 50 kg. Flag missing buy points. Keep kg and quintal entries in their own units until conversion.
- For April to June Rabi purchases with a blank store, record storage as **unassigned chawl**. Apply the proportional split in R18. The basis is a Team 26 assumption recorded under Q7.
- Match a missing member code by mobile in restricted memory. List missing and ambiguous matches by source reference. Never match by name alone.
- Keep public market data unchanged. Do not edit, clean or fill it. Report issues separately.
- Track all 3,747 rows as described in section 4. [The decision log](docs/decisions.md) identifies each open assumption and its owner.

## 1. Purpose and scope

The question to answer: did Girna Valley pay its members the market price? (BRD 2, 4)

Release 1.0 delivers one clean, checked set of tables for December 2025 to November 2026, reconciled to the client's files, compared with public Lasalgaon and Pimpalgaon prices, with measures, a storage analysis, a Streamlit dashboard, a findings report (six pages at most) and a data quality note. (BRD 5.1)

Not included: member ledgers and the bank link, a member price app, and forecasting (Release 2.0). (BRD 5.2)

## 2. Data flow

1. **Input files:** the client zip `GVFPC_transactions_Dec25_Nov26.zip` (twelve monthly CSV files, 3,747 rows) and public daily prices and arrivals for onion at Lasalgaon and Pimpalgaon Baswant APMCs from Agmarknet, 1 Dec 2025 onward. (BRD 8, R6, Annexure A.2)
2. **Cleaning steps:** load every row as received, run column checks, set aside exact duplicates and test rows with a reason, standardise dates, types, varieties, grades and units by written rules, convert everything to quintals and rupees per quintal, and replace names and phone numbers with member codes. (R1 to R5, R8, R11, Rules 1, 2, 6)
3. **Output tables:** a transactions fact table, dimension tables (members as codes, villages, centres, markets, calendar), a daily public price table by market, and measure tables that feed the dashboard, the report and the data quality note. (R9, R10)

```
client zip (12 CSV)               Agmarknet / CEDA / data.gov.in
      |                                       |
      v                                       v
 [1] restricted CSV -> sanitised Parquet   [4] market ingest -> raw files kept as downloaded
      |                                       |  (source, download date, name mapping, missing days)
      v                                       |
 [2] validate (every column, every run) --> quarantine (row reference + reason)
      |                                       |
      v                                       v
 [3] standardise + pseudonymise --> clean tables (documented SQL in sql/)
                                   |
                                   v
                          [5] measures (metrics/, one definition each)
                                   |
                                   v
              [6] Streamlit dashboard | findings report | data quality note
```

## 3. What the client files contain (Profile, updated 15 Dec)

| File | Rows | | File | Rows |
|---|---|---|---|---|
| 2025-12 | 252 | | 2026-06 | 371 |
| 2026-01 | 327 | | 2026-07 | 334 |
| 2026-02 | 327 | | 2026-08 | 268 |
| 2026-03 | 427 | | 2026-09 | 221 |
| 2026-04 | 371 | | 2026-10 | 197 |
| 2026-05 | 422 | | 2026-11 | 230 |

Total 3,747 rows (3,213 purchases, 534 sales), matching BRD 8. All files share 17 columns: TXN_NO, TXN_DATE, TYPE, PARTY_CODE, PARTY_NAME, MOBILE, VILLAGE, VARIETY, GRADE, QTY, UNIT, RATE, AMOUNT, MARKET, PAY_DATE, REMARKS, CHAWL_NO. Dates run from 1 Dec 2025 to 30 Nov 2026, every row falls in its own file's month, and QTY, RATE and AMOUNT are all positive numbers. After Rule 2, rates run from Rs 566 to Rs 3,460 a quintal for purchases and Rs 600 to Rs 3,576 for sales.

These counts come from `scripts/profile.py` (prints counts only, no personal data) and will be confirmed by the pipeline run log.

## 4. Handling rules, column by column

BRD 8 asks the team to propose how each column is handled and agree it with the client before loading. Each rule becomes code with a reason; the raw files are never edited (Annexure A.3).

| Column | Seen in the files (Profile) | Proposed handling | Source |
|---|---|---|---|
| TXN_NO | 49 rows are exact copies of another row; after removing them, 19 numbers still appear twice with different content (38 rows) | Exact copies: keep the first, set the rest aside as "exact duplicate". Same number with different content: load both, list them for the client | R4; client confirmation (Q in section 12) |
| TXN_DATE | Four formats: dd-mm-yyyy, dd/mm/yy, d-Mon-yy, yyyy-mm-dd | Parse all four; dd/mm/yy is day first. A date that fails to parse stops the run (R3) | BRD 8 lists 04-03-2026, 04/03/26, 2026-03-04 and 4-Mar-26 as the same date. Profile: in 476 dd/mm/yy rows the first part is over 12, in none is the second, and every date falls in its own file's month |
| TYPE | purchase, Purchase, PUR, Kharedi / Sale, SALE, sale, Vikri | Map to PURCHASE (3,213 rows) or SALE (534 rows) | BRD 8 |
| PARTY_CODE | Purchases: 420 member codes; blank on 128 purchase rows. Sales: buyer, blank on 90 rows | Keep the code. Missing purchase code: resolve by unique mobile mapping in memory. List unresolved rows by source reference. Never match on name alone | client Q12 |
| PARTY_NAME, MOBILE | Personal data | Check names for test markers in memory alongside codes and remarks. Use mobile for restricted matching. Drop names and mobile numbers before persistence. Never in any table, log, screenshot or the repository | R11, Annexure A.4 |
| (test rows) | 19 rows say TEST, Demo or similar | Set aside as "test row" and listed | R4 |
| VILLAGE | 12 villages on purchases (matches BRD 2); blank on sales | Becomes the village dimension | R9, R17 |
| VARIETY | RED, Red, Lal, Kharif Red / Rabi, Unhal, Unhali, Summer, Garva | Map to RED (kharif) or RABI (stored winter crop) | BRD 8, abbreviations |
| GRADE | A, A grade, Super, Gola, 55mm+ / B, B grade, Golta, Medium / C, Chhatan, Golti, Small | Map to A, B or C | BRD 8 |
| QTY, UNIT | Qtl, Kg, Bags, Gonya | Convert to quintals: Kg / 100, Bags and Gonya x 0.5 except Deola centre Gonya purchases x 0.45 (67 rows). Flag 72 Gonya purchases with unknown centre. Profile: no remark in the files states a weight | Rule 1, R5; client Q6 |
| RATE | 916 rows under 100 | A rate under 100 is per kg: multiply by 100 to get rupees per quintal | Rule 2 |
| AMOUNT | After Rules 1 and 2: 213 rows differ from quantity x rate by more than 1 per cent; 84 more differ by more than 0.5 per cent and at most 1 per cent; 3,401 differ by more than zero and at most 0.5 per cent, and 49 match exactly (all raw rows, absolute difference divided by unrounded converted quantity × converted rate) | Quantity x rate is taken as correct; every differing row is listed, with the size of the difference | Rule 6; tolerance for small differences to confirm (section 12) |
| MARKET | Purchases: Chandwad, Umrane or Deola centre, or blank (792 rows). Sales: Lasalgaon (2 spellings), Pimpalgaon (2 spellings), Vashi, Chandwad, Direct (export) | Purchases: centre from this column; blank shown as "centre not recorded". Sales: map spellings to one market id | R9, R16; client confirmation (section 12) |
| PAY_DATE | Blank on 259 purchase rows; 30 purchases paid before the purchase date | Blank: "not paid / not recorded", listed. Before purchase: listed and not counted as on time until the client says whether these are advances or typing errors | R16, Rule 4; client confirmation (section 12) |
| REMARKS | moisture, rain damage, advance adj, rejected n bags, chawl stock | Extract approved categorical flags and numeric bag-weight exceptions inside the restricted raw stage; never persist free-text remarks outside raw storage | Rule 1; client confirmation (section 12) |
| CHAWL_NO | C1, C2, c2, C3, Chawl-4; blank on 1,427 rows | Map to C1 to C4. Blank April–June Rabi purchases: stored in unassigned chawl. Use the proportional reporting rule in R18. Other blanks unknown | R18, client Q7 |

**Reconciliation (R2, acceptance 1):** for every file, rows received = rows loaded + rows loaded with a correction + rows set aside. The run log records the counts per file; a test fails the build if they do not add up.

**Row register.** Key each of the 3,747 input rows by source file and original data row number. Record one outcome (loaded, loaded with correction, or set aside) and a reason even for unchanged rows (passed checks). Keep all flags on that one entry. For example, a test row that is also a duplicate counts once. Compare the register with all 12 source counts and stop if any key is missing, repeated or extra. The profile covers 3,213 purchases and 534 sales. Final outcome counts require a run and are not claimed here.

## 5. Public market data

Load the market price file exactly as received. Never edit, clean or fill public data. Log every file that fails to load with its source, file name, checksum if available, time, failure reason and retry status. Keep failures out of comparisons, report missing coverage, and retry only from an unchanged source. Store checks separately.

- **What:** daily minimum, maximum and modal price (rupees per quintal) and arrivals for onion at Lasalgaon and Pimpalgaon Baswant, 1 Dec 2025 to the latest date available. (R6, Annexure A.2)
- **Where:** main source CEDA Agri Market Data (Ashoka University), with the Agmarknet portal to fill the latest weeks and data.gov.in as a check. The data quality note says which source each day came from. (LogicVeda market data note, section 2)
- **How:** raw files kept exactly as downloaded, with the download date in the file name, never re-saved in Excel. A market-name mapping (for example "Lasalgaon" and "Lasalgaon(Niphad)") is recorded. Checks: one row per market, variety and day; min <= modal <= max; prices positive. Check units without changing the public data. Keep any calculations in separate reports. Retain public downloads or a download script with checksums, and record source credits and exact retrieval steps. (Data note, section 3)
- **Gaps:** missing days are listed per market, not filled silently. If a comparison uses the previous trading day, the report says so and counts how often. For the acceptance measure, a purchase without a same-day price remains unmatched with the reason; any prior-day comparison is separately labelled and not counted as a same-day match. (R7, acceptance 2)
- **Variety on the day:** Agmarknet may report several onion varieties per day; use only unambiguous variety matches pending client review (Q4). (Data note, section 4; client confirmation)

## 6. Tables (DuckDB over Parquet, built from SQL files in `sql/`)

| Layer | Table | Content | Source |
|---|---|---|---|
| Raw | `raw_txn` | Restricted input files only. Staged Parquet contains file and row references, approved flags and fields excluding names, mobile numbers and free text | R1 |
| Raw | `raw_market` | Public files as downloaded | A.2 |
| Control | `quarantine` | Source file and row number, check name and reason only; no personal data | R2, R4 |
| Control | `run_log` | Rows in, loaded, corrected, set aside, per file and run | R2, A.5 |
| Dimension | `dim_member` | Member code and village only | R9, R11 |
| Dimension | `dim_village`, `dim_centre`, `dim_market`, `dim_calendar` | Reference lists | R9 |
| Fact | `fact_txn` | One row per valid transaction: date, type, member code, village, centre or market, variety, grade, quantity (qtl), rate (Rs/qtl), amount, pay date, chawl, flags | R9 |
| Fact | `fact_market_daily` | Market, date, variety, min, modal, max, arrivals, source | R6, R9 |
| Control | `market_missing_days` | Market and date with no data | R7 |

## 7. Measures (each defined once in `metrics/`, R10)

| Ref | Measure | Definition |
|---|---|---|
| R12 | Average price paid | Sum of purchase amount / sum of quintals, by day, month, variety, grade |
| R13 | Gap to market | Paid rate minus the Lasalgaon reference price on the purchase day, in rupees and per cent. Reference by grade: A = max, B = modal, C = min (Rule 3) |
| R14 | Sale price vs market | Sale rate minus the modal price of the market sold in, on the sale day (Lasalgaon and Pimpalgaon). Direct (export) sales: Lasalgaon maximum on sale day (client Q2). Vashi and Chandwad sales: propose leaving unbenchmarked pending client review (Q3) |
| R15 | Gross margin per quintal | Proposed (Q21): monthly revenue from matched sales less their matched purchase cost, divided by matched sold quintals. Exclude unsold stock, report unmatched volume separately and show no ratio when matched quantity is zero. |
| R16 | Payment delay | Days from purchase date to pay date, by centre and month; share paid within 7 calendar days (Rule 4). Proposed denominator: all valid purchases, with missing or pre-dated payments shown separately and not counted as confirmed on time; confirm with client. |
| R17 | Volume by village | Quintals bought by village and month |
| R18 | Chawl stock | Rabi onion into and out of each chawl, by month, with the original unassigned pool kept intact (Q7). For each month from April to June, split the unassigned Rabi quantity by each chawl’s share of that month’s valid Rabi purchase quintals with a known chawl. If the month has no known quantities, use April–June known quantities. If both totals are zero, keep the pool unassigned and flag it. Keep the source label and count either the split or the pool once. Check that allocations sum to the pool before rounding. |
| R19 | Storage return | Sale value of stored onion, less its value at harvest (Lasalgaon modal in the purchase month; proposed monthly mean of available daily modal prices, pending client review under Q5), less storage loss at 4 per cent a month, less storage cost at Rs 35 per quintal a month (Rule 5). Confirm stock allocation, holding duration, loss valuation and quantity basis with the client; avoid deducting physical loss twice if sale value already reflects it. |
| R20 | Arrivals beside prices | Weekly Lasalgaon arrivals next to prices |

Headline for the board: share of purchased quintals paid at or above the reference price, by month (R13, BRD 4). Propose using matched quintals as the denominator and showing unmatched quintals and match coverage separately. Confirm before publication.

## 8. Checks (pandera, run every time, R3)

- Types parse for every column; dates fall inside Dec 2025 to Nov 2026.
- TYPE, VARIETY, GRADE, UNIT and CHAWL_NO values are in the mapping tables; an unknown value stops the run with a clear message (R3).
- Quantity, rate and amount are positive.
- Pay date not before purchase date (listed when it is).
- Market data: min <= modal <= max, one row per market, variety and day.
- Reconciliation per file (section 4).
- No name or phone number in any output: a test scans tables, logs and the repository (acceptance 7).

Every rule and every measure has an automated test that runs on each pull request (Annexure A.5).

### 8.1 Risks and controls for client review

These are Team 26's proposed controls. The 18 open assumptions in the [decision log](docs/decisions.md) still need a decision.

| Risk | What we will do | Evidence for review |
|---|---|---|
| Missing or double-counted transactions | Track each source file and row once. Separate exact copies and test rows from repeated transaction numbers with different content. Stop publication if any file fails reconciliation. | Per-file totals for loaded, corrected and set-aside rows, with one disposition and all applicable reasons per row |
| Personal details in diagnostics | Use names, mobile numbers and remarks only in restricted processing. Log row references and reason codes. Block release if the privacy scan fails. | Redacted exception report and scan result |
| Incorrect weights or amounts | Apply the confirmed Deola rule. Flag missing centres and show the original and recomputed amounts separately. Keep the rounding tolerance open for review. | Unit exceptions and difference bands by month |
| Misleading price comparisons | Use same-day Lasalgaon prices for purchases. Record source and grade band. Leave missing or ambiguous matches unpriced and explain the gap. | Match coverage and unmatched reasons |
| Misstated payment or storage outcomes | Show missing and pre-dated payments separately. Label the proposed denominator and any FIFO scenario as unapproved. Do not infer opening stock. | Exception counts and decision references Q22 and Q23 |

**Approval limit.** Only the first slice described in section 11 is approved.

## 9. Dashboard, report and data quality note

- **Dashboard (Streamlit, R21):** simple English (client Q19), board view first: gap to market, margin, payment delays and storage return, filtered by month, variety, grade and centre.
- **Views by user (BRD 6):** Board (8) and CEO: dashboard and findings report. Accountant: data quality and payment delays. Storage in-charge: chawl stock and storage return. NABARD officer: a read-only yearly view of paid price against market.
- **Findings report (R22):** at most six pages; each finding names the table it comes from.
- **Data quality note (R23):** every problem found, how it was handled, and how many rows it touched, plus the market data sources and missing days.
- **Existing hand reports (BRD 9):** the Monthly Board Summary (bought, average paid, sold, average sold and closing stock by variety: Red and Rabi) and the Members Paid Late list (member code, purchase date, amount, paid on, days, by month and centre) are rebuilt from the tables. Report net movement pending opening stock at 1 Dec 2025.

**Proposed measurable targets for BRD 10, for client approval:**

| Expectation (BRD 10) | Proposed target |
|---|---|
| Dashboard opens quickly on a laptop | First view loads in under 5 seconds |
| Works on a phone over a hotspot | Usable at 390 px width; no view needs sideways scrolling |
| Every report number is traceable | Each figure in the report cites its table and filter |
| One-command rebuild | `make all` on a clean machine; a second run gives identical tables and counts (acceptance 6) |

## 10. Acceptance (BRD 12) and how we will show it

| # | Criterion | Evidence |
|---|---|---|
| 1 | Monthly counts reconcile | `run_log` and reconciliation test |
| 2 | Every purchase matched to a Lasalgaon price or listed as unmatched | Unmatched list with reasons |
| 3 | One member's week matches by hand and on the dashboard | Member filter on the dashboard |
| 4 | Share paid within 7 days per centre matches a hand count | R16 view by centre and month |
| 5 | Storage return for one chawl and month explained line by line | R19 detail table |
| 6 | Two runs on a clean machine give the same result | CI job runs the pipeline twice |
| 7 | No names or phone numbers outside raw files | Personal data scan test |
| 8 | Client walkthrough passes | Test server ready by 31 Dec |

## 11. Plan (BRD 13)

| Date | Milestone |
|---|---|
| 15 Dec (platform) / 16 Dec (BRD) | First list of questions to the client; team confirms it has read the BRD |
| 17 Dec (Week 1) / 19 Dec (client reply due) | Initial design sent 16 Dec. Replied on 17 Dec. Only the first slice is approved. |
| 22 Dec | First slice: all twelve files loaded and reconciled, one month of public prices joined |
| Week of 21 Dec | One client change, answered in two working days (impact, effort, risk) |
| 26 Dec | Data quality note and clean tables for all months; public data for both markets |
| 31 Dec | All measures and the dashboard on the test address |
| 5 Jan | Client acceptance test findings |
| 8 to 11 Jan | Client walkthrough |
| 12 Jan | Release 1.0 and submission |

**Approval gate.** The first slice is the BRD 13 milestone: all twelve files loaded with counts reconciled and one month of public prices joined. Work beyond it (clean tables for all months, measures, dashboard) does not start until the client gives further written approval beyond the first slice; the date sent and the date approved are recorded in section 15 and in the decision log. The 17 Dec client request asks for a reply by 19 Dec. Submission and approval are separate milestones.

A status note goes to the client every Friday by 6 pm: completed, planned, blocked, and questions pending (BRD 13). Open points not closed by their date appear in it (BRD 15).

## 12. Client decisions and remaining assumptions

The client confirmed Q1, Q2, Q6, Q7, Q12 and Q19 on 15 Dec. Use Lasalgaon for all purchases and Pimpalgaon only for sales there. See [decisions.md](docs/decisions.md) for all 24 submitted items, including proposed assumptions for the remaining 18. Yuvi is the confirmed single point of contact for follow-up. This response does not approve the design.

## 13. Technology, deployment and release

**Technology (Annexure A.1, not negotiable):** Python 3.11+, DuckDB over Parquet, Polars or pandas, pandera for checks, Streamlit for the dashboard, Docker for packaging, GitHub Actions for tests on every pull request. Forecasting tools are not used in this release.

**Deployment:** the dashboard runs at one public test address (BRD 13 "test server", platform submission "live deployment") with access restricted to authorised reviewers unless LogicVeda explicitly approves a public, privacy-safe deployment, built from the tagged source, with no personal data (A.4). Raw client files never go into Git. Prefer deploying only approved pseudonymised or aggregated outputs; keep raw files in restricted storage. The hosting service is chosen by the dashboard owner in the team and recorded in the decision log.

**Release 1.0 deliverables (Annexure A.5):** tagged source, the dashboard address, run logs for all twelve months, the data quality note, this design document, the findings report, a release note, and a demo video of at most 8 minutes.

## 14. Repository and decision log

```
pipeline/   ingest.py  validate.py  market.py
sql/        tables (raw, dimension, fact)
metrics/    one file per measure
dashboard/  Streamlit app
tests/      one test per rule and measure
scripts/profile.py   aggregate input checks
design.md   this document (repository root, as the task asks)
docs/       decisions.md  data_quality_note.md  findings_report.md  release_note.md
data/raw|clean   (not in Git)
Makefile    make ingest | validate | market | build | dashboard | all
.github/workflows/ci.yml
```

A decision log (`docs/decisions.md`) records each client answer and rule change (Annexure A.5). All work goes through reviewed pull requests from each member's own account.

## 15. Approval

| | Name | Date |
|---|---|---|
| Prepared by | Fahad-Data, Team No 26 | |
| Initial design sent to client (v0.4) | Fahad-Data for Team 26 | 16 Dec 2026, 12:18 pm (LogicVeda) |
| Revision prepared (v0.5) | Fahad-Data for Team 26 | 17 Dec 2026 |
| v0.5 sent and provisional feedback received | Swati Pawar via LogicVeda | 17 Dec 2026 |
| Revision prepared (v0.6) | Fahad-Data for Team 26 | 17 Dec 2026 |
| v0.6 sent, changes requested | Swati Pawar via LogicVeda | 17 Dec 2026 |
| Revision prepared (v0.7) | Fahad-Data for Team 26 | 17 Dec 2026 |
| v0.7 sent and approved for first slice only | Swati Pawar, client CEO, based on the summary | 17 Dec 2026, 10:17 am (LogicVeda) |
| Work beyond first slice | Client CEO | Awaiting further written approval |
