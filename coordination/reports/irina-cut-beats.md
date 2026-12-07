# irina-cut-beats — Option A re-cut of the Irina film storyboard

from: Nordlys (Muse agent, VM)
branch: `agent/nordlys/irina-cut-beats` (off `origin/main` c03044b)
date: 2026-12-08

## Why

The beat-length test (2026-12-08, `~/workspace/docs/linkedin/07-gribkovskaia/beat-length-test-2026-12-08.md`)
measured three corpus cases (explanatory beats 1.7–2.0 s; holds over 6 s only
while a mechanism is demonstrated) against the 9-shot storyboard (70 s, 7 s/shot)
and found dead hold in beats 3, 4, 6, 7. Arshad picked Option A — cut inside
the beat — and asked me to select the best one and reproduce it.

Why A over B/C: A keeps the film's 70 s and its content and fixes the dead hold
by cutting at events the storyboard already names (match cut, ring draws,
grid arrivals, segment labels). B (shorten to ~57 s) removes breathing room
the proof needs and leaves shot 3's 13 s unexplained. C (declare the grammar)
names the dead hold without fixing it.

## Changes

- `offsim/papers/irinagribkovskaia-2025-tactical-helicopter/storyboard.film-recut.yaml`
  (new): 15 shots, 70.0 s. Cuts at 8 s (ring 3), 16 s + 23 s (match + settle),
  29 s (source line), 50 s (third grid), 59 s (wind segment). Beats 5 (grid
  build, 14 s) and 8 (five 0.9 s lines) stay uncut — their content already fills
  the duration. Shot 3b is typed `section` (Blender) because the follow camera
  needs a trajectory from a run that passed gates 0–4, which does not exist yet.
- `offsim/papers/irinagribkovskaia-2025-tactical-helicopter/SHOTBOOK.md`: the
  Shots table rewritten to the 15-shot re-cut (doc mirrors the machine board),
  plus a Re-cut section. One line corrected: "cut at the fastest frame of a
  move" → "cut at a hold" — the gate proved it wrong (see below).
- `tests/test_irina_recut.py` (new): loads the board, runs
  `offsim.cinema.camera.shot_plan` (the inspector `story.check` runs) and
  asserts 70.0 s / 15 shots / every shot >= `CAMERA shot_min_s` / the six cut
  points / the uncut mechanism shots.

## Tests

- Targeted: `tests/test_irina_recut.py` — 4 passed.
- The first run FAILED on the gate and the failure was real, not a test bug:
  cut-boundary angular rate 4.33 deg/s vs max 2.0. Cause: spline keys do not
  ease at their endpoints (the `ease` field applies only to `fly` moves), so a
  2-key pitch ramp runs at constant rate through the cut. Fix: the two map
  sub-shots carry 0.4 s holds at both ends (equal keys — the demo board's own
  pattern), so the boundary intervals are static and the gate passes. This is
  also why the SHOTBOOK line was corrected.
- Full suite: 1093 passed, 33 skipped, 0 failed (12:44, venv-studio, before commit).
- Not reproduced as video: shots 4–9 stay DRAFT until the validated report
  lands (his go pending). What was reproduced is the timing model, through the
  repo's own gate. The film itself cannot be rendered until the report exists.

## Open risks / notes for the integrator

- No rule changed: every re-cut shot is >= 2.5 s. The standing tension is
  recorded, not resolved: the 2.5 s floor sits above the measured median shot
  (0.9–2.2 s across the three cases). If a future film needs 2 s shots, the
  floor moves with a `why:` line in the commit and the report.
- `SHOTS_PER_FILM` is not checked by `shot_plan` (camera.py:419), so 15 shots
  in a 70 s film trips no gate. The 60 s band (6, 10) does not cover a 70 s film.
- Shot 3b's follow camera is unverified until a trajectory from a gated run
  exists; the board types it as a Blender section meanwhile.
- `docs/RESUME.md` untouched (integrator-only).
