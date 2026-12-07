#!/usr/bin/env python3
# Draws img/fixture-tileset.svg: the main test tileset of
# gimp-tileset-export (tests/fixtures.py, MAIN), as tests/gimp-build.py
# paints it, with its tile ids, collision paths and animations marked.
# Usage: python3 -I tools/fixture-svg.py ../path/to/gimp-tileset-export/tests
import os
import sys

sys.path.insert(0, sys.argv[1])
import fixtures as fx  # noqa: E402

S = 8                                   # screen pixels per image pixel
spec = fx.MAIN
W, H = spec['size']
out = []
add = out.append
add(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-4 -4 {W*S+8} {H*S+8}" '
    f'width="{W*S+8}" height="{H*S+8}" font-family="DejaVu Sans Mono, Menlo, Consolas, monospace">')
add('<defs><pattern id="chk" width="8" height="8" patternUnits="userSpaceOnUse">'
    '<rect width="8" height="8" fill="#f3f1ea"/><rect width="4" height="4" fill="#dedad0"/>'
    '<rect x="4" y="4" width="4" height="4" fill="#dedad0"/></pattern></defs>')
add(f'<rect x="0" y="0" width="{W*S}" height="{H*S}" fill="url(#chk)"/>')

painted = set(fx.BASE_TILES) | {t for t, _ in fx.WATER_FRAMES} | set(fx.TORCH_TILES)
tw, th = spec['tile']
for tid in range(spec['columns'] * spec['rows']):
    x, y = fx.cell_origin(tid)
    if tid in painted:
        r, g, b = fx.COLORS[tid]
        add(f'<rect x="{x*S}" y="{y*S}" width="{tw*S}" height="{th*S}" fill="rgb({r},{g},{b})"/>')
    add(f'<text x="{x*S+5}" y="{y*S+15}" font-size="12" fill="#fff" stroke="#000" '
        f'stroke-width="3" paint-order="stroke">{tid}</text>')

# collision paths: polygons in image pixels
for name, strokes in fx.COLLISION.items():
    for pts in strokes:
        d = ' '.join(f'{px*S},{py*S}' for px, py in pts)
        add(f'<polygon points="{d}" fill="rgba(255,255,255,0.28)" stroke="#111" '
            f'stroke-width="2.5" stroke-dasharray="7 4" stroke-linejoin="round"/>')
ox, oy = fx.cell_origin(fx.CIRCLE['tile'])
cx, cy = fx.CIRCLE['centre']
add(f'<circle cx="{(ox+cx)*S}" cy="{(oy+cy)*S}" r="{fx.CIRCLE["radius"]*S}" '
    f'fill="rgba(255,255,255,0.28)" stroke="#111" stroke-width="2.5" stroke-dasharray="7 4"/>')


# animations: a small arrow from each frame to the next
def arrow(a, b):
    ax, ay = fx.cell_origin(a)
    bx, by = fx.cell_origin(b)
    x1, x2 = (ax + tw) * S - 14, bx * S + 14
    y = (ay + th) * S - 14
    add(f'<path d="M{x1} {y} L{x2} {y} M{x2-6} {y-5} L{x2} {y} L{x2-6} {y+5}" '
        f'fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round"/>')
    add(f'<path d="M{x1} {y} L{x2} {y} M{x2-6} {y-5} L{x2} {y} L{x2-6} {y+5}" '
        f'fill="none" stroke="#111" stroke-width="2" stroke-linecap="round"/>')


frames = [t for t, _ in fx.WATER_FRAMES]
for a, b in zip(frames, frames[1:]):
    arrow(a, b)
for a, b in zip(fx.TORCH_TILES, fx.TORCH_TILES[1:]):
    arrow(a, b)
add('</svg>')

here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(here, 'img', 'fixture-tileset.svg'), 'w') as f:
    f.write('\n'.join(out) + '\n')
