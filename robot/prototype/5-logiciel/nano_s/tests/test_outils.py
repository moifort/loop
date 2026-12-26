"""The commands, with a simulated person who reads the question, looks at the robot and answers."""
import math
import time
from pathlib import Path
from types import SimpleNamespace

import pytest

from nano_s import commande, diagnostic, garde, origine, outils
from nano_s.config import AXES, POSES, RELAIS, ROUES
from nano_s.moteurs import NanoErreur
from nano_s.origine import Fichier
from nano_s.pilote import Pilote
from nano_s.virtuel.bus import NanoVirtuel


@pytest.fixture
def atelier(tmp_path, monkeypatch):
    faits = []

    def creer(**options):
        n = NanoVirtuel(**options)
        faits.append(n)
        monkeypatch.setattr(origine, "DOSSIER", tmp_path)
        return n

    yield creer
    for n in faits:
        n.fermer()


class Personne:
    """Knows the robot only by looking at it."""

    def __init__(self, nano, travers=()):
        self.nano, self.nom, self.vues, self.questions = nano, None, {}, []
        self.travers = list(travers)  # degrees by which the next marks are taken askew

    def poser(self, j, travers=0.0):
        with self.nano.verrou:
            self.nano.corps.d.qpos[list(AXES).index(j)] = math.radians(AXES[j].repere + travers)
        self.nano.avancer()

    def __call__(self, question):
        n = self.nano
        self.questions.append(question)
        assert sum("même repère" in x for x in self.questions) < 20, "la calibration tourne en rond"
        if "enfonce l’arrêt" in question or "relève le bouton" in question:
            n.arret_urgence("enfonce l’arrêt" in question)
        if "quelle phrase" in question or "Ton choix" in question:
            return "1"
        for j, texte in outils.REPERES.items():
            if texte in question:
                self.nom = j
                self.poser(j)
        if "même repère" in question:
            self.poser(self.nom, self.travers.pop() if self.travers else 0.0)
        if "bougé de 5°" in question:
            ecart = n.angles[self.nom] - AXES[self.nom].repere
            return "1" if ecart > 2 else "2" if ecart < -2 else "3"
        for r in ROUES:
            if outils.NOMS[r] in question and "tourné" in question:
                avance = (n.corps.angle_roue[r] - self.vues.get(r, 0)) * ROUES[r].sens
                self.vues[r] = n.corps.angle_roue[r]
                return "1" if avance > 1 else "2" if avance < -1 else "3"
        return ""


@pytest.mark.parametrize("graine", [0, 1])
def test_calibrer_puis_partir_sans_rien_redemander(atelier, tmp_path, graine):
    n = atelier(graine=graine)
    outils.calibrer_axes([], Personne(n))
    p = Pilote().connecter()  # nobody to ask: the turns were noted during the calibration
    try:
        assert max(abs(p.mesure[i] + p.leve[i] - v) for i, v in enumerate(n.angles.values())) < 0.5
        cal = p.cal
        assert {j: 1 - 2 * cal[j].drive_mode for j in AXES} == {j: n.montage[j][1] for j in AXES}
        assert {r: 1 - 2 * cal[r].drive_mode for r in ROUES} == {r: n.montage[r][1] for r in ROUES}
        for _ in range(75):  # and nothing is left of the slow speed of the calibration
            p.viser({"j4": AXES["j4"].repere + 60, "j2": 15})
            time.sleep(0.02)
        assert not p.arret and abs(n.angles["j4"] - AXES["j4"].repere) > 10
    finally:
        p.fermer()


def test_un_zero_de_travers_est_refuse(atelier, capsys):
    """0.6° askew the second time, then 0.1: the first is refused, the zero ends up within 0.2°."""
    n = atelier()
    outils.calibrer_axes(["j3"], Personne(n, travers=[0.0, 0.1, 0.6]))
    dit = capsys.readouterr().out
    assert "✗ 0,6" in dit and "✓ 0," in dit
    vrai, lu = n.calibration()["j3"], Fichier().lire()["j3"]
    pas = (lu.homing_offset - vrai.homing_offset + 2048) % 4096 - 2048
    assert abs(pas) * 360 / 4096 / AXES["j3"].reduction < 0.2


