"""pages of a pdf as pictures: uv run -q --no-project --with pymupdf python pdf_images.py file.pdf out-folder dpi pages..."""
import sys, os, pymupdf
d = pymupdf.open(sys.argv[1]); o = sys.argv[2]; os.makedirs(o, exist_ok=True); L = [int(x) for x in sys.argv[4:]] or range(1, len(d) + 1); print(len(d), 'pages')
for i in L: d[i - 1].get_pixmap(dpi=int(sys.argv[3])).save(f'{o}/p{i:02d}.png')
