"""SVG composition. No scripts, embedded photographs or remote font requests."""

import re
from html import escape
from xml.etree import ElementTree

from ascii_generator import portrait


def clean(value: object) -> str:
    return escape("".join(c for c in str(value) if c.isprintable()), quote=True)


class Canvas:
    def __init__(self, w: int, h: int, p: dict, title: str, desc: str):
        for value in [v for k, v in p.items() if k != "ink"] + p["ink"]:
            if not re.fullmatch("#[a-fA-F0-9]{6}", value):
                raise ValueError("Invalid theme color")
        self.p = p
        self.parts = [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-labelledby="title desc"><title id="title">{clean(title)}</title><desc id="desc">{clean(desc)}</desc>',
            '<style>text{font-family:"DejaVu Sans Mono","Liberation Mono",monospace;font-variant-ligatures:none} @media(prefers-reduced-motion:no-preference){.cursor{animation:blink 1.2s steps(2,end) 2}@keyframes blink{50%{opacity:.5}}}</style>',
        ]
        self.box(1, 1, w - 2, h - 2, "bg", 18, True)

    def box(self, x, y, w, h, k, r=0, border=False, cls=""):
        color = self.p[k]
        line = f' stroke="{self.p["border"]}" stroke-width="2"' if border else ""
        self.parts.append(
            f'<rect class="{cls}" x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{color}"{line}/>'
        )

    def label(self, x, y, value, size=18, k="text", bold=False, anchor="start"):
        color = self.p[k]
        self.parts.append(
            f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{700 if bold else 400}" fill="{color}" text-anchor="{anchor}">{clean(value)}</text>'
        )

    def render(self) -> str:
        document = "\n".join(self.parts + ["</svg>", ""])
        ElementTree.fromstring(document)
        return document

    def art(self, data, x, y, w, h):
        # Explicit x-coordinates keep glyph alignment independent of installed fonts.
        step = w / len(data[0])
        line = h / len(data)
        self.parts.append(
            f'<g aria-hidden="true" font-weight="700" font-size="{min(step * 1.82, line * 1.18):.2f}">'
        )
        for j, row in enumerate(data):
            for k, ink in enumerate(self.p["ink"]):
                run = [
                    (i, char)
                    for i, (level, char) in enumerate(row)
                    if k == level and char != " "
                ]
                if run:
                    xs = " ".join(f"{i * step + x:.1f}" for i, _ in run)
                    letters = clean("".join(char for _, char in run))
                    self.parts.append(
                        f'<text x="{xs}" y="{y + line * (j + 1):.1f}" fill="{ink}">{letters}</text>'
                    )
        self.parts.append("</g>")


def terminal(profile: dict, p: dict, raw: bytes, compact=False) -> str:
    w = 440 if compact else 1024
    x, y, gap = (24, 342, 25) if compact else (484, 102, 27)
    palette_y = y + 63 + len(profile["fields"]) * gap
    h = max(624 if compact else 484, palette_y + 38)
    c = Canvas(
        w,
        h,
        p,
        profile["name"] + " / terminal",
        ", ".join(" ".join(row) for row in profile["fields"]),
    )
    c.box(12, 12, w - 24, 45, "panel", 10)
    for i, color in enumerate(["secondary", "primary", "accent"]):
        c.box(28 + 20 * i, 29, 11, 11, color, 6)
    c.label(
        w / 2,
        41,
        "~/demetrius  /  zsh",
        15 if compact else 18,
        "muted",
        False,
        "middle",
    )
    c.label(w - 29, 41, "01", 15, "muted", False, "end")
    if compact:
        c.art(portrait(raw, 92, 37), 56, 66, 328, 242)
    else:
        c.art(portrait(raw), 38, 74, 394, 396)
    c.label(x, y, profile["prompt"], 23 if compact else 27, "primary", True)
    c.box(x + (232 if compact else 272), y - 19, 11, 22, "accent", 1, cls="cursor")
    c.box(x, y + 17, w - x - 28, 1, "border")
    for i, (key, value) in enumerate(profile["fields"]):
        yy = y + 48 + i * gap + (11 if i >= 8 else 0)
        if len(key) > 10 or len(value) > 26:
            raise ValueError("Terminal field is too long")
        c.label(
            x, yy, key, 16 if compact else 20, "accent" if i < 8 else "secondary", True
        )
        c.label(x + (105 if compact else 138), yy, value, 16 if compact else 20)
    for i, color in enumerate(
        ["primary", "secondary", "accent", "success", "text", "muted"]
    ):
        c.box(
            x + i * (37 if compact else 41),
            palette_y,
            33 if compact else 36,
            10,
            color,
            3,
        )
    return c.render()


