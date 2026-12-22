# /// script
# requires-python = ">=3.11"
# dependencies = ["mujoco==3.17.0", "numpy==2.5.5"]
# ///
"""Matched grip comparisons plus out-of-grid sensitivity checks."""

import argparse
import json
from collections import Counter

import numpy as np
from control import H, W
from domestic import ITEMS, OUTPUT, VARIANTS, transport
from grip_upgrade import align, track

RESULT = OUTPUT.with_name("grip-data.js")
MODES = {
    "center": {"center": True},
    "pads": {"pad": 2.0},
    "edges": {"contours": True},
    "all": {"pad": 2.0, "center": True, "contours": True},
}


def verify():
    # Match the published reference, including its original noise sequence.
    ref = json.loads(
        OUTPUT.read_text().removeprefix("const domesticData = ").removesuffix(";\n")
    )["items"]
    trials = {}
    for mode, options in [("reference", {}), *MODES.items()]:
        rows = [transport(key, v, **options) for key in ITEMS for v in VARIANTS]
        if mode == "reference":
            assert json.loads(json.dumps(rows)) == ref
        print(mode, dict(Counter(r["status"] for r in rows)), flush=True)
        for r, old in zip(rows, ref, strict=True):
            assert (r["id"], r["variant"]) == (old["id"], old["variant"])
            if r["status"] == "held":
                assert r["lifted"] and r["decision"] == "confirm"
            if old["status"] == "wide":
                assert r["status"] == "wide" and not r["frames"]
            if old["status"] == "held":
                assert r["status"] == "held", (mode, r["id"], r["variant"])
        trials[mode] = rows
    return trials


def stress():
    # Different seeds, signed sub-grid offsets and an incorrect nominal diameter.
    residuals = []
    for key in ["spice", "cup", "bottle"]:
        for error in (-2, 2):
            for i, dx in enumerate([-8.5, -4.5, 2.4, 7.3]):
                r = transport(
                    key,
                    "offgrid",
                    **MODES["all"],
                    seed=929 + i,
                    setup=(dx, 1),
                    calibration=error,
                )
                assert r["status"] == "held", (key, dx, error, r["status"])
                residuals.append(abs(dx - r["align"]))
    assert max(residuals) <= 1.5
    blind = [np.full((H, W, 3), v, dtype=np.uint8) for v in [0, 128, 255]]
    strip = blind[-1].copy()
    strip[8:42] = 55
    for rgb in [*blind, strip]:
        assert track(rgb)[0] is None
        assert align(rgb, 150, 54) is None
    tones = {}
    for level in [55, 125, 155, 190]:
        results = []
        for mu in (0.42, 0.005):
            for i, dx in enumerate([0, 4, 8]):
                item = list(ITEMS["remote"])
                item[3], item[4] = mu, [level] * 3
                r = transport(
                    "remote",
                    "gray",
                    specimen=item,
                    setup=(dx, 1),
                    seed=215 + i,
                    **MODES["all"],
                )
                if mu < 0.01:
                    assert r["decision"] != "confirm" and not r["lifted"]
                elif level <= 125:
                    assert r["status"] == "held"
                elif level == 190:
                    assert r["status"] == "unknown"
                results.append(r["status"])
        tones[level] = results
    assert track(None)[0] is None
    # Compare pad hypotheses without changing the table or object friction.
    sweep = {}
    for key in ["carton", "cup", "bottle"]:
        sweep[key] = [
            transport(key, "slick", center=True, contours=True, pad=g)["status"]
            for g in [1, 1.5, 2, 2.5, 3]
        ]
    print("Sensitivity:", max(residuals), tones, sweep)
    return {
        "residuals": np.round(residuals, 2).tolist(),
        "tones": tones,
        "sweep": sweep,
    }


def compact(trials):
    # Reuse unchanged traces from domestic-data.js, and identical images across runs.
    images = {}
    runs = {}
    for mode in MODES:
        entries = []
        for i, row in enumerate(trials[mode]):
            old = trials["reference"][i]
            if row["frames"] == old["frames"]:
                row = {**row, "frames": None}
            else:
                for f in row["frames"]:
                    if f["png"]:
                        f["png"] = images.setdefault(f["png"], len(images))
            if row.get("preview"):
                row["preview"] = images.setdefault(row["preview"], len(images))
            entries.append(row)
        runs[mode] = entries
    return {"runs": runs, "images": list(images)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    data = compact(verify())
    data["stress"] = stress()
    body = (
        "const gripData = "
        + json.dumps(data, allow_nan=False, separators=(",", ":"))
        + ";\n"
    )
    if args.write:
        RESULT.write_text(body)
    else:
        assert RESULT.read_text() == body, "Rebuild the grip results with --write"
