# OpenMapTiles in offshore_simulations

Date: 2026-12-09

OpenMapTiles is the Worlds v2 `basemap_tiles` layer: Planetiler builds
OpenMapTiles-schema PMTiles from the OSM extract for each world bbox
(Molde, Bergen/Flesland, Oslofjord), rendered in the amber-black grammar
under solver trajectories, ferry/helicopter paths and evidence frames.

- World spec gains optional `basemap_tiles: <place>.pmtiles` beside
  `site_context`; tile archives are generated artefacts, never committed.
- Solver, simulator, trajectory contract and land-crossing gates are
  unchanged. Tiles never decide a route, a sea leg or a number.
- Terrain and bathymetry still join from Kartverket/EMODnet DEM/depth;
  tiles claim no elevation.
- Attribution wherever tiles render:
  © OpenMapTiles © OpenStreetMap contributors.

Shared contract, manifest shape and acceptance gates live in
`docs/MAP_PACKAGE.md`; the executable planner and validator live in
computational_Logistics `skills/openmaptiles`.
