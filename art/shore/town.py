# The whole hill town of Goli, from the start house to the square by the sea. Run inside Blender:
#   blender -b --factory-startup -P town.py -- preview|bake
import bpy, sys, os, json, math, random
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from kit import *
import kit, way
from way import W, ground, SUN, KICK, WORK, HOME, kick
from lay import *
M = W.mark; A = lambda n: M[n][0]; B = lambda n: M[n][1]; half = W.half
OUT = dict(crowd=[], bales=[], pads=[], wires=[])
def person(s, d, z=.0, turn=0., kind='stand', look=None):
    """turn: 0 faces the road."""
    p = at(s, d, z); h = W.h(s) + (math.pi / 2 if d < 0 else -math.pi / 2) + turn; OUT['crowd'].append([round(v, 3) for v in (*p, h)] + [kind, round(s, 1), round(d, 2)])
def bal(s, side, c, **k): bale(s, side, c, **k); OUT['bales'].append([round(s, 1), side])
YEL, REDC = col(236, 178, 30), col(186, 40, 38)


# ==== floors
def floors():
    G = lambda s: half(s) + .3
    cross = lambda f: (lambda s: [(-G(s), f(s, -1)), (-half(s) * .5, f(s, -.5) + .012), (0, f(s, 0) + .02), (half(s) * .5, f(s, .5) + .012), (G(s), f(s, 1))])
    flat = cross(lambda s, d: 0.)
    # start house: rubber floor with the print
    strip('asphalt', -4, B('house'), lambda s: [(-2.5, 0.), (0, .02), (2.5, 0.)], .5, (.075, .075, .09), 1.3, piece=5)
    decal(3.62, 0, 3.5, 1.8, PIC['floor'], .035); paint(5.05, 5.17, -1.75, 1.75, z=.034)
    # planks: big boards with seams, black and white edges
    a, b = A('plank1'), B('plank2'); strip('ply', a, b, flat, .8, (1., 1., 1.), 2.6, wear=.35)
    s = a + .02; k = 0
    while s < b:
        strip('dark', s, s + .014, lambda q: [(-G(q), .024), (G(q), .024)], .014, piece=1); n = 2; k += 1
        for j in range(n): d = lerp(-1.2, 1.2, (j + .5 * (k % 2)) / 1.5); strip('dark', s, min(b, s + 2.4), lambda q, d=d: [(d - .006, .024), (d + .006, .024)], 1.2, piece=3)
        s += 2.4
    u0, v0, u1, v1 = PIC['check']
    for sd in (1, -1): strip('signs', a, b, lambda q: [(half(q) - .24, .03), (half(q) + .02, .03)], .5, uv=lambda q, v: (lerp(u0, u1, .5 + .5 * math.sin(0) if 0 else (q * .98) % 1.0), lerp(v0, v0 + (v1 - v0) * .5, v)) if 0 else (0, 0), mir=sd, piece=6) if 0 else None
    for sd in (1, -1):
        q = a
        while q < b - .2: # one metre of checks at a time keeps the picture whole
            strip('signs', q, min(b, q + 1), lambda t: [(half(t) - .25, .03), (half(t) + .02, .03)], .5, uv=lambda t, v, q=q: (lerp(u0, u1, clamp(t - q)), lerp(v0, (v0 + v1) / 2, v)), mir=sd, piece=2); q += 1
    # concrete, asphalt
    for n0, n1 in (('orange1', 'orange2'), ('lane1', 'open2')): strip('slab', A(n0), B(n1), flat, 1., (.98, .97, .95) if n0 == 'orange1' else (.86, .85, .84), 3., wear=.8)
    strip('asphalt', A('fair1'), B('bend3'), flat, 1., (1.12, 1.10, 1.11), wear=.7); strip('asphalt', A('pads1'), W.L + 12, flat, 1., (1.12, 1.11, 1.10), wear=.7)
    strip('curb', B('plank2') - .05, B('plank2') + .35, flat, .4, STONE, piece=2)
    strip('paver', A('lane1') + 2, B('open1'), lambda s: [(-half(s) - .1, .03), (-half(s) + .5, .034)], 1., (1.45, 1.05, .85))
    for q in (62., 118., 141., 172., 206., 236., 470., 520., 545., 610.): decal(q, rng.uniform(-1.1, 1.1), .72, .72, PIC['hole'], .036)
    for q, d in ((108, -1.0), (150, 1.9), (182, 2.2), (247, -1.6), (455, 2.0), (503, -2.2)): decal(q, d, .8, .42, PIC['grate'], .036)
    # pavers with stone bands, cobbles along the edges
    for a, b, cob in ((A('ivy1'), B('ivy3'), .22), (A('brick1'), B('deep3'), .24), (A('steps1'), B('steps4'), .62)):
        inner = lambda s, c=cob: half(s) - c * (1 if c < .5 else .75 + .5 * noise(s * .3, 4)); strip('paver', a, b, lambda s: [(-inner(s), .015), (-inner(s) * .5, .025), (0, .03), (inner(s) * .5, .025), (inner(s), .015)], .75, (1.22, 1.08, 1.0), tile=1.15, wear=.8)
        for sd in (1, -1): strip('cobble', a, b, lambda s: [(inner(s) - .02, .012), (G(s), .03)], .75, (.92, .9, .88), mir=sd, wear=.8)
        s = a + 1.2
        while s < b - .5: strip('curb', s, s + .27, lambda q: [(-G(q), .03), (0, .058), (G(q), .03)], .27, tuple(v * rng.uniform(.85, 1.05) for v in STONE), piece=1, wear=.8); strip('curb', s + .27, s + .275, lambda q: [(-G(q), .03), (0, .058), (G(q), .03)], .1, STONE, piece=1) if 0 else None; s += 1.55 if cob < .5 else 1.42
    # smooth lane beside the first steps
    # white lines
    for s in list(range(int(A('stone1')), int(A('last')) + 10, 6)) + list(range(int(W.finish) + 9, int(W.L), 6)): paint(s, s + 2.6, -.06, .07)
    for sd in (1, -1): paint(A('last') + 6, W.finish - 5, lambda s, q=sd: q * (half(s) - 1.05) - .055, lambda s, q=sd: q * (half(s) - 1.05) + .055)
    f = W.finish
    for i in range(7): paint(f + 5.5, f + 8.6, -3.2 + i * .98, -2.7 + i * .98)
    for sd in (0, 1):
        for i in range(24):
            if (i + sd) % 2 == 0: paint(f - .55 + sd * .5, f - .05 + sd * .5, -4 + i / 3, -4 + (i + 1) / 3, z=.03)
            else: strip('dark', f - .55 + sd * .5, f - .05 + sd * .5, lambda s, i=i: [(-4 + i / 3, .03), (-4 + (i + 1) / 3, .03)], .5, piece=1)
    paint(f - 5.2, f - 4.9, -3.6, 3.6)
    def ring(s, d, w, l, t): # a tall painted nought
        n = 20; pts = [(math.sin(TAU * i / n), math.cos(TAU * i / n)) for i in range(n + 1)]
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]): q = [(d + x0 * w, s + y0 * l), (d + x1 * w, s + y1 * l), (d + x1 * (w - t), s + y1 * (l - t * 2)), (d + x0 * (w - t), s + y0 * (l - t * 2))]; Pen(SEC(s)).poly('asphalt', [at(b, a_, .034) for a_, b in q], tint=(2., 2., 1.95), wear=.9, join=True) if 1 else None
    def em(s, d): [paint(s - .55, s + .55, d + x - .05, d + x + .05, z=.034) for x in (-.34, 0, .34)]; paint(s + .5, s + .66, d - .3, d + .3, z=.034)
    ring(f - 2.7, 2.0, .42, 1.15, .11); em(f - 3.2, 1.05); paint(f - 3.85, f - 1.55, -1.02, -.9, z=.034); ring(f - 2.7, -1.75, .42, 1.15, .11); em(f - 3.2, -2.7); paint(f - 3.85, f - 1.55, 2.68, 2.80, z=.034)


