import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from analysis import ROOT, load_metrics, load_sources

st.set_page_config(page_title="ODM | Working Capital", layout="wide")
st.markdown("""<style>
.block-container{max-width:1480px;padding-top:2.4rem}
h1,h2,h3{letter-spacing:-.035em}
div[data-testid="stMetric"]{border-top:3px solid #08786c;padding:12px 6px}
div[data-baseweb="tab-list"]{gap:1.6rem}
</style>""", unsafe_allow_html=True)
lang = st.selectbox("語言 / Language", ["繁體中文", "English"], label_visibility="collapsed", width=155)
en = lang == "English"


def tr(zh, english):
    return english if en else zh


companies = {"2317": tr("鴻海", "Hon Hai"), "3231": tr("緯創", "Wistron"), "2382": tr("廣達", "Quanta")}
colors = {"2317": "#08796C", "3231": "#3267A6", "2382": "#A85427"}
money = tr("TWD 十億元", "TWD billion")
days = tr("天", "days")
metrics = st.cache_data(load_metrics)()
sources = st.cache_data(load_sources)()

st.caption(tr("產業財務研究　 /　台灣電子代工", "INDUSTRY FINANCIALS　 /　 TAIWAN ELECTRONICS MANUFACTURING"))
st.title(tr("台灣三大電子代工集團的營運資金分析", "Working capital at Taiwan’s three largest electronics manufacturers"))
st.write(tr("營收成長時，庫存、收款與付款天數如何變化？現金轉換週期（CCC）與自由現金流（FCF）是否同方向？",
            "As sales grow, how do inventory, collection and payment days change? Do the cash conversion cycle (CCC) and free cash flow (FCF) move together?"))

def style(fig, unit):
    fig.update_layout(height=290, plot_bgcolor="white", paper_bgcolor="white",
                      margin=dict(t=14,b=10,l=10,r=15), font=dict(color="#233C40"),
                      legend=dict(orientation="h", y=-.21), hovermode="closest")
    fig.update_yaxes(title=unit, tickformat=",.1f", gridcolor="#E1E9E6",
                     zeroline=True, zerolinewidth=2, zerolinecolor="#85969A")
    fig.update_xaxes(type="category")
    return fig


def trend(frame, key, unit, divisor):
    fig = go.Figure()
    for company, part in frame.groupby("company", sort=False):
        fig.add_scatter(x=part.year.astype(str), y=part[key]/divisor, name=companies[company],
                        mode="lines+markers", marker_size=8, line=dict(color=colors[company],width=3),
                        hovertemplate="%{x} · %{y:,.2f} "+unit+"<extra>%{fullData.name}</extra>")
    return style(fig, unit)


def bridge(frame, components, total, unit, divisor):
    fig = go.Figure()
    x = [f"{year} · {companies[c]}" for year,c in zip(frame.year, frame.company)]
    for col, name, sign, color in components:
        fig.add_bar(x=x, y=sign*frame[col]/divisor, name=name, marker_color=color,
                    hovertemplate="%{x}<br>%{y:+,.2f} "+unit+"<extra>%{fullData.name}</extra>")
    fig.add_scatter(x=x, y=frame[total]/divisor, mode="markers", name=tr("淨變動","Net change"),
                    marker=dict(symbol="diamond",color="#172F32",size=10),
                    hovertemplate="%{x}<br>%{y:+,.2f} "+unit+"<extra>%{fullData.name}</extra>")
    fig.update_layout(barmode="relative")
    return style(fig, unit)


labels = {
    "company":tr("代號","Ticker"),"year":tr("年度","Year"),"period":tr("期間","Period"),
    "days":tr("期間天數","Calendar days"),"revenue":tr("營收","Revenue"),"cogs":tr("營業成本","COGS"),
    "inventory":tr("期末存貨","Inventory"),"ar":tr("期末應收","Trade receivables"),"ap":tr("期末應付","Trade payables"),
    "inventory_turns":tr("存貨週轉次數","Inventory turns"),"ar_turns":tr("應收週轉次數","Receivable turns"),
    "ap_turns":tr("應付週轉次數","Payable turns"),"revenue_yoy":tr("營收年增率","Revenue YoY"),
    "fcf_margin":tr("FCF 率","FCF margin"),"margin_change_pp":tr("FCF 率同期差異（百分點）","FCF margin change (pp)")}
for col in metrics:
    labels.setdefault(col,col.upper().replace("DELTA_","Δ"))


