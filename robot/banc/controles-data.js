const benchChecks = {
 "families": {
  "equilibre": "Équilibre et couples",
  "mouvement": "Mouvement et moteurs",
  "prise": "Prise et contact",
  "ia": "Perception et IA",
  "geometrie": "Géométrie et encombrement",
  "pages": "Pages du site"
 },
 "rows": [
  {
   "id": "banc",
   "family": "equilibre",
   "kind": "calcul",
   "question": "Le banc retrouve-t-il les marges et les couples du simulateur ?",
   "command": "uv run --no-project banc/test_banc.py",
   "state": "ok",
   "seconds": 2,
   "date": "2026-12-26"
  },
  {
   "id": "curseurs",
   "family": "equilibre",
   "kind": "calcul",
   "question": "Les curseurs de la page donnent-ils les mêmes résultats que le banc ?",
   "command": "node banc/test_calcul.cjs",
   "state": "ok",
   "seconds": 3,
   "date": "2026-12-26"
  },
  {
   "id": "feetech",
   "family": "equilibre",
   "kind": "calcul",
   "question": "L'étude des moteurs correspond-elle toujours au simulateur ?",
   "command": "node feetech/check.cjs",
   "state": "ok",
   "seconds": 4,
   "date": "2026-12-26"
  },
  {
   "id": "sante",
   "family": "equilibre",
   "kind": "calcul",
   "question": "La dernière version de Nano s'éloigne-t-elle de ses exigences ?",
   "command": "uv run --no-project banc/sante.py",
   "state": "ok",
   "seconds": 1,
   "date": "2026-12-26"
  },
  {
   "id": "moteurs",
   "family": "mouvement",
   "kind": "simulation",
   "question": "Le résultat tient-il avec un pas de calcul divisé par deux ?",
   "command": "uv run --no-project mujoco/check_forward.py poses.json",
   "state": "ok",
   "seconds": 8,
   "date": "2026-12-26"
  },
  {
   "id": "salon",
   "family": "mouvement",
   "kind": "simulation",
   "question": "Le trajet cuisine-salon donne-t-il toujours le même résultat ?",
   "command": "uv run --no-project mujoco/salon.py",
   "state": "ok",
   "seconds": 1,
   "date": "2026-12-26"
  },
  {
   "id": "effort",
   "family": "prise",
   "kind": "simulation",
   "question": "Peut-on estimer l'effort avec le courant des moteurs ?",
   "command": "uv run --no-project mujoco/effort.py --poses poses.json",
   "state": "ok",
   "seconds": 3,
   "date": "2026-12-26"
  },
  {
   "id": "control",
   "family": "prise",
   "kind": "simulation",
   "question": "La pince sait-elle qu'elle tient, et l'appui sur la vitre reste-t-il régulier ?",
   "command": "uv run --no-project mujoco/control.py --poses poses.json",
   "state": "ok",
   "seconds": 6,
   "date": "2026-12-26"
  },
  {
   "id": "domestic",
   "family": "prise",
   "kind": "simulation",
   "question": "Nano prend-il huit objets du quotidien ?",
   "command": "uv run --no-project mujoco/domestic.py --poses poses.json",
   "state": "ok",
   "seconds": 8,
   "date": "2026-12-26"
  },
  {
   "id": "grip_trials",
   "family": "prise",
   "kind": "simulation",
   "question": "Les réglages de prise tiennent-ils hors des cas choisis ?",
   "command": "uv run --no-project mujoco/grip_trials.py",
   "state": "ok",
   "seconds": 46,
   "date": "2026-12-26"
  },
  {
   "id": "special",
   "family": "prise",
   "kind": "simulation",
   "question": "Anses, verre et linge : que donne la prise ?",
   "command": "uv run --no-project mujoco/special.py",
   "state": "ok",
   "seconds": 15,
   "date": "2026-12-26"
  },
  {
   "id": "fused",
   "family": "prise",
   "kind": "simulation",
   "question": "La caméra du haut confirme-t-elle la levée ?",
   "command": "uv run --no-project mujoco/fused.py",
   "state": "ok",
   "seconds": 24,
   "date": "2026-12-26"
  },
  {
   "id": "recovery",
   "family": "prise",
   "kind": "simulation",
   "question": "Nano peut-il reposer l'objet et recommencer ?",
   "command": "uv run --no-project mujoco/recovery.py",
   "state": "ok",
   "seconds": 74,
   "date": "2026-12-26"
  },
  {
   "id": "adaptive",
   "family": "prise",
   "kind": "simulation",
   "question": "Adapter le geste à l'objet aide-t-il ?",
   "command": "uv run --no-project mujoco/adaptive.py",
   "state": "ok",
   "seconds": 118,
   "date": "2026-12-26"
  },
  {
   "id": "profiles",
   "family": "prise",
   "kind": "simulation",
   "question": "Quelle forme de pince porte le mieux ?",
   "command": "uv run --no-project mujoco/profiles.py",
   "state": "ok",
   "seconds": 388,
   "date": "2026-12-26"
  },
  {
   "id": "motion",
   "family": "prise",
   "kind": "simulation",
   "question": "Les doigts dessinés entrent-ils sans heurter l'objet ?",
   "command": "uv run --no-project mujoco/motion.py",
   "state": "ok",
   "seconds": 84,
   "date": "2026-12-26"
  },
  {
   "id": "a06",
   "family": "prise",
   "kind": "simulation",
   "question": "La pince retenue lève-t-elle et transporte-t-elle ?",
   "command": "uv run --no-project mujoco/a06.py",
   "state": "ok",
   "seconds": 331,
   "date": "2026-12-26"
  },
  {
   "id": "touch",
   "family": "prise",
   "kind": "simulation",
   "question": "L'embout tactile change-t-il la prise ?",
   "command": "uv run --no-project mujoco/test_touch.py",
   "state": "ok",
   "seconds": 112,
   "date": "2026-12-26"
  },
  {
   "id": "reach",
   "family": "ia",
   "kind": "simulation",
   "question": "Le bras atteint-il les 128 cibles ?",
   "command": "uv run --no-project ai/check.py",
   "state": "ok",
   "seconds": 15,
   "date": "2026-12-26"
  },
  {
   "id": "drive",
   "family": "ia",
   "kind": "simulation",
   "question": "Le socle réussit-il les 48 trajets ?",
   "command": "uv run --no-project ai/check_drive.py",
   "state": "ok",
   "seconds": 87,
   "date": "2026-12-26"
  },
  {
   "id": "rollers",
   "family": "ia",
   "kind": "simulation",
   "question": "Les roues à galets passent-elles tapis et seuils ?",
   "command": "uv run --no-project ai/check_rollers.py",
   "state": "ok",
   "seconds": 23,
   "date": "2026-12-26"
  },
  {
   "id": "vision",
   "family": "ia",
   "kind": "simulation",
   "question": "La caméra suffit-elle à trouver la cible ?",
   "command": "uv run --no-project ai/check_vision.py",
   "state": "ok",
   "seconds": 30,
   "date": "2026-12-26"
  },
  {
   "id": "perception",
   "family": "ia",
   "kind": "simulation",
   "question": "Nano évite-t-il un obstacle imprévu ?",
   "command": "node ai/test_perception.cjs",
   "state": "ok",
   "seconds": 9,
   "date": "2026-12-26"
  },
  {
   "id": "home",
   "family": "ia",
   "kind": "simulation",
   "question": "Traverse-t-il l'appartement et s'arrête-t-il au bord d'une marche ?",
   "command": "node ai/test_home.cjs",
   "state": "ok",
   "seconds": 54,
   "date": "2026-12-26"
  },
  {
   "id": "memory",
   "family": "ia",
   "kind": "simulation",
   "question": "La carte fait-elle gagner du temps ?",
   "command": "node ai/test_memory.cjs",
   "state": "ok",
   "seconds": 43,
   "date": "2026-12-26"
  },
  {
   "id": "fusion",
   "family": "ia",
   "kind": "simulation",
   "question": "La carte 3D montre-t-elle ce qui gêne le passage ?",
   "command": "node ai/test_fusion.cjs",
   "state": "ok",
   "seconds": 8,
   "date": "2026-12-26"
  },
  {
   "id": "discovery",
   "family": "ia",
   "kind": "simulation",
   "question": "Nano explore-t-il sans carte de départ ?",
   "command": "node ai/test_fusion.cjs --discovery",
   "state": "ok",
   "seconds": 13,
   "date": "2026-12-26"
  },
  {
   "id": "pieces",
   "family": "geometrie",
   "kind": "calcul",
   "question": "S1, S2 et S3 sont-elles des pièces fermées, d'un seul tenant ?",
   "command": "uv run --no-project banc/pieces.py",
   "state": "ok",
   "seconds": 3,
   "date": "2026-12-26"
  },
  {
   "id": "cables",
   "family": "geometrie",
   "kind": "calcul",
   "question": "Les câbles gardent-ils un rayon de pliage suffisant ?",
   "command": "node banc/cables.cjs",
   "state": "echec",
   "seconds": 9,
   "date": "2026-12-26"
  },
  {
   "id": "pince_cad",
   "family": "geometrie",
   "kind": "calcul",
   "question": "La pince s'ouvre-t-elle sans se toucher ?",
   "command": "uv run --no-project --python 3.13 --with numpy --with scipy --with shapely --with trimesh --with scikit-image --with numba --with mapbox-earcut --with manifold3d python check_gripper.py",
   "state": "ok",
   "seconds": 7,
   "date": "2026-12-26"
  },
  {
   "id": "pince",
   "family": "geometrie",
   "kind": "calcul",
   "question": "La nouvelle pince tient-elle les objets de 8 à 75 mm sans casser ?",
   "command": "uv run --no-project --python 3.13 --with numpy --with scipy --with shapely --with trimesh --with scikit-image --with numba --with mapbox-earcut --with manifold3d --with scikit-image --with pyamg --with networkx python 3d-builds/pince/source/controle.py",
   "state": "ok",
   "seconds": 18,
   "date": "2026-12-26"
  },
  {
   "id": "recharge",
   "family": "equilibre",
   "kind": "calcul",
   "question": "La recharge sans contact tient-elle ses cibles de chaleur et de durée ?",
   "command": "uv run --no-project 3d-builds/recharge/source/etude.py",
   "state": "ok",
   "seconds": 91,
   "date": "2026-12-26"
  },
  {
   "id": "station",
   "family": "geometrie",
   "kind": "calcul",
   "question": "La station et son récepteur entrent-ils dans Nano sans rien toucher ?",
   "command": "uv run --no-project 3d-builds/recharge/source/place.py",
   "state": "ok",
   "seconds": 6,
   "date": "2026-12-26"
  },
  {
   "id": "socle_chaud",
   "family": "equilibre",
   "kind": "calcul",
   "question": "Le socle reste-t-il assez froid sans ventilateur ?",
   "command": "uv run --no-project 3d-builds/thermique-cablage/source/thermique.py",
   "state": "ok",
   "seconds": 28,
   "date": "2026-12-26"
  },
  {
   "id": "socle_marge",
   "family": "equilibre",
   "kind": "calcul",
   "question": "Nano garde-t-il ses marges avec l'électronique à sa vraie place ?",
   "command": "uv run --no-project 3d-builds/thermique-cablage/source/equilibre.py",
   "state": "ok",
   "seconds": 2,
   "date": "2026-12-26"
  },
  {
   "id": "montage",
   "family": "geometrie",
   "kind": "calcul",
   "question": "Nano se monte-t-il et se répare-t-il, pièce par pièce, du socle au bras ?",
   "command": "uv run --no-project 3d-builds/montage/source/controle.py",
   "state": "ok",
   "seconds": 608,
   "date": "2026-12-26"
  },
  {
   "id": "scans",
   "family": "geometrie",
   "kind": "calcul",
   "question": "Le LiDAR tient-il dans le socle aux neuf positions ?",
   "command": "uv run --no-project --python 3.13 --with numpy --with scipy --with shapely --with trimesh --with cadquery==2.7.0 --with networkx --with rtree python socle/check_scans.py",
   "state": "ok",
   "seconds": 34,
   "date": "2026-12-26"
  },
  {
   "id": "p_simulateur",
   "family": "pages",
   "kind": "page",
   "question": "Le simulateur rejoue-t-il les seize trajets ?",
   "command": "node mujoco/test.cjs",
   "state": "ok",
   "seconds": 19,
   "date": "2026-12-26"
  },
  {
   "id": "p_effort",
   "family": "pages",
   "kind": "page",
   "question": "La page Efforts virtuels s'affiche-t-elle avec les bons chiffres ?",
   "command": "node mujoco/test_effort.cjs",
   "state": "ok",
   "seconds": 13,
   "date": "2026-12-26"
  },
  {
   "id": "p_control",
   "family": "pages",
   "kind": "page",
   "question": "La page Prise et appui s'affiche-t-elle avec les bons chiffres ?",
   "command": "node mujoco/test_control.cjs",
   "state": "ok",
   "seconds": 7,
   "date": "2026-12-26"
  },
  {
   "id": "p_domestic",
   "family": "pages",
   "kind": "page",
   "question": "La page Approche et objets s'affiche-t-elle avec les bons chiffres ?",
   "command": "node mujoco/test_domestic.cjs",
   "state": "ok",
   "seconds": 34,
   "date": "2026-12-26"
  },
  {
   "id": "p_special",
   "family": "pages",
   "kind": "page",
   "question": "La page Prises spéciales s'affiche-t-elle avec les bons chiffres ?",
   "command": "node mujoco/test_special.cjs",
   "state": "ok",
   "seconds": 33,
   "date": "2026-12-26"
  },
  {
   "id": "p_recovery",
   "family": "pages",
   "kind": "page",
   "question": "La page Reprise automatique s'affiche-t-elle avec les bons chiffres ?",
   "command": "node mujoco/test_recovery.cjs",
   "state": "ok",
   "seconds": 7,
   "date": "2026-12-26"
  },
  {
   "id": "p_adaptive",
   "family": "pages",
   "kind": "page",
   "question": "La page Prise par objet s'affiche-t-elle avec les bons chiffres ?",
   "command": "node mujoco/test_adaptive.cjs",
   "state": "ok",
   "seconds": 6,
   "date": "2026-12-26"
  },
  {
   "id": "p_motion",
   "family": "pages",
   "kind": "page",
   "question": "La page Geste complet s'affiche-t-elle avec les bons chiffres ?",
   "command": "node mujoco/test_motion.cjs",
   "state": "ok",
   "seconds": 18,
   "date": "2026-12-26"
  },
  {
   "id": "p_profiles",
   "family": "pages",
   "kind": "page",
   "question": "La page Profils de pince s'affiche-t-elle avec les bons chiffres ?",
   "command": "node mujoco/test_profiles.cjs",
   "state": "ok",
   "seconds": 4,
   "date": "2026-12-26"
  },
  {
   "id": "p_a06",
   "family": "pages",
   "kind": "page",
   "question": "La page Pince A06 s'affiche-t-elle avec les bons chiffres ?",
   "command": "node mujoco/test_a06.cjs",
   "state": "ok",
   "seconds": 2,
   "date": "2026-12-26"
  },
  {
   "id": "p_reach",
   "family": "pages",
   "kind": "page",
   "question": "La page Atteindre une cible fonctionne-t-elle ?",
   "command": "node ai/test.cjs",
   "state": "ok",
   "seconds": 3,
   "date": "2026-12-26"
  },
  {
   "id": "p_vision",
   "family": "pages",
   "kind": "page",
   "question": "La page Caméra RGB-D fonctionne-t-elle ?",
   "command": "node ai/test_vision.cjs",
   "state": "ok",
   "seconds": 10,
   "date": "2026-12-26"
  },
  {
   "id": "p_drive",
   "family": "pages",
   "kind": "page",
   "question": "La page Se déplacer retrouve-t-elle MuJoCo ?",
   "command": "node ai/test_drive.cjs",
   "state": "ok",
   "seconds": 7,
   "date": "2026-12-26"
  },
  {
   "id": "p_rollers",
   "family": "pages",
   "kind": "page",
   "question": "La page Roues et contacts fonctionne-t-elle ?",
   "command": "node ai/test_rollers.cjs",
   "state": "ok",
   "seconds": 5,
   "date": "2026-12-26"
  },
  {
   "id": "p_jumeau",
   "family": "pages",
   "kind": "page",
   "question": "Le jumeau numérique et le menu de toutes les pages fonctionnent-ils ?",
   "command": "node jumeau/test.cjs",
   "state": "ok",
   "seconds": 38,
   "date": "2026-12-26"
  },
  {
   "id": "p_banc",
   "family": "pages",
   "kind": "page",
   "question": "La page du banc fonctionne-t-elle ?",
   "command": "node banc/test_page.cjs",
   "state": "ok",
   "seconds": 10,
   "date": "2026-12-26"
  }
 ]
};
