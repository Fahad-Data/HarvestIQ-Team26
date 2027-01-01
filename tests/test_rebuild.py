"""Rebuild twice from synthetic inputs on every push and pull request."""
import csv
import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from zipfile import ZipFile

import duckdb
import pandas as pd

from pipeline.clean import build
from pipeline.validate import FIELDS


def sample(path):
    with ZipFile(path, "w") as archive:
        for m in pd.period_range("2025-12", "2026-11", freq="M"):
            row = dict.fromkeys(FIELDS, "")
            row.update(TXN_NO="1", TXN_DATE=f"{m}-01", TYPE="PUR", PARTY_CODE="F0001",
                       PARTY_NAME="PRIVATE_SENTINEL", MOBILE="9" * 10, VILLAGE="v",
                       VARIETY="Red", GRADE="A", QTY="2", UNIT="Gonya", RATE="15",
                       AMOUNT="1350", MARKET="Deola centre", PAY_DATE=f"{m}-08")
            stream = io.StringIO()
            writer = csv.DictWriter(stream, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows([row, row, dict(row, TXN_NO="2", REMARKS="Demo"),
                              dict(row, TXN_NO="3", PAY_DATE=f"{m}-09"),
                              dict(row, TXN_NO="4", PAY_DATE=""),
                              dict(row, TXN_NO="5", PAY_DATE="2025-11-30")])
            archive.writestr(m.strftime("GVFPC_txn_%Y_%m.csv"), stream.getvalue())


class RebuildTest(unittest.TestCase):
    def test_private_repeatable_build_without_prices(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "sample.zip"
            sample(src)
            original = src.read_bytes()
            left, right = (Path(tmp) / name for name in ("first", "second"))
            with redirect_stdout(io.StringIO()) as log:
                build(src, left)
                build(src, right)
                with self.assertRaises(ValueError):
                    build(src, left)
            self.assertEqual(src.read_bytes(), original)
            for marker in ("PRIVATE_SENTINEL", "9" * 10):
                self.assertNotIn(marker, log.getvalue())
            for file in ("outcome_counts", "column_checks", "row_outcomes", "exceptions"):
                a, b = [p.joinpath(file + ".csv").read_bytes() for p in (left, right)]
                self.assertEqual(a, b)
                self.assertNotIn(b"PRIVATE_SENTINEL", a)
                self.assertNotIn(b"9" * 10, a)
            counts = pd.read_csv(left / "outcome_counts.csv")
            self.assertEqual(counts.source_file.nunique(), 12)
            self.assertEqual(counts.iloc[:, 1:].values.tolist(), [[6, 4, 0, 2]] * 12)
            with duckdb.connect() as db:
                for alias, root in (("a", left), ("b", right)):
                    path = str(root / "clean.duckdb").replace("'", "''")
                    db.execute(f"ATTACH '{path}' AS {alias} (READ_ONLY)")
                for table in ("transactions", "measures", "members", "markets", "centres",
                              "villages", "calendar", "payments", "monthly_prices", "quotes"):
                    for x, y in (("a", "b"), ("b", "a")):
                        diff = db.sql(f"SELECT * FROM {x}.{table} EXCEPT ALL SELECT * FROM {y}.{table}")
                        self.assertIsNone(diff.fetchone(), table)
                self.assertEqual(db.sql("""
                    SELECT count(*), count(DISTINCT (source_file, csv_record)),
                           count(benchmark), count(gap_inr_qtl), count(unmatched_reason),
                           countif(qty_qtl=0.9 AND inr_qtl=1500 AND computed_inr=1350)
                    FROM a.measures
                """).fetchone(), (48, 48, 0, 0, 48, 48))
                self.assertEqual(db.sql("""
                    SELECT count(*) FROM a.payments
                    WHERE purchases=4 AND timely=1 AND missing=1 AND predated=1
                      AND timely_pct=25 AND centre='deola'
                """).fetchone(), (12,))
                parquet = db.read_parquet(str(left / "measures.parquet"))
                self.assertEqual(len(parquet.fetchall()), 48)
                self.assertFalse({"party_name", "mobile", "remarks"} &
                                 {s.lower() for s in parquet.columns})
                for marker in ("PRIVATE_SENTINEL", "9" * 10):
                    self.assertNotIn(marker, str(parquet.fetchall()))
