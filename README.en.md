# Working capital at Taiwan’s three largest electronics manufacturers

**Revenue growth, the cash conversion cycle and free cash flow** · [繁體中文](README.md)

**Publication status**　The dashboard runs locally. The GitHub repository creation page requires sign-in. Public repository creation, Community Cloud deployment and signed-out verification are pending.

![Annual dashboard, captured from the running app](docs/annual_eng.png)

## Findings

Revenue grew in all 12 year-over-year comparisons. CCC and FCF both fell in four comparisons and moved in opposite directions in eight. A shorter cycle can coexist with growing absolute funding needs and higher equipment spending.

In the first nine months of 2026, Quanta grew revenue 99.41%. Inventory and receivable days rose 16.61 and 6.88, while payable days rose 38.65. CCC shortened 15.16 days. OCF fell TWD 8.55 billion and cash equipment purchases increased TWD 21.29 billion, reducing FCF by TWD 29.84 billion. The accounts show how much each item contributed. Identifying changes in payment terms would require transaction-level evidence. [Case and filing reference](docs/case.en.md)

## Selection and coverage

The candidate universe is seven Taiwan-listed electronics manufacturing services and contract manufacturing issuers reviewed for this study. Ranking uses FY 2025 consolidated revenue, line 4000. The three highest-ranked issuers form the analytical sample. Wiwynn belongs to Wistron, so the candidate totals overlap. The ranking applies only to this named universe. [Candidate figures and official filings](data/candidates.csv)

| Rank | Issuer | Ticker | FY 2025 revenue (TWD thousands) |
|---:|---|---:|---:|
| 1 | Hon Hai | 2317 | 8,103,104,763 |
| 2 | Wistron | 3231 | 2,186,522,636 |
| 3 | Quanta | 2382 | 2,123,689,447 |
| 4 | Pegatron | 4938 | 1,117,160,381 |
| 5 | Wiwynn | 6669 | 950,663,310 |
| 6 | Compal | 2324 | 757,513,030 |
| 7 | Inventec | 2356 | 691,190,326 |

The 18 observations have a unique ticker, year and period type. FY uses January–December flows and December 31 balances in 2023–2025. Nine months uses January–September flows and September 30 balances in 2024–2026. Each observation uses its own consolidated filing’s current-period column. Later comparative columns may reflect reclassifications. For example, Quanta reported FY 2024 OCF of TWD −35,330,305 thousand in the FY 2024 filing and TWD −39,515,916 thousand in the FY 2025 comparative column. This dataset uses the former. [FY 2024 filing](https://mopsov.twse.com.tw/server-java/t164sb01?step=1&CO_ID=2382&SYEAR=2024&SSEASON=4&REPORT_ID=C) · [FY 2025 filing](https://mopsov.twse.com.tw/server-java/t164sb01?step=1&CO_ID=2382&SYEAR=2025&SSEASON=4&REPORT_ID=C)

## Calculations and limitations

- Inventory turns = cost of sales (5000) / ending inventory (130X). Receivable turns = revenue (4000) / ending trade receivables. Payable turns = cost of sales / ending trade payables.
- Include reported trade notes, accounts and related-party equivalents, net where applicable (1150–1180 and 2150–2180 in steps of 10). Exclude other receivables and payables. Quanta’s 1172 detail sits inside its 1170 subtotal. Wistron’s FY 2023 receivables note includes TWD 46,093 thousand of trade notes within the reconciled subtotal. Each contributes once.
- DIO, DSO and DPO equal actual calendar days / respective turns. FY uses 365 days and nine months uses 273, rising to 366 and 274 in 2024. Turnover is measured in times per period.
- CCC = DIO + DSO − DPO. Its year-over-year bridge is ΔDIO + ΔDSO − ΔDPO. FCF = operating cash flow (AAAA) − positive cash purchases of property, plant and equipment (B02700). Its bridge is ΔOCF − ΔCapEx.
- Revenue growth = current revenue / prior comparable revenue − 1. FCF margin = FCF / revenue. Margin changes are percentage-point differences. FY 2023 and 9M 2024 are baselines. Missing or zero divisors yield NULL. The interface shows baseline differences and missing values as “—”.
- All seven analytical inputs are populated. Subaccounts follow each issuer’s filing presentation. The data retain TWD thousands and full calculation precision. The charts display TWD billions. Period-end balances are sensitive to seasonality and transaction timing. Cost of sales proxies for purchases. Cash CapEx covers only PPE purchases. Company mix and consolidation scope limit comparisons.

## Run in VS Code

Open the folder containing `app.py` and run these commands at the repository root. Use **Python 3.12** locally (verified with 3.12.0) and select 3.12 in Community Cloud’s advanced settings.

**macOS**

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python validate.py
python -m streamlit run app.py
```

**Windows PowerShell**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe validate.py
.\.venv\Scripts\python.exe -m streamlit run app.py
```

## Reproduce and verify

The app builds an in-memory SQLite database from the bundled [statement inputs](data/statements.csv) and executes the [metric SQL](sql/metrics.sql). The [source ledger](data/sources.csv) contains 150 signed filing lines with bilingual labels, account codes, XBRL concepts, reporting contexts, original units and official URLs. Startup works offline after installing dependencies.

To retrieve and parse the original consolidated iXBRL filings, use an empty cache directory, internet access and curl. Run the commands with the project environment’s Python.

```bash
python scripts/download.py .cache/filings
python scripts/rebuild.py .cache/filings
python validate.py
```

Validation checks keys, period days, source aggregation, six baselines and both bridges for all 12 changes. Independent spot checks compare reported revenue, OCF and PPE purchases for all three issuers in FY 2025 and 9M 2026. Community Cloud settings are branch `main`, entry point `app.py`, Python 3.12.

![Nine-month dashboard, captured from the running app](docs/nine-month_eng.png)
