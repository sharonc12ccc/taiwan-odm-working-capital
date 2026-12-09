"""Extract current-period primary-statement lines into versioned CSVs."""
import argparse
from pathlib import Path

import pandas as pd
from bs4 import BeautifulSoup

from download import GROUPS, reports, url

ROOT = Path(__file__).resolve().parents[1]
LINES = {"4000": "revenue", "5000": "cogs", "130X": "inventory", "AAAA": "ocf",
         "B02700": "capex", **dict.fromkeys(("1150", "1160", "1170", "1180"), "ar"),
         **dict.fromkeys(("2150", "2160", "2170", "2180"), "ap")}


def extract(path, company, year, quarter):
    raw = path.read_bytes()
    try:
        html = raw.decode("utf-8")
    except UnicodeDecodeError:
        html = raw.decode("cp950", errors="replace")
    soup = BeautifulSoup(html, "lxml")
    assert f"{company} {year}Q{quarter}" in soup.title.get_text()
    end = f"{year}{'0930' if quarter == 3 else '1231'}"
    result = []
    for row in soup.find_all("tr"):
        cells = row.find_all("td", recursive=False)
        if len(cells) < 3:
            continue
        code = cells[0].get_text(strip=True)
        if code not in LINES or not cells[1].select_one(".zh"):
            continue
        metric = LINES[code]
        if company not in GROUPS and metric != "revenue":
            continue
        ctx = ("AsOf" + end if metric in ("ar", "ap", "inventory")
               else f"From{year}0101To{end}")
        facts = row.find_all("ix:nonfraction", attrs={"contextref": ctx})
        assert len(facts) <= 1, (path, code, ctx)
        value = None
        if facts:
            fact = facts[0]
            assert fact["unitref"] == "TWD" and fact["scale"] == "3", (path, code)
            value = int(fact.get_text(strip=True).replace(",", ""))
            if fact.get("sign") == "-":
                value = -value
        result.append(dict(company=company, year=year, period="9M" if quarter == 3 else "FY",
                           metric=metric, code=code, label_zh=cells[1].select_one(".zh").get_text(strip=True),
                           label_en=cells[1].select_one(".en").get_text(strip=True),
                           concept=facts[0]["name"] if facts else None, context=ctx,
                           raw_twd_thousands=value, unit="TWD 1,000", source=url(company, year, quarter)))
    assert len(result) == len({r["code"] for r in result}), path
    return result


def rebuild(folder):
    rows = []
    for company, year, quarter in reports():
        rows.extend(extract(folder / f"{company}-{year}-{quarter}.html", company, year, quarter))
    facts = pd.DataFrame(rows)
    facts["raw_twd_thousands"] = facts.raw_twd_thousands.astype("Int64")
    ranking = facts.query("year == 2025 and period == 'FY' and metric == 'revenue'").sort_values(
        "raw_twd_thousands", ascending=False)
    assert set(ranking.head(3).company) == set(GROUPS)
    ranking.to_csv(ROOT / "data/candidates.csv", index=False)
    facts = facts[facts.company.isin(GROUPS)]
    facts.to_csv(ROOT / "data/sources.csv", index=False)
    values = facts.groupby(["company", "year", "period", "metric"]).raw_twd_thousands.agg(
        lambda x: x.sum(skipna=False)).unstack()
    assert (values.capex.dropna() <= 0).all()
    values.capex = -values.capex
    values.astype("Int64").to_csv(ROOT / "data/statements.csv")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", type=Path)
    rebuild(parser.parse_args().directory)
