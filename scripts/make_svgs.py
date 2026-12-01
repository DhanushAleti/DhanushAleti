#!/usr/bin/env python3
"""Generate the profile README's SVGs (light and dark) from one source.

    python3 scripts/make_svgs.py

No dependencies. Writes assets/{header,now,method}-{light,dark}.svg.

Rules the SVGs follow, because GitHub shows them through <img>:
- No scripts and no external resources (fonts, images). Text uses system font
  stacks, so it renders without network access.
- Animations are CSS, play once and finish within 5 seconds (WCAG 2.2.2), and
  are switched off under prefers-reduced-motion. Every element's resting state
  is its final state, so a renderer without animation still shows everything.
"""
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets"

THEMES = {
    "light": dict(bg="#faf9f6", bg2="#f2f0eb", ink="#1b1a18", ink2="#57534c", ink3="#6b665e",
                  rule="#e2ded6", accent="#b13c17", grid="#1b1a18", grid_op="0.06"),
    "dark": dict(bg="#121110", bg2="#1b1a18", ink="#ece9e3", ink2="#b0aba2", ink3="#8f8a81",
                 rule="#2a2825", accent="#ef8c64", grid="#ece9e3", grid_op="0.05"),
}

SERIF = "'Iowan Old Style', 'Palatino Linotype', Palatino, 'Book Antiqua', Georgia, serif"
MONO = "ui-monospace, 'SF Mono', SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"

BASE_CSS = """
  .serif {{ font-family: {serif}; }}
  .mono {{ font-family: {mono}; }}
  .rise {{ animation: rise 0.7s cubic-bezier(.2,.7,.2,1) both; }}
  .fade {{ animation: fade 0.6s ease-out both; }}
  .draw {{ animation: draw 1s cubic-bezier(.4,0,.2,1) both; }}
  @keyframes rise {{ from {{ opacity: 0; transform: translateY(8px); }} to {{ opacity: 1; transform: none; }} }}
  @keyframes fade {{ from {{ opacity: 0; }} to {{ opacity: 1; }} }}
  @keyframes draw {{ from {{ stroke-dashoffset: var(--l); }} to {{ stroke-dashoffset: 0; }} }}
  @media (prefers-reduced-motion: reduce) {{
    * {{ animation: none !important; }}
  }}
"""


def card(w, h, t):
    return (f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="14" '
            f'fill="{t["bg"]}" stroke="{t["rule"]}"/>')


def svg(w, h, title, desc, css, body):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="t d">
<title id="t">{title}</title>
<desc id="d">{desc}</desc>
<style>{BASE_CSS.format(serif=SERIF, mono=MONO)}{css}</style>
{body}
</svg>
"""


def header(t):
    w, h = 840, 250
    ticks = []
    x0, step, n = 600, 9, 21
    for i in range(n):
        x = x0 + i * step
        tall = i % 5 == 0
        y1 = 44 if tall else 49
        ticks.append(f'<line class="tick" style="animation-delay:{0.35 + i * 0.03:.2f}s" '
                     f'x1="{x}" y1="{y1}" x2="{x}" y2="56" stroke="{t["ink3"]}" stroke-width="1"/>')
    pointer_x = x0 + round((n - 1) * step * 0.942)
    css = f"""
  .tick {{ transform-box: fill-box; transform-origin: 50% 100%; animation: tick .35s ease-out both; }}
  @keyframes tick {{ from {{ transform: scaleY(0); }} to {{ transform: none; }} }}
  .pointer {{ animation: slide 1.4s cubic-bezier(.2,.8,.2,1) .9s both; }}
  @keyframes slide {{ from {{ transform: translateX(-{pointer_x - x0}px); opacity: 0; }} 20% {{ opacity: 1; }} to {{ transform: none; }} }}
"""
    body = f"""{card(w, h, t)}
<defs>
  <clipPath id="c"><rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="13"/></clipPath>
  <pattern id="g" width="24" height="24" patternUnits="userSpaceOnUse">
    <path d="M24 0H0V24" fill="none" stroke="{t["grid"]}" stroke-opacity="{t["grid_op"]}" stroke-width="1"/>
  </pattern>
  <radialGradient id="rg" cx="32%" cy="38%" r="70%">
    <stop offset="0" stop-color="#fff"/><stop offset="0.75" stop-color="#000"/>
  </radialGradient>
  <mask id="m"><rect width="{w}" height="{h}" fill="url(#rg)"/></mask>
</defs>
<g clip-path="url(#c)">
  <rect class="fade" width="{w}" height="{h}" fill="url(#g)" mask="url(#m)"/>
  <line class="draw" x1="64" y1="0" x2="64" y2="{h}" stroke="{t["accent"]}" stroke-opacity="0.4" stroke-width="1.5" stroke-dasharray="{h}" style="--l:{h}"/>
