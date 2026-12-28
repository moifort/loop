"""Sharp orange line laid on the white shape. usage: net.py <shape.png> <strand.png> <out.png>"""
import sys,numpy as np
from PIL import Image
a,b=[np.asarray(Image.open(p).convert('RGB'),float) for p in sys.argv[1:3]];m=np.clip((b[...,0]-b[...,2])/140,0,1)[...,None]
Image.fromarray((a*(1-m)+np.array([255,96,32])*m).astype(np.uint8)).save(sys.argv[3])
