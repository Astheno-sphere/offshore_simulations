# Live status: external dependencies

Generated 2026-11-30T14:27:17Z by `python -m offsim.live.cli` (weekly workflow `live-check`).

A probe that needs a secret reports skipped. A schema hash that changes between runs means a response key or variable was renamed or removed; the live-check issue then lists the keys added and removed.

| Probe | OK | Latency (s) | Last ok (UTC) | Schema hash | Detail |
|---|---|---|---|---|---|
| overpass | yes | 43.36 | 2026-11-30 | 8ded2876fa2d0ef3 | 57 coastline ways in the Molde box |
| sodir | yes | 0.66 | 2026-11-30 | 6de58734dcef3b97 | 68 layers listed |
| nora3_wind | yes | 0.56 | 2026-11-30 | 401c765f2e400e65 | 10 variables, all 2 expected present |
| nora3_wave | yes | 1.99 | 2026-11-30 | 01782519b996f15c | 25 variables, all 3 expected present |
| norkyst | yes | 0.80 | 2026-11-30 | 64fd84e4eba10ca2 | 17 variables, all 2 expected present |
| kartverket_stedsnavn | yes | 0.57 | 2026-11-30 | 9c147c26ae4f473a | 5 hits for Molde, 5 with a point |
| geonorge_dtm | yes | 0.54 | 2026-11-30 | 59c6f3fc687c4213 | capabilities answered; polygon selection False |
| geofabrik | yes | 1.68 | 2026-11-30 | 0387839065771504 | norway-latest.osm.pbf 1380 MB, last-modified Mon, 30 Nov 2026 00:37:01 GMT |
| entur_gtfs | yes | 0.73 | 2026-11-30 | 0387839065771504 | aggregated GTFS zip 560 MB, last-modified Mon, 30 Nov 2026 14:21:37 GMT |
| entur_vehicles | yes | 0.28 | 2026-11-30 | edb57bcaa6a1d133 | 23 vehicles in the Oslo box |
| barentswatch | yes | 0.43 | 2026-11-30 | 07bce3055a086a8c | token issued (expires_in 3600 s) |
| openalex | yes | 0.42 | 2026-11-30 | dcbec9fe6134de77 | 1 record on the anonymous pool (OFFSIM_MAILTO not set) |
| crossref | yes | 0.36 | 2026-11-30 | afbe6194f712a3eb | 1 item |
| arxiv | yes | 0.29 | 2026-11-30 | ccbaacee567ce8d9 | 1 entry with an abs id |
| nva | yes | 0.59 | 2026-11-30 | 7e2e43c8c1389da9 | 1 hit |
| ampl | yes | 1.02 | 2026-11-30 | 66fd1335e88658ff | HiGHS LP: solved, objective 10 (expected 10) |
| runner | yes | 0.76 | 2026-11-30 | 2de9f510c6ad9cc1 | python 3.12; libegl1 installed; skia importable; OCP importable |
