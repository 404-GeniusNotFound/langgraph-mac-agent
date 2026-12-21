"""Draws knowledge-graph.svg for langgraph-mac-agent: OWL/RDF classes,
SHACL validation gate, and SPARQL multi-hop recall from src/mac_graph/ontology.ttl.

uv run --no-project python docs/make_kg.py
"""

from html import escape
from pathlib import Path

STEPS = [
    {"lit": ["home", "study", "rooms"], "edge": ["home>study", "study>rooms"], "mood": "on",
     "lead": "OWL + RDF triple recorded",
     "say": "After verify sees the new page, Page, Link, and leadsTo are saved without query strings.",
     "log": ":index :hasControl :StudyRooms ; :leadsTo :rooms", "panel": "rdf"},
    {"lit": ["rooms", "dead"], "edge": ["rooms>dead"], "mood": "bad",
     "lead": "Dead click flagged",
     "say": "When before and after observations match, hadNoEffect true is saved for that control.",
     "log": ":ShowPrice :hadNoEffect true", "panel": "dead"},
    {"lit": ["bad"], "edge": [], "mood": "bad",
     "lead": "SHACL gate blocks bad facts",
     "say": "Page and Control are owl:disjointWith — any clash or missing label raises InvalidKnowledge.",
     "log": "pyshacl: REJECT InvalidKnowledge", "panel": "shacl"},
    {"lit": ["home", "study", "rooms", "plink", "prices"], "edge": ["home>study", "study>rooms", "rooms>plink", "plink>prices", "home>prices"], "mood": "good",
     "lead": "SPARQL recalls routes",
     "say": "On the next visit, ROUTES, FURTHER, and DEAD queries guide the model.",
     "log": 'recall(): Further on: .../prices.html', "panel": "sparql"},
    {"lit": ["home", "rooms", "prices"], "edge": ["home>study", "study>rooms", "rooms>plink", "plink>prices"], "mood": "good",
     "lead": "Saved safely to Turtle",
     "say": "Only verified facts are written atomically to ~/.mac-graph/knowledge.ttl.",
     "log": "save(): knowledge.ttl updated", "panel": "save"},
]

AT = {
    "home": (74, 126),
    "study": (272, 126),
    "rooms": (470, 126),
    "prices": (74, 268),
    "plink": (272, 268),
    "dead": (470, 268),
}
LABELS = {
    "home": (":Page", "index.html"),
    "study": (":Link", "Study rooms"),
    "rooms": (":Page", "rooms.html"),
    "prices": (":Page", "prices.html"),
    "plink": (":Link", "Price list"),
    "dead": (":Button", "Show price"),
}
EDGES = {
    "home>study": ("M128 126H218", ":hasControl", 173, 114, "middle"),
    "study>rooms": ("M326 126H416", ":leadsTo", 371, 114, "middle"),
    "rooms>dead": ("M470 151V243", ":hadNoEffect", 478, 200, "start"),
    "rooms>plink": ("M430 151C392 204 358 238 326 258", ":hasControl", 386, 232, "start"),
    "plink>prices": ("M218 268H128", ":leadsTo", 173, 256, "middle"),
    "home>prices": ("M74 151V243", "multi-hop", 84, 200, "start"),
}

SECONDS, n = 2.8, len(STEPS)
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

# Left knowledge graph area
body.append('<g transform="translate(24 28)">')
body.append('<text x="16" y="34" class="lead-title">Browser navigation knowledge graph</text>')
body.append('<text x="16" y="56" class="small">OWL ontology · SHACL checks · SPARQL recall (src/mac_graph/ontology.ttl)</text>')

for key, (d, elab, lx, ly, anchor) in EDGES.items():
    dash = ' stroke-dasharray="5 5"' if key == "home>prices" else ""
    body.append(f'<path class="edge" d="{d}"{dash} marker-end="url(#tip)"/>')
    body.append(f'<text x="{lx}" y="{ly}" class="elab" text-anchor="{anchor}">{elab}</text>')
