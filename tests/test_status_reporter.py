import io
import sys
import unittest
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent

from src.core.status_reporter import StatusReporter


class TestStatusReporter(unittest.TestCase):
    def test_status_report_runs(self):
        # Capture stdout
        old_stdout = sys.stdout
        sys.stdout = io.StringIO()
        try:
            StatusReporter.report()
            output = sys.stdout.getvalue()
        finally:
            sys.stdout = old_stdout

        self.assertIn("MEDIALAB SYSTEM STATUS & HEALTH REPORT", output)
        self.assertIn("Compute Hardware", output)
        self.assertIn("Neural Models", output)
        self.assertIn("Studio Voice Profiles", output)


if __name__ == "__main__":
    unittest.main()
