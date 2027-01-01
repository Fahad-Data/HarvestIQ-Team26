
import unittest
import csv
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import duckdb
import pandas as pd

from pipeline.validate import FIELDS
from pipeline.load_raw import create_database


class RawIngestionTest(unittest.TestCase):

    def setUp(self):
        self.row = dict(zip(FIELDS, [
            "1", "01/04/26", "PUR", "p1", "PrivateName",
            "0000000000", "v", "Rabi", "A", "3", "Gonya",
            "4", "12", "Deola", "2026-04-03", "", "C1"
        ]))

    def create_test_archive(self, archive):
        with ZipFile(archive, "w") as z:
            for month in pd.period_range(
                "2025-12", "2026-11", freq="M"
            ):
                row = dict(
                    self.row,
                    TXN_NO=str(month),
                    TXN_DATE=f"{month}-01",
                    PAY_DATE=f"{month}-03",
                )

                sample = pd.DataFrame([
                    row,
                    row,
                    dict(row, TXN_NO=f"{month}-demo", REMARKS="Demo"),
                ])

                z.writestr(
                    month.strftime("GVFPC_txn_%Y_%m.csv"),
                    sample.to_csv(index=False),
                )

    def test_raw_rows_and_outcomes_are_preserved(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            archive = root / "synthetic.zip"
            database = root / "raw.duckdb"
            reports = root / "validation"

            self.create_test_archive(archive)

            create_database(archive, database, reports)

            con = duckdb.connect(str(database), read_only=True)
            try:
                raw_count = con.execute(
                    "SELECT COUNT(*) FROM raw_transactions"
                ).fetchone()[0]

                outcome_count = con.execute(
                    "SELECT COUNT(*) FROM row_outcomes"
                ).fetchone()[0]

                self.assertEqual(raw_count, 36)
                self.assertEqual(outcome_count, 36)

                self.assertEqual(
                    con.execute(
                        "SELECT COUNT(*) FROM row_outcomes "
                        "WHERE status = 'loaded'"
                    ).fetchone()[0],
                    12,
                )

                self.assertEqual(
                    con.execute(
                        "SELECT COUNT(*) FROM row_outcomes "
                        "WHERE status = 'set aside'"
                    ).fetchone()[0],
                    24,
                )

                # Set-aside rows must remain in the raw table.
                self.assertEqual(
                    con.execute(
                        "SELECT COUNT(*) FROM raw_transactions r "
                        "JOIN row_outcomes o "
                        "USING (source_file, csv_record) "
                        "WHERE o.status = 'set aside'"
                    ).fetchone()[0],
                    24,
                )

                # Original values remain strings and unchanged.
                result = con.execute(
                    "SELECT PARTY_NAME, MOBILE FROM raw_transactions "
                    "WHERE csv_record = 2 LIMIT 1"
                ).fetchone()

                self.assertEqual(result, ("PrivateName", "0000000000"))

                # Every raw record has exactly one outcome.
                self.assertEqual(
                    con.execute(
                        "SELECT COUNT(*) FROM raw_transactions r "
                        "LEFT JOIN row_outcomes o "
                        "USING (source_file, csv_record) "
                        "WHERE o.source_file IS NULL"
                    ).fetchone()[0],
                    0,
                )

                summary = con.execute(
                    "SELECT SUM(received), SUM(loaded), SUM(set_aside), "
                    "SUM(reconciliation_difference) "
                    "FROM monthly_load_summary"
                ).fetchone()

                self.assertEqual(summary, (36, 12, 24, 0))

            finally:
                con.close()

    def test_existing_database_is_not_overwritten(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            archive = root / "synthetic.zip"
            database = root / "raw.duckdb"
            reports = root / "validation"

            self.create_test_archive(archive)
            database.write_text("preserve this file")

            with self.assertRaises(FileExistsError):
                create_database(archive, database, reports)

            self.assertEqual(
                database.read_text(),
                "preserve this file",
            )

    def test_stale_temporary_database_is_not_overwritten(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            archive = root / "synthetic.zip"
            database = root / "raw.duckdb"
            reports = root / "validation"
            temp_database = root / "raw.tmp.duckdb"

            self.create_test_archive(archive)
            temp_database.write_text("preserve stale database")

            with self.assertRaises(FileExistsError):
                create_database(archive, database, reports)

            self.assertEqual(
                temp_database.read_text(),
                "preserve stale database",
            )
            self.assertFalse(database.exists())

if __name__ == "__main__":
    unittest.main()
