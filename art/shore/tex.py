# Surfaces (Poly Haven, CC0) made ready for both Blender and the game:  python tex.py
# name_d = colour with its own shade, name_n = normal x, y and roughness. NORM: brought to an even middle grey, coloured later.
import os, numpy as np
HOME = os.path.expanduser('~').replace('\\', '/'); REF = HOME + '/.runo/ref/bt/t/'; WORK = os.environ.get('DH_WORK', HOME + '/.runo/lab/dh/'); os.makedirs(WORK + 'tex', exist_ok=True)
FILE = dict(asphalt='asphalt_04', slab='concrete_floor_worn_001', paver='brick_pavement_04', cobble='cobblestone_floor_08', ply='plywood', curb='concrete_pavement', slate='castle_wall_slates', rubble='old_stone_wall', block='stone_wall_04', plaster='painted_plaster_wall', stain='yellow_plaster', peel='worn_plaster_wall', bare='rough_plaster_03', roof='clay_roof_tiles_02', louvre='green_rough_planks', roller='painted_metal_shutter', garage='wooden_garage_door', door='rough_pine_door', grass='leafy_grass', wild='grass_ground', bark='bark_brown_02', cloth='terry_cloth', trim='concrete_wall_008')
NORM = {'curb', 'plaster', 'stain', 'peel', 'louvre', 'roller', 'cloth', 'trim'}; KEEP = dict(stain=.55, peel=.8, louvre=.25)  # how much of its own hue stays
WANT = dict(paver=(146, 114, 98), ply=(208, 170, 122), slab=(168, 164, 158), asphalt=(134, 133, 134))  # the average colour some of them are brought to
GAIN = dict(slab=(2.4, 2.35, 2.3), paver=(2.9, 2.7, 2.4), ply=(2.0, 2.1, 2.5), garage=(1.5, 1.8, 1.8), roof=(.95, 1.25, 1.7)); DULL = dict(slate=.62, rubble=.3, roof=.12, door=.35, paver=.45)
PBR = list(FILE)
if __name__ == '__main__':
    from PIL import Image
    op = lambda p: np.asarray(Image.open(p).convert('RGB').resize((1024, 1024), Image.LANCZOS)).astype(np.float32)
    for k, f in FILE.items():
        d, n, a = (op(REF + f'{f}_{q}.jpg') for q in 'dna'); c = (d / 255) ** 2.2 * (.45 + .55 * a[..., :1] / 255); m = c.mean((0, 1)); msg = np.round(m, 3)
        if k in NORM: g = c @ (.2126, .7152, .0722); gm = g.mean(); hue = c / m * gm; h = KEEP.get(k, .35); c = (hue * h + g[..., None] * (1 - h)) / gm * .5; c = .5 * (np.clip(c, 0, 1.4) / .5) ** .9
        if k in GAIN: c = c * GAIN[k]
        if k in DULL: g = (c @ (.2126, .7152, .0722))[..., None]; c = c + (g - c) * DULL[k]
        if k in WANT: w = (np.array(WANT[k]) / 255) ** 2.2; c = c / c.mean((0, 1)) * w
        Image.fromarray((np.clip(c, 0, 1) ** (1 / 2.2) * 255 + .5).astype(np.uint8)).save(WORK + f'tex/{k}_d.png'); Image.fromarray(np.concatenate([n[..., :2], a[..., 1:2]], -1).astype(np.uint8)).save(WORK + f'tex/{k}_n.png'); print(k, f, msg, 'rough', round(float(a[..., 1].mean() / 255), 2))
