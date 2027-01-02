# HarvestIQ decision log • 17 Dec 2026

Source: Team 26 Client thread, client CEO, 15 Dec 11:44 as displayed. Numbers refer to the submitted list. Design v0.7 is approved only for the first slice.

## 17 Dec 2026, 10:17 am | Limited approval

Swati Pawar, LogicVeda design approval thread, after reviewing the summary: “I approve design v0.7 for the first slice. Please keep to the first slice until I give further written approval.”

Scope: load and reconcile the 12 monthly files and join one month of market prices. No expansion to the full build. This does not turn the 18 proposals into confirmed decisions. Keep this log current and report any failed file loads in the next client update.

## 17 Dec 2026 | Earlier design review

Team 26 sent v0.5 in the new approval thread on 17 Dec. Swati gave a provisional response based on the summary. No design approval was given. Keep work to the first slice.

- Swati confirmed the rules below again. For Q6, other sacks weigh 50 kg. Determine Deola from the purchase point.
- For Q7, split unassigned stored stock in proportion for reporting. Keep each source row as unassigned. Apply the proposed basis below. Q8 covers the notebook.
- Preserve public prices and arrivals exactly as received. Do not edit, clean or fill them. Keep check results and match references separately.
- Account for all 3,747 rows by source file, row number, outcome and reason. Keep assumptions explicit. Use simple English now and Marathi later.

### 17 Dec follow-up to v0.6

Swati requested the split method, the reason and client position for every assumption, and a log of failed market loads. Approval was pending at this stage.

**Q7 client rule.** April–June Rabi purchases with a blank chawl are stored, split proportionally and labelled unassigned chawl. Do not double count.

**Team 26 assumption (allocation basis, unapproved).** For each month, multiply the unassigned quantity by the known valid Rabi purchase quintals for that chawl divided by the total known for all chawls that month. This follows observed volume instead of assuming equal sizes. If that total is zero use April–June known volumes. If still zero, flag the pool as unassigned. Retain the source label. Use the split in place of the pool in totals and check equality before rounding. Swati specified proportional allocation, not the weight formula.

**Public prices.** Load exactly as received. Log every failed file, source, available checksum, time, reason and retry status. Do not edit, clean or fill prices.

## Confirmed by the client

| Q | Decision |
|---|---|
| 1 | All purchases use Lasalgaon. Pimpalgaon applies only to sales there. Keep the BRD grade bands. |
| 2 | Direct export uses the Lasalgaon maximum on the sale date. |
| 6 | Bags are 50 kg. Gonya purchases at Deola are 45 kg per sack. Use the buy point. |
| 7 | April–June Rabi purchases without a chawl entered storage. Preserve them as unassigned chawl. The client described proportional distribution without giving the weights. |
| 12 | Match missing member codes by mobile when possible. Otherwise list unresolved rows. Never use names alone. |
| 19 | Simple English for release 1. Marathi later. |

## Team 26 assumptions awaiting client review

Submitted on 16 Dec 2026. The client requested explicit attribution of each assumption, particularly Q18, Q22 and Q23. None of these 18 assumptions has been approved. Only the first data slice may proceed. Report unresolved coverage separately.