def test_verification_du_mois(atelier, monkeypatch, capsys):
    """Raised on its marks, uncorrected: J4's key does not go in, and the arm hangs 40 % lower than calculated."""
    monkeypatch.setattr("nano_s.pilote.ALLURE", 1.0)
    n, vus = atelier(pose="replie"), []
    Fichier().ecrire(n.calibration())
    personne = Personne(n)
    vrai = n.servos["j4"].mesurer  # and its current is announced three times too high
    monkeypatch.setattr(n.servos["j4"], "mesurer", lambda *a, **k: vrai(*a[:5], 3 * a[5], *a[6:], **k))

    def lire(question):
        if "sans forcer" in question:
            vus.append(n.angles)
            return "n" if "J4" in question else "o"
        if "Hauteur" in question:
            assert abs(n.angles["j3"]) < 1 and abs(n.angles["j4"]) < 1
            attendu = int(question.split("(")[1].split()[0])
            return str(round(1256.5 - 1.4 * (1256.5 - attendu)))
        return personne(question)

    outils.calibrer_axes(["--verifier"], lire)
    dit = capsys.readouterr().out
    assert len(vus) == 6 and max(abs(vus[0][j] - AXES[j].repere) for j in list(AXES)[:6]) < 0.5
    assert "J4 (coude) n’est plus sur son repère → lance nano-calibrer j4" in dit and "FLECHE = 1.4" in dit
    assert "dans COURANT_LU" in dit
    assert abs(n.angles["j1"] - 180) < 3


def test_numeros_un_par_un(atelier):
    n = atelier(neufs=True)

    def lire(question):
        for nom in ("j1", "j7", "roue_avd"):
            if outils.NOMS[nom] in question:
                n.bus["bras"].servos = [n.servos[nom]]
        return ""

    n.bus["roues"].servos = []
    outils.ids(["j1", "j7", "roue_avd"], lire)
    for nom, id in (("j1", 1), ("j7", 7), ("roue_avd", 9)):
        n.servos[nom].couper(), n.servos[nom].allumer()  # kept for good
        assert n.servos[nom].lire("id") == id and n.servos[nom].lire("lock") == 1


def test_numeros_deux_moteurs_a_la_fois(atelier):
    n = atelier(neufs=True)
    n.bus["roues"].servos = []
    n.bus["bras"].servos = [n.servos["j6"], n.servos["j7"]]
    with pytest.raises(NanoErreur, match="plusieurs moteurs"):
        outils.donner_id("j6", list(n.ports.values()))


def test_numero_refuse_au_mauvais_modele(atelier):
    n = atelier(neufs=True)
    n.bus["roues"].servos = []
    n.bus["bras"].servos = [n.servos["j6"]]
    with pytest.raises(NanoErreur, match="il faut un sts3250"):
        outils.donner_id("j5", list(n.ports.values()))
    assert n.servos["j6"].lire("id") == 1


def test_check(atelier, capsys):
    n = atelier()
    assert outils.check([], Personne(n)) == 0  # never calibrated: a remark, not a fault
    dit = capsys.readouterr().out
    assert "! Nano n’est pas encore calibré → c’est l’étape d’après" in dit and "Nano va bien : 11 moteurs" in dit and dit.endswith("11 moteurs vus sur 11 attendus.\n")
    Fichier().ecrire(n.calibration())
    assert outils.check([], Personne(n)) == 0
    assert "Nano va bien : 11 moteurs, batterie à 8" in capsys.readouterr().out
    n.corps.tension_batterie = 10.7
    assert outils.check([], Personne(n)) == 1
    assert "mets-la en charge" in capsys.readouterr().out


