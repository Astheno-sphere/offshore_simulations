"""Regression cases for malformed simulation results: gate 3 must fail closed."""
import json

import numpy as np
import pandas as pd
import pytest
from shapely.geometry import Polygon

from offsim.contract import EARTH_R, compare_to_paper, haversine_m, kpis, validate


def trajectory():
    return pd.DataFrame({
        "agent_id": ["A", "A"], "t": [0.0, 3600.0],
        "lon": [5.0, 5.0], "lat": [60.0, 60.01],
        "state": ["sail", "idle"], "load": [1.0, 0.0],
        "alt_m": [0.0, 0.0],
    })


def agents():
    return pd.DataFrame({
        "agent_id": ["A"], "vmax_mps": [8.0],
        "capacity": [2.0], "domain": ["sea"],
    })


@pytest.mark.parametrize("bad", [
    pd.DataFrame(),
    trajectory().iloc[:0],
    trajectory().drop(columns="lat"),
    pd.concat([trajectory(), trajectory()[["agent_id"]]], axis=1),
    None,
])
def test_malformed_or_empty_trajectory_is_not_evidence(bad):
    assert not validate(bad, agents()).ok
    with pytest.raises(ValueError, match="contract"):
        kpis(bad)


@pytest.mark.parametrize("column,value", [
    ("lon", float("inf")), ("lon", 360.0), ("lon", -180.01),
    ("lat", -90.01), ("lat", 99.0), ("lat", np.nan),
    ("t", np.inf), ("t", -1.0), ("t", "3600"), ("t", True),
    ("alt_m", np.nan), ("alt_m", float("-inf")), ("alt_m", "100"),
    ("load", np.inf), ("load", np.nan), ("load", -2.0),
    ("agent_id", None), ("agent_id", 123), ("agent_id", "  "),
    ("state", None), ("state", "swim"),
])
def test_invalid_sample_fails_before_geometry_and_kpis(column, value):
    bad = trajectory()
    bad[column] = bad[column].astype(object)
    bad.at[1, column] = value
    result = validate(bad, agents())
    assert not result.ok, result
    with pytest.raises(ValueError, match="contract"):
        kpis(bad)


@pytest.mark.parametrize("bad", [
    None, pd.DataFrame(), agents().iloc[:0], agents().drop(columns="vmax_mps"),
    pd.concat([agents(), agents()], ignore_index=True),
    agents().assign(agent_id=""), agents().assign(agent_id=None),
    agents().assign(agent_id="B"),
    pd.concat([agents(), agents().assign(agent_id="B")], ignore_index=True),
    agents().assign(vmax_mps=np.nan), agents().assign(vmax_mps=np.inf),
    agents().assign(vmax_mps=-1), agents().assign(vmax_mps=True),
    agents().assign(vmax_mps="8"), agents().assign(capacity=np.inf),
    agents().assign(capacity=-1), agents().assign(capacity="8"),
    agents().assign(domain="space"), agents().assign(domain=None),
])
def test_bad_agent_schema_cannot_bypass_contract(bad):
    assert not validate(trajectory(), bad).ok


def test_unknown_optional_capacity_and_simultaneous_state_changes_remain_valid():
    # State transitions can share timestamp/location; this is how SimPy emits events.
    traj = pd.concat([trajectory().iloc[[0]].assign(state="load"),
                      trajectory()], ignore_index=True)
    report = validate(traj, agents().assign(capacity=np.nan))
    assert report.ok, report
    assert kpis(traj)["distance_km"] == pytest.approx(1.112, rel=0.01)
    # Optional metadata remains optional; no extra constraints are invented.
    assert validate(traj.drop(columns=["load", "alt_m"]),
                    agents().drop(columns=["capacity", "domain"])).ok


def test_backwards_time_detected_even_with_unsigned_storage():
    traj = trajectory().assign(t=pd.Series([100, 0], dtype="uint64"))
    assert any(kind == "time" for kind, _, _ in validate(traj, agents()).violations)
    with pytest.raises(ValueError, match="time goes backwards"):
        kpis(traj)


@pytest.mark.parametrize("kwargs", [
    {"speed_tol": np.inf}, {"speed_tol": np.nan}, {"speed_tol": -1},
    {"still_m": np.inf}, {"still_m": -1}, {"still_m": True},
])
def test_invalid_tolerance_does_not_disable_physics(kwargs):
    assert not validate(trajectory(), agents(), **kwargs).ok


def test_invalid_land_geometry_fails_closed():
    invalid = Polygon([(0, 0), (1, 1), (1, 0), (0, 1), (0, 0)])
    assert not invalid.is_valid
    assert not validate(trajectory(), agents(), land=invalid).ok
    assert not validate(trajectory(), agents(), land="not a geometry").ok


