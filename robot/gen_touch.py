"""Generate the separate A06 detail meshes. Same environment as gen_capteurs.py."""
import base64
import json
from pathlib import Path

import numpy as np
import trimesh

import nano_arm as hand

HERE = Path(__file__).parent
Z = hand.TOUCH_Z
SCALE = 200


def pack(mesh):
    # Store model coordinates at 5 µm resolution to keep the mating faces coincident.
    v, index = np.unique(np.rint(mesh.vertices * SCALE).astype('<i2'), axis=0, return_inverse=True)
    f = index.reshape(-1)[mesh.faces]
    a, b, c = f.T
    f = f[(a != b) & (b != c) & (a != c)]
    assert len(v) < 65536 and abs(mesh.vertices).max() * SCALE < 32767
    return [base64.b64encode(buf.tobytes()).decode() for buf in (v, f.astype('<u2'))]


def block(lo, hi):
    return trimesh.creation.box(bounds=[lo, hi])


def cylinder(start, end, radius, y=0, z=Z):
    return trimesh.creation.cylinder(radius=radius, sections=96, segment=[[start,y,z],[end,y,z]])


def build():
    cap = hand.touch_insert()
    finger = hand.fixed_finger()
    # Split the external envelope at the actual contact surface, including the tongue.
    core = hand.carve(finger, cap)
    palm = hand.carve(hand.palm(), cap)
    assert core.is_volume and palm.is_volume and cap.is_volume
    assert np.isclose(core.volume + cap.volume, finger.volume)
    assert np.isclose(core.bounds[1,0], hand.TIP_X)
    assert np.allclose(cap.bounds[:,0], [hand.TOUCH_SEAT, hand.TOUCH_X])
    assert (hand.TOUCH_SEAT, hand.TIP_X, hand.TOUCH_X, Z) == (135, 139, 143, -8.2)
    crop = block([-60,-60,-60],[115,60,60])
    detail = hand.carve(core, crop)
    remove_front = block([90,-60,-60],[160,0,60])
    section = hand.carve(detail,remove_front)
    half = hand.carve(cap,remove_front)
    assert np.isclose(half.volume*2,cap.volume)
    assert np.isclose(section.volume*2,detail.volume)
    moving = hand.jaw()
    # Concentric J7 axis marks from the dimensioned side elevation.
    hx, _, hz = hand.HINGE
    def pivot(radius, width):
        return trimesh.creation.cylinder(radius=radius, sections=64,
                                         segment=[[hx, -width, hz], [hx, width, hz]])

    x,y,z = hand.PALM_LENS
    window = hand.loft((x-.1,y,z,8,6,3),(x+.1,y,z,8,6,3))
    # Section through a sample button, cut at the centre to expose the travel.
    # Panel at 141, depressed button surface at 142.5. Compress the last 4 mm by 0.5.
    panel = hand.carve(block([141,0,Z-12],[145,12,Z+12]),cylinder(140,146,6))
    button = hand.carve(cylinder(142.5,148,5.5),remove_front)
    pressed = cap.copy()
    pressed.vertices[:,0] -= np.maximum(0,pressed.vertices[:,0]-hand.TIP_X)*.125
    assert np.isclose(pressed.bounds[1,0],button.bounds[0,0])
    meshes = dict(wrist=hand.wrist(), palm=palm, jaw=moving, axis=pivot(10/3,22.43),
                  center=pivot(4/3,22.46), glass=window,
                  lens=cylinder(x+.11,x+.6,4.8,y,z), pupil=cylinder(x+.6,x+.62,3.8,y,z),
                  finger=detail, tip=cap, cutFinger=section, cutTip=half,
                  pressed=pressed,panel=panel,button=button)
    upper = [(round(x, 5), round(h, 5)) for x, h in hand.tongue_profile() if h > 0]
    return dict(scale=SCALE, hinge=hand.HINGE.tolist(), profile=upper, axisZ=Z,
                meshes={name: pack(mesh) for name, mesh in meshes.items()})


if __name__ == '__main__':
    data = json.dumps(build(), separators=(',',':'))
    (HERE/'touch-data.js').write_text('const TOUCH_PARTS = '+data+';\n')
