# HarvestIQ | First-slice findings

Team 26 • 2 January 2027 • Internal draft for the 5 January discussion

## What is ready to review?

The 12 monthly inputs from December 2025 to November 2026 reconcile. Of 3,747 records, 3,679 were loaded and 68 were set aside (49 duplicate copies and 19 test entries). No correction was counted separately. The same inputs reproduced the same ten tables and views. See the [quality note](data_quality_note.md) for the checks and monthly breakdown.

## Which records need a decision?

Of 125 retained purchases with no code, 108 had a unique valid phone match under the working rule. The remaining 17 purchases stay in aggregate totals and remain unresolved. They do not necessarily represent 17 different people.

| File month | Unresolved | File month | Unresolved |
|---|---:|---|---:|
| Dec 2025 | 1 | Jun 2026 | 1 |
| Jan 2026 | 2 | Jul 2026 | 3 |
| Feb 2026 | 1 | Aug 2026 | 1 |
| Mar 2026 | 0 | Sep 2026 | 2 |
| Apr 2026 | 1 | Oct 2026 | 1 |
| May 2026 | 4 | Nov 2026 | 0 |

The gap between 420 distinct codes and 1,140 requested statements is a planning risk. We cannot verify 720 unmatched members or infer zero activity. No individual statements are approved. Keep this change request separate from the current release.

## What did the November check establish?

On 2 January the client approved the November method only. Of 225 retained transactions, 125 had an eligible same-day benchmark (55.6%). All 111 earlier prices were reproduced and 14 rows gained a match. This result measures coverage. It cannot establish fair pricing for the year or support member statements.

| November flow | Retained | Matched | Unmatched |
|---|---:|---:|---:|
| Purchases | 191 | 107 | 84 |
| Sales | 34 | 18 | 16 |
| Total | 225 | 125 | 100 |

Among the 100 unmatched rows, 87 lack an observation for the market and day, eight sales involve other markets, one lacks a qualifying variety and four purchases are excluded by grade. The client declined the 18 November Lasalgaon Red FAQ exception. Two B and two C purchases stay unmatched. No price was carried forward.

See the [quality note](data_quality_note.md) and [reproducible check](../scripts/november.py). The file and CSV record identify each retained row exactly once.

## Decisions for the review

- Preserve unknown identities and flag the 71 Gonya purchases with missing centre. Confirm the weight rule before relying on those quantities.
- Review the [decision log](decisions.md) with the client. Keep the 18 open points provisional until written confirmation.
- Record the client's feedback after the meeting. Further scope and release approval are pending.