def test_dix_mille_lectures_moteurs_en_marche(atelier, monkeypatch, capsys):
    """E10 of the plan, on fewer readings: all turn while the bus is read, then let go. Never on an assembled Nano."""
    monkeypatch.setattr(diagnostic, "LECTURES", 400)
    n, vitesses = atelier(neufs=False), []
    vrai = n.corps.etape

    def etape(*a):
        m = vrai(*a)
        vitesses.append({j: abs(m[j]["vitesse"]) for j in (*AXES, *ROUES)})
        return m

    monkeypatch.setattr(n.corps, "etape", etape)
    assert outils.check(["--table"], Personne(n)) == 0
    assert "✓ 400 lectures du bus, moteurs en marche : 0 ratée" in capsys.readouterr().out
    assert all(max(v[j] for v in vitesses) > 0.3 for j in (*ROUES, "j5", "j6"))  # the arm of this body cannot turn round
    assert not any(s.lire("torque_enable") for s in n.servos.values())

    class Bruit(Personne):  # it starts with the motors, not before
        def __call__(self, question):
            n.bus["bras"].brouillage = 0.03 if "Ils vont tourner" in question else 0.0
            return super().__call__(question)

    assert outils.check(["--table"], Bruit(n)) == 1
    assert "sur la carte de « bras » → refais ses prises" in capsys.readouterr().out
    Fichier().ecrire(n.calibration())
    with pytest.raises(SystemExit, match="donc monté"):
        outils.check(["--table"], Personne(n))


def test_cameras_en_mjpg():
    """Two raw streams would fill the hub's USB 2."""
    vues = outils.cameras_lerobot(["front=/dev/video0", "main=/dev/video2"])
    assert [c.fourcc for c in vues.values()] == ["MJPG", "MJPG"] and str(vues["main"].index_or_path) == "/dev/video2"


@pytest.mark.parametrize(("casse", "dit"), [
    (lambda n: n.bus["roues"].debrancher(), "la carte des roues n’est pas vue → son câble USB, dans le socle"),
    (lambda n: setattr(n.bus["bras"], "brancher", lambda: None), "la carte du bras n’est pas vue → le câble USB du hub à la carte du bras"),
    (lambda n: n.relais.unlink() or n.relais.mkdir(), "la garde des roues ne tourne pas → relance installe.sh"),
    (lambda n: n.lidar.unlink(), "! le LiDAR n’est pas vu"),
    (lambda n: n.cameras.pop().unlink(), "! 1 caméra sur 2"),
])  # fmt: skip
def test_check_nomme_la_piece(atelier, capsys, monkeypatch, casse, dit):
    """One command, one line per fault, and the thing to push back in."""
    monkeypatch.setattr(outils, "HUB", 2.5)
    n = atelier()
    Fichier().ecrire(n.calibration())
    monkeypatch.setattr(n, "_relais_des_roues", lambda vrai=n._relais_des_roues: vrai() if n.relais.is_file() else None)
    casse(n)
    try:
        code = outils.check([], Personne(n))
    except SystemExit as e:
        code, texte = 1, str(e)
    else:
        texte = capsys.readouterr().out
    assert dit in texte and code == int("! " not in dit), texte


@pytest.mark.parametrize(("sorties", "dit"), [
    ({}, None),
    ({"get_throttled": "throttled=0x50005"}, "manque de tension"),
    ({"RuntimeWatchdogUSec": "RuntimeWatchdogUSec=0"}, "chien de garde"),
    ({"usb_max_current_enable": "usb_max_current_enable=0"}, "bride ses prises USB"),
])  # fmt: skip
def test_reglages_du_raspberry(monkeypatch, sorties, dit):
    """The two settings of installe.sh, read back: watchdog, and USB sockets at full current."""
    bon = {"get_throttled": "throttled=0x0", "RuntimeWatchdogUSec": "RuntimeWatchdogUSec=2s", "usb_max_current_enable": "usb_max_current_enable=1"}
    monkeypatch.setattr(diagnostic.subprocess, "run", lambda c, **_: SimpleNamespace(stdout={**bon, **sorties}[c[-1]] + "\n"))
    vus = [str(d) for d in diagnostic.ordinateur()]
    assert (len(vus) == 1 and dit in vus[0]) if dit else not vus


