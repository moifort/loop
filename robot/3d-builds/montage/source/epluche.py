"""Peels a group of parts layer by layer: at each round, every screw a driver reaches comes out, then every rigid part that has a straight way out.
What is left at the end is locked: something must change. ./run.sh epluche.py ZONE"""
import sys, time; from atelier import *
Z = dict(
 cassette_avant=['cassette_avant', 'moteur_avant.*', 'essieu_avant.*', 'roue_avant.*', 'palier_avant.*', 'arret_urgence', 'lien_avant', 'cable_roues_avant'],
 cassette_arriere=['cassette_arriere', 'moteur_arriere.*', 'essieu_arriere.*', 'roue_arriere.*', 'palier_arriere.*', 'lidar', 'adaptateur_lidar', 'lien_arriere', 'cable_roues_arriere'],
 socle=['chassis', 'lest', 'equerre.*', 'cassette.*', 'palier.*', 'moteur_(av|ar).*', 'essieu.*', 'roue_.*', 'arret_urgence', 'lidar', 'adaptateur_lidar', 'support_(av|ar).*', 'vis_carrosserie', 'prise_charge', 'mur_froid', 'joint_mur', 'pads_mur', 'convertisseur.*', 'platine', 'porte_fusibles', 'relais', 'borne_moins', 'cartes_servo', 'cadre_pi', 'bloc_puce', 'calculateur', 'vis_mur', 'berceau_batterie', 'plots_moteurs', 'attaches_cables', 'visserie_socle', 'batterie', 'sangles', 'prise_pied_fixe'],
 s1=['s1_.*', 'vis_s1', 'couvercle_j1', 'mecanisme_j1', 'moteur_j1', 'prise_s1', 'moyeu_j1', 'vis_j1s2', 'index_j1', 'prises_j1', 'poignee_j1', 'axes_pied', 'boutons_pied', 'equerre.*', 'prise_pied.*', 's2_1'],
 s2=['s2_.*', 'vis_s2', 'couvercle_j2', 'mecanisme_j2', 'moteur_j2', 'prise_s2', 'moyeu_j2', 'vis_j2s3', 'index_j2', 'prises_j2', 'poignee_j2', 's3_1', 'moyeu_j1'],
 s3=['s3_.*', 'vis_s3', 'axe_j3', 'mecanisme_j3', 'capot_j3', 'butee_j3', 'roulement_j3', 'couvercle_s3', 'tiroir_gemini', 'vis_tiroir', 'vis_tambours_s3', 'camera_scene', 'support_hub', 'hub_usb', 'vis_hub', 'bras', 'embase_j3', 'pivot_j3', 'vis_tambours_bras', 'moteur_j3', 'moyeu_j2'],
 bras=['bras', 'bras_2', 'vis_bras', 'embase_j3', 'pivot_j3', 'couvercles_bras', 'vis_tambours_bras', 'moteur_j3', 'moteur_j4', 'avant_bras', 'capot_j4', 'vis_tambours_avant_bras', 'axe_j3', 'mecanisme_j3', 'capot_j3', 's3_2', 'vis_tambours_s3', 'roulement_j3', 'butee_j3'],
 avant_bras=['avant_bras', 'avant_bras_2', 'vis_avant_bras', 'capot_j4', 'couvercles_avant_bras', 'vis_tambours_avant_bras', 'moteur_j4', 'bras_2', 'moteur_j5', 'poignet', 'capot_j5', 'visserie_poignet'],
 main=['moteur_j5', 'poignet', 'capot_j5', 'visserie_poignet', 'moteur_j6', 'paume', 'gant_fixe', 'camera_prise', 'prise_camera', 'tiroir_camera', 'visserie_paume', 'moteur_j7', 'doigt', 'gant_mobile', 'visserie_doigt', 'avant_bras_2'])
def epluche(E, dire=print):
    tour = 0
    while E.n and tour < 14:
        tour += 1; V = [n for n in E.n if est_vis(n)]; ok = []; ko = {}
        for n in V:
            v = vis_de(E, n)
            if not v: ok.append(n); continue
            a = acces(E, v[0]); (ok.append(n) if a['ok'] and a.get('vis_sort') is not False else ko.__setitem__(n, a.get('gene', a)))
        if ok: dire(f'  tour {tour} vis ôtées : {" ".join(ok)}'); E = E.moins(ok); 
        P = []; B = {}
        for n in [n for n in E.n if not est_vis(n) and not est_souple(n)]:
            r = chemin(E, [n]); (P.append((n, r)) if r['ok'] else B.__setitem__(n, r))
        for n, r in P: dire(f'  tour {tour} {n} : ' + ' puis '.join(f'{NOMD(np.array(d))} {t:.0f}' for d, t in r['chemin']))
        if not P and not ok:
            for n, a in ko.items(): dire(f'  VIS CACHÉE {n} : {a}')
            for n, r in B.items(): dire(f'  BLOQUÉ {n} : {r.get("bloque") or r["presque"]}'[:420])
            break
        E = E.moins([n for n, _ in P]) if P else E
        if len([n for n in E.n if not est_souple(n)]) < 2: break
    return E
if __name__ == '__main__':
    t = time.time(); z = sys.argv[1]; print(z); epluche(Etat(Z[z])); print(f'  {time.time() - t:.0f} s')
