#!/usr/bin/env python3
"""Render the contribution chart SVGs (light and dark) from GitHub's calendar.

    gh api graphql -f query="$(cat scripts/contrib.graphql)" > /tmp/contrib.json
    python3 scripts/contrib.py /tmp/contrib.json

Runs daily in .github/workflows/contrib.yml. Same rules as make_svgs.py: no scripts,
system fonts, one-shot CSS animation under 5 s, off under prefers-reduced-motion.
"""
import json
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from make_svgs import CSS, THEMES, doc, card, d  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "assets"
LEVELS = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}
RAMP = {"light": ["#ebe8e1", "#f1cdbd", "#e39b7c", "#c95f37", "#a3330f"],
        "dark": ["#1f1d1a", "#4a2a1e", "#7a3c24", "#b8582f", "#ef8c64"]}
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def stats(days):
    longest = run = 0
    for day in days:
        run = run + 1 if day["contributionCount"] else 0
        longest = max(longest, run)
    current = 0
    for day in reversed(days):
        if day["contributionCount"]:
            current += 1
        elif current or day is not days[-1]:
            break
    busiest = max(days, key=lambda x: x["contributionCount"])
    active = sum(1 for x in days if x["contributionCount"])
    return longest, current, busiest, active


def render(cal, theme):
    t = THEMES[theme]
    ramp = RAMP[theme]
    weeks = cal["weeks"]
    days = [x for w in weeks for x in w["contributionDays"]]
    longest, current, busiest, active = stats(days)
    w, h = 860, 292
    x0, y0, cell, gap = 50, 136, 12, 3
    step = cell + gap
    cells, months, last_month, last_wi = [], [], None, -9
    for wi, week in enumerate(weeks):
        for day in week["contributionDays"]:
            wd = day["weekday"]
            lvl = LEVELS.get(day["contributionLevel"], 0)
            delay = .25 + (wi + wd) * .018
            cells.append(f'<rect class="cell" style="animation-delay:{delay:.2f}s" x="{x0 + wi * step}" '
                         f'y="{y0 + wd * step}" width="{cell}" height="{cell}" rx="2.5" fill="{ramp[lvl]}">'
                         f'<title>{day["contributionCount"]} on {day["date"]}</title></rect>')
        m = date.fromisoformat(week["contributionDays"][0]["date"]).month
        if m != last_month and wi < len(weeks) - 2 and wi - last_wi >= 3:
            months.append(f'<text class="mono" x="{x0 + wi * step}" y="{y0 - 10}" font-size="11" '
                          f'fill="{t["ink3"]}">{MONTHS[m - 1]}</text>')
            last_month, last_wi = m, wi
    wdl = "".join(f'<text class="mono" x="{x0 - 10}" y="{y0 + i * step + 10}" font-size="10.5" text-anchor="end" '
                  f'fill="{t["ink3"]}">{n}</text>' for i, n in [(1, "Mon"), (3, "Wed"), (5, "Fri")])
    legend_x = w - 34 - 5 * step - 70
    legend = (f'<text class="mono" x="{legend_x}" y="{y0 + 7 * step + 26}" font-size="11" fill="{t["ink3"]}">less</text>'
              + "".join(f'<rect x="{legend_x + 36 + i * step}" y="{y0 + 7 * step + 16}" width="{cell}" height="{cell}" '
                        f'rx="2.5" fill="{c}"/>' for i, c in enumerate(ramp))
              + f'<text class="mono" x="{legend_x + 42 + 5 * step}" y="{y0 + 7 * step + 26}" font-size="11" '
                f'fill="{t["ink3"]}">more</text>')
    bday = date.fromisoformat(busiest["date"])
    figures = [(f'{cal["totalContributions"]:,}', "contributions, last 12 months"),
               (f"{active}", "active days"), (f"{longest} d", "longest streak"),
               (f'{busiest["contributionCount"]}', f"busiest day, {bday.day} {MONTHS[bday.month - 1]}")]
    fig_svg = "".join(
        f'<g class="rise" {d(.1 + i * .12)}><text class="serif" x="{34 + i * 205}" y="74" font-size="26" '
        f'font-weight="500" fill="{t["ink"]}">{v}</text><text class="mono" x="{34 + i * 205}" y="93" '
        f'font-size="11" fill="{t["ink3"]}">{lab}</text></g>' for i, (v, lab) in enumerate(figures))
    extra = """
  .cell { transform-box: fill-box; transform-origin: 50% 50%; animation: pop .5s cubic-bezier(.2,.7,.2,1.3) both; }
  @keyframes pop { from { opacity: 0; transform: scale(.2); } to { opacity: 1; transform: none; } }
  @media (prefers-reduced-motion: reduce) { .cell { animation: none !important; } }
"""
    body = f"""{card(w, h, t)}
<text class="mono fade" x="34" y="34" font-size="11.5" letter-spacing="1.2" fill="{t["accent"]}">CONTRIBUTIONS</text>
{fig_svg}
{"".join(months)}{wdl}
{"".join(cells)}
{legend}"""
    svg = doc(w, h, "Contributions in the last 12 months",
              f'{cal["totalContributions"]} contributions in the last 12 months across {active} active days; '
              f'longest streak {longest} days; busiest day {busiest["contributionCount"]} contributions on {busiest["date"]}.',
              body)
    return svg.replace("</style>", extra + "</style>", 1)


def main():
    data = json.loads(Path(sys.argv[1]).read_text())
    cal = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    for theme in THEMES:
        (OUT / f"contrib-{theme}.svg").write_text(render(cal, theme), encoding="utf-8")
    print("wrote contrib-light.svg and contrib-dark.svg")


if __name__ == "__main__":
    main()
