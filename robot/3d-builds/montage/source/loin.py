"""Second, coarse grid: the robot's arm, S2, the head... whatever the forearm could hit away from the work zone. -> loin.npz (4 mm)"""
import scene as sc; from scene import *
sc.H = 4.; sc.LO = np.array([-140., -260, -360]); sc.N = np.array([140, 130, 170])
if __name__ == '__main__':
    from commun import M_, Q0, uses, bbx; from scipy.ndimage import distance_transform_edt as edt
    bb = (*sc.LO, *(sc.LO + sc.N * sc.H)); V = None
    for n in uses:
        if n.startswith(('coque', 'cables_j', 'gaine', 's3', 'tiroir_gemini', 'camera_scene', 'vis_tiroir', 'hub', 'support_hub', 'vis_hub', 'cables_s3', 'couvercle_s3')): continue
        k = M_(n, Q0).transform(LOC)
        if not k.is_empty() and bbx(k.bounding_box(), bb): o = sc.occ(k); V = o if V is None else V | o; print(n, end=' ')
    np.savez_compressed('loin.npz', F=((edt(~V) - .5) * ~V - (edt(V) - .5) * V).astype(np.float32) * sc.H); print(V.mean())
