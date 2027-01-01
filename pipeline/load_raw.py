
"""Load verified source CSV records and validation outcomes into DuckDB.

Raw records are preserved as strings. Validation outcomes are stored
separately; set-aside rows are never removed from raw_transactions.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import os
import tempfile
import zipfile
from pathlib import Path

import duckdb

from pipeline.validate import FIELDS, validate_archive


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


def read_csv_rows(path, expected_fields):
    """Read source CSV without converting values or empty strings."""
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)

        if reader.fieldnames != expected_fields:
            raise ValueError(
                f"Unexpected columns in {path.name}: {reader.fieldnames}"
            )

        rows = []
        for row_number, row in enumerate(reader, start=1):
            if None in row:
                raise ValueError(
                    f"Extra fields in {path.name}, data row {row_number}"
                )

            if any(value is None for value in row.values()):
                raise ValueError(
                    f"Missing fields in {path.name}, data row {row_number}"
                )

            rows.append(tuple(row[field] for field in expected_fields))

    return rows


def read_report(path):
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def create_database(archive, database_path, validation_output):
    archive = Path(archive).resolve()
    database_path = Path(database_path).resolve()
    validation_output = Path(validation_output).resolve()

    if not archive.is_file():
        raise FileNotFoundError(archive)

    if database_path.exists():
        raise FileExistsError(
            f"Database already exists; refusing to overwrite: {database_path}"
        )

    database_path.parent.mkdir(parents=True, exist_ok=True)

    if validation_output.exists():
        raise FileExistsError(
            f"Validation output already exists: {validation_output}"
        )

    validation_output.mkdir(parents=True)

    # Reuse the repository's existing validation rules.
    validate_archive(archive, validation_output)

    outcomes = read_report(validation_output / "row_outcomes.csv")
    column_checks = read_report(validation_output / "column_checks.csv")
    outcome_counts = read_report(validation_output / "outcome_counts.csv")

    expected_months = {
        name
        for name in zipfile.ZipFile(archive).namelist()
        if name.lower().endswith(".csv")
    }

    if len(expected_months) != 12:
        raise ValueError("Expected exactly 12 CSV files in the archive")

    if len(outcomes) != sum(int(row["received"]) for row in outcome_counts):
        raise ValueError("Outcome row count does not match monthly totals")

    outcome_keys = set()
    for row in outcomes:
        key = (row["source_file"], int(row["csv_record"]))
        if key in outcome_keys:
            raise ValueError(f"Duplicate outcome key: {key}")
        outcome_keys.add(key)

    if {row["source_file"] for row in outcomes} != expected_months:
        raise ValueError("Outcome report does not cover the archive files")

    temp_db = database_path.with_name(database_path.stem + ".tmp.duckdb")
    if temp_db.exists():
        raise FileExistsError(
            f"Temporary database already exists; inspect it before retrying: {temp_db}"
        )

    connection = duckdb.connect(str(temp_db))

    try:
        connection.execute("BEGIN TRANSACTION")
        source_columns = ", ".join(
            f'"{field}" VARCHAR' for field in FIELDS
        )

        connection.execute(
            f"""
            CREATE TABLE raw_transactions (
                {source_columns},
                source_file VARCHAR NOT NULL,
                csv_record BIGINT NOT NULL,
                PRIMARY KEY (source_file, csv_record)
            )
            """
        )

        connection.execute(
            """
            CREATE TABLE row_outcomes (
                source_file VARCHAR NOT NULL,
                source_row BIGINT NOT NULL,
                reason VARCHAR NOT NULL,
                review_fields VARCHAR NOT NULL,
                csv_record BIGINT NOT NULL,
                status VARCHAR NOT NULL,
                PRIMARY KEY (source_file, csv_record)
            )
            """
        )

        connection.execute(
            """
            CREATE TABLE monthly_load_summary (
                source_file VARCHAR PRIMARY KEY,
                received BIGINT NOT NULL,
                loaded BIGINT NOT NULL,
                corrected BIGINT NOT NULL,
                set_aside BIGINT NOT NULL,
                reconciliation_difference BIGINT NOT NULL,
                source_sha256 VARCHAR NOT NULL
            )
            """
        )

        raw_insert = (
            f"INSERT INTO raw_transactions VALUES "
            f"({', '.join(['?'] * (len(FIELDS) + 2))})"
        )

        outcome_insert = """
            INSERT INTO row_outcomes
            VALUES (?, ?, ?, ?, ?, ?)
        """

        summary_insert = """
            INSERT INTO monthly_load_summary
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """

        outcome_by_key = {
            (row["source_file"], int(row["csv_record"])): row
            for row in outcomes
        }

        monthly_outcomes = {
            row["source_file"]: row for row in outcome_counts
        }

        monthly_checks = {
            row["source_file"]: row for row in column_checks
        }

        with zipfile.ZipFile(archive) as zipped:
            for source_file in sorted(expected_months):
                with tempfile.NamedTemporaryFile(
                    suffix=".csv", delete=False
                ) as extracted:
                    extracted_path = Path(extracted.name)
                    extracted.write(zipped.read(source_file))

                try:
                    source_rows = read_csv_rows(extracted_path, FIELDS)
                    source_hash = sha256_file(extracted_path)
                finally:
                    extracted_path.unlink(missing_ok=True)

                if not source_rows:
                    raise ValueError(f"No source rows in {source_file}")

                for source_row, values in enumerate(source_rows, start=1):
                    csv_record = source_row + 1
                    key = (source_file, csv_record)

                    if key not in outcome_by_key:
                        raise ValueError(f"Missing validation outcome: {key}")

                    connection.execute(
                        raw_insert,
                        list(values) + [source_file, csv_record],
                    )

                monthly = monthly_outcomes[source_file]
                checks = monthly_checks[source_file]

                received = int(monthly["received"])
                loaded = int(monthly["loaded"])
                corrected = int(monthly["corrected"])
                set_aside = int(monthly["set_aside"])

                if len(source_rows) != received:
                    raise ValueError(
                        f"Source row count mismatch: {source_file}"
                    )

                if received != loaded + set_aside:
                    raise ValueError(
                        f"Monthly reconciliation failed: {source_file}"
                    )

                if int(checks["received"]) != received:
                    raise ValueError(
                        f"Column-check total mismatch: {source_file}"
                    )

                connection.execute(
                    summary_insert,
                    [
                        source_file,
                        received,
                        loaded,
                        corrected,
                        set_aside,
                        received - loaded - set_aside,
                        source_hash,
                    ],
                )

        for row in outcomes:
            connection.execute(
                outcome_insert,
                [
                    row["source_file"],
                    int(row["source_row"]),
                    row["reason"],
                    row["review_fields"],
                    int(row["csv_record"]),
                    row["status"],
                ],
            )

        # Final whole-database reconciliation.
        raw_count = connection.execute(
            "SELECT COUNT(*) FROM raw_transactions"
        ).fetchone()[0]

        outcome_count = connection.execute(
            "SELECT COUNT(*) FROM row_outcomes"
        ).fetchone()[0]

        summary = connection.execute(
            """
            SELECT
                SUM(received),
                SUM(loaded),
                SUM(set_aside),
                SUM(reconciliation_difference)
            FROM monthly_load_summary
            """
        ).fetchone()

        
        expected_received = sum(
            int(row["received"]) for row in outcome_counts
        )
        expected_loaded = sum(
            int(row["loaded"]) for row in outcome_counts
        )
        expected_set_aside = sum(
            int(row["set_aside"]) for row in outcome_counts
        )

        if raw_count != expected_received or outcome_count != raw_count:
            raise ValueError("Final raw/outcome row count check failed")
        missing_outcomes = connection.execute(
            """
            SELECT COUNT(*)
            FROM raw_transactions r
            LEFT JOIN row_outcomes o
              ON r.source_file = o.source_file
             AND r.csv_record = o.csv_record
            WHERE o.source_file IS NULL
            """
        ).fetchone()[0]

        orphan_outcomes = connection.execute(
            """
            SELECT COUNT(*)
            FROM row_outcomes o
            LEFT JOIN raw_transactions r
              ON o.source_file = r.source_file
             AND o.csv_record = r.csv_record
            WHERE r.source_file IS NULL
            """
        ).fetchone()[0]

        if missing_outcomes or orphan_outcomes:
            raise ValueError(
                "Raw/outcome key reconciliation failed: "
                f"{missing_outcomes} missing outcomes, "
                f"{orphan_outcomes} orphan outcomes"
            )

        expected_summary = (
            expected_received,
            expected_loaded,
            expected_set_aside,
            0,
        )

        if summary != expected_summary:
            raise ValueError(
                f"Final monthly reconciliation failed: {summary}"
            )

        status_mismatch = connection.execute(
            """
            SELECT COUNT(*)
            FROM raw_transactions r
            JOIN row_outcomes o
              ON r.source_file = o.source_file
             AND r.csv_record = o.csv_record
            WHERE
                (o.status = 'loaded' AND o.reason <> '')
                OR (o.status = 'set aside' AND o.reason = '')
            """
        ).fetchone()[0]

        if status_mismatch:
            raise ValueError("Row status and reason consistency check failed")

        connection.execute("COMMIT")
        connection.execute("CHECKPOINT")

    except Exception:
        try:
            connection.execute("ROLLBACK")
        except Exception:
            pass
        connection.close()
        temp_db.unlink(missing_ok=True)
        raise

    connection.close()

    # Publish only after every check succeeds.
    os.replace(temp_db, database_path)

    print("Raw ingestion completed successfully.")
    print(f"Database: {database_path}")
    print(f"Raw records: {raw_count}")
    print(f"Validation outcomes: {outcome_count}")
    print(f"Loaded: {summary[1]}")
    print(f"Set aside: {summary[2]}")
    print(f"Reconciliation difference: {summary[3]}")
    print(f"Monthly source files: {len(expected_months)}")


def main():
    parser = argparse.ArgumentParser(
        description="Load validated original CSV records into DuckDB"
    )
    parser.add_argument("archive")
    parser.add_argument("--database", required=True)
    parser.add_argument("--validation-output", required=True)
    args = parser.parse_args()

    create_database(
        args.archive,
        args.database,
        args.validation_output,
    )


if __name__ == "__main__":
    main()