| Q | Team assumption | Why | What Swati told us |
|---|---|---|---|
| 3 | **Team 26 assumption (unapproved)** — Keep Vashi and Chandwad sales without a benchmark. Do not substitute a different market. | A different market could distort the gap. | Pimpalgaon only for sales there. No Vashi or Chandwad ruling. |
| 4 | **Team 26 assumption (unapproved)** — Match an unambiguous same-variety public quote only. Flag missing or ambiguous mappings. | Mixing varieties could distort the reference price. | Leave public files unchanged. No variety rule given. |
| 5 | **Team 26 assumption (unapproved)** — Use the arithmetic mean of available daily Lasalgaon modal prices in the purchase month for the matching variety. Report days covered. | A monthly average limits the effect of a single unusual day. | Undecided on 15 Dec. Record the team assumption. |
| 8 | **Team 26 assumption (unapproved)** — Use the storage notebook for reconciliation only if supplied and authorised. Use the Q7 method above. Other blank chawls remain unknown. | The transaction files alone cannot verify physical balances. | Split April–June blank Rabi stock in proportion and label it unassigned. Notebook availability undecided. |
| 9 | **Team 26 assumption (unapproved)** — Apply 4% to the remaining stock each month. | Stock already lost cannot lose weight again. | Undecided on 15 Dec. Record the team assumption. |
| 10 | **Team 26 assumption (unapproved)** — Leave opening and absolute closing balances unknown until supplied. Report net movement. | Flows alone cannot prove opening inventory. | Undecided on 15 Dec. Record the team assumption. |
| 11 | **Team 26 assumption (unapproved)** — Closing = opening + purchases − sales − storage losses, adjusted for documented transfers by location. | Transfers change local balances without changing the team total. | Undecided on 15 Dec. Record the team assumption. |
| 13 | **Team 26 assumption (unapproved)** — Retain missing centres as unknown. Use 50 kg provisionally for the 72 raw Gonya purchases without a centre and flag them. Never infer Deola from amount. | Use the general sack rule where the Deola exception cannot be verified. | Use the buy point. Deola Gonya 45 kg, all other sacks 50 kg. No separate missing-centre instruction. |
| 14 | **Team 26 assumption (unapproved)** — Keep conflicting transaction numbers with distinct source row keys and flag both for review. | One number can refer to two distinct trades. | Undecided on 15 Dec. Record the team assumption. |
| 15 | **Team 26 assumption (unapproved)** — Use recorded quantity as accepted. Flag rejection notes without subtracting twice. | A second deduction could understate accepted volume. | Undecided on 15 Dec. Record the team assumption. |
| 16 | **Team 26 assumption (unapproved)** — Use the recorded settlement date for advance adjustments if valid. | An advance note alone does not prove when settlement occurred. | Undecided on 15 Dec. Record the team assumption. |
| 17 | **Team 26 assumption (unapproved)** — Exclude pre-dated payments from average delay and flag for review. | Negative delays may reflect advances or entry errors. | Undecided on 15 Dec. Record the team assumption. |
| 18 | **Team 26 assumption (unapproved)** — Flag every nonzero difference before rounding. Use converted quantity times rate. Preserve reported values for reconciliation. | Preserve small differences until a tolerance is agreed. | Explicitly undecided on 16 Dec. Record as our assumption. |
| 20 | **Team 26 assumption (unapproved)** — Divide total value by total quintals separately for purchases and sales. | A weighted average reflects the actual volume traded. | Undecided on 15 Dec. Record the team assumption. |
| 21 | **Team 26 assumption (unapproved)** — Monthly margin per sold quintal = (sales revenue − matched purchase cost) / sold quintals for matched lots only. Show unmatched volume. Keep storage costs separate in R19. | Unsold purchases should not reduce the margin on sold stock. | Undecided on 15 Dec. Record the team assumption. |
| 22 | **Team 26 assumption (unapproved)** — Use all valid purchases for the on-time share. Only verified payments on days 0–7 qualify. Average delay uses verified nonnegative intervals. Show missing and pre-dated counts. | Dropping missing payments could overstate timely payment. | Explicitly undecided on 16 Dec. Record as our assumption. |
| 23 | **Team 26 assumption (unapproved)** — Use recorded links first, then FIFO within known chawl and variety if opening inventory is known. Do not force uncertain allocations. | Known links are strongest. Unknown opening stock makes lot assignment unreliable. | Explicitly undecided on 16 Dec. Record as our assumption. |
| 24 | **Team 26 assumption (unapproved)** — Propose elapsed days / 30 as months. Apply 0.96 raised to that duration for retained quantity. Charge Rs 35 per quintal-month on each period's starting quantity, prorating fractional months. Count lost value once through lower sale proceeds. | A fixed convention makes partial months reproducible. | Undecided on 15 Dec. Record the team assumption. |

## Checks before publishing

For Q12 match only unique mobile-to-code mappings inside restricted processing. Flag collisions by row reference only. For Q6, 67 raw rows changed. Differences above 1% rose from 148 to 213. Verify the unit basis with the accountant before final reconciliation. These counts include duplicates and tests.


## 22 December 2026 | Member statements and the grade comparison