def dashboard(p: dict, stats: dict, compact=False) -> str:
    w, h = (440, 727) if compact else (1024, 492)
    headers = [
        ("prs", "PRs"),
        ("issues", "Issues"),
        ("active", "Active days"),
        ("current", "Streak"),
        ("best", "Best streak"),
        ("deletions", "Lines removed"),
    ]
    c = Canvas(
        w,
        h,
        p,
        "Public GitHub activity",
        ", ".join(f"{name} {stats[k]}" for k, name in headers),
    )
    c.label(23, 39, "$ ./activity", 19 if compact else 23, "accent", True)
    dates = f"{stats['start']:%d %b %Y} – {stats['end']:%d %b %Y}"
    c.label(
        23 if compact else w - 26,
        65 if compact else 39,
        dates,
        15 if compact else 18,
        "muted",
        False,
        "start" if compact else "end",
    )
    for i, (k, name) in enumerate(headers):
        cols = 3 if compact else 6
        x = 13 + (i % cols + 0.5) * (w - 26) / cols
        y = (80 if compact else 60) + i // cols * 78
        c.label(
            x, y + 30, f"{stats[k]:,}", 22 if compact else 26, "text", True, "middle"
        )
        c.label(x, y + 54, name, 14 if compact else 16, "muted", False, "middle")
    c.box(22, 233 if compact else 140, w - 44, 1, "border")
    ox = 24
    oy = 274 if compact else 186
    c.label(ox, oy, "Language mix", 19 if compact else 21, "primary", True)
    colors = ["primary", "secondary", "accent", "success", "muted"]
    for i, (name, value) in enumerate(stats["languages"]):
        y = oy + 47 + i * 44
        c.label(ox, y, name[:13], 15 if compact else 17)
        c.box(ox + 132, y - 11, 163 if compact else 185, 10, "border", 5)
        c.box(
            ox + 132,
            y - 11,
            max(3, round((163 if compact else 185) * value / 100)),
            10,
            colors[i],
            5,
        )
        c.label(
            ox + (382 if compact else 400), y, f"{value:.1f}%", 16, "text", False, "end"
        )
    ox, oy = (24, 545) if compact else (511, 186)
    c.label(ox, oy, "Daily contributions", 19 if compact else 21, "primary", True)
    # One cell per UTC day, indexed by week and weekday.
    offset = stats["start"].weekday()
    step = 7.34 if compact else 9.2
    for i, v in enumerate(stats["daily"]):
        col, row = divmod(i + offset, 7)
        x = ox + step * col
        level = 0 if not v else 1 if v < 3 else 2 if v < 10 else 3 if v < 30 else 4
        color = ["border", "muted", "secondary", "primary", "accent"][level]
        c.box(
            round(x, 1),
            oy + 32 + row * (10 if compact else 16),
            round(step - 1.5, 1),
            8 if compact else 13,
            color,
            1.4,
        )
    y = oy + (127 if compact else 175)
    c.label(ox, y, stats["start"].strftime("%b %Y"), 15, "muted")
    c.label(
        ox + (387 if compact else 485),
        y,
        stats["end"].strftime("%b %Y"),
        15,
        "muted",
        False,
        "end",
    )
    c.label(ox, y + 34, "Fewer", 14, "muted")
    for i, key in enumerate(["border", "muted", "secondary", "primary", "accent"]):
        c.box(ox + 54 + 19 * i, y + 22, 14, 14, key, 3)
    c.label(ox + 157, y + 34, "More", 14, "muted")
    c.label(
        ox + (387 if compact else 485),
        y + 34,
        "Streaks in days",
        14,
        "muted",
        False,
        "end",
    )
    return c.render()
