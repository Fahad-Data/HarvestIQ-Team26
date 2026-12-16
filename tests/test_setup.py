import unittest
import duckdb
import pandas as pd
import pandera.pandas as pa


class SetupTest(unittest.TestCase):
    def test_synthetic_totals(self):
        rows = pd.DataFrame({"qty": [2, 3], "rate": [100, 200]})
        positive = pa.Column(int, pa.Check.gt(0))
        schema = pa.DataFrameSchema({"qty": positive, "rate": pa.Column(int, pa.Check.gt(0))})
        with duckdb.connect(":memory:") as db:
            db.register("sample", schema.validate(rows))
            total = db.execute("SELECT sum(qty * rate) FROM sample").fetchone()[0]
            self.assertEqual(total, 800)
        with self.assertRaises(pa.errors.SchemaError):
            schema.validate(rows.assign(qty=[0, 3]))
