#!/usr/bin/env python3
"""Make the figures for posts/2026-dyson-sphere.org and print the numbers the post quotes.

Writes growth.svg and scenarios.svg next to this script; paste them into the post's
export blocks. Reads Epoch AI's chip sales data from data/epoch (CC BY, see its README).
"""
import csv, math, os

ACCENT = "#81a2be"   # same blue as the other posts
ORANGE = "#de935f"   # base16 tomorrow orange
MUTED = "#666"
FONT = "Consolas,Monaco,monospace"
HERE = os.path.dirname(os.path.abspath(__file__))

# ---- inputs -----------------------------------------------------------
OVERHEAD = 1.6       # datacenter power / chip power (cooling, host CPUs, networking); a guess
GROWTH = 2.0         # the "keeps doubling" scenario: power roughly doubled over the last year
SOLAR_GW = 2780e3 / 8766          # 2,780 TWh of solar in 2025 (Our World in Data / Ember), as average GW
HUMANITY_GW = 166754e3 / 8766     # 166,754 TWh of primary energy in 2025 (Our World in Data)
EARTH_SUN_GW = 1361 * math.pi * 6.371e6 ** 2 / 1e9   # sunlight intercepted by Earth
SUN_GW = 3.828e26 / 1e9           # IAU nominal solar luminosity
ENERGY_GROWTH = (164494 / 64449) ** (1 / 49)     # humanity's energy use, 1975 -> 2024 (Our World in Data)

# ---- formatting ---------------------------------------------------------
PREFIX = " kMGTPEZYRQ"

def si(v, unit):
    """SI prefix, two significant digits; past Q, fall back to words."""
    k = min(10, int(math.floor(math.log10(v) / 3)))
    m = v / 10 ** (3 * k)
    word = ""
    for big, name in ((1e12, " trillion"), (1e9, " billion"), (1e6, " million")):
        if m >= big:
            m, word = m / big, name
            break
    m = float(f"{m:.2g}")
    num = f"{m:.0f}" if m >= 10 or m == int(m) else f"{m:g}"
    return f"{num}{word} {PREFIX[k].strip()}{unit}"

def svg_open(w, h, title):
    return [f'<svg viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg" '
            f'role="img" aria-label="{title}" '
            f'style="display:block;margin:1.5em auto;max-width:{w}px;width:100%;height:auto;font-family:{FONT}">']

MONTH = {"03": "March", "06": "June", "09": "September", "12": "December"}

