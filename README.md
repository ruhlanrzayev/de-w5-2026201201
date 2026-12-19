# de-w5-2026201201

Oz hava API-m: Open-Meteo-dan Azerbaycan seherleri ucun gundelik hava datasi cekilir, SQLite-da saxlanir ve Flask API ile verilir.

## Endpointler (yalniz GET, JSON)
| Endpoint | Mena |
|---|---|
| `/v1/health` | status, setir sayi, son yukleme |
| `/v1/cities` | seherler ve her biri ucun gun sayi |
| `/v1/weather?city=&start=&end=&page=&per_page=` | gundelik hava, sehifeleme (per_page 1-100) |
| `/v1/weather/<city>/summary?start=&end=` | orta temperatur, cemi yagis, en isti ve en soyuq gun |

Seherler: baku, ganja, sumgait, shaki, lankaran, nakhchivan.
Xetalar: 400 (yanlis parametr), 404 (namelum seher / data yoxdur), 405 (GET-den basqa metod).

## Fayllar
- `src/ingest.py` — Open-Meteo-dan data cekir (retry, backoff + jitter, upsert), log: `logs/ingest.log`
- `src/api.py` — Flask API
- `src/client.py` — oz API-mi istifade eden script
- `tests/` — pytest (API ve ingest retry/idempotentlik)
