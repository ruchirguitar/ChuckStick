"""Labelled pictures and diagrams for ChuckStick, as SVG.
Usage: node scripts/band_table.js | python3 docs/images/src/draw.py RENDER_DIR OUT_DIR"""
import base64, json, os, sys
from html import escape
RD, OUT = sys.argv[1:3]; BANDS = json.load(sys.stdin); B20 = next(b for b in BANDS if b['name'] == '20 m')
INK, SUB, BG, CARD, LINE, CU, NAVY, AMB, GRN, STEEL, PIPE = '#1B2430', '#5E6875', '#F4F1EA', '#FFFFFF', '#D6D0C4', '#B8552A', '#14304F', '#C98A1B', '#2F7D57', '#7D8894', '#DDDDB0'
class D:
    def __init__(s, w, h, bg=BG): s.w, s.h, s.o = w, h, [f'<rect width="{w}" height="{h}" fill="{bg}"/>']
    def a(s, x): s.o.append(x)
    def t(s, x, y, tx, z=22, c=INK, an='start', w=500): s.a(f'<text x="{x}" y="{y}" font-size="{z}" fill="{c}" text-anchor="{an}" font-weight="{w}">{escape(str(tx))}</text>')
    def r(s, x, y, w, h, f=CARD, st=LINE, sw=2, rx=12, e=''): s.a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{f}" stroke="{st}" stroke-width="{sw}" {e}/>')
    def p(s, d, c=INK, sw=3, f='none', e=''): s.a(f'<path d="{d}" fill="{f}" stroke="{c}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round" {e}/>')
    def c(s, x, y, r, f=CARD, st=CU, sw=3): s.a(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{f}" stroke="{st}" stroke-width="{sw}"/>')
    def head(s, a, b): s.t(60, 72, a, 40, w=700); s.t(60, 108, b, 22, SUB)
    def arrow(s, x0, y0, x1, y1, c=INK, sw=3):
        import math; a = math.atan2(y1-y0, x1-x0); s.p(f'M{x0} {y0} L{x1} {y1}', c, sw)
        s.p('M%f %f L%f %f L%f %f'%(x1-14*math.cos(a-.45), y1-14*math.sin(a-.45), x1, y1, x1-14*math.cos(a+.45), y1-14*math.sin(a+.45)), c, sw)
    def dim(s, x0, x1, y, tx, c=CU): s.arrow((x0+x1)/2, y, x0, y, c, 2); s.arrow((x0+x1)/2, y, x1, y, c, 2); s.t((x0+x1)/2, y-10, tx, 19, c, 'middle', 600)
    def save(s, n): open(f'{OUT}/{n}.svg', 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{s.w}" height="{s.h}" viewBox="0 0 {s.w} {s.h}" font-family="Avenir Next, Inter, Helvetica, Arial, sans-serif">'+''.join(s.o)+'</svg>')
    def img(s, n, x, y, k=1): j = json.load(open(f'{RD}/{n}.json')); b = base64.b64encode(open(f'{RD}/{n}.png', 'rb').read()).decode(); s.a(f'<image href="data:image/png;base64,{b}" x="{x}" y="{y}" width="{j["w"]*k}" height="{j["h"]*k}"/>'); return {q: (x+v[0]*k, y+v[1]*k) for q, v in j['at'].items()}
def label(d, at, key, tx, ty, name, sub, up=True):       # straight leader, with an elbow if the label is moved sideways
    x, y = at[key]; yy = ty+36 if up else ty-28; m = yy+(18 if up else -18)
    d.p(f'M{x} {y} L{x} {m} L{tx} {yy}' if abs(tx-x) > 4 else f'M{x} {y} V{yy}', CU, 2.5); d.c(x, y, 6)
    d.t(tx, ty, name, 22, w=700, an='middle'); d.t(tx, ty+25, sub, 18, SUB, 'middle')
def picture(n, title, sub, ren, h, y, labels, w=1800, k=1):
    d = D(w, h); d.head(title, sub); at = d.img(ren, (w-json.load(open(f'{RD}/{ren}.json'))['w']*k)/2, y, k)
    for q in labels: label(d, at, *q)
    d.save(n)
UP, DN = True, False
picture('overview', 'What goes where', 'The bare antenna, before the black heat shrink goes on. The plain pipe sections and the whip are shown shortened.', 'whole', 850, 190, [
  ('adapter', 131, 690, 'Drill chuck adapter', '3/8"-24 thread', DN), ('strap', 205, 250, 'Lug and strap', 'carries the current', UP), ('sleeve', 390, 690, 'Copper sleeve', '60 mm', DN),
  ('low', 641, 250, 'Spiral below', '1 turn per 50 mm', UP), ('pipe', 710, 690, 'FRP pipe', '14 / 10 mm, 1 m', DN), ('coil', 913, 250, 'Loading coil', '49 turns on 20 m', UP),
  ('up', 1194, 250, 'Spiral above', '1 turn per 50 mm', UP), ('top_lug', 1290, 690, 'Top lug', 'M5 ring', DN), ('top_nose', 1500, 690, 'Collet chuck', 'grips the whip', DN), ('top_whip', 1675, 250, 'Whip', '3 mm spring steel', UP)])
picture('base-cutaway', 'Inside the mount end', 'A quarter is cut away. Sizes of the adapter are estimates, so measure yours.', 'base_cut', 900, 175, [
  ('adapter', 310, 780, '3/8"-24 thread', 'screws into the mount', DN), ('strap', 443, 200, 'Copper strap', 'soldered to lug and sleeve', UP), ('lug', 560, 780, 'M10 ring lug', 'on the thread side', DN), ('hex', 760, 200, '1/4" hex shank', 'about 27 mm inside', UP),
  ('epoxy', 820, 780, 'Glass tape and epoxy', 'fills the bore', DN), ('sleeve', 1087, 200, 'Copper sleeve', '60 mm, epoxied on', UP), ('pipe', 1468, 780, 'Pipe and lower spiral', 'soldered to the sleeve', DN)])
picture('top-cutaway', 'Inside the whip end', 'A quarter is cut away. The whip slides through the chuck and brass tube into the pipe.', 'top_cut', 900, 175, [
  ('pipe', 190, 780, 'Pipe', '10 mm bore', DN), ('whipin', 400, 200, 'Whip inside the pipe', 'at least 40 mm', UP), ('tube', 470, 780, 'Brass tube', '5 mm outside', DN), ('epoxy', 740, 780, 'Glass tape and epoxy', '30 mm long bush', DN),
  ('joint', 720, 200, 'Upper spiral', 'soldered to the lug', UP), ('grub', 960, 200, 'Grub screw', 'just touching', UP), ('chuck', 1010, 780, 'Chuck body', 'soldered to tube and lug', DN), ('nose', 1250, 200, 'Nose and 3 mm collet', 'tighten to lock the whip', UP), ('whip', 1623, 780, 'Whip', '3 mm spring steel', DN)])
picture('base-exploded', 'Mount end, in order', 'The small screw comes out and is not used.', 'base_exp', 780, 170, [
  ('lug', 348, 230, 'M10 ring lug', 'and strap', UP), ('adapter', 380, 640, 'Drill chuck adapter', '3/8"-24, 1/4" hex', DN), ('epoxy', 760, 640, 'Tape and epoxy bush', '30 mm long', DN), ('sleeve', 1130, 230, 'Copper sleeve', '60 mm', UP), ('pipe', 1518, 640, 'Pipe', '14 / 10 mm', DN)])
picture('top-exploded', 'Whip end, in order', 'Solder the lug, tube and chuck body together before gluing.', 'top_exp', 740, 150, [
  ('pipe', 143, 600, 'Pipe', '14 / 10 mm', DN), ('epoxy', 415, 600, 'Tape and epoxy bush', '30 mm long', DN), ('lug', 640, 210, 'M5 ring lug', 'copper', UP), ('tube', 640, 600, 'Brass tube', '5 mm outside', DN), ('chuck', 870, 210, 'Chuck body', '5 mm bore', UP), ('nose', 1060, 600, 'Nose and collet', '3 mm collet', DN), ('whip', 1636, 210, 'Whip', '3 mm spring steel', UP)])
def step(n, ren, title, notes):
    d = D(1500, 560); at = d.img(ren, 0, 20, 1); d.r(1090, 0, 410, 560, CARD, CARD, 0, 0); d.c(1150, 80, 34, CU, CU); d.t(1150, 91, n, 32, '#fff', 'middle', 700)
    y = 160
    for l in title: d.t(1116, y, l, 30, w=700); y += 38
    y += 12
    for l in notes: d.t(1116, y, l, 21, SUB); y += 31
    return d, at
CB, CT = round(B20['cb']), round(B20['ct'])
for a in [(3, 's_solder', ['Solder the', 'whip end'], ['Chuck body, tube and lug.', 'Nose and collet off.', 'Keep the bore clear.']), (4, 's_top', ['Glue it into', 'the pipe'], ['30 mm of tube inside.', 'Glass tape and epoxy.', 'Lug tail flat along', 'the pipe.']),
  (5, 's_base', ['Fit the', 'mount end'], ['Hex shank in tape and epoxy.', 'Sleeve flush with the pipe.', 'Lug on the thread side.', 'Strap flat on the sleeve.']), (6, 's_upper', ['Upper spiral'], ['Solder to the top lug.', f'{B20["up"]} open turns on 20 m,', 'one every 50 mm.']),
  (7, 's_coil', ['Wind the coil'], [f'{B20["wind"]} turns on 20 m,', 'wire touching.', f'From {CT} down to {CB} mm.']), (8, 's_lower', ['Lower spiral'], [f'{B20["low"]:g} open turns on 20 m.', 'Tack-solder to the sleeve', 'until tuning is done.']),
  (11, 's_finish', ['Cover the', 'whole pipe'], ['Black heat shrink from the', 'collar to the chuck body.', 'Only after tuning.', 'Keep the nose free.'])]: step(*a)[0].save(f'step-{a[0]:02d}')
# step 1: checks
d = D(1500, 560); d.head('1  Check the parts first', 'Do these three checks before you glue or solder anything.')
for i, (a, b, c) in enumerate([('Rod goes through', 'A 3 mm rod must slide right', 'through chuck and collet.'), ('Screw comes out', 'Remove the small screw from', 'the adapter thread.'), ('Thread fits the mount', 'It must turn in smoothly by', 'hand. Never force it.')]):
    x = 60+i*470; d.r(x, 140, 440, 370); d.t(x+30, 395, a, 27, w=700); d.t(x+30, 432, b, 21, SUB); d.t(x+30, 462, c, 21, SUB); m = x+220; y = 250
    if i == 0: d.r(m-70, y-42, 75, 84, '#D8A540', INK, 3, 5); d.p(f'M{m+5} {y-30} H{m+18} V{y-46} H{m+60} L{m+95} {y-18} V{y+18} L{m+60} {y+46} H{m+18} V{y+30} H{m+5}', INK, 3, '#D8A540'); d.p(f'M{m-170} {y} H{m+150}', STEEL, 9); d.arrow(m+140, y-34, m+180, y-34, GRN, 4); d.p(f'M{m-180} {y-52} l10 14 l20 -30', GRN, 6)
    if i > 0:
        z = m+20 if i == 1 else m-10; d.r(z-60, y-34, 90, 68, '#3A4048', INK, 3, 3); [d.p(f'M{z-52+k*11} {y-34} l4 68', '#8C96A0', 2) for k in range(8)]; d.r(z+30, y-52, 24, 104, '#3A4048', INK, 3, 3); d.r(z+54, y-25, 95, 50, '#3A4048', INK, 3, 3)
        if i == 1: d.r(z-150, y-12, 62, 24, '#3A4048', INK, 3, 2); d.p(f'M{z-150} {y-12} L{z-170} {y-30} V{y+30} L{z-150} {y+12}', INK, 3, '#3A4048'); d.arrow(z-100, y-58, z-160, y-58, CU, 4)
        else: d.r(z-150, y-60, 92, 120, '#C9CED3', INK, 3, 3); d.r(z-122, y-34, 64, 68, '#8C96A0', INK, 2, 0); d.p(f'M{z+90} {y-60} a26 26 0 1 1 -22 0', CU, 4); d.p(f'M{z+60} {y-70} l9 11 l-14 6', CU, 4)
d.save('step-01')
# step 2: marks
d = D(1500, 480); d.head('2  Cut and mark the pipe', '20 m example. Measure every mark from the bottom end.'); X = lambda z: 100+z*1.3; Y = 260
d.r(X(0), Y-22, 1300, 44, PIPE, INK, 3, 3); d.r(X(CB), Y-22, (CT-CB)*1.3, 44, '#E5A788', CU, 2, 0)
for z, l in ((0, 'Bottom'), (60, 'Sleeve top'), (CB, 'Coil bottom'), (CT, 'Coil top'), (1000, 'Pipe top')):
    dx = -46 if z == CB else 46 if z == CT else 0; d.p(f'M{X(z)} {Y+22} V{Y+55} L{X(z)+dx} {Y+75}', CU, 3); q = 'middle'; d.t(X(z)+dx+(18 if z == 60 else 0), Y+104, z, 26, CU, q, 700); d.t(X(z)+dx+(18 if z == 60 else 0), Y+132, l, 19, SUB, q)
d.dim(X(0), X(1000), Y-52, 'Pipe, 1000 mm'); d.save('step-02')
# step 9: test set-up
d = D(1500, 760); d.head('9  Tune it where you will use it', 'The mount and its ground change the result, so a bench test is not enough.')
d.p('M120 600 H980', '#8A7F6B', 5); [d.p(f'M{x} 600 l-18 20', '#8A7F6B', 3) for x in range(150, 980, 40)]
d.r(300, 560, 240, 40, '#C9CED3', INK, 3, 4); d.t(420, 588, 'Mount', 21, an='middle', w=600)
d.r(412, 520, 16, 40, '#3A4048', INK, 2, 2); d.r(409, 350, 22, 170, PIPE, INK, 3, 2); d.r(405, 400, 30, 28, '#E5A788', CU, 2, 2); d.r(411, 330, 18, 20, '#D8A540', INK, 2, 3); d.p('M420 330 V160', STEEL, 5)
d.arrow(460, 250, 460, 180, GRN, 4); d.arrow(460, 250, 460, 320, GRN, 4); d.t(480, 257, 'Slide the whip to fine-tune', 22, GRN, w=600); d.t(455, 410, 'Remove coil turns', 22, CU, w=600); d.t(455, 438, 'for big changes', 22, CU, w=600)
for i in range(3): d.p(f'M300 {572+i*8} C240 {580+i*8} 210 {590+i*4} 130 {594+i*3}', GRN, 3)
d.t(130, 650, 'Ground radials or vehicle body', 21, GRN, w=600); d.p('M540 580 C640 580 640 500 730 500', INK, 6); d.t(590, 640, 'Short 50 Ω coax', 21, SUB, 'middle')
d.r(730, 410, 230, 170, NAVY, INK, 3, 14); d.r(750, 430, 160, 110, '#0A1B2E', '#0A1B2E', 1, 6); d.p('M756 450 C800 452 812 460 826 525 C840 460 860 452 904 450', '#FFCF6B', 4); d.t(845, 565, 'NanoVNA', 20, '#fff', 'middle', 600)
d.r(1030, 150, 420, 540)
for i, (a, b) in enumerate((('Calibrate', 'at the antenna end of the coax'), ('Find the dip', 'and write down its frequency'), ('Dip too low?', 'take off coil turns, a few at a time'), ('Dip too high?', 'add turns'), ('Close?', 'slide the whip, then lock the chuck'))):
    d.c(1070, 205+i*98, 19, CU, CU); d.t(1070, 212+i*98, i+1, 20, '#fff', 'middle', 700); d.t(1106, 205+i*98, a, 23, w=700); d.t(1106, 232+i*98, b, 19, SUB)
d.save('step-09')
# coil position on every band
rows = [b for b in BANDS if b['fits']]; d = D(1800, 210+len(rows)*82); d.head('Where the coil goes on each band', 'Same 1 m pipe and 3 mm whip. Coil lengths are to scale and include the 10% extra turns.'); X = lambda z: 270+z*.62
for i, b in enumerate(rows):
    y = 185+i*82; top = 1000+35; d.t(60, y+4, b['name'], 28, w=700); d.t(60, y+30, b['awg']+' AWG', 18, SUB)
    d.r(X(0), y-14, 620, 28, PIPE, '#A9A97C', 2, 2); d.r(X(0), y-17, 37, 34, '#D98A62', CU, 1, 2); d.r(X(b['cb']), y-19, b['len']*.62, 38, CU, CU, 0, 2); d.r(X(1000), y-13, 22, 26, '#D8A540', '#8A6414', 2, 4)
    d.p(f'M{X(top)} {y} H{X(top+b["LwMin"])}', STEEL, 4); d.r(X(top+b['LwMin']), y-8, (b['LwMax']-b['LwMin'])*.62, 16, '#A8C9B6', GRN, 1, 3)
    d.t(X((b['cb']+b['ct'])/2) if b['len'] < 300 else X((b['cb']+b['ct'])/2), y+42, f'{b["wind"]} turns, {b["cb"]:.0f}–{b["ct"]:.0f} mm', 18, CU, 'middle', 600)
d.t(X(top+1130), 150, 'whip tuning range', 18, GRN, w=600); d.save('bands')
# current path
d = D(1800, 560); d.head('How the current gets through', 'Every joint in this chain is metal to metal. Glue only holds the parts in place.')
N = [('Mount', '3/8"-24 female'), ('Adapter collar', 'clamps the lug'), ('M10 lug', 'copper strap'), ('Copper sleeve', 'solder joint'), ('Lower spiral', '18 AWG'), ('Coil', 'same wire'), ('Upper spiral', 'same wire'), ('M5 lug', 'solder joint'), ('Chuck body', 'soldered'), ('Collet', 'clamped'), ('Whip', '3 mm steel')]
for i, (a, b) in enumerate(N):
    q = i if i < 6 else 11-i+0; row = i >= 6; x = 60+(i if not row else 5-(i-6))*290; y = 170+row*190; f = '#F3D9CC' if i in (2, 3, 4, 5, 6, 7) else CARD; d.r(x, y, 230, 110, f, CU if f != CARD else LINE, 3); d.t(x+115, y+50, a, 24, an='middle', w=700); d.t(x+115, y+80, b, 19, SUB, 'middle')
    if i < 5: d.arrow(x+234, y+55, x+286, y+55, CU, 4)
    elif i == 5: d.arrow(x+115, y+114, x+115, y+186, CU, 4)
    elif i < 10: d.arrow(x-4, y+55, x-56, y+55, CU, 4)
d.save('current-path')
# tuning flowchart
d = D(1500, 1010); d.head('Tuning, step by step', 'Set the whip to its starting length first.')
def box(x, y, w, a, b, f=CARD, st=LINE): d.r(x, y, w, 100, f, st, 3); d.t(x+w/2, y+44, a, 24, an='middle', w=700); d.t(x+w/2, y+74, b, 19, SUB, 'middle')
box(500, 150, 500, 'Measure the dip', 'NanoVNA, antenna on its real mount'); box(500, 320, 500, 'Where is the dip?', 'compared with your target', '#FBEBCB', AMB)
box(60, 500, 400, 'Far too low', 'remove 1 to 5 coil turns'); box(550, 500, 400, 'Within the whip range', 'slide the whip to finish', '#DDEEE4', GRN); box(1040, 500, 400, 'Far too high', 'add turns, or lengthen the whip')
box(500, 680, 500, 'Dip on target. SWR below 2?', 'check across the part of the band you use', '#FBEBCB', AMB); box(120, 860, 520, 'No: work on the ground first', 'then try matching at the feed point'); box(860, 860, 520, 'Yes: lock and seal', 'solder, varnish and heat shrink', '#DDEEE4', GRN)
d.arrow(750, 250, 750, 316); d.arrow(500, 370, 260, 496); d.arrow(750, 420, 750, 496); d.arrow(1000, 370, 1240, 496); d.arrow(750, 600, 750, 676); d.arrow(600, 780, 400, 856); d.arrow(900, 780, 1100, 856)
d.p('M60 550 H30 V200 H490', STEEL, 3, e='stroke-dasharray="8 8"'); d.arrow(480, 200, 496, 200, STEEL); d.p('M1440 550 H1470 V200 H1010', STEEL, 3, e='stroke-dasharray="8 8"'); d.arrow(1020, 200, 1004, 200, STEEL); d.t(250, 188, 'measure again', 19, SUB, 'middle'); d.t(1250, 188, 'measure again', 19, SUB, 'middle')
d.save('tuning-flow')
# the car as counterpoise
d = D(1800, 900); d.head('The car is the other half of the antenna', 'The metal body carries the return current, so it replaces radial wires. Parked use only.')
G = 740; d.p(f'M60 {G} H1190', '#8A7F6B', 5); [d.p(f'M{x} {G} l-18 20', '#8A7F6B', 3) for x in range(90, 1190, 44)]
d.p('M170 650 C165 590 180 560 250 545 L400 525 C470 455 530 430 640 430 H800 C880 430 930 470 985 530 L1070 545 C1100 552 1105 600 1100 650 Z', INK, 4, '#C9D3DC')
d.p('M445 525 C500 475 540 458 625 458 V525 Z', INK, 3, '#EAF1F5'); d.p('M650 458 H795 C850 460 890 490 925 525 H650 Z', INK, 3, '#EAF1F5'); d.p('M637 530 V640', '#8A97A4', 2.5)
for x in (330, 930): d.c(x, 665, 62, '#2A3038', INK, 3); d.c(x, 665, 30, '#B9C2CA', INK, 2)
for x in (470, 560, 650, 740, 830): d.p(f'M{x} 658 V{G-6}', GRN, 3, e='stroke-dasharray="6 8"')
d.r(1022, 524, 34, 14, '#3A4048', INK, 2, 2); d.r(1032, 500, 12, 26, '#3A4048', INK, 2, 2); d.r(1029, 330, 18, 172, PIPE, INK, 2.5, 2); d.r(1025, 378, 26, 24, '#E5A788', CU, 2, 2); d.r(1030, 316, 16, 16, '#D8A540', INK, 2, 3); d.p('M1038 316 V150', STEEL, 4)
d.arrow(1068, 470, 1068, 230, CU, 5); d.t(1086, 300, 'Current up', 22, CU, w=700); d.t(1086, 328, 'the antenna', 22, CU, w=700)
d.arrow(985, 508, 880, 418, GRN, 5); d.arrow(780, 408, 560, 408, GRN, 5); d.arrow(500, 424, 400, 492, GRN, 5); d.t(670, 385, 'Matching current in the body', 23, GRN, 'middle', 700)
d.t(650, 802, 'The body couples to the earth through the air gap', 22, GRN, 'middle', 600)
d.r(1240, 150, 500, 640); d.t(1270, 196, 'The bond that makes it work', 25, w=700)
d.r(1290, 560, 400, 26, '#C9D3DC', INK, 3, 2); d.t(1300, 616, 'Car body, bare metal at the bolt', 20, SUB); d.r(1300, 400, 150, 18, '#8C96A0', INK, 3, 2); d.r(1300, 400, 18, 160, '#8C96A0', INK, 3, 2)
d.r(1358, 378, 60, 22, '#F2EFE6', INK, 2.5, 3); d.r(1358, 418, 60, 22, '#F2EFE6', INK, 2.5, 3); d.r(1372, 300, 32, 78, '#3A4048', INK, 3, 2); d.r(1362, 288, 52, 14, '#3A4048', INK, 3, 2); d.p('M1388 288 V235', '#A9A97C', 20)
d.p('M1440 409 C1540 409 1590 460 1590 552', CU, 13); d.p('M1440 409 C1540 409 1590 460 1590 552', '#F0C3AC', 3, e='stroke-dasharray="4 8"'); d.c(1590, 556, 13, '#8C96A0', INK, 3); d.c(1444, 409, 10, '#8C96A0', INK, 3)
d.t(1430, 320, 'Antenna thread', 20, w=600); d.t(1430, 345, 'insulated from the bracket', 18, SUB); d.t(1604, 440, 'Short, wide', 20, CU, w=700); d.t(1604, 465, 'copper braid', 20, CU, w=700); d.t(1335, 492, 'Bracket', 20, w=600)
d.t(1270, 680, 'Meter check', 21, w=700); d.t(1270, 712, 'Bracket to body: under 1 ohm', 20, SUB); d.t(1270, 742, 'Centre thread to body: open circuit', 20, SUB); d.save('car-mount')
# heat shrink: how to fit it
d = D(1800, 720); d.head('Cover the whole pipe', 'Do this last, after tuning. The black cover keeps water out and gives the stick its finished look.')
def stick(x, y, tubex=None, tubew=0, shrunk=0):          # simple side view, mount on the left
    d.r(x-26, y-9, 26, 18, '#3A4048', INK, 2, 2); d.r(x-6, y-17, 6, 34, CU, INK, 1.5, 1)
    d.r(x, y-13, 390, 26, PIPE, INK, 2.5, 2); d.r(x, y-17, 62, 34, '#D98A5E', INK, 2, 2); d.r(x+230, y-18, 50, 36, '#C4673A', INK, 2, 2)
    for q in (92, 132, 172, 212, 300, 340): d.p(f'M{x+q} {y+13} L{x+q+13} {y-13}', CU, 2.5)
    d.r(x+390, y-17, 5, 34, CU, INK, 1.5, 1); d.r(x+395, y-14, 30, 28, '#D8A540', INK, 2, 2); d.p(f'M{x+428} {y-17} h20 l14 9 v16 l-14 9 h-20 Z', INK, 2, '#D8A540')
for i, (h, l) in enumerate([('Check it is flat', ['Lug tail folded back along the pipe.', 'Strap flat on the sleeve.', 'No sharp solder points.']), ('Slide it on', ['Whip out. Slide the tube on from the', 'whip end, right down to the collar.', 'Cut it about 10% longer than the pipe.']), ('Shrink from the middle', ['Low heat, always moving. Work from', 'the middle to each end.', 'Trim both ends. Leave the nose free.'])]):
    x = 60+i*570; d.r(x, 150, 540, 510); d.c(x+42, 200, 24, CU, CU); d.t(x+42, 209, i+1, 26, '#fff', 'middle', 700); d.t(x+80, 210, h, 28, w=700)
    X, Y = x+50, 390; stick(X, Y)
    if i == 0:
        d.p(f'M{X+392} {Y-20} H{X+352}', CU, 6); d.p(f'M{X-3} {Y-19} H{X+34}', CU, 6); d.arrow(X+372, Y-85, X+372, Y-32, GRN, 4); d.arrow(X+16, Y-85, X+16, Y-32, GRN, 4); d.t(X+372, Y-98, 'tail flat', 20, GRN, 'middle', 700); d.t(X+16, Y-98, 'strap flat', 20, GRN, 'middle', 700)
    if i == 1:
        d.r(X+110, Y-28, 340, 56, '#23272D', INK, 2, 4, 'fill-opacity=".82"'); d.arrow(X+400, Y-62, X+200, Y-62, GRN, 5); d.t(X+300, Y-80, 'slide on', 20, GRN, 'middle', 700)
    if i == 2:
        d.p(f'M{X+2} {Y-20} H{X+64} L{X+70} {Y-16} H{X+222} L{X+230} {Y-22} H{X+280} L{X+288} {Y-16} H{X+380} L{X+386} {Y-20} H{X+400} V{Y+20} H{X+386} L{X+380} {Y+16} H{X+288} L{X+280} {Y+22} H{X+230} L{X+222} {Y+16} H{X+70} L{X+64} {Y+20} H{X+2} Z', INK, 2, '#23272D')
        d.arrow(X+190, Y-52, X+20, Y-52, GRN, 5); d.arrow(X+210, Y-52, X+380, Y-52, GRN, 5); d.t(X+200, Y-70, 'heat outwards', 20, GRN, 'middle', 700)
    for k, q in enumerate(l): d.t(x+34, 520+k*34, q, 22, SUB)
d.save('heat-shrink')
picture('finished', 'The finished stick', 'Black heat shrink covers the whole pipe, from the mount collar to the chuck.', 'finished', 800, 170, [
  ('adapter', 131, 640, 'Mount thread', 'left bare', DN), ('shrink_lo', 330, 240, 'Starts at the collar', 'covers sleeve and strap', UP), ('shrink', 640, 640, 'Heat shrink', '19 mm, black, 2:1', DN), ('bulge', 913, 240, 'Coil underneath', 'shows as a wider part', UP),
  ('shrink_hi', 1210, 240, 'Ends on the chuck body', 'covers the top lug', UP), ('top_nose', 1500, 640, 'Nose left free', 'so you can still tune', DN), ('top_whip', 1675, 240, 'Whip', '3 mm spring steel', UP)])
# banner
d = D(1800, 830, NAVY); [d.p(f'M{x} 0 V830', '#1D3E63', 1) for x in range(0, 1800, 60)]; [d.p(f'M0 {y} H1800', '#1D3E63', 1) for y in range(0, 830, 60)]
d.t(90, 145, 'ChuckStick', 104, '#fff', w=700); d.t(94, 200, 'A homebrew HF whip for 10 to 80 m, built around a drill chuck adapter', 32, '#BFD3E6')
d.img('whole', 0, 125, 1); d.img('finished', 0, 330, 1); d.t(1640, 420, 'Inside', 28, '#BFD3E6', 'middle', 600); d.t(1640, 625, 'Finished', 28, '#BFD3E6', 'middle', 600); d.t(1710, 778, 'Not to scale: the real pipe is 1 m long', 28, '#FFCF6B', 'end', 600); d.save('banner')
