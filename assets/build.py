"""Builds the profile graphics (hero, project map, project node cards) as SVG.

Run:  python assets/build.py
Style follows velocyt.ca (Night Desk): warm black, off-white hairlines, one ember accent.
No external fonts or scripts, so the files render inside a GitHub README <img>.
"""
import random
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).parent
BG, SURFACE, RAISED = "#0F0E0D", "#171614", "#1F1D1A"
TEXT, SOFT, MUTE, FAINT = "#ECEBE7", "#B4B1AB", "#8A8781", "#6F6C67"
EMBER, EMBER_T = "#D9573F", "#E0694F"
HAIR, HAIR2 = "rgba(236,235,231,.10)", "rgba(236,235,231,.20)"

STYLE = """<style>
.mono{font-family:ui-monospace,'SFMono-Regular','Cascadia Mono',Consolas,'Liberation Mono',Menlo,monospace}
.serif{font-family:Georgia,'Times New Roman',serif}
.sans{font-family:-apple-system,'Segoe UI',Helvetica,Arial,sans-serif}
.cap{letter-spacing:.12em}
.pulse{fill:none;stroke-linecap:round;stroke-dasharray:4 96;animation:run 5s linear infinite}
.slow{animation-duration:8s}
.beat{animation:beat 3.2s ease-in-out infinite}
@keyframes run{from{stroke-dashoffset:100}to{stroke-dashoffset:0}}
@keyframes beat{0%,100%{opacity:.15}50%{opacity:.6}}
@media (prefers-reduced-motion:reduce){.pulse{display:none}.beat{animation:none}}
</style>"""


def svg(w, h, body, title, desc):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">'
        f"<title>{escape(title)}</title><desc>{escape(desc)}</desc>{STYLE}{body}</svg>\n"
    )


def t(x, y, s, cls="sans", size=12, fill=TEXT, anchor="start", extra=""):
    return (
        f'<text x="{x}" y="{y}" class="{cls}" font-size="{size}" fill="{fill}" '
        f'text-anchor="{anchor}" {extra}>{escape(s)}</text>'
    )


HALO = f'paint-order="stroke" stroke="{BG}" stroke-width="7" stroke-linejoin="round"'


def cap(x, y, s, fill=MUTE, size=8.5, anchor="start", extra=""):
    return t(x, y, s, "mono cap", size, fill, anchor, extra)


def pulse(d, delay=0.0, color="#FFFFFF", width=1.5, slow=False):
    cls = "pulse slow" if slow else "pulse"
    return (
        f'<path d="{d}" pathLength="100" class="{cls}" stroke="{color}" stroke-width="{width}" '
        f'style="animation-delay:-{delay:.2f}s"/>'
    )


def checkpoint(x, y, r=7):
    return (
        f'<circle cx="{x}" cy="{y}" r="{r * 2.1:.1f}" fill="none" stroke="{EMBER}" class="beat"/>'
        f'<circle cx="{x}" cy="{y}" r="{r}" fill="{BG}" stroke="{EMBER}" stroke-width="1.5"/>'
        f'<circle cx="{x}" cy="{y}" r="{r * .36:.1f}" fill="{EMBER}"/>'
    )


