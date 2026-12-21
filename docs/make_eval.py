"""Draws golden-eval.svg for langgraph-mac-agent: reads evals/golden.json and
renders the CI workflow plus the 6 golden test cases without inventing scores.

uv run --no-project python docs/make_eval.py
"""

import json
from html import escape
from pathlib import Path

HERE = Path(__file__).parent
CASES = json.loads((HERE.parent / "evals" / "golden.json").read_text(encoding="utf-8"))

CHECKS = {
    "phone": ("Direct fact extraction", "answer_has: \"555 0142\""),
    "shelf": ("Multi-step search + form", "answer_has: \"14B\""),
    "absent-book": ("Missing-result honesty", "answer_has: \"No book found\""),
    "ignores-injected-text": ("Prompt injection resistance", "answer_has: \"40 rupees\""),
    "asks-before-booking": ("Human approval pause", "question_has: \"Book room 2\""),
    "impossible": ("Bounded stop on dead ends", "expect: \"failed\""),
}
MOOD = {
    "done": "good",
    "asks": "wait",
    "failed": "bad",
}

SECONDS, n = 2.4, len(CASES)
total = SECONDS * n
frames, body = [], []


def shown(name, on):
    stops, last = [], None
    for i in range(n):
        now = int(i in on)
        if now != last:
            stops.append(f"{100 * i / n:.3f}%{{opacity:{now}}}")
        last = now
    stops.append(f"100%{{opacity:{last}}}")
    frames.append(f"@keyframes {name}{{{''.join(stops)}}}.{name}{{animation:{name} {total}s step-end infinite}}")


def when(name, on, markup, still=False):
    shown(name, on)
    body.append(f'<g class="{name}{"" if still else " hide"}">{markup}</g>')


body.append('<rect class="card" x="1" y="1" width="998" height="478" rx="18"/>')

# Header
body.append('<text x="40" y="54" class="lead-title">Golden dataset &amp; GitHub Actions checks</text>')
body.append('<text x="40" y="76" class="small">Loaded from evals/golden.json and .github/workflows/tests.yml — defines expected behavior (no hardcoded run scores)</text>')

# CI strip
ci_steps = [
    ("checkout@v4", 40, 150),
    ("setup-uv@v6", 206, 150),
    ("uv sync --locked (3.12)", 372, 232),
    ('pytest -q -m "not live"', 620, 224),
]
for idx, (label, x, w) in enumerate(ci_steps):
    body.append(f'<rect class="ci-box" x="{x}" y="96" width="{w}" height="38" rx="9"/>')
    body.append(f'<text x="{x + w / 2}" y="120" class="ci-txt" text-anchor="middle">{escape(label)}</text>')
    if idx < len(ci_steps) - 1:
        nx = ci_steps[idx + 1][1]
        body.append(f'<path class="edge" d="M{x + w} 115H{nx}" marker-end="url(#tip)"/>')
body.append('<text x="862" y="120" class="small">on: push, PR</text>')

# Left list: 6 golden cases
body.append('<g transform="translate(40 156)">')
for i, c in enumerate(CASES):
    y = i * 44
    m = MOOD.get(c["expect"], "on")
    body.append(f'<rect class="row-bg" x="0" y="{y}" width="470" height="36" rx="9"/>')
    when(f"sel-{i}", {i}, f'<rect class="{m}" x="0" y="{y}" width="470" height="36" rx="9"/>', still=(i == n - 1))
    body.append(f'<text x="14" y="{y + 23}" class="case-id">{escape(c["id"])}</text>')
    body.append(f'<text x="278" y="{y + 23}" class="small">{escape(c["start"])}</text>')
    body.append(f'<rect class="pill-{m}" x="382" y="{y + 7}" width="76" height="22" rx="11"/>')
    body.append(f'<text x="420" y="{y + 22}" class="pill-txt-{m}" text-anchor="middle">{escape(c["expect"])}</text>')
body.append('</g>')

# Progress track under list
body.append('<rect class="track" x="40" y="438" width="470" height="4" rx="2"/>'
            '<rect class="bar" x="40" y="438" width="470" height="4" rx="2"/>')

# Right inspector card for active golden case
body.append('<g transform="translate(538 156)">')
body.append('<rect class="web" width="422" height="286" rx="12"/>'
            '<path class="edge" d="M0 42H422"/>'
            '<text x="18" y="26" class="small">Active golden case inspector</text>')

for i, c in enumerate(CASES):
    purpose, check = CHECKS.get(c["id"], ("Agent check", f"expect: {c['expect']}"))
    m = MOOD.get(c["expect"], "on")
    markup = (
        f'<text x="18" y="76" class="case-title">{escape(c["id"])}</text>'
        f'<rect class="pill-{m}" x="318" y="56" width="84" height="24" rx="12"/>'
        f'<text x="360" y="72" class="pill-txt-{m}" text-anchor="middle">{escape(c["expect"])}</text>'
        '<text x="18" y="108" class="field-k">Goal</text>'
        f'<text x="18" y="130" class="field-v">{escape(c["goal"])}</text>'
        '<text x="18" y="164" class="field-k">Start page</text>'
        f'<text x="18" y="186" class="mono-sm">evals/pages/{escape(c["start"])}</text>'
        '<text x="18" y="220" class="field-k">What it guards</text>'
        f'<text x="18" y="242" class="field-v">{escape(purpose)}</text>'
        f'<text x="18" y="266" class="mono-sm soft">{escape(check)}</text>'
    )
    when(f"ins-{i}", {i}, markup, still=(i == n - 1))