# ==== start house and the planks
def begin():
    s0, s1 = -4., B('house'); q = 2.3
    for sd in (1, -1):
        a, b, z0, z1, blk = .1, 1.75, 1.02, 2.5, (.12, .12, .14); fold = lambda s, z: .035 * math.sin(s * 4.1 + z * .5) + .016 * math.sin(s * 10.3 + z * 1.7 + 1)
        for c, e, l, h in ((s0, a, 0, 3.25), (a, b, 0, z0), (a, b, z1, 3.25), (b, s1, 0, 3.25)): strip('cloth', c, e, lambda s: [(q + fold(s, lerp(l, h, i / 5)), lerp(l, h, i / 5)) for i in range(6)], .14, blk, 1.4, mir=sd, piece=12)
        for c, e, l, h in ((a - .05, a + .05, z0, z1), (b - .05, b + .05, z0, z1), (a - .05, b + .05, z0 - .05, z0 + .05), (a - .05, b + .05, z1 - .05, z1 + .05), ((a + b) / 2 - .02, (a + b) / 2 + .02, z0, z1)):
            g = pen((c + e) / 2, sd * q); g.box('trim', -.05, -(e - c) / 2, l, .05, (e - c) / 2, h, tint=(1.5, 1.5, 1.46))
        g = pen(4.0, sd * (q - .06)); g.box('trim', -.012, -2., .93, .012, 2., .97, tint=(1.35, 1.2, .95))
        for i in (-1.45, .85 + 1.0, 3.95): a = i; u0, v0, u1, v1 = PIC['side']; strip('signs', a, a + 2.1, lambda s: [(q - .018 + fold(s, 1.15), 1.15), (q - .018 + fold(s, 1.67), 1.67), (q - .018 + fold(s, 2.2), 2.2)], .14, uv=lambda s, v, a=a: (lerp(u0, u1, clamp((s - a) / 2.1)), lerp(v0, v1, v)), mir=sd, piece=3)
        p = pen(s1 - .15, sd * 2.03); r = PIC['tow0' if sd > 0 else 'tow1']; x0, x1 = -.34, .34; p.box('asphalt', x0, -.09, -.1, x1, .09, 3.3, tint=(.7, .7, .8)); pic(p, 'signs', ((x0, -.1, .02), (x1, -.1, .02), (x1, -.1, 2.95), (x0, -.1, 2.95)), r)
        for x, y in ((q + .05, s1 + .1), (q + .05, s1 - 3), (q + .05, s0)): pen(y, sd * x).tube('metal', [(0, 0, -1.5), (0, 0, 3.4)], .035, 8, tint=col(150, 152, 156))
        g = pen(s1 - 1.0, sd * 1.72); g.box('door', -.05, -.05, 0, .05, .05, .98, tint=(1.4, 1.2, 1.)); g.box('metal', -.07, -.07, .98, .07, .07, 1.08, tint=(.5, .5, .5)); g.tube('metal', [(0, -.1, .02), (0, -.42, .02)], .02, 5, tint=(.6, .6, .6))
    strip('cloth', s0, s1 + .1, lambda s: [(-2.4, 3.25), (0, 3.55), (2.4, 3.25)], 1., (.10, .10, .115), flip=True, piece=12); strip('asphalt', s0, s1 + .25, lambda s: [(-2.45, 3.3), (0, 3.62), (2.45, 3.3)], 1., (.5, .5, .55), piece=12)
    bag = pen(5.05, -1.72, 0, .5); bag.lathe('cloth', [(.02, 0), (.2, .02), (.27, .12), (.25, .26), (.15, .36), (.02, .39)], 12, tint=(.07, .07, .075)); bag.tube('dark', [(-.2, 0, .3), (-.12, 0, .47), (.12, 0, .47), (.2, 0, .3)], .014, 5)
    g = pen(s1 - .95, -1.72); g.box('dark', -.11, -.13, .74, .13, .13, 1.0); g.box('metal', -.12, -.02, 1.0, .02, .02, 1.12, tint=(.2, .2, .2)); g.box('trim', -.3, -.3, 0, .3, .3, .02, tint=(.5, .5, .52))
    p = pen(s0, 0); Pen(p.s, p.m @ Matrix.Rotation(math.pi, 4, 'Z')).wall('asphalt', -2.4, 0, 2.4, 3.6, tint=(.14, .14, .16))
    p = pen(s1 + .05, 0); p.box('asphalt', -2.4, -.1, 2.98, 2.4, .1, 3.35, tint=(.2, .22, .3)); u = PIC['start']; pic(p, 'signs', ((-.6, -.12, 3.0), (.6, -.12, 3.0), (.6, -.12, 3.32), (-.6, -.12, 3.32)), u)
    strip('curb', s1 - .05, s1 + .3, lambda s: [(-1.9, .036), (1.9, .036)], .35, col(120, 122, 126), piece=1); decal(s1 - .6, 1.4, .55, .22, (.77, .06, .86, .12), .03) if 0 else None
    # the planks run between a parapet with a white grille and a tall orange wall
    a, b = A('plank1') - .3, B('plank2'); wall(1, a, b + 1.5, 1.0, 'stain', ORANGE, out=-2.8, tile=3., wear=.75); grille(1, a, b + 1.5, 1.1, 1.05)
    wall(-1, a, b, lambda s: 3.5 + 1.1 * math.cos((s - a) / (b - a) * 1.7) ** 2, 'stain', ORANGE, thick=.4, tile=3.2, wear=.85, step=.8, out=2.4); pads(-1, 11, b - 3, ('chev', 'bars', 'chev', 'chev'))
    a, b = B('plank2'), B('orange2'); wall(1, a + 1.5, b, lambda s: 3.3, 'stain', ORANGE, thick=.4, tile=3.2, wear=.85, out=2.4); wall(-1, a, b, 1.0, 'stain', ORANGE, out=-2.8, tile=3., wear=.75); grille(-1, a, b, 1.1, 1.05)
    bal(b - 1.0, -1, YEL); bal(36.4, -1, YEL); strip('curb', a, b, lambda s: [(half(s) - .16, .035), (half(s) + .05, .05)], 1., STONE); strip('curb', a, b, lambda s: [(half(s) - .16, .035), (half(s) + .05, .05)], 1., STONE, mir=-1)
    pn = pen(43.5, half(43.5) - .02, 0, math.pi / 2); 
    for s in (41.5,): c = at(s, half(s) - .04, 1.5); h = W.h(s)


def grille(side, a, b, z, h, d=.17):
    T = (1.75, 1.75, 1.72); e = lambda s: half(s) + d; n = round((b - a) / 2); L = (b - a) / n
    for i in range(n + 1): s = a + i * L; pen(s, side * e(s)).box('metal', -.025, -.025, z - .1, .025, .025, z + h, tint=T)
    for zz, r in ((z + .02, .02), (z + h - .02, .03)): strip('metal', a, b, lambda s: [(e(s) - r, zz - r), (e(s) - r, zz + r), (e(s) + r, zz + r), (e(s) + r, zz - r)], 1., T, mir=side)
    for i in range(1, 8): zz = z + h * i / 8; strip('wire', a, b, lambda s: [(e(s) - .004, zz - .004), (e(s) - .004, zz + .004)], 1., T, mir=side); strip('wire', a, b, lambda s: [(e(s) + .004, zz - .004), (e(s) + .004, zz + .004)], 1., T, mir=side, flip=True)
    for i in range(int((b - a) / .13)): s = a + i * .13; pen(s, side * e(s)).box('wire', -.004, -.004, z, .004, .004, z + h, skip='tu', tint=T)


def pipes(side, a, b, zs=(.62, .78, 1.5), r=.035, d=-.09, tint=(.72, .7, .66)):
    for i, z in enumerate(zs):
        n = max(2, round((b - a) / 1.0)); Pen(SEC((a + b) / 2)).tube('metal', [at(lerp(a, b, k / n), side * (half(lerp(a, b, k / n)) + d), z + .02 * math.sin(k * 1.7 + i)) for k in range(n + 1)], r * (1.5 if z > 1.2 else 1), 6, tint=tint)
        for k in range(0, n, 3): pen(lerp(a, b, k / n), side * (half(lerp(a, b, k / n)) + d / 2)).box('metal', -.07, -.02, z - .06, .07, .02, z + .06, tint=(.4, .4, .4))


# ==== stone alleys
def alleys():
    a, b = A('ivy1'), B('ivy3'); wall(1, a, b, lambda s: 3.0 + .3 * math.sin(s * .13), 'slate', SLATE, cap='slate', ctint=SLATEL, rough=.10, out=2.4); wall(-1, a, b, lambda s: 2.3 + .25 * math.sin(s * .17 + 1), 'slate', SLATE, cap='slate', ctint=SLATEL, rough=.10, out=2.0)
    ivy(-1, a, b, .5, lambda s: 2.6, 3.6, gap=.40); ivy(1, a, b, 1.4, 3.3, 1.7, gap=.55); hedge(-1, a, b, .1, 1.5, 2.2, lambda s: 3.3 + .4 * math.sin(s * .3)) if 0 else hedge(-1, a, b, lambda s: half(s) + .1, lambda s: half(s) + 1.5, 2.2, 3.4); hedge(1, a + 8, b, lambda s: half(s) + .15, lambda s: half(s) + 1.4, 2.9, 3.7, 4.5)
    pipes(-1, 66, 96, (.34, .46), .028); bal(80.5, 1, REDC); bal(96.5, -1, YEL); bal(63.5, 1, YEL)
    for s, d, h, w in ((58, 6, 9, 3.6), (66, 5.2, 8.5, 3.6), (75, 5.6, 9.5, 4), (86, 5.4, 8.5, 3.8), (94, 5.8, 9, 4), (61, -5.2, 8, 3.4), (71, -5.8, 9.4, 3.8), (82, -5.4, 8.4, 3.6), (91, -5.2, 9, 3.6), (51, 6.5, 9, 4), (46, 7, 8.5, 3.6)): tree(*at(s, d, 1.8 if s > 55 else 2.), h, w, 70, sec=SEC(s))
    a, b = A('lane1'), B('lane2'); wall(1, a, b, lambda s: 2.3, 'slate', SLATE, cap='slate', ctint=SLATEL, rough=.09, out=2.0); wall(-1, a, b, lambda s: 3.1 - .8 * soft(120, 133, s), 'slate', SLATEL, cap='curb', rough=.06, out=2.2); hedge(1, a, b, lambda s: half(s) - .12, lambda s: half(s) + 1.5, 2.1, 3.3, 6); ivy(1, a, b, .7, 2.4, 2.4, gap=.46); pipes(-1, a + 2, b, (.5, .66, 1.45)); bal(117.5, 1, REDC); bal(132.0, 1, YEL)
    strip('trim', a, b, lambda s: [(half(s) - .16, .02), (half(s) - .13, .13), (half(s) + .05, .14)], 1., STONE, mir=-1)
    for s, d, h, w in ((101, 5.6, 9, 4), (110, 6, 9.6, 4.2), (121, 5.6, 8.8, 4), (129, 6.4, 9, 3.8), (106, -6, 9, 3.6), (118, -6.4, 9.4, 4), (128, -6, 8.4, 3.4)): tree(*at(s, d, 2.0), h, w, 70, sec=SEC(s))


