"""planche.py: vues/*.png to the two sheets of the README and the small stills of the page"""
import os; from PIL import Image, ImageDraw, ImageFont
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'vues', ''); f = ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', 34)
def blanc(n): i = Image.open(D + n + '.png').convert('RGBA'); b = Image.new('RGBA', i.size, 'white'); b.alpha_composite(i); return b.convert('RGB')
def planche(out, L, boite, cols):
    I = []
    for n, t in L: q = blanc(n).crop(boite); i = Image.new('RGB', (q.width, q.height + 64), 'white'); i.paste(q, (0, 64)); d = ImageDraw.Draw(i); d.text((24, 16), t, fill='#171717', font=f); I.append(i)
    w, h = I[0].size; r = -(-len(I) // cols); P = Image.new('RGB', (w * cols, h * r), 'white')
    for k, i in enumerate(I): P.paste(i, (k % cols * w, k // cols * h))
    P.save(D + '../' + out, quality=86)
planche('troncon.jpg', [('0', 'Aujourd’hui'), ('1', 'Tronc nu, côté câbles'), ('1-dos', 'Tronc nu, de dos'), ('2-ouvert', 'Tissu, à moitié baissé'), ('2f', 'Tissu sans joncs'), ('3-ouvert', 'Coques écartées')], (180, 0, 940, 840), 3)
planche('nano.jpg', [('n0', 'Aujourd’hui'), ('n1', 'Tronc nu'), ('n2', 'Tissu'), ('n3', 'Plaques')], (270, 0, 850, 840), 4)
for n in ('0', '1', '2', '2f', '3'): i = Image.open(D + n + '.png').convert('RGBA'); i.resize((640, round(640 * i.height / i.width))).save(D + n + '.webp', quality=62)
