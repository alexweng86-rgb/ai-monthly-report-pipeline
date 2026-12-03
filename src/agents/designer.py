"""Оформитель: Markdown-отчёт и HTML-дашборд из результатов пайплайна."""
from __future__ import annotations

import html
import pathlib

ROUTE_LABEL = {"М1": "Маршрут 1", "М2": "Маршрут 2", "М3": "Маршрут 3", "М4": "Маршрут 4"}


def money(value: float) -> str:
    return f"{value:,.0f}".replace(",", " ") + " ₽"


def pct(value: float) -> str:
    return f"{value:.1f}".replace(".", ",") + " %"


def render_report(sales: dict, money_d: dict, history: dict, qa: dict, period: str) -> str:
    total = sales["total"]
    mtotal = money_d["total"]
    lines = [
        f"# Отчёт за {period}",
        "",
        "## Итог",
        "",
        f"- Продажи: **{money(total['sales_fact'])}** — {pct(total['sales_pct'])} плана "
        f"({money(total['sales_plan'])}).",
        f"- Деньги: **{money(mtotal['money_fact'])}** — {pct(mtotal['money_pct'])} плана "
        f"(недобор {money(mtotal['shortfall'])}).",
        f"- АКБ: **{mtotal['akb_fact']} из {mtotal['akb_plan']}** — {pct(mtotal['akb_pct'])}.",
        f"- Дебиторка: **{money(mtotal['dz'])}**, просрочка {money(mtotal['dz_overdue'])} "
        f"({pct(mtotal['dz_overdue_pct'])}).",
        f"- Контроль качества: **{qa['status']}**, проверок {len(qa['checks'])}.",
        "",
        "## Маршруты",
        "",
        "| Маршрут | Продажи, план | Продажи, факт | % | Деньги, план | Деньги, факт | % | АКБ |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for route, r in sales["routes"].items():
        m = money_d["routes"][route]
        lines.append(
            f"| {ROUTE_LABEL.get(route, route)} | {money(r['sales_plan'])} | {money(r['sales_fact'])} | "
            f"{pct(r['sales_pct'])} | {money(m['money_plan'])} | {money(m['money_fact'])} | "
            f"{pct(m['money_pct'])} | {m['akb_fact']}/{m['akb_plan']} |"
        )
    lines += [
        "",
        "## История",
        "",
        f"- База ноября 2025: продажи {money(history['total']['sales'])}, "
        f"деньги {money(history['total']['money'])}.",
        f"- Динамика продаж к прошлому году: "
        f"{pct(round((total['sales_fact'] / history['total']['sales'] - 1) * 100, 1))}.",
        "",
        "## Проверки контролёра",
        "",
    ]
    for c in qa["checks"]:
        mark = "✅" if c["result"] == "ok" else "❌"
        lines.append(f"- {mark} {c['name']} — {c['detail']}")
    lines.append("")
    return "\n".join(lines)


def render_html(sales: dict, money_d: dict, history: dict, qa: dict, period: str) -> str:
    total, mtotal = sales["total"], money_d["total"]
    rows = []
    for route, r in sales["routes"].items():
        m = money_d["routes"][route]
        rows.append(f"""
      <tr>
        <td class="route">{html.escape(ROUTE_LABEL.get(route, route))}</td>
        <td>{money(r['sales_plan'])}</td>
        <td><b>{money(r['sales_fact'])}</b></td>
        <td><span class="pct {'good' if r['sales_pct'] >= 100 else ''}">{pct(r['sales_pct'])}</span></td>
        <td>{money(m['money_plan'])}</td>
        <td><b>{money(m['money_fact'])}</b></td>
        <td><span class="pct {'good' if m['money_pct'] >= 100 else ''}">{pct(m['money_pct'])}</span></td>
        <td>{m['akb_fact']} / {m['akb_plan']}</td>
      </tr>""")
    checks = "".join(
        f'<li class="{c["result"]}">{"✅" if c["result"] == "ok" else "❌"} {html.escape(c["name"])}'
        f'<span>{html.escape(c["detail"])}</span></li>'
        for c in qa["checks"]
    )
    return f"""<!doctype html>
<html lang="ru"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Отчёт за {html.escape(period)} — демо пайплайна</title>
<style>
  :root{{--paper:#F7F4EE;--ink:#14202B;--muted:#5C6874;--line:#D8D2C6;--accent:#D9532B;--teal:#2F6F62}}
  *{{box-sizing:border-box}} body{{margin:0;background:var(--paper);color:var(--ink);
    font-family:-apple-system,BlinkMacSystemFont,"Helvetica Neue",Arial,sans-serif}}
  .wrap{{max-width:1100px;margin:0 auto;padding:48px 24px 64px}}
  .eyebrow{{font-size:12px;letter-spacing:.16em;text-transform:uppercase;color:var(--muted)}}
  h1{{font-family:Georgia,serif;font-weight:400;font-size:44px;line-height:1.08;margin:10px 0 6px}}
  .sub{{color:var(--muted);font-size:16px}}
  .cards{{display:grid;grid-template-columns:repeat(4,1fr);gap:16px;margin:32px 0 36px}}
  .card{{background:#fff;border:1px solid var(--line);padding:20px}}
  .card .v{{font-family:Georgia,serif;font-size:24px;line-height:1.1}}
  .card .l{{color:var(--muted);font-size:12px;margin-top:8px;line-height:1.35}}
  .card .p{{font-size:13px;color:var(--teal);margin-top:6px}}
  table{{width:100%;border-collapse:collapse;background:#fff;border:1px solid var(--line);font-size:14px}}
  th{{text-align:left;font-size:11px;letter-spacing:.06em;text-transform:uppercase;color:var(--muted);
    font-weight:600;padding:12px 10px;border-bottom:1px solid var(--line);white-space:nowrap}}
  td{{padding:12px 10px;border-bottom:1px solid #EDE8DF}}
  tr:last-child td{{border-bottom:none}}
  .route{{font-weight:600}} .pct{{color:var(--accent)}} .pct.good{{color:var(--teal)}}
  h2{{font-family:Georgia,serif;font-weight:400;font-size:22px;margin:36px 0 14px}}
  ul.checks{{list-style:none;padding:0;margin:0;background:#fff;border:1px solid var(--line)}}
  ul.checks li{{padding:12px 16px;border-bottom:1px solid #EDE8DF;font-size:14px;display:flex;justify-content:space-between;gap:16px}}
  ul.checks li:last-child{{border-bottom:none}}
  ul.checks li span{{color:var(--muted);font-size:12px}}
  .status{{display:inline-block;padding:4px 10px;background:var(--teal);color:#fff;font-size:12px;letter-spacing:.1em}}
  .foot{{color:var(--muted);font-size:12px;margin-top:28px}}
  @media (max-width:820px){{
    .cards{{grid-template-columns:1fr 1fr}} h1{{font-size:32px}}
    table{{display:block;overflow-x:auto}}
  }}
</style></head><body><div class="wrap">
  <div class="eyebrow">Демонстрационный прогон · синтетические данные</div>
  <h1>Отчёт за {html.escape(period)}</h1>
  <div class="sub">Пайплайн: продажи · история · деньги и АКБ · контроль качества · оформление</div>

  <div class="cards">
    <div class="card"><div class="l">Продажи</div><div class="v">{money(total['sales_fact'])}</div>
      <div class="p">{pct(total['sales_pct'])} плана</div></div>
    <div class="card"><div class="l">Деньги</div><div class="v">{money(mtotal['money_fact'])}</div>
      <div class="p">{pct(mtotal['money_pct'])} плана</div></div>
    <div class="card"><div class="l">АКБ</div><div class="v">{mtotal['akb_fact']} / {mtotal['akb_plan']}</div>
      <div class="p">{pct(mtotal['akb_pct'])} плана</div></div>
    <div class="card"><div class="l">Просроченная ДЗ</div><div class="v">{money(mtotal['dz_overdue'])}</div>
      <div class="p">{pct(mtotal['dz_overdue_pct'])} от долга</div></div>
  </div>

  <table>
    <thead><tr><th>Маршрут</th><th>Продажи, план</th><th>Продажи, факт</th><th>%</th>
      <th>Деньги, план</th><th>Деньги, факт</th><th>%</th><th>АКБ</th></tr></thead>
    <tbody>{''.join(rows)}
    </tbody>
  </table>

  <h2>Контроль качества <span class="status">{html.escape(qa['status'])}</span></h2>
  <ul class="checks">{checks}</ul>

  <div class="foot">Данные синтетические. Сгенерировано пайплайном отчётности.</div>
</div></body></html>"""


def write_outputs(sales: dict, money_d: dict, history: dict, qa: dict,
                  period: str, outdir: pathlib.Path) -> dict[str, str]:
    outdir.mkdir(parents=True, exist_ok=True)
    md = outdir / "report.md"
    htm = outdir / "report.html"
    md.write_text(render_report(sales, money_d, history, qa, period), encoding="utf-8")
    htm.write_text(render_html(sales, money_d, history, qa, period), encoding="utf-8")
    return {"markdown": str(md), "html": str(htm)}