# ==== the open lane with the sea, the fair street and its bend
def fair():
    a, b = A('open1'), B('open2'); fronts(1, a + .5, b, .95, (5, 7), (1, 2), 8, gnd=lambda L: 'G' * max(1, round(L / 3)) if rng.random() < .75 else 'DR', H0=3.2, plinth=GREY, zoff=.1)
    strip('curb', a, b + 2, lambda s: [(half(s) - .02, -.05), (half(s), .13), (half(s) + 1.2, .14)], 1., STONE)
    lowwall(-1, a - 1, b + 2)
    for s in (137.5, 143.4, 145.0, 152.2, 153.0, 158.6, 164.0): person(s, half(s) + rng.uniform(.35, .75), .14)
    for s, d, h, w in ((139, -5.4, 7, 2.8), (147, -6.5, 6, 2.5), (156, -5.6, 7.5, 3), (164, -7, 7, 2.8)): tree(*at(s, d, -1.2), h, w, 62, sec=SEC(s))
    tree(*at(170, -9, 0), 11, 5, 80, 'pine', SEC(170)); tree(*at(196, -12.5, 0), 12, 5.4, 80, 'pine', SEC(196)); tree(*at(232, -9.5, 0), 11, 5, 80, 'pine', SEC(232))
    hedge(-1, a, b + 1, lambda s: half(s) + 1.0, lambda s: half(s) + 2.4, -1.6, .75, 4, pink=.05)
    # fair: a stone wall with people on it, a crowd on the other side
    a, b = A('fair1'), B('fair2'); wall(1, a, b, lambda s: 2.75, 'rubble', SLATEL, thick=.6, cap='curb', d=lambda s: half(s) + .5, rough=.07, out=2.5); strip('curb', a - 2, B('bend3'), lambda s: [(half(s) - .02, .02), (half(s) + .02, .12), (half(s) + .6, .13)], 1., STONE)
    strip('curb', a - 2, B('bend3') - 2, lambda s: [(half(s) - .02, .0), (half(s) + .02, .12), (half(s) + 4.6, .16), (half(s) + 4.65, -2.5)], 1., STONE, mir=-1)
    fronts(1, a + 4, b + 9, 5.5, (6, 9), (2, 3), 9, zoff=2.6, st=lambda: style(rng.choice([OCHRE, YELLOW, OCHRE, CREAM]), 'stain'), plinth=None)
    banner(1, a - 6, b + 2); banner(-1, a - 9, a + 10); barrier(-1, a + 10, b + 2, lambda s: half(s) - .12); barrier(1, a - 2, a + 16, lambda s: half(s) + .12)
    s = a + 7
    while s < b + 1: person(s, half(s) + .62, 2.78, kind='sit'); s += rng.uniform(.55, 1.0)
    crowd_row(-1, a + 9, b + 3, (.35, 1.05, 1.75, 2.5), .62)
    for s in (171., 177.5): person(s, half(s) + .3, .13)
    rail_line(-1, a - 2, B('bend3'), 4.45); flagpole(181, -half(181) - 3.4, 6.5); flagpole(203, -half(203) - 3.6, 6.5); pergola(171.5, -half(172) - 2.6)
    # the small ramp in the middle of the street
    for s0, l, h, w in KICK:
        up = lambda s, s0=s0, l=l, h=h: .03 + h * kick(clamp((s - s0) / l)); strip('ply', s0, s0 + l, lambda s: [(-w, up(s)), (0, up(s)), (w, up(s))], .45, (1., 1., 1.), 2.6, wear=.4, piece=30, sec=SEC(s0))
        for sd in (1, -1): strip('ply', s0, s0 + l, lambda s: [(w, up(s)), (w, 0.)], .45, (.72, .70, .66), 2.6, mir=sd, piece=30, sec=SEC(s0)); strip('asphalt', s0 + .1, s0 + l, lambda s: [(w - .20, up(s) + .008), (w - .02, up(s) + .008)], .45, (1.9, .22, .16), mir=sd, piece=30, sec=SEC(s0))
        strip('asphalt', s0 + l - .24, s0 + l - .02, lambda s: [(-w + .02, up(s) + .010), (w - .02, up(s) + .010)], .11, (2., 1.5, .12), piece=30, sec=SEC(s0)); e = s0 + l; Pen(SEC(s0)).poly('ply', [at(e, -w, 0), at(e, w, 0), at(e, w, h + .03), at(e, -w, h + .03)][::-1], tint=(.6, .58, .55)); OUT['kick'] = 1
    # the bend
    a, b = A('bend1'), B('bend3'); wall(1, a + 5, b - 3, lambda s: 3.6 - .6 * soft(240, 258, s), 'slate', SLATE, d=lambda s: half(s) + .45, rough=.09, cap='slate', ctint=SLATEL, out=2.6)
    banner(1, a - 1, b - 2); banner(-1, a - .5, b - 3); hedge(1, a + 6, b - 4, lambda s: half(s) + .8, lambda s: half(s) + 2.2, 3.2, 4.4, 4)
    for s in range(int(a) + 8, int(b) - 5, 4): p = pen(s, half(s) + .38, 0, math.pi / 2); pic(Pen(p.s, frame(s, half(s) + .36, 0, -math.pi / 2)), 'signs', ((-.45, 0, 1.7), (.45, 0, 1.7), (.45, 0, 2.25), (-.45, 0, 2.25)), (.02, .54, .10, .60)) if 0 else arrow(s)
    crowd_row(-1, a + 2, a + 20, (.4, 1.15, 1.9), .85); [person(s, half(s) + .2, .13) for s in (219, 220.4, 222.0, 247, 249)]
    for s, d, h, w in ((222, 8, 9.5, 4.2), (231, 6.4, 9, 4), (241, 6.4, 9, 4), (250, -8, 9, 3.8), (243, -9, 8, 3.6)): tree(*at(s, d, 2.4 if d > 0 else -.6), h, w, 66, sec=SEC(s))
    pillars(-1, 238, 254); 


def arrow(s):
    m = frame(s, half(s) + .36, 0, math.pi / 2); p = Pen(SEC(s), m); p.box('dark', -.42, -.02, 1.55, .42, .03, 2.25); w = (1.8, 1.8, 1.75)
    for y in (-.03,): p.poly('metal', ((-.22, y, 1.62), (-.02, y, 1.62), (.22, y, 1.9), (.02, y, 1.9)), tint=w); p.poly('metal', ((.02, y, 1.9), (.22, y, 1.9), (-.02, y, 2.18), (-.22, y, 2.18)), tint=w)


def lowwall(side, a, b):
    wall(side, a, b, .78, 'slate', SLATE, thick=.34, cap='curb', rough=.05, out=-2.4); pipes(side, a, b, (1.05,), .03, .15, (.62, .6, .56)); T = col(46, 52, 50)
    s = a + 1.5
    while s < b: # ochre pillars with an iron fence between them
        p = pen(s, side * (half(s) + .62)); p.box('stain', -.24, -.24, -1.5, .24, .24, 1.75, tint=OCHRE); p.box('trim', -.31, -.31, 1.75, .31, .31, 1.88, tint=STONE)
        if s + 5.5 < b:
            for z in (.95, 1.62): strip('metal', s + .24, s + 5.26, lambda q: [(half(q) + .60, z), (half(q) + .60, z + .035), (half(q) + .64, z + .035), (half(q) + .64, z)], 1., T, mir=side)
            for i in range(1, 38): q = s + .24 + i * .132; pen(q, side * (half(q) + .62)).box('metal', -.008, -.008, .75, .008, .008, 1.72, skip='tu', tint=T)
        s += 5.5


