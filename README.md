# Offshore Simulations

<picture><source media="(prefers-color-scheme: dark)" srcset="assets/arch-dark.svg"><img alt="Offshore Simulations architecture" src="assets/arch-light.svg"></picture>

*Interactive version: [docs/offsim-architecture.html](docs/offsim-architecture.html) · How it works: [docs/HOW-IT-WORKS.md](docs/HOW-IT-WORKS.md) · Tool catalog (154): [docs/TOOLS.md](docs/TOOLS.md)*


**Reproduce offshore logistics research on real Norwegian geography, check every number, then show it.**

[![tests](https://github.com/Astheno-sphere/offshore_simulations/actions/workflows/tests.yml/badge.svg)](https://github.com/Astheno-sphere/offshore_simulations/actions/workflows/tests.yml)
· MIT · Python 3.12+ · Node 22 · by [Arshad Akhtar Abbasia](https://www.linkedin.com/in/arshad-abbasiaa/) (MSc Sustainable Energy Logistics, Molde University College)

Operations-research papers on offshore supply vessels (PSV), ferries, helicopter crew transport, worker
routing and offshore wind installation and maintenance report results as tables. This repository turns a
paper into a running simulation on a real map (the Oslofjord, the fields west of Stavanger), checks the
simulation against physics and against the paper's own numbers, and only then renders it as a short 2.5D
video. Reproduction comes first, pictures come last.

## Quick start

```bash
pip install -r requirements.txt
python -m offsim.examples.toy_fjord --out out/toy           # synthetic fjord: solve → simulate → validate → scene
pip install playwright                                      # renderer needs Node 22, ffmpeg, Chrome
python offsim/render_deck/render.py --scene out/toy/scene.json --out out/toy/draft.mp4
```

The full test suite needs the optional stacks too (the same set CI installs):

```bash
pip install -r requirements-render.txt -r requirements-weather.txt -r requirements-engines.txt -r requirements-gis.txt -r requirements-physics.txt -r requirements-graphics.txt -r requirements-intake.txt -r requirements-cad.txt
pip install --force-reinstall --no-deps cadquery-ocp==7.9.3.1.1
python -m pytest -q tests                                   # contract, replay, exact-vs-heuristic, catalog
```

Real worlds are fetched by GitHub Actions (workflow **fetch-world**) and published as releases, then pulled:
`python -m offsim.worlds.fetch_world --pull oslofjord`. Final videos: workflow **render**.

## How it works

```
 paper ──► paper-extract ──► scenario.yaml ──► SOLVE (PyVRP · OR-Tools · Pyomo/HiGHS)
                                                   │ plan
 world (OSM coast · Sodir · Kartverket · AIS) ────►│
                                                   ▼
                                     SIMULATE in time (SimPy: sailing, queues, time windows)
                                                   │ trajectory  ◄── the one table everything shares
                                                   ▼
                                     sim-corrector: 4 gates ── fail ──► stop, report why
                                                   │ pass
                                                   ▼
                    visual-director ──► scene ──► render (deck.gl draft here, 1080p on Actions)
                                                   ▼
                                     sim-narrator ──► caption + post (numbers from the report only)
```

**The trajectory contract** ([`offsim/contract.py`](offsim/contract.py)): one row per vessel per moment:
where, when, doing what, how much on board. Solvers and simulators write it, renderers only read it.
`validate` rejects empty or malformed trajectories, missing/duplicate agents, non-finite quantities, invalid
WGS84 coordinates, time running backwards, impossible horizontal speeds, teleports, moving while loading,
overloads and sea legs that cross land when land geometry is supplied. KPI extraction also refuses invalid data.

**Evidence-safe visual motion:** [`offsim.scene.build_scene`](offsim/scene.py) revalidates the exact trajectory
and land geometry rather than trusting a stale `Report`. The optional cosmetic tracks are checked against the
validated event timestamps, states, altitudes and measured 25 m horizontal display-offset budget. The scene
records the recomputed offset, not one provided by the caller. Cosmetic motion remains distinct from physical
validation; an OK trajectory contract is not field approval, a hydrodynamic certification or a paper reproduction.
See the [validation boundary](docs/ARCHITECTURE.md#validation-to-visual-boundary) for the precise checks.

**The four corrector gates:** (1) the plan is feasible when re-checked outside the solver, (2) the
replayed simulation equals the solver's own objective, (3) the trajectory passes the contract, (4) our KPIs
match the paper's reported values within a stated tolerance. On its first run this caught a PyVRP index
change that produced a plan 35% longer than the solver's objective and an overloaded vessel, plus an
unfair baseline. Both would have looked fine on screen.

## Run it

```bash
python -m offsim run offsim/papers/demo-oslofjord-supply/scenario.yaml --out out/demo     # gates 0-4 -> report.json
python -m offsim story offsim/papers/demo-oslofjord-supply/storyboard.yaml --dry-run      # motion plan, checked, nothing rendered
python -m offsim story offsim/papers/demo-oslofjord-supply/storyboard.yaml                # Manim + deck.gl + HyperFrames -> one MP4
```

## Skills (Claude Code)

| Skill | What it does |
|---|---|
| [`offsim-foundations`](skills/offsim-foundations/SKILL.md) | Router and conventions: which skill for which request |
| [`paper-extract`](skills/paper-extract/SKILL.md) | Paper → `scenario.yaml`; every value has a page source or an explicit assumption flag |
| [`sim-corrector`](skills/sim-corrector/SKILL.md) | The four gates; refuses to pass anything unchecked |
| [`visual-director`](skills/visual-director/SKILL.md) | Motion grammar: one accent, live clock, measured KPIs, house palette, LinkedIn formats |
| [`sim-narrator`](skills/sim-narrator/SKILL.md) | Captions and posts from the corrector's report only: *reproduced*, *re-run under assumptions*, or *did not reproduce* |
| [`opt-model`](skills/opt-model/SKILL.md) | Exact LP/MIP models (Pyomo, HiGHS); certifies heuristic plans on small instances |
| [`tool-scout`](skills/tool-scout/SKILL.md) | Finds, vets and records tools in the catalog |

## What the videos look like

Agents are characters, not blocks, in three looks: CAD-style **line art** (feature edges of our models as vector
lines, rotated by heading), cartoony **sprites** (Fluent Emoji, MIT) that face their heading, or low-poly **3D
models** (PSV, ferry, platform, wind turbine, made with Blender in this repo). Motion graphics come from a
storyboard: Manim equation intro, deck.gl map with camera moves, HyperFrames + GSAP KPI card, crossfaded. Vessels follow sea lanes computed from the real coastline, so the land
check passes on real geography. First real world fetched: the Oslofjord (4,753 coastline ways).

```bash
python -m offsim.worlds.fetch_world --pull oslofjord
python -m offsim.examples.oslofjord_demo --out out/oslofjord     # synthetic timetable, real coastline
python offsim/render_deck/render.py --scene out/oslofjord/scene.json --out out/oslofjord/still.png --format square --still --at 5400
```

## Tool catalog

[`docs/TOOLS.md`](docs/TOOLS.md) lists 120+ open-source tools, datasets, MCP servers and skills across 16
layers: world data, AIS traffic, metocean (MET Norway NORA3), solvers, weather routing, simulation,
offshore wind models (NREL WOMBAT, ORBIT), emissions, rendering, video, CC0 3D assets, maritime UI design,
MCP connectors, Claude skills and benchmark papers. Each entry has its licence, whether it was tested here,
where it runs and when we need it. Search it:

```bash
python tools/catalog_build.py --find helicopter
python tools/catalog_build.py --now
```

## Status

| Part | State |
|---|---|
| Trajectory contract, SimPy replay, PyVRP adapter, exact MIP check | runs, tested (CI) |
| Four agent skills + router + tool scout | written |
| Worlds | Oslofjord fetched and used; North Sea off Stavanger configured |
| Sea lanes from the coastline | runs, tested (real Oslofjord demo passes the land check) |
| Renderer (deck.gl, headless) | sprites, glTF models, trails, overlays tested; style v0 |
| Gated runner `offsim run` with provenance | runs, tested |
| Motion: storyboard → Manim / deck.gl / HyperFrames → ffmpeg | built; dry-run checked in tests; renders on demand |
| Line-art agents and sites | runs, tested (renderer `--check` in CI) |
| Paper reproductions | Nafstad 2021: partial reproduction, 3 of 4 pass criteria met ([report](offsim/papers/nafstad2021/reproduction_report.md)); Gribkovskaia and Slettemark 2025, helicopter crew transport: in progress ([roadmap](docs/ROADMAP.md)) |

## Repository map

| Path | Contents |
|---|---|
| `offsim/` | the package: `contract`, `sim/replay`, `solve/pyvrp_adapter`, `scene`, `worlds/`, `render_deck/`, `papers/`, `examples/` |
| `skills/` | Claude Code skills (also a plugin: `.claude-plugin/plugin.json`) |
| `catalog/tools.yaml` | tool catalog source; `docs/TOOLS.md` is generated |
| `offsim/motion/` | storyboard engine, HyperFrames card templates |
| `offsim/cinema/`, `offsim/weather/`, `offsim/worlds/depth.py` | defined interfaces + rules for camera, vessel motion, look, weather, terrain |
| `docs/` | [ops map](docs/OPS_MAP.md), [visual spec](docs/VISUAL_SPEC.md), [framework](docs/FRAMEWORK.md), [audit](docs/AUDIT.md), [test log](docs/TESTLOG.md), [roadmap](docs/ROADMAP.md), [tools](docs/TOOLS.md) |
| `.github/workflows/` | tests, fetch-world, render |

## Data credits

© OpenStreetMap contributors (ODbL) · Source: Norwegian Offshore Directorate (NLOD) · Kartverket ·
Kystverket (NLOD) · MET Norway. Data is fetched at use and never committed.

## Cite, licence, how it is built

Code is MIT ([`LICENSE`](LICENSE)); third-party terms are in [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).
To cite, use GitHub's "Cite this repository" button, which reads [`CITATION.cff`](CITATION.cff)
(author ORCID [0000-0001-9461-9442](https://orcid.org/0000-0001-9461-9442)).

Built by Arshad Akhtar Abbasia with Claude Code as the build engine. The maintainer sets the gates, decides
what counts as a reproduction and rejects results that fail them; the skills in `skills/` are how that work is done.

Sister repository: [computational_Logistics](https://github.com/Astheno-sphere/computational_Logistics)
(transport planning under deep uncertainty; source of the house style, `opt-model` and the coastline code).

**Keywords:** offshore logistics, platform supply vessel, PSV routing, offshore helicopter routing, crew
change, ferry scheduling, offshore wind installation, operations and maintenance, vehicle routing problem,
maritime simulation, discrete-event simulation, AIS, Norway, Norwegian continental shelf, Oslofjord, Stavanger,
reproducible operations research, logistics visualisation.

## Tools — build with these

The flow, layer by layer. Full catalog with subtools, licences and status:
[docs/TOOLS.md](docs/TOOLS.md) (154 tools · 28 tested · 13 wired · 8 installed).

**L0 Data** →
![OSM](https://img.shields.io/badge/OpenStreetMap-coastline-7EBC6F?logo=openstreetmap&logoColor=white)
![NVDB](https://img.shields.io/badge/NVDB-vegvesen-FF6B00?style=flat)
![NORA3](https://img.shields.io/badge/NORA3-hindcast-005EB8?style=flat)
![AIS](https://img.shields.io/badge/AIS-BarentsWatch-0077B6?style=flat)
![Sodir](https://img.shields.io/badge/Sodir-installations-333333?style=flat)
![Entur](https://img.shields.io/badge/Entur-transit-EC700C?style=flat)

**L1 Solve** →
![HiGHS](https://img.shields.io/badge/HiGHS-LP%2FMILP-1565C0?style=flat)
![OR-Tools](https://img.shields.io/badge/OR--Tools-routing-4285F4?logo=google&logoColor=white)
![AMPL](https://img.shields.io/badge/AMPL-Gurobi-6B1E2E?style=flat)
![SciPy](https://img.shields.io/badge/SciPy-optimise-8CAAE6?logo=scipy&logoColor=white)

**L2–L3 Simulate + Ensemble** →
![Python](https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-arrays-013243?logo=numpy&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-data-150458?logo=pandas&logoColor=white)
![GeoPandas](https://img.shields.io/badge/GeoPandas-geo-139C5A?style=flat)
![xarray](https://img.shields.io/badge/xarray-weather-4C9AFF?style=flat)

**L4 Validate** → gates 0–4 · `report.json` only · fitted ≠ held-out

**L5 Present** →
![Node](https://img.shields.io/badge/Node-22-339933?logo=nodedotjs&logoColor=white)
![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-fetch%2FCI-2088FF?logo=githubactions&logoColor=white)
![pytest](https://img.shields.io/badge/pytest-suite-0A9EDC?logo=pytest&logoColor=white)
![Archify](https://img.shields.io/badge/Archify-diagrams-C9A227?style=flat)

## How it works / how to use it

Full explanation, step by step: [docs/HOW-IT-WORKS.md](docs/HOW-IT-WORKS.md).
Short version: paper in → real Norwegian map → solve → simulate across
weather years → gates 0–4 refuse anything unproven → film rendered from
`report.json` only, ending in a public question.

Discoverability keywords: offshore logistics, operations research, PSV,
helicopter transport, robust optimisation, simulation, Norwegian geography,
NORA3, AIS, NVDB, reproducible research, gated rendering.