def test_installe_ecrit_ce_que_le_diagnostic_relit():
    texte = (Path(__file__).parents[1] / "installe.sh").read_text()
    assert "RuntimeWatchdogSec=2s" in texte and "usb_max_current_enable=1" in texte


def test_installe_pose_la_garde_des_roues(monkeypatch):
    """A service that starts again whatever happens, and whose socket is where the driver looks for it."""
    texte = (Path(__file__).parents[1] / "installe.sh").read_text()
    for ligne in ("Type=notify", "Restart=always", "RestartSec=0", "StartLimitIntervalSec=0", "WatchdogSec=2", "-m nano_s.garde", "systemctl enable nano-garde"):
        assert ligne in texte, ligne
    assert f"pinctrl set {RELAIS} op dl" in texte
    monkeypatch.delenv("NANO_DEV", raising=False)
    assert Path(garde.chemin()).parent == Path("/run") / texte.split("RuntimeDirectory=")[1].split()[0]


def test_arret_d_urgence_essaye_a_chaque_demarrage(atelier):
    n = atelier()
    Fichier().ecrire(n.calibration())
    with pytest.raises(SystemExit, match=r"GPIO 23 \(patte 16\), et la masse à côté \(patte 14\)"):
        outils.check([], lambda q: "")  # nobody pressed
    n.relais_colle = True
    with pytest.raises(SystemExit, match="une personne tient le bras et le S, l’autre tire F1.*plus de frein.*change le relais"):
        outils.check([], Personne(n))
    assert n.relais.read_text() == "0"  # the wheels have no power left


def test_sans_manette_nano_ne_se_leve_pas(atelier, monkeypatch):
    """Looked for first: not once the arm is up."""
    monkeypatch.setattr("nano_s.commande.Manette._trouver", lambda self: False)
    Fichier().ecrire(atelier().calibration())
    questions = []
    with pytest.raises(SystemExit, match="aucune manette connue"):
        outils.nano(["--commande", "manette"], questions.append)
    assert not questions


def test_le_relais_des_roues_se_ferme_sans_courant(atelier, monkeypatch):
    """Their relay closes while the emergency stop is pressed: it never switches a current."""
    n = atelier()
    Fichier().ecrire(n.calibration())
    vus, vrai = [], outils.Garde
    monkeypatch.setattr(outils, "Garde", lambda: vus.append(n.urgence) or vrai())
    outils.check([], Personne(n))
    assert vus == [True]


def test_fil_du_bouton_debranche_au_lancement(atelier, monkeypatch):
    """A wire off GPIO 23 reads like a pressed button, with the motors powered: the wheels' relay must not close on them."""
    n = atelier()
    Fichier().ecrire(n.calibration())
    n.bouton.write_text("0")  # the wire alone: the big relay stays closed
    vus = []
    monkeypatch.setattr(outils, "Garde", lambda: vus.append("fermé"))
    with pytest.raises(SystemExit, match="GPIO 23"):
        outils.nano([], lambda q: "")
    assert not vus and n.relais.read_text() == "0"


class Quitte:
    """Drives for a second, lets go, and leaves."""

    aide = ""

    def ouvrir(self):
        self.commandes, self.debut = [], time.monotonic()

    def fermer(self): ...

    def lire(self, cible, dt):
        if time.monotonic() - self.debut > 1:
            self.commandes.append("x")
        return cible, (0.1, 0, 0)


