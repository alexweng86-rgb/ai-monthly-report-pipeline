"""Агент истории: база прошлого года и динамика."""
from __future__ import annotations

import csv
import pathlib


def load_history(path: pathlib.Path) -> dict[tuple[str, int], dict]:
    data: dict[tuple[str, int], dict] = {}
    with path.open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            key = (row["route"], int(row["month"]))
            data[key] = {
                "sales": float(row["sales"]),
                "money": float(row["money"]),
                "akb": int(row["akb"]),
            }
    return data


def analyze(history: dict, month: int, routes: list[str]) -> dict:
    base = {r: history[(r, month)] for r in routes if (r, month) in history}
    total_sales = sum(v["sales"] for v in base.values())
    total_money = sum(v["money"] for v in base.values())
    total_akb = sum(v["akb"] for v in base.values())
    return {
        "agent": "history-comparator",
        "base": base,
        "total": {"sales": total_sales, "money": total_money, "akb": total_akb},
    }


def yoy(fact_total: float, base_total: float) -> float:
    if not base_total:
        return 0.0
    return round((fact_total / base_total - 1) * 100, 2)
