#!/usr/bin/env python3
"""Generate the SVG figures for posts/2026-io500-random-order.org.

Needs the dump_orders binary (dump_orders.c linked against IOR's
utilities-rand.c from before and after hpc/ior#589) as argv[1].
Writes next_block_lfsr.svg, next_block_mixer.svg and cycle_walk.svg next to this script; paste them
into the post's export blocks."""
import os, subprocess, sys

ACCENT = "#81a2be"   # same blue as the gf-lfsr post
MUTED = "#666"
FONT = "Consolas,Monaco,monospace"
HERE = os.path.dirname(os.path.abspath(__file__))
MASK64 = (1 << 64) - 1

def order(kind, n, seed):
    out = subprocess.run([sys.argv[1], kind, str(n), str(seed)], capture_output=True, text=True, check=True).stdout
    return [int(x) for x in out.split()]

# ---- figure 1: each read plotted against the next one -------------------
def scatter_panel(xo, title, seq, n, size):
    s = [f'<text x="{xo + size/2}" y="16" font-size="15" text-anchor="middle" fill="currentColor">{title}</text>',
         f'<rect x="{xo}" y="26" width="{size}" height="{size}" fill="none" stroke="{MUTED}" stroke-width="1"/>']
    for a, b in zip(seq, seq[1:]):
        x = xo + a / n * size
        y = 26 + size - b / n * size
        s.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="1.6" fill="{ACCENT}"/>')
    # corner ticks so it's clear the axes are block numbers 0..n-1
    s.append(f'<text x="{xo}" y="{26 + size + 16}" font-size="11" text-anchor="start" fill="{MUTED}">0</text>')
    s.append(f'<text x="{xo + size}" y="{26 + size + 16}" font-size="11" text-anchor="end" fill="{MUTED}">{n - 1}</text>')
    s.append(f'<text x="{xo + size/2}" y="{26 + size + 30}" font-size="13" text-anchor="middle" fill="{MUTED}">this read\'s block</text>')
    return s

def next_block_fig(kind, title, n=1000, seed=1):
    size, lab = 320, 44
    w, h = lab + size + 8, 26 + size + 40
    s = [f'<svg viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg" '
         f'style="display:block;margin:1.5em auto;max-width:{w}px;width:100%;height:auto;font-family:{FONT}">',
         f'<title>{title}: each block read plotted against the next block read, {n} blocks</title>']
    s += scatter_panel(lab, title, order(kind, n, seed), n, size)
    s.append(f'<text x="12" y="{26 + size/2}" font-size="13" text-anchor="middle" fill="{MUTED}" '
             f'transform="rotate(-90 12 {26 + size/2})">next read\'s block</text>')
    s.append(f'<text x="{lab - 4}" y="{26 + size}" font-size="11" text-anchor="end" fill="{MUTED}">0</text>')
    s.append(f'<text x="{lab - 4}" y="{26 + 10}" font-size="11" text-anchor="end" fill="{MUTED}">{n - 1}</text>')
    s.append('</svg>')
    return "\n".join(s)

# ---- figure 2: cycle walking on k = 4 bits, 10 blocks -------------------
def splitmix64(x):
    z = (x + 0x9e3779b97f4a7c15) & MASK64
    z = ((z ^ (z >> 30)) * 0xbf58476d1ce4e5b9) & MASK64
    z = ((z ^ (z >> 27)) * 0x94d049bb133111eb) & MASK64
    return z ^ (z >> 31)

def mixer(k, seed):
    m, sa, sb, key = (1 << k) - 1, (k + 1) // 2, (k + 2) // 3, splitmix64(seed)
    P2, P3 = 14029467366897019727, 1609587929392839161
    def mix(x):
        for half in (key & m, (key >> 32) & m):
            x ^= half
            x ^= x >> sa; x = (x * P2) & m
            x ^= x >> sb; x = (x * P3) & m
            x ^= x >> sa
        return x
    return mix

def walk(mix, n, i):
    path = [i, mix(i)]
    while path[-1] >= n:
        path.append(mix(path[-1]))
    return path

def cycle_walk_fig(n=10, k=4):
    # pick a seed whose permutation has a 2-hop walk, and check our Python
    # copy of the mixer against IOR's code
    for seed in range(1, 1000):
        mix = mixer(k, seed)
        walks = {i: walk(mix, n, i) for i in range(n)}
        i = next((i for i in range(n) if len(walks[i]) == 4), None)
        if i is not None:
            break
    assert [walks[j][-1] for j in range(n)] == order("perm", n, seed), "python mixer != IOR"
    path = walks[i]
    cell, gap, x0, y0 = 34, 6, 10, 120
    w, h = x0 * 2 + 16 * cell + 15 * gap, y0 + cell + 62
    cx = lambda v: x0 + v * (cell + gap) + cell / 2
    s = [f'<svg viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg" '
         f'style="display:block;margin:1.5em auto;max-width:{w}px;width:100%;height:auto;font-family:{FONT}">',
         f'<title>Cycle walking: the mixer shuffles 0..15; block {i} maps to {path[1]}, '
         f'which is outside 0..9, so the mixer is applied again until it lands on {path[-1]}</title>',
         '<defs><marker id="cw-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
         f'<path d="M0,0 L10,5 L0,10 z" fill="{ACCENT}"/></marker></defs>']
    for v in range(16):
        x = x0 + v * (cell + gap)
        inside = v < n
        s.append(f'<rect x="{x}" y="{y0}" width="{cell}" height="{cell}" rx="6" fill="none" '
                 f'stroke="{ACCENT if inside else MUTED}" stroke-width="2"{"" if inside else " stroke-dasharray=\"4 3\""}/>')
        s.append(f'<text x="{x + cell/2}" y="{y0 + cell/2 + 5}" font-size="14" text-anchor="middle" '
                 f'fill="{"currentColor" if inside else MUTED}">{v}</text>')
    for a, b in zip(path, path[1:]):
        xa, xb = cx(a), cx(b)
        lift = 24 + abs(xb - xa) * 0.2
        s.append(f'<path d="M{xa},{y0 - 4} C{xa},{y0 - lift} {xb},{y0 - lift} {xb},{y0 - 6}" fill="none" '
                 f'stroke="{ACCENT}" stroke-width="2" marker-end="url(#cw-arrow)"/>')
    by = y0 + cell + 22
    s.append(f'<text x="{(cx(0) + cx(n - 1)) / 2}" y="{by}" font-size="13" text-anchor="middle" fill="currentColor">the {n} real blocks</text>')
    s.append(f'<text x="{(cx(n) + cx(15)) / 2}" y="{by}" font-size="13" text-anchor="middle" fill="{MUTED}">outside, keep going</text>')
    s.append(f'<text x="{w/2}" y="{by + 24}" font-size="13" text-anchor="middle" fill="currentColor">'
             f'position {i}: {" → ".join(map(str, path))}</text>')
    s.append('</svg>')
    return "\n".join(s), seed, path


if __name__ == "__main__":
    open(os.path.join(HERE, "next_block_lfsr.svg"), "w").write(next_block_fig("lfsr", "LFSR") + "\n")
    open(os.path.join(HERE, "next_block_mixer.svg"), "w").write(next_block_fig("perm", "bit mixer") + "\n")
    svg, seed, path = cycle_walk_fig()
    open(os.path.join(HERE, "cycle_walk.svg"), "w").write(svg + "\n")
    print("cycle walk: seed", seed, "path", path)
