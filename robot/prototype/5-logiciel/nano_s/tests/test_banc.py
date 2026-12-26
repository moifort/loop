"""Before the assembly: a few motors on one adapter, no button, no guardian of the wheels, no calibration."""
import math
import os
import re
import signal
import subprocess
import sys
import time

import pytest
from test_outils import Personne, atelier  # noqa: F401

from nano_s import banc, broches, outils
from nano_s.config import AXES, ROUES
from nano_s.moteurs import NanoErreur
from nano_s.origine import Fichier


@pytest.fixture
def carte(atelier, monkeypatch):  # noqa: F811
    """A Mac, one adapter with the motors named, 12 V on it. Any wire of the Raspberry Pi that is asked for is a mistake."""
    n = atelier()
    n.table = True
    monkeypatch.setattr(broches, "sur_le_pi", lambda: False)
    monkeypatch.setattr(banc, "sur_le_pi", lambda: False)

    def brancher(*noms):
        n.bus["roues"].debrancher()
        n.bus["bras"].servos = [n.servos[j] for j in noms]
        n.avancer()
        return n

    yield brancher
    n.bus["roues"].brancher()


@pytest.mark.parametrize(("branches", "demandes", "dit", "code"), [
    (ROUES, [], "4 moteurs vus sur 4 attendus.", 0),
    (["j3", "j4", "j5", "j6", "j7"], ["J3", "j4", "J5", "j6", "j7"], "5 moteurs vus sur 5 attendus.", 0),
    (["j1"], ["J1"], "1 moteur vu sur 1 attendu.", 0),
    (["roue_avg", "roue_avd"], ["roue_avg", "roue_avd"], "2 moteurs vus sur 2 attendus.", 0),
    (["j3", "j5", "j6", "j7"], [], "4 moteurs vus sur 7 attendus.", 1),
    ([], ["j1"], "0 moteur vu sur 1 attendu.", 1),
])  # fmt: skip
def test_check_banc_compte_les_moteurs(carte, capsys, branches, demandes, dit, code):
    carte(*branches)
    assert outils.check(["--banc", *demandes], None) == code  # nobody is asked anything
    lignes = capsys.readouterr().out.splitlines()
    assert lignes[-1] == dit, lignes
    if len(branches) == 4 and code:
        assert any("J4 (coude) ne répond pas (numéro 4)" in x for x in lignes)


@pytest.mark.parametrize("etape", ["sans bras", "bras muet", "bras calibre", "tout muet"])
def test_check_sans_le_bras(atelier, monkeypatch, capsys, etape):  # noqa: F811
    """Bag 6 of the notice: the base alone is normal. Once the arm is calibrated, or when nothing answers, it is a fault."""
    n = atelier()
    if etape == "bras calibre":
        Fichier().ecrire(n.calibration())
    if etape in ("bras muet", "tout muet"):
        n.bus["bras"].servos = []
    else:
        n.bus["bras"].debrancher()
        monkeypatch.setattr(n.bus["bras"], "brancher", lambda: None)
    if etape == "tout muet":
        n.bus["roues"].servos = []
    code, dit = outils.check([], Personne(n)), capsys.readouterr().out
    if etape in ("sans bras", "bras muet"):
        assert "! aucun moteur du bras vu → normal tant que le bras n’est pas branché" in dit and "✗ la carte du bras" not in dit
        assert dit.endswith("4 moteurs vus sur 11 attendus.\n") and "Nano va bien" not in dit
    else:
        assert code == 1 and "normal tant que" not in dit


def test_check_banc_nomme_le_doublon_et_le_moteur_sans_protection(carte, capsys):
    n = carte("j4", "j5")
    n.servos["j5"].ecrire("id", 4)
    assert outils.check(["--banc", "j4", "j5"], None) == 1
    assert "deux moteurs portent le numéro 4" in capsys.readouterr().out
    n.servos["j5"].ecrire("id", 5), n.servos["j4"].ecrire("protection_current", 0)
    assert outils.check(["--banc", "j4", "j5"], None) == 1
    dit = capsys.readouterr().out
    assert "J4 (coude) n’est plus protégé" in dit and dit.endswith("2 moteurs vus sur 2 attendus.\n")
    n.bus["bras"].servos = [n.servos["j4"]]
    outils.donner_id("j4", [n.ports["bras"]])  # what the message says to do
    assert n.servos["j4"].lire("protection_current") == 511 and n.servos["j4"].lire("unloading_condition") & 40 == 40