def pillars(side, a, b):
    s = a
    while s < b: p = pen(s, side * (half(s) + .75)); p.box('stain', -.28, -.28, -1.5, .28, .28, 2.0, tint=CREAM); p.box('trim', -.36, -.36, 2.0, .36, .36, 2.16, tint=STONE); s += 5
    T = col(40, 44, 44)
    for z in (.5, 1.9): strip('metal', a, s - 5, lambda q: [(half(q) + .73, z), (half(q) + .73, z + .04), (half(q) + .77, z + .04), (half(q) + .77, z)], 1., T, mir=side)
    for i in range(int((s - 5 - a) / .14)): q = a + i * .14; pen(q, side * (half(q) + .75)).box('metal', -.009, -.009, .2, .009, .009, 2.05, skip='tu', tint=T)


def rail_line(side, a, b, d):
    T = col(120, 120, 116)
    for z in (.55, 1.05): strip('metal', a, b, lambda q: [(half(q) + d, z), (half(q) + d, z + .05), (half(q) + d + .05, z + .05), (half(q) + d + .05, z)], 1.5, T, mir=side)
    s = a
    while s < b: pen(s, side * (half(s) + d + .02)).box('metal', -.03, -.03, 0, .03, .03, 1.1, tint=T); s += 2


def flagpole(s, d, h): p = pen(s, d); p.tube('metal', [(0, 0, 0), (0, 0, h)], .035, 6, tint=(1.4, 1.4, 1.4)); r = PIC['bunt']; p.sheet('signs', 10, 5, lambda u, v: (.05 + 1.5 * u, .13 * math.sin(u * 6) * u, h - 1.15 + 1.1 * v - .1 * u), uv=lambda u, v: (lerp(r[0], r[2], u), lerp(r[1], r[3], v)), back=True)
def pergola(s, d):
    p = pen(s, d)
    for x in (-1.6, 1.6):
        for y in (-3, 0, 3): p.box('stain', x - .17, y - .17, 0, x + .17, y + .17, 2.7, tint=OCHRE)
        p.box('door', x - .1, -3.6, 2.7, x + .1, 3.6, 2.9)
    for i in range(12): p.box('door', -2.3, -3.5 + i * .62, 2.9, 2.3, -3.42 + i * .62, 3.02)
    for _ in range(90): c = p.m @ Vector((rng.uniform(-2.2, 2.2), rng.uniform(-3.5, 3.5), rng.uniform(2.95, 3.35))); a = rng.random() * 3; card(p.s, c, (math.cos(a), math.sin(a), .2), (rng.uniform(-.8, .8), rng.uniform(-.8, .8), .6), .9, .8, 9, (0, 0, 1), greens())


def crowd_row(side, a, b, rows, gap):
    for i, r in enumerate(rows):
        s = a + rng.random() * gap
        while s < b: person(s, side * (half(s) + r + rng.uniform(-.12, .12)), .15, rng.uniform(-.45, .45)); s += gap * rng.uniform(.8, 1.5) * (1 + .12 * i)


# ==== brick alley, deep alley
def brick():
    a, b = A('brick1'), B('brick3'); st = lambda: style(rng.choice([CREAM, OCHRE, CREAM]), 'peel', closed=.6)
    fronts(1, a - 6, a + 13, .12, (6, 8), (2, 3), 8, st=st, gnd=lambda L: 'D' + 'w' * max(1, round(L / 3.4) - 1)); wall(1, a + 13, a + 25, 2.5, 'slate', SLATE, cap='slate', ctint=SLATEL, rough=.09, out=2.); hedge(1, a + 13, a + 25, lambda s: half(s) + .05, lambda s: half(s) + 1.4, 2.4, 3.3)
    fronts(1, a + 25, b, .1, (6, 8), (2, 3), 8, st=lambda: style(BRICKY, 'stain', closed=.7), gnd=lambda L: 'w' * max(1, round(L / 3.2)))
    wall(-1, a - 4, b, lambda s: 2.5 + .3 * math.sin(s * .2), 'slate', SLATE, cap='slate', ctint=SLATEL, rough=.1, out=2.); hedge(-1, a - 4, b, lambda s: half(s) + .0, lambda s: half(s) + 1.5, 2.3, 3.5, 6); ivy(-1, a - 4, b, .8, 2.7, 2.6, gap=.44); pads(-1, a + 3, a + 23, ('chev', 'chev', 'chev', 'bars'), foot=.42)
    for s, d, h, w in ((262, -5.6, 9, 3.8), (271, -5.4, 8.6, 3.6), (281, -5.8, 9.2, 4), (291, -5.6, 8.8, 3.6), (276, 5.4, 8.8, 3.6)): tree(*at(s, d, 1.9), h, w, 66, sec=SEC(s))
    a, b = A('deep1'), B('deep3'); wall(1, a, b, lambda s: 3.3 - .7 * soft(a + 40, b, s), 'slate', SLATE, cap='slate', ctint=SLATEL, rough=.10, out=2.7); wall(-1, a, a + 41, lambda s: 3.8, 'slate', (.92, .97, 1.06), cap='curb', rough=.07, out=3.2); pipes(-1, a + 1, a + 40, (.55, .7, 1.55), .04)
    ivy(1, a, b, 1.2, 3.6, 2.3, gap=.47); hedge(1, a + 12, b - 2, lambda s: half(s) - .15, lambda s: half(s) + 1.4, 3.0, 4.1, 6); bal(a + 23, -1, YEL); bal(a + 11, 1, YEL)
    fronts(-1, a + 41, b - .5, .05, (15, 16), (2, 2), 8, st=lambda: style(CREAM, 'peel', closed=.9), gnd='.wDw.'); 
    for s, d, h, w in ((302, 5.8, 9.4, 4), (312, 6, 9, 3.8), (323, 5.6, 9.6, 4.2), (334, 6, 9, 3.8), (345, 6.4, 8.8, 3.6), (306, -6.6, 9.6, 4), (320, -6.8, 9, 4), (331, -7, 9, 3.8)): tree(*at(s, d, 2.6), h, w, 66, sec=SEC(s))


