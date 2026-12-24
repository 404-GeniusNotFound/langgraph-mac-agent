#!/usr/bin/env python3
"""Stands in for the Antigravity CLI in tests. It follows the documented stream-json protocol, loads the agent file and
starts the MCP server named there, but the "model" is a list of steps in FAKE_AGY_SCRIPT.

It shows that our side of the connection works. It does not show that the real CLI behaves the same way.
"""

import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path


def emit(event, **body):
    print(json.dumps({"event": event, **body}), flush=True)


def option(name):
    return sys.argv[sys.argv.index(name) + 1]


script = json.loads(os.environ["FAKE_AGY_SCRIPT"])
record = {"arguments": sys.argv[1:], "keys": [k for k in os.environ if k.endswith("_API_KEY")], "told": []}


def note(text):
    record["told"].append(text)
    if "record" in script:
        Path(script["record"]).write_text(json.dumps(record))


if script.get("log"):
    Path(option("--log-file")).write_text(script["log"])
if script.get("signed_out"):
    sys.exit("authentication required")

front = Path(".agents/agents", option("--agent"), "agent.md").read_text().split("---")[1]
command = json.loads(re.search(r"command: (.+)", front).group(1))
arguments = json.loads(re.search(r"args: (.+)", front).group(1))
server = subprocess.Popen([command, *arguments], text=True, stdin=subprocess.PIPE, stdout=subprocess.PIPE)
number = 0


def write(message):
    server.stdin.write(json.dumps({"jsonrpc": "2.0", **message}) + "\n")
    server.stdin.flush()


def ask(method, **params):
    global number
    number += 1
    write({"id": number, "method": method, "params": params})
    return json.loads(server.stdout.readline())["result"]


ask("initialize", protocolVersion="2025-06-18", capabilities={}, clientInfo={"name": "fake-agy", "version": "0"})
write({"method": "notifications/initialized"})
offered = {t["name"] for t in ask("tools/list")["tools"]}
emit("init", init={"cwd": os.getcwd(), "tools": ["call_mcp_tool"], "permission_mode": "request-review"})

page = ""
for line in sys.stdin:
    page = json.loads(line)["message"]["content"]
    note(page)
    for step in (script["turns"].pop(0) if script["turns"] else []):
        if "hang" in step:
            time.sleep(60)
        if "trouble" in step:  # an error that it goes on retrying
            emit("step_update", step_update={"step_type": "error_message", "state": "DONE", "error": step["trouble"]})
            continue
        if "fails" in step:
            emit("result", result={"status": "ERROR", "response": "", "error": step["fails"]})
            break
        if "native" in step:  # a built-in tool, which the agent must never be able to use
            emit("step_update", step_update={"step_type": "tool", "state": "ACTIVE", "tool_name": step["native"]})
            time.sleep(5)
            continue
        given = dict(step.get("with", {}))
        if step["tool"] in ("click", "type"):
            given.setdefault("page", int(re.findall(r"<<<PAGE (\d+)", page)[-1]))
            if "label" in step:  # find the control on the page, as a model would
                given["element"] = int(re.search(rf'\[(\d+)\] \w+ "{re.escape(step["label"])}"', page).group(1))
        assert step["tool"] in offered or step.get("unknown"), step
        emit("step_update", step_update={"step_type": "tool", "state": "ACTIVE", "tool_name": "call_mcp_tool", "tool_info": {
            "name": "call_mcp_tool", "parameters": {"ServerName": "browser", "ToolName": step["tool"], "Arguments": given}}})
        if "gives_up_waiting" in step:  # its own time limit for a tool call has passed
            number += 1
            write({"id": number, "method": "tools/call", "params": {"name": step["tool"], "arguments": given}})
            time.sleep(0.5)
            write({"method": "notifications/cancelled", "params": {"requestId": number}})
            time.sleep(0.5)
            continue
        page = ask("tools/call", name=step["tool"], arguments=given)["content"][0]["text"]
        note(page)
    else:
        emit("result", result={"status": "SUCCESS", "response": "ok"})