</g>
<text class="mono fade" x="92" y="56" font-size="13" letter-spacing="0.5" fill="{t["accent"]}">dhanushaleti.github.io</text>
{"".join(ticks)}
<path class="pointer" d="M{pointer_x} 60 l-4.5 7 h9 z" fill="{t["accent"]}"/>
<text class="serif rise" style="animation-delay:.1s" x="90" y="128" font-size="58" font-weight="500" letter-spacing="-1" fill="{t["ink"]}">Dhanush Aleti</text>
<text class="serif rise" style="animation-delay:.25s" x="92" y="171" font-size="25" font-style="italic" fill="{t["ink2"]}">I build software, then measure whether it worked.</text>
<text class="mono rise" style="animation-delay:.4s" x="92" y="214" font-size="13.5" letter-spacing="0.3" fill="{t["ink3"]}">Chemical engineering, IIT Madras  ·  Founder, Raha</text>
"""
    return svg(w, h, "Dhanush Aleti",
               "I build software, then measure whether it worked. Chemical engineering at IIT Madras; founder of Raha.",
               css, body)


NOW_ITEMS = [
    "Building Raha at Nirmaan, the IIT Madras pre-incubator",
    "Getting UnitOpsBench ready for release",
    "Looking for a summer 2027 research internship in ML for chemical engineering",
]


def now(t):
    w, h = 840, 160
    rows = []
    for i, item in enumerate(NOW_ITEMS):
        y = 56 + i * 34
        d = 0.3 + i * 0.6
        rows.append(
            f'<line class="dash" style="animation-delay:{d:.1f}s" x1="174" y1="{y - 6}" x2="186" y2="{y - 6}" '
            f'stroke="{t["accent"]}" stroke-width="1.5"/>'
            f'<text class="serif item" style="animation-delay:{d:.1f}s" x="198" y="{y}" font-size="16" '
            f'fill="{t["ink"]}">{item}</text>')
    css = """
  .item { animation: lift .6s ease-out both; }
  @keyframes lift { from { opacity: .25; } to { opacity: 1; } }
  .dash { transform-box: fill-box; transform-origin: 0 50%; animation: grow .45s ease-out both; }
  @keyframes grow { from { transform: scaleX(0); } to { transform: none; } }
"""
    body = f"""{card(w, h, t)}
<text class="mono" x="32" y="56" font-size="13" letter-spacing="1.5" fill="{t["accent"]}">NOW</text>
<text class="mono" x="32" y="78" font-size="12" fill="{t["ink3"]}">Dec 2026</text>
<line x1="146" y1="28" x2="146" y2="{h - 28}" stroke="{t["rule"]}"/>
{"".join(rows)}
"""
    return svg(w, h, "Now, December 2026", "Now: " + "; ".join(NOW_ITEMS) + ".", css, body)


def method(t):
    w, h = 840, 200
    nodes = [("Build", 160, "code, tests, a harness"),
             ("Measure", 420, "precision · recall · ablations"),
             ("Ship", 680, "only what held up")]
    parts = []
    for i, (label, cx, cap) in enumerate(nodes):
        d = i * 0.8
        parts.append(
            f'<g class="rise" style="animation-delay:{d:.1f}s">'
            f'<rect x="{cx - 95}" y="84" width="190" height="50" rx="8" fill="{t["bg2"]}" stroke="{t["rule"]}"/>'
            f'<text class="serif" x="{cx}" y="115" font-size="20" text-anchor="middle" fill="{t["ink"]}">{label}</text>'
            f'<text class="mono" x="{cx}" y="162" font-size="12.5" text-anchor="middle" fill="{t["ink3"]}">{cap}</text>'
            f'</g>')
    for i, (x1, x2) in enumerate([(255, 318), (515, 578)]):
        d = 0.4 + i * 0.8
        length = x2 - x1
        parts.append(
            f'<line class="draw" style="--l:{length};animation-delay:{d:.1f}s;animation-duration:.4s" x1="{x1}" y1="109" x2="{x2}" y2="109" '
            f'stroke="{t["ink3"]}" stroke-width="1.5" stroke-dasharray="{length}"/>'
            f'<path class="fade" style="animation-delay:{d + 0.35:.2f}s;animation-duration:.15s" '
            f'd="M{x2 + 6} 109 l-9 -4.5 v9 z" fill="{t["ink3"]}"/>')
    arc = "M420 84 C420 46, 160 46, 160 76"
    parts.append(
        f'<path class="draw" style="--l:320;animation-delay:2.2s;animation-duration:.9s" d="{arc}" fill="none" '
        f'stroke="{t["accent"]}" stroke-width="1.5" stroke-dasharray="320"/>')
    parts.append(
        f'<path class="fade" style="animation-delay:3.0s;animation-duration:.15s" '
        f'd="M160 84 l-4.5 -9 h9 z" fill="{t["accent"]}"/>')
    parts.append(
        f'<text class="mono fade" style="animation-delay:2.8s" x="290" y="46" font-size="12" text-anchor="middle" '
        f'fill="{t["accent"]}">if it didn’t hold up</text>')
    body = f"""{card(w, h, t)}
<text class="mono" x="32" y="40" font-size="13" letter-spacing="1.5" fill="{t["accent"]}">HOW I WORK</text>
{"".join(parts)}
"""
    return svg(w, h, "How I work: build, measure, ship",
               "Build (code, tests, a harness), then measure (precision, recall, ablations), then ship only what held up. "
               "If it didn’t hold up, go back to build.",
               "", body)


def main():
    OUT.mkdir(exist_ok=True)
    for name, fn in [("header", header), ("now", now), ("method", method)]:
        for theme, t in THEMES.items():
            path = OUT / f"{name}-{theme}.svg"
            path.write_text(fn(t), encoding="utf-8")
            print(f"wrote {path.relative_to(OUT.parent)} ({path.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
