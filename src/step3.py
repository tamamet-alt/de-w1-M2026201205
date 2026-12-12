import csv
import time
import tracemalloc
from collections import defaultdict

PATH = "data/sales_2026201205.csv"


def read_rows(path):
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            yield row


def parse_amount(text):
    """Mətni ədədə çevirir. İkinci dəyər: vergüllü idi və düzəldildi mi."""
    try:
        return float(text), False
    except ValueError:
        return float(text.replace(",", ".")), True


def aggregate_python(path):
    totals = defaultdict(float)
    stats = {"rows": 0, "fixed": 0}
    for row in read_rows(path):
        stats["rows"] += 1
        amount, was_fixed = parse_amount(row["amount"])
        if was_fixed:
            stats["fixed"] += 1
        totals[(row["category"], row["store"])] += amount
    return totals, stats


if __name__ == "__main__":
    # 1) Vaxtı ölç (tracemalloc olmadan, çünki o proqramı yavaşladır)
    t0 = time.perf_counter()
    totals, stats = aggregate_python(PATH)
    elapsed = time.perf_counter() - t0

    # 2) Yaddaşı ölç (ayrıca işə salırıq)
    tracemalloc.start()
    aggregate_python(PATH)
    current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    print("Sətir sayı:", stats["rows"])
    print("Düzəldilən sətir:", stats["fixed"])
    print("Qrup sayı:", len(totals))
    print("Ümumi məbləğ:", round(sum(totals.values()), 2))
    print(f"Vaxt: {elapsed:.2f} san")
    print(f"Maksimum yaddaş (peak): {peak / 1024 / 1024:.2f} MB")