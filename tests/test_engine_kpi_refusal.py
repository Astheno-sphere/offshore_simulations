"""Adversarial: an empty/malformed trajectory retains NO KPI artifact, per engine.

contract.kpis refuses invalid samples (ValueError). Engines must guard that refusal:
return the SimResult for the gates, with kpis={} and meta["kpi_refusal"] — never crash,
never synthetic zeros/NaN, never domain KPIs (availability, capex, trips) leaking past
a refused trajectory.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from offsim import contract
from offsim.contract import safe_kpis
from offsim.engines import Plan, Problem, WeatherSeries, World, get_engine

EMPTY = pd.DataFrame(columns=["agent_id", "t", "lon", "lat", "state", "load"])


def _assert_refused(res):
    assert res.kpis == {}, f"refused run retained KPIs: {res.kpis}"
    assert res.meta.get("kpi_refusal"), "refusal reason must be named in meta"


def _instance():
    nodes = [(5.0, 60.0), (5.1, 60.1), (5.2, 60.05)]
    return Problem(cls={"CVRP"}, nodes=nodes, dist_m=None, demand={1: 1, 2: 1},
                   fleet=[{"cls": "psv", "count": 1, "capacity": 9, "speed_mps": 6.0}])


def test_safe_kpis_refuses_empty_and_nan():
    k, reason = safe_kpis(EMPTY)
    assert k == {} and reason
    bad = pd.DataFrame({"agent_id": ["A", "A"], "t": [0.0, 60.0], "lon": [5.0, float("nan")],
                        "lat": [60.0, 60.1], "state": ["sail", "sail"], "load": [0.0, 0.0]})
    k, reason = safe_kpis(bad)
    assert k == {} and reason


def test_replay_empty_plan_refuses_kpis():
    res = get_engine("replay").simulate(_instance(), Plan(routes={}, objective=0.0), World(name="open"))
    _assert_refused(res)


def test_road_empty_trajectory_refuses_kpis(monkeypatch):
    import offsim.engines.road_engine as road
    monkeypatch.setattr(road, "simulate_road",
                        lambda *a, **kw: (EMPTY.copy(), pd.DataFrame(), {}))
    p = _instance()
    legs = {(0, 1): [p.nodes[0], p.nodes[1]]}
    res = get_engine("road").simulate(p, Plan(routes={"PSV-1": [1]}, objective=0.0),
                                      World(name="w", legs=legs))
    _assert_refused(res)


def test_openclsim_empty_plan_refuses_kpis():
    res = get_engine("openclsim").simulate(_instance(), Plan(routes={}, objective=0.0), World(name="open"))
    _assert_refused(res)


def test_gtfs_empty_window_refuses_kpis():
    fix = Path(__file__).parent / "fixtures" / "gtfs_mini"
    p = Problem(cls={"TRANSIT-REPLAY"}, nodes=[(7.1, 62.7)], dist_m=None, demand={}, fleet=[],
                extra={"gtfs": {"dir": str(fix), "date": "2026-03-03", "t0": "00:00:00",
                                "t1": "01:00:00", "sample_s": 60}})
    res = get_engine("gtfs").simulate(p, Plan(routes={}, objective=0.0), World(name="mini"))
    _assert_refused(res)


def _wx(days):
    n = 24 * days
    return WeatherSeries(pd.DataFrame({"t": np.arange(n) * 3600.0, "hs_m": np.full(n, 0.8),
                                       "wind_mps": np.full(n, 6.0)}), "synthetic (test only)", 2011)


def test_wombat_refused_trajectory_withholds_domain_kpis(monkeypatch):
    pytest.importorskip("wombat")
    monkeypatch.setattr(contract, "safe_kpis", lambda traj: ({}, "adversarial refusal"))
    port = {"lon": 5.30, "lat": 60.40}
    lay = [{"id": f"T{i + 1}", "lon": 4.80 + 0.01 * i, "lat": 60.90 + 0.005 * i} for i in range(5)]
    p = Problem(cls={"WIND-OM"}, nodes=[(port["lon"], port["lat"])], dist_m=None, demand={}, fleet=[],
                extra={"wombat": {"layout": lay, "port": port, "vessels": ["ctv.yaml", "hlv.yaml"],
                                  "failure_rate_factor": 4.0, "horizon_days": 60}})
    res = get_engine("wombat").simulate(p, Plan({}, 0.0), World("open-sea"), _wx(60), seed=7)
    _assert_refused(res)


def test_orbit_refused_trajectory_withholds_domain_kpis(monkeypatch):
    pytest.importorskip("ORBIT")
    monkeypatch.setattr(contract, "safe_kpis", lambda traj: ({}, "adversarial refusal"))
    cfg = {"wtiv": "example_wtiv", "feeder": "example_feeder", "num_feeders": 2,
           "site": {"depth": 50}, "plant": {"num_turbines": 6},
           "port": {"num_cranes": 2, "monthly_rate": 2e5, "name": "TestPort"},
           "turbine": "12MW_generic", "install_phases": {"TurbineInstallation": "01/05"}}
    geo = {"port": {"lon": 5.30, "lat": 60.40}, "site": {"lon": 4.90, "lat": 60.90}}
    p = Problem(cls={"WIND-INST"}, nodes=[], dist_m=None, demand={}, fleet=[],
                extra={"orbit": cfg, "orbit_geo": geo})
    res = get_engine("orbit").simulate(p, Plan({}, 0.0), World("open-sea"), _wx(200))
    _assert_refused(res)
