"""tools/irina_draft_shots.py: every draft shot passes the visual gate in its own palette, carries the DRAFT stamp, and draws its
numbers from the stress-test files (the unit chart draws exactly as many squares as cancelled flights)."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import irina_draft_shots as ids  # noqa: E402

from offsim.cinema import look  # noqa: E402
from offsim.cinema import visual_gate as vg  # noqa: E402
from offsim.motion.evidence import gate  # noqa: E402

pytestmark = pytest.mark.skipif(not (ids.P / "stress-test-A.json").exists(), reason="stress-test files not present")


def test_every_draft_shot_passes_the_gate_in_its_palette_and_is_stamped():
    pal, data = look.PALETTES["amber-black"], ids.load()
    makers = {"4": lambda: ids.shot4(pal), "5": lambda: ids.shot5(pal, data["A"], 24), "6": lambda: ids.shot6(pal, data),
              "7": lambda: ids.shot7(pal, data["A"]), "9": lambda: ids.shot9(pal)}
    for name, fn in makers.items():
        with vg.capture_text() as texts:
            img = fn()
        ok, why, _ = gate(img, "amber-black", texts)
        assert ok, (name, why)
        assert any("NOT REPORTABLE" in str(t["text"]) for t in texts), f"shot {name} carries no DRAFT stamp"


def test_cause_counts_come_from_the_file_and_sum_to_the_cancelled_flights():
    data = ids.load()
    for k in ("A", "B", "orig"):
        c = ids.causes(data[k]["wins"])
        assert sum(c.values()) == sum(w["flights_cancelled"] for w in data[k]["wins"])
    assert ids.causes(data["A"]["wins"]) == {"hs": 185, "wind": 22, "both": 3}
