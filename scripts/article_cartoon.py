"""Draw the article's opening cartoon: a fly playing blackjack.

Usage: python3 scripts/article_cartoon.py docs/figures/cartoon-fly-blackjack.png
Needs the system's librsvg Python bindings (python3-gi, gir1.2-rsvg-2.0).
"""
import math
import sys

import gi

gi.require_version("Rsvg", "2.0")
from gi.repository import Rsvg  # noqa: E402

INK = "#1b1420"
FONT = "'Comic Neue','Comic Sans MS','Chalkboard SE','Ubuntu','DejaVu Sans',sans-serif"
out = []
add = out.append


def limb(d, w=20):
    """A leg: thick ink stroke with a lighter stroke on top."""
    add(f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{w + 12}"/>')
    add(f'<path d="{d}" fill="none" stroke="#5a5670" stroke-width="{w}"/>')


def card(x, y, rot, rank="", suit="", red=False, back=False):
    c = "#d6223a" if red else INK
    add(f'<g transform="translate({x} {y}) scale(1 .86) rotate({rot})">')
    add(f'<rect x="-52" y="-68" width="120" height="152" rx="13" fill="{INK}" opacity=".3" stroke="none"/>')
    add('<rect x="-60" y="-76" width="120" height="152" rx="13" fill="#fffdf5"/>')
    if back:
        add('<rect x="-47" y="-63" width="94" height="126" rx="7" fill="#d6223a" stroke-width="4"/>')
        for i in range(3):
            for j in range(4):
                px, py = -28 + 28 * i, -44 + 29 * j
                add(f'<path d="M{px} {py - 11}l9 11l-9 11l-9-11z" fill="#ffd34d" stroke="none"/>')
    else:
        add(f'<text x="{-22 if len(rank) > 1 else -34}" y="-30" font-size="50" fill="{c}" stroke="none">{rank}</text>')
        add(f'<text x="8" y="48" font-size="88" fill="{c}" stroke="none" font-family="DejaVu Sans">{suit}</text>')
    add('</g>')


def chips(x, y, n, color):
    for i in range(n):
        yy = y - i * 17
        add(f'<path d="M{x - 48} {yy}v15a48 19 0 0 0 96 0v-15z" fill="{color}" stroke-width="5"/>')
        for dx in (-27, 0, 27):
            h = 19 * math.sqrt(1 - (dx / 48) ** 2)
            add(f'<path d="M{dx + x} {yy + h}v14" stroke="#fff" stroke-width="12" stroke-linecap="butt"/>')
        add(f'<ellipse cx="{x}" cy="{yy}" rx="48" ry="19" fill="{color}" stroke-width="5"/>')
    top = y - (n - 1) * 17
    add(f'<ellipse cx="{x}" cy="{top}" rx="28" ry="10" fill="#fff" stroke-width="3"/>')


add(f'''<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="900" viewBox="0 0 1600 900"
 font-family="{FONT}" font-weight="bold" text-anchor="middle">
<defs>
<clipPath id="panel"><rect x="16" y="16" width="1568" height="868" rx="14"/></clipPath>
<clipPath id="eyeL"><ellipse cx="682" cy="292" rx="112" ry="134" transform="rotate(12 682 292)"/></clipPath>
<clipPath id="eyeR"><ellipse cx="918" cy="292" rx="112" ry="134" transform="rotate(-12 918 292)"/></clipPath>
<pattern id="hex" width="28" height="48" patternUnits="userSpaceOnUse">
<path d="M14 0v8M14 8L0 16v16l14 8l14-8V16zM14 40v8" fill="none" stroke="#8d0f2a" stroke-width="3"/></pattern>
</defs>
<rect width="1600" height="900" fill="#fff"/>
<g stroke="{INK}" stroke-width="8" stroke-linejoin="round" stroke-linecap="round">
<g clip-path="url(#panel)">
<rect width="1600" height="900" fill="#ffc83d" stroke="none"/>''')
# sunburst and halftone background
for k in range(0, 36, 2):
    a, b = math.radians(k * 10), math.radians(k * 10 + 10)
    add(f'<path d="M800 400L{800 + 1300 * math.cos(a):.0f} {400 + 1300 * math.sin(a):.0f}'
        f'L{800 + 1300 * math.cos(b):.0f} {400 + 1300 * math.sin(b):.0f}z" fill="#ffd970" stroke="none"/>')
for r in range(28):
    for c in range(70):
        x, y = c * 24 + (r % 2) * 12, r * 22
        d = math.hypot(x - 800, y - 380)
        s = min(9, (d - 430) / 65)
        if s > 1:
            add(f'<circle cx="{x}" cy="{y}" r="{s:.1f}" fill="#f28a1e" stroke="none"/>')
# wings
for sx in (1, -1):
    add(f'''<g transform="translate(800 0) scale({sx} 1)">
<path d="M60 470C180 300 400 250 520 330C600 390 540 500 400 520C260 540 130 530 60 500z" fill="#dff4ff" fill-opacity=".9"/>
<path d="M80 485C220 400 380 350 500 370M200 420C300 440 400 450 520 430M170 440C250 490 320 500 400 500M340 368L370 447" fill="none" stroke="#6fa9c9" stroke-width="5"/>
<path d="M575 300q28 30 22 68M612 280q38 45 28 100" fill="none" stroke-width="6"/></g>''')
# body
add('''<ellipse cx="800" cy="560" rx="150" ry="150" fill="#6d6886"/>
<path d="M735 450q-20 80-10 180M800 440v190M865 450q20 80 10 180" fill="none" stroke="#4a4560" stroke-width="12"/>''')
# table
add('''<ellipse cx="800" cy="1000" rx="1010" ry="420" fill="#8a4b22"/>
<ellipse cx="800" cy="1016" rx="960" ry="398" fill="#14804a"/>
<ellipse cx="800" cy="1026" rx="900" ry="366" fill="none" stroke="#f7e08a" stroke-width="5"/>
<path id="arc" d="M330 850Q800 690 1270 850" fill="none" stroke="none"/>''')
# legs
limb("M690 520Q560 500 520 590Q500 640 545 672")
limb("M910 520Q1040 500 1075 585Q1090 640 1050 668")
limb("M690 580Q600 570 590 640", 17)
limb("M910 580Q1000 570 1010 640", 17)
for x, y in ((545, 672), (1050, 668), (590, 645), (1010, 645)):
    add(f'<path d="M{x} {y}l-17 13M{x} {y}l0 18M{x} {y}l17 13" fill="none" stroke-width="9"/>')
# bow tie
add('''<path d="M800 494L722 456V536zM800 494L878 456V536z" fill="#d6223a"/>
<circle cx="800" cy="495" r="17" fill="#d6223a"/>''')
# head
add('''<path d="M700 330Q690 460 800 474Q910 460 900 330Q880 190 800 190Q720 190 700 330z" fill="#8a84a6"/>''')
for s, cx in (("L", 682), ("R", 918)):
    rot = 12 if s == "L" else -12
    e = f'cx="{cx}" cy="292" rx="112" ry="134" transform="rotate({rot} {cx} 292)"'
    add(f'''<ellipse {e} fill="#e5304a"/>
<rect x="{cx - 130}" y="150" width="260" height="290" fill="url(#hex)" stroke="none" clip-path="url(#eye{s})"/>
<ellipse {e} fill="none"/>
<ellipse cx="{cx - 42}" cy="222" rx="30" ry="19" fill="#fff" opacity=".85" stroke="none" transform="rotate(-35 {cx - 42} 222)"/>''')
    px = cx + (22 if s == "L" else -22)
    add(f'''<circle cx="{px}" cy="318" r="50" fill="#fff" stroke-width="6"/>
<circle cx="{px + 4}" cy="338" r="24" fill="{INK}" stroke="none"/>
<circle cx="{px + 12}" cy="329" r="8" fill="#fff" stroke="none"/>''')
# antennae, brows, mouth
add('''<path d="M784 200Q780 130 728 104M816 200Q820 130 872 104" fill="none" stroke-width="10"/>
<circle cx="726" cy="102" r="13" fill="#8a84a6"/><circle cx="874" cy="102" r="13" fill="#8a84a6"/>
<path d="M655 238L742 262M945 224Q900 212 862 244" fill="none" stroke-width="15"/>
<path d="M746 408Q800 452 858 398" fill="none" stroke-width="9"/>
<path d="M786 427L790 456Q804 470 818 454L820 424" fill="#ff8fa0" stroke-width="6"/>''')
# sweat
for x, y in ((548, 200), (520, 262)):
    add(f'<path d="M{x} {y}q-22 32 0 40q22-8 0-40z" fill="#7fd3ff" stroke-width="5"/>')
# cards and chips
card(742, 690, -9, "5", "♥", True)
card(860, 690, 8, "6", "♠")
card(735, 838, -3, "10", "♦", True)
card(872, 838, 4, back=True)
chips(330, 770, 5, "#2b6fd6")
chips(440, 800, 3, "#d6223a")
chips(1185, 765, 2, "#7b3fc4")
chips(1290, 790, 4, "#e08a12")
# speech bubble
add(f'''<path d="M1255 60C1440 52 1545 100 1540 168C1535 240 1420 274 1270 270C1210 268 1170 262 1130 248L1034 304L1072 216C1020 190 1010 150 1040 118C1080 78 1160 62 1255 60z" fill="#fff"/>
<g stroke="none" fill="{INK}"><text x="1285" y="152" font-size="66">Bzzz...</text>
<text x="1285" y="226" font-size="66" fill="#d6223a">HIT ME!</text></g>
</g>
<rect x="16" y="16" width="1568" height="868" rx="14" fill="none" stroke-width="12"/>
</g></svg>''')
pixbuf = Rsvg.Handle.new_from_data("\n".join(out).encode()).get_pixbuf()
pixbuf.savev(sys.argv[1], "png", [], [])
