"""Synthetic checks for the first-slice market comparison."""
import hashlib
import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

import pandas as pd

from scripts.november import original, run


class NovemberTest(unittest.TestCase):
    def test_only_fingerprint_verified_text_is_accepted(self):
        data = b"header\r\nrow,123\r\n\r\n"
        expected = hashlib.sha256(data).hexdigest()
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "prices.csv"
            for form in (data, b"header\nrow,123"):
                source.write_bytes(form)
                self.assertEqual(original(source, expected), data)
                self.assertEqual(source.read_bytes(), form)
            source.write_bytes(b"header\nrow,124")
            with self.assertRaises(ValueError):
                original(source, expected)

    def test_grade_sensitivity_excludes_unmapped_variety(self):
        rows = pd.DataFrame([
            ["lasalgaon", "2026-11-18", "RED", 1, 2, 3, "FAQ"],
            ["lasalgaon", "2026-11-18", "RABI", 3, 4, 5, "Local"],
            ["pimpalgaon", "2026-11-18", None, 2, 3, 4, "Local"]
        ], columns="market day variety low modal high Grade".split())

        class StopAfterSelection(Exception):
            pass

        with tempfile.TemporaryDirectory() as folder, redirect_stdout(io.StringIO()):
            path = Path(folder)
            for faq in (False, True):
                with patch("scripts.november.build", side_effect=StopAfterSelection):
                    with self.assertRaises(StopAfterSelection):
                        run(rows, "synthetic.zip", path, faq)
                selected = pd.read_csv(path / "quotes.csv")
                self.assertEqual(selected.variety.tolist(), ["RED", "RABI"] if faq else ["RABI"])
                self.assertTrue(selected.market.eq("lasalgaon").all())
