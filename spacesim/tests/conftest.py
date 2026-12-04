"""IP-1330 (FS-133) — test-origin recorder and report option.

Records, once and during the collection pytest already does, each collected test's declared
``verifies`` origin IDs (``config._verifies_records``) for ``test_test_origins.py``. Also registers
``--origin-report[=list|rtm]`` (+ ``--origin-ids``): a command that prints the origin report, or
(``rtm``) rewrites only the Test cells of the traceability matrix, and runs no tests.

IP-1098 (BL-0455) — also holds the browser-test fixtures (``browser_path``, ``content``, ``server``,
``pw_browser``, ``console``) shared by the browser test modules; their helpers are in ``browser_support.py``.
"""

from __future__ import annotations

import os
import socket
import sys
import threading
import time
from pathlib import Path

import pytest
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import baseline_ids as bi
from browser_support import Console, resolve_browser


def pytest_addoption(parser):
    g = parser.getgroup("origins", "test-origin traceability (FS-133)")
    g.addoption("--origin-report", nargs="?", const="list", default=None, choices=("list", "rtm"),
                help="print the test-origin report ('list', default) or regenerate the traceability "
                     "matrix's Test column ('rtm'); runs no tests")
    g.addoption("--origin-ids", default=None,
                help="comma-separated requirement IDs to limit the 'list' report to (a release's scope)")


def _ids_of(item) -> tuple[str, ...]:
    ids: list[str] = []
    for mark in item.iter_markers("verifies"):
        ids.extend(a for a in mark.args if isinstance(a, str))
    return tuple(dict.fromkeys(ids))


@pytest.hookimpl(trylast=True)
def pytest_collection_modifyitems(config, items):
    records = []
    for it in items:
        path, _, rest = it.nodeid.partition("::")
        func = rest.split("[", 1)[0].split("::")[-1]
        records.append(bi.OriginRecord(nodeid=it.nodeid, module=Path(path).name, func=func, ids=_ids_of(it)))
    config._verifies_records = records
    mode = config.getoption("--origin-report")
    if not mode:
        return
    tr = config.pluginmanager.get_plugin("terminalreporter")
    write = tr.write_line if tr else print
    baseline = bi.load_baseline()
    if mode == "list":
        only = config.getoption("--origin-ids")
        for ln in bi.report_lines(records, baseline, set(only.split(",")) if only else None):
            write(ln)
    else:
        old = bi.MATRIX.read_text("utf-8")
        new, problems = bi.regenerate_matrix(old, records, baseline)
        for p in problems:
            write(p)
        if new != old:
            bi.MATRIX.write_text(new, encoding="utf-8")
        write(f"traceability matrix Test column regenerated ({'changed' if new != old else 'unchanged'})")
    items[:] = []   # report mode runs no tests


# -- browser fixtures (BL-0455, IP-1098; defined once in test_browser_console_rules.py before) -------
@pytest.fixture(scope="module")
def browser_path():
    exe, reason = resolve_browser(os.environ.get("PLAYWRIGHT_BROWSERS_PATH"))
    if exe is None:
        pytest.skip(reason)
    return exe


def _track(obj, owner, orbit, start, characterized, confidence):
    return {"object": obj, "owner": owner, "last_observation": start, "confidence": confidence,
            "characterized": characterized, "classification": "hostile",
            "state_estimate": {**orbit, "epoch": start}}


@pytest.fixture(scope="module")
def content(tmp_path_factory):
    """Two scenario variants in a temporary external content dir (IP-1180 `content:`): one where
    Blue already tracks RED-OBJ, one where Red already holds a weapons-quality track of ISR-EO-1."""
    from spacesim.content.vignette import VIGNETTE_DIR
    from spacesim.engine import simtime

    ext = tmp_path_factory.mktemp("ext")

    def variant(src, new_id, tracks):
        raw = yaml.safe_load((VIGNETTE_DIR / src).read_text(encoding="utf-8"))
        v = raw["vignette"]
        v["id"] = new_id
        start = simtime.from_iso(v["start_epoch_utc"])
        v["initial_tracks"] = tracks(v, start)
        (ext / f"{new_id}.yaml").write_text(yaml.safe_dump(raw), encoding="utf-8")

    def orbit_of(v, side, oid):
        return next(a["orbit"] for a in v[f"{side}_forces"] if a["id"] == oid)

    variant("07-sda-custody-hunt.yaml", "br-blue-tracks-red",
            lambda v, s: [_track("RED-OBJ", "blue", orbit_of(v, "red", "RED-OBJ"), s, False, 0.9)])
    variant("01-leo-isr-denial.yaml", "br-red-tracks-blue",
            lambda v, s: [_track("ISR-EO-1", "red", orbit_of(v, "blue", "ISR-EO-1"), s, True, 1.0)])
    # IP-1160 — a role-gated variant: roles_needed covers the satellite (optional, so Start is not
    # blocked); the tests bind operator seats through the White-only roles/assign route.
    raw = yaml.safe_load((VIGNETTE_DIR / "01-leo-isr-denial.yaml").read_text(encoding="utf-8"))
    raw["vignette"]["id"] = "br-role-gated"
    raw["vignette"]["roles_needed"] = [{"asset_or_constellation": "ISR-EO-1", "role": "both", "mandatory": False}]
    (ext / "br-role-gated.yaml").write_text(yaml.safe_dump(raw), encoding="utf-8")
    cfg = ext / "cfg.yaml"
    cfg.write_text(yaml.safe_dump({"content": {"external_vignette_dirs": [str(ext)]}}), encoding="utf-8")
    mp = pytest.MonkeyPatch()
    mp.setenv("SPACESIM_CONFIG", str(cfg))
    yield ext
    mp.undo()


@pytest.fixture(scope="module")
def server(content):
    import httpx
    import uvicorn

    from spacesim.ui_web.server import create_app

    s = socket.socket()
    s.bind(("127.0.0.1", 0))      # loopback only
    port = s.getsockname()[1]
    s.close()
    srv = uvicorn.Server(uvicorn.Config(create_app(), host="127.0.0.1", port=port, log_level="warning"))
    t = threading.Thread(target=srv.run, daemon=True)
    t.start()
    base = f"http://127.0.0.1:{port}"
    for _ in range(200):
        try:
            httpx.get(base + "/api/sessions", timeout=1)
            break
        except Exception:  # noqa: BLE001 — readiness poll of the test server: 200 tries, then RuntimeError
            time.sleep(0.05)
    else:
        raise RuntimeError("test server did not start")
    yield base
    srv.should_exit = True
    t.join(timeout=10)


@pytest.fixture(scope="module")
def pw_browser(browser_path):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        b = pw.chromium.launch(headless=True, executable_path=browser_path)
        yield b
        b.close()


@pytest.fixture()
def console(server, pw_browser):
    made = []

    def open_(vignette, viewport=None):
        c = Console(server, pw_browser, vignette, viewport)
        made.append(c)
        return c

    yield open_
    for c in made:
        c.close()