# ==== the jump over the street
def jump():
    r0, lip, tch, foot = W.r0, W.lip, W.touch, W.foot; g0, st, ter = W.g0, W.street, W.terrace; o = at(r0, 0); h = W.h(lip); m = frame(lip, 0); m.translation = Vector((m.translation.x, m.translation.y, 0)); p = Pen(SEC(lip), m, .5); R = lip - r0
    # upper square
    p.sheet('slab', 12, 7, lambda u, v: (lerp(-14, 14, u), lerp(-R - 1, 1.0, v), g0 - .02 + (.0 if abs(lerp(-14, 14, u)) > 2 else -.0)), tint=(1.1, 1.08, 1.04), uv=lambda u, v: (u * 28 / 3, v * 10 / 3))
    G = lambda s: half(s) - .05
    strip('asphalt', r0 - .4, lip, lambda s: [(-G(s), .012), (0, .02), (G(s), .012)], .5, (.92, .92, .96), piece=10); strip('asphalt', tch, foot + .5, lambda s: [(-G(s), .012), (0, .02), (G(s), .012)], .6, (.96, .96, 1.), piece=16)
    for a, b in ((r0, lip), (tch, foot)):
        for sd in (1, -1): paint(a, b, lambda s, q=sd: q * (G(s) - .07) - .04, lambda s, q=sd: q * (G(s) - .07) + .04, z=.03)
        s = a + .8
        while s < b - .4: strip('dark', s, s + .07, lambda q: [(-G(q) + .2, .035), (G(q) - .2, .035)], .07, piece=1); s += 1.1
    low = lambda s: (g0 if s < lip + 1 else ter) - W.z(s) - .1
    for a, b in ((r0, lip), (tch, foot)):
        for sd in (1, -1): strip('door', a, b, lambda s: [(G(s), min(-.01, low(s))), (G(s), .02)], .6, (.55, .55, .55), mir=-sd if 0 else sd, flip=True, piece=20)
    q = Pen(p.s, frame(tch, 0), .5); q.box('door', -G(tch), -.02, ter - W.z(tch), G(tch), .02, .0, tint=(.5, .5, .5)); [q.tube('metal', [(x, -.05, ter - W.z(tch)), (x, -.05, -.05)], .04, 6, tint=(.7, .7, .7)) for x in (-1.6, -.5, .5, 1.6)]
    # walls of the upper square, rails, banners towards the street, helpers
    for sd in (1, -1): 
        p.box('rubble', sd * 14 - (.4 if sd > 0 else 0), -R - 4, g0, sd * 14 + (0 if sd > 0 else .4), 1, g0 + 1.1, skip='u'); a, b = sorted((sd * 2.3, sd * 13.8)); p.box('metal', a, .55, g0 + 1.0, b, .6, g0 + 1.05, tint=(.8, .8, .8)); p.box('metal', a, .55, g0 + .5, b, .6, g0 + .54, tint=(.8, .8, .8)); [p.box('metal', a + i * 1.42, .54, g0, a + i * 1.42 + .05, .6, g0 + 1.05, tint=(.8, .8, .8)) for i in range(9)]
        for i in range(4): x0 = a + .15 + i * 2.8; pic(p, 'signs', ((x0, .5, g0 + .06), (x0 + 2.7, .5, g0 + .06), (x0 + 2.7, .5, g0 + 1.0), (x0, .5, g0 + 1.0)), BAN[rng.choice(WHITEB)])
    for x, y in ((-3.4, -4), (-3.1, -.6), (3.3, -1.2), (3.6, -5), (4.6, -.4), (-5, -.5), (5.6, -.5), (-6.4, -.6)): v = p.m @ Vector((x, y, g0)); OUT['crowd'].append([round(q2, 3) for q2 in (v.x, v.y, v.z, h + (math.pi / 2 if x > 0 else -math.pi / 2) * (1 if y < -.8 else .4))] + ['marshal' if len(OUT['crowd']) % 3 == 0 else 'stand', round(lip - 2, 1), round(-x, 1)])
    # near wall under the lip, street, far wall with arches
    p.box('rubble', -46, .7, st - 1, 46, 1.1, g0 + .02, skip='bu')
    for i in range(23): x = -46 + i * 4; p.poly('asphalt', ((x, 1.1, st), (x + 4, 1.1, st), (x + 4, 10, st), (x, 10, st)), tint=(1.25, 1.24, 1.22), wear=.6); [p.poly('curb', ((x, a, st + .12), (x + 4, a, st + .12), (x + 4, b, st + .12), (x, b, st + .12)), tint=STONE) for a, b in ((1.1, 2.4), (8.6, 10))]
    [p.box('trim', -46, y - .06, st, 46, y + .06, st + .14, tint=STONE) for y in (2.45, 8.55)]; [p.poly('asphalt', ((-2.6 + i * 1.0, 2.7, st + .01), (-2.1 + i * 1.0, 2.7, st + .01), (-2.1 + i * 1.0, 8.3, st + .01), (-2.6 + i * 1.0, 8.3, st + .01)), tint=(2, 2, 1.95)) for i in range(6)]
    F = Pen(p.s, p.m @ Matrix.Translation((0, 9.5, 0)), .6); x = -44.
    while x < 44:
        w = 4.4
        if abs(x + w / 2) < 17 or True:
            H = ter + .9; c = x + w / 2; ar = [(c + 1.1 * math.cos(math.pi * i / 8), st + 1.9 + 1.0 * math.sin(math.pi * i / 8)) for i in range(9)]; L = 'rubble'; k = dict(tint=(1.1, 1.0, .88), join=True)
            F.wall(L, x, st, c - 1.1, H, **k); F.wall(L, c + 1.1, st, x + w, H, **k)
            for (ax, az), (bx, bz) in zip(ar, ar[1:]): F.poly(L, ((bx, 0, bz), (ax, 0, az), (ax, 0, H), (bx, 0, H)), **k); F.poly(L, ((ax, 0, az), (bx, 0, bz), (bx, .5, bz), (ax, .5, az)), tint=(.8, .75, .7))
            F.wall('garage' if int(x) % 3 else 'dark', c - 1.1, st, c + 1.1, st + 2.95, y=.5, tint=(.7, .7, .7)); [F.poly(L, ((X, 0, st), (X, .5, st), (X, .5, st + 1.9), (X, 0, st + 1.9)) if X < c else ((X, 0, st), (X, 0, st + 1.9), (X, .5, st + 1.9), (X, .5, st))) for X in (c - 1.1, c + 1.1)]
        x += w
    F.box('trim', -46, -.08, ter + .82, 46, .42, ter + .95, tint=STONE); F.box('rubble', -46, .0, ter + .0, 46, .36, ter + .84, skip='f', tint=(1.1, 1., .88))
    for i in range(12): x0 = -9.2 + i * 1.6; pic(F, 'signs', ((x0, -.05, ter + .02), (x0 + 1.5, -.05, ter + .02), (x0 + 1.5, -.05, ter + .78), (x0, -.05, ter + .78)), BAN[rng.choice(WHITEB)]) if i % 3 != 1 else None
    for sd in (0, 1):
        for i in range(150 if sd else 130):
            x = rng.triangular(-24, 24, rng.choice([-7, 7])); y = rng.uniform(1.3, 2.5) if not sd else rng.uniform(8.0, 9.2); v = p.m @ Vector((x, y, st + .12)); OUT['crowd'].append([round(q2, 3) for q2 in (v.x, v.y, v.z, h + (0 if not sd else math.pi) + rng.uniform(-.5, .5))] + ['stand', round(lip + 4, 1), round(-x, 1)])
    # the lower square: brick floor, the cafe, planters, washing lines
    Q = Pen(p.s, p.m @ Matrix.Translation((0, 9.8, 0)), .5); Q.sheet('paver', 17, 9, lambda u, v: (lerp(-17, 17, u), lerp(0, 17, v), ter - .02), tint=(1.5, 1.12, .95), uv=lambda u, v: (u * 20, v * 10))
    cafe = Pen(p.s, p.m @ Matrix.Translation((4.6, 20.0, ter)), .5); house(cafe, 12, 9, 4, style(OCHRE, 'stain', sign=0, closed=.15, flower=.5), 'SSDw', balcony=1, left=True, right=True, lod=0); awning(cafe, .3, 5.6, 2.95, 1.9)
    a2 = Pen(p.s, p.m @ Matrix.Translation((4.6, 20.0, ter)) @ Matrix.Rotation(math.pi / 2, 4, 'Z') @ Matrix.Translation((0, 0, 0)))
    lf = Pen(p.s, p.m @ Matrix.Translation((-16.5, 17.5, ter)), .5); house(lf, 9.6, 9, 4, style(PINK, 'stain', closed=.3, flower=.4), 'DwR', balcony=1); lf2 = Pen(p.s, p.m @ Matrix.Translation((-26.5, 14.5, ter - 1)), .5); house(lf2, 9.4, 9, 5, style(YELLOW, 'stain'), 'wDw'); rt = Pen(p.s, p.m @ Matrix.Translation((17.2, 17, ter - 1)), .5); house(rt, 10, 9, 4, style(SALMON, 'stain'), 'wDw')
    for x, y in ((6.2, 5.6), (8.0, 6.8), (10.0, 5.4), (11.6, 7.2), (8.8, 4.2)): table(Q.at(x, y, ter)); 
    for x, y in ((7.2, 5.9), (11.0, 5.9)): umbrella(Q.at(x, y, ter))
    for x, y in ((-5, 1.2), (-8, 1.2), (-11, 1.2), (4.2, 1.2), (7, 1.2), (10, 1.2), (13, 1.2), (-6.4, 6)): planter(Q.at(x, y, ter), .3)
    for k, (z, y) in enumerate(((ter + 7.2, 20.8), (ter + 9.2, 22.4))): laundry(p, (-7.2, y, z), (4.8, y + .4, z + .2), 10)
    for x, y in ((3.2, 9), (3.0, 11.5), (-3.2, 10.5), (-3.4, 8), (6, 9.2), (9, 9.6), (-5.5, 9), (12, 8.6), (13.5, 9.4)): v = Q.m @ Vector((x, y - 6, ter)); OUT['crowd'].append([round(q2, 3) for q2 in (v.x, v.y, v.z, h + (math.pi / 2 if x > 0 else -math.pi / 2) + rng.uniform(-.5, .5) + (.5 if x > 0 else -.5))] + ['stand', round(tch + 3, 1), round(-x, 1)])
    # tall houses closing both ends of the street and along it
    for sd in (1, -1):
        for i in range(4): x = sd * (18 + i * 9.5); H = Pen(p.s, p.m @ Matrix.Translation((x if sd > 0 else x - 9.2, 9.6 + 8 * (i == 0), (ter if i == 0 else st) - .0)), .5); house(H, 9.2, 10, rng.choice([4, 5]), style(), None, lod=0 if i < 2 else 1, sink=1) if i else None
        e = Pen(p.s, p.m @ Matrix.Translation((sd * 47, 5 + 9 * sd, st)) @ Matrix.Rotation(-math.pi / 2 * sd, 4, 'Z'), .5); house(e, 18, 9, 5, style(OCHRE if sd > 0 else BRICKY, 'stain'), 'DwSwDw')
    for x, y, hh in ((-12.2, 8, 9), (15.4, 3, 8)): v = Q.m @ Vector((x, y, ter)); tree(v.x, v.y, v.z, hh, 3.4, 66, sec=p.s)
    v = p.m @ Vector((9.5, -6, g0)); tree(v.x, v.y, v.z, 11, 5, 80, 'pine', p.s); v = p.m @ Vector((-10.5, -5, g0)); tree(v.x, v.y, v.z, 9, 3.8, 66, 'broad', p.s)
    wall(1, B('deep3') - .5, r0 + 1.5, 1.6, 'slate', SLATE, d=lambda s: half(s) + .1, cap='curb', out=0) if 0 else None


