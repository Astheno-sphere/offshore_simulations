"""Irina film re-cut (Option A: cut inside the beat) — reproduce the timing model
through the repo's own gate.

The storyboard `storyboard.film-recut.yaml` (15 shots, 70.0 s) is the machine
board for the SHOTBOOK re-cut. This test loads it and runs
`offsim.cinema.camera.shot_plan` on it — the same inspector `story.check`
runs — so a re-cut that violates the camera rules fails here, before any render.

why: the re-cut exists because the beat-length test (2026-12-08) found the
9-shot board averaging 7 s/shot against a measured explanatory beat of
1.7-2.0 s, with dead hold in shots 3, 4, 6, 7. Option A was Arshad's pick:
cut inside the beat at events the SHOTBOOK already names. No rule changed:
every re-cut shot is >= CAMERA shot_min_s (2.5 s).
"""
from pathlib import Path

import yaml

from offsim.cinema.camera import shot_plan
from offsim.cinema.rules import CAMERA

HERE = Path(__file__).resolve().parent.parent
BOARD = HERE / "offsim/papers/irinagribkovskaia-2025-tactical-helicopter/storyboard.film-recut.yaml"
VIEWPORT = (1080, 1350)  # 4:5 vertical


def _load():
    return yaml.safe_load(BOARD.read_text())


def test_recut_board_passes_shot_plan():
    sb = _load()
    assert shot_plan(sb, VIEWPORT) == []


def test_recut_timing_sums_to_70s_in_15_shots():
    sb = _load()
    shots = sb["shots"]
    assert len(shots) == 15
    total = sum(float(s["seconds"]) for s in shots)
    assert total == 70.0
    assert all(float(s["seconds"]) >= CAMERA["shot_min_s"] for s in shots)
    assert min(float(s["seconds"]) for s in shots) == 3.0


def test_cuts_fall_on_the_documented_events():
    """Shot boundaries (film seconds) must be exactly the cut points the
    beat-length test named: ring 3 (8 s), match + settle in the plan beat
    (16 s, 23 s), source line (29 s), third grid (50 s), wind segment (59 s)."""
    sb = _load()
    starts, acc = [], 0.0
    for s in sb["shots"]:
        starts.append(acc)
        acc += float(s["seconds"])
    for cut in (8.0, 16.0, 23.0, 29.0, 50.0, 59.0):
        assert cut in starts


def test_mechanism_shots_stay_uncut():
    """Shots 5 (grid build, 14 s) and 8 (five 0.9 s lines, 5 s) are the two
    beats the test passed as-is; the re-cut must not have split them."""
    sb = _load()
    shots = sb["shots"]
    assert float(shots[8]["seconds"]) == 14.0  # THE GRID
    assert float(shots[13]["seconds"]) == 5.0  # Direction
    assert float(shots[0]["seconds"]) == 5.0   # Hook, uncut
    assert float(shots[14]["seconds"]) == 3.0  # End card, uncut
