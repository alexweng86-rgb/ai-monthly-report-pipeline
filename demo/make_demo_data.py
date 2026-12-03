#!/usr/bin/env python3
"""Генерация синтетических демо-данных для пайплайна отчётности.

Данные вымышленные: четыре маршрута, база ноября 2025, план ноября 2026
(база × 1,08 с округлением до 10 000 ₽) и факт месяца.

Запуск:  python3 demo/make_demo_data.py
"""
from __future__ import annotations

import csv
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE / "data"
ROUTES = ["М1", "М2", "М3", "М4"]

# База: ноябрь 2025 по маршрутам (вымышленные значения)
BASE_2025 = {
    "М1": {"sales": 2_000_000, "money": 2_250_000, "akb": 45},
    "М2": {"sales": 1_100_000, "money": 1_200_000, "akb": 36},
    "М3": {"sales": 950_000, "money": 900_000, "akb": 55},
    "М4": {"sales": 1_250_000, "money": 1_300_000, "akb": 27},
}
# Факт ноября 2026: вымышленные значения (продажи выше плана, деньги — ниже)
FACT = {
    "М1": {"sales": 2_280_000, "money": 2_180_000, "akb": 49, "dz": 1_050_000, "dz_overdue": 210_000},
    "М2": {"sales": 1_240_000, "money": 1_180_000, "akb": 40, "dz": 720_000, "dz_overdue": 150_000},
    "М3": {"sales": 1_000_000, "money": 910_000, "akb": 55, "dz": 640_000, "dz_overdue": 180_000},
    "М4": {"sales": 1_380_000, "money": 1_250_000, "akb": 28, "dz": 590_000, "dz_overdue": 110_000},
}


def round10k(value: float) -> int:
    return int(round(value / 10_000) * 10_000)


def plan_from_base(base: dict, growth: float = 0.08) -> dict:
    return {
        "sales": round10k(base["sales"] * (1 + growth)),
        "money": round10k(base["money"] * (1 + growth)),
        "akb": base["akb"] + 2,  # лестница: +2 клиента к базе
    }


def main() -> None:
    DATA.mkdir(parents=True, exist_ok=True)

    with (DATA / "history_2025.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["year", "month", "route", "sales", "money", "akb"])
        for route in ROUTES:
            b = BASE_2025[route]
            for month in range(1, 13):
                k = 1.0 + 0.03 * (month - 11)  # ноябрь = база, соседние месяцы отклоняются
                w.writerow([
                    2025, month, route,
                    round(b["sales"] * k), round(b["money"] * k),
                    max(1, round(b["akb"] * k)),
                ])

    with (DATA / "plan_2026-11.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["route", "sales_plan", "money_plan", "akb_plan"])
        for route in ROUTES:
            p = plan_from_base(BASE_2025[route])
            w.writerow([route, p["sales"], p["money"], p["akb"]])

    with (DATA / "fact_2026-11.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["route", "sales", "money", "akb", "dz", "dz_overdue"])
        for route in ROUTES:
            v = FACT[route]
            w.writerow([route, v["sales"], v["money"], v["akb"], v["dz"], v["dz_overdue"]])

    print("Демо-данные записаны в", DATA)


if __name__ == "__main__":
    main()
