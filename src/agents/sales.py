"""Агент продаж: план и факт отгрузок по маршрутам."""
from __future__ import annotations

import csv
import pathlib


def load_plan(path: pathlib.Path) -> dict[str, dict[str, float]]:
    rows = {}
    with path.open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            rows[row["route"]] = {
                "sales_plan": float(row["sales_plan"]),
                "money_plan": float(row["money_plan"]),
                "akb_plan": int(row["akb_plan"]),
            }
    return rows


def load_fact(path: pathlib.Path) -> dict[str, dict[str, float]]:
    rows = {}
    with path.open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            rows[row["route"]] = {
                "sales": float(row["sales"]),
                "money": float(row["money"]),
                "akb": int(row["akb"]),
                "dz": float(row["dz"]),
                "dz_overdue": float(row["dz_overdue"]),
            }
    return rows


def analyze(plan: dict, fact: dict) -> dict:
    routes = {}
    for route in sorted(plan):
        p, f = plan[route], fact[route]
        routes[route] = {
            "sales_plan": p["sales_plan"],
            "sales_fact": f["sales"],
            "sales_pct": round(f["sales"] / p["sales_plan"] * 100, 1),
        }
    total_plan = sum(r["sales_plan"] for r in routes.values())
    total_fact = sum(r["sales_fact"] for r in routes.values())
    return {
        "agent": "sales-analyst",
        "routes": routes,
        "total": {
            "sales_plan": total_plan,
            "sales_fact": total_fact,
            "sales_pct": round(total_fact / total_plan * 100, 1),
        },
    }
