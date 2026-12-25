import base64,io,trimesh,sys,glob,os
B=os.path.dirname(os.path.abspath(__file__))+'/base34/'
def L(n):
    m=trimesh.load_mesh(io.BytesIO(base64.b64decode(open(B+n+'.stl.txt').read())),file_type='stl');m.merge_vertices();return m
if __name__=='__main__':
    for f in sorted(glob.glob(B+'*.stl.txt')):
        n=os.path.basename(f)[:-8]
        if 'cables_j' in n and '_0_' not in n: continue
        m=L(n);print(f'{n:28}',m.bounds.round(1).tolist(),'corps',m.body_count,'vol cm3',round(abs(m.volume)/1e3,1))
