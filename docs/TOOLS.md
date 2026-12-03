# Tool catalog

Generated from [`catalog/tools.yaml`](../catalog/tools.yaml) by `tools/catalog_build.py`; edit the YAML, not this file.
178 tools · 41 tested · 15 wired · 12 installed · 55 candidate · 5 manual · 50 watch.

**status** tested = ran here, evidence recorded · wired = called by repo code, not yet run on real data · installed = in a manifest · candidate = fits a planned step · manual = order/download by hand · watch = not on the plan yet.  
**runs** here = Claude workspace · actions = GitHub runner (open internet) · laptop · browser.  
**licence** `check` = not verified: read it before copying anything. GPL code runs as a separate process, never imported.

## Pulled vs listed (layer × status)

| Layer | tested | wired | installed | candidate | manual | watch | total |
|---|---|---|---|---|---|---|---|
| world | 6 | 3 | 3 | 6 | 4 | 8 | 30 |
| traffic | 2 | 4 | 3 | 0 | 1 | 2 | 12 |
| metocean | 0 | 2 | 1 | 5 | 0 | 5 | 13 |
| solver | 4 | 1 | 0 | 1 | 0 | 4 | 10 |
| weather-routing | 0 | 0 | 0 | 1 | 0 | 3 | 4 |
| simulation | 3 | 0 | 2 | 4 | 0 | 2 | 11 |
| offshore-energy | 2 | 0 | 0 | 0 | 0 | 1 | 3 |
| emissions | 0 | 0 | 0 | 1 | 0 | 1 | 2 |
| render | 12 | 0 | 2 | 11 | 0 | 11 | 36 |
| video | 3 | 0 | 0 | 0 | 0 | 0 | 3 |
| motion | 2 | 0 | 0 | 5 | 0 | 4 | 11 |
| assets | 3 | 0 | 0 | 9 | 0 | 4 | 16 |
| design | 2 | 0 | 0 | 1 | 0 | 0 | 3 |
| mcp | 0 | 1 | 0 | 3 | 0 | 2 | 6 |
| skills | 1 | 0 | 0 | 4 | 0 | 1 | 6 |
| benchmarks | 1 | 4 | 1 | 4 | 0 | 2 | 12 |

Pulled = tested + wired + installed (evidence paths checked by tests/test_repo.py). Everything else is listed only.

## Needed for the first paper (priority: now)

