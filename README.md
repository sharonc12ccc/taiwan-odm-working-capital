# 台灣三大電子代工集團的營運資金分析

**營收成長、現金轉換週期與自由現金流** · [English](README.en.md)

**展示狀態**　可在本機執行。GitHub 建立倉庫入口要求登入；公開倉庫、Streamlit Community Cloud 部署與匿名瀏覽驗證待完成。

![全年組 Dashboard，本機瀏覽器實際畫面](docs/annual.png)

## 研究結果

三家公司在 12 組可比期間的營收均成長，但 CCC 與 FCF 的方向並不固定。以數值增減判定，兩者同降 4 次，方向相反 8 次。CCC 縮短通常代表每一元營運所需的資金占用期間縮短；FCF 還受業務規模、營運活動其他收支與設備支出影響。

**廣達 2026 年前三季**的營收年增 99.41%。DIO 增加 16.61 天、DSO 增加 6.88 天、DPO 增加 38.65 天，使 CCC 淨減 15.16 天。同期間 OCF 減少 TWD 8.55 十億元、CapEx 增加 TWD 21.29 十億元，FCF 減少 TWD 29.84 十億元。現金流量表可核對備貨、應收與應付的現金影響；付款條件是否改變仍需交易層級證據。[完整案例與財報定位](docs/case.zh.md)

## 樣本與資料

候選範圍為本研究核對的七家台灣上市電子製造服務／代工業者，以各申報主體 2025 年 1–12 月合併損益表的 4000 營業收入合計排序。納入前三名。此排名僅涵蓋下表；緯穎屬緯創集團，候選營收有合併範圍重疊，不能相加作為產業規模。[排序底稿與七份正式財報](data/candidates.csv)

| 排名 | 集團 | 代號 | 2025 合併營收（TWD 千元） |
|---:|---|---:|---:|
| 1 | 鴻海 | 2317 | 8,103,104,763 |
| 2 | 緯創 | 3231 | 2,186,522,636 |
| 3 | 廣達 | 2382 | 2,123,689,447 |
| 4 | 和碩 | 4938 | 1,117,160,381 |
| 5 | 緯穎 | 6669 | 950,663,310 |
| 6 | 仁寶 | 2324 | 757,513,030 |
| 7 | 英業達 | 2356 | 691,190,326 |

主表共有 18 筆，識別鍵為代號、年度、期間類型。全年取 2023–2025 年 1–12 月及 12/31 餘額；前三季取 2024–2026 年 1–9 月及 9/30 餘額。每筆採該期合併財報本期欄。後期財報可能重分類前期比較數，例如廣達 2024 年 OCF 在該年報為 TWD −35,330,305 千元，在 2025 年報比較欄為 TWD −39,515,916 千元。本作品採前者。[2024 財報](https://mopsov.twse.com.tw/server-java/t164sb01?step=1&CO_ID=2382&SYEAR=2024&SSEASON=4&REPORT_ID=C) · [2025 財報](https://mopsov.twse.com.tw/server-java/t164sb01?step=1&CO_ID=2382&SYEAR=2025&SSEASON=4&REPORT_ID=C)

## 指標口徑

| 指標 | 計算與取數 |
|---|---|
| 存貨週轉率 | 5000 營業成本合計 ÷ 130X 期末存貨 |
| 應收週轉率 | 4000 營收 ÷ 期末營業應收款。取表列票據、帳款淨額與關係人項目（1150、1160、1170、1180） |
| 應付週轉率 | 5000 營業成本 ÷ 期末營業應付款。取表列票據、帳款與關係人項目（2150、2160、2170、2180） |
| DIO、DSO、DPO | 實際天數 ÷ 對應週轉率（次／當期）。全年 365 天、前三季 273 天，2024 年分別為 366、274 天 |
| CCC | DIO + DSO − DPO。同期變動為 ΔDIO + ΔDSO − ΔDPO |
| FCF | AAAA 營業活動淨現金流 − B02700 購置不動產、廠房及設備現金支出。CapEx 轉為正數；ΔFCF = ΔOCF − ΔCapEx |
| FCF 率 | FCF ÷ 營收。兩期百分率直接相減，以百分點表示 |
| 營收年增率 | 本期營收 ÷ 去年相同期間營收 − 1 |

排除其他應收／應付款。廣達 1170 是應收帳款淨額小計，1172 為其明細，只採 1170。緯創 2023 年應收款附註的 TWD 46,093 千元應收票據已含在與報表相符的合計，只計一次。主表原始七項指標均有值；未單列的細項維持原報表列示方式。分母為零或缺值傳回 NULL；2023 全年、2024 前三季的年增率與差異均顯示「—」。金額底稿以 TWD 千元保留原精度，趨勢圖以 TWD 十億元顯示。

期末餘額易受季節性、交貨與採購時點影響。成本是賒購額的替代值。FCF 的 CapEx 僅涵蓋現金購置不動產、廠房及設備。各公司業務組合與合併範圍不同，公式拆解只能說明數值貢獻。

## 在 VS Code 啟動

開啟含有 `app.py` 的專案資料夾。使用 Python **3.12**（本機驗證 3.12.0；Community Cloud 的 Advanced settings 亦選 3.12）。由已下載的專案或乾淨 clone 的根目錄執行。

**macOS**

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python validate.py
python -m streamlit run app.py
```

**Windows PowerShell**（直接使用虛擬環境的 Python）

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe validate.py
.\.venv\Scripts\python.exe -m streamlit run app.py
```

## 重建與驗證

啟動時以隨附 CSV 建立記憶體 SQLite 資料庫。可在離線環境分析。手動更新財報需連網並可執行 curl；在上述虛擬環境中對空的快取目錄執行以下指令，Windows 可將 python 換成上方虛擬環境執行檔。

```bash
python scripts/download.py .cache/filings
python scripts/rebuild.py .cache/filings
python validate.py
```

[來源表](data/sources.csv)保留 150 筆原始科目，包括官方連結、科目代碼、中英文名稱、XBRL concept、期間 context、原始帶符號金額與單位。[分析底稿](data/statements.csv)匯整七項輸入。[核心 SQL](sql/metrics.sql)保留計算精度，僅在畫面四捨五入。

驗證程式檢查全部識別鍵、日期天數、來源加總、六個基期、十二組 CCC 與 FCF 拆解。另以每家公司 2025 全年與 2026 前三季報表的營收、OCF、設備支出作獨立抽查。部署設定為分支 `main`、入口 `app.py`、Python 3.12。

![前三季 Dashboard，本機瀏覽器實際畫面](docs/nine-month_eng.png)
