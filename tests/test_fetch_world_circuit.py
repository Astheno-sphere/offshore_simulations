"""Circuit breaker on fetch_world's HTTP entry points (`get` / `download`).

Offline by construction: urlopen is faked, the monotonic clock is faked, and
GET_RETRY_S is zeroed. The breaker must fail fast and loud (CircuitOpen) after
FAIL_MAX consecutive failures to one host, reset on success, allow one trial
call after the cooldown (half-open), and keep hosts isolated from each other.
"""
import time
import urllib.error

import pytest

from offsim.worlds import fetch_world as fw


class _Resp:
    def __init__(self, body=b"ok"):
        self._body = body
        self._sent = False

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def read(self, n=-1):
        if self._sent:
            return b""
        self._sent = True
        return self._body


class _FakeUrlopen:
    """Queue of behaviours: an Exception instance raises, bytes return as body."""

    def __init__(self):
        self.queue = []
        self.calls = 0

    def __call__(self, req, timeout=None):
        self.calls += 1
        nxt = self.queue.pop(0) if self.queue else b"ok"
        if isinstance(nxt, Exception):
            raise nxt
        return _Resp(nxt)


@pytest.fixture
def fake(monkeypatch):
    f = _FakeUrlopen()
    monkeypatch.setattr(fw.urllib.request, "urlopen", f)
    monkeypatch.setattr(fw, "GET_RETRY_S", 0)
    clock = {"now": 1000.0}
    monkeypatch.setattr(time, "monotonic", lambda: clock["now"])
    fw.BREAKER.reset()
    yield f, clock
    fw.BREAKER.reset()


URL = "https://example.invalid/data"
DOWN = urllib.error.URLError("connection refused")


def test_success_returns_body(fake):
    f, _ = fake
    f.queue = [b"payload"]
    assert fw.get(URL) == b"payload"


def test_circuit_opens_after_fail_max_and_fails_fast(fake):
    f, _ = fake
    f.queue = [DOWN] * fw.BREAKER.FAIL_MAX
    for _ in range(fw.BREAKER.FAIL_MAX):
        with pytest.raises(urllib.error.URLError):
            fw.get(URL)
    calls_before = f.calls
    with pytest.raises(fw.CircuitOpen, match="circuit open"):
        fw.get(URL)
    assert f.calls == calls_before  # fail fast: no request sent


def test_success_resets_the_failure_count(fake):
    f, _ = fake
    f.queue = [DOWN, DOWN, b"ok", DOWN, DOWN, b"ok2"]
    for _ in range(2):
        with pytest.raises(urllib.error.URLError):
            fw.get(URL)
    assert fw.get(URL) == b"ok"
    for _ in range(2):  # two more failures must not open it: the success reset the count
        with pytest.raises(urllib.error.URLError):
            fw.get(URL)
    assert fw.get(URL) == b"ok2"


def test_half_open_trial_after_cooldown_closes_on_success(fake):
    f, clock = fake
    f.queue = [DOWN] * fw.BREAKER.FAIL_MAX + [b"back"]
    for _ in range(fw.BREAKER.FAIL_MAX):
        with pytest.raises(urllib.error.URLError):
            fw.get(URL)
    with pytest.raises(fw.CircuitOpen):
        fw.get(URL)
    clock["now"] += fw.BREAKER.COOLDOWN_S + 1
    assert fw.get(URL) == b"back"          # trial call goes through
    assert fw.get(URL) == b"ok"            # circuit closed again


def test_half_open_failure_reopens(fake):
    f, clock = fake
    f.queue = [DOWN] * (fw.BREAKER.FAIL_MAX + 1)
    for _ in range(fw.BREAKER.FAIL_MAX):
        with pytest.raises(urllib.error.URLError):
            fw.get(URL)
    clock["now"] += fw.BREAKER.COOLDOWN_S + 1
    with pytest.raises(urllib.error.URLError):   # the trial call itself fails
        fw.get(URL)
    calls_before = f.calls
    with pytest.raises(fw.CircuitOpen):          # and the circuit is open again at once
        fw.get(URL)
    assert f.calls == calls_before


def test_hosts_are_isolated(fake):
    f, _ = fake
    other = "https://other.invalid/x"
    f.queue = [DOWN] * fw.BREAKER.FAIL_MAX + [b"fine"]
    for _ in range(fw.BREAKER.FAIL_MAX):
        with pytest.raises(urllib.error.URLError):
            fw.get(URL)
    assert fw.get(other) == b"fine"              # a different host is unaffected
    with pytest.raises(fw.CircuitOpen):
        fw.get(URL)


def test_download_is_protected(fake, tmp_path):
    f, _ = fake
    dest = tmp_path / "big.bin"
    f.queue = [DOWN] * fw.BREAKER.FAIL_MAX
    for _ in range(fw.BREAKER.FAIL_MAX):
        with pytest.raises(urllib.error.URLError):
            fw.download(URL, dest)
    calls_before = f.calls
    with pytest.raises(fw.CircuitOpen):
        fw.download(URL, dest)
    assert f.calls == calls_before


def test_502_retry_still_works_and_counts_no_failure(fake):
    f, _ = fake
    f.queue = [urllib.error.HTTPError(URL, 502, "Bad Gateway", None, None), b"after-retry"]
    assert fw.get(URL) == b"after-retry"
    # the retried success must not leave a failure on the counter
    f.queue = [DOWN, DOWN, b"ok"]
    for _ in range(2):
        with pytest.raises(urllib.error.URLError):
            fw.get(URL)
    assert fw.get(URL) == b"ok"


def test_double_502_counts_as_one_failure(fake):
    f, _ = fake
    err = lambda: urllib.error.HTTPError(URL, 503, "Unavailable", None, None)  # noqa: E731
    f.queue = [err(), err(), b"ok"]   # get() retries once internally, then raises: one failure
    with pytest.raises(urllib.error.HTTPError):
        fw.get(URL)
    f.queue = [DOWN, b"ok"]           # only the second consecutive failure: still closed
    with pytest.raises(urllib.error.URLError):
        fw.get(URL)
    assert fw.get(URL) == b"ok"
