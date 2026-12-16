"""Self-contained HTML report (figures embedded as base64) rendered with Jinja2."""

from __future__ import annotations

import base64
from pathlib import Path

import pandas as pd
from jinja2 import Template

from src.core.ukppd_contracts import ReportTables

TEMPLATE = Template("""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>England and Wales house prices, 2023-2024</title>
<style>
body{font-family:system-ui,sans-serif;background:#F8FAFC;color:#111827;max-width:1000px;margin:auto;padding:24px}
h1{font-size:22px} h2{font-size:17px;margin-top:32px} .kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:12px}
.kpi{background:#fff;border:1px solid #E2E8F0;border-radius:8px;padding:12px} .kpi b{font-size:22px;display:block}
table{border-collapse:collapse;width:100%;background:#fff;font-size:13px} td,th{border:1px solid #E2E8F0;padding:6px;text-align:right}
th{background:#F1F5F9} td:first-child,th:first-child{text-align:left} img{width:100%;margin-top:8px} .note{color:#64748B;font-size:13px}
</style></head><body>
<h1>England and Wales house prices, 2023-2024</h1>
<p class="note">HM Land Registry Price Paid Data, built by the UKPPD pipeline (DuckDB + dbt). Contains HM Land Registry data © Crown copyright and database right 2025, Open Government Licence v3.0.</p>
<div class="kpis">
<div class="kpi"><b>{{ "{:,}".format(k.sales) }}</b>registered sales</div>
<div class="kpi"><b>{{ k.category_b_pct }}%</b>are category B (not standard)</div>
<div class="kpi"><b>£{{ "{:,}".format(k.mean_a) }} vs £{{ "{:,}".format(k.mean_b) }}</b>mean price, category A vs B</div>
<div class="kpi"><b>{{ "%+.2f"|format(k.median_change_raw_pct) }}% / {{ "%+.2f"|format(k.median_change_mix_adjusted_pct) }}%</b>median change 2024, raw / mix-adjusted</div>
</div>
<h2>1. Which sales to count</h2>{{ category }}<img src="data:image/png;base64,{{ figures[0] }}">
<h2>2. Monthly market</h2><img src="data:image/png;base64,{{ figures[1] }}">{{ monthly }}
<h2>3. Property mix</h2>{{ mix }}
<p class="note">A median over all sales moves when the mix of flats, terraces and detached houses moves. Fixing type weights at 2023 shares separates price from mix.</p>
<h2>4. Counties</h2><img src="data:image/png;base64,{{ figures[2] }}">{{ county }}
</body></html>""")


def _table_html(frame: pd.DataFrame) -> str:
    """Compact HTML table."""
    return frame.to_html(index=False, border=0, float_format=lambda v: f"{v:,.2f}")


def write_html_report(tables: ReportTables, kpis: dict, paths: tuple[list[Path], Path]) -> Path:
    """Render the report with embedded figures to the given path."""
    figure_paths, report_path = paths
    figures = [base64.b64encode(p.read_bytes()).decode("ascii") for p in figure_paths]
    mix = tables.mix_df.drop(columns=["national_2023", "national_2024"])
    html = TEMPLATE.render(k=type("K", (), kpis), figures=figures, category=_table_html(tables.category_df),
                           monthly=_table_html(tables.monthly_df), mix=_table_html(mix), county=_table_html(tables.county_df))
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(html, encoding="utf-8")
    return report_path
