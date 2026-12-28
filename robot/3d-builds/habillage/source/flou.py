"""Frosted guide, very blurred: no line any more, only a glow. usage: flou.py <shape.png> <strand.png> <out.png> [r,g,b of the heart]"""
import sys,numpy as np
from PIL import Image
from scipy import ndimage as N
a,b=[np.asarray(Image.open(p).convert('RGB'),float)/255 for p in sys.argv[1:3]];o=np.array([float(x) for x in sys.argv[4].split(',')]) if len(sys.argv)>4 else np.array([1.,.52,.24])
m=(np.clip((b[...,0]-b[...,2])/.55,0,1)>.3)*1.;L=np.clip(1.25*N.gaussian_filter(m,12)+.75*N.gaussian_filter(m,20),0,.72)[...,None]
fente=(a.max(2)-a.min(2)>.25)[...,None]                                    # the gaps and the red button stay as they are
robot=N.gaussian_filter(((np.abs(a-np.array([246,246,247])/255).sum(2)>.035)&(a.mean(2)>.6)).astype(float),1.2)[...,None]*(1-fente)
Image.fromarray((np.clip(a*(1-L*robot)+o*L*robot,0,1)*255).astype(np.uint8)).save(sys.argv[3])
