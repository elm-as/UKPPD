"""Static figures for the UKPPD report: category effect, monthly market, county changes."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from src.core.ukppd_config import PlotThemeConfig
from src.core.ukppd_contracts import ReportTables

FIGURE_FILES: tuple[str, ...] = ("ukppd_category_effect.png", "ukppd_monthly_market.png", "ukppd_county_change.png")


def _style_axis(axis, theme: PlotThemeConfig) -> None:
    """Shared axis styling."""
    axis.set_facecolor(theme.surface_bg)
    axis.grid(axis="y", color="#E2E8F0", linewidth=0.8)
    axis.spines[["top", "right"]].set_visible(False)


def plot_category_effect(tables: ReportTables, theme: PlotThemeConfig) -> plt.Figure:
    """Mean and median price per category and year."""
    table = tables.category_df
    labels = [f"{y}\ncategory {c}" for y, c in zip(table["transfer_year"], table["ppd_category"])]
    fig, axis = plt.subplots(figsize=(9, 4.4), facecolor=theme.page_bg)
    for offset, (column, color, name) in zip((-0.2, 0.2), (("median_price", theme.teal, "Median"), ("mean_price", theme.rose, "Mean"))):
        bars = axis.bar([i + offset for i in range(len(table))], table[column] / 1000, width=0.38, color=color, label=name)
        axis.bar_label(bars, fmt="%.0f", fontsize=8, padding=2)
    axis.set_xticks(range(len(table)), labels, fontsize=8)
    axis.set_ylabel("£ thousands")
    axis.set_title("Category B sales (repossessions, company and portfolio buys) pull the mean far above the median",
                   loc="left", fontweight="bold", color=theme.navy, fontsize=10)
    axis.legend(frameon=False, fontsize=8)
    _style_axis(axis, theme)
    return fig


def plot_monthly_market(tables: ReportTables, theme: PlotThemeConfig) -> plt.Figure:
    """Monthly standard sales and the new-build share of all sales."""
    table = tables.monthly_df
    fig, axis = plt.subplots(figsize=(10, 4.4), facecolor=theme.page_bg)
    axis.bar(table["transfer_month"], table["sales_standard"] / 1000, color=theme.slate)
    axis.set_ylabel("Standard sales (thousands)")
    axis.tick_params(axis="x", labelrotation=90, labelsize=7)
    twin = axis.twinx()
    twin.plot(table["transfer_month"], table["new_build_pct"], color=theme.amber, marker="o", linewidth=2)
    twin.set_ylabel("New-build share of sales (%)", color=theme.amber)
    twin.set_ylim(0, 20)
    axis.set_title("New-build completions bunch at quarter-ends: March, June and December peaks", loc="left",
                   fontweight="bold", color=theme.navy, fontsize=10)
    _style_axis(axis, theme)
    twin.spines[["top"]].set_visible(False)
    return fig


def plot_county_change(tables: ReportTables, theme: PlotThemeConfig) -> plt.Figure:
    """Median price change 2023 to 2024 for the 15 counties with most sales."""
    table = tables.county_df.head(15).sort_values("median_change_pct")
    fig, axis = plt.subplots(figsize=(9, 5.2), facecolor=theme.page_bg)
    colors = [theme.rose if v < 0 else theme.teal for v in table["median_change_pct"]]
    bars = axis.barh(table["county"].str.title(), table["median_change_pct"], color=colors)
    axis.bar_label(bars, fmt="%+.1f%%", fontsize=7, padding=2)
    axis.axvline(0, color=theme.slate, linewidth=1)
    axis.set_xlabel("Median price change, 2024 vs 2023 (standard sales)")
    axis.set_title("The 15 busiest counties", loc="left", fontweight="bold", color=theme.navy)
    axis.grid(axis="x", color="#E2E8F0", linewidth=0.8)
    axis.spines[["top", "right"]].set_visible(False)
    return fig


def render_report_figures(tables: ReportTables, images_dir: Path, theme: PlotThemeConfig) -> list[Path]:
    """Write the three figures and return their paths."""
    images_dir.mkdir(parents=True, exist_ok=True)
    paths = []
    for name, builder in zip(FIGURE_FILES, (plot_category_effect, plot_monthly_market, plot_county_change)):
        fig = builder(tables, theme)
        fig.tight_layout()
        fig.savefig(images_dir / name, dpi=theme.dpi, facecolor=fig.get_facecolor())
        plt.close(fig)
        paths.append(images_dir / name)
    return paths
