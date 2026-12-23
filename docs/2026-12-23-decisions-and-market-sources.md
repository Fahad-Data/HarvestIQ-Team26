# Decision log addendum | 23 December 2026

## Member statements before the February meeting

This entry supplements the [interim decision log](decisions.md) following the CEO's 11:31 am message. The change request remains open. No statement run has been authorised.

- **Verification date unknown.** There is no confirmed date for reconciling the 720 identities and no reliable last verification date for pre-February issuance. The 5 January milestone covers a preliminary restricted exception list only.
- **Planning only.** The estimate of 32 person-days for all 1,140 statements is a sensitivity calculation. It gives neither a firm effort commitment nor a calendar deadline.
- **Conditional outcome.** Under the limited proposal, 420 verified code matches would receive statements. The other 720 would receive pending notices only and no statement before February unless an authorised roster arrives and their identities are verified. Counts are planning assumptions. Roster receipt alone does not clear exceptions.
- **Transfer pending.** The CEO must confirm the company-approved restricted transfer channel and designate an authorised custodian and verifier. No names, contact information, links granting access or roster contents in Git or team chat.
- **No calculation changes.** Keep the interim modal display separate and retain the existing grade benchmarks.

---

# Onion market sources | 23 December 2026

Partial secondary data for a pilot. The annual Agmarknet download and comparison against official reports remain open. Each interval below is inclusive. A missing day means no observation in this capture. It does not establish a market closure.

## Source and method

Collected on 23 December 2026. Open the following market pages for Nashik, Maharashtra. Preserve separate markets and varieties. Exclude satellite markets such as Vinchur and Niphad.

| Source market | Project key | Daily price bands | Arrival cards |
|---|---|---|---|
| Lasalgaon | lasalgaon | [KisanRates](https://kisanrates.com/en/rate/pyaz/maharashtra/nashik/lasalgaon/) | [AgMart](https://agmart.in/maharashtra-lasalgaon-apmc) |
| Pimpalgaon Baswant | pimpalgaon | [KisanRates](https://kisanrates.com/en/rate/pyaz/maharashtra/nashik/pimpalgaon-baswant/) | [AgMart](https://agmart.in/maharashtra-pimpalgaon-baswant-apmc) |

1. Extract the four 30-row KisanRates onion histories by code. Save market, date, variety, daily minimum, maximum and modal in INR per quintal. Keep December 2026 in the capture but exclude it from the analysis window.
2. Select each sampled date on AgMart, check the displayed date and extract the crop cards automatically. For Onion only use volume in tonnes (multiply by 10 for quintals) and modal for cross-checks. Discard 52-week ranges. Never substitute an arrival card for a daily band.
3. Require unique market/date/variety keys and positive minimum ≤ modal ≤ maximum. Compare exact keys across sources. Hold conflicts out of the pilot. Map Red to RED and Unhali to RABI provisionally. Leave Pole unmapped. No carry-forward or manual data edits.
4. Left join the two coverage counts separately onto each market calendar from 2025-12-01 through 2026-11-30. Count a date once if any variety is present. Missing varieties can still prevent individual matches.

## Coverage and missing dates

### lasalgaon

**KisanRates price bands** — 39 observations on 27 dates. Missing on 338 dates.

2025-12-01 to 2026-10-21, 2026-10-25, 2026-11-01, 2026-11-05 to 2026-11-12, 2026-11-15, 2026-11-22, 2026-11-28

**AgMart arrivals** — 18 observations on 9 dates. Missing on 356 dates.

2025-12-01 to 2026-11-17, 2026-11-22, 2026-11-27 to 2026-11-29

### pimpalgaon

**KisanRates price bands** — 28 observations on 18 dates. Missing on 347 dates.

2025-12-01 to 2026-10-30, 2026-11-01 to 2026-11-02, 2026-11-05 to 2026-11-11, 2026-11-13, 2026-11-15, 2026-11-22, 2026-11-29

**AgMart arrivals** — 16 observations on 8 dates. Missing on 357 dates.

2025-12-01 to 2026-11-19, 2026-11-22, 2026-11-27, 2026-11-29

## Quality check

29 overlapping observations, 0 modal disagreements. Retained 55 price bands for exploratory matching. Coverage is insufficient to describe annual performance. Both websites can draw on the same underlying feed. Agreement does not certify accuracy.

The following SHA-256 hashes identify the frozen machine captures, not full website files. The rolling windows may change. Hashes were identical before and after processing.

- `prices.json` — `3c47760c0a91f5176ed1663531302ecca2bfc55a74edde9d8242f9510b2761c9`
- `arrival_cards.json` — `4080978f80ed822fd1d42a48ee3df8a14a637b83973206e1c7199da520e9e3e6`