| Tool | Layer | Status | Runs | Role |
|---|---|---|---|---|
| [Kartverket place names API (stedsnavn)](https://ws.geonorge.no/stedsnavn/v1/) | world | wired | actions | Any Norwegian place name -> centre + bbox for a world (fetch-world --place); unverified live. |
| [NetworkX](https://github.com/networkx/networkx) | world | tested | here | Road graph (oneway, maxspeed, Dijkstra) for land logistics; engine road. |
| [Geofabrik Norway OSM extract](https://download.geofabrik.de/europe/norway.html) | world | wired | actions | Full OSM for quays, ferry routes, roads, buildings, helipads (fetch-world --osm). |
| [pyrosm](https://github.com/HTenkanen/pyrosm) | world | tested | actions | Reads .osm.pbf into GeoDataFrames; post-processing tested, live pbf read pending first Actions run. |
| [OpenStreetMap coastline via Overpass](https://overpass-api.de) | world | tested | actions | Land polygons for every world (offsim/worlds/fetch_world.py + coast.py). |
| [Norwegian Offshore Directorate FactMaps (WGS84 FeatureServer)](https://factmaps.sodir.no/api/rest/services/Factmaps/FactMapsWGS84/FeatureServer) | world | wired | actions | Installations, fields, pipelines, wells on the Norwegian shelf; synced daily. Credit 'Norwegian Offshore Directorate'. |
| [Entur national aggregated GTFS](https://developer.entur.org/stops-and-timetable-data) | traffic | wired | actions | Every bus, ferry, train and tram timetable in Norway; clipped per world, replayed as contract agents (engine gtfs). Credit: Source: Entur. |
| [Kystverket Historic AIS (HAIS)](https://hais.kystverket.no/) | traffic | manual | browser | Order PSV/ferry tracks by area, time, ship type; GeoParquet link. Validates speeds, port times, route shapes. |
| [Hoydedata DOM1 + DTM1 (building heights as DOM minus DTM)](https://hoydedata.no/) | world | manual | browser | Order DOM1 and DTM1 GeoTIFF for a bbox by hand from hoydedata.no (no Geonorge order API is listed for DOM1; unverified from the workspace, see docs/AUDIT.md Audit 12), put them in git-ignored dom_raw/ and dem_raw/, then offsim.worlds.osm.apply_dom_heights measures p90(DOM - DTM) per footprint with coverage and absences named. Runbook: docs/DOM_ORDER_RUNBOOK.md. Read-only probe: fetch_world --probe-hoydedata. |
| [MovingPandas](https://github.com/movingpandas/movingpandas) | traffic | tested | here | Trajectory cleaning, stop detection, speed profiles; compares AIS with our contract rows. |
| [PyVRP](https://github.com/PyVRP/PyVRP) | solver | tested | here | State-of-the-art HGS for CVRP/VRPTW/PDP/multi-depot/multi-trip. Wrapped in offsim/solve/pyvrp_adapter.py. |
| [opt-model (Pyomo + HiGHS)](https://github.com/Astheno-sphere/computational_Logistics/tree/main/skills/opt-model) | solver | tested | here | Exact MIPs from papers; certifies heuristic plans on small instances (test_opt_model.py). |
| [whelp (WFPPP weekly-helicopter solver](https://github.com/Astheno-sphere/offshore_simulations/tree/main/offsim/solve/whelp.py) | solver | tested | here | Weekly helicopter program (WFPPP) from Gribkovskaia & Slettemark 2025: flight generation + two-stage decomposition (Stage 1 levelling, Stage 2 start times, Pyomo + HiGHS); solver 'whelp'. |
| [Google OR-Tools](https://github.com/google/or-tools) | solver | tested | here | Solver 'ortools' (routing library, pip wheel 9.15, runs offline): CVRP, VRPTW and PDP (Problem.pairs: AddPickupAndDelivery, same vehicle, pickup strictly before delivery, load in [0, cap]). Second independent routing solver: matches PyVRP and the exact Pyomo optimum on the demo CVRP and on the VRPTW test (tests/test_ortools.py). Runs in a subprocess because ortools and highspy clash on HiGHS symbols in one interpreter. CP-SAT scheduling (helicopter synchronisation) is not wrapped yet. |
| [OpenCLSim (TU Delft](https://github.com/TUDelft-CITG/OpenCLSim) | simulation | tested | here | Vessel logistics under weather windows; engine 'openclsim', cross-checked against the SimPy replay. |
| [air (weather-gated helicopter engine](https://github.com/Astheno-sphere/offshore_simulations/tree/main/offsim/engines/air_engine.py) | simulation | tested | here | Weather-gated helicopter engine: cancels flights past the wind limit, rebooks into remaining weekly slack, reports unmet; engine 'air'. Monday storm on the solved Florø program: 2 cancelled, 1 rebooked, 1 unmet. |
| [SimPy](https://gitlab.com/team-simpy/simpy) | simulation | tested | here | Discrete-event core of offsim/sim/replay.py: berths, helidecks, time windows. |
| [WOMBAT (NREL)](https://github.com/NLRWindSystems/WOMBAT) | offshore-energy | tested | here | SimPy O&M simulation of offshore wind farms (CTVs, failures, weather); validated vs Dinwoodie and IEA Task 26. Ready source of O&M vessel scenarios. |
| [ORBIT (NREL)](https://github.com/WISDEM/ORBIT) | offshore-energy | tested | here | SimPy installation logistics of offshore wind (WTIV, feeders, port cranes, weather delays) — sustainable-energy logistics videos. |
| [Inter 4.1 (static TTFs)](https://github.com/rsms/inter) | assets | tested | here | One open geometric sans (Regular, Medium, SemiBold, Bold) for headlines, decks and kickers (rule 17); look.FONTS / font_path; drawn by Canvas.text. |
| [deck.gl (TripsLayer, IconLayer, ScenegraphLayer)](https://github.com/visgl/deck.gl) | render | tested | here | 2.5D animated trails, sprite billboards that flip with heading, glTF models oriented by course; headless Chrome + SwiftShader works here (offsim/render_deck). |
| [CadQuery](https://github.com/CadQuery/cadquery) | render | tested | here | CAD kernel for offsim/assets/cad: exact solids (PSV, S-92, bus, train, person, tree, building) + OpenCASCADE HLR linework for the films. |
| [CAD sprite sheet (Nordlys N1 builders)](https://github.com/Astheno-sphere/offshore_simulations) | render | tested | here | Orthographic sprite sheet (S-92, FRAM 701 bus) and the gale film's CAD PSV profile, drawn from the same solids through OpenCASCADE HLR and skia. Registered as psv_v10, s92_sprite, bus_sprite (all-assumed dims, distinct from the sourced psv/s92/bus). Regenerate: python tools/cad_sprites.py. |
| [cadquery-ocp (OpenCASCADE bindings)](https://github.com/CadQuery/OCP) | render | tested | here | Python bindings to the OpenCASCADE kernel: the HLRBRep_Algo hidden-line projection in offsim/assets/cad/drawing.py. |
| [FFmpeg](https://ffmpeg.org) | video | tested | here | Frames to H.264 (veryfast preset). |
| [Microsoft Fluent Emoji (3D style)](https://github.com/microsoft/fluentui-emoji) | assets | tested | here | Cartoony 3D-look PNG sprites for agents (ship, ferry, helicopter, boats, worker, trucks...). 18 vendored in offsim/assets/sprites with licence; raw.githubusercontent is reachable here for more. |
| [offsim low-poly glTF models (ours)](https://github.com/Astheno-sphere/offshore_simulations/tree/main/offsim/assets/models) | assets | tested | here | PSV, ferry, platform with helideck and flare, wind turbine; generated by make_models.py with bpy here; rendered by ScenegraphLayer. |
| [HyperFrames (HeyGen)](https://github.com/heygen-com/hyperframes) | motion | tested | here | HTML + GSAP compositions -> deterministic MP4; agent skills; lint/check gate. Our KPI cards (offsim/motion). Here: needs HYPERFRAMES_BROWSER_PATH=/usr/bin/google-chrome and GSAP served locally (CDN blocked). |
| [GSAP (GreenSock)](https://github.com/greensock/GSAP) | motion | tested | here | Timelines, easing, count-ups, MotionPath, SplitText (all plugins now free). Used inside HyperFrames cards; vendored from npm, never from CDN. |
| [trimesh](https://github.com/mikedh/trimesh) | render | tested | here | Feature-edge extraction from our glTF models -> CAD-style plan/side line art (offsim/assets/lineart.py). |
| [NORA3 wind + wave hindcast (MET Norway)](https://data.met.no/dataset/ddb4c5d1-70b5-4d09-98a8-fadbf5e2d2ba) | metocean | candidate | actions | 3 km hourly wind; wave hindcast (Hs, Tp, dir) via thredds.met.no nora3_subsets; OPeNDAP, no login. Primary weather source (offsim/weather/fetch.py). Variable names and wave grid: check. |
| [NorKyst v3 800 m ocean forecast archive](https://data.met.no/dataset/1250dfdf-975c-4c5e-85d4-745506402f06) | metocean | candidate | actions | Hourly u/v currents, 15 depth levels, from 2024-01-01; curvilinear grid (regrid); ~160 m nest covers Oslofjord. |
| [xarray + netCDF4 (+ zarr)](https://pypi.org/project/xarray/) | metocean | installed | actions | OPeNDAP open, bbox/time .sel, regrid, write scaled NetCDF: the subsetting core of weather/fetch.py. |
| [Seeded offline particle trails (ours, via deck.gl TripsLayer)](https://github.com/Astheno-sphere/offshore_simulations/blob/main/offsim/weather/visual.py) | render | tested | here | Chosen wind/current visual: RK4 streamlines pre-integrated in Python, fixed respawn schedule, drawn at currentTime=t; frame-exact by construction. |
| [Kartverket DTM 10 m terrain model](https://nedlasting.geonorge.no/api/capabilities/) | world | candidate | actions | 10 m land DEM via Geonorge download API (EUREF89/UTM, NN2000): fjord and port tiers (offsim/worlds/depth.py). |
| [Kartverket seabed terrain models 5/25/50 m (WCS)](https://wms.geonorge.no/skwms1/wms.dtm2?request=getcapabilities&service=wcs) | world | candidate | actions | Coastal/offshore bathymetry grid (chart datum); generalised inside 12 nm; illustrative, not for navigation. |
| [EMODnet Bathymetry DTM (1/16 arc-min)](https://emodnet.ec.europa.eu/en/bathymetry) | world | candidate | actions | ~115 m North Sea bathymetry tiles (LAT, MSL variant): the shelf tier off Stavanger. |
| [scikit-image (find_contours)](https://github.com/scikit-image/scikit-image) | world | tested | here | Isobath extraction on smoothed DEMs where the GDAL CLI is absent (depth.py isobaths). |
| [GDAL gdaldem / gdal_contour](https://gdal.org/programs/gdaldem.html) | world | candidate | here | Multidirectional hillshade, colour relief, isobath extraction (depth.py hillshade_texture, isobaths). |
| [pydelatin (Delatin TIN mesher)](https://pypi.org/project/pydelatin) | world | tested | here | Adaptive terrain mesh from numpy DEM with max_error in metres (depth.py terrain_mesh). |
| [deck.gl TerrainLayer / SimpleMeshLayer / BitmapLayer](https://deck.gl/docs/api-reference/geo-layers/terrain-layer) | render | candidate | here | Draw the mesh and baked hillshade; disable the default CDN worker (loadOptions) for offline renders. |
| [deck.gl FlyToInterpolator (interpolateProps)](https://deck.gl/docs/api-reference/core/fly-to-interpolator) | render | candidate | here | Van Wijk–Nuij zoom-pan for long moves, called at normalised u (no duration/timers) from cinema/camera.py camera_fly. |
| [deck.gl PostProcessEffect + LightingEffect](https://github.com/visgl/deck.gl/blob/master/docs/api-reference/core/post-process-effect.md) | render | candidate | here | Sun lighting and screen passes; effects disable MSAA, so set antialiasing on line layers. |
| [@luma.gl/effects shader passes](https://www.npmjs.com/package/@luma.gl/effects) | render | candidate | here | vignette, tiltShift, noise, hueSaturation, brightnessContrast (no bloom, no LUT: do those in ffmpeg). |
| [computational_Logistics skills](https://github.com/Astheno-sphere/computational_Logistics/tree/main/skills) | skills | tested | here | Sister repo: visual-narrative house style, vrp-solve cross-check pattern, knowledge-bank catalog of 1,800+ skills. |
| [pdfplumber](https://github.com/jsvine/pdfplumber) | benchmarks | tested | here | Paper PDF -> page text + ruled tables -> page-referenced evidence for paper-extract (offsim paper). |
| [OpenAlex works API](https://api.openalex.org) | benchmarks | wired | actions | Paper feed (L6): search, author filters, abstracts; not yet run live. |
| [Crossref REST API](https://api.crossref.org) | benchmarks | wired | actions | DOI metadata for the feed; not yet run live. |
| [iart motion-design-skills](https://github.com/iart-ai/motion-design-skills) | render | candidate | here | Easing-curve library with exact cubic-beziers, shot composition (thirds, layers, safe areas per aspect), camera language. Read at b85e50c, rules absorbed into docs/VISUAL_DEFINITIONS.md; not vendored. |
| [iart data-animation-skills](https://github.com/iart-ai/data-animation-skills) | render | candidate | here | Chart and data animation rules (counters, bar-race, labelling, verify stills before encode). Read at 6570c0c, rules absorbed into docs/VISUAL_DEFINITIONS.md; not vendored. |
| [iart explainer-video-skills](https://github.com/iart-ai/explainer-video-skills) | render | candidate | here | Explainer structure, voice timing (about 2.3 words a second), whiteboard and isometric draw-on recipes (recipes unread). Read at 3c13a1b, rules absorbed into docs/VISUAL_DEFINITIONS.md; not vendored. |
| [Scenario video colour grade](https://github.com/scenario-labs/skills) | render | tested | here | Deterministic grade: numpy writes 33^3 .cube LUTs (21 looks), ffmpeg lut3d applies them. Vendored untouched. Tested here on the Irina baseline frame; finding in docs/VISUAL_DEFINITIONS.md section 11. |
| [claude-animation-skills (3 skills)](https://github.com/artemnovitckii/claude-animation-skills) | render | candidate | here | HyperFrames templates for a line graph, a 3D map route and an exploded view; vendored untouched under third_party/claude-animation-skills, not yet run. Review build.py before running. |
| [video-shotcraft (rules only)](https://github.com/Vincentwei1021/video-shotcraft) | render | candidate | here | Camera, pacing and text-floor rules (124 shot cards). Paraphrased in docs/VISUAL_DEFINITIONS.md; nothing vendored. |
| [openmotion (method only)](https://github.com/nexu-io/openmotion) | render | watch | here | Reference video to shot list method (measure, name, rebuild). 215 MB app, v0.1, needs API keys; we keep our own tools/reference_study.py and read its method only. |
| [raea (lint list only)](https://github.com/shinyobjectz/raea) | render | watch | here | Source-available, not open source: cannot be vendored. Only its check list (clipped text, contrast, unsafe areas, freezes, loudness) is a pointer. |
| [claude-eyes (moritzkremb): local video indexing and editing DNA](https://github.com/moritzkremb/claude-eyes) | render | tested | here | Index a clip, contact sheets, shot detection, OCR, palette, measured editing DNA, crops, ours-vs-reference compare. Installed from pinned commit a540961, not vendored. Tested here on our psv_section clip. Reference videos are studied, never committed. |
| [coloraide (OKLCh colour space)](https://facelessuser.github.io/coloraide/) | design | tested | here | Palette relations as numbers: the ground_accent gate rule measures accent-vs-ground OKLCh lightness separation, accent chroma and ground neutrality, so "muted base, emissive data" is checked, not asserted. |
| [GDAL OSM driver via pyogrio](https://gdal.org/drivers/vector/osm.html) | world | installed | here | Read .osm/.osm.pbf directly with a bbox spatial filter, so a regional extract is clipped to a plot on read instead of converted whole. Removes the need for osmium-tool in the workspace. Read-only. |
| [Noto Sans Mono (tabular figures)](https://fonts.google.com/noto/specimen/Noto+Sans+Mono) | design | tested | here | Every digit 0.6 em, so a ticking counter holds its position. Inter's digits span 90-141 px for a three-digit value at 70 px, which moved the counter sideways as it ticked. |

## world

_Geography the scenario runs in (land, depth, lanes, installations)_

| Tool | Licence | Status | Runs | Priority | Role |
|---|---|---|---|---|---|
| [EMODnet Bathymetry DTM (1/16 arc-min)](https://emodnet.ec.europa.eu/en/bathymetry) | free, terms of use (check) | candidate | actions | now | ~115 m North Sea bathymetry tiles (LAT, MSL variant): the shelf tier off Stavanger. |
| [GDAL gdaldem / gdal_contour](https://gdal.org/programs/gdaldem.html) | MIT | candidate | here | now | Multidirectional hillshade, colour relief, isobath extraction (depth.py hillshade_texture, isobaths). |
| [GDAL OSM driver via pyogrio](https://gdal.org/drivers/vector/osm.html) | MIT | installed | here | now | Read .osm/.osm.pbf directly with a bbox spatial filter, so a regional extract is clipped to a plot on read instead of converted whole. Removes the need for osmium-tool in the workspace. Read-only. Evidence: `docs/TESTLOG.md` `requirements-gis.txt` |
| [Geofabrik Norway OSM extract](https://download.geofabrik.de/europe/norway.html) | ODbL-1.0 | wired | actions | now | Full OSM for quays, ferry routes, roads, buildings, helipads (fetch-world --osm). Evidence: `offsim/worlds/fetch_world.py` `offsim/worlds/osm.py` `.github/workflows/fetch-world.yml` |
| [Hoydedata DOM1 + DTM1 (building heights as DOM minus DTM)](https://hoydedata.no/) | CC BY 4.0 | manual | browser | now | Order DOM1 and DTM1 GeoTIFF for a bbox by hand from hoydedata.no (no Geonorge order API is listed for DOM1; unverified from the workspace, see docs/AUDIT.md Audit 12), put them in git-ignored dom_raw/ and dem_raw/, then offsim.worlds.osm.apply_dom_heights measures p90(DOM - DTM) per footprint with coverage and absences named. Runbook: docs/DOM_ORDER_RUNBOOK.md. Read-only probe: fetch_world --probe-hoydedata. Evidence: `offsim/worlds/fetch_world.py` `offsim/worlds/osm.py` `tests/test_dom_heights.py` `docs/DOM_ORDER_RUNBOOK.md` |
| [Kartverket DTM 10 m terrain model](https://nedlasting.geonorge.no/api/capabilities/) | CC-BY-4.0 | candidate | actions | now | 10 m land DEM via Geonorge download API (EUREF89/UTM, NN2000): fjord and port tiers (offsim/worlds/depth.py). |
| [Kartverket place names API (stedsnavn)](https://ws.geonorge.no/stedsnavn/v1/) | CC-BY-4.0 | wired | actions | now | Any Norwegian place name -> centre + bbox for a world (fetch-world --place); unverified live. Evidence: `offsim/worlds/place.py` `tests/test_place.py` `.github/workflows/fetch-world.yml` |
| [Kartverket seabed terrain models 5/25/50 m (WCS)](https://wms.geonorge.no/skwms1/wms.dtm2?request=getcapabilities&service=wcs) | open per Geonorge record (check) | candidate | actions | now | Coastal/offshore bathymetry grid (chart datum); generalised inside 12 nm; illustrative, not for navigation. |
| [NetworkX](https://github.com/networkx/networkx) | BSD-3-Clause | tested | here | now | Road graph (oneway, maxspeed, Dijkstra) for land logistics; engine road. Evidence: `offsim/worlds/roads.py` `tests/test_road.py` |
| [Norwegian Offshore Directorate FactMaps (WGS84 FeatureServer)](https://factmaps.sodir.no/api/rest/services/Factmaps/FactMapsWGS84/FeatureServer) | NLOD-2.0 | wired | actions | now | Installations, fields, pipelines, wells on the Norwegian shelf; synced daily. Credit 'Norwegian Offshore Directorate'. Evidence: `offsim/worlds/fetch_world.py` `offsim/worlds/north-sea-stavanger.yaml` |
| [OpenStreetMap coastline via Overpass](https://overpass-api.de) | ODbL-1.0 | tested | actions | now | Land polygons for every world (offsim/worlds/fetch_world.py + coast.py). Evidence: `offsim/worlds/fetch_world.py` `docs/TESTLOG.md` |
| [pydelatin (Delatin TIN mesher)](https://pypi.org/project/pydelatin) | MIT | tested | here | now | Adaptive terrain mesh from numpy DEM with max_error in metres (depth.py terrain_mesh). Evidence: `offsim/worlds/depth.py` `tests/test_depth.py` `requirements-render.txt` |
| [pyrosm](https://github.com/HTenkanen/pyrosm) | MIT | tested | actions | now | Reads .osm.pbf into GeoDataFrames; post-processing tested, live pbf read pending first Actions run. Evidence: `offsim/worlds/osm.py` `tests/test_osm.py` |
| [scikit-image (find_contours)](https://github.com/scikit-image/scikit-image) | BSD-3-Clause | tested | here | now | Isobath extraction on smoothed DEMs where the GDAL CLI is absent (depth.py isobaths). Evidence: `offsim/worlds/depth.py` `tests/test_depth.py` `requirements-render.txt` |
| [Kartverket Sjøkart Dybdedata (WFS)](https://wfs.geonorge.no/skwms1/wfs.dybdedata?service=WFS&request=GetCapabilities) | CC-BY-4.0 | watch | actions | next | Vector depth contours and soundings (sjøkartnull) as ready CAD-style isobaths; maintenance status: check. |
| [Kartverket Sjøkart – Dybdedata](https://data.norge.no/en/datasets/48cc18ef-1317-3ddd-9ca4-a06d8ffa0196) | open (Kartverket terms) | manual | laptop | next | Depth areas and contours; not approved for navigation. Lanes and seabed relief. |
| [Kystverket reference routes for navigation](https://data.norge.no/en/datasets/00014e4a-0be4-3fac-868c-ede03b09ce5c/reference-routes-for-navigation) | NLOD-2.0 | manual | actions | next | Fairway graph so vessels follow lanes, not straight lines. |
| [OSMnx](https://github.com/gboeing/osmnx) | MIT | installed | here | next | Declared; roads use plain networkx from OSM GeoJSON (offsim/worlds/roads.py) because osmnx adds nothing offline. Keep for street-network stats. Evidence: `requirements-gis.txt` |
| [PMTiles + CLI](https://github.com/protomaps/PMTiles) | BSD-3-Clause | candidate | actions | next | Single-file tiles; `pmtiles extract --bbox` makes a few-MB offline basemap of a world. |
| [Protomaps daily basemap builds](https://maps.protomaps.com/builds/) | ODbL (OSM data) | candidate | actions | next | Roads, buildings, ports, labels as vector tiles for port close-ups. |
| [xarray-spatial](https://github.com/makepath/xarray-spatial) | MIT | installed | here | next | Hillshade, slope, viewshed for landscape panels (Abhinav-style terrain). Evidence: `requirements-graphics.txt` |
| [Copernicus DEM GLO-30](https://registry.opendata.aws/copernicus-dem/) | Copernicus free and open (attribution) | watch | actions | later | 30 m surface model (includes buildings/trees); gap filler only. |
| [GEBCO gridded bathymetry](https://www.gebco.net/data-products/gridded-bathymetry-data) | public domain w/ attribution (check) | watch | actions | later | 15 arc-sec global gap filler only. |
| [Kartverket DTM WCS (hoyde-dtm_somlos)](https://wcs.geonorge.no/skwms1/wcs.hoyde-dtm_somlos) | Norge digitalt (restrictive, check) | watch | actions | later | Best-available lidar DTM by bbox for port close-ups; derived renders only. |
| [NGU bathymetry Oslofjorden 1 m grid](https://www.geonorge.no/geonetworktest/srv/api/records/80321d12-119e-4d0c-886b-4b087843b688) | check | manual | laptop | later | High-resolution seabed for inner Oslofjord hero shots. |
| [OpenStreetMap-Ship-Routing](https://github.com/sibmr/OpenStreetMap-Ship-Routing) | check | watch | here | later | Ocean routing graph built from OSM; reference for our own lane graph. |
| [Overture Maps (buildings/base)](https://docs.overturemaps.org/) | ODbL for buildings/base (check) | watch | actions | later | Building footprints with heights; OSM likely enough for harbours. |
| [Planetiler](https://github.com/onthegomap/planetiler) | Apache-2.0 (output ODbL) | watch | actions | later | Build own tiles from a Geofabrik Norway extract if Protomaps lacks a feature. |
| [rio-rgbify](https://github.com/mapbox/rio-rgbify) | check | watch | here | later | Terrain-RGB encoding for TerrainLayer; a few lines of numpy do the same. |
| [searoute-py](https://github.com/genthalili/searoute-py) | Apache-2.0 | tested | here | later | Shortest global sea route for long-haul legs, behind the (legs, dist_m, time_s) contract. Coarse (about 20 km lane mesh, no land input): a cross-check on SeaGraph, never a replacement. Measured 18 to 34 percent longer than SeaGraph on two North Sea pairs (docs/ENGINES.md). Apache-2.0, imported. Evidence: `offsim/traffic/searoute_adapter.py` `tests/test_searoute.py` `coordination/reports/A2.md` |

## traffic

_Real vessel movements (AIS) to validate simulated routes and speeds_

| Tool | Licence | Status | Runs | Priority | Role |
|---|---|---|---|---|---|
| [Entur national aggregated GTFS](https://developer.entur.org/stops-and-timetable-data) | NLOD-2.0 | wired | actions | now | Every bus, ferry, train and tram timetable in Norway; clipped per world, replayed as contract agents (engine gtfs). Credit: Source: Entur. Evidence: `offsim/transit/gtfs.py` `offsim/engines/gtfs_engine.py` `offsim/worlds/fetch_world.py` `tests/test_transit.py` |
| [Kystverket Historic AIS (HAIS)](https://hais.kystverket.no/) | open | manual | browser | now | Order PSV/ferry tracks by area, time, ship type; GeoParquet link. Validates speeds, port times, route shapes. |
| [MovingPandas](https://github.com/movingpandas/movingpandas) | BSD-3-Clause | tested | here | now | Trajectory cleaning, stop detection, speed profiles; compares AIS with our contract rows. Evidence: `offsim/traffic/ais.py` `tests/test_traffic.py` |
| [BarentsWatch AIS API](https://www.barentswatch.no/) | NLOD-2.0 (check) | wired | actions | next | Live/recent AIS via OAuth2 (secrets BW_CLIENT_ID/BW_CLIENT_SECRET); endpoints unverified live. Evidence: `offsim/traffic/barentswatch.py` `.github/workflows/fetch-world.yml` |
| [Datashader](https://github.com/holoviz/datashader) | BSD-3-Clause | installed | here | next | Declared, not yet called: render millions of AIS positions as density for map panels (wire into an AIS density shot or drop). Evidence: `requirements-graphics.txt` |
| [Entur Vehicle Positions API](https://api.entur.io/realtime/v2/vehicles/graphql) | open (credit Source: Entur AS) | wired | actions | next | Observed bus/ferry positions and delays (the AIS of public transport); gate 4c compares schedule replay vs reality. Evidence: `offsim/transit/entur.py` `offsim/transit/observed.py` `.github/workflows/entur-realtime.yml` `tests/test_entur.py` |
| [AISdb (Dalhousie MERIDIAN)](https://pypi.org/project/aisdb/) | check | watch | here | later | SQLite AIS store with cleaning, interpolation, depth/shore joins; heavy if HAIS GeoParquet suffices. |
| [Datasets of AIS trajectories from Danish waters](https://github.com/KristofferOlesen/Datasets-of-AIS-Trajectories-from-Danish-Waters) | BSD-3-Clause | watch | here | later | Ready filtered AIS sets for testing trajectory code without ordering data. |
| [Entur Journey Planner API](https://api.entur.io/journey-planner/v3/graphql) | open (credit Source: Entur AS) | wired | actions | later | Departures per stop place; journey planning for worker-commute scenarios. Evidence: `offsim/transit/entur.py` `tests/test_entur.py` |
| [GTFS Kit](https://github.com/mrcagney/gtfs_kit) | MIT | installed | here | later | Independent GTFS analysis to cross-check offsim.transit KPIs. Evidence: `requirements-graphics.txt` |
| [pyais](https://github.com/M0r13n/pyais) | MIT | tested | here | later | Decodes raw NMEA AIS (types 1/2/3 position, 5 static, multipart) into the HAIS-shaped table and contract trajectory; every rejected line is reported. Offline-proven on synthetic sentences; the live feed is unproven. MIT, imported. Evidence: `offsim/traffic/ais.py` `tests/test_ais_decode.py` `tests/fixtures/ais/synthetic_nmea.txt` `tests/fixtures/ais/make_fixture.py` `coordination/reports/A2.md` |
| [r5py (Conveyal R5)](https://github.com/r5py/r5py) | MIT or GPL-3.0 | installed | actions | later | Declared, not yet called (Actions only): multimodal travel-time matrices (walk+bus+ferry); downloads the R5 jar on first use. Wire on Actions or drop. Evidence: `requirements-graphics.txt` |

## metocean

_Wind, waves, currents; weather windows for operations_

| Tool | Licence | Status | Runs | Priority | Role |
|---|---|---|---|---|---|
| [NORA3 wind + wave hindcast (MET Norway)](https://data.met.no/dataset/ddb4c5d1-70b5-4d09-98a8-fadbf5e2d2ba) | CC-BY-4.0 | candidate | actions | now | 3 km hourly wind; wave hindcast (Hs, Tp, dir) via thredds.met.no nora3_subsets; OPeNDAP, no login. Primary weather source (offsim/weather/fetch.py). Variable names and wave grid: check. |
| [NorKyst v3 800 m ocean forecast archive](https://data.met.no/dataset/1250dfdf-975c-4c5e-85d4-745506402f06) | CC-BY-4.0 | candidate | actions | now | Hourly u/v currents, 15 depth levels, from 2024-01-01; curvilinear grid (regrid); ~160 m nest covers Oslofjord. |
| [xarray + netCDF4 (+ zarr)](https://pypi.org/project/xarray/) | Apache-2.0 / MIT (check) | installed | actions | now | OPeNDAP open, bbox/time .sel, regrid, write scaled NetCDF: the subsetting core of weather/fetch.py. Evidence: `offsim/weather/fetch.py` `requirements-weather.txt` `tests/test_weather.py` |
| [MET Norway WAM 800 m coastal wave forecast](https://thredds.met.no/thredds/fou-hi/mywavewam800.html) | check | candidate | actions | next | Hs/Tp/direction at 800 m on five coastal domains; forecast archive only (NORA3 for hindcast). |
| [metocean-api (MET Norway)](https://github.com/MET-OM/metocean-api) | LGPL-2.1-or-later (v1.1.14 metadata; imported lazily, unmodified, never vendored) | wired | actions | next | NORA3 wave + wind point series (NORA3_wave_sub, NORA3_wind_sub at 10 m) behind offsim.worlds.metocean_api: one request per product-month, each in a killable subprocess, atomic files, manifest, resume. WIRED, NOT TESTED LIVE: proven offline against synthetic fixtures (its real code path, URLs served from disk); thredds.met.no is blocked here. Promote to tested after the first live bergen-ncs run is logged in docs/TESTLOG.md. Note: it rejects start/end with a time part for the *_sub products ('YYYY-MM-DD' only), so offsim.weather.fetch.point_series with ISO times fails. Evidence: `offsim/worlds/metocean_api.py` `tests/test_metocean_api.py` `tests/fixtures/metocean/make_fixtures.py` `docs/ENGINES.md` |
| [NorKyst v3 hindcast catalogue](https://thredds.met.no/thredds/catalog/romshindcast/norkyst_v3/catalog.html) | check | watch | actions | next | Multi-year currents for historical paper scenarios; coverage unverified. |
| [cfgrib + herbie-data (GRIB)](https://pypi.org/project/herbie-data/) | MIT / Apache-2.0 | watch | actions | later | GFS GRIB byte-range subsets; needs eccodes; coarse fallback only. |
| [Copernicus Marine Arctic WAM forecast](https://data.marine.copernicus.eu/product/ARCTIC_ANALYSIS_FORECAST_WAV_002_014) | check | watch | actions | later | 3 km waves; free with registration (Actions secret). |
| [Copernicus Marine Toolbox](https://github.com/mercator-ocean/copernicus-marine-toolbox) | check | candidate | actions | later | Subset currents/waves (NetCDF/Zarr) beyond the Nordic domain; needs free login. |
| [ERA5 single levels (Copernicus CDS)](https://cds.climate.copernicus.eu/datasets/reanalysis-era5-single-levels) | Copernicus licence (check) | watch | actions | later | Global 0.25° hourly u10/v10/swh fallback; CDS token as Actions secret. |
| [MET Norway oceanforecast API](https://api.met.no/doc/oceanforecast/datamodel) | CC-BY-4.0 (MET terms) | candidate | actions | later | Forecast Hs, wave direction, currents for live-looking scenarios. |
| [metocean-stats (MET Norway)](https://github.com/MET-OM/metocean-stats) | MIT, but it requires lmoments3 (GPL-3.0) and pydap: separate process only, never imported in-process | wired | actions | later | Hs weather-window statistics per winter (stats.general.weather_window_length) run in a CHILD process by `python -m offsim.worlds.metocean_api stats`, as a cross-check on the fetched series; not an input to any run. WIRED: ran offline on fixture series only, not on real NORA3. Do not install it in the fetch environment: it pulls pydap, which can change xarray's OPeNDAP engine choice. Evidence: `offsim/worlds/metocean_api.py` `tests/test_metocean_api.py` `docs/ENGINES.md` |
| [OpenDrift (MET Norway)](https://github.com/OpenDrift/opendrift) | check | watch | here | later | Drift of objects/spills; a different video genre (emergency response logistics). |

## solver

_Exact and heuristic optimisation for routing and scheduling_

| Tool | Licence | Status | Runs | Priority | Role |
|---|---|---|---|---|---|
| [Google OR-Tools](https://github.com/google/or-tools) | Apache-2.0 | tested | here | now | Solver 'ortools' (routing library, pip wheel 9.15, runs offline): CVRP, VRPTW and PDP (Problem.pairs: AddPickupAndDelivery, same vehicle, pickup strictly before delivery, load in [0, cap]). Second independent routing solver: matches PyVRP and the exact Pyomo optimum on the demo CVRP and on the VRPTW test (tests/test_ortools.py). Runs in a subprocess because ortools and highspy clash on HiGHS symbols in one interpreter. CP-SAT scheduling (helicopter synchronisation) is not wrapped yet. Evidence: `offsim/solve/ortools_solver.py` `offsim/solve/ortools_worker.py` `tests/test_ortools.py` `offsim/papers/_templates/pdp/scenario.yaml` |
| [opt-model (Pyomo + HiGHS)](https://github.com/Astheno-sphere/computational_Logistics/tree/main/skills/opt-model) | MIT | tested | here | now | Exact MIPs from papers; certifies heuristic plans on small instances (test_opt_model.py). Evidence: `skills/opt-model/scripts/models.py` `offsim/solve/pyomo_solver.py` `tests/test_opt_model.py` `tests/test_engines_core.py` |
| [PyVRP](https://github.com/PyVRP/PyVRP) | MIT | tested | here | now | State-of-the-art HGS for CVRP/VRPTW/PDP/multi-depot/multi-trip. Wrapped in offsim/solve/pyvrp_adapter.py. Evidence: `offsim/solve/pyvrp_adapter.py` `offsim/solve/pyvrp_solver.py` `tests/test_opt_model.py` `tests/test_engines_core.py` |
| [whelp (WFPPP weekly-helicopter solver](https://github.com/Astheno-sphere/offshore_simulations/tree/main/offsim/solve/whelp.py) | MIT | tested | here | now | Weekly helicopter program (WFPPP) from Gribkovskaia & Slettemark 2025: flight generation + two-stage decomposition (Stage 1 levelling, Stage 2 start times, Pyomo + HiGHS); solver 'whelp'. Evidence: `offsim/solve/whelp.py` `offsim/solve/ampl/whelp.mod` `tests/test_whelp.py` `offsim/papers/irinagribkovskaia-2025-tactical-helicopter/scenario.yaml` |
| [ALNS (N-Wouda)](https://github.com/N-Wouda/ALNS) | MIT | candidate | here | next | Adaptive large neighbourhood search framework: re-implement a paper's metaheuristic faithfully when PyVRP cannot express it. |
| [AMPL (amplpy) with HiGHS/CBC](https://ampl.com) | proprietary (academic licence); amplpy BSD-3 | wired | actions | next | Exact models from .mod files on Actions (secret AMPL_LICENSE_UUID); Pyomo twin cross-checks. Evidence: `offsim/solve/ampl_adapter.py` `offsim/solve/ampl/cvrp.mod` `tests/test_ampl.py` `.github/workflows/solve.yml` |
| [jsprit](https://github.com/graphhopper/jsprit) | Apache-2.0 | watch | laptop | later | Java toolkit for rich VRPs; reference implementation in older papers. |
| [RL4CO](https://github.com/ai4co/rl4co) | MIT | watch | actions | later | Learned routing heuristics; for papers that use RL. |
| [Timefold Solver](https://github.com/TimefoldAI/timefold-solver) | Apache-2.0 | watch | laptop | later | Java/Kotlin planning engine (vehicle routing, crew rostering); if a paper needs rich scheduling. |
| [VROOM](https://github.com/VROOM-Project/vroom) | BSD-2-Clause | watch | here | later | Fast C++ VRP engine with JSON API; good for big instances and quick baselines. |

## weather-routing

_Route optimisation through forecast weather_

| Tool | Licence | Status | Runs | Priority | Role |
|---|---|---|---|---|---|
| [52North WeatherRoutingTool](https://github.com/52North/WeatherRoutingTool) | MIT | candidate | here | later | Fuel-optimal routes through weather; MIT so it can sit in our pipeline. |
| [SIMROUTE](https://github.com/ManelGrifoll/SIMROUTE) | GPL | watch | here | later | A* weather routing with CMEMS (Ocean Engineering 2022). Separate process only. |
| [VISIR-2](https://zenodo.org/records/15497175) | GPL | watch | here | later | Graph-search weather routing with currents/waves/wind (GMD 2024). Separate process only. |
| [weather-routing-benchmark](https://github.com/AhmedAredah/weather-routing-benchmark) | CC-BY-4.0 | watch | here | later | Instance-matched benchmark for weather-routing papers. |

## simulation

_Time, queues, failures, weather delays (discrete-event, agent-based, vessel dynamics)_

| Tool | Licence | Status | Runs | Priority | Role |
|---|---|---|---|---|---|
| [air (weather-gated helicopter engine](https://github.com/Astheno-sphere/offshore_simulations/tree/main/offsim/engines/air_engine.py) | MIT | tested | here | now | Weather-gated helicopter engine: cancels flights past the wind limit, rebooks into remaining weekly slack, reports unmet; engine 'air'. Monday storm on the solved Florø program: 2 cancelled, 1 rebooked, 1 unmet. Evidence: `offsim/engines/air_engine.py` `tests/test_whelp.py` |
| [OpenCLSim (TU Delft](https://github.com/TUDelft-CITG/OpenCLSim) | MIT | tested | here | now | Vessel logistics under weather windows; engine 'openclsim', cross-checked against the SimPy replay. Evidence: `offsim/engines/openclsim_adapter.py` `tests/test_engines_core.py` `tests/test_engine_crosscheck.py` |
| [SimPy](https://gitlab.com/team-simpy/simpy) | MIT | tested | here | now | Discrete-event core of offsim/sim/replay.py: berths, helidecks, time windows. Evidence: `offsim/sim/replay.py` `tests/test_offsim.py` |
| [PhiFlow](https://github.com/tum-pbs/PhiFlow) | MIT | installed | here | next | Differentiable fluid solver; reference to validate our stable-fluids section solver. Evidence: `requirements-physics.txt` |
| [Taichi Lang](https://github.com/taichi-dev/taichi) | Apache-2.0 | installed | here | next | Declared, not yet called: optional accelerated backend for the 2D section fluid solver; offsim/physics/fluid2d.py runs in numpy. Wire the backend or drop. Evidence: `requirements-physics.txt` |
| [Capytaine (BEM hydrodynamics)](https://github.com/capytaine/capytaine) | GPL-3.0 | candidate | here | later | Vessel RAOs from hull geometry for physical heave/roll in the section view; GPL: separate process only. |
| [Mesa](https://github.com/projectmesa/mesa) | check | watch | here | later | Agent-based models (crew, workers, fleets with behaviour). |
| [OpenTNSim (TU Delft)](https://github.com/TUDelft-CITG/OpenTNSim) | MIT | candidate | here | later | Waterway/port traffic networks on top of OpenCLSim; fairway congestion, locks, energy. |
| [port-simulation (spartalab)](https://github.com/spartalab/port-simulation) | MIT | watch | here | later | DES of a port; reference for supply-base quay modelling. |
| [PythonVehicleSimulator (Fossen)](https://github.com/cybergalactic/PythonVehicleSimulator) | MIT | candidate | here | later | Physical OSV model (supply.py, L=76.2 m, thrusters): DP and approach times when a paper needs them. |
| [salabim](https://github.com/salabim/salabim) | MIT | candidate | here | later | pip-installed once in a session, not in a manifest. DES with built-in 2D/3D animation and video export; quick explainer clips of queues at a base. |

## offshore-energy

_Domain models for offshore wind/oil and gas logistics_

| Tool | Licence | Status | Runs | Priority | Role |
|---|---|---|---|---|---|
| [ORBIT (NREL)](https://github.com/WISDEM/ORBIT) | Apache-2.0 | tested | here | now | SimPy installation logistics of offshore wind (WTIV, feeders, port cranes, weather delays) — sustainable-energy logistics videos. Evidence: `offsim/engines/orbit_adapter.py` `tests/test_wind_engines.py` |
| [WOMBAT (NREL)](https://github.com/NLRWindSystems/WOMBAT) | Apache-2.0 | tested | here | now | SimPy O&M simulation of offshore wind farms (CTVs, failures, weather); validated vs Dinwoodie and IEA Task 26. Ready source of O&M vessel scenarios. Evidence: `offsim/engines/wombat_adapter.py` `tests/test_wind_engines.py` |
| [WAVES (offshore wind lifecycle)](https://github.com/NatLabRockies/WAVES) | Apache-2.0 | watch | here | later | Lifecycle wrapper combining installation and O&M models. |

## emissions

_Fuel, energy and emissions from vessel activity_

| Tool | Licence | Status | Runs | Priority | Role |
|---|---|---|---|---|---|
| [cetos (RISE Maritime)](https://github.com/RISE-Maritime/cetos) | check | candidate | here | next | Fuel per IMO Fourth GHG Study, batteries/hydrogen/hybrid systems, AIS to voyage profiles: CO2 per plan, electric PSV what-ifs. |
| [poeminv (Navisense)](https://pypi.org/project/poeminv/) | check | watch | here | later | Port emission inventories from tracks (transit, manoeuvring, hotelling). |

## render

_Maps and 3D scenes from validated trajectories_

| Tool | Licence | Status | Runs | Priority | Role |
|---|---|---|---|---|---|
| [@luma.gl/effects shader passes](https://www.npmjs.com/package/@luma.gl/effects) | MIT | candidate | here | now | vignette, tiltShift, noise, hueSaturation, brightnessContrast (no bloom, no LUT: do those in ffmpeg). |
| [CAD sprite sheet (Nordlys N1 builders)](https://github.com/Astheno-sphere/offshore_simulations) | own work (generated solids) | tested | here | now | Orthographic sprite sheet (S-92, FRAM 701 bus) and the gale film's CAD PSV profile, drawn from the same solids through OpenCASCADE HLR and skia. Registered as psv_v10, s92_sprite, bus_sprite (all-assumed dims, distinct from the sourced psv/s92/bus). Regenerate: python tools/cad_sprites.py. Evidence: `tools/cad_sprites.py` `offsim/assets/cad/sheet.py` `offsim/assets/cad/air_sprite.py` `offsim/assets/cad/land_sprite.py` `offsim/assets/cad/marine_film.py` `tests/test_cad_sprites.py` `tests/test_cad_assets.py` |
| [CadQuery](https://github.com/CadQuery/cadquery) | Apache-2.0 | tested | here | now | CAD kernel for offsim/assets/cad: exact solids (PSV, S-92, bus, train, person, tree, building) + OpenCASCADE HLR linework for the films. Evidence: `requirements-cad.txt` `offsim/assets/cad/marine.py` `offsim/assets/cad/air.py` `offsim/assets/cad/land.py` `tests/test_cad_marine_air.py` `tests/test_cad_land.py` `tests/test_cad_drawing.py` |
| [cadquery-ocp (OpenCASCADE bindings)](https://github.com/CadQuery/OCP) | Apache-2.0 (bindings to OpenCASCADE, LGPL-2.1 with exception, dynamically linked) | tested | here | now | Python bindings to the OpenCASCADE kernel: the HLRBRep_Algo hidden-line projection in offsim/assets/cad/drawing.py. Evidence: `requirements-cad.txt` `offsim/assets/cad/drawing.py` `tests/test_cad_drawing.py` |
| [claude-animation-skills (3 skills)](https://github.com/artemnovitckii/claude-animation-skills) | MIT | candidate | here | now | HyperFrames templates for a line graph, a 3D map route and an exploded view; vendored untouched under third_party/claude-animation-skills, not yet run. Review build.py before running. |
| [claude-eyes (moritzkremb): local video indexing and editing DNA](https://github.com/moritzkremb/claude-eyes) | MIT | tested | here | now | Index a clip, contact sheets, shot detection, OCR, palette, measured editing DNA, crops, ours-vs-reference compare. Installed from pinned commit a540961, not vendored. Tested here on our psv_section clip. Reference videos are studied, never committed. Evidence: `skills/reference-eyes/SKILL.md` `docs/TESTLOG.md` |
| [deck.gl (TripsLayer, IconLayer, ScenegraphLayer)](https://github.com/visgl/deck.gl) | MIT | tested | here | now | 2.5D animated trails, sprite billboards that flip with heading, glTF models oriented by course; headless Chrome + SwiftShader works here (offsim/render_deck). Evidence: `offsim/render_deck/package.json` `offsim/render_deck/src/app.js` `.github/workflows/tests.yml` |
| [deck.gl FlyToInterpolator (interpolateProps)](https://deck.gl/docs/api-reference/core/fly-to-interpolator) | MIT | candidate | here | now | Van Wijk–Nuij zoom-pan for long moves, called at normalised u (no duration/timers) from cinema/camera.py camera_fly. |
| [deck.gl PostProcessEffect + LightingEffect](https://github.com/visgl/deck.gl/blob/master/docs/api-reference/core/post-process-effect.md) | MIT | candidate | here | now | Sun lighting and screen passes; effects disable MSAA, so set antialiasing on line layers. |
| [deck.gl TerrainLayer / SimpleMeshLayer / BitmapLayer](https://deck.gl/docs/api-reference/geo-layers/terrain-layer) | MIT | candidate | here | now | Draw the mesh and baked hillshade; disable the default CDN worker (loadOptions) for offline renders. |
| [iart data-animation-skills](https://github.com/iart-ai/data-animation-skills) | MIT | candidate | here | now | Chart and data animation rules (counters, bar-race, labelling, verify stills before encode). Read at 6570c0c, rules absorbed into docs/VISUAL_DEFINITIONS.md; not vendored. |
| [iart explainer-video-skills](https://github.com/iart-ai/explainer-video-skills) | MIT | candidate | here | now | Explainer structure, voice timing (about 2.3 words a second), whiteboard and isometric draw-on recipes (recipes unread). Read at 3c13a1b, rules absorbed into docs/VISUAL_DEFINITIONS.md; not vendored. |
| [iart motion-design-skills](https://github.com/iart-ai/motion-design-skills) | MIT | candidate | here | now | Easing-curve library with exact cubic-beziers, shot composition (thirds, layers, safe areas per aspect), camera language. Read at b85e50c, rules absorbed into docs/VISUAL_DEFINITIONS.md; not vendored. |
| [openmotion (method only)](https://github.com/nexu-io/openmotion) | Apache-2.0 | watch | here | now | Reference video to shot list method (measure, name, rebuild). 215 MB app, v0.1, needs API keys; we keep our own tools/reference_study.py and read its method only. |
| [raea (lint list only)](https://github.com/shinyobjectz/raea) | FSL-1.1-ALv2 | watch | here | now | Source-available, not open source: cannot be vendored. Only its check list (clipped text, contrast, unsafe areas, freezes, loudness) is a pointer. |
| [Scenario video colour grade](https://github.com/scenario-labs/skills) | MIT | tested | here | now | Deterministic grade: numpy writes 33^3 .cube LUTs (21 looks), ffmpeg lut3d applies them. Vendored untouched. Tested here on the Irina baseline frame; finding in docs/VISUAL_DEFINITIONS.md section 11. Evidence: `third_party/scenario-video-color-grade/LICENSE` `docs/TESTLOG.md` |
| [Seeded offline particle trails (ours, via deck.gl TripsLayer)](https://github.com/Astheno-sphere/offshore_simulations/blob/main/offsim/weather/visual.py) | MIT | tested | here | now | Chosen wind/current visual: RK4 streamlines pre-integrated in Python, fixed respawn schedule, drawn at currentTime=t; frame-exact by construction. Evidence: `offsim/weather/visual.py` `offsim/render_deck/src/layers/weather.js` `tests/test_weather.py` |
| [trimesh](https://github.com/mikedh/trimesh) | MIT | tested | here | now | Feature-edge extraction from our glTF models -> CAD-style plan/side line art (offsim/assets/lineart.py). Evidence: `offsim/assets/lineart.py` `requirements-render.txt` `tests/test_pipeline_motion.py` |
| [video-shotcraft (rules only)](https://github.com/Vincentwei1021/video-shotcraft) | Apache-2.0 | candidate | here | now | Camera, pacing and text-floor rules (124 shot cards). Paraphrased in docs/VISUAL_DEFINITIONS.md; nothing vendored. |
| [build123d](https://github.com/gumyr/build123d) | Apache-2.0 | installed | here | next | Declared, not yet called: builder API on the same OpenCASCADE kernel. offsim/assets/cad accepts its shapes (drawing.py) but the asset modules use CadQuery only. Install order matters: build123d pulls cadquery-ocp-novtk, which breaks CadQuery VTK; reinstall cadquery-ocp afterwards. Evidence: `requirements-cad.txt` |
| [matplotlib streamplot/quiver textures](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.streamplot.html) | PSF-style | candidate | here | next | Deterministic fallback: bake Hs fields and static streamlines to PNG for BitmapLayer. |
| [PMTiles and MVT drivers via pyogrio](https://gdal.org/drivers/vector/pmtiles.html) | MIT | installed | here | next | Vector tiles and single-file PMTiles written without tippecanoe, for deck.gl/maplibre map shots at city scale. Evidence: `docs/TESTLOG.md` |
| [Pocket City skill (April Zhu)](https://april-zhu.com/pocketcity) | MIT | tested | here | next | Isometric hand-drawn diorama of a real 150-250 m plot from OSM (buildings, quays, boats, people, seasons, night occasions) as one offline HTML page. Vendored under third_party/pocket-city, wrapped by skills/pocket-diorama. Tested here on its bundled example only (offline build + headless render); a Norwegian place needs osm.json from Actions (Overpass blocked here). Establishing-shot visual, second visual language beside CAD linework. Evidence: `third_party/pocket-city/LICENSE` `skills/pocket-diorama/SKILL.md` `docs/TESTLOG.md` |
| [skia-python](https://github.com/kyamagu/skia-python) | BSD-3-Clause | tested | here | next | Print-grade anti-aliased vector strokes for section and map panels (replaces PIL drawing). Wrapped by offsim.cinema.draw.Canvas / draw_prims. Evidence: `requirements-graphics.txt` `offsim/cinema/draw.py` `tests/test_draw.py` |
| [WeatherLayers GL](https://github.com/weatherlayers/weatherlayers-gl) | MPL-2.0 OR WeatherLayers terms (dual) | watch | browser | next | Particle/raster/contour weather layers; deck.gl >= 9.4, EPSG:4326 input; own fps, no seeding: drafts only until byte-identical re-render passes. |
| [Blender as Python module (bpy 5.2)](https://pypi.org/project/bpy/) | GPL | tested | actions | later | Low-poly 3D hero shots. Here: Workbench 1.4 s, Cycles 4 s per 640x360 frame. Separate process. Evidence: `offsim/assets/models/make_models.py` `docs/TESTLOG.md` |
| [BlenderGIS](https://github.com/domlysz/BlenderGIS) | GPL-3.0 | candidate | laptop | later | Import DEM, shapefiles, OSM into Blender. |
| [claude-eyes (afrid1997): Mac screen and camera MCP](https://github.com/afrid1997/claude-eyes) | MIT | watch | laptop | later | macOS only; the owner's laptop is Windows, so unusable. Desktop control comes from the Claude desktop app's computer use. Not installed. |
| [claude-eyes (ridxm): Playwright MCP for UI checks](https://github.com/ridxm/claude-eyes) | MIT | watch | here | later | Headless Chromium screenshots, console and network for frontend checks. Overlaps Claude in Chrome and the HyperFrames check/preview; Chrome exists here (/usr/bin/google-chrome). Not installed. |
| [deck.gl + MapLibre (interleaved)](https://deck.gl/docs/developer-guide/base-maps/using-with-maplibre) | BSD-3-Clause | watch | browser | later | Vector basemap and labels under deck.gl; frames must wait for MapLibre idle (untested). |
| [deck.gl-community ParticleLayer](https://visgl.github.io/deck.gl-community/docs/modules/geo-layers/api-reference/particle-layer) | MIT | watch | browser | later | Work in progress; rAF-advanced in examples; station-based wind. |
| [kepler.gl](https://github.com/keplergl/kepler.gl) | MIT | watch | browser | later | Drag-and-drop exploration of trajectories before scripting a video. |
| [lonboard](https://github.com/developmentseed/lonboard) | check | watch | here | later | deck.gl from Python/Jupyter with TripsLayer from MovingPandas; interactive exploration. |
| [mapbox/webgl-wind](https://github.com/mapbox/webgl-wind) | ISC | watch | browser | later | Reference ping-pong particle shader; random respawn, not frame-exact as shipped. |
| [Martini (RTIN)](https://github.com/mapbox/martini) | check | watch | browser | later | TerrainLayer's internal mesher; needs 2^k+1 grids; we mesh offline instead. |
| [PyVista](https://github.com/pyvista/pyvista) | MIT | tested | here | later | Off-screen VTK rendering works here (run by hand, docs/TESTLOG.md; not imported by repo code yet): inspect glTF models, seabed meshes from depth grids, 3D stills without a browser. Evidence: `docs/TESTLOG.md` |

## video

_Assembling frames, captions and explainers into posts_

| Tool | Licence | Status | Runs | Priority | Role |
|---|---|---|---|---|---|
| [FFmpeg](https://ffmpeg.org) | LGPL/GPL | tested | here | now | Frames to H.264 (veryfast preset). Evidence: `offsim/render_deck/render.py` `offsim/motion/story.py` `docs/TESTLOG.md` |
| [Manim Community](https://github.com/ManimCommunity/manim) | MIT | tested | here | next | Animated maths (LaTeX objective and constraints) as the intro before the map. Tested here (0.22): needs apt libpango1.0-dev + dvisvgm, then pip install manim. Evidence: `offsim/motion/story.py` `docs/TESTLOG.md` |
| [Remotion](https://github.com/remotion-dev/remotion) | Remotion licence (free for individuals/small teams) | tested | here | later | React video; works here with system Chrome. Secondary to HyperFrames (Apache-2.0, no company-licence question) for cards. Evidence: `docs/TESTLOG.md` |

## motion

_Motion-graphics engines, animation libraries and line-art animation_

| Tool | Licence | Status | Runs | Priority | Role |
|---|---|---|---|---|---|
| [GSAP (GreenSock)](https://github.com/greensock/GSAP) | GreenSock standard no-charge licence (not OSI) | tested | here | now | Timelines, easing, count-ups, MotionPath, SplitText (all plugins now free). Used inside HyperFrames cards; vendored from npm, never from CDN. Evidence: `offsim/motion/package.json` `offsim/motion/templates/kpi_card/index.html` |
| [HyperFrames (HeyGen)](https://github.com/heygen-com/hyperframes) | Apache-2.0 | tested | here | now | HTML + GSAP compositions -> deterministic MP4; agent skills; lint/check gate. Our KPI cards (offsim/motion). Here: needs HYPERFRAMES_BROWSER_PATH=/usr/bin/google-chrome and GSAP served locally (CDN blocked). Evidence: `offsim/motion/package.json` `offsim/motion/story.py` `docs/TESTLOG.md` |
| [Vivus](https://github.com/maxwellito/vivus) | MIT | candidate | here | next | Animated SVG line drawing (stroke reveal): draw CAD-style elevations of a vessel or platform line by line in cards. |
| [anything2explainer](https://github.com/Vincentwei1021/anything2explainer) | check | watch | here | later | Agent skill: topic in, narrated explainer out; reference for narration + motion pipelines. |
| [Blender Freestyle + SVG exporter (bundled)](https://docs.blender.org/manual/en/latest/render/freestyle/index.html) | GPL | candidate | here | later | True line rendering of 3D scenes (silhouettes, creases, hidden lines) to SVG: CAD elevations of models for cards. Separate bpy process. |
| [lottie-web](https://github.com/airbnb/lottie-web) | MIT | candidate | here | later | Play After Effects/LottieFiles vector animations (icons, transitions) inside HyperFrames or deck overlays. |
| [Motion Canvas](https://github.com/motion-canvas/motion-canvas) | MIT | candidate | here | later | TypeScript, generator-based animation with a timeline editor; strong for diagram/vector explainers (network graphs, routes drawn on). |
| [OpenMontage](https://github.com/calesthio/OpenMontage) | AGPL-3.0 | watch | here | later | Agentic video production pipelines; AGPL: study only, separate process if ever used. |
| [Revideo](https://github.com/midrender/revideo) | MIT | watch | here | later | Motion Canvas fork with headless rendering API; if we need server-side parametrised explainers at scale. |
| [Rough.js](https://github.com/rough-stuff/rough) | MIT | candidate | here | later | Hand-drawn, sketchy rendering of lines and shapes: whiteboard-style variant of the line art. |
| [Theatre.js](https://github.com/theatre-js/theatre) | core Apache-2.0; studio AGPL-3.0 | watch | laptop | later | Keyframe editor for web 3D/motion; if camera choreography needs a GUI. |

## assets

_Free 3D models and textures for the cartoony look_

| Tool | Licence | Status | Runs | Priority | Role |
|---|---|---|---|---|---|
| [Inter 4.1 (static TTFs)](https://github.com/rsms/inter) | OFL-1.1 | tested | here | now | One open geometric sans (Regular, Medium, SemiBold, Bold) for headlines, decks and kickers (rule 17); look.FONTS / font_path; drawn by Canvas.text. Evidence: `offsim/assets/fonts/OFL.txt` `offsim/assets/fonts/Inter-Regular.ttf` `offsim/cinema/look.py` `tests/test_draw.py` |
| [Microsoft Fluent Emoji (3D style)](https://github.com/microsoft/fluentui-emoji) | MIT | tested | here | now | Cartoony 3D-look PNG sprites for agents (ship, ferry, helicopter, boats, worker, trucks...). 18 vendored in offsim/assets/sprites with licence; raw.githubusercontent is reachable here for more. Evidence: `offsim/assets/sprites/LICENSE-fluentui-emoji.txt` `tests/test_sealanes_assets.py` |
| [offsim low-poly glTF models (ours)](https://github.com/Astheno-sphere/offshore_simulations/tree/main/offsim/assets/models) | MIT | tested | here | now | PSV, ferry, platform with helideck and flare, wind turbine; generated by make_models.py with bpy here; rendered by ScenegraphLayer. Evidence: `offsim/assets/models/psv.glb` `tests/test_sealanes_assets.py` |
| [Freesound (CC0 only)](https://freesound.org/) | per clip: use CC0 only | candidate | browser | next | Engine, sea, rotor ambience; CC-BY needs credit, CC-BY-NC forbidden for the brand. |
| [Kenney Watercraft Kit](https://kenney-assets.itch.io/watercraft-kit) | CC0 | candidate | laptop | next | 45+ low-poly boats/ships in glTF for model mode. itch.io is blocked here: download on a laptop, commit the .glb files you use under offsim/assets/models/ (CC0). |
| [LottieFiles free animations](https://help.lottiefiles.com/commercial-use-guide) | Lottie Simple License | candidate | browser | next | Animated icons for callouts in cards (commercial use allowed per help page). |
| [Pixabay music and sound effects](https://pixabay.com/service/license-summary/) | Pixabay Content License (no attribution) | candidate | browser | next | Music beds and SFX; no standalone redistribution. |
| [CC0 glTF sample assets](https://github.com/Kibsgaard/gltf-sample-assets) | CC0-1.0 | watch | here | later | Test models for the glTF pipeline. |
| [Fluent Emoji Animated](https://github.com/microsoft/fluentui-emoji-animated) | MIT | candidate | here | later | Animated versions (spinning rotor, waves) for title cards and Remotion overlays. |
| [Iconify](https://github.com/iconify/iconify) | MIT | watch | here | later | One API over 200k+ icons (Noto, Twemoji, Material...); check each icon set's own licence. |
| [Kenney asset pack mirror (GitHub)](https://github.com/iwenzhou/kenney) | CC0-1.0 | candidate | here | later | Kenney assets on GitHub, reachable via raw downloads here; verify the pack contains the watercraft glTF before relying on it. |
| [Noto Color Emoji (SVG)](https://github.com/adobe-fonts/noto-emoji-svg) | Apache-2.0 / OFL-1.1 | candidate | here | later | Flat cartoony vector emoji (ship, helicopter, worker) when vector sprites are needed at any size. |
| [OpenMoji](https://github.com/hfg-gmuend/openmoji) | CC-BY-SA-4.0 | watch | here | later | Open line-art emoji; share-alike: derivative sprite sheets must carry the same licence. |
| [Poly Haven](https://polyhaven.com) | CC0 | watch | here | later | CC0 HDRIs and textures for sea/sky lighting in Blender. |
| [Quaternius LowPoly Ship Pack](https://opengameart.org/content/lowpoly-ship-pack) | CC0 | candidate | here | later | Additional CC0 ships in the same visual register. |
| [Tabler Icons](https://github.com/tabler/tabler-icons) | MIT | candidate | here | later | 6,200 line icons (ship, helicopter, anchor, wind, fuel) for legends and UI overlays. |

## design

_Visual systems and UI for maritime displays_

| Tool | Licence | Status | Runs | Priority | Role |
|---|---|---|---|---|---|
| [coloraide (OKLCh colour space)](https://facelessuser.github.io/coloraide/) | MIT | tested | here | now | Palette relations as numbers: the ground_accent gate rule measures accent-vs-ground OKLCh lightness separation, accent chroma and ground neutrality, so "muted base, emissive data" is checked, not asserted. Evidence: `offsim/cinema/visual_gate.py` `tests/test_evidence.py` `requirements-graphics.txt` |
| [Noto Sans Mono (tabular figures)](https://fonts.google.com/noto/specimen/Noto+Sans+Mono) | OFL-1.1 | tested | here | now | Every digit 0.6 em, so a ticking counter holds its position. Inter's digits span 90-141 px for a three-digit value at 70 px, which moved the counter sideways as it ticked. Evidence: `offsim/assets/fonts/NotoSansMono-Bold.ttf` `offsim/motion/evidence.py` `tests/test_evidence.py` |
| [OpenBridge web components](https://github.com/Ocean-Industries-Concept-Lab/openbridge-webcomponents) | check | candidate | here | later | Maritime bridge UI design system (Norwegian Ocean Industries Concept Lab): instrument-style overlays that read 'offshore' at a glance. |

## mcp

_Connectors that let Claude drive desktop tools_

| Tool | Licence | Status | Runs | Priority | Role |
|---|---|---|---|---|---|
| [ampl_mcp (our MCP server for AMPL)](https://github.com/Astheno-sphere/offshore_simulations/tree/main/tools/ampl_mcp) | MIT | wired | laptop | next | Claude desktop drives the laptop AMPL install: solve, variables, duals; guarded statement filter. Evidence: `tools/ampl_mcp/server.py` `tools/ampl_mcp/README.md` `tests/test_ampl.py` |
| [Entur MCP servers (Journey Planner](https://api.entur.io/journey-planner-mcp/v1/mcp) | open (credit Source: Entur AS) | candidate | laptop | next | No-auth MCP endpoints (also https://api.entur.io/transit-data/v1beta/mcp): add as Claude connectors for live trip, departure and NeTEx lookups. |
| [QGIS MCP](https://github.com/jjsantos01/qgis_mcp) | check | candidate | laptop | next | Claude drives QGIS: inspect Kartverket depth and Sodir layers before packaging a world. |
| [BlenderMCP](https://github.com/ahujasid/blender-mcp) | MIT | candidate | laptop | later | Claude drives Blender on your machine (scene setup, materials, Poly Haven assets). |
| [OpenStreetMap MCP server](https://github.com/jagan-shanmugam/open-streetmap-mcp) | MIT | watch | laptop | later | Geocoding and Overpass queries from Claude (ports, bases, heliports). |
| [Rhino MCP (your existing setup)](https://github.com/Astheno-sphere/claude-mcp-servers) | check | watch | laptop | later | Already connected for the Molde/Kristiansund model; Grasshopper stills if wanted. |

## skills

_Claude Code skills that encode know-how_

| Tool | Licence | Status | Runs | Priority | Role |
|---|---|---|---|---|---|
| [computational_Logistics skills](https://github.com/Astheno-sphere/computational_Logistics/tree/main/skills) | MIT | tested | here | now | Sister repo: visual-narrative house style, vrp-solve cross-check pattern, knowledge-bank catalog of 1,800+ skills. Evidence: `skills/opt-model/SKILL.md` |
| [GSAP AI skills](https://github.com/greensock/gsap-skills) | MIT | candidate | here | next | Official agent skills for correct GSAP timelines; install with npx skills add when writing new card templates. |
| [HyperFrames skills](https://github.com/heygen-com/hyperframes) | Apache-2.0 | candidate | here | next | Core skills (/hyperframes, /hyperframes-cli, /hyperframes-registry, /media-use): render contract, registry blocks (data charts), motion references. |
| [remotion-dev/skills (remotion-best-practices)](https://github.com/remotion-dev/skills) | check | candidate | here | next | Frame-driven animation rules and a maps module for Remotion. |
| [SimPy skill (k-dense-ai/scientific-agent-skills)](https://github.com/k-dense-ai/scientific-agent-skills) | check | candidate | here | next | SimPy patterns (resources, containers, stores) for new process models. |
| [anthropics/skills (frontend-design](https://github.com/anthropics/skills) | check | watch | here | later | Design discipline for the README site and overlays. |

## benchmarks

_Instances and papers to reproduce_

| Tool | Licence | Status | Runs | Priority | Role |
|---|---|---|---|---|---|
| [Crossref REST API](https://api.crossref.org) | check | wired | actions | now | DOI metadata for the feed; not yet run live. Evidence: `offsim/feed/sources.py` `tests/test_feed.py` |
| [OpenAlex works API](https://api.openalex.org) | CC0-1.0 | wired | actions | now | Paper feed (L6): search, author filters, abstracts; not yet run live. Evidence: `offsim/feed/sources.py` `tests/test_feed.py` `.github/workflows/papers.yml` |
| [pdfplumber](https://github.com/jsvine/pdfplumber) | MIT | tested | here | now | Paper PDF -> page text + ruled tables -> page-referenced evidence for paper-extract (offsim paper). Evidence: `offsim/intake/paper.py` `tests/test_intake.py` `requirements-intake.txt` |
| [arXiv API](https://info.arxiv.org/help/api/index.html) | check | wired | actions | next | Preprints for the feed; not yet run live. Evidence: `offsim/feed/sources.py` `tests/test_feed.py` |
| [GROBID](https://github.com/kermitt2/grobid) | Apache-2.0 | candidate | actions | next | Structured paper parsing (sections, tables, references) as a Docker service on Actions; better than regex for intake. |
| [Nafstad et al. 2020, offshore helicopter flight scheduling (C&OR, CC BY)](https://ntnuopen.ntnu.no/ntnu-xmlui/handle/11250/2722282) | CC-BY-4.0 | candidate | here | next | Norwegian shelf, heterogeneous fleet, multi-depot, multi-trip, synchronisation: needs OR-Tools CP-SAT or a MIP, not PyVRP alone. |
| [NVA (Norwegian research archive) API](https://api.nva.unit.no) | check | wired | actions | next | Norwegian publications incl. HiMolde; field names unverified live. Evidence: `offsim/feed/sources.py` `tests/test_feed.py` |
| [vrplib](https://github.com/PyVRP/VRPLIB) | check | candidate | here | next | Read/write VRPLIB and Solomon instances; regression-test the adapter on known optima. |
| [Lubnina & Kochetov 2024, periodic pickup-delivery helicopter routing (YUJOR)](https://yujor.fon.bg.ac.rs/index.php/yujor/article/view/1297) | check | watch | here | later | VNS with split demands; reports 5-10% cost reduction. |
| [MIRPLib.jl](https://github.com/rafaelmartinelli/MIRPLib.jl) | MIT | watch | laptop | later | Maritime inventory routing instances (Julia). |
| [OCRmyPDF (Tesseract)](https://github.com/ocrmypdf/OCRmyPDF) | MPL-2.0 | candidate | actions | later | Text layer for scanned papers before intake. |
| [pypdf](https://github.com/py-pdf/pypdf) | BSD-3-Clause | installed | here | later | Declared, not yet called: PDF metadata and page splitting fallback for offsim/intake/paper.py (its docstring names it); pdfplumber does the extraction today. Evidence: `requirements-intake.txt` |
