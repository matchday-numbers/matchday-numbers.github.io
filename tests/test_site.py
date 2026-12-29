"""Opens the real site in a headless browser and fails on script errors or error pages.
Skipped when Playwright isn't installed (the tests workflow installs it). Match pages aren't kept in the repo, so they
are opened only after a data run: update.yml runs this on the site it is about to publish."""
import functools
import http.server
import json
import os
import threading

import pytest

pw = pytest.importorskip("playwright.sync_api")

SITE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "site")


@pytest.fixture(scope="module")
def server():
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=SITE)
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    yield f"http://127.0.0.1:{httpd.server_address[1]}/"
    httpd.shutdown()


def routes():
    data = os.path.join(SITE, "data")
    out = ["#/", "#/teams", "#/accuracy", "#/calls", "#/about", "#/search/madrid"]
    meta = json.load(open(os.path.join(data, "meta.json")))
    for lg in meta["leagues"]:
        out.append(f"#/league/{lg['key']}")
        L = json.load(open(os.path.join(data, f"league-{lg['key']}.json")))
        for part in ("playing", "upcoming", "postponed", "recent"):
            for m in (L.get(part) or [])[:1]:
                if os.path.exists(os.path.join(data, "match", f"{m['id']}.json")):
                    out.append(f"#/match/{m['id']}")
        if L["table"]:
            out.append(f"#/team/{L['table'][0]['team']['slug']}")
    return out


def test_every_page_renders(server):
    with pw.sync_playwright() as p:
        try:
            browser = p.chromium.launch(timeout=60000)  # Playwright's own Chromium
        except Exception:
            browser = p.chromium.launch(executable_path="/usr/bin/google-chrome", timeout=60000)
        page = browser.new_page()
        # only our own files: a slow club badge on another site must not stop a publish
        page.route("**/*", lambda rt: rt.continue_() if rt.request.url.startswith(server) else rt.abort())
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        bad = []
        for i, r in enumerate(routes()):
            page.goto(f"{server}?p={i}{r}")  # a new address each time, so every page is really loaded
            page.wait_for_function("!document.querySelector('#app .loading')", timeout=15000)
            text = page.inner_text("#app")
            if "Page not found" in text or "Couldn't load" in text or len(text) < 200:
                bad.append(f"{r}: {text[:120]!r}")
        browser.close()
    assert not errors, errors[:5]
    assert not bad, bad[:5]
