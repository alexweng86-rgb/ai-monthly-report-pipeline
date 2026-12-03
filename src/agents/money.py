"""Агент денег и АКБ: поступления, база клиентов, дебиторка."""
from __future__ import annotations


def analyze(plan: dict, fact: dict) -> dict:
    routes = {}
    for route in sorted(plan):
        p, f = plan[route], fact[route]
        routes[route] = {
            "money_plan": p["money_plan"],
            "money_fact": f["money"],
            "money_pct": round(f["money"] / p["money_plan"] * 100, 1),
            "akb_plan": p["akb_plan"],
            "akb_fact": f["akb"],
            "dz": f["dz"],
            "dz_overdue": f["dz_overdue"],
        }
    money_plan = sum(r["money_plan"] for r in routes.values())
    money_fact = sum(r["money_fact"] for r in routes.values())
    akb_plan = sum(r["akb_plan"] for r in routes.values())
    akb_fact = sum(r["akb_fact"] for r in routes.values())
    dz = sum(r["dz"] for r in routes.values())
    dz_overdue = sum(r["dz_overdue"] for r in routes.values())
    return {
        "agent": "money-debt-analyst",
        "routes": routes,
        "total": {
            "money_plan": money_plan,
            "money_fact": money_fact,
            "money_pct": round(money_fact / money_plan * 100, 1),
            "shortfall": round(money_plan - money_fact, 2),
            "akb_plan": akb_plan,
            "akb_fact": akb_fact,
            "akb_pct": round(akb_fact / akb_plan * 100, 1),
            "dz": dz,
            "dz_overdue": dz_overdue,
            "dz_overdue_pct": round(dz_overdue / dz * 100, 1) if dz else 0.0,
        },
    }
