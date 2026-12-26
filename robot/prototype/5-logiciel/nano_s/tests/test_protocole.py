"""The virtual bus against the frames Feetech publishes, byte for byte.
Sources: FT-SCS protocol page of the Feetech wiki, sections 4.1 to 4.9, and the Waveshare protocol manual (191218-0923), examples 1 to 8."""
import pytest

from nano_s.virtuel.servo import Servo, repondre

h = bytes.fromhex


def servo(id=1, position=1304, tension=12.1, temperature=30):
    s = Servo(id, "sts3215")
    s.mesurer(pas=position, tension=tension, temperature=temperature)
    return s


PUBLIES = [  # (example, request, answer)
    ("1 ping", "FF FF 01 02 01 FB", "FF FF 01 02 00 FC"),
    ("2 read position 1304", "FF FF 01 04 02 38 02 BE", "FF FF 01 04 00 18 05 DD"),
    ("3 write id by broadcast", "FF FF FE 04 03 05 01 F4", ""),
    ("4 write position, time, speed", "FF FF 01 09 03 2A 00 08 00 00 E8 03 D5", "FF FF 01 02 00 FC"),
    ("5 reg write", "FF FF 01 09 04 2A 00 08 00 00 E8 03 D4", "FF FF 01 02 00 FC"),
    ("6 action", "FF FF FE 02 05 FA", ""),
    ("9 reset turn count", "FF FF 01 02 0A F2", "FF FF 01 02 00 FC"),
    ("10 calibrate to the middle", "FF FF 01 02 0B F1", "FF FF 01 02 00 FC"),
    ("11 calibrate to 1024", "FF FF 01 04 0B 00 04 EB", "FF FF 01 02 00 FC"),
]


@pytest.mark.parametrize("nom,demande,reponse", PUBLIES, ids=[p[0] for p in PUBLIES])
def test_trames_publiees(nom, demande, reponse):
    assert repondre([servo()], h(demande)) == h(reponse)


def test_ecriture_position_vitesse():
    s = servo()
    repondre([s], h("FF FF 01 09 03 2A 00 08 00 00 E8 03 D5"))
    assert (s.lire("goal_position"), s.lire("goal_velocity")) == (2048, 1000)
    assert s.lire("torque_enable") == 1  # writing a goal turns the torque on: the trap after an emergency stop


def test_ecriture_differee_attend_action():
    s = servo()
    repondre([s], h("FF FF 01 09 04 2A 00 08 00 00 E8 03 D4"))
    assert s.lire("goal_position") == 0 and s.lire("async_write_flag") == 1
    repondre([s], h("FF FF FE 02 05 FA"))
    assert s.lire("goal_position") == 2048 and s.lire("async_write_flag") == 0


def test_ecriture_groupee_exemple_7():
    ss = [servo(i) for i in (1, 2, 3, 4)]
    trame = "FF FF FE 20 83 2A 06 01 00 08 00 00 E8 03 02 00 08 00 00 E8 03 03 00 08 00 00 E8 03 04 00 08 00 00 E8 03 58"
    assert repondre(ss, h(trame)) == b""
    assert [s.lire("goal_position") for s in ss] == [2048] * 4


def test_lecture_groupee_exemple_8():
    ss = [servo(1, 2048, 12.1, 30), servo(2, 2047, 11.9, 35)]
    assert repondre(ss, h("FF FF FE 06 82 38 08 01 02 36")) == h(
        "FF FF 01 0A 00 00 08 00 00 00 00 79 1E 55 FF FF 02 0A 00 FF 07 00 00 00 00 77 23 53"
    )


def test_somme_fausse_ignoree():
    assert repondre([servo()], h("FF FF 01 02 01 FA")) == b""


def test_deux_moteurs_au_meme_identifiant_se_brouillent():
    """TTL line shared by two talkers: a zero wins. Different positions give a wrong checksum."""
    rep = repondre([servo(1, 1304), servo(1, 2751)], h("FF FF 01 04 02 38 02 BE"))
    assert rep != h("FF FF 01 04 00 18 05 DD") and len(rep) == 8
    assert (sum(rep[2:-1]) ^ 0xFF) & 0xFF != rep[-1]


def test_calibrage_au_milieu():
    s = servo(position=700)
    repondre([s], h("FF FF 01 02 0B F1"))
    assert s.lire("present_position") == 2048


def test_eeprom_verrouillee_oubliee_a_la_coupure():
    s = servo()
    s.ecrire("lock", 1), s.ecrire("p_coefficient", 9)
    assert s.lire("p_coefficient") == 9
    s.couper(), s.allumer()
    assert s.lire("p_coefficient") == 32
    s.ecrire("lock", 0), s.ecrire("p_coefficient", 9), s.couper(), s.allumer()
    assert s.lire("p_coefficient") == 9


def test_tours_perdus_a_la_coupure():
    s = servo()
    s.ecrire("lock", 0), s.ecrire("phase", 12 | 16), s.ecrire("min_position_limit", 0), s.ecrire("max_position_limit", 0)
    s.mesurer(pas=4096 * 2 + 100)
    assert s.lire("present_position") == 8292
    s.couper(), s.allumer()
    s.mesurer(pas=4096 * 2 + 100)
    assert s.lire("present_position") == 100