for key, (d, _, _, _, _) in EDGES.items():
    on = {i for i, s in enumerate(STEPS) if key in s["edge"]}
    if on:
        when("e-" + key.replace(">", "-"), on, f'<path class="edge-on" d="{d}"/>')

for name, (x, y) in AT.items():
    cls_name, sub_lbl = LABELS[name]
    box = f'x="{x - 54}" y="{y - 25}" width="108" height="50" rx="12"'
    body.append(f'<rect class="box" {box}/>')
    for mood in ("on", "good", "bad"):
        on = {i for i, s in enumerate(STEPS) if name in s["lit"] and s["mood"] == mood}
        if on:
            when(f"n-{name}-{mood}", on, f'<rect class="{mood}" {box}/>')
    body.append(f'<text class="kcls" x="{x}" y="{y - 4}">{cls_name}</text>')
    body.append(f'<text class="kval" x="{x}" y="{y + 14}">{sub_lbl}</text>')

# Invalid node badge shown only on SHACL step
when(
    "shacl-bad", {2},
    '<rect class="bad" x="150" y="176" width="164" height="44" rx="10"/>'
    '<text x="232" y="196" class="kcls-bad">BLOCKED BY SHACL</text>'
    '<text x="232" y="212" class="kval">Page AND Control clash</text>',
)
body.append('</g>')

for i, s in enumerate(STEPS):
    when(
        f"s{i}", {i},
        f'<text x="40" y="394" class="lead">{escape(s["lead"])}</text>'
        f'<text x="40" y="424" class="say">{escape(s["say"])}</text>',
        still=(i == n - 1),
    )
body.append('<rect class="track" x="40" y="446" width="528" height="4" rx="2"/>'
            '<rect class="bar" x="40" y="446" width="528" height="4" rx="2"/>')

# Right inspector panel
body.append('<g transform="translate(596 28)">')
body.append('<rect class="web" width="378" height="240" rx="12"/>'
            '<path class="edge" d="M0 40H378"/>'
            '<text x="16" y="26" class="small">ontology.ttl &amp; knowledge.py</text>')

PANELS = {
    "rdf": ("Verified RDF triples", [
        ':index :title "Lakeview Library" .',
        ':StudyRooms a :Link ; :label "Study rooms"',
        ":StudyRooms :leadsTo :rooms .",
    ]),
    "dead": ("No-effect observation", [
        "before == after (url, text, elems)",
        ":ShowPrice :hadNoEffect true .",
        "Typed text is never stored.",
    ]),
    "shacl": ("SHACL NodeShapes", [
        ":Control disjointWith :Page",
        ":label minCount 1, maxCount 1",
        "Rejects invalid graphs pre-save.",
    ]),
    "sparql": ("SPARQL recall() output", [
        '"Study rooms" opens "Study rooms"',
        "Further on: .../prices.html",
        '"Show price" did nothing last time',
    ]),
    "save": ("Atomic persistence", [
        "page_iri() strips ?query & #frag",
        "Serializes to .tmp first",
        "Replaces ~/.mac-graph/knowledge.ttl",
    ]),
}
for i, s in enumerate(STEPS):
    head, lines = PANELS[s["panel"]]
    content = [f'<text x="18" y="72" class="panel-h">{escape(head)}</text>']
    for k, line in enumerate(lines):
        y = 104 + k * 42
        content.append(
            f'<rect class="row-bg" x="16" y="{y - 18}" width="346" height="32" rx="7"/>'
            f'<text x="26" y="{y + 2}" class="mono-sm">{escape(line)}</text>'
        )
    when(f"p{i}", {i}, "".join(content), still=(i == n - 1))
body.append('</g>')

for i in range(n):
    lines = [s["log"] for s in STEPS[max(0, i - 4):i + 1]]
    when(
        f"l{i}", {i},
        "".join(
            f'<text x="600" y="{304 + 28 * k}" class="log{" now" if k == len(lines) - 1 else ""}">{escape(t)}</text>'
            for k, t in enumerate(lines)
        ),
        still=(i == n - 1),
    )

