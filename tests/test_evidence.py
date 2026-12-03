"""Evidence form inspector (offsim/cinema/evidence.py, rules.EVIDENCE)."""
import copy
import pytest

from offsim.cinema.evidence import evidence_plan

GOOD = {
    "type": "map", "form": "evidence", "seconds": 8, "template": "ev1",
    "kicker": "Bergen replay", "headline": "Sea state cancels the flights", "accent": "Sea state",
    "finding": "grid A is denser than grid B in every winter",
    "reference": {"kind": "map", "source": "OSM bergen-ncs"},
    "limits": ["replay on assumed positions, one weather point"],
    "method": [{"label": "NORA3 DJF 24 winters", "ref": "report:measured.winters"}, {"label": "limit", "assumption": True}],
    "counters": [{"label": "infeasible days", "ref": "report:measured.infeasible_days"}],
    "restyle": ["satellite", "colour", "oblique", "stripped"],
    "explode": [{"label": "land"}, {"label": "sea"}, {"label": "plan"}],
    "camera": {}, "palette": {"ground": "#000", "accent": "#fa0", "comparison": "#58a"},
}


def sb(*shots):
    return {"shots": [copy.deepcopy(s) for s in shots]}


def test_good_shot_passes_and_non_evidence_ignored():
    assert evidence_plan(sb(GOOD, {"type": "card", "seconds": 3})) == []


def test_missing_reference_and_limits_refused():
    bad = {k: v for k, v in GOOD.items() if k not in ("reference", "limits")}
    msgs = evidence_plan(sb(bad))
    assert any("missing 'reference'" in m for m in msgs) and any("missing 'limits'" in m for m in msgs)


def test_method_item_without_ref_refused():
    bad = copy.deepcopy(GOOD); bad["method"] = [{"label": "x"}, {"label": "y", "ref": "typed 3.6"}]
    assert sum("needs a 'report:' ref" in m for m in evidence_plan(sb(bad))) == 2


def test_camera_must_be_locked():
    bad = copy.deepcopy(GOOD); bad["camera"] = {"zoom": 0.2}
    assert any("camera must be locked" in m for m in evidence_plan(sb(bad)))


def test_counters_headline_finding_limits_of_words():
    bad = copy.deepcopy(GOOD)
    bad["counters"] = [{"ref": "report:a"}] * 4
    bad["headline"] = "A very long headline that goes on for far too many words"
    bad["finding"] = "word " * 15
    msgs = evidence_plan(sb(bad))
    assert any("counters vs max" in m for m in msgs) and any("headline has" in m for m in msgs) and any("finding has" in m for m in msgs)


def test_two_templates_in_one_film_refused():
    other = copy.deepcopy(GOOD); other["template"] = "ev2"
    assert any("templates" in m for m in evidence_plan(sb(GOOD, other)))


def test_restyle_and_explode_bounds_and_palette_roles():
    bad = copy.deepcopy(GOOD); bad["restyle"] = ["a", "b"]; bad["explode"] = [{"label": "x"}]; bad["palette"] = {"ground": 1, "accent": 2}
    msgs = evidence_plan(sb(bad))
    assert any("restyle has" in m for m in msgs) and any("explode needs" in m for m in msgs) and any("palette roles" in m for m in msgs)


def test_renderer_draws_good_shot_and_refuses_bad(tmp_path):
    import pytest
    from offsim.motion.evidence import render_evidence
    shot = copy.deepcopy(GOOD); shot.update({"kicker": "Kick", "body": "Short body.", "source": "src", "handle": "@h"})
    img = render_evidence(shot, {"report:measured.infeasible_days": "172"}, None, "amber-black", draft="Draft")
    assert img.size == (1080, 1350)
    with pytest.raises(KeyError):
        render_evidence(shot, {}, None, draft="Draft")        # a counter with no resolved value never renders
    bad = copy.deepcopy(shot); bad["limits"] = []
    with pytest.raises(ValueError, match="limit"):            # stamped, so the limits rule is the one that fires, not the placeholder rule
        render_evidence(bad, {"report:measured.infeasible_days": "1"}, None, draft="Draft")