def table(p):
    p.lathe('metal', [(.02, .0), (.22, .01), (.03, .06), (.025, .7), (.36, .72), (.36, .745), (0, .75)], 12, tint=(1.5, 1.5, 1.45))
    for i in range(3):
        a = i * 2.1 + rng.random(); q = p.at(math.cos(a) * .72, math.sin(a) * .72, 0, a + math.pi / 2); T = rng.choice([(1.4, .4, .3), (.4, .45, .5), (.9, .7, .45)]); q.box('metal', -.2, -.2, .43, .2, .2, .46, tint=T); q.box('metal', -.2, .17, .46, .2, .2, .86, tint=T); [q.tube('metal', [(x, y, 0), (x, y, .43)], .012, 4, tint=T) for x in (-.18, .18) for y in (-.18, .18)]
def umbrella(p, tint=(1.9, 1.86, 1.75)): p.tube('metal', [(0, 0, 0), (0, 0, 2.7)], .025, 6, tint=(1.2, 1.2, 1.2)); p.lathe('cloth', [(1.5, 2.12), (1.48, 2.3), (.75, 2.55), (.02, 2.72)], 8, tint=tint); p.lathe('cloth', [(.02, 2.7), (.75, 2.53), (1.48, 2.28)], 8, tint=tuple(v * .8 for v in tint))
def pot(p, h=1.7, r=.26, ball=.55, pink=0.):
    p.lathe('metal', [(r * .66, 0), (r, .42), (r * 1.12, .44), (r * 1.12, .52), (r * .9, .52), (r * .88, .46), (0, .46)], 12, tint=col(188, 108, 74)); o = p.m.translation; b = kit.P.buf(p.s, 'bark'); p.tube('bark', [(0, 0, .4), (.02, .02, h - ball * .6)], .035, 5)
    for i in range(34): y = 1 - 2 * (i + .5) / 34; q = math.sqrt(1 - y * y); a = i * 2.4; n = Vector((math.cos(a) * q, math.sin(a) * q, y)); c = o + Vector((0, 0, h)) + n * ball * .72; r2 = Vector((-n.y, n.x, .1)); r2 = r2.normalized() if r2.length > .1 else Vector((1, 0, 0)); u = n.cross(r2).normalized(); card(p.s, c, (r2 + n * .3).normalized(), (u + n * .4).normalized(), ball * 1.05, ball * .95, 9 if rng.random() > pink else 10, n, greens(.8, 1.2) if rng.random() >= pink else (2., .3, .9), (.7, 1.1))
def planter(p, pink=.4):
    p.box('trim', -.7, -.28, 0, .7, .28, .5, tint=STONE); o = p.m
    for _ in range(26): c = o @ Vector((rng.uniform(-.65, .65), rng.uniform(-.3, .3), rng.uniform(.5, .95))); a = rng.random() * 3.1; pk = rng.random() < pink; card(p.s, c, (math.cos(a), math.sin(a), 0), (rng.uniform(-.3, .3), rng.uniform(-.3, .3), 1), .6, .5, 9, (0, 0, 1), (2., .3, .8) if pk else greens(), (.7, 1.1))
def laundry(p, a, b, n, sag=.35):
    a, b = Vector(a), Vector(b); f = lambda t: a.lerp(b, t) - Vector((0, 0, sag * 4 * t * (1 - t))); p.tube('cable', [f(i / 12) for i in range(13)], .006, 3, tint=(1.4, 1.4, 1.3)); t = .1; L = (b - a).length
    while t < .88: w = rng.uniform(.5, 1.25); h = rng.uniform(.6, 1.2); T = rng.choice([(1.9, 1.9, 1.86), (1.85, 1.85, 1.9), (.5, .8, 1.5), (1.7, .6, .5), (1.8, 1.7, 1.3), (1.9, 1.9, 1.9)]); q = f(t); d = (b - a).normalized(); k = rng.random() * 9; p.sheet('cloth', 6, 5, lambda u, v: f(t) + d * (u * w) + Vector((-d.y, d.x, 0)) * (.07 * math.sin(u * 9 + k) * (1 - v)) + Vector((0, 0, -h * (1 - v))), tint=T, back=True, uv=lambda u, v: (u * w * 1.6, v * h * 1.6)); t += (w + rng.uniform(.08, .4)) / L


# ==== steps between ochre houses, padded corner, orange house over the sea
def lower():
    a, b = A('steps1'), B('steps4'); och = lambda: style(rng.choice([OCHRE, AMBER, OCHRE, YELLOW]), 'stain', closed=.4)
    fronts(-1, a + .5, b + 1, .06, (5, 7), (3, 4), 9, st=och, gnd=lambda L: ''.join(rng.choice('Dww') for _ in range(max(1, round(L / 3)))), plinth=GREY)
    wall(1, a, b, .95, 'slate', (.62, .6, .58), cap='curb', thick=.38, out=-3.2); pipes(1, a, b, (1.02, .5), .05, .1, (.5, .48, .45)); planter_line(1, a + 1, a + 14)
    fronts(1, a + 13, b + 2, 9., (7, 9), (3, 4), 9, zoff=-3.0, plinth=None); hedge(1, a + 26, a + 38, lambda s: half(s) + .4, lambda s: half(s) + 1.8, -1.5, 1.35, 4, pink=.35)
    [laundry(Pen(SEC(s)), at(s, half(s) + 9.2, 5.5), at(s + .5, -half(s) - .1, 6.3), 9, .8) for s in (396, 409, 427, 440)]
    a, b = A('pads1'), B('pads3'); fronts(1, a, A('pads2') + 2, .5, (6, 7), (2, 3), 9, st=och, gnd=lambda L: 'Dw'); wall(-1, a - 1, B('pads2') + 1, lambda s: 1.25 + .0 * s, 'plaster', PALE, cap='trim', thick=.3, wear=.9, out=1.0 if 0 else -.4); pads(-1, a + 1, B('pads2') - 1, ('chev', 'chev', 'bars'), foot=.4); bal(a + 9.5, -1, REDC)
    hedge(-1, A('pads2') - 4, B('pads2') + 1, lambda s: half(s) + .7, lambda s: half(s) + 2.6, .9, 2.0, 5.5, pink=.12); hedge(-1, B('pads2') + 1, b + 3, lambda s: half(s) + .7, lambda s: half(s) + 2.4, 2.0, 3.1, 5.5, pink=.06); hedge(-1, b + 4, B('stone2') - 1, lambda s: half(s) + 1.2, lambda s: half(s) + 3., .5, 1.9, 5., pink=.1)
    fronts(-1, a + 1, A('pads2') + 5, 6.0, (6, 8), (3, 4), 9, plinth=None)
    fronts(1, A('pads2') + 2, B('pads2') + 2, .55, (4, 5), (2, 3), 9, st=och, gnd=lambda L: 'Dw'); 
    wall(-1, B('pads2') + 1, b + 3, 2.25, 'plaster', col(196, 178, 140), cap='trim', wear=1., out=2.); pipes(-1, B('pads2') + 1, b + 3, (.95, 1.12), .045, -.1, (1.0, .94, .84)); pads(1, A('pads3') + 1, b - 2, ('chev', 'bars', 'chev'), foot=.42); wall(1, A('pads3') + .5, b - 1, 1.12, 'plaster', PALE, d=lambda s: half(s) + .02, cap='trim', out=0)
    fronts(1, A('pads3'), b - 1, 3.5, (6, 8), (2, 3), 9, st=och, plinth=None); [person(s, half(s) + 1.2, .1, kind='marshal' if i == 0 else 'stand') for i, s in enumerate((478.5, 480.5, 482.))]; person(476.8, -half(476) - .9, 2.2) if 0 else None
    a, b = A('stone1'), B('stone2'); fronts(1, a - 1, b + 1, .6, (7, 8), (2, 3), 9, st=lambda: style(AMBER if rng.random() < .6 else BRICKY, 'stain', closed=.5), gnd=lambda L: 'w' * 2 + 'D'); strip('trim', a - 1, b + 2, lambda s: [(half(s) - .02, 0), (half(s), .13), (half(s) + .65, .14)], 1., STONE)
    baluster(-1, a + 2, b + 2); banner(-1, a + 4, b - 4, d=lambda s: half(s) + .0, z=.02, h=.85, feet=False); tree(*at(503, -8.5, -4), 9, 4, 66, sec=SEC(503)); tree(*at(517, -9.5, -4), 11, 4.6, 80, 'pine', SEC(517))


def planter_line(side, a, b):
    s = a
    while s < b: planter(pen(s, side * (half(s) + .75), .55, math.pi / 2), .6); s += 2.1


def baluster(side, a, b):
    e = lambda s: half(s) + .08; strip('trim', a, b, lambda s: [(e(s), 0), (e(s), .2), (e(s) + .32, .2), (e(s) + .32, -2.6)], 1., PALE, mir=side); strip('trim', a, b, lambda s: [(e(s) - .03, .82), (e(s) - .03, .98), (e(s) + .35, .98), (e(s) + .35, .82), (e(s) - .03, .82)], 1., PALE, mir=side); n = int((b - a) / .27)
    for i in range(n): s = a + (i + .5) * .27; q = pen(s, side * (e(s) + .16), .2); q.lathe('metal', [(.07, 0), (.07, .05), (.035, .1), (.075, .26), (.04, .46), (.055, .55), (.07, .57), (.07, .62)], 7, tint=PALE) if i % 9 else q.box('trim', -.16, -.16, -.2, .16, .16, .62, tint=PALE)