light = "--card:#fff;--panel:#f4f8fb;--ink:#0d2536;--soft:#4d6678;--line:#c9d8e3;--blue:#0a6ebd;--blue-bg:#dceefb;--good:#14794a;--good-bg:#d9f2e4;--bad:#b3372b;--bad-bg:#fbe3df"
dark = "--card:#12242f;--panel:#18303e;--ink:#e6f0f6;--soft:#9db4c3;--line:#2c4454;--blue:#6bbcf5;--blue-bg:#123c59;--good:#6fd6a2;--good-bg:#123f2c;--bad:#ff9d90;--bad-bg:#4a211c"
css = (
    f"svg{{{light}}}@media (prefers-color-scheme:dark){{svg{{{dark}}}}}"
    'text{fill:var(--ink);font-family:system-ui,-apple-system,"Segoe UI",sans-serif}'
    ".card,.web,.box{fill:var(--card);stroke:var(--line);stroke-width:2}"
    ".row-bg{fill:var(--panel);stroke:var(--line);stroke-width:1}"
    ".edge{fill:none;stroke:var(--line);stroke-width:2}.edge-on{fill:none;stroke:var(--blue);stroke-width:4}"
    ".on{fill:var(--blue-bg);stroke:var(--blue);stroke-width:2}"
    ".good{fill:var(--good-bg);stroke:var(--good);stroke-width:2}"
    ".bad{fill:var(--bad-bg);stroke:var(--bad);stroke-width:2}"
    ".lead-title{font-size:21px;font-weight:700}"
    ".kcls{font:11.5px ui-monospace,SFMono-Regular,Menlo,monospace;font-weight:700;fill:var(--blue);text-anchor:middle}"
    ".kcls-bad{font:11.5px ui-monospace,SFMono-Regular,Menlo,monospace;font-weight:700;fill:var(--bad);text-anchor:middle}"
    ".kval{font-size:13px;font-weight:600;text-anchor:middle}"
    ".elab{font:10.5px ui-monospace,SFMono-Regular,Menlo,monospace;fill:var(--soft)}"
    ".lead{font-size:19px;font-weight:700;fill:var(--blue)}"
    ".say{font-size:13.5px}.small{font-size:12.5px;fill:var(--soft)}"
    ".panel-h{font-size:14.5px;font-weight:700;fill:var(--blue)}"
    ".mono-sm{font:12px ui-monospace,SFMono-Regular,Menlo,monospace;fill:var(--ink)}"
    ".log{font:12.5px ui-monospace,SFMono-Regular,Menlo,monospace;fill:var(--soft)}"
    ".now{fill:var(--ink);font-weight:600}"
    f".track{{fill:var(--line)}}.bar{{fill:var(--blue);transform-origin:40px 0;animation:bar {total}s linear infinite}}"
    "@keyframes bar{from{transform:scaleX(0)}to{transform:scaleX(1)}}"
    + "".join(frames)
    + "\n@media (prefers-reduced-motion:reduce){*{animation:none!important}.hide{opacity:0}}"
)

svg = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 480" role="img" aria-labelledby="t">'
    '<title id="t">Browser navigation knowledge graph: verified clicks become OWL/RDF triples, dead clicks are flagged, SHACL blocks invalid graphs, and SPARQL recalls routes on future visits.</title>'
    f'<style>{css}</style>'
    '<defs><marker id="tip" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="8" markerHeight="8" markerUnits="userSpaceOnUse" orient="auto">'
    '<path d="M0 0L8 4L0 8z" fill="var(--soft)"/></marker></defs>'
    + "".join(body)
    + '</svg>\n'
)

target = Path(__file__).with_name("knowledge-graph.svg")
target.write_text(svg, encoding="utf-8")
print(f"Wrote {target} ({len(svg)} bytes)")
