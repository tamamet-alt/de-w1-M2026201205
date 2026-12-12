import duckdb
import pyarrow.parquet as pq

pf = pq.ParquetFile("data/sales_2026201205.zstd.parquet")
meta = pf.metadata
print("Sətir:", meta.num_rows, "| row group sayı:", meta.num_row_groups)
col = meta.row_group(0).column(3)
print("Sütun:", col.path_in_schema, "| sıxışdırma:", col.compression)
print("min/max:", col.statistics.min, col.statistics.max)
print()
print(duckdb.sql("DESCRIBE SELECT * FROM 'data/sales_2026201205.csv'"))