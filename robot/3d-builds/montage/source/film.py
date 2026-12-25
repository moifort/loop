"""film.py <scene> : frames of the film, one folder per scene. Hand poses come from out/*.pkl, none is drawn by hand."""
import sys, os; from image import *; from PIL import Image, ImageDraw, ImageFont
import trimesh; F_ = '/System/Library/Fonts/Supplemental/Arial.ttf'; FB = '/System/Library/Fonts/Supplemental/Arial Bold.ttf'; NP = 1280, 720; D = os.environ['IMAGES']; X = np.eye(3)[0]
L = lambda g, t='moyenne': pickle.load(open(f'out/{g}-{t}.pkl', 'rb')); M = Main('moyenne'); G = Main('moyenne', True)
doux = lambda a, b, n: a + (b - a) * (1 - np.cos(np.linspace(0, np.pi, n))) / 2
class Film:
    def __init__(s, nom, d, foc, z):
        s.dos = f'{D}/{nom}'; os.makedirs(s.dos, exist_ok=True); s.i = 0; s.p = pv.Plotter(window_size=NP, off_screen=True); s.p.background_color = '#f4f3f0'; s.cam = (d, foc, z); s.mob = []
    def fixe(s, tiroir_joues=False): p = s.p; [p.add_mesh(pd(*ZP[n]), color=c, ambient=.15) for n, c in (('s3_1', '#e9c98f'), ('s3_2', '#d9b878'), ('autres', '#5d6b7a'))]; m = trimesh.load('../tiroir-joues.stl') if tiroir_joues else None; s.tir = (m.vertices, m.faces) if m is not None else ZP['tiroir']
    def image(s, titre, sous, objets, couleur='#1a1a1a'):
        for a in s.mob: s.p.remove_actor(a, render=False)
        s.mob = [s.p.add_mesh(m, **{**dict(smooth_shading=False), **k}) for m, k in objets]; vue(s.p, *s.cam); im = Image.fromarray(s.p.screenshot(None, return_img=True)); d = ImageDraw.Draw(im); d.rectangle((0, 0, 1280, 92), fill='#ffffff'); d.text((36, 16), titre, font=ImageFont.truetype(FB, 30), fill=couleur); d.text((36, 54), sous, font=ImageFont.truetype(F_, 22), fill='#444444'); im.save(f'{s.dos}/{s.i:04d}.png'); s.i += 1
    def fige(s, n):
        im = Image.open(f'{s.dos}/{s.i - 1:04d}.png')
        for _ in range(n): im.save(f'{s.dos}/{s.i:04d}.png'); s.i += 1
