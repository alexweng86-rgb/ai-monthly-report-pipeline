"""Тесты демо-пайплайна: прогон, контроль качества, регрессия."""
from __future__ import annotations

import csv
import json
import pathlib
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
import sys
sys.path.insert(0, str(ROOT / "src"))

from pipeline import run  # noqa: E402

DATA = ROOT / "demo" / "data"


class PipelineTest(unittest.TestCase):
    def test_full_run_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = pathlib.Path(tmp)
            code = run("2026-11", DATA, out)
            self.assertEqual(code, 0)
            self.assertTrue((out / "report.md").exists())
            self.assertTrue((out / "report.html").exists())
            summary = json.loads((out / "report.json").read_text(encoding="utf-8"))
            self.assertEqual(summary["qa"]["status"], "PASS")
            self.assertEqual(summary["sales"]["total"]["sales_fact"], 5_900_000)
            self.assertEqual(summary["money"]["total"]["money_fact"], 5_520_000)
            self.assertEqual(summary["money"]["total"]["akb_fact"], 172)
            self.assertGreater(summary["money"]["total"]["shortfall"], 0)

    def test_regression_catches_changed_numbers(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp = pathlib.Path(tmp)
            data = tmp / "data"
            data.mkdir()
            for name in ("history_2025.csv", "plan_2026-11.csv", "fact_2026-11.csv", "expected.json"):
                (data / name).write_bytes((DATA / name).read_bytes())

            fact_path = data / "fact_2026-11.csv"
            rows = list(csv.DictReader(fact_path.open(encoding="utf-8")))
            rows[0]["sales"] = str(float(rows[0]["sales"]) + 100_000)
            with fact_path.open("w", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=rows[0].keys())
                w.writeheader()
                w.writerows(rows)

            code = run("2026-11", data, tmp / "out")
            self.assertEqual(code, 1, "контролёр должен заблокировать отчёт при расхождении")


if __name__ == "__main__":
    unittest.main()
