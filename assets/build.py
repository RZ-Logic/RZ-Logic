"""Builds every graphic on the RZ-Logic profile page as SVG.

Run:  python assets/build.py

Each file holds both themes: dark by default, light through a prefers-color-scheme rule.
Each graphic is drawn twice. The "-phone" one has larger type, for the 308 px column GitHub
gives a README on a 390 px screen.
A README <img> loads no web fonts and runs no scripts, so system fonts and CSS do all the work.
With animation switched off, every graphic shows its finished state.
"""
import json
import math
import random
import textwrap
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).parent

# ---------------------------------------------------------------- facts
# Copied from each repo's public README or evidence file, checked 2026-12-24.

# finagent-os: fixtures/wallet_data.json over fixtures/ledger_data.json, sorted by name. That is the order
# workflows/fao_reserve_recon_v1.json walks them in, so it is also the order of the ledger rows.
# The ledger side is client liabilities, so the ratio is held over owed. ADA's is below zero, so it has no ratio.
BALANCES = [("ADA", "owed < 0", False), ("BTC", "100.3%", True), ("ETH", "101.3%", True),
            ("SOL", "95.0%", False), ("USDC", "100.0%", True), ("USDT", "100.0%", True),
            ("XRP", "100.6%", True)]
# finagent-os: docs/evidence/cutover-2026-11-09.md, step 12, in plain words. The ledger's own event names, in order:
# STARTED, ASSET_RECONCILED seven times, HITL_REQUESTED, NOTIFICATION_SENT, HITL_APPROVAL_RECORDED, HITL_RESOLVED, COMMITTED.
LEDGER = (["Run started"] + [f"{a} checked" + ("" if ok else ", escalated") for a, _, ok in BALANCES]
          + ["Approval requested", "Slack notice sent", "First approval recorded", "Run approved", "Run committed"])
# RegisterBench: headline table, claude-sonnet-5, mean recall in percent.
# The two avoid-ai rows are one project, avoid-ai-writing, which ships its rules both ways.
RECALL = [("avoid-ai (prompt)", 74.9), ("stop-slop", 64.2), ("no-ai-slop", 62.6),
          ("the-antislop", 57.4), ("avoid-ai (code)", 46.7), ("unslop (code)", 28.7)]
# ai-usage-techniques: data/topics.json, entries per technique; the second list was in use from the start
RESULTS = [("T", [3, 14]), ("S", [40, 8, 5, 6, 3, 2, 2]), ("C", [19, 28, 11, 2, 8, 1, 4, 9]),
           ("V", [7, 32, 12, 4, 12, 2, 22, 4]), ("O", [21, 4, 3, 4]), ("M", [6, 10, 7, 21]), ("H", [6, 21, 0, 12])]
IN_USE = {"C8", "V2", "V3", "V4", "O1", "M1", "M2"}

# ---------------------------------------------------------------- theme
DARK = dict(bg="#0F0E0D", surface="#171614", raised="#1F1D1A", text="#ECEBE7", soft="#B4B1AB", mute="#8F8C86",
            ember="#D9573F", embert="#E0694F", hair="rgba(236,235,231,.10)", hair2="rgba(236,235,231,.22)", pulse="#FFFFFF")
LIGHT = dict(bg="#F0EDE6", surface="#F7F5F0", raised="#FCFBF8", text="#1A1816", soft="#47433C", mute="#675F58",
             ember="#C94026", embert="#A8361F", hair="rgba(26,24,22,.16)", hair2="rgba(26,24,22,.28)", pulse="#0B0A09")
BG, SURFACE, RAISED, TEXT, SOFT, MUTE, EMBER, EMBER_T, HAIR, HAIR2, PULSE = (
    f"var(--{k})" for k in DARK)


def _vars(theme):
    return "".join(f"--{k}:{v};" for k, v in theme.items())


STYLE = (
    "svg{" + _vars(DARK) + "}"
    "@media (prefers-color-scheme:light){svg{" + _vars(LIGHT) + "}}"
    ".mono{font-family:ui-monospace,'SFMono-Regular','Cascadia Mono',Consolas,'Liberation Mono',Menlo,monospace}"
    ".serif{font-family:Georgia,'Times New Roman',serif}"
    ".sans{font-family:-apple-system,'Segoe UI',Helvetica,Arial,sans-serif}"
    ".cap{letter-spacing:.09em}"
    ".pulse{fill:none;stroke-linecap:round;stroke-dasharray:4 96;animation:run 5s linear infinite}"
    ".slow{animation-duration:8s}"
    ".beat{animation:beat 3.2s ease-in-out infinite}"
    ".sign{animation:sign 9s ease-in-out infinite}"
    "@keyframes run{from{stroke-dashoffset:100}to{stroke-dashoffset:0}}"
    "@keyframes beat{0%,100%{opacity:.15}50%{opacity:.6}}"
    "@keyframes sign{0%,8%{stroke-dasharray:0 100;opacity:1}30%,94%{stroke-dasharray:100 0;opacity:1}100%{stroke-dasharray:100 0;opacity:0}}"
)
STILL = "@media (prefers-reduced-motion:reduce){*{animation:none!important}.pulse,.once,.during{display:none}}"


# ---------------------------------------------------------------- drawing kit
def svg(w, h, body, title, desc, css=""):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">'
        f"<title>{escape(title)}</title><desc>{escape(desc)}</desc><style>{STYLE}{css}{STILL}</style>{body}</svg>\n"
    )


def t(x, y, s, cls="sans", size=12, fill=TEXT, anchor="start", extra=""):
    a = "" if anchor == "start" else f' text-anchor="{anchor}"'
    return f'<text x="{x}" y="{y}" class="{cls}" font-size="{size}" fill="{fill}"{a} {extra}>{escape(s)}</text>'


def cap(x, y, s, fill=MUTE, size=9, anchor="start", extra=""):
    return t(x, y, s, "mono cap", size, fill, anchor, extra)


def halo(on=BG, w=7):
    return f'paint-order="stroke" stroke="{on}" stroke-width="{w}" stroke-linejoin="round"'


HALO = halo()


def line(d, color=TEXT, op=1.0, w=1.0, extra=""):
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-opacity="{op}" stroke-width="{w}" {extra}/>'


def dot(x, y, r, fill, extra=""):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" {extra}/>'


def ring(x, y, r, color=TEXT, fill=BG, w=1.3, extra=""):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{color}" stroke-width="{w}" {extra}/>'


def pulse(d, delay=0.0, color=PULSE, width=1.5, slow=False):
    cls = "pulse slow" if slow else "pulse"
    return f'<path d="{d}" pathLength="100" class="{cls}" stroke="{color}" stroke-width="{width}" style="animation-delay:-{delay:.2f}s"/>'


def checkpoint(x, y, r=7, on=BG):
    return (ring(x, y, round(r * 2.1, 1), EMBER, "none", 1, 'class="beat"')
            + ring(x, y, r, EMBER, on, 1.5) + dot(x, y, round(r * .36, 1), EMBER))


def leaf(x, y, on=BG):
    return ring(x, y, 5, TEXT, on) + dot(x, y, 1.8, TEXT)


def cross(x, y, r=5, w=1.8):
    return line(f"M{x - r},{y - r} L{x + r},{y + r} M{x + r},{y - r} L{x - r},{y + r}", EMBER, 1, w, 'stroke-linecap="round"')


