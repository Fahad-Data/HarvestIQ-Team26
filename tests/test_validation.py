import unittest
from pipeline.validate import FIELDS, inspect_month
import pandas as pd

class FirstSlice(unittest.TestCase):
    def setUp(self):
        self.row = dict(zip(FIELDS, ["1","01/04/26","PUR","p1","PrivateName","0000000000","v","Rabi","A","3","Gonya","4","12","Deola","2026-04-03","","C1"]))

    def run_rows(self,*changes):
        return inspect_month(pd.DataFrame([self.row | c for c in changes]),"2026-04")

    def test_private(self):
        counts, rows = self.run_rows({})
        self.assertEqual(counts,dict.fromkeys(FIELDS,0))
        self.assertNotIn("PrivateName",str(rows))
        self.assertNotIn("0000000000",str(rows))

    def test_overlapping_reasons(self):
        a={"REMARKS":"Demo"}
        _, rows = self.run_rows(a,a,{"QTY":"4"})
        self.assertEqual(len(rows),3)
        self.assertEqual(rows[1]["set_aside"],["exact_duplicate","test_marker"])
        self.assertFalse(rows[2]["set_aside"])

    def test_invalid(self):
        counts,_=self.run_rows({"TXN_DATE":"bad","RATE":"inf","QTY":"x","AMOUNT":"0","UNIT":"?"})
        for c in ["TXN_DATE","QTY","RATE","AMOUNT","UNIT"]:
            self.assertEqual(counts[c],1)

    def test_date(self):
        counts,_=self.run_rows(*[{"TXN_DATE":v} for v in ("01-04-2026","1-Apr-26","2026-04-01","01/04/26","01/05/26")])
        self.assertEqual(counts["TXN_DATE"],1)

    def test_no_code(self):
        counts,_=self.run_rows({"PARTY_CODE":"","MOBILE":"","PAY_DATE":"2026-03-20"})
        for c in ["PARTY_CODE","MOBILE","PAY_DATE"]:
            self.assertEqual(counts[c],1)

    def test_schema(self):
        with self.assertRaises(ValueError):
            inspect_month(pd.DataFrame([self.row | {"unknown":"x"}]),"2026-04")

    def test_centre(self):
        counts,_=self.run_rows({"MARKET":"Deola centre"},{"MARKET":"Umrane centre"},
                                {"MARKET":"Chandwad centre"},{"MARKET":""})
        self.assertEqual(counts["MARKET"],1)

    def test_safe_load(self):
        from pipeline.validate import load_month
        from contextlib import redirect_stdout
        from io import StringIO
        out=StringIO()
        with redirect_stdout(out):
            load_month(StringIO(pd.DataFrame([self.row]).to_csv(index=False)),"2026-04")
        self.assertEqual(len(out.getvalue().splitlines()),17)
        self.assertNotIn("PrivateName",out.getvalue())


    def test_archive_reports(self):
        from contextlib import redirect_stdout
        from io import StringIO
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from zipfile import ZipFile
        from pipeline.validate import validate_archive

        with TemporaryDirectory() as tmp:
            out = Path(tmp)
            archive = out / "raw.zip"
            with ZipFile(archive, "w") as z:
                for m in pd.period_range("2025-12", "2026-11", freq="M"):
                    row = dict(self.row, TXN_DATE=f"{m}-01", PAY_DATE=f"{m}-03")
                    sample = pd.DataFrame([row, row, dict(row, REMARKS="Demo")])
                    z.writestr(m.strftime("GVFPC_txn_%Y_%m.csv"), sample.to_csv(index=False))
            log = StringIO()
            with redirect_stdout(log):
                totals = validate_archive(archive, out)
            self.assertEqual(len(log.getvalue().splitlines()), 204)
            self.assertEqual(sum(x["kept_for_processing"] for x in totals), 12)
            exceptions = pd.read_csv(out / "exceptions.csv")
            self.assertEqual(len(exceptions), 24)
            self.assertEqual(set(exceptions.reason), {"test_marker", "exact_duplicate"})
            self.assertFalse(exceptions.duplicated(["source_file", "source_row"]).any())
            for path in out.glob("*.csv"):
                self.assertNotIn("PrivateName", path.read_text())
                self.assertNotIn("0000000000", path.read_text())
            with ZipFile(archive, "w") as z:
                z.writestr("unexpected.csv", "x")
            with self.assertRaises(ValueError):
                validate_archive(archive, out)
