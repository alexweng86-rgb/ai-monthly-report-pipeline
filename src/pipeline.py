#!/usr/bin/env python3
"""Оркестратор месячного отчёта: собирает результаты пяти ролей.

Этапы:
  1. sales-analyst      — план и факт продаж;
  2. history-comparator — база прошлого года (параллельно продажам);
  3. money-debt-analyst — деньги, АКБ, дебиторка;
  4. report-qa          — контроль качества (гейт PASS/FAIL);
  5. report-designer    — Markdown-отчёт и HTML-дашборд.

Запуск:
  python3 src/pipeline.py --month 2026-11
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from agents import designer, history, money, qa, sales  # noqa: E402


def log(stage: str, text: str) -> None:
    print(f"[{stage}] {text}")


def run(month: str, data_dir: pathlib.Path, out_dir: pathlib.Path) -> int:
    year, mon = month.split("-")
    if year != "2026" or mon != "11":
        raise SystemExit("демо рассчитано на месяц 2026-11 (см. demo/make_demo_data.py)")

    plan = sales.load_plan(data_dir / "plan_2026-11.csv")
    fact = sales.load_fact(data_dir / "fact_2026-11.csv")
    hist = history.load_history(data_dir / "history_2025.csv")
    expected = json.loads((data_dir / "expected.json").read_text(encoding="utf-8"))
    routes = sorted(plan)

    log("sales-analyst", "считаю план и факт продаж")
    s = sales.analyze(plan, fact)

    log("history-comparator", "считаю базу ноября 2025")
    h = history.analyze(hist, 11, routes)

    log("money-debt-analyst", "считаю деньги, АКБ и дебиторку")
    m = money.analyze(plan, fact)

    log("report-qa", "проверяю арифметику, планы и регрессию")
    q = qa.analyze(s, h, m, expected)
    for check in q["checks"]:
        mark = "ok" if check["result"] == "ok" else "FAIL"
        print(f"  [{mark}] {check['name']} — {check['detail']}")
    if q["status"] != "PASS":
        print("\nКонтроль качества: FAIL — отчёт не собирается.")
        return 1

    log("report-designer", "собираю Markdown и HTML")
    files = designer.write_outputs(s, m, h, q, f"ноябрь {year}", out_dir)

    summary = {
        "period": month,
        "sales": s,
        "history": h,
        "money": m,
        "qa": q,
        "files": files,
    }
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "report.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    print(
        f"\nИтог: продажи {s['total']['sales_fact']:.0f} ₽ ({s['total']['sales_pct']} %), "
        f"деньги {m['total']['money_fact']:.0f} ₽ ({m['total']['money_pct']} %), "
        f"АКБ {m['total']['akb_fact']}/{m['total']['akb_plan']} — PASS."
    )
    print("Файлы:", ", ".join(files.values()))
    return 0


def main() -> None:
    parser = argparse.ArgumentParser(description="Демо-пайплайн месячной отчётности")
    parser.add_argument("--month", default="2026-11", help="период, формат ГГГГ-ММ")
    parser.add_argument("--data", default=str(ROOT / "demo" / "data"), help="папка с данными")
    parser.add_argument("--out", default=str(ROOT / "out"), help="папка для результатов")
    args = parser.parse_args()
    code = run(args.month, pathlib.Path(args.data), pathlib.Path(args.out))
    raise SystemExit(code)


if __name__ == "__main__":
    main()
