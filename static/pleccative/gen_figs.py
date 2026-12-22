#!/usr/bin/env python3
"""Make the figures for the two pleccative numbers posts.

Paste numberline.svg into 2026-12-21-pleccative-numbers-almost-work.org
and sets.svg, grid.svg, and subtraction.svg into 2026-12-21-fixing-pleccative-numbers.org.
"""
import math, os

GREEN = "#4caf50"    # same green as the .third words in the post
PURPLE = "#ac83e8"
MUTED = "#666"
FONT = "Consolas,Monaco,monospace"
HERE = os.path.dirname(os.path.abspath(__file__))


def svg_open(w, h, label, *, marker="arr"):
    opening = (f'<svg viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg" role="img" '
            f'aria-label="{label}" style="display:block;margin:1.5em auto;max-width:{w}px;'
            f'width:100%;height:auto;font-family:{FONT}">\n')
    if not marker:
        return opening
    return opening + (f'<defs><marker id="{marker}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" '
            f'markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" '
            f'fill="currentColor"/></marker></defs>\n')


def text(x, y, s, size=12, anchor="middle", fill="currentColor", weight="normal"):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" '
            f'fill="{fill}" font-weight="{weight}">{s}</text>\n')


def green_bars(s):
    """Color the pleccative parts (like |3) of a label green."""
    import re
    return re.sub(r"\|(?:\d+|\(-\d+\))", lambda m: f'<tspan fill="{GREEN}">{m.group(0)}</tspan>', s)


def line(x1, y1, x2, y2, stroke=MUTED, width=1, extra=""):
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="{stroke}" stroke-width="{width}" {extra}/>\n')


def arrow(x1, y1, x2, y2, marker):
    return line(x1, y1, x2, y2, "currentColor", 2, f'marker-end="url(#{marker})"')


def numberline():
    """Adding moves you along the line: 2 + 3 = 5 and 2 + -4 = -2."""
    w, h, unit, y = 560, 120, 40, 85
    x = lambda v: w / 2 + v * unit
    out = svg_open(w, h, "A number line from -6 to 6. Starting at 2, adding 3 moves right to 5, "
                         "and adding -4 moves left to -2.")
    out += line(x(-6.5), y, x(6.5), y, MUTED, 1.5)
    for v in range(-6, 7):
        out += line(x(v), y - 5, x(v), y + 5)
        out += text(x(v), y + 22, v, 11, fill=MUTED)

    def hop(a, b, lift, label):
        mx = (x(a) + x(b)) / 2
        s = (f'<path d="M{x(a):.1f} {y - 8} Q{mx:.1f} {y - 8 - lift} {x(b):.1f} {y - 8}" '
             f'fill="none" stroke="currentColor" stroke-width="2" marker-end="url(#arr)"/>\n')
        return s + text(mx, y - 8 - lift / 2 - 6, label, 13, weight="bold")

    out += hop(2, 5, 45, "+3")
    out += hop(2, -2, 95, "+ -4")
    out += f'<circle cx="{x(2):.1f}" cy="{y}" r="4" fill="currentColor"/>\n'
    return out + "</svg>\n"


def x(a):
    return 188 + 40 * a


def y(b):
    return 196 - 40 * b


def plane(label, bottom=0, marker=None):
    """Keep the origin and scale fixed as subtraction extends the grid."""
    out = svg_open(460, y(bottom) + 44, label, marker=marker)
    for b in range(bottom, 5):
        if b:
            out += line(x(-4), y(b), x(6), y(b), extra='stroke-opacity=".25"')
    for a in range(-4, 7):
        out += line(x(a), y(bottom), x(a), y(4), extra='stroke-opacity=".25"')
    out += line(x(-4), y(0), x(6), y(0), MUTED, 2)
    out += line(x(0), y(0), x(0), y(4), GREEN, 2)
    if bottom < 0:
        out += line(x(0), y(0), x(0), y(bottom), PURPLE, 2)
        out += text(x(0), y(bottom)+25, "neccative", 14, fill=PURPLE, weight="bold")
    out += text(x(0), 17, "pleccative", 14, fill=GREEN, weight="bold")
    out += text(x(6), 185 if bottom else 219, "normal", 14, "end")
    out += text(x(0)-10 if bottom else x(0), 219, "0", 14)
    return out


def sets():
    out = plane("Each dot is one number. The normal part runs horizontally "
                "and the pleccative part vertically. The circled point is (4, 3).")
    out += line(x(0), y(3), x(4)-9, y(3), GREEN, 2, 'stroke-dasharray="5 4"')
    out += line(x(4), y(0), x(4), y(3)+9, GREEN, 2, 'stroke-dasharray="5 4"')
    for b in range(5):
        for a in range(-4, 7):
            color = GREEN if b and not a else "currentColor"
            radius = 4 if (a, b) in [(4, 0), (0, 3), (4, 3)] else 2.8
            out += f'<circle cx="{x(a)}" cy="{y(b)}" r="{radius}" fill="{color}"/>\n'
    out += text(x(4), 219, "4", 14)
    out += text(x(0)-8, y(3)-8, "|3", 14, "end", GREEN, "bold")
    out += f'<circle cx="{x(4)}" cy="{y(3)}" r="9" fill="none" stroke="{GREEN}" stroke-width="2"/>\n'
    out += text(x(4)+8, y(3)-13, "(4, 3)", 15, "start", weight="bold")
    return out + "</svg>\n"


def steps(end, marker):
    angle = math.atan2(y(end) - y(1), x(2) - x(3))
    out = arrow(x(3), y(1), x(2) - 5 * math.cos(angle), y(end) - 5 * math.sin(angle), marker)
    for a, b in [(3, 1), (2, end)]:
        out += f'<circle cx="{x(a)}" cy="{y(b)}" r="4" fill="currentColor"/>\n'
    return out


def grid():
    out = plane("Start at 3 + |1 and move left 1 and up 2 to 2 + |3.",
                marker="arr")
    out += steps(3, "arr")
    out += text(x(3)+10, y(1)+18, green_bars("3 + |1"), 14, "start", weight="bold")
    out += text(x(2)+10, y(3)-10, green_bars("2 + |3"), 14, "start", weight="bold")
    out += text(x(2.5)+14, y(2)+5, green_bars("+ (-1 + |2)"), 14, "start")
    return out + "</svg>\n"


def subtraction():
    out = plane("From 3 + |1, subtract 1 + |3 by moving left 1 and down 3 to 2 plus neccative 2.",
                bottom=-3, marker="subtract-arr")
    out += steps(-2, "subtract-arr")
    out += text(x(3)+10, y(1)-10, green_bars("3 + |1"), 14, "start", weight="bold")
    out += text(x(2)+10, y(-2)+18, f'2 + <tspan fill="{PURPLE}">‖2</tspan>', 14, "start", weight="bold")
    out += text(x(2.5)+14, y(-0.5)+5, green_bars("− (1 + |3)"), 14, "start")
    return out + "</svg>\n"


if __name__ == "__main__":
    for name, fn in (("numberline.svg", numberline), ("sets.svg", sets), ("grid.svg", grid),
                     ("subtraction.svg", subtraction)):
        with open(os.path.join(HERE, name), "w") as f:
            f.write(fn())
        print("wrote", name)
