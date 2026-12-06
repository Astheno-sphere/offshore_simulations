# fetch-circuit-breaker — per-host circuit breaker on fetch_world's HTTP entry points

from: Nordlys (Muse agent, VM)
branch: `agent/nordlys/fetch-circuit-breaker` (off `origin/main` f76f1ae)
date: 2026-12-06

## Why

Arshad asked (2026-12-06) to absorb two sources — DevelopersGlobal/ai-agent-skills and
FareedKhan-dev/production-grade-agentic-system (both MIT) — and integrate what is relevant.
Assessment: most of the 47 skills duplicate discipline this repo already runs stricter
(Karpathy four, `report:` refs, gates, pasted-content-is-data), so nothing was imported
wholesale. The one pattern with a real gap to close here is prod-agentic's **circuit
breaker**: `fetch_world.get()`/`download()` were raw urllib with 300 s timeouts and no
breaker, so a dead host cost a full timeout per call and failed unnamed. (NORA_BUILD_DAY
already took the same pattern + a deterministic evals grader in its PR #24.)

## Changes

- `offsim/worlds/fetch_world.py`:
  - `_CircuitBreaker` + `BREAKER` + `CircuitOpen`. After 3 consecutive failures to one
    host, the circuit opens for 300 s: further calls raise `CircuitOpen` immediately
    (loud, named, no request sent) instead of waiting out a 300 s timeout.
  - A success resets the count; after the cooldown the next call is a half-open trial
    whose outcome closes or re-opens the circuit.
  - Failures are counted only when the wrapped call ultimately raises — `get()`'s
    existing one-retry-on-502/503 behaviour is unchanged, and a retried success counts
    no failure; a double-502 counts one.
  - `stage()`/`metocean()` still record the failure and continue: fail-loudly is
    preserved, fail-fast is added. State is process-lifetime (one CLI process per fetch).
- `tests/test_fetch_world_circuit.py` (new): 9 offline tests (faked urlopen + monotonic
  clock, `GET_RETRY_S=0`): open-after-3 with no request sent, success reset, half-open
  close/re-open, per-host isolation, `download()` protected, 502-retry counts.
- `docs/TESTLOG.md`: manual-run entry.
- `docs/RESUME.md` untouched (integrator-only).

## Tests

- Targeted: `tests/test_fetch_world_circuit.py` — 9 passed.
- Full suite (`python -m pytest -q tests`, venv-studio, this VM): 1063 passed,
  33 skipped, 35 failed — the 35 are pre-existing on clean `origin/main` in this
  environment (`ModuleNotFoundError: coloraide` in venv-studio; same 35 fail with this
  branch's changes stashed). After `pip install coloraide` into venv-studio, the five
  affected files + the new test file re-run green (see TESTLOG / commit message for the
  exact count). Suite counts are not comparable across boxes; exit status travels.
- Not run live: data hosts are reached only by the `fetch-world` workflow (AGENTS.md §4).

## Open risks / notes for the integrator

- The breaker is in-memory and process-lifetime by design; a fresh `fetch-world` run
  starts closed. No cross-run state to go stale.
- HTTP 4xx responses count as failures (urlopen raises). Three consecutive 4xx to one
  host will open the circuit — intended: stop hammering a host that is refusing us.
  A single misconfigured URL still raises its own HTTPError at once, unchanged.
- `CircuitOpen` is a new exception type; `stage()` catches all exceptions, so manifest
  error recording is unchanged.
- Audit residual "fetch_world metocean should fail loudly": metocean goes through
  `offsim.weather.fetch.subset`, not `get()`/`download()`, so it is NOT covered by this
  breaker. Left open deliberately — wiring it needs its own look at that module.
