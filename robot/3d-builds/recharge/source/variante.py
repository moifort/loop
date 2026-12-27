"""Writes the CAD project of the recessed version: station/project, its parts replaced by station/encastree, its texts changed below.

python3 3d-builds/recharge/source/variante.py DEST
"""
import json
from pathlib import Path
import shutil
import sys

STATION = Path(__file__).resolve().parent.parent / "station"
TEXTES = {
    "main.asm.txt": [
        ('assembly "Station de recharge de Nano"', 'assembly "Station de recharge de Nano, bobine encastrée"'),
        ('  use bobine_receptrice = part("bobine_receptrice.part")\n', '  use bobine_receptrice = part("bobine_receptrice.part")\n  use ecran = part("ecran.part")\n'),
        ("  joint pose_support_recepteur", "  joint pose_ecran = fixed(bac_recepteur.o, ecran.o, same_way: true)\n  joint pose_support_recepteur"),
        ("Le plancher, le lest et le berceau gagnent les trous du récepteur, sept en tout", "Le plancher gagne une fenêtre et quatre trous, le lest et le berceau le passage des fils"),
    ],
    "build_it.tab.txt": [
        ("Percer le plancher, le lest et le berceau", "Préparer le plancher, le lest et le berceau"),
        ("Un trou de 16 mm traverse l’aluminium et les trois tôles d’acier. 12,5 mm dans le fond du berceau. Quatre M3 taraudées dans le plancher.\\nÀ ajouter au plan de découpe avant de commander.",
         "Une fenêtre de 134 mm et une fente de 12 mm dans l’aluminium seul, au laser. Un trou de 16 mm dans les trois tôles d’acier, 12,5 mm dans le fond du berceau.\\nQuatre M3 taraudées dans le plancher. Ébavurer la fenêtre et la fente : les fils de la bobine passent à 2 mm du bord. Garder la chute : elle rebouche la fenêtre si l’essai 13 échoue."),
        ("Il protège les fils du bord des tôles. Le fond du berceau le retient.", "Il protège les fils du bord de l’acier. La fente du plancher le porte, le fond du berceau le retient."),
        ("Poser la bobine de Nano", "Poser la bobine de Nano dans la fenêtre"),
        ("La ferrite contre le plancher, le cuivre vers le sol.\\nFaire monter les deux fils par le trou, entre la batterie et la barre, puis visser le bac. Quatre M3 × 10.",
         "Coller la feuille d’aluminium sous le lest, puis la bobine dessus : la ferrite contre la feuille, le cuivre vers le sol.\\nFaire monter les deux fils par la fente, entre la batterie et la barre, puis visser la peau. Quatre M3 × 6."),
        ('    {\n     "add": "bobine_receptrice",', '    {\n     "add": "ecran",\n     "on": "plancher",\n     "from": "-z"\n    },\n    {\n     "add": "bobine_receptrice",'),
        ("12 mm libres entre les deux", "16 mm libres entre les deux"),
    ],
    "try_it.tab.txt": [('   "passe_fil",\n', '   "passe_fil",\n   "ecran",\n'), ('   "passe_fil": [],\n', '   "passe_fil": [],\n   "ecran": [],\n')],
}


def ecrit(dest):
    dest = Path(dest); shutil.copytree(STATION / "project", dest, dirs_exist_ok=True)
    for f in (STATION / "encastree").glob("*.part.txt"): shutil.copy(f, dest)
    for f, T in TEXTES.items():
        t = (STATION / "project" / f).read_text()
        for a, b in T: assert t.count(a) == 1, (f, a); t = t.replace(a, b)
        (dest / f).write_text(t)
    d = json.loads((dest / "design.json").read_text()); d["title"] = "Station de recharge de Nano, bobine encastrée"; d.pop("safetyCheck", None); (dest / "design.json").write_text(json.dumps(d, ensure_ascii=False))
    (dest / "change.json").write_text(json.dumps({"title": "Bobine encastrée dans le plancher", "reason": "La bosse sous Nano passe de 6,5 à 3 mm. Variante, à choisir après l’essai 13."}, ensure_ascii=False))


if __name__ == "__main__": ecrit(sys.argv[1])
