"""The tool against a beam with a known answer: 80 x 10 x 8 mm, solid, clamped, 20 N at the end."""
import ef,manifold3d as m3
b=m3.Manifold.cube([80,10,8]);I=10*8**3/12;fl=20*80**3/(3*ef.EP*I);si=20*80*4/I
r=ef.calc(b,.8,1.26,100,(0,0,1),[(lambda P:P[:,0]<.5,(0,1,2))],[(lambda P:P[:,0]>79.5,(0,0,20))],ignore=lambda c:c[:,0]<8)
print('attendu : flèche %.2f mm, contrainte à x=8 %.1f MPa'%(fl,si*72/80))