def test_une_seance_entiere(atelier, monkeypatch, capsys):
    """`nano-s`: the stop is tried, Nano rises, someone drives, it folds again and lets go. Then a second time, from there."""
    monkeypatch.setattr("nano_s.pilote.ALLURE", 1.0)
    monkeypatch.setitem(commande.COMMANDES, "clavier", Quitte)
    n = atelier(pose="replie")
    Fichier().ecrire(n.calibration())
    personne = Personne(n)
    outils.nano([], personne)
    dit = capsys.readouterr().out
    assert "Nano est prêt : 11 moteurs" in dit and "le transporter" in dit
    assert n.corps.base[0] > 0.05  # it has rolled
    assert abs(n.angles["j1"] - 180) < 4 and not any(s.lire("torque_enable") for j, s in n.servos.items() if j in AXES)
    assert len(personne.questions) == 5, personne.questions  # press, release, which pose, rise, fold


def test_quelqu_un_gene_le_lever_puis_s_ecarte(atelier, monkeypatch, capsys):
    """`nano-s` says what stopped it, waits, then goes on from there: no need to start again."""
    monkeypatch.setattr("nano_s.pilote.ALLURE", 1.0)
    monkeypatch.setitem(commande.COMMANDES, "clavier", Quitte)
    n = atelier(pose="replie")
    Fichier().ecrire(n.calibration())
    personne, dit = Personne(n), []
    n.corps.mur = (math.radians(120), -1, 200.0)

    def lire(question):
        dit.append(question)
        if "a buté" in question:
            n.corps.mur = None
        return personne(question)

    outils.nano([], lire)
    assert sum("a buté sur quelque chose" in q for q in dit) == 1 and "le transporter" in capsys.readouterr().out


@pytest.mark.parametrize("geste", ["lever", "replier"])
def test_repris_s_debout_bras_encore_dans_son_pli(essai, capsys, geste):
    """Stopped in the last degrees of the rise, or the first of the fold: S up, arm folded. It goes on from there, both ways."""
    e = essai(pose={**POSES["replie"], "j1": 3})
    e.pilote.connecter()
    getattr(outils, geste)(e.pilote, lambda q: "")
    but = POSES["repos" if geste == "lever" else "replie"]
    assert max(abs(e.nano.angles[j] - but[j]) for j in list(AXES)[:6]) < 2, e.nano.angles


def test_prendre_au_sol(atelier, monkeypatch, capsys):
    """`nano-s --sol`: the S stays down, the arm comes out, goes down to the floor and back, and folds, touching nothing."""
    from nano_s.geometrie import FOND_PINCE, jeu, reperes

    monkeypatch.setattr("nano_s.pilote.ALLURE", 1.0)
    bas = []

    class Plonge(Quitte):
        def lire(self, cible, dt):
            assert self.envers
            q = n.angles
            bas.append((reperes(q)["main"] @ (*FOND_PINCE, 1))[2])
            if bas[-1] < 150 or time.monotonic() - self.debut > 20:
                self.commandes.append("x")
            return {**cible, "j3": cible["j3"] - 0.1, "j4": cible["j4"] - 0.06, "j5": cible["j5"] + 0.16}, (0, 0, 0)

    monkeypatch.setitem(commande.COMMANDES, "clavier", Plonge)
    n = atelier(pose="replie")
    Fichier().ecrire(n.calibration())
    vus, vrai = [], n.corps.etape
    monkeypatch.setattr(n.corps, "etape", lambda *a: (vus.append(dict(n.angles)) if hasattr(n, "marche") else None, vrai(*a))[1])
    outils.nano(["--sol"], Personne(n))
    dit = capsys.readouterr().out
    assert "65 mm au plus" in dit and "le transporter" in dit and min(bas) < 160, min(bas)
    assert abs(n.angles["j1"] - 180) < 3 and abs(n.angles["j2"]) < 2 and abs(n.angles["j4"] + 129.2) < 2
    assert max(abs(q["j1"] - 180) for q in vus) < 3 and min(jeu(q)[0] for q in vus[::40]) > 3  # the grid is 10 mm coarse


