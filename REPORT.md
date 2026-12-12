# Həftə 1 hesabatı (ID: M2026201205)

## Data
`sales_2026201205.csv`: 942 395 data sətri (başlıqla 942 396), 38,51 MB.

## (a) Ən səmərəli format
| Format | Ölçü (MB) | Yazma (san) | Tam oxunma (san) | Yalnız amount (san) |
|---|---|---|---|---|
| CSV | 38,51 | - | - | - |
| JSON Lines | 83,89 | 2,27 | 3,45 | 3,30 |
| Parquet snappy | 7,24 | 0,25 | 0,07 | 0,01 |
| Parquet zstd | 4,47 | 0,26 | 0,05 | 0,01 |

Mənim datamda ən səmərəli format **Parquet zstd**-dir: CSV-dən 8,6 dəfə, JSON Lines-dan 18,8 dəfə kiçikdir və tam oxunması 0,05 san çəkir. Yalnız `amount` sütunu Parquet-də 0,01 san, JSON Lines-da 3,30 san çəkir, çünki Parquet yalnız lazımi sütunu oxuyur, JSON isə bütün sətri ayrışdırmalıdır.

JSON Lines CSV-dən böyükdür, çünki sütun adları (`"category"`, `"store"`, `"amount"`, `"sold_at"`) hər sətirdə təkrarlanır: 942 395 sətrin hər birində. Parquet-də isə `category` (6 dəyər) və `store` (4 dəyər) kimi təkrarlanan mətnlər lüğət kimi saxlanır, `amount` binar ədəd kimi yazılır və sütunlar ayrıca sıxılır.

**Üç üsul (kateqoriya × mağaza cəmi):**
| Üsul | Vaxt (san) | Peak yaddaş (MB) |
|---|---|---|
| Saf Python generator | 2,76 | 20,0 |
| pandas chunksize | 1,38 | 123,3 |
| DuckDB | 0,42 | 97,8 |

Üç nəticə eynidir: 24 qrup, ümumi məbləğ 31 208 896,47, ən böyük fərq 0,000000.

## (b) Mağaza sütunundakı vergül
"Bakı, Nərimanov" dəyəri CSV-də dırnaq içində saxlanılıb: `"Bakı, Nərimanov"`. CSV standartına görə vergül olan sahə ikiqat dırnaqla əhatə olunur, `csv.DictReader`, pandas və DuckDB isə dırnaq içindəki vergülü sütun ayırıcısı saymır. Ona görə sütunlar sürüşmədi və 942 395 sətrin hamısı 5 sütun kimi oxundu.

## (c) Ədədə çevrilməyən sətirlər
2852 sətirdə (0,30%) `amount` vergüllə yazılıb (məs. `38,12`, `58,4`), Python-un `float()` funksiyası isə yalnız nöqtə qəbul edir və `ValueError` verir. Vergülü nöqtə ilə əvəz edib ədədə çevirdim. Bu sətirlərin cəmi 91 240,76-dır (ümumi məbləğin 0,29%-i). Atsaydım, ümumi məbləğ 31 117 655,71 olardı və 24 qrupun hamısı az hesablanardı.

## Əlavə alətlər
- **Parquet metadata** (`pyarrow.parquet.ParquetFile(...).metadata`): zstd faylında 942 395 sətir 1 row group-dadır, `amount` sütunu ZSTD ilə sıxılıb və statistikada min 0,17, max 2391,24 saxlanılıb. Öyrəndim ki, Parquet bu min/max dəyərlərinə görə lazımsız hissələri oxumadan keçə bilir.
- **DuckDB `DESCRIBE`**: DuckDB `id`-ni BIGINT, `sold_at`-ı DATE kimi tanıdı, amma `amount`-u VARCHAR təxmin etdi, çünki 2852 sətirdə vergüllü dəyər var. Öyrəndim ki, tip təxmini ədədə çevrilməyən sətirlərin varlığını əvvəlcədən göstərir.