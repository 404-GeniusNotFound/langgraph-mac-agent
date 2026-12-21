"""Draws mac-demo.svg, the README animation of a task being done on a Mac.

python3 docs/make_mac.py
"""

from html import escape
from pathlib import Path

TOTAL, END = 19.0, 18.4  # seconds in one loop, and when it starts to clear
css, out = [], []


def pct(t):
    return f"{100 * t / TOTAL:.2f}%"


def show(name, start, stop=END, rise=0):
    """Fade in at `start` and out at `stop`."""
    move = f"transform:translateY({rise}px);" if rise else ""
    rest = "transform:none;" if rise else ""
    css.append(f"@keyframes {name}{{0%,{pct(start)}{{opacity:0;{move}}}{pct(start + .25)},{pct(stop)}{{opacity:1;{rest}}}{pct(min(stop + .25, TOTAL))},100%{{opacity:0;{rest}}}}}"
               f".{name}{{animation:{name} {TOTAL}s ease-out infinite}}")
    return name


def typed(name, x, y, text, width, start, seconds, cls):
    """Text that appears one letter at a time."""
    css.append(f"@keyframes {name}{{0%,{pct(start)}{{transform:scaleX(0);animation-timing-function:steps({len(text)})}}{pct(start + seconds)},{pct(END)}{{transform:scaleX(1);animation-timing-function:step-end}}{pct(END + .2)},100%{{transform:scaleX(0)}}}}"
               f".{name}{{transform-origin:{x}px 0;animation:{name} {TOTAL}s linear infinite}}")
    out.append(f'<clipPath id="{name}"><rect class="{name}" x="{x}" y="{y - 20}" width="{width + 3}" height="28"/></clipPath>'
               f'<text x="{x}" y="{y}" class="{cls}" textLength="{width}" clip-path="url(#{name})" xml:space="preserve">{escape(text)}</text>')


# Desktop
out.append('<rect width="1000" height="600" rx="18" fill="url(#sky)"/><path d="M0 430C180 340 330 470 520 400S850 300 1000 380V582a18 18 0 0 1-18 18H18a18 18 0 0 1-18-18z" fill="#0a4f92" opacity=".55"/>'
           '<path d="M0 500C220 430 420 540 640 470S900 420 1000 460V582a18 18 0 0 1-18 18H18a18 18 0 0 1-18-18z" fill="#083a6e" opacity=".6"/>'
           '<path d="M18 0H982a18 18 0 0 1 18 18V30H0V18A18 18 0 0 1 18 0z" fill="#06233f" opacity=".72"/><text x="24" y="20" class="menu b">Terminal</text><text x="106" y="20" class="menu">Shell</text>'
           '<text x="158" y="20" class="menu">Edit</text><text x="202" y="20" class="menu">View</text><text x="976" y="20" class="menu" text-anchor="end">Mon 2:30 pm</text>')

# Dock
out.append('<rect x="372" y="522" width="256" height="66" rx="18" fill="#eaf4fc" opacity=".3"/>'
           '<g transform="translate(386 532)"><rect width="46" height="46" rx="11" fill="#2f8fe6"/><path d="M14 16v6M32 16v6M12 30c6 6 16 6 22 0" class="ln"/></g>'
           '<g transform="translate(446 532)"><rect width="46" height="46" rx="11" fill="#17222c"/><path d="M12 16l8 7-8 7M24 32h10" class="ln"/></g>')