def panel(w, h, fill=BG, r=6):
    return f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="{r}" fill="{fill}" stroke="{HAIR}"/>'


def signature(x, y, s):
    return (f'<g transform="translate({x},{y}) scale({s})" fill="none" stroke="{TEXT}" stroke-linecap="round" stroke-linejoin="round">'
            '<path class="sign" pathLength="100" stroke-width="3.6" d="M10,42 C15,6 25,2 27,20 C29,40 17,52 12,46 C7,39 26,24 37,21 '
            'C44,19 40,35 45,37 C51,39 53,23 59,23 C65,23 60,37 67,37 C74,37 75,25 82,25 C88,25 84,36 91,36 C100,36 104,27 114,27 '
            'C134,27 160,31 212,18"/><path stroke-width="2.4" stroke-opacity=".4" d="M2,57 H238"/></g>')


class Film:
    """A looping sequence: each element appears at its second and stays until the loop restarts."""

    def __init__(self, seconds):
        self.d, self.css, self.n = seconds, [], 0

    def _name(self):
        self.n += 1
        return f"f{self.n}"

    def at(self, sec, body):
        k, a = self._name(), 100 * sec / self.d
        self.css.append(f"@keyframes {k}{{0%,{a:.2f}%{{opacity:0}}{a + 1.6:.2f}%,96%{{opacity:1}}100%{{opacity:0}}}}")
        return f'<g style="animation:{k} {self.d}s linear infinite">{body}</g>'

    def between(self, start, end, body):
        k, a, b = self._name(), 100 * start / self.d, 100 * end / self.d
        self.css.append(f"@keyframes {k}{{0%,{a:.2f}%{{opacity:0}}{a + 1.2:.2f}%,{b:.2f}%{{opacity:1}}{b + 1.2:.2f}%,100%{{opacity:0}}}}")
        return f'<g class="during" opacity="0" style="animation:{k} {self.d}s linear infinite">{body}</g>'

    def travel(self, start, end, d, color=PULSE, w=2, stop=100):
        k, a, b = self._name(), 100 * start / self.d, 100 * end / self.d
        self.css.append(f"@keyframes {k}{{0%,{a:.2f}%{{stroke-dashoffset:9;opacity:1}}{b:.2f}%{{stroke-dashoffset:{-stop};opacity:1}}"
                        f"{b + .4:.2f}%,100%{{stroke-dashoffset:{-stop};opacity:0}}}}")
        return (f'<path d="{d}" pathLength="100" class="once" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" '
                f'stroke-dasharray="8 300" stroke-dashoffset="9" opacity="0" style="animation:{k} {self.d}s linear infinite"/>')


# ---------------------------------------------------------------- hero
HERO_ALT = ("AI automation architect in regulated finance. The design idea, drawn: many inputs pass one checkpoint; "
            "output that passes is signed by a person, output that fails is quarantined.")