def test_batterie_vide_nano_ne_se_leve_pas(atelier):
    n = atelier(pose="replie")
    n.corps.tension_batterie = 10.7
    Fichier().ecrire(n.calibration())
    with pytest.raises(SystemExit, match="batterie presque vide → mets-la en charge"):
        outils.nano([], Personne(n))
    assert abs(n.angles["j1"] - 180) < 4 and not any(s.lire("torque_enable") for s in n.servos.values())  # nothing left to hold


def test_reconnait_un_bras_leader(atelier, tmp_path):
    import threading

    from nano_s.diagnostic import reconnaitre
    from nano_s.virtuel.bus import BusVirtuel
    from nano_s.virtuel.servo import Servo

    n = atelier()
    n.table = True  # the wheels have power, whatever their guard says
    time.sleep(0.1)
    leader = BusVirtuel([Servo(i, "sts3215") for i in range(1, 7)], tmp_path / "leader", threading.RLock())
    assert [reconnaitre(p) for p in (*list(n.ports.values()), str(tmp_path / "leader"), str(tmp_path / "rien"))] == ["bras", "roues", "leader", None]
    leader.debrancher()


def test_un_bus_muet_ne_montre_pas_une_erreur_python(capsys):
    with pytest.raises(SystemExit, match="lance nano-check"), outils.proprement():
        raise ConnectionError("Failed to read 'Phase'")


def test_touche_inconnue_et_reprise_se_disent():
    """`z` does nothing and says so. After Enter, "Nano a repris". A stop is told once, even when it comes in the middle of an order."""
    dit, etat, tour = [], {"arret": ""}, iter(range(99))

    class Doigts(Quitte):
        def lire(self, cible, dt):
            i = next(tour)
            self.commandes += {2: ["z"], 8: ["\n"], 12: ["x"]}.get(i, [])
            return cible, (0, 0, 0)

    def viser(cible, base):
        if len(vus) == 4:
            etat["arret"] = "la carte USB a disparu → rebranche"
        vus.append(cible)
        if etat["arret"]:
            raise NanoErreur(etat["arret"])

    vus, c = [], Doigts()
    c.ouvrir()
    pose = dict(j2=0.0, j3=0.0, j4=0.0, j5=0.0, j6=0.0, j7=0.0)
    outils.piloter(c, lambda: pose, viser, lambda: etat.update(arret=""), lambda: (etat["arret"], ""), dit.append)
    assert [d for d in dit if "« z »" in d] and sum("a disparu" in d for d in dit) == 1 and dit[-1] == "\rNano a repris.", dit


def test_batterie_vide_une_seule_ligne(atelier):
    n = atelier()
    n.table, n.corps.tension_batterie = True, 8.3
    time.sleep(0.3)
    bus = diagnostic.ouvrir_bus(n.ports)
    try:
        assert [d.quoi for d in diagnostic.tout_examiner(bus)] == ["batterie vide : moins de 8,5 V aux moteurs"]
        n.corps.tension_batterie = 12.0
        time.sleep(0.3)
        vrai = n.servos["j5"].mesurer
        n.servos["j5"].mesurer = lambda *a, **k: vrai(*a[:3], 8.0, *a[4:], **k)
        time.sleep(0.1)
        assert ["J5 (poignet) n’a que 8,0 V, les autres ont plus"] == [d.quoi for d in diagnostic.tout_examiner(bus)]
    finally:
        for b in bus.values():
            b.disconnect(disable_torque=False)


def test_broche_prise_un_autre_programme(atelier, monkeypatch):
    from nano_s.broches import Bouton

    atelier()
    pris = Bouton()
    with pytest.raises(NanoErreur, match="un autre programme pilote déjà Nano → va dans son terminal"):
        Bouton()
    pris.fermer()
