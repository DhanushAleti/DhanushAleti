#!/usr/bin/env python3
"""Generate the profile README's SVG cards (light and dark) from one source.

    python3 scripts/make_svgs.py

No dependencies. Writes assets/*-{light,dark}.svg.

GitHub shows these through <img>, so: no scripts, no external fonts or images
(system font stacks only), CSS animations that play once and finish within
5 seconds (WCAG 2.2.2), all switched off under prefers-reduced-motion. Every
element's resting state is its final state.
"""
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent.parent / "assets"

THEMES = {
    "light": dict(bg="#faf9f6", bg2="#f2f0eb", ink="#1b1a18", ink2="#57534c", ink3="#6b665e",
                  rule="#e2ded6", accent="#b13c17", accent_bg="#f6e6df", grid="#1b1a18", grid_op="0.06"),
    "dark": dict(bg="#121110", bg2="#1c1b19", ink="#ece9e3", ink2="#b0aba2", ink3="#8f8a81",
                 rule="#2c2a27", accent="#ef8c64", accent_bg="#2a1d17", grid="#ece9e3", grid_op="0.05"),
}

SERIF = "'Iowan Old Style', 'Palatino Linotype', Palatino, 'Book Antiqua', Georgia, serif"
MONO = "ui-monospace, 'SF Mono', SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"
MONO_W = 0.61  # advance width of a monospace glyph, in em

CSS = f"""
  .serif {{ font-family: {SERIF}; }}
  .mono {{ font-family: {MONO}; }}
  .rise {{ animation: rise .7s cubic-bezier(.2,.7,.2,1) both; }}
  .fade {{ animation: fade .6s ease-out both; }}
  .draw {{ animation: draw 1s cubic-bezier(.4,0,.2,1) both; }}
  .grow {{ transform-box: fill-box; transform-origin: 0 50%; animation: grow .7s cubic-bezier(.2,.7,.2,1) both; }}
  .chip {{ animation: chip .45s cubic-bezier(.2,.7,.2,1) both; }}
  .ltr {{ animation: ltr .5s ease-out both; }}
  .pulse {{ transform-box: fill-box; transform-origin: 50% 50%; animation: pulse 1.3s ease-out 3 both; }}
  .tick {{ transform-box: fill-box; transform-origin: 50% 100%; animation: tick .35s ease-out both; }}
  @keyframes rise {{ from {{ opacity: 0; transform: translateY(8px); }} to {{ opacity: 1; transform: none; }} }}
  @keyframes fade {{ from {{ opacity: 0; }} to {{ opacity: 1; }} }}
  @keyframes draw {{ from {{ stroke-dashoffset: var(--l); }} to {{ stroke-dashoffset: 0; }} }}
  @keyframes grow {{ from {{ transform: scaleX(0); }} to {{ transform: none; }} }}
  @keyframes chip {{ from {{ opacity: 0; transform: translateY(5px); }} to {{ opacity: 1; transform: none; }} }}
  @keyframes ltr {{ from {{ fill-opacity: 0; }} to {{ fill-opacity: 1; }} }}
  @keyframes pulse {{ 0% {{ transform: scale(1); opacity: .55; }} 100% {{ transform: scale(3); opacity: 0; }} }}
  @keyframes tick {{ from {{ transform: scaleY(0); }} to {{ transform: none; }} }}
  @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} .pulse {{ opacity: 0; }} }}
"""


def d(s):
    return f'style="animation-delay:{s:.2f}s"'


def doc(w, h, title, desc, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-labelledby="t d">\n<title id="t">{escape(title)}</title>\n'
            f'<desc id="d">{escape(desc)}</desc>\n<style>{CSS}</style>\n{body}\n</svg>\n')


def card(w, h, t, inset=4):
    return (f'<rect x="{inset + .5}" y="2.5" width="{w - 2 * inset - 1}" height="{h - 5}" rx="14" '
            f'fill="{t["bg"]}" stroke="{t["rule"]}"/>')


def chips(items, t, x0, y, maxw, start=0.35, size=13):
    """Lay out mono chips left to right, wrapping rows."""
    out, x, row = [], x0, y
    cw = size * MONO_W
    for i, text in enumerate(items):
        w = round(len(text) * cw + 18)
        if x + w > x0 + maxw:
            x, row = x0, row + 32
        out.append(f'<g class="chip" {d(start + i * .09)}>'
                   f'<rect x="{x}" y="{row}" width="{w}" height="25" rx="6" fill="{t["bg2"]}" stroke="{t["rule"]}"/>'
                   f'<text class="mono" x="{x + 9}" y="{row + 17}" font-size="{size}" fill="{t["ink"]}">'
                   f'{escape(text)}</text></g>')
        x += w + 7
    return "".join(out)


