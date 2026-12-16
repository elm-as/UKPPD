<div align="center">

# UKPPD - England & Wales House Prices: Price Paid ETL, Update Records, Category B and a Mix-Adjusted Market Report
### 1.79 Million Registered Sales (2023-2024), DuckDB Warehouse, dbt Models and Tests, Self-Contained HTML Reporting

<br/>

![Data](https://img.shields.io/badge/Data-HM%20Land%20Registry%20Price%20Paid-111827?style=flat-square)
![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat-square&logo=python&logoColor=white)
![Warehouse](https://img.shields.io/badge/Warehouse-DuckDB-FFF000?style=flat-square)
![dbt](https://img.shields.io/badge/dbt-1.12%20%7C%2022%20nodes-FF694B?style=flat-square)
![Charter](https://img.shields.io/badge/Charter-ELMAS.md%20Compliant-0F766E?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-64748B?style=flat-square)

<br/>

**What did homes sell for in England and Wales? The Land Registry file mixes ordinary sales with repossessions, company purchases and portfolio transfers (category B). This pipeline lands the yearly files, applies update records the way the monthly feed requires, and reports prices on standard sales, by type and county.**

</div>

<br/>

<table align="center">
<tr>
<td align="center"><h2>17.9%</h2><sub>of sales are category B</sub></td>
<td align="center"><h2>£368,948 vs £563,731</h2><sub>mean price, category A vs B</sub></td>
<td align="center"><h2>79%</h2><sub>of sales above £5 M are category B</sub></td>
<td align="center"><h2>+1.57% / +1.58%</h2><sub>median change 2024, raw / mix-adjusted</sub></td>
</tr>
</table>

---

## Table of Contents

1. [Problem & Design](#problem--design)
2. [Tech Stack](#tech-stack)
3. [Pipeline Architecture](#pipeline-architecture)
4. [Warehouse Model](#warehouse-model)
5. [Results](#results)
6. [Visual Evidence](#visual-evidence)
7. [Quickstart & Reproduction](#quickstart--reproduction)
8. [Project Structure](#project-structure)
9. [Conclusion](#conclusion)
10. [Author](#author)

---

## Problem & Design

HM Land Registry publishes every residential sale registered in England and Wales as headerless CSV files (16 columns). Each record carries a `ppd_category` (A standard, B other) and a `record_status` (A add, C change, D delete) used by the monthly update file.

- **Typed landing.** Every column gets an explicit type: DuckDB's guesser reads a tenure of `F` as a boolean.
- **Update records.** Staging keeps the latest version of each transaction and drops deleted ones, so monthly update files can be appended to the same raw table.
- **Standard sales for prices.** Category B is reported separately; prices and changes use category A, as the official House Price Index does.
- **Mix check.** The 2024 median change is recomputed with property-type weights fixed at 2023 shares.

---

## Tech Stack

| Layer | Tools |
|---|---|
| **Extract / Load** | Python, `urllib`, DuckDB `read_csv` with explicit column types, SHA-256 manifest |
| **Warehouse** | DuckDB file |
| **Transform** | dbt-core + dbt-duckdb |
| **Reporting** | pandas, matplotlib, Jinja2 (one HTML file) |
| **Testing** | dbt tests (15) + `pytest` (10: idempotency, column width, latest-wins and deletes, mix weights, built marts, `ELMAS.md` AST audit) |

---

## Pipeline Architecture

```mermaid
flowchart LR
    A["Land Registry S3<br/>pp-2023.csv, pp-2024.csv"] --> B["Download if missing"]
    B --> C["Typed read_csv + manifest<br/>raw.price_paid"]
    C --> D["stg_price_paid<br/>latest version, deletes dropped"]
    S["Seed: property types"] --> E
    D --> E["fct_sales"]
    E --> F["mart_category_effect"]
    E --> G["mart_monthly_market"]
    E --> H["mart_mix_adjusted_change · mart_county_change"]
    F --> R["HTML report + PNG"]
    G --> R
    H --> R

    style C fill:#FEF3C7,stroke:#D97706,color:#0F172A
    style D fill:#CCFBF1,stroke:#0F766E,color:#0F172A
    style R fill:#FFE4E6,stroke:#BE123C,color:#0F172A
```

---

## Warehouse Model

| Table | Grain | Notes |
|---|---|---|
| `fct_sales` | Current transaction | Price, date, type, new build, tenure, county, category |
| `mart_category_effect` | Year x category | Sales, median, mean, sales over £5 M |
| `mart_monthly_market` | Month | Volumes, medians, new-build share |
| `mart_mix_adjusted_change` | Property type | 2023 and 2024 shares and medians |
| `mart_county_change` | County (≥ 2,000 sales a year) | Median and volume change |

---

## Results

| Year | Category | Sales | Median | Mean | Sales ≥ £5 M |
|---|---|---:|---:|---:|---:|
| 2023 | A | 708,606 | £286,500 | £368,001 | 629 |
| 2023 | B | 153,401 | £210,000 | £586,972 | 2,132 |
| 2024 | A | 764,804 | £291,000 | £369,895 | 531 |
| 2024 | B | 168,170 | £215,000 | £540,490 | 2,132 |

| Type (standard sales) | Share 2023 | Median 2023 | Median 2024 | Change |
|---|---:|---:|---:|---:|
| Semi-detached | 29.1% | £265,000 | £269,950 | +1.9% |
| Terraced | 27.0% | £227,000 | £235,000 | +3.5% |
| Detached | 25.2% | £420,000 | £415,000 | -1.2% |
| Flat or maisonette | 18.8% | £240,000 | £245,000 | +2.1% |

- **Category B has a lower median but a much higher mean:** cheap repossessions and very large company deals. Mixing it in distorts any average.
- **Mix did not move the 2024 change.** Type shares barely shifted, so raw (+1.57%) and mix-adjusted (+1.58%) agree. The check is still part of the report.
- **The North rose faster.** Merseyside +6.2%, Greater Manchester +5.6%, South Yorkshire +5.6%; Greater London +1.0%, Kent and Hertfordshire flat.
- **New builds bunch at quarter-ends.** The new-build share reaches 13-16% in March, June and December, against 7-10% otherwise.

---

## Visual Evidence

<p align="center"><img src="images/ukppd_category_effect.png" width="75%"/></p>
<p align="center"><img src="images/ukppd_monthly_market.png" width="85%"/></p>
<p align="center"><img src="images/ukppd_county_change.png" width="70%"/></p>

The full report is in [`reports/ukppd_market_report.html`](reports/ukppd_market_report.html).

---

## Quickstart & Reproduction

```powershell
pip install -r requirements.txt
.\run.ps1                       # or: python main.py  (downloads ~310 MB the first time)
python -m pytest -q             # 10 tests
```

Raw files and the DuckDB file are not committed; `main.py` rebuilds both.

---

## Project Structure

```text
UKPPD/
├── main.py
├── src/
│   ├── core/                          # frozen config, column registry, contracts
│   ├── ingestion/                     # downloader, typed idempotent landing
│   ├── transformation/dbt_runner.py
│   └── reporting/                     # mart queries, mix adjustment, figures, HTML report
├── warehouse/                         # dbt project: seeds, staging, marts, singular tests
├── reports/ukppd_market_report.html
├── tests/
└── images/
```

---

## Conclusion

A house price report first needs a population: standard sales only, current versions of each record, and the category B market shown on its own. With those rules in dbt and tested, the same pipeline can take the monthly update file every month.

---

## Author

**elm-as** · ElmasCore, "From Data to Systems" · part of the [DataScience hub](https://github.com/elm-as/DataScience)

Data: HM Land Registry Price Paid Data. Contains HM Land Registry data © Crown copyright and database right 2025. This data is licensed under the Open Government Licence v3.0.
