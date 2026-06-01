import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from md_link_scout.cli import scan

class MdLinkScoutTest(unittest.TestCase):
    def test_detects_missing_local_link(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(lambda: shutil.rmtree(tmp))
        (tmp / "README.md").write_text("# Title\n\n[bad](missing.md)\n[bad-anchor](#none)\n", encoding="utf-8")
        report = scan(tmp)
        self.assertEqual(len(report["broken"]), 2)

if __name__ == "__main__":
    unittest.main()
