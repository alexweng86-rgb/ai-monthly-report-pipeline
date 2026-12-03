#!/usr/bin/env python3
"""Пересборка только оформления из готового out/report.json.

Запуск:  python3 src/render.py --out out
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from agents import designer  # noqa: E402

MONTHS = {
    "01": "январь", "02": "февраль", "03": "март", "04": "апрель",
    "05": "май", "06": "июнь", "07": "июль", "08": "август",
    "09": "сентябрь", "10": "октябрь", "11": "ноябрь", "12": "декабрь",
}


def main() -> None:
    parser = argparse.ArgumentParser(description="Пересборка отчёта из report.json")
    parser.add_argument("--out", default=str(ROOT / "out"))
    args = parser.parse_args()
    out = pathlib.Path(args.out)
    data = json.loads((out / "report.json").read_text(encoding="utf-8"))
    year, month = data["period"].split("-")
    label = f"{MONTHS[month]} {year}"
    files = designer.write_outputs(
        data["sales"], data["money"], data["history"], data["qa"], label, out
    )
    print("Готово:", ", ".join(files.values()))


if __name__ == "__main__":
    main()