def display_table(frame):
    table = frame.copy()
    for c in table:
        if c in ("company","year","period"): continue
        if c in ("fcf_margin","revenue_yoy"):
            fmt = "{:,.2%}"
        elif c in ("days","revenue","cogs","inventory","ar","ap","ocf","capex","fcf","delta_ocf","delta_fcf","delta_capex"):
            fmt = "{:,.0f}"
        else:
            fmt = "{:,.2f}"
        table[c] = table[c].map(lambda v: "—" if pd.isna(v) else fmt.format(v))
    return table.rename(columns=labels)


def render(period, period_label):
    selected = st.multiselect(tr("集團","Groups"), list(companies), default=list(companies),
                              format_func=lambda c: f"{companies[c]} · {c}", key=period)
    frame = metrics[(metrics.period == period) & metrics.company.isin(selected)].sort_values(["year","company"])
    if frame.empty:
        st.info(tr("請選擇至少一家集團。","Select at least one group."))
        return
    latest = frame[frame.year == frame.year.max()].sort_values("revenue", ascending=False)
    for panel, row in zip(st.columns(len(latest)), latest.itertuples()):
        panel.metric(f"{companies[row.company]} · {row.year} {period_label} · "+tr("營收","Revenue"),
                     f"{row.revenue/1e6:,.1f} {money}",f"{row.revenue_yoy:+,.1%} YoY")
    st.subheader(tr("營收、週期與現金流","Revenue, cycle and cash flow"))
    for panel, (col,title,unit,div) in zip(st.columns(3), [
        ("revenue",tr("營業收入","Revenue"),money,1e6),("ccc",tr("現金轉換週期","Cash conversion cycle"),days,1),
        ("fcf",tr("自由現金流","Free cash flow"),money,1e6)]):
        with panel:
            st.markdown(f"**{title}** · {period_label}")
            st.plotly_chart(trend(frame,col,unit,div),key=f"{period}_{col}",width="stretch")
    st.subheader(tr("同期變動拆解","Year-over-year contributions"))
    changes = frame[frame.year > frame.year.min()]
    for panel,(title,parts,total,unit,div) in zip(st.columns(2),[
        ("ΔCCC",[("delta_dio","ΔDIO",1,"#086F66"),("delta_dso","ΔDSO",1,"#5487A7"),("delta_dpo","−ΔDPO",-1,"#C6844F")],"delta_ccc",days,1),
        ("ΔFCF",[("delta_ocf","ΔOCF",1,"#086F66"),("delta_capex","−ΔCapEx",-1,"#C6844F")],"delta_fcf",money,1e6)]):
        with panel:
            st.markdown(f"**{title}** · {period_label}")
            st.plotly_chart(bridge(changes,parts,total,unit,div),key=period+total,width="stretch")
    st.caption(tr("柱形為各項帶正負號的貢獻；菱形為加總。每筆均與去年相同期間比較。",
                  "Bars show signed contributions. Diamonds show their sum. Each comparison uses the same period a year earlier."))
    with st.expander(tr("指標表與官方來源","Metrics and official filings")):
        st.caption(tr("金額為 TWD 千元；週轉率為次／當期。基期與缺值顯示為 —。","Amounts in TWD thousands. Turnover is per period. Baselines and missing values display as —."))
        table = display_table(frame)
        st.dataframe(table,hide_index=True)
        sub = sources[(sources.period==period) & sources.company.isin(selected)]
        st.dataframe(sub[["company","year","code","label_en" if en else "label_zh","context","raw_twd_thousands","source"]]
                     .assign(raw_twd_thousands=lambda d:d.raw_twd_thousands.map("{:,.0f}".format)),
                     column_config={"source":st.column_config.LinkColumn(tr("官方財報","Filing"),display_text="MOPS ↗")},hide_index=True)
        left,right = st.columns(2)
        for panel, data, name, label in [(left,frame,"metrics",tr("下載指標","Download metrics")),
                                          (right,sub,"sources",tr("下載來源","Download sources"))]:
            panel.download_button(label+" · CSV",data.to_csv(index=False).encode("utf-8-sig"),f"{period}_{name}.csv","text/csv",key=period+name)


tabs = st.tabs([tr("2023–2025 全年","2023–2025 Full year"),tr("2024–2026 前三季","2024–2026 Nine months")])
for tab, p, name in zip(tabs,["FY","9M"],[tr("全年","FY"),tr("前三季","9M")]):
    with tab:
        render(p,name)
st.divider()
st.markdown((ROOT/"docs"/("case.en.md" if en else "case.zh.md")).read_text(encoding="utf-8"))
