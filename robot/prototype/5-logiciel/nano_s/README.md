# nano_s

Le pilote de Nano S pour LeRobot 0.7.1, ses outils et un faux robot. Le premier démarrage est dans `GUIDE.md`, à côté de ce dossier.

| Fichier | Ce qu'il fait |
|---|---|
| `nano_s/config.py` | tout ce qui décrit Nano : moteurs, limites, vitesses, seuils. Le seul à modifier |
| `nano_s/pilote.py` | la boucle à 50 Hz : lire, surveiller, avancer |
| `nano_s/garde.py` | le service qui coupe les roues quand le pilote meurt ou se fige |
| `nano_s/outils.py` | les commandes `nano-s`, `nano-check`, `nano-ids`, `nano-calibrer` |
| `nano_s/banc.py` | `nano-check --banc` et `nano-bouge` : des moteurs sur la carte du banc, sans Pi ni calibration |
| `nano_s/essai_servo.py`, `essai_levier.py` | les essais d'un moteur seul |
| `nano_s/hote.py`, `robot.py` | le réseau et LeRobot |
| `nano_s/virtuel/` | le faux robot : protocole Feetech octet par octet, corps MuJoCo |
| `installe.sh` | prépare le Raspberry Pi 5 |

Essais, sur le Mac : `uv sync --extra ordinateur`, puis `uv run pytest`. Ils jouent en temps réel : compter une demi-heure sur une machine libre, davantage si elle est chargée. **Un essai raté** : rejoue-le seul, rien d'autre ne tournant, `uv run pytest tests/test_pannes.py -k son_nom`. S'il passe, la machine était trop lente. S'il rate encore, attends que la machine soit libre (`uptime` sous 8) et rejoue-le. S'il rate toujours, c'est un vrai défaut : ne mets pas ce code sur Nano. Seule exception connue : `test_axe_bloque_net[j2-sans_plafond]`, un contre-essai qui rate environ une fois sur cinq.
