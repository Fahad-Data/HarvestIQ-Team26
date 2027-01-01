# HarvestIQ | First-slice review | 1 January 2027

Prepared by Fahad Abdullah Alamoudi, Team 26. This is release preparation. No production tag, client acceptance or member statement run has been authorised.

## Reproduce the checks

Use a clean checkout with Docker and Git. From the repository root, run the following in a POSIX shell. The build uses tracked files only. Keep private inputs outside the checkout.

```sh
git archive HEAD | docker build -t harvestiq-check - && docker run --rm --network none harvestiq-check
```

Without Docker, install the packages in requirements.txt in a Python 3.11 or 3.12 virtual environment and run `python -m unittest discover -s tests -v`. The synthetic test creates a ZIP with 12 months, loads it twice, checks four retained rows per month out of six, and compares ten relations in both directions. A null price gap means no comparison is available.

## Private run without market files

From that environment, run `python -m pipeline.clean /private/input.zip /private/run01`. Use a new destination outside Git each time. The parent directory must already exist. No source file is edited. Do not attach any input archives, databases, row registers or member details to the pull request.

| Control | Evidence | Expected result on current inputs |
|---|---|---|
| Monthly balance | outcome_counts.csv | 12 monthly balances, 3,747 received, 3,679 retained, 68 excluded |
| Exceptions | row_outcomes.csv | 49 duplicate copies and 19 test rows |
| Identity | transactions | 3,679 unique file and CSV record pairs |
| Price coverage | measures | No quotes supplied, all benchmarks and price gaps null |
| Payments | payments | 1,706 timely out of 3,152 purchases |

A separate CSV recount used retained row keys and calendar days 0 through 7. It agreed with DuckDB across 48 month and centre combinations. Missing centres stay in their own group. The November check below is a reference for the manual walkthrough.

| November 2026 | Buys | Timely | Late | Missing | Pre-dated |
|---|---:|---:|---:|---:|---:|
| Chandwad | 45 | 24 | 17 | 3 | 1 |
| Deola | 41 | 17 | 22 | 2 | 0 |
| Umrane | 54 | 31 | 20 | 3 | 0 |
| Unknown | 51 | 23 | 25 | 3 | 0 |
| Total | 191 | 95 | 84 | 11 | 1 |

## Before release

- Review [findings](findings_report.md), [data quality](data_quality_note.md), [design](../design.md) and [open decisions](decisions.md) with the client. Record actual feedback and written approval.
- Verify both original exports and the November join. Demonstrate the member-week comparison and a storage calculation with confirmed inputs.
- Check the dashboard on a phone and laptop, verify a clean rebuild, inspect all logs for private data and run the client walkthrough.
- Record a narrated demonstration and capture actual timestamps. Require review and passing checks on the intended release commit before any tag.
