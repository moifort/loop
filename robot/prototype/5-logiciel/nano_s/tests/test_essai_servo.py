"""The bench test of a single servo, on a virtual one: it passes, and it does see a servo that behaves otherwise."""
import time
from pathlib import Path

import pytest

from nano_s.diagnostic import bon_modele
from nano_s.essai_servo import essayer, main
from nano_s.moteurs import NanoErreur
from nano_s.virtuel.bus import NanoVirtuel


@pytest.fixture
def nano():
    with NanoVirtuel(pose={"j2": -50}, montage={"j2": (300, 1)}) as n:
        yield n


def essai(n):
    def lire(_):
        n.arret_urgence(), n.arret_urgence(False)
        while not Path(n.ports["bras"]).exists():  # the hub starts up again
            time.sleep(0.05)
        return ""

    return essayer(n.ports["bras"], 2, "st3200", lire)


def test_servo_conforme(nano, capsys):
    assert essai(nano) == []
    assert "mode pas" in capsys.readouterr().out


def test_contre_essai_un_servo_qui_garde_ses_tours(nano):
    s = nano.servos["j2"]
    garde = s.oublier_tours
    s.couper = lambda: setattr(s, "souvenir", s.tours)
    s.allumer = lambda: (type(s).allumer(s), setattr(s, "tours", s.souvenir), s._position())
    assert garde and essai(nano) == ["au réveil, les tours sont oubliés"]


def test_contre_essai_un_servo_qui_compte_par_cinquante(nano):
    """Bit 2 of register 18 without effect."""
    s = nano.servos["j2"]
    s.vitesse_pas = lambda: s.lire("goal_velocity") * 50
    assert "la vitesse se demande en pas par seconde" in essai(nano)


def test_contre_essai_zero_veut_dire_vite(nano):
    """Feetech's table can be read the other way: speed 0 in wheel mode = as fast as it can (12-contre-logiciel, f1)."""
    s = nano.servos["j2"]
    vrai = s.vitesse_pas
    s.vitesse_pas = lambda: 2700 if s.lire("operating_mode") == 1 and s.lire("goal_velocity") == 0 else vrai()
    assert "en mode roue, la vitesse nulle arrête" in essai(nano)


def test_contre_essai_remise_a_zero_ignoree(nano):
    """The order 0x0A is known on the STS3215 only."""
    s = nano.servos["j2"]
    vrai = s.executer
    s.executer = lambda code, p, diffusion: b"" if code == 0x0A else vrai(code, p, diffusion)
    assert "il oublie ses tours quand on le demande" in essai(nano)


def test_le_mauvais_servo_est_refuse():
    with pytest.raises(NanoErreur, match="ce servo est un sts3215, l’essai demande un st3200 → branche le bon"):
        bon_modele("st3200", 777)
    bon_modele("st3200", 3200), bon_modele("sts3215", 777)  # nobody publishes the number of the ST-3200: any unknown one will do


def test_un_echec_se_dit_a_qui_n_est_pas_developpeur(nano, monkeypatch, tmp_path):
    """What to do with this servo, and the file to send: every line of the screen is in it."""
    monkeypatch.chdir(tmp_path)
    for b in nano.bus.values():
        b.servos = [s for s in b.servos if s is nano.servos["j2"]]
    s = nano.servos["j2"]
    s.vitesse_pas = lambda: s.lire("goal_velocity") * 50

    def lire(question):
        if "Coupe le courant" in question:
            nano.arret_urgence(), nano.arret_urgence(False)
            while not Path(nano.ports["bras"]).exists():
                time.sleep(0.05)
        return ""

    with pytest.raises(SystemExit, match="ne va pas plus loin, ne commande pas les autres moteurs. Garde ce servo et envoie ce fichier") as fin:
        main(["st3200"], lire)
    journal = Path(str(fin.value).split("fichier : ")[1])
    assert journal.exists() and "✗ la vitesse se demande" in journal.read_text() and "pour qui corrige" in journal.read_text()
