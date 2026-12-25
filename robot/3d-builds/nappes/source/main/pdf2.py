import pymupdf
d=pymupdf.open('dl/case.pdf')
for i,p in enumerate(d):
    print(i,' '.join(p.get_text().split())[150:900]); p.get_pixmap(dpi=90).save(f'dl/c{i}.png')