Recorded 23 December from the client thread. These entries update the display and change request only.

- **Confirmed by the CEO, 17:55.** Keep the same-day Lasalgaon maximum for A, modal for B and minimum for C as the audited comparison. Show the modal for all grades in a separate labelled column for context only. A sample statement is authorised for review. Do not replace the benchmark.
- **Unverified planning assumption, 19:14.** Of 1,140 requested statements, 420 members appear matchable by code. The other 720 (63.2%) are at risk pending roster reconciliation. This is not a verified unmatched count. Do not issue statements for unverified identities. Request the authorised roster and keep it and the exception list outside Git.
- **Proposed scope, not approved.** The 500-unmatched effort scenario is distinct from the 720-at-risk assumption. January estimate: 24 person-days total including 8 for the 420 code matches. Defer advanced filters, extra charts, drill-downs and custom exports if accepted. Re-estimate if the case changes.
- **Requested for 5 January 2027.** A restricted preliminary list identifying each pending member and the reason is subject to roster access and delivery confirmation. Use codes in project outputs. No list of names in the repository, logs or dashboard. The coordinator still needs to confirm feasibility and obtain a written decision before a full run.


## 23 December 2026 | Interim display instruction and January scope

- **Interim instruction, not a final decision.** The CEO clarified that the Chairman's request to show Lasalgaon modal for all grades is interim. This supersedes the display status in the 22 December entry. Retain the audited A maximum, B modal and C minimum, with the modal shown separately. Existing dashboard calculations and figures stay unchanged.
- **Only scope requested for approval:** the limited January case, 24 person-days including 8 for the 420 code matches, based on the 500-unmatched effort scenario. No statement for the 720 before the February meeting. The preliminary restricted list is due 5 January 2027. Identity verification requires an authorised roster.
- **Sensitivity only:** issuing all 1,140 is outside this request. Extrapolating the extra 16 days for 500 cases over 720 cases gives 8 + 16 × 720 / 500 = 31.04, rounded up to 32 person-days. This is a planning estimate subject to roster quality and verification, not a delivery commitment.

## 2 January 2027 | November method only

Swati Pawar, design thread at 3:27 pm as displayed, approved the November method from the summary. She did not confirm final figures or authorise statements or a wider build. The 18 proposal rows above retain their individual assumptions, reasons and client positions. Keep the 17 unresolved purchases unassigned. Their file and row references belong only in the restricted channel.

- **Source control.** Both 28 December fingerprints matched after restoring text line endings. The [public files from Yuvi](https://github.com/Fahad-Data/HarvestIQ-Team26/tree/5fefaf08983fedf4cbca6e684b876ffe966e6198/docs/week3-public-market-data) contain 333 Lasalgaon rows on 266 dates and 370 Pimpalgaon Baswant rows on 289 dates. The 99 and 76 dates without observations reconcile. A missing date alone does not establish closure.
- **Working eligibility rule.** Use the exact market, same date and variety, INR per quintal, Local only. Map Red to RED and Unhali to RABI. Use Lasalgaon maximum for purchase A, modal for B and minimum for C. No forward fill. Do not equate Pole or Other with a named variety. A market grade is separate from a purchase grade.
- **Exception declined at 3:32 pm on 2 January.** Swati explicitly declined the proposed exception for 18 November Lasalgaon Red FAQ. The proposal required comparable quality, same date, market, variety and unit and no eligible Local quote. The general FAQ policy remains undecided. Keep two grade B and two grade C purchases unmatched. Do not apply the FAQ benchmark.
- **November result.** 107/191 purchases and 18/34 sales matched. All 111 earlier comparisons retained the same benchmark, with 14 additional matches. Of the remaining 100, 87 lack a market date, eight involve other markets, one lacks an eligible variety and four are held for FAQ. This supersedes the provisional 111/225 pilot in the 1 January drafts.
- **Separate change request.** The limited scope was withdrawn on 1 January. Only 32 person-days for 1,140 statements remains a planning estimate. The 720 are a risk estimate. The 4 January decision is pending. If no firm estimate is available by 5 January, recommend keeping the current release and issuing no individual statements. No commitment is implied.
