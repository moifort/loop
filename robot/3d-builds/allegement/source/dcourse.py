import re,glob
C='../ctl/'
def rd(v):
    R={}
    for j in range(1,8):
        for l in open(f'{C}course-{v}-j{j}.txt'):
            m=re.match(r'\s+(\w+) (\w+) (\d+) positions, max ([\d.]+) à (\S+)°, min [\d.]+ (.*)',l)
            if m:R[f'j{j}',m[1],m[2]]=(float(m[4]),m[5],m[6])
    return R
a,b=rd('live'),rd('neuf')
for k,v in sorted(b.items(),key=lambda t:-(t[1][0]-a.get(t[0],(0,))[0])):
    d=v[0]-a.get(k,(0,))[0]
    if d>.5:print('+',k,a.get(k,(0,))[0],'->',v)
print('disparus',[(k,a[k][0]) for k in a if k not in b and a[k][0]>1])
