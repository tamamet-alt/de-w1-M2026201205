import json
import statistics
import subprocess
import sys
import time

PATH = "data/sales_2026201205.csv"
RUNS = 3


def run_python(path):
    from step3 import aggregate_python
    totals, _ = aggregate_python(path)
    return dict(totals)


def run_pandas(path):
    import pandas as pd
    totals = None
    for chunk in pd.read_csv(path, dtype={"amount": str}, chunksize=100_000):
        chunk["amount"] = chunk["amount"].str.replace(",", ".").astype(float)
        part = chunk.groupby(["category", "store"])["amount"].sum()
        totals = part if totals is None else totals.add(part, fill_value=0)
    return {k: float(v) for k, v in totals.items()}


def run_duckdb(path):
    import duckdb
    rows = duckdb.sql(f"""
        SELECT category, store,
               SUM(CAST(REPLACE(amount, ',', '.') AS DOUBLE))
        FROM read_csv('{path}', header = true, types = {{'amount': 'VARCHAR'}})
        GROUP BY category, store
    """).fetchall()
    return {(c, s): float(t) for c, s, t in rows}


METHODS = {"python": run_python, "pandas": run_pandas, "duckdb": run_duckdb}


def worker(name):
    import psutil
    t0 = time.perf_counter()
    totals = METHODS[name](PATH)
    elapsed = time.perf_counter() - t0
    peak_mb = psutil.Process().memory_info().peak_wset / 1024 / 1024
    out = {
        "time": elapsed,
        "peak_mb": peak_mb,
        "totals": {f"{k[0]}|{k[1]}": v for k, v in totals.items()},
    }
    print(json.dumps(out))


def main():
    results = {}
    for name in METHODS:
        times, peaks, totals = [], [], None
        for _ in range(RUNS):
            p = subprocess.run(
                [sys.executable, "-W", "ignore", __file__, name],
                capture_output=True, text=True, check=True,
            )
            r = json.loads(p.stdout.strip().splitlines()[-1])
            times.append(r["time"])
            peaks.append(r["peak_mb"])
            totals = r["totals"]
        results[name] = (statistics.median(times), max(peaks), totals)

    print(f"{'Üsul':<10}{'Vaxt (san)':>12}{'Peak yaddaş (MB)':>20}")
    for name, (t, peak, _) in results.items():
        print(f"{name:<10}{t:>12.2f}{peak:>20.1f}")

    base = results["python"][2]
    print()
    for name in ("pandas", "duckdb"):
        other = results[name][2]
        same_keys = set(base) == set(other)
        max_diff = max(abs(base[k] - other[k]) for k in base)
        print(f"python və {name}: açarlar eynidir = {same_keys}, "
              f"ən böyük fərq = {max_diff:.6f}")
    print("Qrup sayı:", len(base))
    print("Ümumi məbləğ:", round(sum(base.values()), 2))


if __name__ == "__main__":
    if len(sys.argv) > 1:
        worker(sys.argv[1])
    else:
        main()