import re,geo,numpy as np,manifold3d as m3,sys
# repère paume du modèle (x vers l'arrière) -> repère main : X vers la prise, Z haut
F=np.array([[-1,0,0,0],[0,-1,0,0],[0,0,1,0]],float)
geo.TL=F
from geo import L,coupe,COL,AX
