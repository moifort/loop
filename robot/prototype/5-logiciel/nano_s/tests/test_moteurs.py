"""The driver's bus, through rustypot and LeRobot, against the virtual servos."""
import threading
import time

import pytest
import rustypot
from lerobot.motors import Motor, MotorNormMode, SerialMotorsBus

from nano_s.config import AXES
from nano_s.moteurs import PANNES, Moteurs, NanoErreur, ouvrir
from nano_s.virtuel.bus import NanoVirtuel
from nano_s.virtuel import bus as virtuel
from nano_s.virtuel.servo import REGISTRES, trame


@pytest.fixture
def nano():
    with NanoVirtuel() as n:
        yield n


@pytest.fixture
def bras(nano):
    b = Moteurs(nano.ports["bras"], AXES).ouvrir()
    yield b
    b.disconnect(disable_torque=False)


def test_memes_adresses_que_rustypot():
    """Two independent tables, Feetech's and rustypot's, must agree."""
    d = rustypot.find_model("sts3215")[1]
    for nom, (adresse, taille, signe) in REGISTRES.items():
        r = d.register(nom)
        if r is not None:
            assert (r.addr, r.size) == (adresse, taille), nom
            if nom != "present_current":  # rustypot 1.16.0 gives it no sign, Feetech's table does (bit 15)
                assert r.sign_bit == signe, nom


def test_rustypot_ne_connait_pas_le_st3200_mais_nous_si():
    assert rustypot.find_model("st3200") is None
    with pytest.raises(ValueError):
        SerialMotorsBus("x", {"j1": Motor(1, "st3200", MotorNormMode.DEGREES)})
    assert Moteurs("x", AXES)._definition("j1").name == "STS3215"


def test_lecture_en_bloc(nano, bras):
    e = bras.etats()
    assert list(e) == list(AXES)
    assert e["j1"].tension == 12.2 and e["j1"].temperature == 25 and not e["j1"].alarme


def test_la_poignee_de_main_de_lerobot_refuse_nano(nano):
    """Why `ouvrir` skips it: one firmware is wanted for all the servos of a rustypot definition."""
    for j, s in nano.servos.items():
        s.ecrire("firmware_minor_version", 20 if s.modele == "st3200" else 10)
    b = SerialMotorsBus(nano.ports["bras"], {j: Motor(AXES[j].id, AXES[j].modele, MotorNormMode.DEGREES) for j in ("j5", "j6")})
    b._open_bus = lambda: ouvrir(b.port, b._definitions, 0.5)  # a loaded computer must not lose the only ping
    b.connect()  # same firmware: accepted
    b.disconnect(disable_torque=False)
    nano.servos["j5"].ecrire("firmware_minor_version", 12)
    with pytest.raises(RuntimeError, match="different firmware"):
        b.connect()


def test_trame_perdue_rattrapee(nano, bras):
    nano.bus["bras"].perte = 0.2
    rates = 0
    for _ in range(60):
        try:
            bras.etats(essais=2)
        except RuntimeError:
            rates += 1
    assert rates <= 3  # 0.2³ = 0.8 % expected


def test_trame_brouillee_jamais_prise_pour_bonne(nano, bras):
    vrai = {j: e.pas for j, e in bras.etats().items()}
    nano.bus["bras"].brouillage = 1.0
    for _ in range(40):
        try:
            lu = {j: e.pas for j, e in bras.etats(essais=0).items()}
        except RuntimeError:
            continue
        assert all(abs(lu[j] - vrai[j]) < 5 for j in lu)


def test_regler_n_use_pas_l_eeprom(nano, bras):
    assert bras.regler("j5", {"P_Coefficient": 16}) is True
    assert bras.regler("j5", {"P_Coefficient": 16}) is False
    s = nano.servos["j5"]
    s.couper(), s.allumer()
    assert s.lire("p_coefficient") == 16


def test_un_accuse_en_retard_n_est_pas_une_mesure(nano, bras):
    """Seen on a busy machine: the empty answer to a write arrives when a reading is expected."""
    from types import SimpleNamespace

    from nano_s.moteurs import lire_bloc

    lien = SimpleNamespace(sync_read_raw_with_error=lambda *_, **k: [([], 0)])
    with pytest.raises(ConnectionError):
        lire_bloc(lien, [1], 56, 15)


def test_le_registre_18_garde_ses_autres_bits(nano, bras):
    """They tell the firmware how its motor is wired: overwritten, a brushless servo could run away."""
    s = nano.servos["j5"]
    s.ecrire("lock", 0), s.ecrire("phase", 0b11100011)
    bras.regler("j5", {"Phase": 12})
    assert s.lire("phase") == 0b11101111
    bras.regler("j5", {"Phase": 28})
    assert s.lire("phase") == 0b11111111
    assert bras.regler("j5", {"Phase": 28}) is False


@pytest.mark.parametrize("retards", [1, 100])
def test_un_etat_en_retard_ne_tue_pas_le_bus(bras, monkeypatch, retards):
    """rustypot 1.16.0 takes the late state of a servo for the register asked next, panics on its 15 bytes, and panics again
    at every later call. One late answer must cost nothing; a hundred, an ordinary bus error; then the bus works."""
    vrai, reste = virtuel.repondre, [retards]

    def en_retard(servos, demande):
        reste[0] -= 1
        return trame(1, 0, bytes(15)) if reste[0] >= 0 else vrai(servos, demande)

    monkeypatch.setattr(virtuel, "repondre", en_retard)
    if retards == 1:
        assert bras.lis("Model_Number", "j1") == 3200
    else:
        with pytest.raises(PANNES):
            bras.lis("Model_Number", "j1")
    reste[0] = 0
    assert bras.lis("ID", "j2") == 2


def test_une_reponse_en_retard_ne_decale_pas_les_suivantes(nano, bras):
    """LeRobot's own `read` gets it wrong more than once out of two (etudes/retard.py)."""
    vrai, bus = {r: bras.lis(r, "j4") for r in ("Homing_Offset", "Phase", "Max_Torque_Limit")}, nano.bus["bras"]
    echanger, tard = bus._echanger, []

    def lent(maitre, demande):
        if tard:
            time.sleep(tard.pop())
        echanger(maitre, demande)

    bus._echanger = lent
    for _ in range(8):
        tard.append(0.03)
        assert {r: bras.lis(r, "j4") for r in vrai} == vrai


def test_un_port_qui_se_libere_a_temps(nano):
    """Closed a moment ago is not another program. Still held a second later is one, and it is said."""
    port = nano.ports["bras"]
    premier = ouvrir(port, {}, 0.1)
    threading.Timer(0.3, premier.close).start()
    second = ouvrir(port, {}, 0.1)
    debut = time.monotonic()
    with pytest.raises(NanoErreur, match="un autre programme pilote déjà Nano"):
        ouvrir(port, {}, 0.1)
    assert 0.9 < time.monotonic() - debut < 5
    second.close()
