import os
import statistics
import time

import pandas as pd

CSV_PATH = "data/sales_2026201205.csv"
JSONL_PATH = "data/sales_2026201205.jsonl"
SNAPPY_PATH = "data/sales_2026201205.snappy.parquet"
ZSTD_PATH = "data/sales_2026201205.zstd.parquet"
RUNS = 3


def load_clean_csv(path):
    df = pd.read_csv(path, dtype={"amount": str})
    df["amount"] = df["amount"].str.replace(",", ".").astype(float)
    df["sold_at"] = pd.to_datetime(df["sold_at"])
    return df


def median_time(func, runs=RUNS):
    times = []
    for _ in range(runs):
        t0 = time.perf_counter()
        func()
        times.append(time.perf_counter() - t0)
    return statistics.median(times)


def size_mb(path):
    return os.path.getsize(path) / 1024 / 1024


if __name__ == "__main__":
    df = load_clean_csv(CSV_PATH)
    print("Yüklənən sətir:", len(df))

    formats = {
        "JSON Lines": {
            "path": JSONL_PATH,
            "write": lambda: df.to_json(JSONL_PATH, orient="records", lines=True, force_ascii=False),
            "read_all": lambda: pd.read_json(JSONL_PATH, lines=True),
            "read_amount": lambda: pd.read_json(JSONL_PATH, lines=True)["amount"],
        },
        "Parquet snappy": {
            "path": SNAPPY_PATH,
            "write": lambda: df.to_parquet(SNAPPY_PATH, compression="snappy", index=False),
            "read_all": lambda: pd.read_parquet(SNAPPY_PATH),
            "read_amount": lambda: pd.read_parquet(SNAPPY_PATH, columns=["amount"]),
        },
        "Parquet zstd": {
            "path": ZSTD_PATH,
            "write": lambda: df.to_parquet(ZSTD_PATH, compression="zstd", index=False),
            "read_all": lambda: pd.read_parquet(ZSTD_PATH),
            "read_amount": lambda: pd.read_parquet(ZSTD_PATH, columns=["amount"]),
        },
    }

    print(f"{'Format':<16}{'MB':>9}{'Yazma':>9}{'Tam oxu':>10}{'Amount':>9}")
    print(f"{'CSV (əsas)':<16}{size_mb(CSV_PATH):>9.2f}")
    for name, f in formats.items():
        write_t = median_time(f["write"])
        read_all_t = median_time(f["read_all"])
        read_amount_t = median_time(f["read_amount"])
        print(f"{name:<16}{size_mb(f['path']):>9.2f}{write_t:>9.2f}{read_all_t:>10.2f}{read_amount_t:>9.2f}")