# ==== the last street
def last():
    a, b, f = A('last'), W.L, W.finish; gnd = lambda L: ''.join(rng.choice('SSDR') for _ in range(max(1, round(L / 3.2)))); walk = 1.7
    for sd in (1, -1):
        fronts(sd, a + (2 if sd > 0 else 2), b + 14, walk + .3, (8, 11), (3, 4), 10, gnd=gnd, H0=3.6, H=3.1, plinth=None, balcony=.6, st=lambda: style(rng.choice([OCHRE, OCHRE, SALMON, CREAM, AMBER, YELLOW, PINK]), rng.choice(['stain', 'stain', 'plaster']), flower=.3))
        strip('curb', a + 1, b + 13, lambda s: [(half(s) - .02, -.02), (half(s), .14), (half(s) + walk + .5, .16)], 1.5, STONE, mir=sd)
        banner(sd, a + 5, f + 26, z=.0); barrier(sd, a + 14, f + 24, lambda s: half(s) - .06, .0); crowd_row(sd, a + 9, f + 24, (.35, 1.0), .72 if sd > 0 else .66)
        for s in range(int(a) + 12, int(f) + 24, 9): p = pen(s + (4 if sd < 0 else 0), sd * (half(s) + .35)); p.tube('metal', [(0, 0, 0), (0, 0, 3.4), (.0, .25, 3.7)], .02, 5, tint=(1, 1, 1)); r = BAN[rng.choice([0, 1, 3, 7])]; p.poly('signs', ((0, 0, 1.2), (0, 0, 3.5), (0, .62, 3.5), (0, .55, 1.3)), uv=[(r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3])], back=True)
        for s in range(int(f) + 30, int(b) + 8, 5): pot(pen(s, sd * (half(s) + .55)), 1.9 if s % 2 else 1.6, .3, .6) if (s // 5) % 2 else None
        for s in range(int(f) + 31, int(b) + 6, 7): q = pen(s, sd * (half(s) + 1.0)); table(q); umbrella(pen(s + 1.6, sd * (half(s) + .9))) if (s // 7) % 2 else None
        for s in (f + 29, f + 44): p = pen(s, sd * (half(s) + .45), .16, 0); u = PIC['menu']; pic(p, 'signs', ((-.3, -.12, 0), (.3, -.12, 0), (.3, .02, 1.05), (-.3, .02, 1.05)), u); p.box('door', -.3, .02, 0, .3, .2, 1.03, skip='f', tint=(.6, .6, .6))
        [person(s, sd * (half(s) + rng.uniform(.4, 1.3)), .16) for s in (f + 27, f + 28.2, f + 30.4, f + 36, f + 37)]
    # arch over the finish, bunting, small cables
    p = pen(f - 1.2, 0); H = half(f) - .1
    for sd in (1, -1): p.box('asphalt', sd * H - .42, -.42, 0, sd * H + .42, .42, 4.9, tint=(.22, .28, .5)); [p.box('metal', sd * H - .44, -.44, z, sd * H + .44, .44, z + .22, tint=c, skip='tu') for z, c in ((.9, col(240, 168, 34)), (1.12, (1.8, 1.8, 1.8)), (3.2, col(240, 168, 34)))]
    p.box('asphalt', -H - .42, -.42, 4.9, H + .42, .42, 5.85, tint=(.22, .28, .5)); u = PIC['arch']; pic(p, 'signs', ((-H - .3, -.43, 4.95), (H + .3, -.43, 4.95), (H + .3, -.43, 5.8), (-H - .3, -.43, 5.8)), u)
    for s, z in ((f + 3, 4.6), (f - 14, 5.8), (f - 28, 5.6), (f - 42, 6.), (f + 18, 5.4), (f + 32, 5.8)): bunting(s, z)
    [laundry(Pen(SEC(s)), at(s, half(s) + 2, 8.2), at(s + .5, -half(s) - 2, 8.4), 9, .8) for s in (f + 40, f - 34)]
    # the square at the end
    e = W.L + 14; q = pen(W.L - .1, 0); m = frame(W.L, 0, 0); P = Pen(SEC(W.L - 1), m @ Matrix.Translation((-26, 26, -.1)), .5)
    hw = half(W.L); g0 = Pen(SEC(W.L - 1), m); g0.sheet('asphalt', 8, 8, lambda u, v: (lerp(-hw - .02, hw + .02, u), lerp(-.15, 10.1, v), -.004), uv=lambda u, v: (u * 3.4, v * 4)); [g0.sheet('curb', 6, 4, lambda u, v, c=c: (lerp(c, c + 24, u), lerp(9.0, 10.1, v), -.01), tint=STONE, uv=lambda u, v: (u * 10, v * .5)) for c in (hw, -hw - 24)]
    G = Pen(SEC(W.L - 1), m); G.sheet('curb', 14, 9, lambda u, v: (lerp(-28, 28, u), lerp(10, 27, v), -.0), tint=STONE, uv=lambda u, v: (u * 25, v * 8))
    x = -26
    for L, fl, stl in ((11, 4, OCHRE), (12, 4, BRICKY), (10, 5, YELLOW), (12, 4, SALMON), (8, 4, CREAM)): house(Pen(SEC(W.L - 1), m @ Matrix.Translation((x, 27, 0)), .5), L, 9, fl, style(stl, 'stain'), 'SDSw'[:max(2, round(L / 3.2))], H0=3.6); x += L
    for x, y in ((-10, 18), (-4.5, 20), (4.5, 20), (10, 18), (-15, 21), (15, 21)): v = m @ Vector((x, y, 0)); tree(v.x, v.y, v.z, 7.5, 2.9, 66, sec=SEC(W.L - 1))


def bunting(s, z):
    a, b = at(s, half(s) + 1.9, z), at(s + 1.5, -half(s) - 1.9, z); f = lambda t: a.lerp(b, t) - Vector((0, 0, 2.2 * t * (1 - t))); P = Pen(SEC(s)); P.tube('cable', [f(i / 14) for i in range(15)], .006, 3, tint=(1.6, 1.6, 1.6)); n = 30; r = PIC['bunt']
    for i in range(n): q, q2 = f((i + .1) / n), f((i + .9) / n); m = (q + q2) / 2 - Vector((0, 0, .36)); u = lerp(r[0], r[2], ((i % 6) + .5) / 6); P.poly('signs', (m, q2, q), uv=[(u, .16)] * 3, back=True)


# ==== everything further off
def beyond():
    # the hill itself, close and far
    xs, ys, F = (way.ground(0, 0), way._h)[1]; s, d, dist = W.near(*np.meshgrid(xs, ys)); dist = dist.reshape(F.shape); s = s.reshape(F.shape); k_ = np.minimum((s / way.DS).astype(int), W.n - 1); F = np.where((dist < W.W[k_] + 2.3) & ~((s > W.r0 - 4) & (s < W.foot + 1)), np.minimum(F, W.Z[k_] - .55), F)
    st = 1; ny, nx = F.shape
    def quad(i, j, k, sec):
        q = kit.P.buf(sec, 'wild'); n = len(q['v'])
        for a, c in ((0, 0), (k, 0), (k, k), (0, k)):
            I, J = min(nx - 1, i + a), min(ny - 1, j + c); gx = (F[J, min(nx - 1, I + 1)] - F[J, max(0, I - 1)]) / 4; gy = (F[min(ny - 1, J + 1), I] - F[max(0, J - 1), I]) / 4; v = Vector((-gx, -gy, 1)).normalized(); q['v'].append((xs[I], ys[J], F[J, I])); q['n'].append(tuple(v)); q['uv'].append((xs[I] / 5, ys[J] / 5)); q['w'].append(.5); q['c'].append((-1, 0, 0)); g = .8 + .4 * noise(xs[I] * .03, ys[J] * .03, 2); q['t'].append((g * .62, g * .74, g * .5))
        q['f'] += [(n, n + 1, n + 2), (n, n + 2, n + 3)]
    for j in range(0, ny - 4, 4):
        for i in range(0, nx - 4, 4):
            m = dist[j:j + 5, i:i + 5].min()
            if F[j:j + 5, i:i + 5].max() < -2: continue
            if m < 16: [quad(i + a, j + c, 1, SEC(s[j + c, i + a])) for a in range(4) for c in range(4)]
            else: quad(i, j, 4, 'far')
    # houses down the slopes, never on the course or on each other
    done = []; o = at(W.lip, 0)
    def free(x, y, r):
        _, _, dd = W.near([x], [y]); k = int(W.near([x], [y])[0][0]); return dd[0] > r + half(k) + 1 and all((x - a) ** 2 + (y - b) ** 2 > (r + c) ** 2 * .72 for a, b, c in done) and not (abs((x - o.x) * math.sin(W.h(W.lip)) - (y - o.y) * math.cos(W.h(W.lip)) - 6) < 26 and math.hypot(x - o.x, y - o.y) < 62) and math.hypot(x - W.X[-1], y - W.Y[-1]) > 46
    R = random.Random(21); spots = []
    def blocks(x, y, top):
        # nothing may stand in the first view over the roofs to the sea
        h = way.START_H - .12; a = x * math.sin(h) - y * math.cos(h); c = abs(x * math.cos(h) + y * math.sin(h)); return a > 14 and c < a * .95 + 10 and top > 62 - .06 * a
    # the roofs under the start, laid by hand: how far ahead of the start house, how far to the left, size, where the roof ends, storeys, turn
    e = at(way.W.start, 0); hs = way.START_H; F_, L_ = Vector((math.sin(hs), -math.cos(hs))), Vector((math.cos(hs), math.sin(hs)))
    first = [(80, 3, 11, 9, 67.4, 5, .1), (56, 19, 9, 8.5, 65.6, 5, -.25), (34, 17.5, 9, 7.5, 56.2, 3, .2), (35, 25, 10, 9, 57.6, 3, -.1), (52, 25.5, 10, 9, 61.4, 5, .3), (69, 10, 10, 9, 65.2, 5, .15), (96, -16, 11, 9, 60.5, 4, -.2), (66, 37, 11, 9, 61.0, 5, .1), (50, 40, 10, 9, 58.6, 4, .5), (88, 20, 11, 9, 58.0, 4, .2), (92, -4, 10, 9, 56.0, 4, -.3), (24, 27, 10, 8, 54.4, 3, .1), (84, 38, 11, 10, 58.5, 5, -.1), (98, 52, 12, 10, 58.0, 5, .2)]
    for f_, l_, L, D, top, fl, a in first:
        q = e.to_2d() + F_ * f_ + L_ * l_; g = min(ground(q.x + u, q.y + w) for u in (-4, 4) for w in (-4, 4)); zt = top - 2.2; fl2 = max(fl, min(6, math.ceil((zt - g) / 3.05))); zz = zt - 3.05 * fl2 - .3; r = 6.6
        if W.near([q.x], [q.y])[2][0] < r + 2.4: print('-- first: too near the road', f_, l_); continue
        done.append((q.x, q.y, r)); p = Pen(SEC(8) if f_ < 60 else 'far', Matrix.Translation((q.x, q.y, zz)) @ Matrix.Rotation(hs + math.pi + a, 4, 'Z') @ Matrix.Translation((-L / 2, -D / 2, 0)), .5); house(p, L, D, fl2, style(rng.choice([CREAM, OCHRE, SALMON, PINK]), tile=(1.15, 1, .95)), None, lod=1, roof='hip', back=True)
        if zz > g: p.box('rubble', 0, 0, g - zz - 1, L, D, .02, skip='t')
    for f_, l_, h, w, top in ((44, 3.5, 10, 4.4, 61.8), (50, 4.5, 11, 4.6, 62.6), (40, 20, 9, 3.6, 58.5), (60, 17.5, 10, 4.2, 61.2), (62, 3, 9, 3.6, 60.0), (30, 20, 8, 3.2, 54.6), (76, 0, 9, 4, 58.8), (58, 33, 10, 4, 60.0)):
        q = e.to_2d() + F_ * f_ + L_ * l_
        if W.near([q.x], [q.y])[2][0] > 4: done.append((q.x, q.y, 2.)); tree(q.x, q.y, top - h, h, w, 64 if f_ < 55 else 46, sec=SEC(12), seed=f_)
    for _ in range(9000):
        s0 = R.uniform(-60, W.L + 60); dd = R.choice([-1, 1]) * (9 + 150 * R.random() ** 1.5); p = W.at(s0, dd); x, y = p[0], p[1]; z = ground(x, y); r = 6.4
        if z < 2.5 or not free(x, y, r): continue
        # keep the open side clear near the sea lane
        ks = clamp(s0, 0, W.L - 1)
        if dd < 0 and 130 < s0 < 262 and -dd < 34 and z > W.z(ks) - 9: continue
        if blocks(x, y, z + 11): continue
        done.append((x, y, r)); spots.append((x, y, z, abs(dd), s0))
        if len(spots) > 330: break
    for x, y, z, dd, s0 in spots:
        gx, gy = (ground(x + 3, y) - ground(x - 3, y)), (ground(x, y + 3) - ground(x, y - 3)); a = math.atan2(-gy, -gx) + math.pi / 2 + R.uniform(-.25, .25); L, D = R.uniform(8, 11), R.uniform(7.5, 9.5); fl = R.choice([2, 2, 3, 3, 4]); zz = min(ground(x + q, y + w) for q in (-4, 4) for w in (-4, 4)); hi = z - zz
        m = Matrix.Translation((x, y, zz)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Translation((-L / 2, -D / 2, 0)); near = dd < 26; p = Pen(SEC(s0) if near and 0 < s0 < W.L else 'far', m, .4); house(p, L, D, fl + (1 if hi > 2.5 else 0), style(tile=R.choice([(1.1, 1, 1), (1.25, 1.0, .9), (.95, .9, .9)])), None, lod=1 if near else 2, roof=R.choice(['hip', 'hip', 'gable']), back=True)
    # trees between them
    n = 0
    for _ in range(5000):
        s0 = R.uniform(-60, W.L + 50); dd = R.choice([-1, 1]) * (7.5 + 150 * R.random() ** 1.6); p = W.at(s0, dd); x, y = p[0], p[1]; z = ground(x, y)
        if z < 1.5 or any((x - a) ** 2 + (y - b) ** 2 < 6.8 ** 2 for a, b, c in done) or W.near([x], [y])[2][0] < 7.5 + 2 or not free(x, y, 1.5): continue
        k = clamp(s0, 0, W.L - 1); pine = R.random() < .3; h = R.uniform(6, 9.5) if not pine else R.uniform(9, 12)
        if dd < 0 and 130 < s0 < 262 and z + h > W.z(k) + 1.5 and R.random() < .8: continue
        if blocks(x, y, z + h) and R.random() < .93: continue
        done.append((x, y, 1.2)); tree(x, y, z - .2, h, R.uniform(2.6, 3.8) * (1.3 if pine else 1), 26 if abs(dd) > 24 else 40, 'pine' if pine else 'broad', 'far' if abs(dd) > 24 or not 0 < s0 < W.L else SEC(s0), seed=R.random()); n += 1
        if n > 420: break
    # scrub between it all: low round bushes that hide the bare slope
    k2 = 0
    for _ in range(9000):
        s0 = R.uniform(-60, W.L + 50); dd = R.choice([-1, 1]) * (5.5 + 150 * R.random() ** 1.5); q = W.at(s0, dd); x, y = q[0], q[1]; z = ground(x, y)
        if z < 1 or any((x - a) ** 2 + (y - b) ** 2 < (c * .8 if c > 3 else .5) ** 2 for a, b, c in done) or abs(x - o.x) + abs(y - o.y) < 34: continue
        s1, d1, d2 = W.near([x], [y]); hf = half(clamp(s1[0], 0, W.L - 1))
        if d2[0] < hf + 3.4 or (d1[0] < 0 and 166 < s1[0] < 262 and d2[0] < hf + 5.5) or s1[0] > 520 and d2[0] < 16: continue
        bush(x, y, z, R.uniform(1.6, 3.4), 'far' if d2[0] > 26 or not 0 < s0 < W.L else SEC(s1[0]), R); k2 += 1
        if k2 > 1500: break
    print('-- bushes', k2)
    print('--', 'houses', len(spots), 'trees', n, flush=True)


def wires():
    """Cables over the lanes and lamps on the walls."""
    for s in (140, 150, 160): P = Pen(SEC(s)); a, b = at(s, half(s) + 1.0, 4.4), at(s + 9.8, half(s + 9.8) + 1.0, 4.5); P.tube('cable', [a.lerp(b, t / 8) - Vector((0, 0, 1.2 * (t / 8) * (1 - t / 8))) for t in range(9)], .012, 4)
    for s in (394, 404, 415, 424, 435, 445, 455, 535, 548, 561, 574, 600, 612, 626, 640): P = Pen(SEC(s)); a, b = at(s, half(s) + 2 + (7 if s < 450 else 0), 6.6), at(s + 1.5, -half(s) - (2 if s > 500 else .05), 6.9); P.tube('cable', [a.lerp(b, t / 8) - Vector((0, 0, 1.6 * (t / 8) * (1 - t / 8))) for t in range(9)], .011, 4)


for f in (floors, begin, alleys, fair, brick, jump, lower, last, beyond, wires): f(); print('--', f.__name__, sum(len(b['f']) for b in kit.P.part.values()), flush=True)
print('-- crowd', len(OUT['crowd']), {k: sum(1 for q in OUT['crowd'] if q[4] == k) for k in ('stand', 'sit', 'marshal')})
if __name__ == '__main__':
    import finish; finish.run(sys.argv[sys.argv.index('--') + 1], kit.P, OUT)
