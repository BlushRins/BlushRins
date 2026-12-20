"""Build responsive GitHub contribution panels from a single calendar query."""
import argparse
import datetime as dt
import json
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gen  # noqa: E402

QUERY = """query($login:String!) {
  user(login:$login) { contributionsCollection {
    totalCommitContributions totalPullRequestContributions
    contributionCalendar { totalContributions weeks {
      contributionDays { date contributionCount contributionLevel }
    } }
  } }
}"""
COLORS = {"NONE": "#534158", "FIRST_QUARTILE": "#935372", "SECOND_QUARTILE": "#cb718f",
          "THIRD_QUARTILE": "#f397ad", "FOURTH_QUARTILE": "#ffcad1"}
WEEKS, STEP = 16, 26


def activity(login):
    response = subprocess.check_output(["gh", "api", "graphql", "-f", f"query={QUERY}",
                                        "-f", f"login={login}"])
    data = json.loads(response)["data"]["user"]["contributionsCollection"]
    calendar = data["contributionCalendar"]
    days = [d for week in calendar["weeks"] for d in week["contributionDays"]]
    if len(days) < WEEKS * 7:
        raise ValueError("Incomplete GitHub contribution calendar")
    metrics = [
        ("Contributions", calendar["totalContributions"]),
        ("Active days", sum(d["contributionCount"] > 0 for d in days)),
        ("Commits", data["totalCommitContributions"]),
        ("Pull requests", data["totalPullRequestContributions"]),
    ]
    return metrics, days[-WEEKS * 7:]


def snake(chart):
    # Weave up and down each week. The top row is the continuous return path.
    corners = [(0, 0)]
    for x in range(WEEKS):
        corners.extend([(x, 1), (x, 6)] if x % 2 == 0 else [(x, 6), (x, 1)])
    corners.extend([(WEEKS - 1, 0), (0, 0)])
    distance = 0
    frames = []
    px, py = corners[0]
    for x, y in corners:
        distance += abs(x - px) + abs(y - py)
        progress = 100 * distance / (WEEKS * 7)
        frames.append(f"{progress:.4f}%{{transform:translate({x * STEP}px,{y * STEP}px)}}")
        px, py = x, y
    css = ET.SubElement(chart, gen.q("style"))
    css.text = (
        "@keyframes trail{" + "".join(frames) + "}"
        ".trail rect{animation:trail 22.4s linear infinite}"
        "@media(prefers-reduced-motion:reduce){*{animation:none!important}.trail{display:none}}"
    )
    trail = ET.SubElement(chart, gen.q("g"), {"class": "trail", "fill": "#abe7c3"})
    for i in reversed(range(5)):
        size = 22 - i * 2
        ET.SubElement(trail, gen.q("rect"), {
            "x": str(2 + i), "y": str(2 + i), "width": str(size), "height": str(size),
            "rx": "6", "fill-opacity": str(1 - i * .12),
            "style": f"animation-delay:{-15.6 + i * .2:.1f}s",
        })


def card(metrics, days, mobile, still):
    width, height = (480, 530) if mobile else (920, 315)
    left, top = (32, 294) if mobile else (472, 78)
    date = dt.date.fromisoformat(days[-1]["date"])
    summary = ", ".join(f"{value:,} {name.lower()}" for name, value in metrics)
    svg = ET.fromstring(f"""<svg xmlns="{gen.SVG}" width="{width}" height="{height}"
          viewBox="0 0 {width} {height}" role="img">
        <title>Past year on GitHub — {summary}</title>
        <desc>Last {WEEKS} weeks ending {date}. Brighter pink means more contributions.</desc>
        <defs><linearGradient id="plum" x2="1" y2=".5">
          <stop stop-color="#231c2f"/><stop offset="1" stop-color="#3b293e"/>
        </linearGradient></defs>
        <rect width="{width}" height="{height}" rx="19" fill="url(#plum)"/>
        </svg>""")

    def label(x, y, text, size=18, color="#decada", bold=False, anchor="start"):
        el = ET.SubElement(svg, gen.q("text"), {
            "x": str(x), "y": str(y), "text-anchor": anchor, "font-size": str(size),
            "font-family": "sans-serif", "font-weight": "bold" if bold else "normal",
            "fill": color,
        })
        el.text = text

    label(36, 45, "Past year", 20, "#abe7c3", True)
    label(435 if mobile else 399, 45, f"{date:%b %d, %Y}", 17, anchor="end")
    for i, (name, count) in enumerate(metrics):
        x = 36 + (i % 2) * (220 if mobile else 196)
        y = (103 + (i // 2) * 90) if mobile else (120 + (i // 2) * 118)
        label(x, y, f"{count:,}", 44, "#ffb2c7", True)
        label(x, y + 30, name, 20, "#fff1dd")
    if not mobile:
        ET.SubElement(svg, gen.q("path"), {"d": "M435 32V280", "stroke": "#62475f"})
    label(left + 2, top - 29, f"Last {WEEKS} weeks", 20, "#abe7c3", True)
    label(left + 278, top - 29, "Less", 16, anchor="end")
    label(left + 414, top - 29, "More", 16, anchor="end")
    for index, color in enumerate(COLORS.values()):
        ET.SubElement(svg, gen.q("rect"), {
            "x": str(left + 287 + 17 * index), "y": str(top - 41),
            "width": "13", "height": "13", "rx": "3", "fill": color,
        })
    chart = ET.SubElement(svg, gen.q("g"), {"transform": f"translate({left} {top})"})
    for i, day in enumerate(days):
        col, row = divmod(i, 7)
        ET.SubElement(chart, gen.q("rect"), {
            "x": str(STEP * col + 2), "y": str(STEP * row + 2), "rx": "5",
            "width": "22", "height": "22", "fill": COLORS[day["contributionLevel"]],
        })
    if not still:
        snake(chart)
    for day, offset, anchor in [(days[0], 2, "start"), (days[-1], 414, "end")]:
        stamp = dt.date.fromisoformat(day["date"])
        label(left + offset, top + 208, f"{stamp:%b %d}", 16, anchor=anchor)
    return ET.ElementTree(svg)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("owner")
    parser.add_argument("dest", type=Path)
    args = parser.parse_args()
    metrics, days = activity(args.owner)
    args.dest.mkdir(parents=True, exist_ok=True)
    for mobile in (False, True):
        for still in (False, True):
            stem = "calendar" if still else "snake"
            path = args.dest / (stem + ("-mobile" if mobile else "") + ".svg")
            card(metrics, days, mobile, still).write(path, encoding="utf-8")
            gen.outline_file(path)
    if gen.MISSING:
        raise SystemExit(f"Missing glyphs: {gen.MISSING}")


if __name__ == "__main__":
    main()
