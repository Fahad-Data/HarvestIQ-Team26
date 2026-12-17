# HarvestIQ decision log • 17 Dec 2026

Source: Team 26 Client thread, client CEO, 15 Dec 11:44 as displayed. Numbers refer to the submitted list. Design approval is still pending.

## 17 Dec 2026 | Design review

Team 26 sent v0.5 in the new approval thread on 17 Dec. Swati gave a provisional response based on the summary. No design approval was given. Keep work to the first slice.

- Swati confirmed the rules below again. For Q6, other sacks weigh 50 kg. Determine Deola from the purchase point.
- For Q7, split unassigned stored stock in proportion for reporting. Keep each source row as unassigned. The weights and period have not been provided. See Q8.
- Preserve public prices and arrivals exactly as received. Do not edit, clean or fill them. Keep check results and match references separately.
- Account for all 3,747 rows by source file, row number, outcome and reason. Keep assumptions explicit. Use simple English now and Marathi later.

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

| Q | Proposed treatment |
|---|---|
| 3 | **Team 26 assumption (unapproved)** — Keep Vashi and Chandwad sales without a benchmark. Do not substitute a different market. |
| 4 | **Team 26 assumption (unapproved)** — Match an unambiguous same-variety public quote only. Flag missing or ambiguous mappings. |
| 5 | **Team 26 assumption (unapproved)** — Use the arithmetic mean of available daily Lasalgaon modal prices in the purchase month for the matching variety. Report days covered. |
| 8 | **Team 26 assumption (unapproved)** — Use the storage notebook for reconciliation only if supplied and authorised. Request the client's weights and period. Until supplied, show the unassigned total. Once confirmed, multiply this total by each share in a separate view. Require shares to sum to 100% and exclude the original pool from allocated totals. Other blank chawls remain unknown. |
| 9 | **Team 26 assumption (unapproved)** — Apply 4% to the remaining stock each month. |
| 10 | **Team 26 assumption (unapproved)** — Leave opening and absolute closing balances unknown until supplied. Report net movement. |
| 11 | **Team 26 assumption (unapproved)** — Closing = opening + purchases − sales − storage losses, adjusted for documented transfers by location. |
| 13 | **Team 26 assumption (unapproved)** — Retain missing centres as unknown. Use 50 kg provisionally for the 72 raw Gonya purchases without a centre and flag them. Never infer Deola from amount. |
| 14 | **Team 26 assumption (unapproved)** — Keep conflicting transaction numbers with distinct source row keys and flag both for review. |
| 15 | **Team 26 assumption (unapproved)** — Use recorded quantity as accepted. Flag rejection notes without subtracting twice. |
| 16 | **Team 26 assumption (unapproved)** — Use the recorded settlement date for advance adjustments if valid. |
| 17 | **Team 26 assumption (unapproved)** — Exclude pre-dated payments from average delay and flag for review. |
| 18 | **Team 26 assumption (unapproved)** — Flag every nonzero difference before rounding. Use converted quantity times rate. Preserve reported values for reconciliation. |
| 20 | **Team 26 assumption (unapproved)** — Divide total value by total quintals separately for purchases and sales. |
| 21 | **Team 26 assumption (unapproved)** — Monthly margin per sold quintal = (sales revenue − matched purchase cost) / sold quintals for matched lots only. Show unmatched volume. Keep storage costs separate in R19. |
| 22 | **Team 26 assumption (unapproved)** — Use all valid purchases for the on-time share. Only verified payments on days 0–7 qualify. Average delay uses verified nonnegative intervals. Show missing and pre-dated counts. |
| 23 | **Team 26 assumption (unapproved)** — Use recorded links first, then FIFO within known chawl and variety if opening inventory is known. Do not force uncertain allocations. |
| 24 | **Team 26 assumption (unapproved)** — Propose elapsed days / 30 as months. Apply 0.96 raised to that duration for retained quantity. Charge Rs 35 per quintal-month on each period's starting quantity, prorating fractional months. Count lost value once through lower sale proceeds. |

## Checks before publishing

For Q12 match only unique mobile-to-code mappings inside restricted processing. Flag collisions by row reference only. For Q6, 67 raw rows changed. Differences above 1% rose from 148 to 213. Verify the unit basis with the accountant before final reconciliation. These counts include duplicates and tests.
