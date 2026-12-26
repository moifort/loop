"""The wiring's contract (05-electricite/v2/CONTRAT-LOGICIEL.md), line by line. A line that a longer story already tests is
named in `AILLEURS`."""
import importlib
from dataclasses import replace

import pytest
from test_pilote import tenir

from nano_s import config as c
from nano_s import pilote
from nano_s.config import AXES, POSES, SERVOS
from nano_s.moteurs import NanoErreur

AILLEURS = {
    "roues arrêtées quand le bras dépasse 8 A ; 15 A en tout": "test_pannes.test_les_roues_attendent_quand_le_bras_force",
    "demi-vitesse sous 11,0 V, charge à 10,8 V": "test_pannes.test_batterie_au_repos",
    "à 10,8 V, Nano ne se lève plus": "test_outils.test_batterie_vide_nano_ne_se_leve_pas",
    "alerte à 8,5 V sous effort": "test_pannes.test_tension_basse_sous_charge",
    "messages perdus répétés": "test_pannes.test_trames_perdues",
    "GPIO 23 : fil coupé = appuyé": "test_pannes.test_fil_du_bouton_debranche",
    "GPIO 24 bas dès que la carte des roues disparaît": "test_pannes.test_usb_des_roues_arrache_puis_remis",
    "GPIO 24 bas quand le programme meurt ou se fige": "test_pannes.test_programme_tue_ou_fige",
    "relais des roues fermé avant de relâcher l’arrêt": "test_outils.test_le_relais_des_roues_se_ferme_sans_courant",
    "… et jamais autrement après une panne": "test_pannes.test_le_relais_des_roues_ne_se_referme_que_bouton_enfonce",
    "fil de GPIO 23 débranché : roues coupées, bras tenu": "test_pannes.test_le_fil_du_bouton_saute_en_marche",
    "autre panne de capteur : roues coupées, bras tenu": "test_pannes.test_un_codeur_qui_saute_ne_lache_pas_le_bras",
    "chien de garde et ports USB : relus": "test_outils.test_reglages_du_raspberry",
    "chien de garde et ports USB : posés": "test_outils.test_installe_ecrit_ce_que_le_diagnostic_relit",
}


@pytest.mark.parametrize("nom", AILLEURS.values(), ids=AILLEURS.keys())
def test_les_autres_lignes_ont_leur_essai(nom):
    fichier, essai = nom.split(".")
    assert callable(getattr(importlib.import_module(fichier), essai))


def test_les_nombres_du_contrat():
    assert [AXES[j].ampere for j in ("j1", "j2", "j3", "j4")] == [5, 5, 3.5, 4]  # J4: 4 A since 07-jumeau, 1 h 05
    assert (c.COURANT_BRAS, c.COURANT_MAX, c.TENSION_LENTE, c.TENSION_CHARGE, c.TENSION_MINI) == (8, 15, 11.0, 10.8, 8.5)
    assert (c.BOUTON, c.RELAIS, c.COURANT_ROUES) == (23, 24, 3.8)


def test_les_roues_restent_sous_leur_fusible(essai):
    """Blocked, the four wheels take 3.8 A at most. Their fuse: 5 A. The base still goes three ways, at the speed asked."""
    assert pilote.ROUE_LIMITE == 351 and 4 * pilote.ROUE_LIMITE / 1000 * SERVOS["sts3215"].courant <= 3.8
    e = essai()
    e.pilote.connecter()
    for base, k in (((0.15, 0, 0), 0), ((0, 0.1, 0), 1), ((0, 0, 0.5), 2)):
        avant = e.nano.corps.base.copy()
        tenir(e, 2, base=base)
        parcouru = (e.nano.corps.base - avant)[k]
        tenir(e, 0.6)
        assert parcouru > 1.2 * base[k], (base, parcouru)  # 2 s less the ramp
    e.nano.corps.calees = set(c.ROUES)
    tenir(e, 1, base=(0.15, 0, 0))
    assert sum(abs(e.nano.mesures[r]["courant"]) for r in c.ROUES) <= 3.85


@pytest.mark.parametrize(("registre", "valeur"), [("unloading_condition", 44 & ~8), ("unloading_condition", 44 & ~32), ("protection_current", 0)])
def test_refuse_de_partir_sans_ses_protections(essai, registre, valeur):
    """The AWG 22 wires of J2 to J4 count on the servo letting go by itself: its name, and what puts it right."""
    e = essai()
    e.nano.servos["j3"].ecrire(registre, valeur)
    with pytest.raises(NanoErreur, match=r"J3 \(épaule\) n’est plus protégé .* nano-ids j3") as dit:
        e.pilote.connecter()
    assert "J2" not in str(dit.value) and not any(s.lire("torque_enable") for s in e.nano.servos.values())


def test_la_limite_ecrite_tient_le_courant(essai):
    """At rest the register alone keeps every motor under its current, by the data sheet's scale."""
    e = essai()
    e.pilote.connecter()
    tenir(e, 0.3)
    for j, a in AXES.items():
        assert e.nano.servos[j].lire("torque_limit") / 1000 * SERVOS[a.modele].courant <= a.ampere * 1.02, j


@pytest.mark.parametrize("j", ["j3", "j4"])
def test_trop_de_courant_reduit_le_couple_sans_jamais_couper(essai, j):
    """The data sheet's scale may be wrong: the current that is read has the last word. The arm stays held."""
    pose = {**POSES["repos"], "j3": 20, "j4": -50}
    e = essai(pose=pose)
    e.pilote.connecter()
    tenir(e, 1.5, pose)
    vrai, a = e.nano.corps.servo[j], AXES[j]
    part = e.nano.mesures[j]["courant"] / vrai.courant
    avant, limites = e.nano.angles[j], []
    e.nano.corps.servo[j] = replace(vrai, courant=2 * a.ampere / part)  # twice too much
    for _ in range(20):
        tenir(e, 0.1, pose)
        limites.append(e.nano.servos[j].lire("torque_limit"))
        assert e.nano.servos[j].lire("torque_enable") == 1
    assert limites[2] < a.limite and 0.59 * a.limite < min(limites) < 0.65 * a.limite  # never less: what holds the arm
    assert not e.pilote.arret and abs(e.nano.angles[j] - avant) < 3
    e.nano.corps.servo[j] = vrai
    tenir(e, 2.5, pose)
    assert e.nano.servos[j].lire("torque_limit") >= a.limite


@pytest.mark.parametrize("fois", [2, 4])
def test_un_courant_mal_annonce_ne_fait_pas_descendre_le_bras(essai, fois):
    """Register 69 of the ST-3200 is not published. Read two or four times too high, 500 g at arm's length stay up (12, h7)."""
    pose = {**POSES["repos"], "j3": 0, "j4": -20}
    e = essai(pose=pose, charge=0.5)
    for s in e.nano.servos.values():
        if s.modele == "st3200":
            vrai = s.mesurer
            s.mesurer = lambda *a, vrai=vrai, **k: vrai(*a[:5], a[5] * fois, *a[6:], **k)
    e.pilote.connecter()
    tenir(e, 1, pose)
    avant = e.nano.angles
    tenir(e, 4, pose)
    bouge = {j: abs(e.nano.angles[j] - avant[j]) for j in AXES}
    assert not e.pilote.arret and max(bouge[j] for j in ("j1", "j3", "j4", "j5")) < 0.3, bouge  # what holds the arm up
    assert bouge["j2"] < 1.5  # around the upright S: it settles sideways by up to 1°, just as much when the current is read right