# --------------------------------------------------------------------------- header
def header(t):
    w, h = 860, 270
    x0, step, n = 620, 9, 21
    ticks = "".join(
        f'<line class="tick" {d(.5 + i * .03)} x1="{x0 + i * step}" y1="{43 if i % 5 == 0 else 48}" '
        f'x2="{x0 + i * step}" y2="55" stroke="{t["ink3"]}"/>' for i in range(n))
    px = x0 + round((n - 1) * step * 0.942)
    name = "Dhanush Aleti"
    letters = "".join(
        f'<tspan class="ltr" {d(.15 + i * .045)}>{"&#160;" if c == " " else c}</tspan>' for i, c in enumerate(name))
    pill_x, pill_w = 586, 248
    body = f"""{card(w, h, t)}
<defs>
  <clipPath id="c"><rect x="5" y="3" width="{w - 10}" height="{h - 7}" rx="13"/></clipPath>
  <pattern id="g" width="24" height="24" patternUnits="userSpaceOnUse"><path d="M24 0H0V24" fill="none" stroke="{t["grid"]}" stroke-opacity="{t["grid_op"]}"/></pattern>
  <radialGradient id="rg" cx="30%" cy="36%" r="72%"><stop offset="0" stop-color="#fff"/><stop offset=".78" stop-color="#000"/></radialGradient>
  <mask id="m"><rect width="{w}" height="{h}" fill="url(#rg)"/></mask>
</defs>
<g clip-path="url(#c)">
  <rect class="fade" width="{w}" height="{h}" fill="url(#g)" mask="url(#m)"/>
  <line class="draw" style="--l:{h}" x1="66" y1="0" x2="66" y2="{h}" stroke="{t["accent"]}" stroke-opacity=".45" stroke-width="1.5" stroke-dasharray="{h}"/>
</g>
<text class="mono fade" x="94" y="55" font-size="13" letter-spacing=".6" fill="{t["accent"]}">dhanushaleti.github.io</text>
{ticks}
<path class="rise" style="animation-delay:1.1s" d="M{px} 60 l-4.5 7 h9 z" fill="{t["accent"]}"/>
<text class="serif" x="92" y="134" font-size="62" font-weight="500" letter-spacing="-1.2" fill="{t["ink"]}">{letters}</text>
<text class="serif rise" {d(.75)} x="94" y="179" font-size="27" font-style="italic" fill="{t["ink2"]}">I build software, then measure whether it worked.</text>
<text class="mono rise" {d(.95)} x="94" y="228" font-size="14.5" letter-spacing=".2" fill="{t["ink3"]}">Chemical engineering, IIT Madras  ·  Founder, Raha</text>
<g class="rise" {d(1.15)}>
  <rect x="{pill_x}" y="209" width="{pill_w}" height="28" rx="14" fill="{t["accent_bg"]}" stroke="{t["accent"]}" stroke-opacity=".5"/>
  <circle class="pulse" {d(1.4)} cx="{pill_x + 17}" cy="223" r="4" fill="{t["accent"]}"/>
  <circle cx="{pill_x + 17}" cy="223" r="4" fill="{t["accent"]}"/>
  <text class="mono" x="{pill_x + 30}" y="227.5" font-size="12.5" fill="{t["accent"]}">open to summer ’27 research</text>
</g>"""
    return doc(w, h, "Dhanush Aleti",
               "I build software, then measure whether it worked. Chemical engineering at IIT Madras; founder of Raha. "
               "Open to summer 2027 research internships.", body)


# --------------------------------------------------------------------------- cards
W, H = 430, 262
PAD = 30


def card_top(t, label, accent_label=False):
    return (f'{card(W, H, t)}\n<text class="mono fade" x="{PAD}" y="43" font-size="11.5" letter-spacing="1.2" '
            f'fill="{t["accent"] if accent_label else t["ink3"]}">{escape(label)}</text>\n'
            f'<rect class="grow" {d(.2)} x="{PAD}" y="54" width="34" height="2" fill="{t["accent"]}"/>')


