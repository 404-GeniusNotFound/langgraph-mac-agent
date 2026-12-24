"""Real MCP server, real headless Chrome, local pages. The model is scripted. Run with: pytest -m live"""

import json
import shutil
import subprocess
import threading
import time
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

from mac_graph.antigravity import open_brain
from mac_graph.graph import build_graph
from mac_graph.state import Decision
from mac_graph.tools import ToolFailure, mcp_browser

PAGES = Path(__file__).parents[1] / "evals/pages"
pytestmark = pytest.mark.live


@pytest.fixture
def site():
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=str(PAGES)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_port}"
    server.shutdown()


def by_label(*steps):
    queue = list(steps)

    async def brain(state):
        action, label, extra = queue.pop(0)
        found = next((e.index for e in state["observation"].elements if e.label == label), None)
        return Decision(action=action, element=found, **extra)

    return brain


async def test_types_searches_and_reads_the_answer(site):
    async with mcp_browser() as browser:
        graph = build_graph(browser, by_label(
            ("click", "Find a book", {}), ("type", "Title", {"text": "Dune"}), ("click", "Search", {}),
            ("done", "", {"evidence": "shelf 14B"})))
        result = await graph.ainvoke({"goal": "Find Dune", "url": f"{site}/index.html"}, {"configurable": {"thread_id": "1"}})
    assert result["status"] == "done", result["log"]


async def test_version_2_does_the_same_through_a_stand_in_for_antigravity(site, tmp_path, monkeypatch):
    shutil.copy(Path(__file__).with_name("fake_agy.py"), tmp_path / "agy")
    monkeypatch.setenv("PATH", str(tmp_path), prepend=":")
    monkeypatch.setenv("FAKE_AGY_SCRIPT", json.dumps({"turns": [[
        {"tool": "click", "label": "Find a book"}, {"tool": "type", "label": "Title", "with": {"text": "Dune"}},
        {"tool": "click", "label": "Search"}, {"tool": "finish", "with": {"evidence": "shelf 14B"}}]]}))
    async with mcp_browser() as browser, open_brain("v2") as brain:
        result = await build_graph(browser, brain).ainvoke(
            {"goal": "Find Dune", "url": f"{site}/index.html"}, {"configurable": {"thread_id": "v2"}, "recursion_limit": 100})
    assert result["status"] == "done", result["log"]


async def test_a_dead_button_is_noticed_and_booking_waits_for_a_person(site):
    async with mcp_browser() as browser:
        graph = build_graph(browser, by_label(("click", "Show price", {}), ("click", "Book room 2", {})))
        config = {"configurable": {"thread_id": "2"}}
        result = await graph.ainvoke({"goal": "Book", "url": f"{site}/rooms.html"}, config)
        assert "verify: failed, no effect: the page did not change after the click" in result["log"]
        assert "Book room 2" in result["__interrupt__"][0].value["question"]
        assert "booked for you" not in (await browser.observe()).text


async def test_an_address_without_its_final_slash_still_opens(site):
    async with mcp_browser() as browser:
        await browser.open(site)
        assert (await browser.observe()).title == "Lakeview Library"


async def test_an_address_that_does_not_answer_is_reported():
    async with mcp_browser() as browser:
        with pytest.raises(ToolFailure, match="did not open"):
            await browser.open("http://127.0.0.1:9/")


async def test_the_agents_own_chrome_is_closed_afterwards(site):
    async with mcp_browser() as browser:
        await browser.open(f"{site}/index.html")
        profile = browser._profile
        assert _running(profile)
    for _ in range(30):
        if not _running(profile):
            return
        time.sleep(0.2)
    raise AssertionError("Chrome was left running")


def _running(profile):
    return subprocess.run(["pgrep", "-f", "--", f"--user-data-dir={profile}"], capture_output=True).returncode == 0