def test_sur_le_mac_check_dit_ou_se_taper(monkeypatch):
    monkeypatch.delenv("NANO_DEV", raising=False)
    monkeypatch.setattr(broches, "sur_le_pi", lambda: False)
    with pytest.raises(SystemExit, match="ssh nano@nano.local.*nano-check --banc"):
        outils.check([], lambda q: "")


@pytest.mark.parametrize("allure", [0.3, 0.6])
def test_bouger_un_axe_sans_calibration(carte, capsys, allure):
    """To both sides, stopped dead half way, never faster than asked, then let go. No calibration is written."""
    n, vus = carte("j4", "j5"), []
    n.corps.tenus = set(AXES)  # held by hand, until the motor holds
    vrai = n.corps.etape
    n.corps.etape = lambda *a: vus.append((n.angles["j4"], n.servos["j4"].lire("present_velocity") * 360 / 4096)) or vrai(*a)
    depart, questions = n.angles["j4"], []
    banc.bouger(["J4", "--allure", str(allure), "--degres", "15"], lambda q: questions.append(q) or setattr(n.corps, "tenus", set(AXES)) or "")
    angles, vitesses = zip(*vus, strict=True)
    assert max(angles) - depart > 13 and depart - min(angles) > 13 and abs(n.angles["j4"] - depart) < 3
    assert 0.6 * allure * AXES["j4"].vitesse < max(map(abs, vitesses)) < 1.4 * allure * AXES["j4"].vitesse
    assert re.search(r"✓ J4 \(coude\), 15° dans chaque sens, arrêts nets : 1\d,\d V \(moins de 14\) et \d,\d A \(4,0 au plus\)", capsys.readouterr().out) and len(questions) == 2
    assert not any(s.lire("torque_enable") for s in n.servos.values()) and not Fichier().lire()


def test_bouger_dit_ce_qui_bloque(carte):
    n = carte("j5")
    n.corps.tenus = set(AXES)
    n.corps.bloques["j5"] = float(n.corps.d.qpos[4])
    with pytest.raises(SystemExit, match=r"J5 \(poignet\) (s’arrête à|signale)"):
        banc.bouger(["j5", "--allure", "0.6"], lambda q: "")


def test_bouger_les_quatre_roues(carte, capsys):
    n, vus = carte(*ROUES), []
    Fichier().ecrire({r: c for r, c in n.calibration().items() if r in ROUES})  # mounted at random here
    vrai = n.corps.etape
    n.corps.etape = lambda *a: vus.append((dict(n.corps.vitesse_roue), float(n.corps.base[0]))) or vrai(*a)
    banc.bouger(["roues", "--allure", "0.45"], lambda q: "")
    for r, a in ROUES.items():
        v = [x[r] * a.sens for x, _ in vus]
        assert max(v) > 1.4 and min(v) < -1.4, r  # 0.45 × 3.8 = 1.7 rad/s, both ways
    avance = [x for _, x in vus]
    assert max(avance) > 0.15 and abs(avance[-1]) < 0.05  # all four forwards first, then back
    assert max(map(abs, vus[-1][0].values())) < 0.1
    assert re.search(r"dans les deux sens, arrêts nets : 1\d,\d V \(moins de 14\) et \d,\d A ensemble \(3,8 au plus\)", capsys.readouterr().out)


@pytest.mark.parametrize(("noms", "volts", "amperes", "dit"), [
    (["j3"], 12.2, 3.4, "✓ essai : 12,2 V (moins de 14) et 3,4 A (3,5 au plus)"),
    (["j3"], 12.2, 3.6, "✗ essai : 12,2 V (moins de 14) et 3,6 A (3,5 au plus) → coupe le 12 V, cherche ce qui freine"),
    (["j3"], 14.0, 1.0, "✗ essai : 14,0 V (moins de 14) et 1,0 A (3,5 au plus) → n’augmente plus la vitesse"),
    (["roue_avg", "roue_avd"], 12.2, 1.8, "✓ essai : 12,2 V (moins de 14) et 1,8 A ensemble (1,9 au plus)"),
])  # fmt: skip
def test_bouger_compare_aux_limites(noms, volts, amperes, dit):
    vus = []
    t = banc.Essai(None, noms, None, vus.append)
    t.volts, t.amperes = volts, amperes
    t.conclure("essai")
    assert vus == [dit]