def project(t, p):
    pill = ""
    if p.get("pill"):
        ptxt, live = p["pill"], p.get("live")
        pw = round(len(ptxt) * 11.5 * MONO_W + (34 if live else 20))
        px = W - PAD - pw + 4
        dot, tx = "", px + 10
        if live:
            dot = (f'<circle class="pulse" {d(.9)} cx="{px + 13}" cy="38" r="3.5" fill="{t["accent"]}"/>'
                   f'<circle cx="{px + 13}" cy="38" r="3.5" fill="{t["accent"]}"/>')
            tx = px + 24
        pill = (f'<g class="fade" {d(.5)}><rect x="{px}" y="26" width="{pw}" height="24" rx="12" '
                f'fill="{t["accent_bg"]}" stroke="{t["accent"]}" stroke-opacity=".45"/>{dot}'
                f'<text class="mono" x="{tx}" y="42" font-size="11.5" fill="{t["accent"]}">{escape(ptxt)}</text></g>')
    lines = "".join(
        f'<text class="serif rise" {d(.25 + i * .06)} x="{PAD}" y="{126 + i * 23}" font-size="16.5" fill="{t["ink2"]}">'
        f'{escape(ln)}</text>' for i, ln in enumerate(p["desc"]))
    body = f"""{card_top(t, p["label"])}
{pill}
<text class="serif rise" {d(.12)} x="{PAD - 1}" y="95" font-size="30" font-weight="500" letter-spacing="-.4" fill="{t["ink"]}">{escape(p["title"])}</text>
{lines}
{chips(p["chips"], t, PAD, 180, W - 2 * PAD, start=.45, size=12.5)}"""
    return doc(W, H, p["title"], p["alt"], body)


PROJECTS = [
    dict(slug="raha", title="Raha", label="FOUNDER · 2026 –", pill="live", live=True,
         desc=["Evidence that a freelancer’s foreign income", "is a 0% GST export, not an 18% one."],
         chips=["170+ tests", "−7/+45-day window", "2% tolerance"],
         alt="Raha, live at raha.software. Founder and sole engineer. Evidence that an Indian freelancer’s foreign "
             "income is a 0% GST export, not an 18% one. 170+ tests; matches bank credits within a −7/+45-day "
             "window at 2% tolerance."),
    dict(slug="unitopsbench", title="UnitOpsBench", label="BENCHMARK · WINTER 2026", pill="coming soon",
         desc=["Chemical engineering calculations for LLMs,", "regenerated from a seed, graded by physics."],
         chips=["8 problem families", "results soon"],
         alt="UnitOpsBench, coming soon. A benchmark of chemical engineering calculations for language models, "
             "regenerated from a seed and graded by physics code. 8 problem families; model results not yet published."),
    dict(slug="induction", title="Induction heads", label="INTERPRETABILITY · AUG 2026", pill="write-up ↗",
         desc=["Scored all 144 heads in GPT-2 small, then", "ablated the strongest one."],
         chips=["L5H5 0.942", "logit 15.66→14.23", "5/5 sequences"],
         alt="Finding induction heads in GPT-2 small. Scored all 144 attention heads; the strongest, L5H5, scored "
             "0.942. Ablating it lowered the mean target logit from 15.66 to 14.23 on 5 of 5 sequences. "
             "The write-up says it contributes to induction, not that it implements it alone."),
    dict(slug="nostro", title="Nostro", label="RAZORPAY AI BUILDATHON · 2026", pill="code ↗",
         desc=["Remittance-to-invoice reconciliation with a", "harness that measures its own accuracy."],
         chips=["96.52% precision", "81.62% recall", "₹0 under-declared", "105 tests"],
         alt="Nostro, Razorpay AI Buildathon. Remittance-to-invoice reconciliation with a harness that measures its "
             "own accuracy: 96.52% precision, 81.62% recall, zero rupees under-declared, 105 tests."),
    dict(slug="landed", title="Landed", label="QLOO AGENTIC HACKATHON · 2026", pill="code ↗",
         desc=["Plans your first 30 days in a new city,", "critiques itself, and can’t invent a place."],
         chips=["≤ 2 critique rounds", "4 live-API bugs fixed", "29 tests"],
         alt="Landed, Qloo Agentic Hackathon. An agent that plans your first 30 days in a new city, critiques its "
             "own picks and can’t invent a place. Up to 2 critique rounds, 4 live-API failures fixed, 29 tests."),
    dict(slug="phi", title="PHI", label="REPRODUCIBILITY · 2026", pill="not cleared",
         desc=["A φ-retracement study built to be pre-registered.", "Its null tests caught it firing on pure noise."],
         chips=["false-positive rate 1.0", "no result claimed"],
         alt="PHI, a φ-retracement study built to be pre-registered. Its own null tests showed the original estimand "
             "fires on pure noise (false-positive rate 1.0), so it stays not cleared and claims no result."),
]