css.append(f"@keyframes hop{{0%,{pct(6.2)}{{transform:none}}{pct(6.4)}{{transform:translateY(-16px)}}{pct(6.65)}{{transform:none}}{pct(6.85)}{{transform:translateY(-7px)}}{pct(7.05)},100%{{transform:none}}}}.hop{{animation:hop {TOTAL}s ease-in-out infinite}}")
out.append('<g class="hop"><g transform="translate(506 532)"><rect width="46" height="46" rx="11" fill="#fff"/><circle cx="23" cy="23" r="16" fill="#3fae5a"/><path d="M23 23L9.100 15A16 16 0 0 1 36.900 15z" fill="#e5493a"/>'
           '<path d="M23 23L36.900 15A16 16 0 0 1 23 39z" fill="#f6c431"/><circle cx="23" cy="23" r="8" fill="#fff"/><circle cx="23" cy="23" r="6" fill="#2f7de1"/></g></g>'
           '<g transform="translate(566 532)"><rect width="46" height="46" rx="11" fill="#f7d560"/><path d="M12 17h22M12 24h22M12 31h14" stroke="#6b5310" stroke-width="2.500" stroke-linecap="round"/></g>')

# Terminal
dots = "".join(f'<circle cx="{18 + 18 * i}" cy="16" r="5.500" fill="{c}"/>' for i, c in enumerate(("#ff5f57", "#febc2e", "#28c840")))
out.append(f'<g transform="translate(26 50)"><rect width="440" height="316" rx="12" fill="#0d1a24"/><path d="M0 32V12A12 12 0 0 1 12 0H428a12 12 0 0 1 12 12V32z" fill="#223644"/>{dots}<text x="220" y="21" class="bar" text-anchor="middle">Terminal</text></g>')
typed("cmd1", 42, 108, "$ mac-graph \"Find which shelf Dune is on\" \\", 372, .8, 2.3, "mono cmd")
typed("cmd2", 42, 131, "    --url http://localhost:8000/search.html", 372, 3.1, 1.3, "mono cmd")
log = [(7.9, "observe: Find a book, 2 controls", ""), (8.5, "decide: type 'Dune'", ""), (10.6, "act: type on 'Title'", ""), (11.1, "verify: passed", "ok"), (11.7, "decide: click 'Search'", ""),
       (13.0, "act: click on 'Search'", ""), (13.9, "verify: passed", "ok"), (14.9, "finish: proof found", "ok"), (15.5, "DONE: Dune: shelf 14B, 2 copies", "done")]
for i, (t, text, cls) in enumerate(log):
    out.append(f'<text x="42" y="{160 + 23 * i}" class="mono {cls} {show(f"l{i}", t)}">{escape(text)}</text>')

# Chrome
show("win", 6.9, rise=26)
out.append(f'<g class="win"><g transform="translate(486 70)"><rect width="488" height="400" rx="12" fill="#fff"/><path d="M0 68V12A12 12 0 0 1 12 0H476a12 12 0 0 1 12 12V68z" fill="#d9e6ef"/>{dots}'
           '<rect x="76" y="7" width="150" height="25" rx="7" fill="#fff"/><text x="90" y="24" class="tab">Find a book</text><rect x="14" y="38" width="460" height="24" rx="12" fill="#fff"/><text x="30" y="55" class="tab">localhost:8000/search.html</text>'
           '<text x="34" y="124" class="h">Find a book</text><text x="34" y="165" class="p">Title</text><rect x="34" y="176" width="280" height="44" rx="8" fill="#fff" stroke="#8aa0b0" stroke-width="1.500"/>'
           '<rect x="328" y="176" width="116" height="44" rx="8" fill="#0a6ebd"/><text x="386" y="204" class="btn">Search</text></g>')
out.append(f'<rect x="518" y="244" width="284" height="48" rx="10" class="focus {show("focus", 9.5, 12.3)}"/><rect x="814" y="246" width="116" height="44" rx="8" fill="#083a6e" opacity="0" class="{show("down", 12.9, 13.2)}"/>'
           f'<text x="872" y="274" class="btn {show("downtext", 12.9, 13.2)}">Search</text>')
typed("dune", 536, 275, "Dune", 42, 9.8, .7, "p")
out.append(f'<text x="520" y="330" class="p soft hide {show("hint", 7.1, 13.2)}">Type a title.</text><rect x="510" y="308" width="238" height="34" rx="7" class="proof {show("proof", 14.9)}"/><text x="520" y="331" class="p {show("res", 13.4)}">Dune: shelf 14B, 2 copies</text></g>')

