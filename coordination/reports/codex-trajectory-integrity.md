# Trajectory integrity and cinematic boundary

- Base main: `83922f293d4ac2a896160f91270a00f913cb8f57`.
- Candidate scope: narrow validation, pipeline and scene changes (not a rewrite of engines), adversarial regression tests, corresponding README, architecture and guard documentation.
- Recovered prior uncommitted contract and pipeline hardening; checked all existing local tracked blobs against the pinned tree. Added a scene-side revalidation and independently validated optional cinematic display tracks, including the original time grid, endpoint, state and altitude consistency and recalculation of sampled horizontal offset. Visual interpolation never replaces canonical trajectory data for KPIs.
- Tests: final focused run 136 passed and 3 skipped; new adversarial suite 78 passed. Broad local suite started but incomplete at packaging. No external world data fetched; no new physical model calibration or enterprise readiness claim.
- Acceptance: complete full CI, review draft and test optional integrations before merge. The offset check compares combined sampled time grids; not a global geodesic/physical trajectory certificate. A report is a mutable Python object, not cryptographic provenance.