def test_placeholder_panel_only_on_a_stamped_draft():
    """The pixel gate cannot see an empty frame: hatching satisfies the edge floor. So the renderer refuses, not the gate."""
    import pytest
    from PIL import Image
    from offsim.motion.evidence import render_evidence
    shot = copy.deepcopy(GOOD); shot.update({"kicker": "Kick", "body": "Short body.", "source": "src", "handle": "@h"})
    vals = {"report:measured.infeasible_days": "172"}
    with pytest.raises(ValueError, match="placeholder"):
        render_evidence(shot, vals, None, "amber-black")                                    # no stamp, no images
    with pytest.raises(ValueError, match="placeholder"):
        render_evidence(shot, vals, {"reference": Image.new("RGB", (900, 300), (80, 80, 80))}, "amber-black")   # one panel still missing
    full = {"reference": Image.new("RGB", (900, 300), (80, 80, 80)), "result": Image.new("RGB", (900, 300), (60, 60, 60))}
    assert render_evidence(shot, vals, full, "amber-black").size == (1080, 1350)             # both panels present: no stamp needed
    assert render_evidence(shot, vals, None, "amber-black", draft="Draft").size == (1080, 1350)   # a stamped draft may show placeholders


def test_every_palette_has_the_same_keys():
    from offsim.cinema.look import PALETTES
    keys = set(PALETTES["amber-black"])
    for name, pal in PALETTES.items():
        if name != "section-plan":
            assert set(pal) == keys, name


def test_story_check_and_render_evidence_shot(tmp_path):
    from offsim.motion import evidence, story
    report = {"gates": {}, "status": "x", "measured": {"infeasible_days": 172, "winters": 24}}
    shot = copy.deepcopy(GOOD); shot.update({"type": "evidence", "kicker": "K", "body": "b", "source": "s", "handle": "@h",
                                             "palette_name": "amber-black"})
    shot.pop("form"); shot["palette"] = None; del shot["palette"]
    shot["method"] = [{"label": "w", "ref": "report:measured.winters"}, {"label": "a", "assumption": True}]
    draft_report = {**report, "reportable": False}
    assert evidence.problems(shot, draft_report, story.resolve, story.ROOT) == []              # a draft report may have placeholders
    assert any("placeholder" in p for p in evidence.problems(shot, report, story.resolve, story.ROOT))   # a reportable one may not
    bad = copy.deepcopy(shot); bad["counters"] = [{"label": "x", "ref": "report:measured.nope"}]
    assert any("does not resolve" in p for p in evidence.problems(bad, draft_report, story.resolve, story.ROOT))
    out = evidence.render_evidence_shot({**shot, "seconds": 2.6}, {}, tmp_path / "e.mp4", 10, draft_report, story.resolve, story.ROOT,
                                        size=(540, 675), draft="DRAFT")
    assert out.exists() and out.stat().st_size > 1000
    # with both images on disk the reportable report passes and the frame needs no stamp
    from PIL import Image
    for k in ("reference", "result"):
        Image.new("RGB", (900, 300), (70, 70, 70)).save(tmp_path / f"{k}.png")
    full = copy.deepcopy(shot); full["reference"]["image"] = str(tmp_path / "reference.png"); full.setdefault("result", {})["image"] = str(tmp_path / "result.png")
    assert evidence.problems(full, report, story.resolve, story.ROOT) == []
    out2 = evidence.render_evidence_shot({**full, "seconds": 2.0}, {}, tmp_path / "f.mp4", 10, report, story.resolve, story.ROOT, size=(540, 675))
    assert out2.exists() and out2.stat().st_size > 1000