def test_haversine_stable_at_antipodes_and_across_dateline():
    assert haversine_m(10.0, 20.0, -170.0, -20.0) == pytest.approx(np.pi * EARTH_R)
    assert haversine_m(179.9, 0.0, -179.9, 0.0) == pytest.approx(22_239.016, rel=1e-5)


@pytest.mark.parametrize("measured,reported", [
    (float("inf"), {"value": 1.0}),
    (float("nan"), {"value": 1.0}),
    (None, {"value": 1.0}),
    (True, {"value": 1.0}),
    ("1.0", {"value": 1.0}),
    (1.0, {"value": float("inf")}),
    (1.0, {"value": 1.0, "rel_tol": float("inf")}),
    (1.0, {"value": 1.0, "rel_tol": -1.0}),
    (1.0, {}),
    (1.0, None),
    (1e308, {"value": -1e308}),
])
def test_invalid_paper_comparison_is_failed_and_json_serializable(measured, reported):
    comparison = compare_to_paper({"x": measured}, {"x": reported})
    assert not comparison["pass"].iloc[0]
    json.dumps(comparison.to_dict("records"), allow_nan=False)


def test_stale_or_constructed_report_cannot_render_invalid_trajectory():
    from offsim.contract import Report
    from offsim.scene import build_scene

    ag = agents().assign(cls="psv")
    original = trajectory()
    report = validate(original, ag)
    assert report.ok
    invalid = original.assign(lat=95.0)
    for previous in (report, Report()):
        with pytest.raises(ValueError, match="invalid trajectory"):
            build_scene(invalid, ag, previous, camera={}, overlay={})
    scene = build_scene(original, ag, report, camera={}, overlay={})
    assert scene["agents"][0]["id"] == "A"


def test_visual_copy_preserves_event_grid_altitude_and_measured_offset():
    from offsim.scene import build_scene
    from offsim.cinema.vessel import display_agents

    ag = agents().assign(cls="psv")
    tr = trajectory()
    rep = validate(tr, ag)
    display = display_agents(tr, ag, dt_s=60)
    display["max_offset_m"] = -999  # reported value is untrusted; scene remeasures
    scene = build_scene(tr, ag, rep, camera={}, overlay={}, display=display)
    assert 0 <= scene["display_max_offset_m"] <= 25
    assert scene["agents"][0]["ts"][0] == 0
    assert scene["agents"][0]["ts"][-1] == 3600


@pytest.mark.parametrize("mutation", [
    lambda d: d.update(path=[[5, 60, 0], [5, 60.1, 0]]),  # exceeds 25 m
    lambda d: d.update(path=[[5, 60, 0], [5, 60.01, 500]]),  # invented altitude
    lambda d: d.update(path=[[5, 60, 0], [5, float("nan"), 0]]),
    lambda d: d.update(ts=[10000, 11000]),  # disjoint grid once yielded offset zero
    lambda d: d.update(ts=[0, 0]),
    lambda d: d.update(ts=["0", "3600"]),
    lambda d: d.update(states=["idle", "idle"]),
    lambda d: d.update(heading=[0, float("inf")]),
    lambda d: d.update(roll=[1]),
])
def test_untrusted_cosmetic_copy_cannot_hide_invalid_motion(mutation):
    from offsim.scene import build_scene

    ag = agents().assign(cls="psv")
    tr = trajectory()
    display = {"A": {"path": [[5, 60, 0], [5, 60.01, 0]],
                     "ts": [0, 3600], "states": ["sail", "idle"]}, "max_offset_m": 0}
    mutation(display["A"])
    with pytest.raises(ValueError, match="display"):
        build_scene(tr, ag, validate(tr, ag), camera={}, overlay={}, display=display)


def test_pipeline_reports_malformed_trajectory_as_failed_gate(tmp_path, monkeypatch):
    import yaml
    from offsim import pipeline
    from offsim.engines import get_engine
    from conftest import ROOT

    scenario = yaml.safe_load((ROOT / "offsim/papers/demo-oslofjord-supply/scenario.yaml").read_text())
    scenario["world"] = "none"
    path = tmp_path / "scenario.yaml"
    path.write_text(yaml.safe_dump(scenario))
    cls = type(get_engine("replay"))
    real = cls.simulate

    def malformed(self, *args, **kwargs):
        res = real(self, *args, **kwargs)
        res.traj.loc[res.traj.index[0], "lat"] = 99.0
        return res

    monkeypatch.setattr(cls, "simulate", malformed)
    out = tmp_path / "result"
    result = pipeline.run(path, out, seconds=1)
    assert result["status"] == "stopped at gate 2_replay_equals_plan"
    assert not result["gates"]["2_replay_equals_plan"]["pass"]
    assert "invalid_trajectory" in result["gates"]["2_replay_equals_plan"]["detail"]
    assert not (out / "trajectory.csv").exists()
