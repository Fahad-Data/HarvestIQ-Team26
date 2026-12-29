# BRD Measure Implementation Gap Register

**Project:** HarvestIQ – GVFPC Procurement and Price Analytics
**Period:** December 2025 – November 2026
**Status:** Documentation and planning; expanded implementation awaiting written client approval.

## 1. Purpose

This document maps BRD measures R12–R20 to their required inputs,
existing implementation, proposed SQL files and outstanding work.

It does not authorize implementation beyond the currently approved first slice.

## 2. Measure mapping

| BRD | Measure | Required inputs | Existing implementation | Proposed SQL file |
|---|---|---|---|---|
| R12 | Average price paid to members per quintal, by day, month, variety and grade | txn_day, is_buy, variety, grade, qty_qtl, computed_inr; recorded_inr retained for reconciliation | Use computed_inr (normalized quantity × normalized rate) for the weighted average; retain recorded_inr and amount_difference for reconciliation. Existing monthly_prices view does not provide daily or grade-level results | metrics/r12_average_price_paid.sql |
| R13 | Purchase price against Lasalgaon modal price, including rupee and percentage gap | txn_day, is_buy, variety, grade, inr_qtl, benchmark, gap_inr_qtl, gap_pct | Row-level benchmark and gap calculations exist in measures view | metrics/r13_purchase_market_gap.sql |
| R14 | Sale price against modal price of the market sold in | txn_day, is_buy, sale_market, variety, inr_qtl, benchmark, unmatched_reason | Row-level benchmark and unmatched-reason calculations exist in measures view | metrics/r14_sale_market_comparison.sql |
| R15 | Monthly gross margin per quintal | Purchase and sale quantities, transaction values, dates and approved purchase-sale allocation | No dedicated gross-margin calculation | metrics/r15_gross_margin.sql |
| R16 | Days from purchase to payment and share paid within seven calendar days | txn_day, pay_day, centre, is_buy, payment_days, payment_status | payments view provides monthly and centre-level aggregates | metrics/r16_payment_delays.sql |
| R17 | Purchase volume by village and month | txn_day, is_buy, village_id, qty_qtl | Required source columns exist in the SQL definition; no dedicated result | metrics/r17_village_volume.sql |
| R18 | Rabi onion put into and taken out of each chawl by month | txn_day, is_buy, chawl, variety, qty_qtl | Source columns exist; no dedicated movement result | metrics/r18_chawl_stock.sql |
| R19 | Return on storing onion | Purchase and sale values, quantity, purchase month, storage duration, chawl allocation, storage loss and cost | No dedicated storage-return calculation | metrics/r19_storage_return.sql |
| R20 | Weekly Lasalgaon arrivals alongside prices | Market, date, arrival quantity, arrival unit, modal price and price unit | Public-data source files exist; no verified weekly result table | metrics/r20_weekly_arrivals.sql |

## 3. Existing SQL

Current SQL file:

- `sql/01_clean_transactions.sql`

It defines:

- transactions
- members
- villages
- centres
- markets
- calendar
- measures view
- payments view
- monthly_prices view

The measures view includes:

- modal_context
- benchmark
- unmatched_reason
- payment_days
- amount_difference
- gap_inr_qtl
- gap_pct
- payment_status

These views provide partial calculation support. They are not substitutes for all required measure result tables.

## 4. Required result-table verification

Before a measure is marked complete, its implementation must satisfy:

1. A dedicated result table or explicitly approved result dataset exists.
2. The SQL filename and measure definition are documented.
3. The result has a recorded row count.
4. Required measure columns have no unexpected empty values.
5. Unmatched or unavailable observations have explicit reasons.
6. Results reconcile with source data and approved business rules.
7. Relevant automated tests pass.

Zero-valued measures must not be treated as missing values.

## 5. Outstanding business-rule dependencies

### R12
Confirm grouping dimensions and verify weighted average calculations at daily and monthly levels.

### R13
Verify grade-specific reference prices:
- Grade A: Lasalgaon maximum.
- Grade B: Lasalgaon modal.
- Grade C: Lasalgaon minimum.

### R14
Preserve the approved market mapping and unmatched-market reasons. Direct export uses the Lasalgaon maximum as documented in the existing SQL and decision records.

### R15
Purchase-to-sale matching and cost allocation must be approved and documented. Unsold and unmatched quantities must be reported separately.

### R16
The existing denominator uses all loaded purchases. Missing and pre-dated payment records must remain separately identifiable. Confirm the denominator with the client.

### R17
Village-level purchase volumes must use normalized quantities in quintals.

### R18
Preserve the original unassigned chawl pool. The proposed proportional allocation remains subject to the recorded approval status of Q7.

### R19
Confirm stock allocation, holding duration, storage loss valuation and storage cost treatment. Existing design assumptions include 4% monthly storage loss and Rs 35 per quintal per month, pending confirmation.

### R20
Preserve public data as received. Report missing dates and market coverage. Do not silently fill missing observations or combine varieties without an approved mapping.

## 6. Implementation status

| Item | Status |
|---|---|
| BRD measure definitions | Documented in design.md |
| Required input mapping | Documented in this register |
| Existing SQL support identified | Inspected |
| Dedicated R12–R20 SQL files | Not implemented |
| Dedicated result tables | Not generated or verified |
| Result row counts | Pending |
| Result-column completeness | Pending |
| Measure-level acceptance tests | Pending |
| Expanded client approval | Pending |

## 7. Approval boundary

The recorded client approval covers the first slice only:

- Load and reconcile all twelve monthly transaction files.
- Join one month of public prices.

Further implementation of the complete measures, dashboard and associated outputs must wait for additional written client approval.

This document records preparation and outstanding work. It does not change the agreed project scope or authorize implementation.

## 8. Completion condition

The measure-computation task can be marked complete only after every applicable BRD measure has an implemented and verified result, its SQL definition and filename are documented, row counts and required columns are checked, and the relevant acceptance criteria pass.