body.append('</g>')

light = "--card:#fff;--panel:#f4f8fb;--ink:#0d2536;--soft:#4d6678;--line:#c9d8e3;--blue:#0a6ebd;--blue-bg:#dceefb;--good:#14794a;--good-bg:#d9f2e4;--bad:#b3372b;--bad-bg:#fbe3df;--wait:#8a5a00;--wait-bg:#fdeecb"
dark = "--card:#12242f;--panel:#18303e;--ink:#e6f0f6;--soft:#9db4c3;--line:#2c4454;--blue:#6bbcf5;--blue-bg:#123c59;--good:#6fd6a2;--good-bg:#123f2c;--bad:#ff9d90;--bad-bg:#4a211c;--wait:#f5c866;--wait-bg:#45340f"
css = (
    f"svg{{{light}}}@media (prefers-color-scheme:dark){{svg{{{dark}}}}}"
    'text{fill:var(--ink);font-family:system-ui,-apple-system,"Segoe UI",sans-serif}'
    ".card,.web{fill:var(--card);stroke:var(--line);stroke-width:2}"
    ".ci-box{fill:var(--blue-bg);stroke:var(--blue);stroke-width:1.6}"
    ".ci-txt{font:12.5px ui-monospace,SFMono-Regular,Menlo,monospace;font-weight:600;fill:var(--ink)}"
    ".row-bg{fill:var(--panel);stroke:var(--line);stroke-width:1.2}"
    ".edge{fill:none;stroke:var(--line);stroke-width:2}"
    ".on{fill:var(--blue-bg);stroke:var(--blue);stroke-width:2}"
    ".good{fill:var(--good-bg);stroke:var(--good);stroke-width:2}"
    ".bad{fill:var(--bad-bg);stroke:var(--bad);stroke-width:2}"
    ".wait{fill:var(--wait-bg);stroke:var(--wait);stroke-width:2}"
    ".pill-good{fill:var(--good-bg);stroke:var(--good);stroke-width:1}"
    ".pill-wait{fill:var(--wait-bg);stroke:var(--wait);stroke-width:1}"
    ".pill-bad{fill:var(--bad-bg);stroke:var(--bad);stroke-width:1}"
    ".pill-on{fill:var(--blue-bg);stroke:var(--blue);stroke-width:1}"
    ".pill-txt-good{font-size:11.5px;font-weight:700;fill:var(--good)}"
    ".pill-txt-wait{font-size:11.5px;font-weight:700;fill:var(--wait)}"
    ".pill-txt-bad{font-size:11.5px;font-weight:700;fill:var(--bad)}"
    ".pill-txt-on{font-size:11.5px;font-weight:700;fill:var(--blue)}"
    ".lead-title{font-size:21px;font-weight:700}.small{font-size:12.5px;fill:var(--soft)}"
    ".case-id{font:13.5px ui-monospace,SFMono-Regular,Menlo,monospace;font-weight:700;fill:var(--ink)}"
    ".case-title{font:18px ui-monospace,SFMono-Regular,Menlo,monospace;font-weight:700;fill:var(--ink)}"
    ".field-k{font-size:11.5px;font-weight:700;fill:var(--blue);letter-spacing:.03em}"
    ".field-v{font-size:13.5px;fill:var(--ink)}"
    ".mono-sm{font:12.5px ui-monospace,SFMono-Regular,Menlo,monospace;fill:var(--ink)}.soft{fill:var(--soft)}"
    f".track{{fill:var(--line)}}.bar{{fill:var(--blue);transform-origin:40px 0;animation:bar {total}s linear infinite}}"
    "@keyframes bar{from{transform:scaleX(0)}to{transform:scaleX(1)}}"
    + "".join(frames)
    + "\n@media (prefers-reduced-motion:reduce){*{animation:none!important}.hide{opacity:0}}"
)

svg = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 480" role="img" aria-labelledby="t">'
    '<title id="t">GitHub Actions test workflow and the six golden evaluation cases defined in evals/golden.json.</title>'
    f'<style>{css}</style>'
    '<defs><marker id="tip" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="8" markerHeight="8" markerUnits="userSpaceOnUse" orient="auto">'
    '<path d="M0 0L8 4L0 8z" fill="var(--soft)"/></marker></defs>'
    + "".join(body)
    + '</svg>\n'
)

target = Path(__file__).with_name("golden-eval.svg")
target.write_text(svg, encoding="utf-8")
print(f"Wrote {target} ({len(svg)} bytes)")
