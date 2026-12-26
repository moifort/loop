"""The light maps, from Cycles to the page: python cartes.py out/ ../../maison/   (needs numpy, scipy, pillow, pyoidn)
Stored as the square root of the light over its scale (ECHELLE in accueil.js), so that the dark parts keep their detail. Also packs maison.bin."""
import gzip, sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
from pyoidn import denoise
src, dst = sys.argv[1:3]; tot = 0
import os; os.makedirs(dst, exist_ok=True)
for n, ech, cote, q in [('ciel', 1.25, 1536, 90), *[(f'soleil{i}', .5, 1024, 86) for i in range(4)], ('lampe', 1., 1024, 95)]:
    a = np.load(f'{src}/{n}.npy').astype('f4'); vide = a.sum(2) == 0
    a = denoise(np.ascontiguousarray(a), filter_type='RTLightmap')      # the noise of the render, first: any filter before this one turns it into stains
    # empty texels take the colour of their neighbours: no dark seam once the picture is made smaller
    b, w = a.copy(), (~vide).astype('f4')
    for s in (1.5, 4, 10):
        g = gaussian_filter(w, s); f = np.stack([gaussian_filter(a[..., k] * w, s) for k in range(3)], 2) / np.maximum(g, 1e-4)[..., None]; m = vide & (b.sum(2) == 0) & (g > 1e-3); b[m] = f[m]
    v = np.sqrt(np.clip(b / ech, 0, 1)); im = [Image.fromarray(v[..., k]).resize((cote, cote), Image.LANCZOS) for k in range(3)]; v = np.stack([np.asarray(i) for i in im], 2)
    v = v * 255 + (np.random.default_rng(1).random(v.shape[:2])[..., None] - .5) * .9      # a grain of noise against banding
    Image.fromarray(np.clip(v + .5, 0, 255).astype('u1')).save(f'{dst}/{n}.webp', quality=q, method=6, use_sharp_yuv=True); k = os.path.getsize(f'{dst}/{n}.webp') // 1024; tot += k; print(n, k, 'KB')
raw = open(f'{src}/maison.bin', 'rb').read(); z = gzip.compress(raw, 9, mtime=0); open(f'{dst}/../maison.bin', 'wb').write(z); print('maison.bin', len(z) // 1024, 'KB, light maps', tot, 'KB')
