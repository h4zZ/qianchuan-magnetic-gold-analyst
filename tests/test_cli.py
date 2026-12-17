from __future__ import annotations

import contextlib
import io
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ecommerce_ad_analyst import __version__
from ecommerce_ad_analyst.cli import main


class CLITests(unittest.TestCase):
    def test_version_flag(self):
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            with self.assertRaises(SystemExit) as ctx:
                main(["--version"])
        self.assertEqual(ctx.exception.code, 0)
        self.assertIn(f"qianchuan-magnetic-gold-analyst {__version__}", buffer.getvalue())


if __name__ == "__main__":
    unittest.main()