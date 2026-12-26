"""A light body for the virtual servos: MuJoCo for J1 to J7 on a base that cannot tip, plain kinematics for the wheels.

Same contract as the full twin (`07-jumeau/INTERFACE.md`): `etape(orders, dt) -> measures`, everything at the servo's
output shaft, in SI units. It is there to exercise the software, not to prove that Nano holds: use the twin for that.
"""

import math

import mujoco
import numpy as np

from ..config import AXES, DEMI_EMPATTEMENT, DEMI_VOIE, POSES, RAYON_ROUE, RENDEMENT, ROUES, SERVOS

RESISTANCE = 0.05  # Ω, battery and wires. Estimated
# Centres of mass and masses, from the bench (`banc/historique.csv`, last line of 25 December 2026). Estimated, never weighed.
XML = """
<mujoco><compiler angle="radian"/><option timestep="0.001" integrator="implicitfast" gravity="0 0 -9.81"/>
<worldbody>
 <body name="s2" pos="0 0 .723"><joint name="j1" axis="1 0 0"/><geom type="sphere" size=".02" mass=".537" pos="-.168 0 .0925"/><geom type="sphere" size=".02" mass=".56" pos="-.261 0 .2"/>
 <body name="s3" pos="-.261 0 .261"><joint name="j2" axis="0 0 -1"/><geom type="sphere" size=".02" mass=".593" pos=".083 0 .158"/>
 <body name="bras" pos=".261 0 .261"><joint name="j3" axis="0 1 0"/><geom type="sphere" size=".02" mass=".56"/><geom type="sphere" size=".02" mass=".284" pos=".19 0 0"/><geom type="sphere" size=".02" mass=".21" pos=".37 0 0"/>
 <body name="avant_bras" pos=".38 0 0"><joint name="j4" axis="0 1 0"/><geom type="sphere" size=".02" mass=".162" pos=".17 0 0"/><geom type="sphere" size=".02" mass=".0745" pos=".34 0 0"/>
 <body name="poignet" pos=".34 0 0"><joint name="j5" axis="0 1 0"/><geom type="sphere" size=".02" mass=".09" pos=".03 0 0"/>
 <body name="main"><joint name="j6" axis="-1 0 0"/><geom type="sphere" size=".02" mass=".228" pos=".1 0 0"/><geom name="charge" type="sphere" size=".02" mass=".0001" pos=".15 0 0"/>
 <body name="doigt" pos=".1165 0 -.0215"><joint name="j7" axis="0 1 0"/><geom type="sphere" size=".01" mass=".05" pos=".04 0 0"/>
 </body></body></body></body></body></body></body>
</worldbody></mujoco>"""  # noqa: E501
FROTTEMENT = 0.05  # static friction seen from the output, as a share of the stall torque. Estimated.