def _demo_shot():
    return {"form": "evidence", "reference": {"kind": "map", "label": "Bergen", "ref": "report:draft.world", "source": "Kartverket"},
            "result": {"label": "REPLAY", "ref": "report:draft.grid"}, "finding": "weather closes 11 percent of days",
            "kicker": "NORA3 REPLAY", "headline": "Weather closes one day in nine", "accent": "one day",
            "body": "Twenty-four winters replayed.", "limits": ["not the paper's own result"],
            "method": [{"label": "NORA3 DJF", "ref": "report:draft.limits_src"}, {"label": "fitted", "assumption": True}],
            "template": "evidence-v1", "counters": [{"label": "infeasible days", "ref": "report:x", "fmt": "{:.0f}"}],
            "source": "Gribkovskaia and Slettemark 2025", "handle": "@arshad"}


def test_counter_font_is_tabular_and_inter_is_not():
    """Why the counter is not set in Inter: a ticking counter in a proportional face moves sideways as the digits change."""
    from offsim.cinema.draw import Canvas
    from offsim.motion import evidence as ev
    cv = Canvas(64, 64, None, ss=1)
    vals = ("000", "111", "172", "888")
    assert len({round(cv.measure(v, ev.FONT_N, ev.S_DISPLAY), 3) for v in vals}) == 1
    assert len({round(cv.measure(v, ev.FONT, ev.S_DISPLAY), 3) for v in vals}) > 1


def test_oklch_muted_base_rule_measures_every_palette():
    """AB1 (muted base, emissive data) as a number. grey-red-chip is kept failing on purpose: a mid grey ground with a red
    accent separates by chroma alone, so it dies in greyscale and for colour-blind viewers. Never tune the floor to pass it."""
    from offsim.cinema import visual_gate as vg
    from offsim.cinema.look import PALETTES
    s = vg.GATE_SPEC["ground_accent"]

    def ok(name):
        g = vg.ground_accent_stats({"palette_name": name})
        return g["dl"] >= s["min_dl"] and g["accent_c"] >= s["min_accent_c"] and g["ground_c"] <= s["max_ground_c"]

    assert ok("amber-black") and ok("section-plan") and ok("paper-oxblood")
    assert not ok("grey-red-chip")
    assert set(PALETTES) >= {"amber-black", "section-plan"}


def test_gate_judges_a_frame_against_its_own_palette():
    """The gate's default palette_name is section-plan; an amber-black frame judged against it reads as 94% off-palette and as
    ink flooding the safe margin, because ink is defined as pixels off the declared grounds."""
    from offsim.cinema import visual_gate as vg
    from offsim.motion import evidence as ev
    img, (ok, why, rep) = ev.render_gated(_demo_shot(), {"report:x": "172"}, None, "amber-black", draft="DRAFT")
    assert ok, why
    wrong = vg.inspect(img, {"palette_name": "section-plan"})
    assert not vg.passes(wrong, strict=False)[0]


def test_non_draft_frame_is_refused_on_a_hard_failure():
    from offsim.motion import evidence as ev
    from PIL import Image
    full = {"reference": Image.new("RGB", (900, 300), (80, 80, 80)), "result": Image.new("RGB", (900, 300), (60, 60, 60))}
    with pytest.raises(ValueError, match="visual gate"):          # panels present, so it is the gate that refuses, not the placeholder rule
        ev.render_gated(_demo_shot(), {"report:x": "172"}, full, "grey-red-chip", draft=None)


def test_template_holds_to_one_type_scale():
    from offsim.cinema import visual_gate as vg
    from offsim.motion import evidence as ev
    with vg.capture_text() as texts:
        ev.render_evidence(_demo_shot(), {"report:x": "172"}, None, "amber-black", draft="DRAFT")
    sizes = {round(float(t["size"]), 1) for t in texts if t.get("size")}
    assert len(sizes - {float(ev.S_METHOD)}) <= 4, sizes
