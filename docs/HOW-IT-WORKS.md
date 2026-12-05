# How it works

## What this is, in plain words

Operations-research papers report results as tables. This repo turns a paper
into a running simulation on a real Norwegian map, checks it against physics
and against the paper's own numbers, and only then renders it as a short film.
Nothing reaches the screen unless it passed the gates.

Keywords: offshore logistics, operations research, PSV, helicopter transport,
robust optimisation, simulation, Norwegian geography, NORA3, AIS, NVDB,
reproducible research, gated rendering.

## The loop, step by step

1. **L6 Research.** A paper goes in; its claims, tables and gaps are named.
   The reproduction target is the paper's own table, frozen before any fit.
2. **L0 Data.** GitHub Actions fetches real data: OSM coastlines and roads,
   NVDB, NORA3 hindcast weather, BarentsWatch AIS, Sodir installations,
   Entur, spot prices. Live → cache → synthetic, always labelled.
3. **Worlds v2.** Data lands in a canonical tree (`worlds/<slug>`):
   GeoParquet entities and series, measure in EPSG:25832/25833, display 4326.
4. **L1 Solve.** LP/MILP on HiGHS, routing on OR-Tools, AMPL/Gurobi on the
   laptop for the tactical models. Plans are made on forecasts, paid on truth.
5. **L2 Simulate.** Event simulation with operability limits (wave height,
   wind) from sourced helideck/vessel limits.
6. **L3 Ensemble.** The same plan replayed across many weather years with
   common random numbers, so options face identical futures.
7. **L4 Validate.** Gates 0–4: schema, baseline reproduction, feasibility,
   closed-loop honesty, provenance. `report.json` is the only number source;
   a failed gate means the number does not exist. Fitted results are never
   quoted as held-out proof.
8. **L5 Present.** A 2.5D film rendered from real geometry — no colour
   legend, denotation by naming — ending in a public question that feeds
   the next paper.

## How to use it

```bash
git clone https://github.com/Astheno-sphere/offshore_simulations && cd offshore_simulations
python -m offsim run            # gated runner
python -m offsim story          # storyboard-driven film flow
pytest                          # suite; CI is the shared executor
```

Full tool catalog (154 tools, with subtools, licences, status):
[docs/TOOLS.md](TOOLS.md). Architecture diagram: `docs/offsim-architecture.html`
(interactive, offline) with source `docs/architecture-candidate.json`.

## Honest state

Winters 1 of 24 in the headline stress test; Ghia 1982 not yet passing;
AMPL never called live from CI (licence lives on the laptop). Numbers in
films are frozen from validated reports only.
