"""Every command that GUIDE.md asks to type exists, with the options and the values it is given there."""
import re
import shlex
import subprocess
import sys
import tomllib
from pathlib import Path

import pytest

PAQUET = Path(__file__).parents[1]
GUIDE = (PAQUET.parent / "GUIDE.md").read_text()
COMMANDES = tomllib.loads((PAQUET / "pyproject.toml").read_text())["project"]["scripts"]


def citees(texte):
    """What stands between backquotes or on a line of a block, from `nano-` to the end or to the comment."""
    lignes = [bout for bloc in re.findall(r"```bash\n(.*?)```", texte, re.S) for bout in bloc.replace("\\\n", " ").splitlines()]
    lignes += re.findall(r"`([^`\n]+)`", re.sub(r"```.*?```", "", texte, flags=re.S))
    bouts = [b.split("#")[0].strip() for ligne in lignes for b in ligne.split("&&")]
    return sorted({b for b in bouts if re.match(r"nano-\w", b)})


def faux(ligne):
    """What is wrong with a command line, or ""."""
    nom, *mots = shlex.split(ligne)
    if nom not in COMMANDES:
        return f"{nom} n’existe pas"
    module, fonction = COMMANDES[nom].split(":")
    aide = subprocess.run([sys.executable, "-c", f"import sys; from {module} import {fonction} as f; sys.argv = ['{nom}', '--help']; f()"], capture_output=True, text=True, timeout=60).stdout
    connus = set(re.findall(r"--?[\w-]+|\w+", aide))
    inconnus = [m for m in mots if m not in connus and not re.fullmatch(r"[\d.]+|j[1-7]|nano\.local", m)]
    return f"{nom} ne connaît pas {inconnus}" if inconnus else ""


def test_le_guide_cite_assez_de_commandes():
    assert len(citees(GUIDE)) >= 12 and {c.split()[0] for c in citees(GUIDE)} == COMMANDES.keys()


@pytest.mark.parametrize("ligne", citees(GUIDE))
def test_la_commande_existe(ligne):
    assert not faux(ligne)


@pytest.mark.parametrize("ligne", ["nano-virtuel", "nano-check --arret", "nano-s --commande volant"])
def test_contre_essai_une_vieille_commande(ligne):
    assert faux(ligne)


def test_le_guide_parle_des_essais_et_de_la_base():
    assert all(e in GUIDE for e in ("**E2**", "**E3**", "**E9**", "**E10**", "65 mm", "12 mm", "0,2°", "--extra ordinateur"))
    assert "roues continuent" not in GUIDE


def test_installe_lie_chaque_commande():
    texte = (PAQUET / "installe.sh").read_text()
    liees = re.search(r"for c in ([^;]+);", texte)[1].split()
    assert set(liees) == COMMANDES.keys() and "nano" not in liees and "--extra pi" in texte


def test_la_version_de_lerobot_est_figee():
    """The guide names the one it was tried with; pyproject.toml asks for that one, uv.lock holds it, and it is what runs here."""
    from importlib.metadata import version

    dite = re.search(r"\*\*LeRobot ([\d.]+)\*\*", GUIDE)[1]
    verrou = {p["name"]: p["version"] for p in tomllib.loads((PAQUET / "uv.lock").read_text())["package"]}
    assert dite == version("lerobot") == verrou["lerobot"] and f"]=={dite}" in (PAQUET / "pyproject.toml").read_text()


def test_le_guide_ne_cite_aucun_dossier_interne():
    assert not re.search(r"\b(0\d|1\d)-[a-z]|agents/", GUIDE)
    assert all(d in GUIDE for d in ("../6-essais/PLAN.md", "../3-cablage/MISE-EN-ROUTE.md", "../4-montage/NOTICE.md"))
