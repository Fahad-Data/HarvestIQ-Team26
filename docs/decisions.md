# HarvestIQ decision log • 15 Dec 2026

Source: Team 26 Client thread, client CEO, 15 Dec 11:44 as displayed. Numbers refer to the submitted list. Design approval is still pending.

## Confirmed by the client

| Q | Decision |
|---|---|
| 1 | All purchases use Lasalgaon. Pimpalgaon applies only to sales there. Keep the BRD grade bands. |
| 2 | Direct export uses the Lasalgaon maximum on the sale date. |
| 6 | Bags are 50 kg. Gonya purchases at Deola are 45 kg per sack. Use the buy point. |
| 7 | April–June Rabi purchases without a chawl entered storage. Preserve them as unassigned chawl. The client described proportional distribution without giving the weights. |
| 12 | Match missing member codes by mobile when possible. Otherwise list unresolved rows. Never use names alone. |
| 19 | Simple English for release 1. Marathi later. |

## Proposed assumptions for team review and communication to the client

These proposals have not been sent or approved. Report unresolved coverage separately.

| Q | Proposed treatment |
|---|---|
| 3 | Keep Vashi and Chandwad sales without a benchmark. Do not substitute a different market. |
| 4 | Match an unambiguous same-variety public quote only. Flag missing or ambiguous mappings. |
| 5 | Use the arithmetic mean of available daily Lasalgaon modal prices in the purchase month for the matching variety. Report days covered. |
| 8 | Use the storage notebook for reconciliation only if supplied and authorised. Keep unassigned stock separate until proportions are known. Other blank chawls remain unknown. |
| 9 | Apply 4% to the remaining stock each month. |
| 10 | Leave opening and absolute closing balances unknown until supplied. Report net movement. |
| 11 | Closing = opening + purchases − sales − storage losses, adjusted for documented transfers by location. |
| 13 | Retain missing centres as unknown. Use 50 kg provisionally for the 72 raw Gonya purchases without a centre and flag them. Never infer Deola from amount. |
| 14 | Keep conflicting transaction numbers with distinct source row keys and flag both for review. |
| 15 | Use recorded quantity as accepted. Flag rejection notes without subtracting twice. |
| 16 | Use the recorded settlement date for advance adjustments if valid. |
| 17 | Exclude pre-dated payments from average delay and flag for review. |
| 18 | Flag every nonzero difference before rounding. Use converted quantity times rate. Preserve reported values for reconciliation. |
| 20 | Divide total value by total quintals separately for purchases and sales. |
| 21 | Monthly margin per sold quintal = (sales revenue − matched purchase cost) / sold quintals for matched lots only. Show unmatched volume. Keep storage costs separate in R19. |
| 22 | Use all valid purchases for the on-time share. Only verified payments on days 0–7 qualify. Average delay uses verified nonnegative intervals. Show missing and pre-dated counts. |
| 23 | Use recorded links first, then FIFO within known chawl and variety if opening inventory is known. Do not force uncertain allocations. |
| 24 | Propose elapsed days / 30 as months. Apply 0.96 raised to that duration for retained quantity. Charge Rs 35 per quintal-month on each period's starting quantity, prorating fractional months. Count lost value once through lower sale proceeds. |

## Checks before publishing

For Q12 match only unique mobile-to-code mappings inside restricted processing. Flag collisions by row reference only. For Q6, 67 raw rows changed. Differences above 1% rose from 148 to 213. Verify the unit basis with the accountant before final reconciliation. These counts include duplicates and tests.
