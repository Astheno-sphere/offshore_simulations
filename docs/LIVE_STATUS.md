# Live status: external dependencies

Generated 2026-12-14T20:01:15Z by `python -m offsim.live.cli` (weekly workflow `live-check`).

A probe that needs a secret reports skipped. A schema hash that changes between runs means a response key or variable was renamed or removed; the live-check issue then lists the keys added and removed.

| Probe | OK | Latency (s) | Last ok (UTC) | Schema hash | Detail |
|---|---|---|---|---|---|
| overpass | yes | 43.34 | 2026-12-14 | 8ded2876fa2d0ef3 | 57 coastline ways in the Molde box |
| sodir | yes | 1.02 | 2026-12-14 | 6de58734dcef3b97 | 68 layers listed |
| nora3_wind | no | 0.74 | 2026-12-07 | 401c765f2e400e65 | HTTP 502 |
| nora3_wave | no | 0.56 | 2026-12-07 | 01782519b996f15c | HTTP 502 |
| norkyst | no | 0.55 | 2026-12-07 | 64fd84e4eba10ca2 | HTTP 502 |
| kartverket_stedsnavn | yes | 0.87 | 2026-12-14 | 9c147c26ae4f473a | 5 hits for Molde, 5 with a point |
| geonorge_dtm | yes | 0.83 | 2026-12-14 | 59c6f3fc687c4213 | capabilities answered; polygon selection False |
| geofabrik | no | 0.70 | 2026-12-07 | 0387839065771504 | URLError: <urlopen error [Errno 101] Network is unreachable> |
| entur_gtfs | yes | 0.20 | 2026-12-14 | 0387839065771504 | aggregated GTFS zip 570 MB, last-modified Mon, 14 Dec 2026 19:29:22 GMT |
| entur_vehicles | yes | 0.29 | 2026-12-14 | edb57bcaa6a1d133 | 21 vehicles in the Oslo box |
| barentswatch | yes | 0.63 | 2026-12-14 | 07bce3055a086a8c | token issued (expires_in 3600 s) |
| openalex | yes | 0.50 | 2026-12-14 | 78874bbe472402da | 1 record on the anonymous pool (OFFSIM_MAILTO not set) |
| crossref | yes | 0.66 | 2026-12-14 | e5662638190cbffc | 1 item |
| arxiv | yes | 0.23 | 2026-12-14 | d7c4b6b5adecb3f0 | 1 entry with an abs id |
| nva | yes | 0.48 | 2026-12-14 | 7e2e43c8c1389da9 | 1 hit |
| ampl | yes | 1.07 | 2026-12-14 | 66fd1335e88658ff | HiGHS LP: solved, objective 10 (expected 10) |
| runner | yes | 0.61 | 2026-12-14 | 2de9f510c6ad9cc1 | python 3.12; libegl1 installed; skia importable; OCP importable |