def inflow(x0, cx, cy, top, bottom, n, bend, rnd):
    defs = (
        f'<defs><linearGradient id="in" gradientUnits="userSpaceOnUse" x1="{x0}" y1="0" x2="{cx}" y2="0">'
        f'<stop offset="0" stop-color="{TEXT}" stop-opacity="0"/><stop offset=".35" stop-color="{TEXT}" stop-opacity=".12"/>'
        f'<stop offset=".8" stop-color="{TEXT}" stop-opacity=".42"/><stop offset="1" stop-color="{TEXT}" stop-opacity=".64"/></linearGradient>'
        f'<linearGradient id="pk" gradientUnits="userSpaceOnUse" x1="{x0}" y1="0" x2="{cx}" y2="0">'
        f'<stop offset=".3" stop-color="{PULSE}" stop-opacity="0"/><stop offset=".75" stop-color="{PULSE}" stop-opacity=".9"/>'
        f'<stop offset="1" stop-color="{PULSE}"/></linearGradient></defs>')
    b, paths = [defs], []
    for i in range(n):
        y0 = top + i * (bottom - top) / (n - 1)
        yc = cy + (i - (n - 1) / 2) * .5
        hx = x0 + bend + rnd.random() * bend * 1.4
        d = f"M{x0},{y0:.1f} H{hx:.1f} C{hx + (cx - x0) * .47:.1f},{y0:.1f} {cx - (cx - x0) * .4:.1f},{yc:.1f} {cx},{yc:.1f}"
        paths.append(d)
        b.append(f'<path d="{d}" fill="none" stroke="url(#in)" opacity="{rnd.choice([.34, .42, .5, .6, .72, .9, 1])}"/>')
    for k, i in enumerate(range(1, n, max(2, n // 8))):
        b.append(pulse(paths[i], k * .83 + rnd.random(), "url(#pk)", 1.4, True))
    return "".join(b)


def hero():
    W, H, cx, cy = 880, 300, 668, 150
    b = [panel(W, H), inflow(430, cx, cy, 16, H - 16, 27, 32, random.Random(7))]
    signed, rej = f"M{cx},{cy} C706,{cy} 706,104 738,104", f"M{cx},{cy} C706,{cy} 706,200 756,200"
    b += [line(signed, TEXT, .7, 1.2), pulse(signed, .4, width=1.6), signature(743, 84, .44),
          cap(744, 128, "SIGNED BY A PERSON", SOFT, 8.4),
          line(rej, EMBER, 1, 1.3, 'stroke-dasharray="3 4.5" stroke-linecap="round"'), cross(772, 200, 6),
          cap(744, 226, "QUARANTINED", EMBER_T, 8.4), checkpoint(cx, cy), cap(cx, cy - 24, "CHECKPOINT", MUTE, 8.4, "middle"),
          cap(40, 60, "AI AUTOMATION ARCHITECT · REGULATED FINANCE", MUTE, 10.5),
          f'<text x="40" y="112" class="serif" font-size="42" fill="{TEXT}">Rizwan Ahmed<tspan font-size="20" fill="{MUTE}" dx="8">ACCA</tspan></text>',
          f'<text x="40" y="152" class="serif" font-size="22" fill="{TEXT}">The AI proposes. <tspan font-style="italic" fill="{EMBER_T}">A person decides.</tspan></text>',
          t(40, 188, "Evaluation harnesses, governed agents and retrieval systems", "sans", 13.5, SOFT),
          t(40, 208, "for work that gets audited. The checks live in code.", "sans", 13.5, SOFT),
          line("M40,238 H400", HAIR), cap(40, 262, "FOUNDER, VELOCYT · VELOCYT.CA", MUTE, 9.5)]
    return svg(W, H, "".join(b), "Rizwan Ahmed, ACCA", HERO_ALT)


def hero_phone():
    W, H, cx, cy = 400, 434, 224, 88
    b = [panel(W, H), inflow(0, cx, cy, 14, 162, 19, 22, random.Random(7))]
    signed, rej = f"M{cx},{cy} C254,{cy} 254,50 284,50", f"M{cx},{cy} C254,{cy} 254,128 326,128"
    b += [line(signed, TEXT, .7, 1.2), pulse(signed, .4, width=1.6), signature(288, 34, .37),
          cap(376, 76, "SIGNED", SOFT, 10, "end"),
          line(rej, EMBER, 1, 1.3, 'stroke-dasharray="3 4.5" stroke-linecap="round"'), cross(340, 128, 6),
          cap(376, 154, "QUARANTINED", EMBER_T, 10, "end"), checkpoint(cx, cy, 8), cap(cx + 18, cy - 27, "CHECKPOINT", MUTE, 10, "end"),
          cap(26, 206, "AI AUTOMATION ARCHITECT", MUTE, 11.5), cap(26, 223, "REGULATED FINANCE", MUTE, 11.5),
          f'<text x="26" y="268" class="serif" font-size="40" fill="{TEXT}">Rizwan Ahmed<tspan font-size="18" fill="{MUTE}" dx="8">ACCA</tspan></text>',
          f'<text x="26" y="303" class="serif" font-size="21.5" fill="{TEXT}">The AI proposes. <tspan font-style="italic" fill="{EMBER_T}">A person decides.</tspan></text>',
          t(26, 338, "Evaluation harnesses, governed agents and", "sans", 15.5, SOFT),
          t(26, 359, "retrieval systems for work that gets audited.", "sans", 15.5, SOFT),
          t(26, 380, "The checks live in code.", "sans", 15.5, SOFT),
          cap(26, 409, "FOUNDER, VELOCYT · VELOCYT.CA", MUTE, 10.5)]
    return svg(W, H, "".join(b), "Rizwan Ahmed, ACCA", HERO_ALT)


# ---------------------------------------------------------------- finagent-os replay
REPLAY_ALT = ("Replay of a test run on FinAgent OS's live system, 9 November 2026, on sample balances. Two of seven balances need a person, so the run is held. "
              "The account that started it tries to approve and is refused. Two other accounts approve, and the run commits with 13 ledger rows. "
              "One person signed in as each of the three demo accounts.")
HOLD = 3.7
T_ROW = [.2] + [.6 + i * .35 for i in range(7)] + [HOLD, 4.2, 7.6, 9.7, 9.7]
ACTORS = [("Aisha", "started it", 5.6, "REFUSED", "segregation of duties"),
          ("Sarah", "controller", 7.6, "RECORDED", "1 of 2"),
          ("Marcus", "CFO", 9.7, "APPROVED", "2 of 2")]
DASH = 'stroke-dasharray="3 4.5" stroke-linecap="round"'


def heading(x, y, name, size=14.5):
    return checkpoint(x + 4, y - 5, 4.5) + t(x + 20, y, name, "mono", size, TEXT)


def serif(x, y, size, plain, accent=""):
    tail = f'<tspan font-style="italic" fill="{EMBER_T}">{escape(accent)}</tspan>' if accent else ""
    return f'<text x="{x}" y="{y}" class="serif" font-size="{size}" fill="{TEXT}">{escape(plain)}{tail}</text>'


def idle(x, y, r):
    """The checkpoint before anything has been held."""
    return ring(x, y, r, HAIR2) + dot(x, y, round(r * .36, 1), HAIR2)


def person(x, y, r, color=TEXT):
    return ring(x, y, r, color) + dot(x, y, round(r * .34, 1), color)


def replay():
    W, H, f = 880, 356, Film(16)
    b = [panel(W, H), heading(30, 41, "finagent-os"), cap(848, 40, "TEST RUN ON THE LIVE SYSTEM · 9 NOV 2026", MUTE, 10, "end"),
         serif(30, 77, 24, "The account that started the run ", "can’t approve it."),
         t(30, 101, "A crypto reserve check on sample balances. Fixed rules hold the run, no AI involved, and the database decides who may approve.", "sans", 13, SOFT),
         t(30, 120, "I signed in as each demo account in turn, so it proves separate accounts, not separate people.", "sans", 13, MUTE),
         line("M30,137 H848", HAIR)]
    hx, hy = 292, 251
    # 1. balances
    b.append(cap(30, 161, "1  HELD AS % OF OWED", MUTE, 9.6))
    for i, (a, v, ok) in enumerate(BALANCES):
        y = 185 + i * 22
        body = t(30, y + 4, a, "mono", 12, SOFT if ok else TEXT) + t(138, y + 4, v, "mono", 12, SOFT if ok else EMBER_T, "end")
        body += ring(156, y, 4, HAIR2 if ok else EMBER, BG if ok else EMBER)
        b.append(f.at(T_ROW[i + 1], body))
        if not ok:
            d = f"M161,{y} C214,{y} 228,{hy} {hx - 12},{hy}"
            b.append(f.at(3.0, line(d, EMBER, .8, 1.2)) + f.travel(3.0, HOLD, d, EMBER, 2.4))
    # 2. the hold
    b += [cap(hx, 161, "2  CHECKPOINT", MUTE, 9.6, "middle"), idle(hx, hy, 11),
          f.at(HOLD, checkpoint(hx, hy, 11) + cap(hx, hy + 42, "HELD FOR TWO", MUTE, 9.6, "middle") + cap(hx, hy + 56, "APPROVALS", MUTE, 9.6, "middle"))]
    # 3. the approvals
    b.append(cap(396, 161, "3  WHO MAY APPROVE", MUTE, 9.6))
    for i, (who, role, sec, verdict, code) in enumerate(ACTORS):
        y = 197 + i * 54
        d = f"M396,{y} C352,{y} 350,{hy} {hx + 12},{hy}"
        b += [line(d, TEXT, .16, 1.2), person(402, y, 6)]
        if i == 0:
            b.append(f.travel(sec - .9, sec, d, EMBER, 2.4, 40))
            b.append(f.at(sec, line(d, BG, 1, 3) + line(d, EMBER, .9, 1.3, DASH) + dot(351, y + 27, 9, BG) + cross(351, y + 27, 4.5) + person(402, y, 6, EMBER)))
        else:
            b.append(f.travel(sec - .9, sec, d) + f.at(sec, line(d, TEXT, .8, 1.4) + person(402, y, 6)))
        b += [t(420, y - 1, who, "mono", 13.5, TEXT), t(420, y + 15, role, "sans", 12, MUTE)]
        col = EMBER_T if i == 0 else TEXT
        b.append(f.at(sec, cap(604, y - 1, verdict, col, 10, "end") + t(604, y + 15, code, "sans", 12, col if i == 0 else SOFT, "end")))
    # 4. the ledger
    b.append(cap(642, 161, "4  LEDGER, APPEND-ONLY", MUTE, 9.6))
    for i, row in enumerate(LEDGER):
        y = round(183 + i * 12.3, 1)
        hot = "escalated" in row
        b.append(f.at(T_ROW[i], t(642, y, f"{i + 1:02d}", "mono", 10.4, MUTE) + t(665, y, row, "mono", 10.4, EMBER_T if hot else (TEXT if i > 7 else SOFT))))
    # Not "both or neither": a run whose agent or starter was switched off is approved but never committed (migration 0019, step 16).
    b.append(f.at(T_ROW[-1], line("M752,310.5 H758 V331 H752", TEXT, .5) + t(765, 324.5, "one transaction", "sans", 11, MUTE)))
    return svg(W, H, "".join(b), "FinAgent OS: the account that started the run cannot approve it", REPLAY_ALT, "".join(f.css))


def replay_phone():
    W, H, f = 400, 652, Film(16)
    b = [panel(W, H), heading(24, 40, "finagent-os", 16), cap(24, 66, "TEST RUN ON THE LIVE SYSTEM · 9 NOV 2026", MUTE, 10.5),
         serif(24, 102, 25, "The account that started"), serif(24, 131, 25, "the run ", "can’t approve it.")]
    b += [t(24, 159 + i * 19, s, "sans", 14.5, SOFT) for i, s in enumerate((
        "A reserve check on sample balances. Fixed", "rules hold the run, no AI involved. I signed in", "as each demo account in turn: it proves", "separate accounts, not separate people."))]
    b += [line("M24,235 H376", HAIR), cap(24, 259, "HELD AS % OF OWED", MUTE, 10.5)]
    hx, hy = 200, 362
    for i, (a, v, ok) in enumerate(BALANCES):
        x = 44 + i * 52
        body = t(x, 285, a, "mono", 12.5, SOFT if ok else TEXT, "middle") + t(x, 302, v.replace(" ", ""), "mono", 10.8, MUTE if ok else EMBER_T, "middle")
        b.append(f.at(T_ROW[i + 1], body))
        if not ok:
            d = f"M{x},310 V{hy - 13}" if x == hx else f"M{x},310 C{x},{hy} {hx - 62},{hy} {hx - 13},{hy}"
            b.append(f.at(3.0, line(d, EMBER, .8, 1.3)) + f.travel(3.0, HOLD, d, EMBER, 2.6))
    # one trunk down the left; each account joins it on a branch of its own
    ys = [430, 482, 534]
    top = f"V414 Q32,400 46,400 H{hx - 14} Q{hx},400 {hx},{hy + 12}"
    b += [line(f"M32,{ys[-1] - 14} {top}", TEXT, .2, 1.3), idle(hx, hy, 11),
          f.at(HOLD, checkpoint(hx, hy, 11) + cap(hx + 36, hy - 3, "HELD FOR TWO", MUTE, 10.5) + cap(hx + 36, hy + 11, "APPROVALS", MUTE, 10.5))]
    for i, (who, role, sec, verdict, code) in enumerate(ACTORS):
        y, col = ys[i], EMBER_T if i == 0 else TEXT
        b += [line(f"M33,{y} H71" if i == 0 else f"M32,{y - 14} Q32,{y} 46,{y} H71", TEXT, .2, 1.3), person(78, y, 7)]
        if i == 0:
            b.append(f.travel(sec - .9, sec, f"M71,{y} H54", EMBER, 2.6))
            b.append(f.at(sec, line(f"M32.8,{y} H71", BG, 1, 3) + line(f"M71,{y} H59", EMBER, .9, 1.4, DASH) + cross(51, y, 4.5) + person(78, y, 7, EMBER)))
        else:
            d = f"M71,{y} H46 Q32,{y} 32,{y - 14} {top}"
            b.append(f.travel(sec - .9, sec, d, w=2.4) + f.at(sec, line(d, TEXT, .8, 1.4) + person(78, y, 7) + checkpoint(hx, hy, 11)))
        b += [t(98, y - 1, who, "mono", 15, TEXT), t(98, y + 16, role, "sans", 13, MUTE)]
        b.append(f.at(sec, cap(376, y - 1, verdict, col, 11, "end") + t(376, y + 16, code, "sans", 13, col if i == 0 else SOFT, "end")))
    b += [line("M24,566 H376", HAIR), cap(24, 590, "13 LEDGER ROWS, APPEND-ONLY", MUTE, 10.5)]
    for i, row in enumerate(LEDGER):
        hot, box = "escalated" in row, f'x="{24 + i * 27.5:.1f}" y="604" width="22" height="22" rx="2"'
        b.append(f'<rect {box} fill="{RAISED}" stroke="{HAIR2}"/>' + f.at(T_ROW[i], f'<rect {box} fill="{EMBER if hot else TEXT}"/>'))
    return svg(W, H, "".join(b), "FinAgent OS: the account that started the run cannot approve it", REPLAY_ALT, "".join(f.css))


# ---------------------------------------------------------------- icfr-agent-evals
EVALS_ALT = ("icfr-agent-evals, no results yet: criteria published 14 November 2026, 200 cases locked and 3,200 answers collected on 21 November, graded by AI "
             "on 24 November with the grades sealed, my first review by hand done on 12 December. My second look is next, then the grades are opened.")


def lock(x, y, s=1.0):
    return (f'<g transform="translate({x},{y}) scale({s})"><path d="M-4.5,-3 V-7 A4.5,4.5 0 0 1 4.5,-7 V-3" fill="none" stroke="{EMBER}" stroke-width="1.6"/>'
            f'<rect x="-7" y="-3" width="14" height="11" rx="1.5" fill="{EMBER}"/></g>')


def evals():
    W, H = 880, 283
    b = [panel(W, H), heading(30, 41, "icfr-agent-evals"), cap(848, 40, "IN PROGRESS · NO RESULTS YET", EMBER_T, 10, "end"),
         serif(30, 77, 24, "The pass criteria went public ", "a week before the evaluation ran."),
         t(30, 101, "Can an AI agent explain a crypto reserve variance without inventing anything? Four Claude models, 200 cases, four tries each.", "sans", 13, SOFT),
         t(30, 120, "The AI grader’s scores stay sealed until I finish my own review by hand, without knowing which model wrote which answer.", "sans", 13, MUTE),
         line("M30,137 H848", HAIR)]
    y, up, dn = 207, 181, 239
    main = f"M76,{y} H470"
    upper = f"M470,{y} C506,{y} 508,{up} 544,{up} H690"
    rest = f"M690,{up} H712 C742,{up} 740,{y} 766,{y} H802"
    lower = f"M470,{y} C500,{y} 502,{dn} 530,{dn}"
    out = f"M728,{dn} C748,{dn} 748,{y} 766,{y}"
    b += [line(main, TEXT, .5, 1.3), line(upper, TEXT, .5, 1.3), line(rest, TEXT, .35, 1.3, DASH), line(lower, EMBER, .9, 1.3), line(out, EMBER, .5, 1.3, DASH),
          pulse(main + upper.replace(f"M470,{y}", ""), 0, width=1.8, slow=True), pulse(main + lower.replace(f"M470,{y}", ""), 3.6, EMBER, 1.8, True)]
    for x, when, what in ((76, "14 NOV", "Criteria published"), (203, "21 NOV", "200 cases locked"), (330, "21 NOV", "3,200 answers"), (457, "24 NOV", "Graded by AI")):
        b += [leaf(x, y), t(x, y - 18, when, "mono", 11.5, TEXT, "middle"), t(x, y + 25, what, "sans", 12, SOFT, "middle")]
    b += [leaf(572, up), t(572, up - 18, "12 DEC", "mono", 11.5, TEXT, "middle"), t(572, up + 27, "My first review done", "sans", 12, SOFT, "middle"),
          checkpoint(690, up, 6), t(690, up - 18, "NEXT", "mono", 11.5, EMBER_T, "middle"), t(690, up + 27, "My second look", "sans", 12, TEXT, "middle"),
          f'<rect x="530" y="{dn - 14}" width="198" height="30" rx="3" fill="{SURFACE}" stroke="{EMBER}" stroke-opacity=".75"/>', lock(550, dn, .95),
          t(568, dn + 5, "Sealed until both are done", "sans", 12, TEXT),
          ring(808, y, 6, MUTE, BG, 1.3, 'stroke-dasharray="2.4 2.8"'), t(808, y - 18, "THEN", "mono", 11.5, MUTE, "middle"), t(808, y + 25, "Grades opened", "sans", 12, MUTE, "middle")]
    return svg(W, H, "".join(b), "icfr-agent-evals: pre-registered evaluation, no results yet", EVALS_ALT)


def evals_phone():
    W, H = 400, 642
    b = [panel(W, H), heading(24, 40, "icfr-agent-evals", 16), cap(24, 66, "IN PROGRESS · NO RESULTS YET", EMBER_T, 10.5),
         serif(24, 102, 25, "The pass criteria went public"), serif(24, 131, 25, "", "a week before the run."),
         t(24, 159, "Can an AI agent explain a crypto reserve", "sans", 14.5, SOFT), t(24, 178, "variance without inventing anything? Four", "sans", 14.5, SOFT),
         t(24, 197, "Claude models, 200 cases, four tries each.", "sans", 14.5, SOFT),
         t(24, 216, "The AI grader’s scores stay sealed until I", "sans", 14.5, MUTE), t(24, 235, "finish my own review, done blind.", "sans", 14.5, MUTE), line("M24,254 H376", HAIR)]
    rows = [("14 NOV", "Criteria published"), ("21 NOV", "200 cases locked"), ("21 NOV", "3,200 answers collected"),
            ("24 NOV", "Graded by AI, sealed"), ("12 DEC", "My first review done"), ("NEXT", "My second look"), ("THEN", "Grades opened")]
    y0, dy = 288, 52
    ys = [y0 + i * dy for i in range(len(rows))]
    seal, opened = ys[3] + 9, ys[6] + 9
    b += [line(f"M36,{y0} V{ys[5]}", TEXT, .5, 1.4), line(f"M36,{ys[5]} V{ys[6]}", TEXT, .35, 1.4, DASH), pulse(f"M36,{y0} V{ys[5]}", 0, width=2, slow=True),
          line(f"M232,{seal} H330 Q352,{seal} 352,{seal + 22} V{opened - 22} Q352,{opened} 330,{opened} H180", EMBER, .8, 1.4),
          dot(232, seal, 2.8, EMBER), dot(180, opened, 2.8, EMBER), dot(352, (seal + opened) / 2, 17, BG), lock(352, (seal + opened) / 2 + 1, 1.5)]
    for i, ((when, what), y) in enumerate(zip(rows, ys)):
        b.append(checkpoint(36, y, 7) if i == 5 else ring(36, y, 7, MUTE, BG, 1.4, 'stroke-dasharray="2.6 3"') if i == 6 else person(36, y, 6))
        col = EMBER_T if i == 5 else (MUTE if i == 6 else TEXT)
        b += [t(58, y - 4, when, "mono", 12, col), t(58, y + 14, what, "sans", 15, SOFT if i < 5 else col)]
    return svg(W, H, "".join(b), "icfr-agent-evals: pre-registered evaluation, no results yet", EVALS_ALT)


# ---------------------------------------------------------------- map
MAP = [
    ("EVIDENCE", "L", [("icfr-agent-evals", "criteria public first, grades sealed"), ("RegisterBench", "rule sets for AI prose, tested"),
                       ("ai-usage-techniques", "375 results on working with AI")]),
    ("AGENT SKILLS", "L", [("ai-workflow-skills", "eight research and review skills"), ("trip-planner", "hobby · ride plus transit, compared"),
                           ("snapshot-realism", "hobby · phone look, labelled as AI"), ("clean-thumbnail", "hobby · contrast checked by code")]),
    ("GOVERNED SYSTEMS", "R", [("finagent-os", "approval controls in Postgres"), ("regulated-rag", "citations validated in code"),
                               ("project-pulse", "AI digest, checked by code")]),
    ("AUTOMATION", "R", [("Immi-OS", "immigration firm operations"), ("outbound-engine", "outreach timed by buying signals"),
                         ("gpu-price-alert-bot", "hobby · deal alerts on Discord")]),
]
MAP_ALT = ("Thirteen public projects in four groups (evidence, agent skills, governed systems, automation), drawn around one idea: "
           "work is checked before it counts. The AI usage research is the companion study to the workflow skills.")


def project_map():
    W, H, hub = 880, 520, (440, 276)
    ys = {"EVIDENCE": [100, 158, 216], "AGENT SKILLS": [296, 352, 408, 464], "GOVERNED SYSTEMS": [112, 172, 232], "AUTOMATION": [328, 388, 448]}
    spine = {"EVIDENCE": (322, 158), "AGENT SKILLS": (322, 388), "GOVERNED SYSTEMS": (558, 172), "AUTOMATION": (558, 388)}
    b = [panel(W, H), f'<defs><pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r=".8" fill="{TEXT}" opacity=".12"/></pattern>'
         f'<radialGradient id="fade"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#000"/></radialGradient>'
         f'<mask id="m"><ellipse cx="{hub[0]}" cy="{hub[1]}" rx="330" ry="230" fill="url(#fade)"/></mask></defs>'
         f'<rect width="{W}" height="{H}" fill="url(#dots)" mask="url(#m)"/>',
         cap(32, 42, "PROJECT MAP", MUTE, 10.5), cap(W - 32, 42, f"{sum(len(m[2]) for m in MAP)} PUBLIC PROJECTS", MUTE, 10.5, "end")]
    edges, nodes, k = [], [], 0
    for name, side, leaves in MAP:
        sx, sy = spine[name]
        s = 1 if side == "L" else -1
        lx = 236 if side == "L" else 644
        # the trunk flattens early, so it reaches the hub between the two captions
        trunk = f"M{sx},{sy} C{sx + s * 34},{sy} {sx + s * 24},{hub[1]} {hub[0]},{hub[1]}"
        edges += [line(trunk, TEXT, .36, 1.2), pulse(trunk, k * 1.3, width=1.6)]
        for (label, desc), ly in zip(leaves, ys[name]):
            d = f"M{lx},{ly} C{lx + s * 46},{ly} {sx - s * 46},{sy} {sx},{sy}"
            edges += [line(d, TEXT, .24), pulse(d, k * .9 + .5, width=1.3, slow=True)]
            k += 1
            nodes.append(leaf(lx, ly))
            tx, anc = (lx - 14, "end") if side == "L" else (lx + 14, "start")
            nodes += [t(tx, ly - 1, label, "mono", 13, TEXT, anc), t(tx, ly + 15, desc, "sans", 11.2, MUTE, anc)]
        nodes += [dot(sx, sy, 4, EMBER), ring(sx, sy, 9, EMBER, "none", 1, 'stroke-opacity=".4"'),
                  cap(sx - s * 10, sy - 19 if sy < hub[1] else sy + 28, name, EMBER_T, 9.6, "start" if s > 0 else "end", HALO)]
    study = "M236,222 V290"
    edges += [line(study, EMBER, .9, 1.2, 'stroke-dasharray="2.5 3.5"'), pulse(study, 1, EMBER, 2, True)]
    nodes.append(t(246, 260, "companion study", "serif", 12.5, EMBER_T, "start", 'font-style="italic" ' + HALO))
    b += edges + nodes + [
        checkpoint(*hub, 10), t(hub[0], hub[1] - 36, "the checkpoint", "serif", 16, TEXT, "middle", 'font-style="italic"'),
        cap(hub[0], hub[1] + 44, "WORK IS CHECKED", MUTE, 9.6, "middle"), cap(hub[0], hub[1] + 58, "BEFORE IT COUNTS", MUTE, 9.6, "middle")]
    return svg(W, H, "".join(b), "Project map", MAP_ALT)


def map_phone():
    W, x, y = 400, 40, 60
    top, body = y, [checkpoint(x, y, 9), t(66, y - 2, "the checkpoint", "serif", 19, TEXT, "start", 'font-style="italic"'),
                    cap(66, y + 17, "WORK IS CHECKED BEFORE IT COUNTS", MUTE, 10.5)]
    y += 58
    for name, _, leaves in MAP:
        body += [dot(x, y, 4.5, EMBER), ring(x, y, 10, EMBER, "none", 1, 'stroke-opacity=".4"'), cap(66, y + 4, name, EMBER_T, 11)]
        last = y
        y += 32
        for label, desc in leaves:
            body += [line(f"M{x},{last + 10} V{y - 12} Q{x},{y} {x + 12},{y} H{x + 28}", TEXT, .3, 1.2), leaf(x + 34, y), t(x + 50, y + 5, label, "mono", 15, TEXT)]
            if desc.startswith("hobby"):
                body.append(cap(376, y + 4, "HOBBY", MUTE, 10.5, "end"))
            y += 29
        y += 14
    H = y - 12
    b = [panel(W, H), line(f"M{x},{top + 9} V{last}", TEXT, .4, 1.3), pulse(f"M{x},{last} V{top + 9}", 0, width=2, slow=True)] + body
    return svg(W, H, "".join(b), "Project map", MAP_ALT)


# ---------------------------------------------------------------- cards
# Every v_ function draws one card's picture under the rule at height y and returns it with its lowest point.
# p is True for the phone version.
def card(name, tag, desc, viz, foot, p):
    lines = textwrap.wrap(desc, 49 if p else 56, break_on_hyphens=False)
    mark = lambda x, y, r: ring(x, y, r, EMBER, SURFACE, 1.4) + dot(x, y, round(r * .36, 1), EMBER)
    if p:
        y = 88 + 20 * len(lines)
        pic, low = viz(y, p)
        W, H = 400, round(low + 44)
        b = [panel(W, H, SURFACE, 5), mark(29.4, 34.8, 5.4), t(44, 40, name, "mono", 16, TEXT), cap(24, 65, tag, MUTE, 10.5), line(f"M24,{y} H376", HAIR)]
        b += [t(24, 91 + i * 20, s, "sans", 14.5, SOFT) for i, s in enumerate(lines)]
        b += [pic, cap(24, H - 18, foot, MUTE, 10.5)]
    else:
        W, H, y = 400, 214, 89
        b = [panel(W, H, SURFACE, 5), mark(26.8, 30, 4.8), t(40, 34.5, name, "mono", 14.5, TEXT),
             cap(378, 34, tag, MUTE, 9.6, "end"), line(f"M22,{y} H378", HAIR)]
        b += [t(22, 59 + i * 17, s, "sans", 13, SOFT) for i, s in enumerate(lines)]
        b += [viz(y, p)[0], cap(22, 202, foot, MUTE, 9.6)]
    return svg(W, H, "".join(b), name, desc)


def v_rag(y, p):
    x, r = (24, 32) if p else (22, 28)
    cx, cy, c = x + r + 3, y + (54 if p else 50), 2 * math.pi * r
    b = [ring(cx, cy, r, HAIR2, "none", 6),
         f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{EMBER}" stroke-width="6" stroke-dasharray="{c * 32 / 38:.1f} {c:.1f}" transform="rotate(-90 {cx} {cy})"/>',
         t(cx, cy + 6, "84%", "serif", 19 if p else 17, TEXT, "middle"),
         t(cx + r + 14, cy - 4, "faithful to the source", "sans", 15 if p else 12, TEXT), t(cx + r + 14, cy + (16 if p else 12), "38 claims graded by hand", "sans", 13.5 if p else 11.2, MUTE)]

    def squares(x0, y0, n, size, step, refused):
        for i in range(n):
            sx = round(x0 + i * step, 1)
            box = f'<rect x="{sx}" y="{y0}" width="{size}" height="{size}" rx="1.5" '
            b.append(box + (f'fill="none" stroke="{EMBER}" stroke-width="1.1"/>' + cross(round(sx + size / 2, 1), y0 + size / 2, size * .22, 1.2) if refused
                            else f'fill="{TEXT}" opacity=".85"/>'))
    if p:
        squares(24, y + 104, 12, 13, 16.6, False)
        squares(246.8, y + 104, 8, 13, 16.6, True)
        b += [t(24, y + 137, "12 in scope: section found", "sans", 12.8, MUTE), t(376, y + 137, "8 out of scope: refused", "sans", 12.8, MUTE, "end")]
    else:
        squares(235, y + 17, 12, 9.5, 12.13, False)
        squares(235, y + 57, 8, 9.5, 12.13, True)
        b += [t(235, y + 42, "12 in scope: section found", "sans", 11.2, MUTE), t(235, y + 82, "8 out of scope: refused", "sans", 11.2, MUTE)]
    return "".join(b), y + 139


def v_registerbench(y, p):
    x0, full, top, step, size, h, right = (161, 160, 23, 21, 12.5, 9, 376) if p else (136, 196, 15, 14.6, 10.4, 7.5, 378)
    b = []
    for i, (lab, v) in enumerate(RECALL):
        cy, pair = y + top + i * step, lab.startswith("avoid-ai")
        b += [t(x0 - 9, round(cy + size * .34, 1), lab, "mono", size, TEXT if pair else MUTE, "end"),
              f'<rect x="{x0}" y="{cy - h / 2:.1f}" width="{full}" height="{h}" rx="1" fill="{TEXT}" opacity=".06"/>',
              f'<rect x="{x0}" y="{cy - h / 2:.1f}" width="{full * v / 100:.1f}" height="{h}" rx="1" fill="{EMBER if pair else TEXT}" opacity="{1 if pair else .42}"/>',
              t(right, round(cy + size * .34, 1), f"{v}%", "mono", size, TEXT if pair else MUTE, "end")]
    return "".join(b), y + top + 5 * step + 8


def v_research(y, p):
    x, base, unit, step, gap, w, size = (24.0, y + 112, 2.3, 9.1, 2.4, 1.15, 13) if p else (22.0, y + 95, 2.05, 9.2, 2.6, 1.05, 11.2)
    b, tops = [], {}
    for g, counts in RESULTS:
        for i, n in enumerate(counts):
            key = f"{g}{i + 1}"
            hot = key in IN_USE
            if n:
                b.append(line("".join(f"M{x:.1f},{base - j * unit:.2f}h6.6" for j in range(n)), EMBER if hot else TEXT, 1 if hot else .62, w))
            else:
                b.append(f'<rect x="{x + .5:.1f}" y="{base - 4}" width="5.6" height="4" fill="none" stroke="{MUTE}" stroke-width=".9"/>')
            tops[key] = (round(x + 11, 1), round(base - n * unit + 9, 1))
            x += step
        x += gap
    b += [t(*tops["S1"], "define completion, 40" if p else "define completion, 40 results", "sans", size, SOFT),
          t(*tops["V2"], "fresh-context review, 32" if p else "review in a fresh context, 32", "sans", size, EMBER_T),
          t(367 if p else 369, y + (23.5 if p else 16), "already in my routine", "sans", size, MUTE, "end"), dot(373 if p else 375, y + (19 if p else 12), 3, EMBER)]
    return "".join(b), base + 2


def v_skills(y, p):
    x = 24 if p else 22
    q = lambda yy, *runs: (f'<text x="{x}" y="{yy}" class="serif" font-size="{14.6 if p else 13.2}" font-style="italic" fill="{SOFT}">'
                           + "".join(f'<tspan fill="{EMBER_T}">{s}</tspan>' if hot else s for s, hot in runs) + "</text>")
    one, two = ("identified", "two unreconciled supplier accounts.”") if p else ("identified two", "unreconciled supplier accounts.”")
    a, z, ask, ans, size = (30, 51, 82, 109, 15) if p else (23, 40, 65, 87, 13)
    w = round(size * 4.8)
    b = [q(y + a, ("“As at ", 0), ("31 March", 1), (f", our quarterly review {one}", 0)), q(y + z, (two, 0)),
         t(x, y + ask, "When were they first identified?", "sans", 14 if p else 11.8, MUTE),
         t(x, y + ans, "31 March", "mono", size, MUTE), line(f"M{x},{y + ans - 4} H{x + w + 4}", EMBER, 1, 1.6),
         line(f"M{x + w + 20},{y + ans - 4} h30 m-5,-4.5 l5,4.5 l-5,4.5", TEXT, .5, 1.2), t(x + w + 64, y + ans, "Not stated", "mono", size, TEXT)]
    return "".join(b), y + ans + 4


def v_immi(y, p):
    xs, cy = ([54, 127, 200, 273, 346], y + 42) if p else ([46, 122, 198, 274, 350], y + 37)
    b = [line(f"M{a + 9},{cy} H{z - 9}", TEXT, .4, 1.2) for a, z in zip(xs, xs[1:])] + [pulse(f"M{xs[0] + 9},{cy} H{xs[-1] - 9}", 0, width=1.7)]
    for i, x in enumerate(xs):
        if i in (0, 3):
            b.append(f'<path d="M{x},{cy - 8} l8,8 l-8,8 l-8,-8 z" fill="{SURFACE}" stroke="{TEXT}" stroke-width="1.4"/>')
        else:
            b.append(checkpoint(x, cy, 7, SURFACE) if i == 4 else ring(x, cy, 7, TEXT, SURFACE, 1.4))
    for x, a, c in zip(xs, ("Law text", "Outline", "Letter", "Citations", "Review"), ("code", "AI", "AI", "code check", "consultant")):
        b += [t(x, cy + (32 if p else 28), a, "sans", 14 if p else 12, TEXT, "middle"),
              t(x, cy + (50 if p else 43), c, "sans", 12.8 if p else 11, EMBER_T if c == "consultant" else MUTE, "middle")]
    return "".join(b), cy + 53


def v_pulse(y, p):
    x0, step, w, h, top, size = (24, 44.9, 37.7, 31, 20, 14) if p else (22, 45, 37, 28, 17, 12)
    b = []
    for i in range(8):
        x = round(x0 + i * step, 1)
        box = f'<rect x="{x}" y="{y + top}" width="{w}" height="{h}" rx="2" '
        b.append(box + (f'fill="{TEXT}" opacity=".82"/>' if i < 4 else
                        f'fill="none" stroke="{EMBER}" stroke-dasharray="3 3.4" stroke-width="1.2"/>' + cross(round(x + w / 2, 1), y + top + h / 2, 4, 1.5)))
    a, c = (74, 100) if p else (65, 87)
    b += [t(x0, y + a, "4 active projects named", "sans", size, SOFT), t(round(x0 + 4 * step, 1), y + a, "4 left out", "sans", size, EMBER_T),
          t(x0, y + c, "Coverage check:", "sans", size, MUTE), t(x0 + (110 if p else 94), y + c, "WARN", "mono", size + .5, EMBER_T),
          t(x0 + (152 if p else 130), y + c, "shown with the digest", "sans", size, MUTE)]
    return "".join(b), y + c + 4


def v_gpu(y, p):
    x0, span, size, rows, bottom = (122, 200, 14, (44, 84), 104) if p else (112, 218, 12, (32, 64), 78)
    X = lambda v: round(x0 + (v - .7) / .3 * span, 1)
    b, note = [], halo(SURFACE, 9)
    for v in (.7, .8, .9, 1.0):
        b += [line(f"M{X(v)},{y + 10} V{y + bottom}", HAIR), t(X(v), y + bottom + (17 if p else 13), f"{v:.1f}", "mono", 12 if p else 10, MUTE, "middle")]
    for (lab, v1), dy in zip((("Precision", .746), ("Recall", .812)), rows):
        cy, d = y + dy, f"M{X(v1)},{y + dy} H{X(1.0)}"
        b += [t(24 if p else 22, cy + 4, lab, "sans", size, SOFT), line(d, TEXT, .35, 1.4), pulse(d, 1.0 if lab == "Recall" else 0, width=1.7),
              ring(X(v1), cy, 4.6, SOFT, SURFACE), dot(X(1.0), cy, 5.2, EMBER),
              t(X(v1), cy - 11, f"v1 {v1:.3f}", "mono", 12 if p else 10, SOFT, "middle", note), t(X(1.0), cy - 11, "v2", "mono", 12 if p else 10, TEXT, "middle", note),
              t(X(1.0) + 11, cy + 4, "1.000", "mono", 12.5 if p else 10.8, TEXT)]
    return "".join(b), y + bottom + 20


def v_trip(y, p):
    # trip-planner-skill README: Milton to Square One, a weekday at 21:00. Height is cost from zero, left to right is arrival time.
    x0, right, per_min, per_dollar, base, size = (24, 376, 3.0, 2.45, y + 120, 13.2) if p else (22, 378, 3.05, 2.0, y + 97, 11.6)
    pts = [(5, 40, "Ride all the way, $40", "21:35"), (21, 32, "Ride + bus, $32", "21:51"), (35, 25, "Ride + GO bus, $25", "22:05"), (103, 7.75, "Transit only, $8", "23:13")]
    b = [line(f"M{x0},{base} H{right}", HAIR2)]
    for i, (m, cost, lab, at) in enumerate(pts):
        x, top, hot = round(x0 + m * per_min, 1), round(base - cost * per_dollar, 1), i == 1
        b += [line(f"M{x},{top} V{base}", EMBER if hot else TEXT, .8 if hot else .3, 1.4), dot(x, top, 5.4, EMBER) if hot else ring(x, top, 4.4, TEXT, SURFACE)]
        tx, ty, anc = (right, round(top - 13, 1), "end") if i == 3 else (x + 10, round(top + (3 if p else 2), 1), "start")
        b.append(t(tx, ty, f"{lab}, {at}", "sans", size, EMBER_T if hot else SOFT, anc))
    b.append(t(x0 + 35 * per_min + 12, base - 7, "arrives later →", "sans", size - .6, MUTE))
    return "".join(b), base + 4


def v_snapshot(y, p):
    x0, w, gap, top, h, size = (24, 112, 8, 18, 66, 14) if p else (22, 112, 10, 13, 50, 11.8)
    rnd, b = random.Random(3), []
    for k, (lab, note) in enumerate((("Camera", "no effects added"), ("Edited", "no effects added"), ("Generated", "texture added"))):
        x, yy, last = x0 + k * (w + gap), y + top, k == 2
        b += [f'<rect x="{x}" y="{yy}" width="{w}" height="{h}" rx="2" fill="{RAISED}" stroke="{HAIR2}"/>', dot(x + 82, round(yy + h * .32, 1), 7.5, TEXT, 'opacity=".22"'),
              f'<path d="M{x},{yy + h * .72:.1f} C{x + 28},{yy + h * .46:.1f} {x + 46},{yy + h * .82:.1f} {x + 70},{yy + h * .62:.1f} S{x + 100},{yy + h * .54:.1f} {x + w},{yy + h * .7:.1f} V{yy + h} H{x} Z" fill="{TEXT}" opacity=".12"/>']
        if k == 1:   # the part an editor changed
            b.append(f'<rect x="{x + 14}" y="{yy + 9}" width="34" height="{h * .5:.1f}" rx="2" fill="{TEXT}" fill-opacity=".07" stroke="{SOFT}" stroke-width="1" stroke-dasharray="3 2.6"/>')
        if last:     # before and after the script, split down the middle
            b += [dot(round(x + w / 2 + 2 + rnd.random() * (w / 2 - 4), 1), round(yy + 2 + rnd.random() * (h - 4), 1), .75, TEXT, f'opacity="{rnd.choice([.35, .55, .8])}"') for _ in range(120)]
            b.append(line(f"M{x + w / 2},{yy} V{yy + h}", EMBER, 1, 1.3))
        b += [t(x, yy + h + (20 if p else 16), lab, "sans", size, EMBER_T if last else SOFT), t(x, yy + h + (37 if p else 30), note, "sans", 12.4 if p else 10.8, MUTE)]
    return "".join(b), y + top + h + 40


def v_thumb(y, p):
    base, frames, size = (y + 92, ((24, 122.3, 68.8), (157, 55, 68.8), (224, 38.7, 68.8)), 13) if p else (y + 79, ((22, 124.4, 70), (157, 56, 70), (227, 39.4, 70)), 10.8)
    b = []
    for (x, w, h), lab in zip(frames, ("16:9", "4:5", "9:16")):
        yy = round(base - h, 1)
        b += [f'<rect x="{x}" y="{yy}" width="{w}" height="{h}" rx="2" fill="{RAISED}" stroke="{HAIR2}"/>',
              f'<path d="M{x},{yy + h * .62:.1f} L{x + w * .35:.1f},{yy + h * .38:.1f} L{x + w * .6:.1f},{yy + h * .55:.1f} L{x + w:.1f},{yy + h * .3:.1f} V{base} H{x} Z" fill="{TEXT}" opacity=".09"/>',
              f'<rect x="{x + 7}" y="{base - 30}" width="13" height="2" fill="{EMBER}"/><rect x="{x + 7}" y="{base - 23}" width="{w * .58:.1f}" height="5" rx="1" fill="{TEXT}"/>'
              f'<rect x="{x + 7}" y="{base - 13}" width="{w * .36:.1f}" height="5" rx="1" fill="{TEXT}" opacity=".6"/>',
              t(x, base + (19 if p else 16), lab, "mono", size, MUTE)]
    b += [t(376 if p else 378, base - (48 if p else 45) + i * (20 if p else 17), s, "sans", 13.4 if p else 11.8, SOFT if i == 0 else MUTE, "end")
          for i, s in enumerate(("A/B pair", "up to 4K", "contrast tested"))]
    return "".join(b), base + 22


CARDS = {
    "regulated-rag": ("regulated-rag", "RETRIEVAL", "Answers questions on US debt-collection law. Code checks that every cited passage was retrieved.",
                      v_rag, "20 TEST QUESTIONS, EVERY REFUSAL GIVES A REASON"),
    "registerbench": ("RegisterBench", "BENCHMARK", "I tested five public rule sets for spotting AI-sounding prose. One finds 74.9% as a prompt, 46.7% as code.",
                      v_registerbench, "122 PLANTED EXAMPLES · PROMPTS RUN ON SONNET 5"),
    "ai-usage-techniques": ("ai-usage-techniques", "RESEARCH", "How AI teams split work, catch mistakes and check facts. 375 published results, plus my own tests.",
                            v_research, "37 TECHNIQUES: TALL IS MORE STUDIED, NOT BETTER"),
    "ai-workflow-skills": ("ai-workflow-skills", "RESEARCH PREVIEW", "Eight research and review skills for Claude Code and Codex. One asks what a date belongs to.",
                           v_skills, "31 MARCH IS THE DATE THE REVIEW COVERED"),
    "immi-os": ("Immi-OS", "NOT LIVE YET", "Automation for Canadian immigration firms. The licensed consultant keeps every legal decision.",
                v_immi, "DRAFTING TESTED ON SYNTHETIC RECORDS ONLY"),
    "project-pulse": ("project-pulse", "DEMO BUILD", "An agent writes a short weekly project digest. Code checks it before a person does.",
                      v_pulse, "THE CHECK NAMES WHAT THE DIGEST LEFT OUT"),
    "gpu-price-alert-bot": ("gpu-price-alert-bot", "HOBBY · DISCORD BOT", "A ping when the exact GPU you want drops under your price at one of six Canadian retailers.",
                            v_gpu, "397 UNSEEN ROWS · 95% LOWER BOUND 0.985 ON BOTH"),
    "trip-planner-skill": ("trip-planner-skill", "HOBBY · AGENT SKILL", "Checks every transit hub a ride can reach, then compares arrival time and cost.",
                           v_trip, "AT 9 PM: RIDE + BUS IS $8 LESS, 16 MIN LATER"),
    "snapshot-realism-skill": ("snapshot-realism-skill", "HOBBY · AGENT SKILL", "Gives AI images the look of an ordinary phone photo and labels the file as AI-generated.",
                               v_snapshot, "IF THE LABEL IS WRONG, NOTHING IS SAVED"),
    "clean-thumbnail-skill": ("clean-thumbnail-skill", "HOBBY · AGENT SKILL", "Thumbnails from real images and quiet type, for YouTube, feeds and Shorts. Runs on your computer.",
                              v_thumb, "NO GENERATED SCENERY OR LETTERING"),
}

WIDE = {"hero": hero, "hero-phone": hero_phone, "replay": replay, "replay-phone": replay_phone,
        "evals": evals, "evals-phone": evals_phone, "map": project_map, "map-phone": map_phone}


def main():
    assert sum(sum(c) for _, c in RESULTS) == 375 and sum(len(c) for _, c in RESULTS) == 37
    assert len(LEDGER) == len(T_ROW) == 13
    files = {f"{name}.svg": draw() for name, draw in WIDE.items()}
    for slug, spec in CARDS.items():
        files[f"nodes/{slug}.svg"] = card(*spec, False)
        files[f"nodes/{slug}-phone.svg"] = card(*spec, True)
    (OUT / "nodes").mkdir(exist_ok=True)
    for name, body in files.items():
        (OUT / name).write_text(body, encoding="utf-8", newline="\n")
    print("built", len(files), "files")


if __name__ == "__main__":
    main()
