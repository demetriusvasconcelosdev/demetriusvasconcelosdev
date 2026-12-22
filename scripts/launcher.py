"""Original perspective drawing for the outbound shareware link."""

from svg_generator import Canvas


def passage() -> str:
    """Project nested bulkheads and floor lights around a distant vanishing point."""
    sections = [
        '<defs><linearGradient id="sky" x2="0" y2="1"><stop stop-color="#261c46"/><stop offset=".5" stop-color="#e96148"/><stop offset="1" stop-color="#171930"/></linearGradient></defs>',
        '<rect x="-330" y="-90" width="660" height="180" fill="#10162a"/>',
        '<rect x="-90" y="-65" width="180" height="130" fill="url(#sky)"/>',
        '<circle cx="4" cy="-14" r="22" fill="#ffcc82"/>',
        '<path d="M-80 9l24-20 20 12 9-9 17 12 18-7 10 6 18-18 21 12 23-7V36H-80Z" fill="#612d49"/>',
        '<path d="M-80 20l16-16 22 7 15-7 12 7 13 3 24-9 14 4 27-17 17 1V60H-80Z" fill="#29263e"/>',
        '<path d="M-80 20H80L330 85H-330Z" fill="#313550"/>',
    ]
    # Draw distant geometry first. Reflect one half to keep the origin fixed.
    for side in [1, -1]:
        sections.append(f'<g transform="scale({side} 1)">')
        sections.append('<path d="M46 17L300 83H164L26 17Z" fill="#161f32"/>')
        sections.append('<path d="M53 16L316 85H298L49 16Z" fill="#ff9b6d"/>')
        for index in range(10, 0, -1):
            depth = 1 / (index + 0.25)
            x = round(470 * depth, 2)
            y = round(170 * depth, 2)
            sections.append(
                f'<path d="M0 {y}H{x}" stroke="#111b30" stroke-width="{max(1, y / 32):.1f}"/>'
            )
        for index in range(8, 0, -1):
            scale = 3.4 / (index + 0.2)
            sections.append(f'<g transform="scale({scale:.3f})">')
            sections.extend(
                [
                    '<path d="M95 40V-26L74-47H0V-109H260V94Z" fill="#151c31" stroke="#090e20" stroke-width="3"/>',
                    '<path d="M99 36V-24L112-35 130-29V44Z" fill="#323956"/>',
                    '<path d="M113-30V38L126 42V-25Z" fill="#212742"/>',
                    '<path d="M100-17L109-23V27L100 23Z" fill="#536587"/>',
                    '<path d="M96 36V-26L74-48H0" fill="none" stroke="#7284ab" stroke-width="3"/>',
                    '<path d="M90-27L73-44H42" fill="none" stroke="#73daca" stroke-width="3"/>',
                    '<path d="M105-15V7" stroke="#ff8b59" stroke-width="4" class="light"/>',
                    '<path d="M135 47V-36L116-53H167V59Z" fill="#3c4667" stroke="#0b1328" stroke-width="4"/>',
                    '<path d="M143 14L159 18V38L143 33Z" fill="#1b2439"/>',
                    '<path d="M145 21L157 24M145 27L157 30" stroke="#7aa2f7" stroke-width="2"/>',
                    '<path d="M95 33L165 53V60L95 40Z" fill="#101526"/>',
                    '<path d="M98 36L121 42" stroke="#73daca" stroke-width="2"/>',
                    "</g>",
                ]
            )
        sections.append("</g>")
    return "".join(sections)


def launcher(theme: dict, compact: bool = False, *, motion: bool = True) -> str:
    w, h = (440, 130) if compact else (1024, 160)
    c = Canvas(
        w,
        h,
        theme,
        "Play DOOM",
        "Open the shareware first episode in DOS Games Archive. The illustrated passage is original artwork.",
    )
    if motion:
        c.parts.append(
            "<style>@media(prefers-reduced-motion:no-preference){.approach{animation:advance 1.6s ease-out}.light{animation:pulse .8s ease-in-out 2}}@keyframes advance{from{transform:scale(.86)}to{transform:scale(1)}}@keyframes pulse{50%{opacity:.55}}</style>"
        )
    edge = 237 if compact else 411
    c.box(10, 10, w - 20, h - 20, "panel", 11)
    c.parts.extend(
        [
            f'<clipPath id="window"><rect x="{edge}" y="10" width="{w - edge - 10}" height="{h - 20}" rx="10"/></clipPath>',
            f'<g clip-path="url(#window)"><rect x="{edge}" y="10" width="{w - edge - 10}" height="{h - 20}" fill="#10162a"/>',
            f'<g transform="translate({(w + edge - 10) / 2} {h / 2}) scale({0.73 if compact else 1.1})"><g class="approach">',
            passage(),
            "</g></g></g>",
        ]
    )
    left = 24 if compact else 36
    c.label(
        left,
        35 if compact else 43,
        "$ ./doom",
        16 if compact else 21,
        "secondary",
        True,
    )
    y = 47 if compact else 57
    c.box(left, y, 166 if compact else 217, 36 if compact else 46, "accent", 7)
    c.parts.append(
        f'<path fill="{theme["bg"]}" d="M{left + 15} {y + (10 if compact else 15)}v16l13-8Z"/>'
    )
    c.label(
        left + 38,
        y + (24 if compact else 31),
        "Play DOOM",
        18 if compact else 25,
        "bg",
        True,
    )
    c.label(
        left,
        105 if compact else 132,
        "DOS Games Archive" if compact else "Episode 1 · DOS Games Archive",
        15 if compact else 19,
        "muted",
    )
    return c.render()
