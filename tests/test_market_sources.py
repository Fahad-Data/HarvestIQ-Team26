import hashlib
import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from scripts import check_market_sources as verify


class SourceChecks(unittest.TestCase):
    def test_exact_bytes_and_safe_output(self):
        with tempfile.TemporaryDirectory() as root:
            paths = [Path(root) / name for name in ("alpha.csv", "beta.csv")]
            expected = {}
            for idx, path in enumerate(paths):
                payload = f"sample,{idx}\r\n".encode()
                path.write_bytes(payload)
                expected[str(idx)] = hashlib.sha256(payload).hexdigest()
            with patch.object(verify, "EXPECTED", expected), redirect_stdout(io.StringIO()) as log:
                self.assertEqual(verify.main(paths), 0)
                self.assertEqual(verify.main(paths[::-1]), 1)
                paths[1].write_bytes(b"sample,1\n")
                self.assertEqual(verify.main(paths), 1)
                paths[1].unlink()
                self.assertEqual(verify.main(paths), 1)
                self.assertEqual(verify.main([]), 2)
            self.assertNotIn(root, log.getvalue())
            self.assertNotIn("sample,", log.getvalue())
            self.assertEqual(paths[0].read_bytes(), b"sample,0\r\n")
