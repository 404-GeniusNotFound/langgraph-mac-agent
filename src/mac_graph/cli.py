"""mac-graph "Open the contact page" --url https://example.com

mac-graph --check    only tests the connection to Antigravity, without a browser
"""

from __future__ import annotations

import argparse
import asyncio
import sys
from pathlib import Path

from langgraph.types import Command

from .antigravity import open_brain
from .graph import build_graph
from .knowledge import SiteKnowledge
from .state import Observation
from .tools import mcp_browser


class TestPage:
    """Stands in for the browser during --check. Nothing on it can be clicked."""

    async def open(self, url: str) -> None:
        pass

    async def observe(self) -> Observation:
        return Observation(url="about:blank", title="Connection test", text="The code word is pelican.")


async def check(model: str | None, engine: str | None) -> int:
    async with open_brain(engine, model) as brain:
        final = await build_graph(TestPage(), brain).ainvoke(
            {"goal": "This is a connection test. Finish with the code word as evidence.", "url": "about:blank"},
            {"configurable": {"thread_id": "check"}, "recursion_limit": 100})
    worked = final["status"] == "done" and "pelican" in final["answer"].lower()
    print("OK: Antigravity answered through the browser tools." if worked else f"PROBLEM: {final['answer']}")
    return 0 if worked else 1


async def run(goal: str, url: str, model: str | None, server: Path | None, engine: str | None = None) -> int:
    knowledge = SiteKnowledge(Path.home() / ".mac-graph/knowledge.ttl")
    async with mcp_browser(server) as browser, open_brain(engine, model) as brain:
        graph = build_graph(browser, brain, knowledge=knowledge)
        config = {"configurable": {"thread_id": "cli"}, "recursion_limit": 100}
        step: object = {"goal": goal, "url": url}
        while True:
            async for update in graph.astream(step, config, stream_mode="updates"):
                for change in update.values():
                    if isinstance(change, dict):
                        for line in change.get("log", []):
                            print("  " + line)
            snapshot = await graph.aget_state(config)
            if not snapshot.interrupts:
                break
            question = snapshot.interrupts[0].value["question"]
            answer = await asyncio.to_thread(input, f"{question} [y/N] ")
            step = Command(resume=answer.strip().lower() in ("y", "yes"))
        knowledge.save()
        final = snapshot.values
        print(f"\n{final['status'].upper()}: {final.get('answer', '')}")
        return 0 if final["status"] == "done" else 1


def main() -> None:
    parser = argparse.ArgumentParser(description="A LangGraph agent that uses a browser through MCP tools.")
    parser.add_argument("goal", nargs="?")
    parser.add_argument("--url", help="Page to start on")
    parser.add_argument("--check", action="store_true", help="Only test the connection to Antigravity")
    parser.add_argument("--engine", choices=["v2", "v1"], help="v1 goes back to the old way of asking Gemini")
    parser.add_argument("--model", help="Gemini model name, as listed by 'agy models'")
    parser.add_argument("--server", type=Path, help="Path to the MCP server.py")
    args = parser.parse_args()
    if args.check:
        sys.exit(asyncio.run(check(args.model, args.engine)))
    if not args.goal or not args.url:
        parser.error("a goal and --url are needed")
    sys.exit(asyncio.run(run(args.goal, args.url, args.model, args.server, args.engine)))


if __name__ == "__main__":
    main()