class Corps:
    AXES = list(AXES)
    ROUES = list(ROUES)

    def __init__(self, pose: dict | str = "repos", charge: float = 0.0, chauffe: float = 1.0):
        """`charge`: kg in the hand. `chauffe`: 1 for real heating, more to see a servo get hot within a test. Someone holds
        each joint until its servo has its torque for the first time (`tenus`)."""
        self.tenus = set(self.AXES)
        self.m = mujoco.MjModel.from_xml_string(XML)
        for i, a in enumerate(AXES.values()):
            s = SERVOS[a.modele]
            self.m.dof_armature[i] = 0.01 * a.reduction**2
            self.m.dof_frictionloss[i] = FROTTEMENT * s.calage * a.reduction
        self.m.body_mass[self.m.body("main").id] += charge
        self.d = mujoco.MjData(self.m)
        self.d.qpos[:] = np.radians([({**POSES["repos"], **pose} if isinstance(pose, dict) else POSES[pose])[j] for j in self.AXES])
        self.reduction = {j: a.reduction for j, a in AXES.items()} | dict.fromkeys(ROUES, 1.0)
        self.servo = {j: SERVOS[a.modele] for j, a in {**AXES, **ROUES}.items()}
        self.chauffe, self.alim_moteurs, self.tension_batterie, self.courant = chauffe, True, 12.2, 0.0  # V at rest, A
        self.angle_roue, self.vitesse_roue, self.base = dict.fromkeys(ROUES, 0.0), dict.fromkeys(ROUES, 0.0), np.zeros(3)
        self.temperature = dict.fromkeys(self.servo, 25.0)
        self.surcharge = dict.fromkeys(self.servo, 0.0)
        self.butee_doigt = 0.0  # degrees: an object between the fingers stops J7 there
        self.calees: set[str] = set()  # wheels against a wall
        self.bloques: dict[str, float] = {}  # joint: rad where it is blocked dead
        self.sortie = dict.fromkeys(self.AXES, 0.0)  # N·m, the most the motor has given behind its block. A test may reset it
        self.mur, self.pousse = None, 0.0  # (angle, sign, N·m/rad): something in the way of J1; what it is pushed with, N·m
        pos = self._positions()
        self.ordres = {
            j: dict(mode="vitesse" if j in ROUES else "position", cible=0.0 if j in ROUES else pos[j], vitesse=0.0, accel=0.0, actif=False, limite=1.0)
            for j in self.servo
        }
        self.profil = dict(pos)
        self.vitesse_profil = dict.fromkeys(self.AXES, 0.0)

    def _positions(self) -> dict[str, float]:
        return {j: float(self.d.qpos[i]) * self.reduction[j] for i, j in enumerate(self.AXES)} | self.angle_roue

    def etape(self, consignes: dict, dt: float) -> dict:
        for j, c in consignes.items():
            if c.get("actif") and not self.ordres[j]["actif"] and j in self.profil:
                self.profil[j] = self._positions()[j]
            self.ordres[j].update(c)
        couple = dict.fromkeys(self.servo, 0.0)
        h = self.m.opt.timestep
        self.tenus -= {j for j in self.tenus if self.ordres[j]["actif"]}
        tenus = [self.AXES.index(j) for j in self.tenus]
        la = self.d.qpos[tenus].copy()
        for _ in range(round(dt / h)):
            pos = self._positions()
            for i, j in enumerate(self.AXES):
                couple[j] = self._moteur(j, pos[j], float(self.d.qvel[i]) * self.reduction[j], h)
                self.d.qfrc_applied[i] = couple[j] * self.reduction[j]
                self.sortie[j] = max(self.sortie[j], abs(couple[j]) * self.reduction[j] * (RENDEMENT if self.reduction[j] > 1 else 1))
            if self.mur:
                angle, signe, raideur = self.mur
                enfonce = (float(self.d.qpos[0]) - angle) * signe
                self.pousse = max(0.0, raideur * enfonce + 0.02 * raideur * float(self.d.qvel[0]) * signe) if enfonce > 0 else 0.0
                self.d.qfrc_applied[0] -= signe * self.pousse
            mujoco.mj_step(self.m, self.d)
            self.d.qpos[tenus], self.d.qvel[tenus] = la, 0.0
            for j, a in self.bloques.items():
                self.d.qpos[self.AXES.index(j)], self.d.qvel[self.AXES.index(j)] = a, 0.0
            self._butees()
            if self.butee_doigt and math.degrees(self.d.qpos[6]) < self.butee_doigt:
                self.d.qpos[6], self.d.qvel[6] = math.radians(self.butee_doigt), max(0.0, self.d.qvel[6])
        self._rouler(couple, dt)
        return self._mesures(couple, dt)

    def _butees(self) -> None:
        for i, a in enumerate(AXES.values()):
            lo, hi = math.radians(a.mini - 3), math.radians(a.maxi + 3)
            if not lo <= self.d.qpos[i] <= hi:
                self.d.qpos[i], self.d.qvel[i] = min(max(self.d.qpos[i], lo), hi), 0.0

    def _moteur(self, j: str, p: float, w: float, h: float) -> float:
        """Position loop of the firmware: a speed-limited target, then a stiff spring, then the torque-speed line."""
        o, s = self.ordres[j], self.servo[j]
        if not (o["actif"] and self.alim_moteurs) or self.temperature[j] > s.t_max:
            return -0.02 * s.calage * w  # nothing drives: the gearbox only drags
        volts = (self.tension_batterie - RESISTANCE * self.courant) / 12  # the sheet is given at 12 V
        if o["mode"] == "vitesse":
            self.profil[j] = p
            duty = max(-o["limite"], min(o["limite"], (3 * o["cible"] - 2 * w) / s.a_vide))
            return s.calage * (duty * volts - w / s.a_vide)
        v = o["vitesse"] or s.a_vide
        ecart = o["cible"] - self.profil[j]
        v = min(v, math.sqrt(2 * (o["accel"] or 1e3) * abs(ecart)))  # brake in time
        self.vitesse_profil[j] += max(-(o["accel"] or 1e3) * h, min((o["accel"] or 1e3) * h, math.copysign(v, ecart) - self.vitesse_profil[j]))
        pas = self.vitesse_profil[j] * h
        self.profil[j] = o["cible"] if abs(ecart) <= abs(pas) else self.profil[j] + pas
        duty = max(-o["limite"], min(o["limite"], (self.profil[j] - p) / math.radians(6)))
        self.surcharge[j] = self.surcharge[j] + h if abs(duty) > 0.8 else 0.0
        if self.surcharge[j] > 2.0:  # firmware: 2 s above 80 % of the stall torque, then 20 %
            duty *= 0.2
        return s.calage * (duty * volts - w / s.a_vide)

    def _rouler(self, couple: dict, dt: float) -> None:
        for r in self.ROUES:
            o, s = self.ordres[r], self.servo[r]
            actif = o["actif"] and self.alim_moteurs
            permis = o["limite"] * s.a_vide  # a share of the voltage, hence of the speed too
            but = max(-permis, min(permis, o["cible"])) if actif and r not in self.calees else 0.0
            if o["mode"] == "position" and actif:  # step mode: go to a point, then stop
                reste = o["cible"] - self.angle_roue[r]
                but = math.copysign(min(o["vitesse"] or s.a_vide, abs(reste) / dt), reste)
            if r in self.calees and actif and o["cible"]:
                couple[r] = math.copysign(o["limite"] * s.calage, o["cible"])
            self.vitesse_roue[r] += (but - self.vitesse_roue[r]) * min(1.0, dt / 0.05)
            self.angle_roue[r] += self.vitesse_roue[r] * dt
        g, d, ag, ad = (self.vitesse_roue[r] * (1 if r.endswith("g") else -1) * RAYON_ROUE for r in self.ROUES)
        vx, vy, wz = (g + d + ag + ad) / 4, (-g + d + ag - ad) / 4, (-g + d - ag + ad) / 4 / (DEMI_EMPATTEMENT + DEMI_VOIE)
        c, s_ = math.cos(self.base[2]), math.sin(self.base[2])
        self.base += np.array([c * vx - s_ * vy, s_ * vx + c * vy, wz]) * dt

    def _mesures(self, couple: dict, dt: float) -> dict:
        pos, mes = self._positions(), {}
        for i, j in enumerate(self.servo):
            s, part = self.servo[j], couple[j] / self.servo[j].calage
            w = float(self.d.qvel[i]) * self.reduction[j] if i < 7 else self.vitesse_roue[j]
            # heat: rated torque settles 35 °C above the room, with a time constant of 8 minutes. Estimated.
            chaud = 25 + 35 * (part * s.calage / s.nominal) ** 2
            self.temperature[j] += (chaud - self.temperature[j]) * min(1.0, dt * self.chauffe / 480)
            # `charge`: share of the battery's voltage given to the motor, as in register 60. The rest is the torque.
            mes[j] = dict(
                position=pos[j], vitesse=w, charge=max(-1, min(1, (part + w / s.a_vide) * 12 / self.tension_batterie)), tension=self.tension_batterie - RESISTANCE * self.courant, temperature=self.temperature[j],
                courant=abs(part) * s.courant, couple=couple[j], en_mouvement=abs(w) > 0.02,
                protection="surcharge" if self.surcharge[j] > 2.0 else "",
            )  # fmt: skip
        self.courant = sum(m["courant"] for m in mes.values())
        mes["monde"] = dict(base=self.base.copy(), articulations={j: float(self.d.qpos[i]) for i, j in enumerate(self.AXES)})
        return mes
