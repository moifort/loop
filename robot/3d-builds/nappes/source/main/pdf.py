import fitz
d=fitz.open('dl/cam.pdf')
for i,p in enumerate(d):
    t=' '.join(p.get_text().split()); print(i,t[:900])
    p.get_pixmap(dpi=80).save(f'dl/p{i}.png')
