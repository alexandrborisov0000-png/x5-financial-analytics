"""Rebuild the historical long-format dataset from the original X5 workbook.
Optional: source workbook is not distributed with this repository.
Usage: python src/extract_x5.py path/to/x5_financial_data.xlsx
"""
from pathlib import Path
import argparse
import pandas as pd

YEARS = [2019, 2020, 2021, 2022, 2023]
METRICS = {'Revenue': ('Profit and Loss', 5, [16, 17, 18, 19, 20]), 'Gross profit': ('Profit and Loss', 7, [16, 17, 18, 19, 20]), 'Operating profit': ('Profit and Loss', 12, [16, 17, 18, 19, 20]), 'Net income': ('Profit and Loss', 20, [16, 17, 18, 19, 20]), 'Total assets': ('Financial Position', 29, [11, 12, 13, 14, 15]), 'Total equity': ('Financial Position', 32, [11, 12, 13, 14, 15]), 'Total liabilities': ('Financial Position', 53, [11, 12, 13, 14, 15]), 'Cash': ('Financial Position', 26, [11, 12, 13, 14, 15]), 'Operating cash flow': ('Cash Flow', 29, [16, 17, 18, 19, 20]), 'Capital expenditure': ('Cash Flow', 32, [16, 17, 18, 19, 20]), 'Investing cash flow': ('Cash Flow', 47, [16, 17, 18, 19, 20]), 'Financing cash flow': ('Cash Flow', 57, [16, 17, 18, 19, 20]), 'Adjusted EBITDA': ('EBITDA', 13, [16, 17, 18, 19, 20]), 'EBITDA': ('EBITDA', 17, [16, 17, 18, 19, 20]), 'EBITDA margin': ('EBITDA', 18, [16, 17, 18, 19, 20]), 'Total debt': ('Debt', 5, [11, 12, 13, 14, 15]), 'Net debt (IAS 17)': ('Debt', 10, [11, 12, 13, 14, 15]), 'Lease liabilities': ('Debt', 12, [11, 12, 13, 14, 15]), 'Net debt / EBITDA (IFRS 16)': ('Debt', 13, [11, 12, 13, 14, 15])}


def extract(path):
    sheets = {name: pd.read_excel(path, sheet_name=name, header=None)
              for name in {v[0] for v in METRICS.values()}}
    records = []
    for metric, (sheet, row, cols) in METRICS.items():
        df = sheets[sheet]
        for year, col in zip(YEARS, cols):
            if df.iloc[4, col] != year:
                raise ValueError(f"Unexpected period: {sheet}, {col}")
            if sheet != "Debt" and str(df.iloc[3, col]).strip() != "IFRS 16":
                raise ValueError(f"Unexpected accounting basis: {sheet}, {col}")
            value = pd.to_numeric(df.iloc[row, col], errors="raise")
            unit = "ratio" if metric in ("EBITDA margin", "Net debt / EBITDA (IFRS 16)") else "RUB million"
            records.append(dict(Year=year, Metric=metric, Value=value, Unit=unit))
    return pd.DataFrame(records)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workbook", type=Path)
    parser.add_argument("--output", type=Path, default=Path("data/rebuilt_kpi.csv"))
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    extract(args.workbook).to_csv(args.output, index=False, encoding="utf-8-sig")
    print(f"Saved {args.output}")