def dot(x, y, r, color, tip):
    """A marker with a hover tooltip; the invisible ring makes it easier to hit."""
    return (f'<g><title>{tip}</title><circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{color}"/>'
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="10" fill="transparent"/></g>')

def text(x, y, s, size=12, anchor="start", fill="currentColor", weight=None):
    w = f' font-weight="{weight}"' if weight else ""
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" fill="{fill}"{w}>{s}</text>'

# ---- figure 1: AI datacenter power each June, with growth factors -------------------------
def epoch_quarters():
    pw, h1 = {}, {}
    path = os.path.join(HERE, "data", "epoch", "cumulative_timelines_by_designer.csv")
    for r in csv.DictReader(open(path)):
        if r["Incomplete"]:
            continue
        d = r["End date"]
        pw[d] = pw.get(d, 0.0) + float(r["Power in MW (median)"] or 0)
        h1[d] = h1.get(d, 0.0) + float(r["Compute estimate in H100e (median)"] or 0)
    return sorted(pw), pw, h1

def growth_fig():
    """AI datacenter power each June, with the year-over-year growth factor between bars."""
    dates, pw, _ = epoch_quarters()
    # June of each year; skip 2022, which is inflated because Epoch only counts chips sold since 2022
    junes = [d for d in dates if d[5:7] == "06" and d >= "2023"]
    vals = [pw[d] / 1e3 * OVERHEAD for d in junes]          # GW, with datacenter overhead
    w, h = 640, 300
    x0, x1, y0, yb = 60, 600, 40, 250
    top = 32
    Y = lambda g: yb - g / top * (yb - y0)
    slot = (x1 - x0) / len(junes)
    bw = 64
    cx = [x0 + slot * (i + 0.5) for i in range(len(junes))]
    s = svg_open(w, h, "Estimated AI datacenter power each June, 2023 to 2026, with growth from one year to the next")
    s.append('<defs><marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
             f'orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="{MUTED}"/></marker></defs>')
    for g in (0, 10, 20, 30):
        s.append(f'<line x1="{x0}" y1="{Y(g):.1f}" x2="{x1}" y2="{Y(g):.1f}" stroke="{MUTED}" stroke-opacity="{0.6 if g == 0 else 0.3}" stroke-width="1"/>')
        s.append(text(x0 - 6, Y(g) + 4, f"{g} GW", 11, "end", MUTED))
    for i, (d, v) in enumerate(zip(junes, vals)):
        tip = f"June {d[:4]}: about {v:.0f} GW" if v >= 10 else f"June {d[:4]}: about {v:.1f} GW"
        if i:
            tip += f" ({v / vals[i - 1]:.1f}x a year earlier, {v - vals[i - 1]:.0f} GW added)"
        s.append(f'<g><title>{tip}</title><rect x="{cx[i] - bw / 2:.1f}" y="{Y(v):.1f}" width="{bw}" '
                 f'height="{yb - Y(v):.1f}" rx="3" fill="{ACCENT}"/></g>')
        s.append(text(cx[i], Y(v) - 6, f"{v:.0f} GW" if v >= 10 else f"{v:.1f} GW", 12, "middle"))
        s.append(text(cx[i], yb + 18, f"June {d[:4]}", 11, "middle", MUTED))
    # identical horizontal arrows in the gaps between bars; only the labels carry the numbers
    ya = yb - 24
    for i in range(1, len(junes)):
        xa, xb = cx[i - 1] + bw / 2 + 10, cx[i] - bw / 2 - 10
        s.append(f'<line x1="{xa:.1f}" y1="{ya:.1f}" x2="{xb:.1f}" y2="{ya:.1f}" stroke="{MUTED}" '
                 f'stroke-width="1.5" marker-end="url(#arr)"/>')
        s.append(text((xa + xb) / 2, ya - 8, f"{vals[i] / vals[i - 1]:.1f}x", 13, "middle", weight="bold"))
    s.append(text(x0, h - 10, "Estimated AI datacenter power, including 1.6x overhead (Epoch AI).", 11, fill=MUTED))
    s.append('</svg>')
    return "\n".join(s)

# ---- figure 2: two futures, keeps doubling vs. keeps adding the same amount

def scenarios():
    """Measured AI datacenter power (GW) plus the two projections used in the post."""
    dates, pw, _ = epoch_quarters()
    hist = [(int(d[:4]) + int(d[5:7]) / 12, pw[d] / 1e3 * OVERHEAD) for d in dates]
    t0, p0 = hist[-1]
    add = p0 - hist[-5][1]                       # GW added in the last 12 months
    grow = lambda t: p0 * GROWTH ** (t - t0)
    flat = lambda t: p0 + add * (t - t0)
    return hist, t0, p0, add, grow, flat

def scenarios_fig():
    hist, t0, p0, add, grow, flat = scenarios()
    anchors = [("All solar panel output today", SOLAR_GW), ("All power humanity uses", HUMANITY_GW),
               ("All sunlight hitting Earth", EARTH_SUN_GW)]
    w, h = 640, 380
    x0, x1, y0, yb, t_end = 60, 620, 20, 330, 2062
    X = lambda t: x0 + (t - 2022) / (t_end - 2022) * (x1 - x0)
    Y = lambda g: yb - (math.log10(max(g, 0.1)) + 1) / 10 * (yb - y0)   # 100 MW .. 1 EW
    s = svg_open(w, h, "AI datacenter power: estimated, and two futures (keeps doubling every year, keeps adding the same amount)")
    for e in (-1, 0, 3, 6, 9):
        s.append(f'<line x1="{x0}" y1="{Y(10 ** e):.1f}" x2="{x1}" y2="{Y(10 ** e):.1f}" stroke="{MUTED}" stroke-opacity="0.3" stroke-width="1"/>')
        s.append(text(x0 - 6, Y(10 ** e) + 4, si(10 ** e * 1e9, "W"), 11, "end", MUTED))
    for yr in range(2025, 2061, 5):
        s.append(text(X(yr), yb + 18, str(yr), 11, "middle", MUTED))
    # anchor labels sit inside the plot, placed where the projection lines aren't
    spots = {"All solar panel output today": ("end", x1 - 4, 15), "All power humanity uses": ("end", x1 - 4, -6),
             "All sunlight hitting Earth": ("start", x0 + 6, -6)}
    for label, g in anchors:
        s.append(f'<line x1="{x0}" y1="{Y(g):.1f}" x2="{x1}" y2="{Y(g):.1f}" stroke="currentColor" stroke-opacity="0.5" stroke-dasharray="3 4" stroke-width="1"/>')
        anchor, lx, dy = spots[label]
        s.append(text(lx, Y(g) + dy, label, 12, anchor))
    ts = [t0 + i / 20 for i in range(int((t_end - t0) * 20) + 1)]
    def line(pts, c, wdt, dash=None):
        d = " ".join(("M" if i == 0 else "L") + f"{X(t):.1f} {Y(v):.1f}" for i, (t, v) in enumerate(pts))
        da = f' stroke-dasharray="{dash}"' if dash else ""
        return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{wdt}"{da}/>'
    s.append(line([(t, grow(t)) for t in ts if grow(t) <= 2e9], ACCENT, 2.2, "6 4"))
    s.append(line([(t, flat(t)) for t in ts], ORANGE, 2.2, "6 4"))
    s.append(line(hist, "currentColor", 2.6))
    s.append(dot(X(t0), Y(p0), 3.5, "currentColor",
                 f"Mid-{int(t0)}: about {p0:.0f} GW (Epoch AI's estimate, with 1.6x for datacenter overhead)"))
    for label, g in anchors:
        for f, c, how in ((grow, ACCENT, "Doubling every year"), (flat, ORANGE, f"Adding {add:.0f} GW a year")):
            tc = next((t for t in ts if f(t) >= g), None)
            if tc is not None:
                s.append(dot(X(tc), Y(g), 4, c, f"{how}, AI reaches {label[0].lower() + label[1:]} ({si(g * 1e9, 'W')}) in {round(tc)}"))
                s.append(text(X(tc), Y(g) - 9, str(round(tc)), 11, "middle", c))
    lx, ly = x1 - 4, yb - 46                           # empty lower-right corner, under the solar line
    s.append(text(lx, ly, "estimated (Epoch AI)", 12, "end"))
    s.append(text(lx, ly + 17, "keeps doubling every year", 12, "end", ACCENT))
    s.append(text(lx, ly + 34, f"keeps adding {add:.0f} GW a year", 12, "end", ORANGE))
    s.append('</svg>')
    return "\n".join(s)

if __name__ == "__main__":
    for name, fn in (("growth.svg", growth_fig), ("scenarios.svg", scenarios_fig)):
        with open(os.path.join(HERE, name), "w") as f:
            f.write(fn() + "\n")

    dates, pw, h1 = epoch_quarters()
    print("== What's Installed Today?")
    print(f"  {h1[dates[-1]] / 1e6:.1f}M H100-equivalents, {pw[dates[-1]] / 1e3:.1f} GW of chips, "
          f"{pw[dates[-1]] / 1e3 * OVERHEAD:.1f} GW with {OVERHEAD}x overhead (as of {dates[-1]})")

    print("== How Fast Is AI Power Growing?")
    yoy = [pw[dates[i]] / pw[dates[i - 4]] for i in (len(dates) - 9, len(dates) - 5, len(dates) - 1)]
    adds = [(pw[dates[i]] - pw[dates[i - 4]]) / 1e3 * OVERHEAD for i in (len(dates) - 9, len(dates) - 5, len(dates) - 1)]
    print(f"  year-over-year growth, last 3 years: {[round(g, 2) for g in yoy]}")
    print(f"  GW added in each of those years: {[round(a, 1) for a in adds]} (last ratio {adds[2] / adds[1]:.2f}x)")

    print("== Are We Dyson Sphere Yet?")
    hist, t0, p0, add, grow, flat = scenarios()
    print(f"  sun / humanity = {SUN_GW / HUMANITY_GW:.2e}; sun / AI = {SUN_GW / p0:.2e}")
    print(f"  at {GROWTH}x a year: {math.log(SUN_GW / p0) / math.log(GROWTH):.0f} years to the sun")
    anchors = [("solar", SOLAR_GW), ("humanity", HUMANITY_GW), ("earth", EARTH_SUN_GW), ("sun", SUN_GW)]
    print(f"  keeps growing {GROWTH}x: " + ", ".join(f"{n} {t0 + math.log(v / p0) / math.log(GROWTH):.1f}" for n, v in anchors))
    print(f"  keeps adding {add:.1f} GW/yr: " + ", ".join(f"{n} {t0 + (v - p0) / add:,.0f}" for n, v in anchors))
    print(f"  humanity's energy growth {ENERGY_GROWTH - 1:.2%}/yr: "
          f"{math.log(SUN_GW / HUMANITY_GW) / math.log(ENERGY_GROWTH):,.0f} years to the sun")

    print("== Suppose We Built One Anyway")
    AU, MERCURY_KG = 1.496e11, 3.30e23
    area = 4 * math.pi * (0.387 * AU) ** 2      # m^2, a shell at Mercury's orbit
    panels_kg = area * 1.0                      # thin panels, about 1 kg/m^2
    w_per_h100e = pw[dates[-1]] * 1e6 * OVERHEAD / h1[dates[-1]]
    chips = 0.2 * SUN_GW * 1e9 / w_per_h100e    # 20% efficient panels
    per_year = h1[dates[-1]] - h1[dates[-5]]    # H100-equivalents made in the last 12 months
    escape = lambda v: 0.5 * v ** 2             # J/kg to escape gravity, no rocket losses
    launch_j = panels_kg * escape(4.25e3)       # off Mercury
    humanity_j_per_year = HUMANITY_GW * 1e9 * 3.156e7
    print(f"  panel area {area / 5.1e14:.2e} Earth surfaces, mass {panels_kg / MERCURY_KG:.0%} of Mercury")
    print(f"  {w_per_h100e:.0f} W per H100-equivalent -> {chips:.2e} H100-equivalents")
    print(f"  {per_year / 1e6:.1f}M made last year -> {chips / per_year / 1.38e10:,.0f}x the age of the universe")
    print(f"  launch off Mercury: {launch_j / humanity_j_per_year:.2e} years of humanity's energy, "
          f"{launch_j / (SUN_GW * 1e9) / 60:.0f} minutes of the sun; Earth/Mercury escape energy {escape(11.2e3) / escape(4.25e3):.1f}x")