PEAU = dict(color='#e3b495', smooth_shading=True, specular=.1); PEAU2 = dict(color='#d8a584', smooth_shading=True, specular=.1)
def chair(m, q): return pd(*peau(m, q, 2.4))
def outil(x, a): R_ = lambda m: m.rotate_x(np.degrees(a), point=(0, 0, 22.5)); return [(cyl(5 + x, 75 + x, 2), dict(color='#9aa1a8')), (cyl(75 + x, 80 + x, 9), dict(color='#184f9c')), (R_(cyl(80 + x, 170 + x, 12, n=8)), dict(color='#1f6fd6'))]
def bloc(t, tir, vis=0., cam=True): o = [(pd(*tir).translate((t, 0, 0)), dict(color='#e0672f')), (pd(*ZP['camera']).translate((t, 0, 0)), dict(color='#30343a')), (pd(*ZP['vis_dos']).translate((t, 0, 0)), dict(color='#8a9099'))]; return o + ([(pd(*ZP['vis']).translate((vis, 0, 0)), dict(color='#c81e1e'))] if vis is not None else [])
def prise_usb(t, dy=0.): return [(pv.Box((t - 29, t - 21, 35.25 + dy, 45.75 + dy, -6, 6)), dict(color='#1c4fd8')), (cyl(t - 42, t - 28.9, 2.6, 41 + dy, 0), dict(color='#1c4fd8'))] + [(pv.Spline(np.array([[t - 42, 41 + dy, 0], [t - 52, 40, 6], [t * .3 - 50, 37, 20], [-34, 40, 34], [-26, 45, 48]]), 40).tube(radius=2), dict(color='#1c4fd8', smooth_shading=True))]
def languette(t, dy): return [(pv.Box((t - 29.5, t - 20.5, 45.7 + dy, 66 + dy, -1, 1)), dict(color='#f2c230'))]
def visser():
    f = Film('1', (.35, 1, -.3), (60, 0, 25), 118); f.fixe(); r = L('tournevis'); A = r['arc']; ks = sorted(A); T1, S1 = '1 · Dévisser', 'Manche dans la paume, pouce et index près de la lame. Course du poignet : 140°'
    q0 = A[ks[0]][0]; m0 = chair(M, q0)
    for x in doux(110, 0, 22): f.image(T1, S1, bloc(0, f.tir) + outil(x, r_(ks[0] * 10)) + [(m0.translate((x, 0, 0)), PEAU)])
    f.fige(5); tour = 0.; vx = 0.; Q = np.array([A[k][0] for k in ks]); K = np.array(ks, float)
    def main_a(a): q = np.array([np.interp(a, K, Q[:, j]) for j in range(29)]); i = np.clip(np.searchsorted(K, a) - 1, 0, len(K) - 2); from scipy.spatial.transform import Rotation as Ro, Slerp; q[3:6] = Slerp([K[i], K[i + 1]], Ro.from_rotvec(Q[i:i + 2, 3:6]))([a])[0].as_rotvec(); return q
    for c in range(2):
        for a in doux(ks[0], ks[-1], 20): f.image(T1, S1, bloc(0, f.tir, vx + (a - ks[0]) * 10 / 360 * .7) + outil(vx + (a - ks[0]) * 10 / 360 * .7, r_(a * 10)) + [(chair(M, main_a(a)), PEAU)])
        vx += (ks[-1] - ks[0]) * 10 / 360 * .7
        if c == 0:
            for a in doux(ks[-1], ks[0], 14): q = main_a(a); q[[14, 18, 22, 26]] -= .3; q[9] -= .15; f.image(T1, 'Lâcher, revenir, reprendre : jusqu’à 29 coups de poignet pour cette vis', bloc(0, f.tir, vx) + outil(vx, r_(ks[-1] * 10)) + [(chair(M, q), PEAU)])
    m1 = chair(M, main_a(ks[-1]))
    for x in doux(0, 120, 20): f.image(T1, 'La vis sort avec l’outil : une petite pièce à ne pas perdre', bloc(0, f.tir, vx + x) + outil(vx + x, r_(ks[-1] * 10)) + [(m1.translate((x, 0, 0)), PEAU)])
def rien():
    f = Film('2', (.45, -.9, -.45), (25, -15, 0), 88); f.fixe(); q = L('tirer')['q']; m = chair(M, q); T1 = '2 · Sortir le tiroir, version actuelle'; b = bloc(0, f.tir, None)
    for x in doux(90, 0, 20): f.image(T1, 'Le tiroir affleure la coque', b + [(m.translate((x, 0, 0)), PEAU)])
    for _ in range(2):
        for x in list(doux(0, 38, 12)) + list(doux(38, 0, 9)): f.image(T1, 'Les doigts ne trouvent aucun bord : ils se referment dans le vide', b + [(m.translate((x, 0, 0)), PEAU)], '#c81e1e')
    f.fige(10)
def tirer():
    f = Film('3', (.45, -.9, -.45), (25, -15, 0), 88); f.fixe(True); q = L('tirer')['q']; m = chair(M, q); T1 = '2 · Sortir le tiroir, version proposée'
    for x in doux(90, 0, 20): f.image(T1, 'Deux joues de 9 mm aux extrémités, 1,4 g de plastique', bloc(0, f.tir, None) + [(m.translate((x, 0, 0)), PEAU)])
    f.fige(8)
    for x in doux(0, 45, 26): f.image(T1, 'Pouce et majeur sur les joues : le tiroir vient droit', bloc(x, f.tir, None) + prise_usb(x) + [(m.translate((x, 0, 0)), PEAU)], '#2b8a3e')
    f.fige(10)
def debrancher():
    f = Film('4', (.55, .8, -.6), (30, 10, 0), 105); f.fixe(True); r = L('languette'); mg, md = chair(G, r['qg']), chair(M, r['q']); T1 = '3 · Débrancher'; b = bloc(45, f.tir, None) + [(mg, PEAU2)]; v = np.array([25., 80, 0])
    for a in doux(1, 0, 20): f.image(T1, 'La main gauche tient le tiroir, la droite prend une languette ajoutée sur la prise', b + languette(45, 0) + prise_usb(45) + [(md.translate(v * a), PEAU)])
    f.fige(6)
    for y in doux(0, 14, 16): f.image(T1, 'La prise sort de côté, sans toucher la caméra', b + languette(45, y) + prise_usb(45, y) + [(md.translate((0, y, 0)), PEAU)], '#2b8a3e')
    f.fige(14)
if __name__ == '__main__': globals()[sys.argv[1]](); print(sys.argv[1], 'ok')
