# /// script
# requires-python = ">=3.12"
# dependencies = ["mujoco==3.17.0", "numpy==2.5.5"]
# ///
"""The MuJoCo bench must reproduce the viewer's own statics, then react the right way."""
import numpy as np

from banc import defaults, load_reference, parse_variant, run

if __name__ == "__main__":
    data = load_reference()
    base = defaults(data)
    names = ["x: lest-=2", "x: lest=0", "x: bras+=30", "x: voie+=40", "x: charge=0", "x: couple_j1=10", "x: s3+=0.3"]
    ref, light, none, longer, wider, empty, weak, top = run([("ref", base)] + [parse_variant(n, base) for n in names])
    for case, got in zip(data["cases"], ref["scenarios"], strict=True):
        np.testing.assert_allclose(got["margins"], case["check"]["margins"], atol=1e-6, err_msg=case["label"])
        np.testing.assert_allclose(got["stress"], case["check"]["stress"], atol=1e-6, err_msg=case["label"])
    assert np.isclose(ref["empty"], 21.61) and np.isclose(light["empty"], 19.61)
    assert light["margins"][2] < ref["margins"][2] < wider["margins"][2]
    np.testing.assert_allclose(light["use"], ref["use"])
    np.testing.assert_allclose([light["lest"], none["lest"]], ref["lest"], atol=.01)
    # The minimum ballast must be the exact edge of the verdict.
    edge = run([parse_variant(f"x: lest={ref['lest'] + d:.4f}", base) for d in (.01, -.02)])
    assert not edge[0]["problems"] and edge[1]["problems"]
    assert longer["use"][2] > ref["use"][2] and longer["empty"] > ref["empty"]
    assert empty["use"][2] < ref["use"][2] and "J1 dépasse son couple" in weak["problems"]
    assert top["margins"][1] < ref["margins"][1] and top["use"][0] > ref["use"][0]
    # Hand check of the stretched arm: J3 carries the arm, 10 % heavier, plus the payload at 865 mm.
    arm = .25 * .19 + .3 * .38 + .22 * .55 + .11 * .72 + .12 * .82
    limit = (base["cap2"] / 9.81 - 1.1 * arm) / .865
    assert ref["front"] <= limit and ref["side"] <= ref["front"]
    for bad in ("x: lestt=2", "x: bras=0", "x: lest-=99", "x: lest"):
        try:
            parse_variant(bad, base)
        except ValueError:
            continue
        raise AssertionError(bad)
    print(len(data["cases"]), "scénarios identiques à nano-s.html, OK")
