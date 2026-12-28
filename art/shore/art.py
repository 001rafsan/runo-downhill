# Paints the printed things of the town: banners, padding, start towers, shop signs, window panes.
# (Pillow here draws letters in the order given, so the Bengali words are spelt the way they look.) All names are invented for this game.      python art.py
import os, math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HOME = os.path.expanduser('~').replace('\\', '/'); WORK = os.environ.get('DH_WORK', HOME + '/.runo/lab/dh/'); os.makedirs(WORK + 'art', exist_ok=True)
FONTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../node_modules/@fontsource'); rng = np.random.default_rng(5)
from fontTools.ttLib import TTFont
def face(p, name):
    o = WORK + 'art/' + name + '.ttf'
    if not os.path.exists(o): f = TTFont(p); f.flavor = None; f.save(o)
    return o
LIL = face(FONTS + '/lilita-one/files/lilita-one-latin-400-normal.woff', 'lilita'); RAJ = face(FONTS + '/rajdhani/files/rajdhani-latin-700-normal.woff', 'raj'); ARI = face(FONTS + '/arimo/files/arimo-latin-700-normal.woff', 'arimo'); BAN = face(FONTS + '/hind-siliguri/files/hind-siliguri-bengali-700-normal.woff', 'hind'); INT = face(FONTS + '/arimo/files/arimo-latin-700-italic.woff', 'arimoi') if os.path.exists(FONTS + '/arimo/files/arimo-latin-700-italic.woff') else ARI
S = Image.new('RGB', (2048, 2048), (240, 240, 238)); D = ImageDraw.Draw(S)
def text(im, xy, t, f, size, col, anchor='mm', sx=1.0, slant=0.0, rot=0):
    fo = ImageFont.truetype(f, size * 2); b = fo.getbbox(t, anchor='ls'); w, h = b[2] - b[0] + 20, b[3] - b[1] + 20; q = Image.new('L', (w, h), 0); ImageDraw.Draw(q).text((10 - b[0], 10 - b[1]), t, font=fo, fill=255, anchor='ls')
    if slant: q = q.transform((int(w + h * slant), h), Image.AFFINE, (1, slant, -h * slant, 0, 1, 0), Image.BICUBIC); w = q.width
    q = q.resize((max(1, int(w * sx / 2)), h // 2), Image.LANCZOS)
    if rot: q = q.rotate(rot, expand=True, resample=Image.BICUBIC)
    x, y = xy; x -= dict(l=0, m=q.width / 2, r=q.width)[anchor[0]]; y -= q.height / 2; im.paste(Image.new('RGB', q.size, col), (int(x), int(y)), q); return q.width
INK, RED, BLUE, SEA, SUNC, GREEN = (24, 26, 34), (206, 40, 44), (32, 78, 158), (44, 150, 206), (240, 168, 34), (24, 122, 86)
# --- banners, 512 x 256, on white cloth
def cloth(x, y, col=(238, 239, 240)): D.rectangle((x, y, x + 511, y + 255), fill=col)
def bars(x, y, cols, w=16, tilt=60):
    for i, c in enumerate(cols): D.polygon([(x + i * w + tilt, y), (x + (i + 1) * w + tilt, y), (x + (i + 1) * w, y + 256), (x + i * w, y + 256)], fill=c)
def b_nodi(x, y): cloth(x, y); text(S, (x + 235, y + 128), 'NODI', ARI, 118, INK, sx=1.0, slant=.18); [D.rounded_rectangle((x + 398, y + 74 + i * 38, x + 494 - i * 8, y + 96 + i * 38), 6, fill=RED) for i in range(3)]; D.polygon([(x + 34, y + 122), (x + 62, y + 66), (x + 58, y + 112), (x + 84, y + 112), (x + 46, y + 188), (x + 54, y + 134)], fill=BLUE)
def b_bank(x, y): cloth(x, y); text(S, (x + 290, y + 122), 'BAANK 9', LIL, 92, INK, sx=.98); D.rectangle((x + 118, y + 186, x + 470, y + 196), fill=INK); D.ellipse((x + 22, y + 82, x + 108, y + 168), outline=SEA, width=16)
def b_goli(x, y): cloth(x, y); text(S, (x + 256, y + 116), 'GOLI', LIL, 150, INK, slant=.12); text(S, (x + 256, y + 212), 'URBAN DOWNHILL', ARI, 34, INK); bars(x + 8, y, [BLUE, SEA, RED], 14, 40)
def b_ghat(x, y): cloth(x, y); D.rectangle((x + 60, y + 62, x + 196, y + 194), fill=GREEN); D.polygon([(x + 60, y + 194), (x + 104, y + 92), (x + 132, y + 150), (x + 158, y + 96), (x + 196, y + 194)], fill=(238, 226, 90)); text(S, (x + 352, y + 128), 'GHAT', ARI, 96, INK, sx=.95)
def b_choto(x, y): cloth(x, y); text(S, (x + 256, y + 128), 'chotobela', ARI, 82, BLUE, sx=.95); D.arc((x + 20, y + 40, x + 120, y + 216), 90, 270, fill=SUNC, width=12)
def b_line(x, y): cloth(x, y); bars(x + 120, y, [SUNC, (232, 118, 40), RED, BLUE, SEA], 26, 90); text(S, (x + 400, y + 128), 'dhal', INT, 74, INK)
def b_dhal(x, y): cloth(x, y); D.ellipse((x + 40, y + 48, x + 200, y + 208), fill=(214, 172, 118)); D.ellipse((x + 66, y + 74, x + 174, y + 182), fill=(150, 112, 78)); D.polygon([(x + 78, y + 150), (x + 112, y + 96), (x + 134, y + 128), (x + 150, y + 108), (x + 168, y + 150)], fill=(240, 236, 226)); text(S, (x + 360, y + 128), 'PAHAR', ARI, 74, INK, sx=.9)
def b_rail(x, y): cloth(x, y); D.rectangle((x, y + 172, x + 511, y + 186), fill=BLUE); D.rectangle((x, y + 194, x + 511, y + 202), fill=(236, 140, 52)); text(S, (x + 256, y + 96), 'JHORNA', RAJ, 128, BLUE)
def b_navy(x, y): cloth(x, y, (22, 32, 62)); text(S, (x + 200, y + 128), 'DHAL 46', INT, 94, (240, 242, 246), sx=.92); [D.polygon([(x + 398 + i * 34, y + 70), (x + 424 + i * 34, y + 70), (x + 454 + i * 34, y + 128), (x + 424 + i * 34, y + 186), (x + 398 + i * 34, y + 186), (x + 428 + i * 34, y + 128)], fill=SEA) for i in range(2)]
def b_bn(x, y): cloth(x, y); text(S, (x + 256, y + 130), 'গিল', BAN, 150, RED); bars(x + 440, y, [INK, RED], 14, 40); bars(x + 10, y, [INK, RED], 14, 40)
for i, f in enumerate((b_nodi, b_bank, b_goli, b_ghat, b_choto, b_line, b_dhal, b_rail, b_navy, b_bn, b_nodi, b_goli)): f(i % 4 * 512, i // 4 * 256)
# --- padding: chevrons, then bars and checks (both repeat sideways)
y = 768; P1, P2, CR, YE = (52, 86, 140), (92, 134, 184), (226, 226, 218), (222, 164, 52)
D.rectangle((0, y, 1023, y + 255), fill=P1)
for k in range(-1, 3):
    x = k * 256 + 40
    for q, c in ((0, CR), (84, CR), (168, P2)): D.polygon([(x + q, y), (x + q + 44, y), (x + q + 128, y + 128), (x + q + 44, y + 256), (x + q, y + 256), (x + q + 84, y + 128)], fill=c)
S.paste(S.crop((512, y, 768, y + 256)), (512, y)); D.rectangle((512, y, 1023, y + 255), fill=(40, 58, 92))
for i in range(6):
    for j in range(6): D.rectangle((524 + i * 27, y + 24 + j * 35, 524 + i * 27 + 26, y + 24 + j * 35 + 34), fill=CR if (i + j) % 2 else (30, 38, 56))
for q, c in ((700, CR), (752, YE), (804, CR), (856, P2), (908, CR), (960, YE)): D.polygon([(q + 40, y), (q + 72, y), (q + 32, y + 256), (q, y + 256)], fill=c)
# --- side wall of the start house
D.rectangle((1024, y, 1535, y + 255), fill=(20, 21, 24)); [D.polygon([(1024, y + 150 + i * 22), (1536, y + 60 + i * 22), (1536, y + 72 + i * 22), (1024, y + 162 + i * 22)], fill=c) for i, c in enumerate((SEA, (236, 238, 240), RED))]
D.rectangle((1536, y, 2047, y + 255), fill=(24, 32, 58)); text(S, (1792, y + 128), 'START', INT, 118, (244, 244, 246))
# --- floor print of the start house
D.rectangle((0, 1024, 1023, 1535), fill=(24, 25, 28)); W1 = (232, 234, 236)
for i in range(4): D.line((0, 1024 + i * 170, 1023, 1024 + i * 170), fill=(12, 12, 14), width=5)
x = 180
while x < 844:
    w = int(rng.integers(26, 60)); h = int(rng.integers(30, 96)); D.rectangle((x, 1190 - h, x + w, 1190), outline=W1, width=4)
    for a in range(x + 9, x + w - 6, 12):
        for b in range(1190 - h + 10, 1184, 14): D.rectangle((a, b, a + 4, b + 6), fill=W1)
    x += w - 4
D.rectangle((140, 1190, 884, 1197), fill=W1); text(S, (512, 1290), 'GOLI', LIL, 190, W1, sx=1.25, slant=.1); text(S, (512, 1440), 'URBAN DOWNHILL', INT, 78, (196, 222, 44)); 
for x in (30, 874):
    for i in range(8):
        for j in range(3): D.rectangle((x + i * 15, 1490 + j * 14, x + i * 15 + 14, 1490 + j * 14 + 13), fill=RED if (i + j) % 2 else W1)
# --- the two towers
for k, x in enumerate((1024, 1280)):
    D.rectangle((x, 1024, x + 255, 2047), fill=(26, 28, 34)); D.rectangle((x + (0 if k else 243), 1024, x + (12 if k else 255), 2047), fill=(60, 62, 70)); c = x + 128
    text(S, (c, 1090), '27', ARI, 100, W1); text(S, (c, 1160), 'URBAN DH', ARI, 36, W1); [D.polygon([(c - 44 + i * 32, 1282), (c - 20 + i * 32, 1282), (c - 4 + i * 32, 1226), (c - 28 + i * 32, 1226)], fill=W1) for i in range(3)]; text(S, (c, 1322), 'NODI 07', ARI, 44, W1); text(S, (c, 1450), 'BAANK 9', LIL, 50, W1); text(S, (c, 1580), 'GHAT 46', ARI, 44, W1); text(S, (c, 1700), 'JHORNA', RAJ, 54, W1); text(S, (c, 1820), 'গিল', BAN, 64, W1); D.line((c - 80, 1880, c + 80, 1880), fill=W1, width=4)
# --- shop signs 512 x 128
SH = [('CAFFE GOLI', LIL, (150, 40, 36), (244, 236, 220)), ('BAR NODI', RAJ, (32, 62, 52), (240, 232, 206)), ('LIBRERIA', ARI, (60, 44, 34), (236, 214, 160)), ('চােয়র েদাকান', BAN, (28, 52, 96), (248, 244, 232)), ('FRUTTA', LIL, (206, 150, 50), (60, 36, 20)), ('CICLI GHAT', ARI, (30, 32, 38), (236, 238, 240)), ('PANE', LIL, (238, 232, 216), (120, 60, 30)), ('ফুেলর েদাকান', BAN, (238, 234, 224), (170, 44, 90))]
for i, (t, f, bg, fg) in enumerate(SH): y = 1024 + i * 128; D.rectangle((1536, y, 2047, y + 127), fill=bg); D.rectangle((1544, y + 8, 2039, y + 119), outline=fg, width=3); text(S, (1792, y + 64), t, f, 64, fg)
# --- arch, blackboard, manhole, grate, flags
D.rectangle((0, 1536, 1023, 1663), fill=(24, 32, 58)); text(S, (512, 1600), 'GOLI URBAN DOWNHILL   FINISH', INT, 58, (244, 244, 246)); D.rectangle((0, 1536, 1023, 1546), fill=SUNC); D.rectangle((0, 1653, 1023, 1663), fill=SUNC)
D.rectangle((0, 1664, 191, 2047), fill=(30, 31, 32)); D.rectangle((0, 1664, 191, 2047), outline=(120, 78, 44), width=14); D.arc((52, 1720, 136, 1800), 0, 180, fill=W1, width=5); D.line((52, 1760, 136, 1760), fill=W1, width=5); [D.arc((66 + i * 20, 1690, 82 + i * 20, 1740), 100, 260, fill=W1, width=4) for i in range(3)]; [text(S, (96, 1850 + i * 42), t, RAJ, 30, W1) for i, t in enumerate(('caffe  90', 'cha  40', 'pitha  120'))]
g = np.array(S.crop((192, 1664, 448, 1920))); yy, xx = np.mgrid[0:256, 0:256] - 127.5; r = np.hypot(xx, yy); base = 92 + 16 * ((np.floor(xx / 11) + np.floor(yy / 11)) % 2) - 40 * (np.abs(r - 104) < 4) - 40 * (r > 122); g[:] = np.clip(base, 20, 255)[..., None]; S.paste(Image.fromarray(g.astype(np.uint8)), (192, 1664))
D.rectangle((448, 1664, 703, 1791), fill=(26, 26, 28)); [D.rounded_rectangle((458 + i * 24, 1674, 472 + i * 24, 1781), 5, fill=(96, 94, 92)) for i in range(10)]
for i, c in enumerate((RED, (240, 240, 240), GREEN, SUNC, BLUE, (240, 240, 240))): D.rectangle((704 + i * 53, 1664, 704 + i * 53 + 52, 1791), fill=c)
D.rectangle((448, 1792, 703, 1919), fill=(238, 238, 236)); [D.rectangle((448 + i * 32, 1792 + j * 32, 448 + i * 32 + 31, 1792 + j * 32 + 31), fill=(20, 20, 24)) for i in range(8) for j in range(4) if (i + j) % 2]
for i in range(8): D.rectangle((704 + i * 40, 1792, 704 + i * 40 + 19, 1919), fill=(58, 66, 56)); D.rectangle((724 + i * 40, 1792, 743 + i * 40, 1919), fill=(206, 200, 184))
D.rectangle((192, 1920, 1023, 2047), fill=(236, 237, 238)); [bars_ for bars_ in ()]; text(S, (420, 1984), 'GOLI', LIL, 92, INK, slant=.12); text(S, (720, 1984), '10 m', ARI, 70, INK); D.rectangle((560, 1920, 580, 2047), fill=RED)
S.save(WORK + 'art/signs.png'); print('signs')
# --- window panes: 4 x 4, colour (rgb) and gloss (separate picture): frames of several colours, curtains, darkness behind
def panes():
    n = 1024; C = Image.new('RGB', (n, n), (14, 16, 18)); G = Image.new('L', (n, n), 20); d, g = ImageDraw.Draw(C), ImageDraw.Draw(G); fr = [(196, 192, 180), (86, 60, 42), (44, 74, 58), (188, 184, 172), (120, 96, 70), (206, 202, 194), (62, 50, 42), (52, 84, 72)]
    for i in range(16):
        x, y = i % 4 * 256, i // 4 * 256; col = fr[i % 8]; k = rng.random(); rk = rng.uniform(.6, 1.4); room = tuple(int(v * rk) for v in (27, 25, 22)); d.rectangle((x, y, x + 255, y + 255), fill=room)
        for q in range(5): a, b = int(rng.integers(0, 220)), int(rng.integers(60, 220)); d.rectangle((x + a, y + b, x + a + int(rng.integers(20, 90)), y + 255), fill=tuple(int(v * q2) for v in room for q2 in ()) or tuple(int(v * (.5 + .28 * q)) for v in room))
        if k < .72: # curtains
            cc = [(176, 168, 150), (150, 146, 136), (142, 120, 96), (186, 184, 178)][int(rng.integers(4))]; w = int(rng.integers(34, 118))
            for sd in (0, 1):
                for q in range(w): s = .55 + .45 * abs(math.sin(q * .21 + i)); X = x + q if sd == 0 else x + 255 - q; d.line((X, y, X, y + 255), fill=tuple(int(v * s * .62) for v in cc))
        f = 17; m = 9
        for box in ((0, 0, 255, f), (0, 255 - f, 255, 255), (0, 0, f, 255), (255 - f, 0, 255, 255), (128 - m, 0, 128 + m, 255)): b = (x + box[0], y + box[1], x + box[2], y + box[3]); d.rectangle(b, fill=col); g.rectangle(b, fill=150)
        for q in ((1 / 3, 2 / 3) if i % 3 else (.5,)): b = (x, y + int(255 * q) - 4, x + 255, y + int(255 * q) + 4); d.rectangle(b, fill=tuple(int(v * .93) for v in col)); g.rectangle(b, fill=150)
        d.line((x + 128, y, x + 128, y + 255), fill=tuple(int(v * .45) for v in col), width=2); d.rectangle((x + f, y + f, x + 255 - f, y + f + 5), fill=(8, 8, 8))
    C.save(WORK + 'art/win.png'); G.save(WORK + 'art/win_r.png')
panes()
