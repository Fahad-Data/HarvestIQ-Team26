# Agmarknet Market Data – Source and Download Notes

## 1. Purpose

Daily onion market prices and arrivals collected for Girna Valley Farmer Producer Company Ltd. (GVFPC), as required for the HarvestIQ project.

## 2. Source

- Source: Agmarknet (Government of India)
- Portal: https://agmarknet.gov.in/
- Report: Daily Price and Arrival
- Download date: 2026-12-28
- Download time recorded: 20:36:52 (local system time)

## 3. Data Scope

- Commodity: Onion
- State: Maharashtra
- District: Nashik
- Reporting period: 2025-12-01 to 2026-11-30
- Markets:
  - APMC Lasalgaon
  - APMC Pimpalgaon Baswant
- Variety filter: All Varieties
- Grade filter: All Grades

## 4. Raw Files

| Market | Repository file | Records |
|---|---|---:|
| APMC Lasalgaon | data/raw/agmarknet/lasalgaon_onion_2025-12_to_2026-11.csv | 333 |
| APMC Pimpalgaon Baswant | data/raw/agmarknet/pimpalgaon_baswant_onion_2025-12_to_2026-11.csv | 370 |

## 5. Fields and Units

- Minimum Price: Rs./Quintal
- Maximum Price: Rs./Quintal
- Modal Price: Rs./Quintal
- Arrival Quantity: Metric Tonnes
- Date field: Arrival Date

The original downloaded CSV files are retained unchanged. No missing values have been filled or estimated.

## 6. Initial Data Quality Checks

| Check | Lasalgaon | Pimpalgaon Baswant |
|---|---:|---:|
| Total records | 333 | 370 |
| Distinct reported dates | 266 | 289 |
| Expected calendar days | 365 | 365 |
| Missing calendar dates | 99 | 76 |
| Missing minimum prices | 0 | 0 |
| Missing maximum prices | 0 | 0 |
| Missing modal prices | 0 | 0 |
| Missing arrival quantities | 0 | 0 |
| Invalid numeric price rows | 0 | 0 |

Price validation was performed after converting the price columns to numeric values.

## 7. Missing Dates

Missing dates are documented in:

data/interim/agmarknet_missing_dates.csv

- APMC Lasalgaon: 99 dates without a record.
- APMC Pimpalgaon Baswant: 76 dates without a record.
- Total missing-date entries: 175.

These dates indicate no record in the downloaded report. They have not been classified as holidays or confirmed data gaps. Further source/client confirmation may be needed.

## 8. Variety Coverage

- APMC Lasalgaon: Red, Unhali and Other.
- APMC Pimpalgaon Baswant: Pole, Unhali and Other.

The report was downloaded with All Varieties and All Grades selected. Variety-level records have been retained separately. No variety aggregation has been performed.

## 9. Important Notes

1. Raw Agmarknet downloads must remain unchanged.
2. Do not fill missing dates with estimated prices or arrivals.
3. Preserve the original price and arrival units during ingestion.
4. Convert units only in a documented downstream comparison process, if required.
5. Confirm the appropriate variety/grade comparison with the client before aggregating varieties.
6. The report's date field is Arrival Date; confirm its interpretation for price-date comparisons if needed.


## 10. Raw File Integrity

SHA-256 checksums recorded on 2026-12-28:

| File | SHA-256 |
|---|---|
| lasalgaon_onion_2025-12_to_2026-11.csv | 4D4A8E616FABC1CCEC0A98CC44AA66B4DF8360FBCD2F340D7B5BC32367E7177B |
| pimpalgaon_baswant_onion_2025-12_to_2026-11.csv | 8D9001FC828DB4AEEC46DA561EA75EA7973B06E731C135593CFD8266F8CF7126 |

Both copied files were verified against their original downloaded files using SHA-256. The hashes matched.

The raw CSV files and missing-date CSV are stored locally in the repository data folders. They are excluded from Git by the existing .gitignore rules.
