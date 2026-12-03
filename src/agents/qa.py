"""Контролёр качества: проверяет результаты остальных агентов."""
from __future__ import annotations


def _check(name: str, ok: bool, detail: str) -> dict:
    return {"name": name, "result": "ok" if ok else "fail", "detail": detail}


def analyze(sales: dict, history: dict, money: dict, expected: dict) -> dict:
    checks = []

    # 1. Суммы по маршрутам сходятся с итогом
    s_routes = sum(r["sales_fact"] for r in sales["routes"].values())
    checks.append(_check(
        "Сумма продаж по маршрутам = итог",
        abs(s_routes - sales["total"]["sales_fact"]) < 0.01,
        f"{s_routes:.2f} = {sales['total']['sales_fact']:.2f}",
    ))
    m_routes = sum(r["money_fact"] for r in money["routes"].values())
    checks.append(_check(
        "Сумма денег по маршрутам = итог",
        abs(m_routes - money["total"]["money_fact"]) < 0.01,
        f"{m_routes:.2f} = {money['total']['money_fact']:.2f}",
    ))
    akb_routes = sum(r["akb_fact"] for r in money["routes"].values())
    checks.append(_check(
        "Сумма АКБ по маршрутам = итог",
        akb_routes == money["total"]["akb_fact"],
        f"{akb_routes} = {money['total']['akb_fact']}",
    ))

    # 2. Проценты пересчитаны корректно
    pct_ok = all(
        abs(r["sales_pct"] - round(r["sales_fact"] / r["sales_plan"] * 100, 1)) < 0.05
        for r in sales["routes"].values()
    )
    checks.append(_check("Проценты продаж соответствуют факт/план", pct_ok, "пересчёт по маршрутам"))

    # 3. План = база × 1,08 (округление до 10 000)
    plan_ok = True
    detail = []
    for route, base in history["base"].items():
        calc = round(base["sales"] * 1.08 / 10_000) * 10_000
        actual = sales["routes"][route]["sales_plan"]
        if abs(calc - actual) > 5_000:
            plan_ok = False
            detail.append(f"{route}: {actual} ≠ {calc}")
    checks.append(_check("План продаж = база × 1,08 (±5 000 ₽)", plan_ok, "; ".join(detail) or "все маршруты"))

    # 4. Лестница АКБ: план = база + 2
    akb_ok = all(
        money["routes"][r]["akb_plan"] == history["base"][r]["akb"] + 2
        for r in money["routes"]
    )
    checks.append(_check("План АКБ = база + 2 клиента", akb_ok, "по каждому маршруту"))

    # 5. Просрочка не больше долга
    dz_ok = all(r["dz_overdue"] <= r["dz"] for r in money["routes"].values())
    checks.append(_check("Просрочка ≤ дебиторской задолженности", dz_ok, "по каждому маршруту"))

    # 6. Регрессия к базовому прогону
    reg_ok = (
        abs(sales["total"]["sales_fact"] - expected["sales_fact"]) < 0.01
        and abs(money["total"]["money_fact"] - expected["money_fact"]) < 0.01
        and money["total"]["akb_fact"] == expected["akb_fact"]
    )
    checks.append(_check(
        "Регрессия: итоги совпадают с эталоном",
        reg_ok,
        f"эталон {expected['sales_fact']:.2f} / {expected['money_fact']:.2f} / {expected['akb_fact']}",
    ))

    failed = [c for c in checks if c["result"] == "fail"]
    return {
        "agent": "report-qa",
        "status": "PASS" if not failed else "FAIL",
        "checks": checks,
        "discrepancies": failed,
    }
