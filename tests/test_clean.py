"""Synthetic regression checks for the coded first slice."""
import unittest
from pathlib import Path

import duckdb
import pandas as pd

from pipeline.clean import identities, stage
from pipeline.validate import FIELDS


class CleanTest(unittest.TestCase):
    def test_identity_and_ambiguity(self):
        phone = "9" * 10
        rows = [("F0001", phone), ("", phone), ("", "")]
        self.assertEqual(identities(rows), ["F0001", "F0001", None])
        self.assertIsNone(identities(rows + [("F0002", phone)])[1])

    @staticmethod
    def example():
        rows = []
        for i, (unit, grade, paid) in enumerate([
            ("Gonya", "A", "08-12-2025"), ("Kg", "B", "09-12-2025"),
            ("Bags", "C", ""), ("Qtl", "A", "30-11-2025")
        ]):
            row = dict.fromkeys(FIELDS, "")
            row.update(source_file="month.csv", csv_record=i+2, TYPE="PUR",
                       PARTY_NAME="private-example", MOBILE="9"*10, PARTY_CODE="F0001",
                       TXN_DATE="01-12-2025", PAY_DATE=paid, VARIETY="Red", GRADE=grade,
                       MARKET="Deola centre", UNIT=unit, QTY="2", RATE="15", AMOUNT="30")
            rows.append(row)
        return pd.DataFrame(rows)

    def test_privacy_and_weight_review(self):
        frame = self.example()
        safe = stage(frame)
        self.assertNotIn("private-example", safe.to_csv())
        self.assertNotIn("9"*10, safe.to_csv())
        frame.loc[0, "REMARKS"] = "40 kg"
        with self.assertRaises(ValueError):
            stage(frame)

    def test_units_quotes_and_payments(self):
        sql = Path(__file__).resolve().parents[1]/"sql/01_clean_transactions.sql"
        with duckdb.connect() as db:
            db.register("safe_input", stage(self.example()))
            db.execute("CREATE TABLE quotes AS SELECT 'lasalgaon' market, "
                       "DATE '2025-12-01' AS day, 'RED' variety, 1000 low, "
                       "1400 modal, 1800 high")
            db.execute(sql.read_text(encoding="utf-8"))
            rows = db.sql("SELECT qty_qtl, gap_inr_qtl, modal_context, payment_status "
                          "FROM measures ORDER BY csv_record").fetchall()
            self.assertEqual([float(r[0]) for r in rows], [.9, .02, 1., 2.])
            self.assertEqual([r[1] for r in rows], [-300, 100, 500, -300])
            self.assertEqual([r[2] for r in rows], [1400]*4)
            self.assertEqual([r[3] for r in rows], ["on time", "late", "missing", "pre-dated"])
            self.assertEqual(db.sql("SELECT timely_pct FROM payments").fetchone()[0], 25)
            db.execute("DELETE FROM quotes")
            self.assertEqual(db.sql("SELECT count(*) FROM measures WHERE gap_inr_qtl IS NULL "
                                    "AND unmatched_reason IS NOT NULL").fetchone()[0], 4)
