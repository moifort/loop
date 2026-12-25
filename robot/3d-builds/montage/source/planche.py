"""planche.py out.png columns x0,y0,x1,y1 images... : crops pictures and puts them side by side"""
import sys; from PIL import Image
o, n, b, *F = sys.argv[1:]; n = int(n); b = tuple(map(int, b.split(','))); L = [Image.open(f).convert('RGB').crop(b) for f in F]; w, h = L[0].size; I = Image.new('RGB', (w * n, h * -(-len(L) // n)), 'white')
for i, x in enumerate(L): I.paste(x, (i % n * w, i // n * h))
I.save(o)
