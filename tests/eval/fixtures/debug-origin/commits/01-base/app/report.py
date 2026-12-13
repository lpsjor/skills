from __future__ import annotations

import csv
import sys

from app.parse import parse_amount, parse_qty


def compute_total(csv_path: str) -> int:
    total = 0
    with open(csv_path, "r", encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh, delimiter=";")
        for row in reader:
            amount = parse_amount(row["amount"])
            qty = parse_qty(row["qty"])
            total += amount * qty
    return total


if __name__ == "__main__":
    print(compute_total(sys.argv[1]))