# Captions
for i, (a, b, head, line) in enumerate([(.3, 4.6, "You type a task", "Plain words and a page to start on."), (4.9, 7.8, "It opens Chrome", "The page's controls are read, not guessed."),
                                        (8.1, 11.4, "It types", "Then checks the text really landed."), (11.7, 13.6, "It clicks", "One step at a time, picked by Gemini."),
                                        (13.9, END, "It checks the answer", "Done only counts if the page proves it.")]):
    out.append(f'<g class="{show(f"cap{i}", a, b)}{"" if i == 4 else " hide"}"><text x="28" y="420" class="cap">{head}</text><text x="28" y="450" class="sub">{escape(line)}</text></g>')

# Cursor: (time, x, y). It rests between moves.
path = [(0, 700, 330), (4.9, 700, 330), (5.9, 528, 556), (8.7, 528, 556), (9.4, 610, 270), (12.0, 610, 270), (12.8, 872, 270), (14.0, 872, 270), (14.8, 770, 372), (TOTAL, 770, 372)]
css.append("@keyframes cur{" + "".join(f"{pct(t)}{{transform:translate({x}px,{y}px)}}" for t, x, y in path) + f"}}.cur{{transform:translate(770px,372px);animation:cur {TOTAL}s cubic-bezier(.45,.05,.25,1) infinite}}")
for i, (t, x, y) in enumerate([(6.0, 528, 556), (9.45, 610, 270), (12.9, 872, 270)]):
    css.append(f"@keyframes tap{i}{{0%,{pct(t)}{{transform:scale(.2);opacity:0}}{pct(t + .05)}{{opacity:1}}{pct(t + .5)},100%{{transform:scale(1);opacity:0}}}}.tap{i}{{transform-origin:{x}px {y}px;animation:tap{i} {TOTAL}s ease-out infinite}}")
    out.append(f'<circle cx="{x}" cy="{y}" r="26" class="ring hide tap{i}"/>')
out.append('<g class="cur"><path d="M0 0V25L6 19.500L10 29L14.500 27L10.500 18H19z" fill="#0b1620" stroke="#fff" stroke-width="1.800" stroke-linejoin="round"/></g>')

style = """text{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif}
.menu{font-size:13px;fill:#eaf4fc}.b{font-weight:700}.bar{font-size:13px;fill:#b7c9d6}.ln{fill:none;stroke:#fff;stroke-width:3;stroke-linecap:round;stroke-linejoin:round}
.mono{font:14.500px ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;fill:#b7c9d6}.cmd{fill:#fff}.ok{fill:#7be0a8}.done{fill:#ffd45c;font-weight:700}
.tab{font-size:13px;fill:#3b5263}.h{font-size:25px;font-weight:700;fill:#0d2536}.p{font-size:17px;fill:#0d2536}.soft{fill:#4d6678}.btn{font-size:16px;font-weight:600;fill:#fff;text-anchor:middle}
.focus{fill:none;stroke:#0a6ebd;stroke-width:3}.proof{fill:#c9f2da;stroke:#14794a;stroke-width:1.500}.ring{fill:#ffd45c;fill-opacity:.35;stroke:#ffd45c;stroke-width:3}
.cap{font-size:29px;font-weight:800;fill:#fff}.sub{font-size:18px;fill:#e0effa}
""" + "".join(css) + "\n@media (prefers-reduced-motion:reduce){*{animation:none!important}.hide,.focus,.downtext{opacity:0}}"
Path(__file__).with_name("mac-demo.svg").write_text(
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 600" role="img" aria-labelledby="t"><title id="t">A task is typed in Terminal on a Mac. The cursor opens Chrome, types Dune, clicks Search, and the answer is checked on the page.</title>'
    f'<style>{style}</style><defs><linearGradient id="sky" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#1c86cf"/><stop offset="1" stop-color="#0b4a8a"/></linearGradient></defs>{"".join(out)}</svg>\n')
