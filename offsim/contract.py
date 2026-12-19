"""The trajectory contract: the one table between simulation and rendering.

Solvers and simulators write it, renderers only read it. Nothing is drawn until `validate` passes, and
no number is narrated unless `compare_to_paper` has checked it against the paper's reported value.

Trajectory rows (one per agent per timestamp, pandas DataFrame):
    agent_id  str     vessel / helicopter / crew id
    t         float   seconds from scenario start
    lon, lat  float   WGS84 degrees
    alt_m     float   metres above sea level (0 for vessels; optional column)
    state     str     one of STATES
    load      float   units on board (optional column)
Agents table (one row per agent):
    agent_id, cls (psv | ferry | helicopter | crew_boat | worker | ...), vmax_mps, capacity, domain ("sea" | "air" | "land")
"""
from __future__ import annotations

from dataclasses import dataclass, field
from numbers import Real

import numpy as np
import pandas as pd

STATES = ("sail", "fly", "drive", "walk", "load", "unload", "wait", "idle", "dp", "charge")
MOVING = {"sail", "fly", "drive", "walk"}
REQUIRED = ("agent_id", "t", "lon", "lat", "state")
EARTH_R = 6_371_008.8


def haversine_m(lon1, lat1, lon2, lat2):
    lon1, lat1, lon2, lat2 = map(np.radians, (lon1, lat1, lon2, lat2))
    a = np.sin((lat2 - lat1) / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2
    # Roundoff near antipodal points can push the theoretical [0, 1] term above 1.
    return 2 * EARTH_R * np.arcsin(np.sqrt(np.clip(a, 0.0, 1.0)))


@dataclass
class Report:
    violations: list = field(default_factory=list)  # (check, agent_id, detail)

    @property
    def ok(self):
        return not self.violations

    def add(self, check, agent, detail):
        self.violations.append((check, agent, detail))

    def __str__(self):
        if self.ok:
            return "contract: OK"
        lines = [f"contract: {len(self.violations)} violation(s)"]
        lines += [f"  [{c}] {a}: {d}" for c, a, d in self.violations[:50]]
        return "\n".join(lines)


def _is_text(value):
    return isinstance(value, str) and bool(value.strip())


def _is_real(value):
    return isinstance(value, Real) and not isinstance(value, (bool, np.bool_))


def _missing_number(value):
    return value is None or value is pd.NA or (_is_real(value) and pd.isna(value))


def _numbers(series, *, missing=False):
    """Return float values only for actual real numeric input, not numeric-looking text.

    Optional unknown capacity is represented by NaN. Required samples may never be
    missing; infinity, booleans and complex values are not physical quantities.
    """
    dtype = series.dtype
    if not (pd.api.types.is_numeric_dtype(dtype) and not
            (pd.api.types.is_bool_dtype(dtype) or pd.api.types.is_complex_dtype(dtype))):
        if not series.map(lambda x: _is_real(x) or (missing and _missing_number(x))).all():
            return None
    try:
        a = series.to_numpy(dtype=float, na_value=np.nan)
    except (TypeError, ValueError, OverflowError):
        return None
    if np.isinf(a).any() or (not missing and np.isnan(a).any()):
        return None
    return a


def _table_shape(r, table, name, required):
    if not isinstance(table, pd.DataFrame):
        r.add("schema", "*", f"{name} must be a pandas DataFrame")
        return False
    if not table.columns.is_unique:
        r.add("schema", "*", f"{name} has duplicate columns")
        return False
    miss = [c for c in required if c not in table.columns]
    if miss:
        r.add("schema", "*", f"{name} missing columns {miss}")
        return False
    if table.empty:
        r.add("schema", "*", f"{name} must contain at least one row")
        return False
    return True


def _trajectory_schema(traj):
    r = Report()
    if not _table_shape(r, traj, "trajectory", REQUIRED):
        return r
    if not traj["agent_id"].map(_is_text).all():
        r.add("schema", "*", "trajectory agent_id must be non-blank text")
    if not (traj["state"].map(_is_text) & traj["state"].isin(STATES)).all():
        r.add("schema", "*", "trajectory contains missing or unknown states")
    for c in ("t", "lon", "lat", "alt_m", "load"):
        if c not in traj.columns:
            continue
        values = _numbers(traj[c])
        if values is None:
            r.add("schema", "*", f"trajectory {c} must contain finite real numbers")
            continue
        if c == "t" and (values < 0).any():
            r.add("time", "*", "time before scenario start is not allowed")
        if c == "lon" and (np.abs(values) > 180).any():
            r.add("schema", "*", "longitude outside WGS84 [-180, 180] degrees")
        if c == "lat" and (np.abs(values) > 90).any():
            r.add("schema", "*", "latitude outside WGS84 [-90, 90] degrees")
        if c == "load" and (values < -1e-9).any():
            r.add("capacity", "*", "negative load is not allowed")
    return r


def _agent_schema(r, agents):
    if not _table_shape(r, agents, "agents", ("agent_id", "vmax_mps")):
        return
    if not agents["agent_id"].map(_is_text).all():
        r.add("schema", "*", "agents agent_id must be non-blank text")
    elif agents["agent_id"].duplicated().any():
        r.add("schema", "*", "agents must contain exactly one row for each agent_id")
    vmax = _numbers(agents["vmax_mps"])
    if vmax is None or (vmax < 0).any():
        r.add("schema", "*", "vmax_mps must contain finite non-negative real numbers")
    if "capacity" in agents:
        capacity = _numbers(agents["capacity"], missing=True)
        if capacity is None or (capacity[~np.isnan(capacity)] < 0).any():
            r.add("schema", "*", "capacity must be finite and non-negative or explicitly unknown")
    if "domain" in agents and not agents["domain"].isin(("sea", "air", "land")).all():
        r.add("schema", "*", "domain must be sea, air or land when provided")


def validate(traj: pd.DataFrame, agents: pd.DataFrame, land=None, speed_tol=0.05, still_m=25.0) -> Report:
    """Check trajectory structure, finite WGS84 inputs, physics and bookkeeping.

    A malformed or empty result fails closed before geometry is evaluated. Each declared
    agent must be represented (even an idle agent may supply one row). Duplicate
    timestamps are allowed for event transitions; movement at zero elapsed time is
    subject to still_m. Speed is horizontal; no vertical-speed model is claimed.
    Unknown optional capacities are permitted, but any supplied load remains finite
    and non-negative. The optional land geometry is checked for sea agents.
    """
    r = _trajectory_schema(traj)
    _agent_schema(r, agents)
    for name, value in (("speed_tol", speed_tol), ("still_m", still_m)):
        number = _finite_number(value)
        if number is None or number < 0:
            r.add("schema", "*", f"{name} must be finite and non-negative")
    if land is not None:
        from shapely.geometry.base import BaseGeometry
        if not isinstance(land, BaseGeometry) or not land.is_valid:
            r.add("schema", "*", "land must be a valid shapely geometry")
    if not r.ok:
        # Do not perform arithmetic or set/group operations on malformed inputs.
        return r
    unknown = sorted(set(traj["agent_id"]) - set(agents["agent_id"]))
    missing = sorted(set(agents["agent_id"]) - set(traj["agent_id"]))
    if unknown:
        r.add("schema", "*", f"agents not in agents table {unknown}")
    if missing:
        r.add("schema", "*", f"declared agents missing from trajectory {missing}")
    if not r.ok:
        return r
    spec = agents.set_index("agent_id")
    for aid, g in traj.groupby("agent_id", sort=False, observed=True):
        a = spec.loc[aid]
        g = g.reset_index(drop=True)
        dt = np.diff(g["t"].to_numpy(dtype=float))
        if (dt < 0).any():
            r.add("time", aid, f"time goes backwards at row {int(np.argmax(dt < 0)) + 1}")
            continue
        d = haversine_m(g["lon"].to_numpy(dtype=float)[:-1], g["lat"].to_numpy(dtype=float)[:-1],
                        g["lon"].to_numpy(dtype=float)[1:], g["lat"].to_numpy(dtype=float)[1:])
        jump = (dt == 0) & (d > still_m)
        if jump.any():
            r.add("teleport", aid, f"{int(jump.sum())} position jump(s) with zero elapsed time")
        with np.errstate(divide="ignore", invalid="ignore", over="ignore"):
            v = np.divide(d, dt, out=np.zeros_like(d), where=dt > 0)
        vmax = float(a["vmax_mps"])
        # Dividing by a small positive dt can overflow even with finite input.
        over = (~np.isfinite(v)) | (v > vmax * (1 + speed_tol))
        if over.any():
            i = int(np.argmax(v))
            r.add("speed", aid, f"{over.sum()} leg(s) above vmax {vmax:.1f} m/s; worst {v[i]:.1f} m/s at t={g['t'][i]:.0f}")
        # A stationary state must not move: the state of the leg is the state at its start.
        still = ~g["state"].iloc[:-1].isin(MOVING).to_numpy() & (d > still_m)
        if still.any():
            i = int(np.argmax(still))
            r.add("state", aid, f"moves {d[i]:.0f} m while '{g['state'][i]}' at t={g['t'][i]:.0f}")
        if "load" in g and "capacity" in a and pd.notna(a.get("capacity")):
            lo, hi = g["load"].min(), g["load"].max()
            if lo < -1e-9 or hi > a["capacity"] + 1e-9:
                r.add("capacity", aid, f"load range [{lo}, {hi}] outside [0, {a['capacity']}]")
        if land is not None and a.get("domain", "sea") == "sea":
            _check_land(r, aid, g, land)
    return r


def _check_land(r, aid, g, land):
    from shapely.geometry import LineString
    from shapely.prepared import prep

    pl = prep(land)
    xy = g[["lon", "lat"]].to_numpy()
    moving = g["state"].isin(MOVING).to_numpy()
    hits = 0
    first = None
    for i in range(len(xy) - 1):
        if not moving[i] or (xy[i] == xy[i + 1]).all():
            continue
        seg = LineString([xy[i], xy[i + 1]])
        # ports sit on the shore: only a leg whose interior enters land is a crossing
        if pl.intersects(seg) and land.intersection(seg).length > 1e-4 * max(seg.length, 1e-9) + 2e-4:
            hits += 1
            first = first if first is not None else float(g["t"][i])
    if hits:
        r.add("land", aid, f"{hits} sea leg(s) cross land; first at t={first:.0f}")


def replay_distance_km(traj: pd.DataFrame) -> float:
    """Unvalidated geometric distance for gate 2 only, not reportable evidence.

    Coordinates and sample structure must be valid. Temporal order and physical
    load are independently checked by gate 3; they cannot change geometric route
    length. No time-based KPI is calculated from a malformed trajectory.
    """
    schema = _trajectory_schema(traj)
    if any(kind == "schema" for kind, _, _ in schema.violations):
        raise ValueError(str(schema))
    d_m = 0.0
    for _, g in traj.groupby("agent_id", sort=False, observed=True):
        lon = g["lon"].to_numpy(dtype=float)
        lat = g["lat"].to_numpy(dtype=float)
        d_m += haversine_m(lon[:-1], lat[:-1], lon[1:], lat[1:]).sum()
    distance = float(d_m / 1000)
    if not np.isfinite(distance):
        raise ValueError("contract: non-finite geometric distance")
    return distance


def kpis(traj: pd.DataFrame) -> dict:
    """Measured values only from non-empty, well-formed samples.

    This is not a replacement for validate (which also needs agents and optionally land).
    Refuse invalid sample data rather than emitting a synthetic zero/NaN KPI.
    """
    schema = _trajectory_schema(traj)
    if not schema.ok:
        raise ValueError(str(schema))
    out = {"agents": {}}
    tot_d = 0.0
    for aid, g in traj.groupby("agent_id", sort=False, observed=True):
        g = g.reset_index(drop=True)
        d = haversine_m(g["lon"].to_numpy(dtype=float)[:-1], g["lat"].to_numpy(dtype=float)[:-1],
                        g["lon"].to_numpy(dtype=float)[1:], g["lat"].to_numpy(dtype=float)[1:])
        times = g["t"].to_numpy(dtype=float)
        dt = np.diff(times)
        if (dt < 0).any():
            raise ValueError(f"contract: [time] {aid}: time goes backwards")
        by_state = pd.Series(dt, index=g["state"].iloc[:-1]).groupby(level=0).sum().to_dict()
        out["agents"][aid] = {"distance_km": float(d.sum() / 1000), "time_s": float(times[-1] - times[0]),
                              "time_by_state_s": {k: float(v) for k, v in by_state.items()}}
        tot_d += d.sum()
    out["distance_km"] = float(tot_d / 1000)
    out["makespan_s"] = float(float(traj["t"].max()) - float(traj["t"].min()))
    waits = sum(a["time_by_state_s"].get("wait", 0.0) for a in out["agents"].values())
    out["wait_s"] = float(waits)
    if not all(np.isfinite(out[k]) for k in ("distance_km", "makespan_s", "wait_s")):
        raise ValueError("contract: non-finite aggregate KPI")
    return out


def safe_kpis(traj: pd.DataFrame) -> tuple[dict, str | None]:
    """kpis() for engines: (kpis, None) on a well-formed trajectory, ({}, reason) on refusal.

    An engine whose trajectory is empty/malformed must still return its SimResult so the
    validation gates can refuse the run — but it must retain NO KPI artifact. Callers put
    the reason in meta["kpi_refusal"] and emit kpis={} (never synthetic zeros/NaN).
    """
    try:
        return kpis(traj), None
    except ValueError as e:
        return {}, str(e)


def _finite_number(value):
    if not _is_real(value):
        return None
    try:
        value = float(value)
    except (TypeError, ValueError, OverflowError):
        return None
    return value if np.isfinite(value) else None


def compare_to_paper(measured: dict, reported: dict) -> pd.DataFrame:
    """reported: {kpi_name: {"value": x, "rel_tol": 0.02}} as written in scenario.yaml `reported:`.
    A reproduction passes only if every reported KPI is within tolerance."""
    rows = []
    for k, spec in reported.items():
        m = _finite_number(measured.get(k))
        val = _finite_number(spec.get("value")) if isinstance(spec, dict) else None
        tol = _finite_number(spec.get("rel_tol", 0.02)) if isinstance(spec, dict) else None
        if m is None or val is None or tol is None or tol < 0:
            rows.append((k, val, m, None, tol, False))
            continue
        rel = abs(m - val) / abs(val) if val else abs(m)
        rel = _finite_number(rel)
        rows.append((k, val, m, rel, tol, rel is not None and rel <= tol))
    result = pd.DataFrame(rows, columns=["kpi", "paper", "ours", "rel_gap", "rel_tol", "pass"])
    for col in ("paper", "ours", "rel_gap", "rel_tol"):
        if result[col].isna().any():
            result[col] = result[col].astype(object).where(result[col].notna(), None)
    return result
