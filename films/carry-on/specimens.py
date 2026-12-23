"""Everything in more.py laid out on one table, to look at closely.   ./blend.sh specimens.py  -> out/look_specimens.png"""
import sys, numpy as np, xray, things as t, more as m
from things import at
S = xray.start(1920, 1080, 5); xray.camera((0, 0, 3.4), wide=1.06); L = [m.camera, m.player, m.headphones, m.watch, m.glasses, m.lighter, m.book, m.fern, m.toothbrush, m.toothpaste, m.pills, m.razor, m.belt, m.dryer, m.plug, m.hairbrush, m.compact, m.cup, m.jumper and (lambda: None), m.hat, m.elephant, m.duck, m.opera, m.cards, m.sock, m.socks, m.mittens, lambda: m.brick("A"), m.tag, lambda: m.chain([(-.04, .02), (0, -.02), (.04, .01)]), t.umbrella and (lambda: None), m.board and (lambda: m.board(.06, .04))]
for i, f in enumerate(L):
    with at(-.46 + .132 * (i % 8), .215 - .143 * (i // 8), .03, who="hers" if i in (13, 15, 16, 17, 18, 19, 22, 23) else "ours" if i in (21, 26, 27) else "his"): f()
xray.shoot("out/look_specimens.exr")
