"""Fetch MOPS consolidated iXBRL reports for the study and ranking universe."""
import argparse
from pathlib import Path
import subprocess
import time

GROUPS = ("2317", "3231", "2382")
CANDIDATES = GROUPS + ("4938", "2324", "2356", "6669")
PERIODS = [(2023, 4), (2024, 4), (2025, 4), (2024, 3), (2025, 3), (2026, 3)]


def url(company, year, quarter):
    return (f"https://mopsov.twse.com.tw/server-java/t164sb01?step=1&CO_ID={company}"
            f"&SYEAR={year}&SSEASON={quarter}&REPORT_ID=C")


def reports():
    for company in CANDIDATES:
        for year, quarter in PERIODS if company in GROUPS else [(2025, 4)]:
            yield company, year, quarter


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", type=Path)
    folder = parser.parse_args().directory
    folder.mkdir(exist_ok=True, parents=True)
    for company, year, quarter in reports():
        path = folder / f"{company}-{year}-{quarter}.html"
        if path.exists() and b"ix:nonFraction" in path.read_bytes():
            continue
        response = subprocess.run(["curl", "-fsSL", "--retry", "2", "--max-time", "45",
                                   url(company, year, quarter)], capture_output=True, check=True)
        if b"ix:nonFraction" not in response.stdout:
            raise ValueError(f"Invalid filing: {path.name}")
        path.write_bytes(response.stdout)
        print(path.name, flush=True)
        time.sleep(1)