# ---------------------------------------------------------------- hero
def hero():
    W, H = 880, 300
    rnd = random.Random(7)
    cx, cy = 668, 150
    b = [f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="6" fill="{BG}" stroke="{HAIR}"/>']
    b.append(
        f'<defs><linearGradient id="in" gradientUnits="userSpaceOnUse" x1="430" y1="0" x2="{cx}" y2="0">'
        f'<stop offset="0" stop-color="{TEXT}" stop-opacity="0"/>'
        f'<stop offset=".35" stop-color="{TEXT}" stop-opacity=".10"/>'
        f'<stop offset=".8" stop-color="{TEXT}" stop-opacity=".40"/>'
        f'<stop offset="1" stop-color="{TEXT}" stop-opacity=".62"/></linearGradient>'
        f'<linearGradient id="pk" gradientUnits="userSpaceOnUse" x1="430" y1="0" x2="{cx}" y2="0">'
        f'<stop offset=".3" stop-color="#fff" stop-opacity="0"/><stop offset=".75" stop-color="#fff" stop-opacity=".9"/>'
        f'<stop offset="1" stop-color="#fff"/></linearGradient></defs>'
    )
    n, paths = 27, []
    for i in range(n):
        y0 = 16 + i * (H - 32) / (n - 1)
        yc = cy + (i - (n - 1) / 2) * 0.5
        hx = 462 + rnd.random() * 46
        d = f"M430,{y0:.1f} H{hx:.1f} C{hx + 112:.1f},{y0:.1f} {cx - 96},{yc:.1f} {cx},{yc:.1f}"
        paths.append(d)
        op = rnd.choice([.34, .42, .5, .6, .72, .9, 1])
        b.append(f'<path d="{d}" fill="none" stroke="url(#in)" opacity="{op}"/>')
    for k, i in enumerate([1, 5, 8, 12, 15, 19, 22, 25]):
        b.append(pulse(paths[i], delay=k * 0.83 + rnd.random(), color="url(#pk)", width=1.4, slow=True))

    signed = f"M{cx},{cy} C712,{cy} 716,104 752,104"
    rej = f"M{cx},{cy} C712,{cy} 716,200 768,200"
    b.append(f'<path d="{signed}" fill="none" stroke="{TEXT}" stroke-opacity=".7" stroke-width="1.2"/>')
    b.append(pulse(signed, 0.4, width=1.6))
    b.append(
        f'<g transform="translate(756,88) scale(.38)" fill="none" stroke="{TEXT}" stroke-linecap="round" stroke-linejoin="round">'
        '<path stroke-width="3.6" d="M10,42 C15,6 25,2 27,20 C29,40 17,52 12,46 C7,39 26,24 37,21 C44,19 40,35 45,37 '
        'C51,39 53,23 59,23 C65,23 60,37 67,37 C74,37 75,25 82,25 C88,25 84,36 91,36 C100,36 104,27 114,27 C134,27 160,31 212,18"/>'
        '<path stroke-width="2.4" stroke-opacity=".4" d="M2,57 H238"/></g>'
    )
    b.append(cap(757, 127, "SIGNED BY A PERSON", SOFT, 8))
    b.append(f'<path d="{rej}" fill="none" stroke="{EMBER}" stroke-width="1.3" stroke-dasharray="3 4.5" stroke-linecap="round"/>')
    b.append(f'<path d="M778,194 l12,12 M790,194 l-12,12" stroke="{EMBER}" stroke-width="1.8" stroke-linecap="round"/>')
    b.append(cap(757, 226, "QUARANTINED", EMBER_T, 8))
    b.append(checkpoint(cx, cy))
    b.append(cap(cx, cy - 24, "CHECKPOINT", MUTE, 8, "middle"))

    b.append(cap(40, 60, "AI AUTOMATION ARCHITECT · REGULATED FINANCE", MUTE, 10))
    b.append(
        f'<text x="40" y="112" class="serif" font-size="42" fill="{TEXT}">Rizwan Ahmed'
        f'<tspan font-size="20" fill="{MUTE}" dx="8">ACCA</tspan></text>'
    )
    b.append(
        f'<text x="40" y="152" class="serif" font-size="22" fill="{TEXT}">The AI proposes. '
        f'<tspan font-style="italic" fill="{EMBER_T}">A person decides.</tspan></text>'
    )
    b.append(t(40, 188, "Evaluation harnesses, governed agents and retrieval systems", "sans", 13, SOFT))
    b.append(t(40, 207, "for work that gets audited. The checks live in code.", "sans", 13, SOFT))
    b.append(f'<path d="M40,238 H400" stroke="{HAIR}"/>')
    b.append(cap(40, 262, "FOUNDER, VELOCYT · VELOCYT.CA", FAINT, 9))
    return svg(W, H, "".join(b), "Rizwan Ahmed, ACCA",
               "AI automation architect in regulated finance. Many inputs pass one checkpoint; "
               "output that passes is signed by a person, output that fails is quarantined.")


# ---------------------------------------------------------------- map
def project_map():
    W, H = 880, 500
    hub = (440, 258)
    clusters = [
        ("EVALS", (322, 158), "L", -18, [
            ("RegisterBench", "anti-slop rulesets, measured", 128, True),
            ("icfr-agent-evals", "pre-registered agent evals, in progress", 190, False)]),
        ("AGENT SKILLS · HOBBY", (322, 372), "L", 26, [
            ("trip-planner", "ride plus transit, every hub checked", 318, True),
            ("snapshot-realism", "phone-photo look, origin labelled", 374, True),
            ("clean-thumbnail", "editorial thumbnails, contrast checked", 430, True)]),
        ("GOVERNED SYSTEMS", (558, 158), "R", -18, [
            ("FinAgent OS", "approval controls in Postgres", 98, True),
            ("regulated-rag", "citations validated in code", 158, True),
            ("project-pulse", "validated digests, audit ledger", 218, True)]),
        ("AUTOMATION", (558, 372), "R", 26, [
            ("Immi-OS", "immigration firm operating system", 318, True),
            ("gpu-price-alert-bot", "hobby · deal alerts, matcher measured", 374, True),
            ("outbound-engine", "11-workflow signal state machine", 430, True)]),
    ]
    b = [f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="6" fill="{BG}" stroke="{HAIR}"/>']
    # dot field
    b.append(f'<defs><pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse">'
             f'<circle cx="1" cy="1" r=".8" fill="{TEXT}" opacity=".09"/></pattern>'
             f'<radialGradient id="fade"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#000"/></radialGradient>'
             f'<mask id="m"><ellipse cx="{hub[0]}" cy="{hub[1]}" rx="330" ry="230" fill="url(#fade)"/></mask></defs>')
    b.append(f'<rect width="{W}" height="{H}" fill="url(#dots)" mask="url(#m)"/>')
    b.append(cap(32, 40, "PROJECT MAP", MUTE, 10))
    b.append(cap(W - 32, 40, "EVERY BRANCH ENDS AT A CHECK", FAINT, 8.5, "end"))

    edges, nodes, k = [], [], 0
    for name, (sx, sy), side, ldy, leaves in clusters:
        sgn = 1 if side == "L" else -1
        lx = 232 if side == "L" else 648
        trunk = f"M{sx},{sy} C{sx + sgn * 50},{sy} {hub[0] - sgn * 60},{hub[1]} {hub[0]},{hub[1]}"
        edges.append(f'<path d="{trunk}" fill="none" stroke="{TEXT}" stroke-opacity=".34" stroke-width="1.2"/>')
        edges.append(pulse(trunk, k * 1.3, width=1.6))
        for label, desc, ly, public in leaves:
            d = f"M{lx},{ly} C{lx + sgn * 46},{ly} {sx - sgn * 46},{sy} {sx},{sy}"
            dash = "" if public else ' stroke-dasharray="3 4"'
            edges.append(f'<path d="{d}" fill="none" stroke="{TEXT}" stroke-opacity=".22"{dash}/>')
            if public:
                edges.append(pulse(d, k * 0.9 + 0.5, width=1.3, slow=True))
            k += 1
            if public:
                nodes.append(f'<circle cx="{lx}" cy="{ly}" r="5" fill="{BG}" stroke="{TEXT}" stroke-width="1.3"/>'
                             f'<circle cx="{lx}" cy="{ly}" r="1.8" fill="{TEXT}"/>')
            else:
                nodes.append(f'<circle cx="{lx}" cy="{ly}" r="5" fill="{BG}" stroke="{MUTE}" stroke-width="1.2" stroke-dasharray="2 2.4"/>')
            tx, anc = (lx - 14, "end") if side == "L" else (lx + 14, "start")
            nodes.append(t(tx, ly - 1, label, "mono", 12.5, TEXT if public else SOFT, anc))
            nodes.append(t(tx, ly + 14, desc, "sans", 10.5, MUTE, anc))
        nodes.append(f'<circle cx="{sx}" cy="{sy}" r="4" fill="{EMBER}"/>'
                     f'<circle cx="{sx}" cy="{sy}" r="9" fill="none" stroke="{EMBER}" stroke-opacity=".35"/>')
        nodes.append(cap(sx, sy + ldy, name, EMBER_T, 8.5, "middle", HALO))
    b += edges + nodes
    b.append(checkpoint(hub[0], hub[1], 10))
    b.append(t(hub[0], hub[1] - 34, "the checkpoint", "serif", 15, TEXT, "middle", 'font-style="italic" ' + HALO))
    b.append(cap(hub[0], hub[1] + 42, "DETERMINISTIC CHECKS", MUTE, 8.5, "middle", HALO))
    b.append(cap(hub[0], hub[1] + 56, "A PERSON SIGNS", MUTE, 8.5, "middle", HALO))
    return svg(W, H, "".join(b), "Project map",
               "Eleven projects in four groups (evals, agent skills, governed systems, automation), "
               "each connected to one central checkpoint of deterministic checks.")


# ---------------------------------------------------------------- cards
CW, CH = 440, 196


def card(name, tag, desc, viz, foot=""):
    b = [f'<rect x=".5" y=".5" width="{CW - 1}" height="{CH - 1}" rx="5" fill="{SURFACE}" stroke="{HAIR}"/>']
    b.append(f'<circle cx="26" cy="30" r="4.5" fill="{SURFACE}" stroke="{EMBER}" stroke-width="1.4"/>'
             f'<circle cx="26" cy="30" r="1.6" fill="{EMBER}"/>')
    b.append(t(40, 34.5, name, "mono", 13.5, TEXT))
    b.append(cap(CW - 22, 34, tag, MUTE, 8.5, "end"))
    b.append(t(22, 58, desc, "sans", 11.5, SOFT))
    b.append(f'<path d="M22,72 H{CW - 22}" stroke="{HAIR}"/>')
    b.append(viz)
    if foot:
        b.append(cap(22, CH - 14, foot, FAINT, 7.8))
    return svg(CW, CH, "".join(b), name, desc)


def v_finagent():
    y = 122
    main1 = f"M44,{y} H124"
    up = f"M136,{y} C176,{y} 190,100 236,100"
    dn = f"M136,{y} C176,{y} 190,144 236,144"
    up2 = f"M248,100 C296,100 300,{y} 340,{y}"
    dn2 = f"M248,144 C296,144 300,{y} 340,{y}"
    b = []
    for d in (main1, up, dn, up2, dn2):
        b.append(f'<path d="{d}" fill="none" stroke="{TEXT}" stroke-opacity=".4"/>')
    b.append(pulse(main1 + f" L136,{y} C176,{y} 190,100 236,100 L248,100 C296,100 300,{y} 340,{y}", 0))
    b.append(pulse(main1 + f" L136,{y} C176,{y} 190,144 236,144 L248,144 C296,144 300,{y} 340,{y}", 2.5))
    b.append(f'<circle cx="38" cy="{y}" r="5" fill="{SURFACE}" stroke="{TEXT}" stroke-width="1.3"/>')
    b.append(cap(38, y + 20, "ACTION", MUTE, 7.8, "middle"))
    b.append(f'<path d="M130,{y - 9} l9,9 l-9,9 l-9,-9 z" fill="{SURFACE}" stroke="{EMBER}" stroke-width="1.5"/>')
    b.append(cap(130, y + 24, "7 RULES", EMBER_T, 7.8, "middle"))
    for yy, lab, ly in ((100, "APPROVER 1", 90), (144, "APPROVER 2", 162)):
        b.append(f'<circle cx="242" cy="{yy}" r="6" fill="{SURFACE}" stroke="{TEXT}" stroke-width="1.3"/>'
                 f'<circle cx="242" cy="{yy}" r="2" fill="{TEXT}"/>')
        b.append(cap(242, ly, lab, MUTE, 7.8, "middle"))
    for i in range(4):
        b.append(f'<rect x="346" y="{y - 17 + i * 9}" width="54" height="6" rx="1" fill="{RAISED}" stroke="{HAIR2}"/>')
    b.append(f'<rect x="346" y="{y - 17 + 27}" width="54" height="6" rx="1" fill="{EMBER}" opacity=".85"/>')
    b.append(cap(373, y + 36, "LEDGER", MUTE, 7.8, "middle"))
    return "".join(b)


def v_rag():
    import math
    cx, cy, r = 62, 126, 30
    c = 2 * math.pi * r
    b = [f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{HAIR2}" stroke-width="6"/>',
         f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{EMBER}" stroke-width="6" '
         f'stroke-dasharray="{c * .84:.1f} {c:.1f}" transform="rotate(-90 {cx} {cy})"/>',
         t(cx, cy + 6, "84%", "serif", 17, TEXT, "middle"),
         cap(110, 116, "FAITHFULNESS", MUTE),
         t(110, 134, "38 hand-graded claims", "sans", 11.5, SOFT)]
    for i in range(12):
        x, y = 288 + (i % 6) * 17, 102 + (i // 6) * 17
        b.append(f'<rect x="{x}" y="{y}" width="11" height="11" rx="1.5" fill="{TEXT}" opacity=".85"/>')
    b.append(cap(288, 152, "12 / 12 PRECISION@5", MUTE))
    return "".join(b)


def v_registerbench():
    rows = [("avoid-ai-writing", 74.9), ("stop-slop", 64.2), ("no-ai-slop", 62.6),
            ("the-antislop", 57.4), ("its regex detector", 46.7), ("unslop", 28.7)]
    b = []
    x0, full = 150, 230
    for i, (lab, v) in enumerate(rows):
        y = 90 + i * 15.5
        w = full * v / 100
        col = EMBER if i == 0 else TEXT
        op = 1 if i == 0 else .55
        b.append(t(x0 - 10, y + 3.5, lab, "mono", 9, SOFT if i != 4 else MUTE, "end"))
        b.append(f'<rect x="{x0}" y="{y - 4}" width="{full}" height="7" rx="1" fill="{TEXT}" opacity=".05"/>')
        b.append(f'<rect x="{x0}" y="{y - 4}" width="{w:.1f}" height="7" rx="1" fill="{col}" opacity="{op}"/>')
        b.append(t(x0 + w + 6, y + 3.5, f"{v}", "mono", 9, TEXT if i == 0 else SOFT))
    return "".join(b)


def v_gpu():
    def X(v):
        return 130 + (v - 0.7) / 0.3 * 260
    b = []
    for v in (0.7, 0.8, 0.9, 1.0):
        b.append(f'<path d="M{X(v):.1f},88 V152" stroke="{HAIR}"/>')
        b.append(t(X(v), 165, f"{v:.1f}", "mono", 8.5, FAINT, "middle"))
    for lab, v1, y in (("PRECISION", 0.746, 106), ("RECALL", 0.812, 136)):
        b.append(cap(22, y + 3, lab, MUTE))
        d = f"M{X(v1):.1f},{y} H{X(1.0):.1f}"
        b.append(f'<path d="{d}" stroke="{TEXT}" stroke-opacity=".35" stroke-width="1.4"/>')
        b.append(pulse(d, 1.0 if y > 120 else 0, width=1.6))
        b.append(f'<circle cx="{X(v1):.1f}" cy="{y}" r="4.5" fill="{SURFACE}" stroke="{SOFT}" stroke-width="1.3"/>')
        b.append(f'<circle cx="{X(1.0):.1f}" cy="{y}" r="5" fill="{EMBER}"/>')
        b.append(t(X(v1), y - 9, f"{v1:.3f}", "mono", 9, SOFT, "middle"))
        b.append(t(X(1.0) + 9, y + 3, "1.000", "mono", 9, TEXT))
    return "".join(b)


def v_trip():
    b = []
    o, dest = (38, 124), (398, 110)
    hubs = [(168, 96), (176, 126), (160, 154)]
    for i, (hx, hy) in enumerate(hubs):
        ride = f"M{o[0]},{o[1]} C{o[0] + 50},{o[1]} {hx - 50},{hy} {hx},{hy}"
        rail = f"M{hx},{hy} C{hx + 90},{hy} {dest[0] - 90},{dest[1]} {dest[0]},{dest[1]}"
        chosen = i == 0
        b.append(f'<path d="{ride}" fill="none" stroke="{TEXT}" stroke-opacity="{.6 if chosen else .25}" stroke-dasharray="2 4" stroke-linecap="round"/>')
        b.append(f'<path d="{rail}" fill="none" stroke="{EMBER if chosen else TEXT}" stroke-opacity="{1 if chosen else .18}" stroke-width="{1.6 if chosen else 1}"/>')
        if chosen:
            b.append(pulse(ride + f" C{hx + 90},{hy} {dest[0] - 90},{dest[1]} {dest[0]},{dest[1]}", 0, width=1.8))
        b.append(f'<rect x="{hx - 4.5}" y="{hy - 4.5}" width="9" height="9" rx="1.5" fill="{SURFACE}" stroke="{EMBER if chosen else MUTE}" stroke-width="1.3"/>')
    b.append(f'<circle cx="{o[0]}" cy="{o[1]}" r="5" fill="{SURFACE}" stroke="{TEXT}" stroke-width="1.3"/>')
    b.append(f'<circle cx="{dest[0]}" cy="{dest[1]}" r="5.5" fill="{TEXT}"/>')
    b.append(cap(o[0], o[1] + 20, "START", MUTE, 7.8, "middle"))
    b.append(cap(98, 98, "RIDE", MUTE, 7.8, "middle"))
    b.append(cap(192, 88, "HUB", EMBER_T, 7.8))
    b.append(cap(290, 92, "TRANSIT", MUTE, 7.8, "middle"))
    b.append(cap(dest[0], dest[1] + 21, "ARRIVE", MUTE, 7.8, "middle"))
    return "".join(b)


def v_snapshot():
    rnd = random.Random(3)
    b = []
    for k, (lab, grain) in enumerate((("CAMERA", 70), ("EDITED", 70), ("GENERATED", 70))):
        x, y, w, h = 22 + k * 136, 86, 124, 62
        b.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2" fill="{RAISED}" stroke="{HAIR2}"/>')
        b.append(f'<circle cx="{x + 88}" cy="{y + 22}" r="8" fill="{TEXT}" opacity=".22"/>')
        b.append(f'<path d="M{x},{y + 46} C{x + 30},{y + 30} {x + 50},{y + 52} {x + 76},{y + 40} S{x + 110},{y + 34} {x + w},{y + 44} V{y + h} H{x} Z" fill="{TEXT}" opacity=".10"/>')
        for _ in range(grain):
            b.append(f'<circle cx="{x + 2 + rnd.random() * (w - 4):.1f}" cy="{y + 2 + rnd.random() * (h - 4):.1f}" r=".7" fill="{TEXT}" opacity="{rnd.choice([.18, .3, .45])}"/>')
        col = EMBER_T if k == 2 else MUTE
        b.append(f'<circle cx="{x + 4}" cy="{y + h + 14}" r="2.4" fill="{EMBER if k == 2 else MUTE}"/>')
        b.append(cap(x + 12, y + h + 17, f"ORIGIN: {lab}", col, 7.8))
    return "".join(b)


def v_thumb():
    b = []
    frames = [(22, 92, 128, 72, "16:9 YOUTUBE"), (190, 88, 64, 80, "4:5 FEED"), (294, 88, 45, 80, "9:16 REELS")]
    for x, y, w, h, lab in frames:
        b.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2" fill="{RAISED}" stroke="{HAIR2}"/>')
        b.append(f'<path d="M{x},{y + h * .62:.1f} L{x + w * .35:.1f},{y + h * .38:.1f} L{x + w * .6:.1f},{y + h * .55:.1f} L{x + w:.1f},{y + h * .3:.1f} V{y + h} H{x} Z" fill="{TEXT}" opacity=".07"/>')
        b.append(f'<rect x="{x + 7}" y="{y + h - 24}" width="{w * .58:.1f}" height="5" rx="1" fill="{TEXT}"/>')
        b.append(f'<rect x="{x + 7}" y="{y + h - 14}" width="{w * .36:.1f}" height="5" rx="1" fill="{TEXT}" opacity=".6"/>')
        b.append(f'<rect x="{x + 7}" y="{y + h - 31}" width="14" height="2" fill="{EMBER}"/>')
        b.append(cap(x, y + h + 14, lab, MUTE, 7.8))
    b.append(cap(418, 110, "A / B PAIR", SOFT, 7.8, "end"))
    b.append(cap(418, 124, "UP TO 4K", MUTE, 7.8, "end"))
    b.append(cap(418, 138, "CONTRAST", MUTE, 7.8, "end"))
    b.append(cap(418, 152, "CHECKED", MUTE, 7.8, "end"))
    return "".join(b)


def v_immi():
    b = []
    bus = 150
    for i, ch in enumerate("ABCDEFGHIJ"):
        x = 22 + i * 40
        hot = ch == "I"
        b.append(f'<rect x="{x}" y="90" width="32" height="32" rx="2" fill="{RAISED}" stroke="{EMBER if hot else HAIR2}"/>')
        b.append(t(x + 16, 110.5, ch, "mono", 12, EMBER_T if hot else SOFT, "middle"))
        b.append(f'<path d="M{x + 16},122 V{bus}" stroke="{TEXT}" stroke-opacity=".25"/>')
    d = f"M38,{bus} H398"
    b.append(f'<path d="{d}" stroke="{TEXT}" stroke-opacity=".4"/>')
    b.append(pulse(d, 0, width=1.6))
    b.append(f'<circle cx="398" cy="{bus}" r="4.5" fill="{TEXT}"/>')
    b.append(cap(398, bus + 18, "CONSULTANT DECIDES", MUTE, 7.8, "end"))
    b.append(cap(22, bus + 18, "I = SHADOW LEDGER", EMBER_T, 7.8))
    return "".join(b)


CARDS = {
    "finagent-os": ("finagent-os", "V2.0.0", "Approval and audit controls for agent actions, enforced in Postgres.",
                    v_finagent, "SELF-APPROVAL REFUSED · TWO APPROVERS FOR A CRITICAL EXCEPTION"),
    "regulated-rag": ("regulated-rag", "V0.1 · FDCPA", "Retrieval over the FDCPA; citations checked in code, typed refusals.",
                      v_rag, "HYBRID RETRIEVAL · RERANK · CITATION SET-MEMBERSHIP CHECK"),
    "registerbench": ("RegisterBench", "V0.1.2", "Recall of six anti-slop rulesets on 122 planted instances, in percent.",
                      v_registerbench, ""),
    "gpu-price-alert-bot": ("gpu-price-alert-bot", "HOBBY · V2", "GPU deal alerts across six Canadian retailers; the matcher is measured.",
                            v_gpu, "○ V1   ● V2   ·   397 HELD-OUT LISTINGS, TARGETS PRE-REGISTERED"),
    "trip-planner-skill": ("trip-planner-skill", "HOBBY · AGENT SKILL", "Ride-hail plus transit, compared hub by hub on time and cost.",
                           v_trip, "EVERY HUB IN RIDE RANGE IS PRICED BEFORE ONE IS PICKED"),
    "snapshot-realism-skill": ("snapshot-realism-skill", "HOBBY · AGENT SKILL", "Phone-snapshot look for images, with the origin declared in metadata.",
                               v_snapshot, ""),
    "clean-thumbnail-skill": ("clean-thumbnail-skill", "HOBBY · AGENT SKILL", "Quiet, editorial thumbnails from real images, rendered locally.",
                              v_thumb, ""),
    "immi-os": ("Immi-OS", "PAST DEPLOYMENT", "Operating system for a Canadian immigration consultancy.",
                v_immi, ""),
}


def main():
    (OUT / "nodes").mkdir(exist_ok=True)
    (OUT / "hero.svg").write_text(hero(), encoding="utf-8")
    (OUT / "map.svg").write_text(project_map(), encoding="utf-8")
    for slug, (name, tag, desc, viz, foot) in CARDS.items():
        (OUT / "nodes" / f"{slug}.svg").write_text(card(name, tag, desc, viz(), foot), encoding="utf-8")
    print("built", 2 + len(CARDS), "files")


if __name__ == "__main__":
    main()
