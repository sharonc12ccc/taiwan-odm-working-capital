from pathlib import Path
import sqlite3
from contextlib import closing

import pandas as pd

ROOT = Path(__file__).resolve().parent


def load_metrics():
    frame = pd.read_csv(ROOT / "data/statements.csv", dtype={"company": str})
    with closing(sqlite3.connect(":memory:")) as db:
        frame.to_sql("statements", db, index=False)
        db.execute("CREATE UNIQUE INDEX period_key ON statements(company,year,period)")
        return pd.read_sql_query((ROOT / "sql/metrics.sql").read_text(), db)


def load_sources():
    return pd.read_csv(ROOT / "data/sources.csv", dtype={"company": str, "code": str})
