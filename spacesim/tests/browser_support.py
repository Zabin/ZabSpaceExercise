"""Browser-test support (BL-0455, IP-1098): the Chromium lookup, the page init script and the
``Console`` driver that the browser fixtures in ``conftest.py`` build on. Plain helpers, no fixtures
and no tests; Playwright and httpx are imported only inside the functions that need them, so this
module imports where Playwright is absent."""

from __future__ import annotations

import glob
import os
from pathlib import Path

W = {"cell": "white"}
BROWSER_ROOT_DEFAULT = "/opt/pw-browsers"

# Wrap the 2D canvas text calls before any console script runs and record every label drawn.
INIT_SCRIPT = """
window.__inflight = 0;      // dry-run (order/validate) requests in flight; `settle()` waits on it
const __fetch = window.fetch;   // (harmless now that the client discards superseded responses, IP-1073)
window.fetch = function (u, o) {
  const watch = String(u).includes('/order/validate');
  if (watch) window.__inflight++;
  return __fetch.call(this, u, o).finally(() => { if (watch) window.__inflight--; });
};
window.__labels = [];
for (const k of ['fillText', 'strokeText']) {
  const o = CanvasRenderingContext2D.prototype[k];
  CanvasRenderingContext2D.prototype[k] = function (t, ...a) {
    try { window.__labels.push(String(t)); } catch (e) {}
    return o.call(this, t, ...a);
  };
}
"""


# -- browser discovery (Design Decision 1) ------------------------------------------------------
def resolve_browser(browsers_path: str | None, use_playwright_default: bool = True) -> tuple[str | None, str]:
    """(executable, reason). Playwright's own Chromium when present, else the newest Chromium build
    under ``browsers_path``; ``(None, reason)`` names what is missing. Never downloads."""
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        return None, "Playwright is not installed (pip install playwright)"
    if use_playwright_default:
        with sync_playwright() as pw:
            own = pw.chromium.executable_path
        if own and Path(own).exists():
            return own, ""
    root = browsers_path or BROWSER_ROOT_DEFAULT
    builds = sorted(glob.glob(os.path.join(root, "chromium-*", "chrome-linux*", "chrome")), reverse=True)
    if builds:
        return builds[0], ""
    return None, f"no Chromium build found under {root} (and Playwright's own Chromium is not installed)"


class Console:
    def __init__(self, base, browser, vignette, viewport=None):
        import httpx
        self.base, self.http = base, httpx.Client(base_url=base, timeout=30)
        self.sid = self.http.post("/api/sessions", json={"vignette_id": vignette, "seed": 1}).json()["session"]
        assert self.http.post(f"/api/sessions/{self.sid}/start", params=W).status_code == 200
        assert self.http.post(f"/api/sessions/{self.sid}/clock", params=W, json={"running": False}).status_code == 200
        self.ctx = browser.new_context(viewport=viewport or {"width": 1500, "height": 1000})
        self.errors: list[str] = []          # uncaught page errors (an unhandled rejection is one)
        self.ctx.add_init_script(INIT_SCRIPT)
        self.page = self.ctx.new_page()
        self.page.on("pageerror", lambda e: self.errors.append(str(e)))
        self.dialogs: list[str] = []
        self.accept = False
        self.page.on("dialog", self._on_dialog)
        self.page.goto(f"{base}/#{self.sid}")
        self.page.wait_for_function("document.querySelectorAll('#fleet-panel tbody tr').length > 0")

    def _on_dialog(self, d):
        self.dialogs.append(d.message)
        d.accept() if self.accept else d.dismiss()

    def close(self):
        self.ctx.close()
        self.http.close()

    def seat(self, cell):
        """Switch seat and wait until the console has re-rendered for it: the scene the client
        fetches for that seat has arrived and been drawn, and the map is redrawn from it."""
        p = self.page
        scene = "blue" if cell == "white" else cell        # White views through the Blue scene
        with p.expect_response(lambda r: r.url.split("?")[0].endswith(f"/scene/{scene}")):
            p.click(f'button.cell[data-cell="{cell}"]')
        p.wait_for_function(f"document.body.dataset.cell === '{cell}' && SCENE && SCENE.cell === '{scene}'")
        p.evaluate("new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
        p.evaluate("window.__labels = []; drawMap();")       # the client's own redraw of its current state
        p.wait_for_function("window.__labels.length > 0")
        p.wait_for_function("document.querySelectorAll('#o-actor option').length > 0")

    def surfaces(self) -> str:
        """Everything a cell can read about objects: fleet rows, every option in the order and
        tasking panels, and every label the canvases drew."""
        p = self.page
        fleet = p.inner_text("#fleet-panel")
        options = p.eval_on_selector_all("#order-panel option, #tasking-panel option",
                                         "els => els.map(e => e.value + ' ' + e.textContent)")
        return "\n".join([fleet, *options, *p.evaluate("window.__labels")])

    def truth_ids(self, owner):
        god = self.http.get(f"/api/sessions/{self.sid}/godview").json()
        assets = god["assets"].values() if isinstance(god["assets"], dict) else god["assets"]
        return {a["id"] for a in assets if a["owner"] == owner}

    def tracked(self, cell):
        return {t["object"] for t in self.http.get(f"/api/sessions/{self.sid}/scene/{cell}").json()["tracks"]}

    def orders(self, cell):
        return len(self.http.get(f"/api/sessions/{self.sid}/orders/{cell}").json())

    def settle(self):
        self.page.wait_for_function("window.__inflight === 0")

    def compose(self, actor, action, target=None, params=None):
        p = self.page
        p.select_option("#o-actor", actor)
        self.settle()
        p.select_option("#o-action", action)
        self.settle()
        if target is not None:
            p.fill("#o-target-manual", target)
            self.settle()
        if params is not None:
            p.evaluate("document.getElementById('json-params-wrap').open = true")
            p.fill("#o-params", params)
            self.settle()
