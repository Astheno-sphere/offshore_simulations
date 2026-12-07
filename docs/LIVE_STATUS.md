# Live status: external dependencies

Generated 2026-12-07T14:14:03Z by `python -m offsim.live.cli` (weekly workflow `live-check`).

A probe that needs a secret reports skipped. A schema hash that changes between runs means a response key or variable was renamed or removed; the live-check issue then lists the keys added and removed.

| Probe | OK | Latency (s) | Last ok (UTC) | Schema hash | Detail |
|---|---|---|---|---|---|
| overpass | yes | 56.38 | 2026-12-07 | 8ded2876fa2d0ef3 | 57 coastline ways in the Molde box |
| sodir | yes | 0.91 | 2026-12-07 | 6de58734dcef3b97 | 68 layers listed |
| nora3_wind | yes | 0.98 | 2026-12-07 | 401c765f2e400e65 | 10 variables, all 2 expected present |
| nora3_wave | yes | 0.79 | 2026-12-07 | 01782519b996f15c | 25 variables, all 3 expected present |
| norkyst | yes | 0.59 | 2026-12-07 | 64fd84e4eba10ca2 | 17 variables, all 2 expected present |
| kartverket_stedsnavn | yes | 0.67 | 2026-12-07 | 9c147c26ae4f473a | 5 hits for Molde, 5 with a point |
| geonorge_dtm | yes | 0.62 | 2026-12-07 | 59c6f3fc687c4213 | capabilities answered; polygon selection False |
| geofabrik | yes | 1.53 | 2026-12-07 | 0387839065771504 | norway-latest.osm.pbf 1380 MB, last-modified Mon, 07 Dec 2026 00:28:13 GMT |
| entur_gtfs | yes | 0.24 | 2026-12-07 | 0387839065771504 | aggregated GTFS zip 571 MB, last-modified Mon, 07 Dec 2026 12:51:41 GMT |
| entur_vehicles | yes | 0.25 | 2026-12-07 | edb57bcaa6a1d133 | 36 vehicles in the Oslo box |
| barentswatch | yes | 0.79 | 2026-12-07 | 07bce3055a086a8c | token issued (expires_in 3600 s) |
| openalex | yes | 0.34 | 2026-12-07 | 7f323fb0da20b484 | 1 record on the anonymous pool (OFFSIM_MAILTO not set) |
| crossref | yes | 13.22 | 2026-12-07 | afbe6194f712a3eb | 1 item |
| arxiv | yes | 0.33 | 2026-12-07 | 7a0b8841810ce4db | 1 entry with an abs id |
| nva | yes | 0.64 | 2026-12-07 | 7e2e43c8c1389da9 | 1 hit |
| ampl | yes | 1.29 | 2026-12-07 | 66fd1335e88658ff | HiGHS LP: solved, objective 10 (expected 10) |
| runner | yes | 0.82 | 2026-12-07 | 2de9f510c6ad9cc1 | python 3.12; libegl1 installed; skia importable; OCP importable |
