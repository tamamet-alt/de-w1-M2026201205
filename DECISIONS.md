# Qərar jurnalı

## Qərar 1: Vergüllü məbləğləri atmadım, düzəltdim
Datamda 942 395 sətirdən 2852-də (0,30%) `amount` vergüllə yazılıb (məs. `38,12`). Alternativ olaraq bu sətirləri atmaq olardı, amma onların cəmi 91 240,76-dır və atsam ümumi məbləğ 31 208 896,47 əvəzinə 31 117 655,71 çıxardı, yəni 24 qrupun hamısı az hesablanardı. Ona görə vergülü nöqtə ilə əvəz edib ədədə çevirdim.

## Qərar 2: Sətri `split(",")` ilə yox, `csv` modulu ilə oxudum
Mağaza sütununda "Bakı, Nərimanov" kimi vergüllü dəyər var. `split(",")` bu sətirdə 6 hissə verərdi və sütunlar sürüşərdi. `csv.DictReader` isə dırnaq içindəki vergülü sütun ayırıcısı saymır, ona görə 942 395 sətrin hamısı 5 sütun kimi oxundu.

## Qərar 3: Formatlar üçün Parquet zstd seçdim
Mənim datamda fayl ölçüləri: CSV 38,51 MB, JSON Lines 83,89 MB, Parquet snappy 7,24 MB, Parquet zstd 4,47 MB. Yazma vaxtları snappy (0,24 san) ilə zstd (0,27 san) arasında demək olar ki, fərqsizdir, zstd isə 38% kiçikdir. JSON Lines-ı rədd etdim, çünki həm 2,2 dəfə böyükdür, həm də `amount` sütununu oxumaq 3,35 san çəkir (Parquet-də 0,01 san).

## Qərar 4: Aqreqasiya üçün DuckDB, yaddaş məhdud olsa saf Python
Üç üsulun nəticəsi eynidir (ən böyük fərq 0,000000). DuckDB 0,42 san ilə ən sürətlidir (pandas 1,38 san, saf Python 2,76 san). Saf Python generator isə ən az yaddaş işlədir (20,0 MB, pandas 123,3 MB). Ona görə sürət vacibdirsə DuckDB, yaddaş çox məhduddursa generator seçərdim.