NOW = [("Building Raha at Nirmaan, IIT Madras", True), ("Readying UnitOpsBench for release", True),
       ("Seeking a summer 2027 research internship", True), ("in ML for chemical engineering", False)]


def now(t):
    rows, ys = [], [104, 140, 176, 199]
    for i, ((txt, dash), y) in enumerate(zip(NOW, ys)):
        dl = .35 + min(i, 2) * .45
        if dash:
            rows.append(f'<rect class="grow" {d(dl)} x="{PAD}" y="{y - 6}" width="12" height="1.6" fill="{t["accent"]}"/>')
        rows.append(f'<text class="serif rise" {d(dl)} x="{PAD + 24}" y="{y}" font-size="16.5" fill="{t["ink"]}">{escape(txt)}</text>')
    body = f'{card_top(t, "NOW · DEC 2026", True)}\n{"".join(rows)}'
    return doc(W, H, "Now, December 2026",
               "Now: building Raha at Nirmaan, IIT Madras; readying UnitOpsBench for release; seeking a summer 2027 "
               "research internship in machine learning for chemical engineering.", body)


def method(t):
    nodes = [("Build", 95, ["code, tests,", "a harness"]),
             ("Measure", 215, ["precision,", "recall, ablations"]),
             ("Ship", 335, ["only what", "held up"])]
    parts = []
    for i, (label, cx, cap) in enumerate(nodes):
        dl = .3 + i * .7
        caps = "".join(f'<text class="mono" x="{cx}" y="{198 + j * 17}" font-size="11.5" text-anchor="middle" '
                       f'fill="{t["ink3"]}">{escape(c)}</text>' for j, c in enumerate(cap))
        parts.append(f'<g class="rise" {d(dl)}><rect x="{cx - 50}" y="132" width="100" height="40" rx="8" '
                     f'fill="{t["bg2"]}" stroke="{t["rule"]}"/><text class="serif" x="{cx}" y="158" font-size="17" '
                     f'text-anchor="middle" fill="{t["ink"]}">{label}</text>{caps}</g>')
    for i, (x1, x2) in enumerate([(145, 158), (265, 278)]):
        dl = .65 + i * .7
        parts.append(f'<line class="draw" style="--l:{x2 - x1};animation-delay:{dl:.2f}s;animation-duration:.3s" '
                     f'x1="{x1}" y1="152" x2="{x2}" y2="152" stroke="{t["ink3"]}" stroke-width="1.5" stroke-dasharray="{x2 - x1}"/>'
                     f'<path class="fade" style="animation-delay:{dl + .25:.2f}s;animation-duration:.15s" '
                     f'd="M{x2 + 7} 152 l-8 -4 v8 z" fill="{t["ink3"]}"/>')
    parts.append(f'<path class="draw" style="--l:300;animation-delay:2.2s;animation-duration:.8s" '
                 f'd="M215 132 C215 94, 95 94, 95 124" fill="none" stroke="{t["accent"]}" stroke-width="1.5" stroke-dasharray="300"/>'
                 f'<path class="fade" style="animation-delay:2.95s;animation-duration:.15s" d="M95 132 l-4 -8 h8 z" fill="{t["accent"]}"/>'
                 f'<text class="mono fade" {d(2.9)} x="155" y="93" font-size="11.5" text-anchor="middle" '
                 f'fill="{t["accent"]}">if it didn’t hold up</text>')
    body = f'{card_top(t, "HOW I WORK", True)}\n{"".join(parts)}'
    return doc(W, H, "How I work: build, measure, ship",
               "Build (code, tests, a harness), then measure (precision, recall, ablations), then ship only what "
               "held up. If it didn’t hold up, back to build.", body)


def main():
    OUT.mkdir(exist_ok=True)
    jobs = [("header", header), ("now", now), ("method", method)]
    jobs += [(f"card-{p['slug']}", (lambda t, p=p: project(t, p))) for p in PROJECTS]
    for name, fn in jobs:
        for theme, t in THEMES.items():
            (OUT / f"{name}-{theme}.svg").write_text(fn(t), encoding="utf-8")
    print(f"wrote {len(jobs) * 2} files to {OUT}")


if __name__ == "__main__":
    main()