@pytest.mark.parametrize("mots", [["j9"], ["j4", "--allure", "0.9"], ["j4", "--degres", "90"]])
def test_bouger_refuse(carte, mots):
    carte("j4")
    with pytest.raises(SystemExit, match="✗"):
        banc.bouger(mots, lambda q: "")


def test_programme_tue_roues_en_marche(atelier):  # noqa: F811
    """E10 of the plan, with the very words of the paper: `nano-bouge roues`, then `pkill -9`. The guardian cuts the wheels."""
    n = atelier()
    p = subprocess.Popen([sys.executable, "-c", "from nano_s.banc import bouger; bouger(['roues', '--fois', '50'])"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, env={**os.environ, "PYTHONUNBUFFERED": "1"})
    try:
        dit = ""
        while "roues en l’air" not in dit:
            assert (c := p.stdout.read(1)), dit
            dit += c
            for motif, appuye in (("enfonce l’arrêt d’urgence, puis Entrée : ", True), ("relève le bouton, puis Entrée : ", False)):
                if dit.endswith(motif):
                    n.arret_urgence(appuye)
                    p.stdin.write("\n"), p.stdin.flush()
        time.sleep(0.2)
        p.stdin.write("\n"), p.stdin.flush()
        fin = time.monotonic() + 10
        while abs(n.corps.vitesse_roue["roue_avg"]) < 0.8:
            assert time.monotonic() < fin and p.poll() is None
            time.sleep(0.05)
        p.send_signal(signal.SIGKILL)
        time.sleep(3)
        assert max(map(abs, n.corps.vitesse_roue.values())) < 0.05 and n.relais.read_text() == "0"
    finally:
        p.kill(), p.wait(5)


def test_calibration_coupee_puis_reprise(atelier, capsys):  # noqa: F811
    """Ctrl-C at J3: the screen says what to do, and doing just that goes on from J3 to the last wheel, without looping."""
    n = atelier()
    personne = Personne(n)

    def lire(question):
        if "J3" in question and "Amène-le" in question:
            raise KeyboardInterrupt
        return personne(question)

    with pytest.raises(SystemExit) as fin:
        outils.calibrer_axes([], lire)
    assert "enfonce l’arrêt d’urgence, relance nano-calibrer : elle reprendra à J3 (épaule)" in str(fin.value)
    assert set(Fichier().lire()) == {"j1", "j2"}
    with pytest.raises(SystemExit, match="reprendra à J3"):  # the button forgotten: the same words
        outils.calibrer_axes([], personne)
    n.arret_urgence(True)
    capsys.readouterr()
    outils.calibrer_axes([], suite := Personne(n))
    dit = capsys.readouterr().out
    assert "déjà enfoncé" in suite.questions[0] and "ses deux tiges de 4 mm" in suite.questions[0]
    assert "De nouveau tenus : J1 (bas du S), J2" in dit and Fichier().etat()["tours"].keys() == {"j3"}  # nano-s asks how Nano stands: J1 and J2 may have turned
    assert "Je reprends à J3 (épaule)" in dit and "J1 (bas du S)\n" not in dit
    assert set(Fichier().lire()) == {*AXES, *ROUES} and "lance nano-s, puis x" in dit


def test_la_reprise_retient_le_s(atelier):  # noqa: F811
    """Rods out, arm to one side, power cut after J1 and J2: hands go to J3, and the S must not come down."""
    n = atelier()
    outils.calibrer_axes(["j1", "j2"], Personne(n))
    n.corps.tenus = set(AXES)
    n.arret_urgence(True), time.sleep(0.2)
    n.corps.d.qpos[1] = math.radians(45)
    personne, vus = Personne(n), []

    def lire(question):
        if "Amène-le" in question:
            n.corps.tenus = {"j3", "j4", "j5", "j6", "j7"}
            avant = n.angles
            time.sleep(4)
            vus.extend(abs(n.angles[j] - avant[j]) for j in ("j1", "j2"))
            raise KeyboardInterrupt
        return personne(question)

    with pytest.raises(SystemExit, match="remets les deux tiges de 4 mm en J1 et J2.*reprendra à J3"):
        outils.calibrer_axes([], lire)
    assert max(vus) < 1, vus


def test_bouger_refuse_un_axe_monte(carte):
    n = carte("j5")
    Fichier().ecrire({"j5": n.calibration()["j5"]})
    with pytest.raises(SystemExit, match="calibré, donc monté.*nano-s"):
        banc.bouger(["j5"], lambda q: pytest.fail(q))


def test_les_tiges_sont_reclamees(atelier, monkeypatch):  # noqa: F811
    """After the second mark of J1 and J2, then before the very first move of an upright Nano."""
    n = atelier()
    personne = Personne(n)
    outils.calibrer_axes(["J1", "j5"], personne)
    assert [q for q in personne.questions if "montre-la" in q] == ["  Il tient. Retire la tige, montre-la, puis Entrée : ", "  Il tient. Retire la clé, montre-la, puis Entrée : "]
    Fichier().ecrire(n.calibration())
    n.corps.tenus = set(AXES)
    n.arret_urgence(True)
    ordre = []

    def lire(question):
        if "deux tiges" in question and "Retire" in question:
            ordre.append((question, n.angles["j1"], n.angles["j2"]))
            raise KeyboardInterrupt
        return "2" if "Ton choix" in question else Personne.__call__(personne, question)

    with pytest.raises(SystemExit) as fin:
        outils.nano([], lire)
    assert len(ordre) == 1, fin.value
    assert abs(ordre[0][1]) < 1 and abs(ordre[0][2]) < 1


@pytest.mark.parametrize("commande", ["check", "calibrer"])
def test_repeter_sans_robot(monkeypatch, capsys, commande):
    """--virtuel: the hard part of the guide, tried first on a false Nano, by someone who types only what the screen shows."""
    def clavier(question):
        dit = capsys.readouterr().out
        ecran.append(dit + question)
        if "1 :" in question:
            return {True: "2"}.get("l’inverse de" in dit or "l’arrière" in dit, "1")
        return ""

    ecran = []
    monkeypatch.setattr("builtins.input", clavier)
    if commande == "check":
        assert outils.check(["--virtuel"]) == 0
        assert "Nano va bien : 11 moteurs" in (fin := capsys.readouterr().out) and "11 moteurs vus sur 11" in fin
    else:
        monkeypatch.setattr(outils, "ROUES", {}), monkeypatch.setattr(outils, "NOMS", {j: outils.NOMS[j] for j in ("j2", "j5")})
        outils.calibrer_axes(["--virtuel", "j2", "j5"])
        assert sum("Tu vois" in e for e in ecran) == 2 and "Calibration enregistrée" in capsys.readouterr().out


class Doigts:
    """Forwards, sideways, round, then leaves: one second and a half each."""

    aide, envers = "", False

    def ouvrir(self):
        self.commandes, self.debut = [], time.monotonic()

    def fermer(self): ...

    def lire(self, cible, dt):
        i = int((time.monotonic() - self.debut) / 1.5)
        if i > 2:
            self.commandes.append("x")
            return cible, (0.0, 0.0, 0.0)
        return cible, [(0.15, 0, 0), (0, 0.1, 0), (0, 0, 0.5)][i]


def test_le_socle_seul_fait_ses_pauses(atelier, monkeypatch, capsys):  # noqa: F811
    """E11 lasts 30 minutes: 90 s on the road, 3 min 30 of rest, whoever keeps pushing. Then nothing moves before the stick is let go."""
    repos = banc.ROULE * (1 - banc.ROULE_PART) / banc.ROULE_PART
    assert banc.ROULE == 90 and banc.duree(repos) == "3 min 30"
    monkeypatch.setattr(banc, "ROULE", 1.5)  # the same, sixty times shorter: 3.5 s of rest
    n, ecran, quand, vitesses = atelier(), [""], {}, []

    class Pousse(Doigts):
        def lire(self, cible, dt):
            t, avance = time.monotonic(), (0.15, 0.0, 0.0)
            ecran[0] += capsys.readouterr().out
            vitesses.append((t, max(map(abs, n.corps.vitesse_roue.values()))))
            for mot in ("Pause", "peuvent repartir"):
                if mot in ecran[0]:
                    quand.setdefault(mot, t)
            depuis = t - quand.get("peuvent repartir", t)
            if depuis > 3 or t - self.debut > 40:
                self.commandes.append("x")
            return cible, (0.0, 0.0, 0.0) if 1.5 < depuis < 1.8 else avance

    monkeypatch.setitem(banc.COMMANDES, "manette", Pousse)
    banc.bouger(["roues", "--commande", "manette"], lambda q: n.arret_urgence(True) if "enfonce l’arrêt" in q else n.arret_urgence(False) if "relève le bouton" in q else None)
    ecran[0] += capsys.readouterr().out
    pause, fin = quand["Pause"], quand["peuvent repartir"]
    assert fin - pause > 3.3, ecran[0]
    assert max(v for t, v in vitesses if t < pause) > 1
    assert max(v for t, v in vitesses if pause + 1 < t < fin + 1.5) < 0.1  # still pushed, even once the rest is over
    assert max(v for t, v in vitesses if t > fin + 1.8) > 1
    assert "Avant de relancer" in ecran[0]


def test_conduire_le_socle_seul(atelier, monkeypatch, capsys):  # noqa: F811
    """E11 of the plan: no arm yet, the wheels behind their relay, three directions, and what each wheel takes."""
    n, vus = atelier(montage={r: (0, 1) for r in ROUES}), []  # as drawn: no calibration yet
    n.bus["bras"].debrancher()
    monkeypatch.setattr(n.bus["bras"], "brancher", lambda: None)
    monkeypatch.setitem(banc.COMMANDES, "manette", Doigts)
    n.corps.calees = {"roue_ard"}  # one wheel against a door bar: its current shows, and stays under its share
    vrai = n.corps.etape
    n.corps.etape = lambda *a: vus.append((n.corps.base.copy(), n.relais.read_text())) or vrai(*a)
    banc.bouger(["roues", "--commande", "manette"], lambda q: n.arret_urgence(True) if "enfonce l’arrêt" in q else n.arret_urgence(False) if "relève le bouton" in q else None)
    fin, dit = n.corps.base, capsys.readouterr().out
    assert fin[0] > 0.08 and fin[1] > 0.04 and fin[2] > 0.2, fin
    assert max(map(abs, n.corps.vitesse_roue.values())) < 0.05 and "arrière droite" in dit and "Au plus fort" in dit and "ensemble" in dit
    crete = float(dit.split("arrière droite ")[-1].split(" A")[0].replace(",", "."))
    assert 0.3 < crete <= 3.8 / 4 + 0.05, dit
    assert n.relais.read_text() == "0"  # its guardian has taken the power back


def test_premier_pli_apres_la_calibration(atelier, monkeypatch, capsys):  # noqa: F811
    """M1 of the notice, from the first mark to the first fold: calibrated, motors holding, rods and key out, nano-s, x."""
    monkeypatch.setattr("nano_s.pilote.ALLURE", 1.0)
    from nano_s import commande

    class Finit(Doigts):
        def lire(self, cible, dt):
            self.commandes.append("x")
            return cible, (0.0, 0.0, 0.0)

    monkeypatch.setitem(commande.COMMANDES, "clavier", Finit)
    n = atelier()
    personne = Personne(n)
    outils.calibrer_axes([], personne)
    assert all(n.servos[j].lire("torque_enable") for j in AXES)
    avant = len(personne.questions)
    outils.nano([], personne)
    posees = personne.questions[avant:]
    assert "Retire les deux tiges de 4 mm, en J1 et J2, et la clé" in posees[0] and "se replier" in posees[1] and len(posees) == 2, posees
    assert abs(n.angles["j1"] - 180) < 3 and "relâchés" in capsys.readouterr().out


def test_une_tige_oubliee_est_nommee(atelier, monkeypatch):  # noqa: F811
    """The rod is still in J1: Nano stops within a second, asks for it, and folds once it is out."""
    monkeypatch.setattr("nano_s.pilote.ALLURE", 1.0)
    from nano_s import commande

    monkeypatch.setitem(commande.COMMANDES, "clavier", type("Finit", (Doigts,), {"lire": lambda self, cible, dt: (self.commandes.append("x") or cible, (0.0, 0.0, 0.0))}))
    n = atelier()
    Fichier().ecrire(n.calibration())
    n.corps.tenus = set(AXES)
    personne, vus = Personne(n), []

    def lire(question):
        if "se replier" in question and not vus:
            n.corps.mur = (math.radians(1.0), 1, 3000.0)  # steel, with the play of its hole
        if "a buté" in question:
            vus.append((question, n.corps.pousse))
            n.corps.mur = None
        return "2" if "Ton choix" in question else personne(question)

    outils.nano([], lire)
    assert len(vus) == 1 and "sa tige de 4 mm est-elle encore dans son trou" in vus[0][0], vus
    assert abs(n.angles["j1"] - 180) < 3
