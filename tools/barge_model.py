"""Builds the harbour barge that the tug tows: a detailed model with painted textures.

Run (in Blender, or with bpy as in the milestone notes):
    blender -b --factory-startup -P tools/barge_model.py
    add `-- --quick` for a fast low-resolution check (written to the temp folder)

Writes assets/models/barge.bin and barge_color/orm/normal.jpg, which render3d.js loads
the same way as the tug. Coordinates are the game's own model units, as in the tug:
x forward, y up, z to starboard. The helpers and the painting come from tug_model.py,
so the barge's paint, wear and export match the tug's.
"""
import sys
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tug_model as T  # noqa: E402  (the shared helpers, painting and export)
from tug_model import V, bar, box, cyl, lifebuoy, loft, rail, streak, torus  # noqa: E402

HALF_LENGTH = 18.0  # 36 units long
HALF_BEAM = 6.0  # 12 units wide
KEEL = -2.6  # the flat bottom
DECK = 1.3  # the deck at amidships
HATCHES = (-11.0, 0.0, 11.0)  # the cargo hatches along the deck


def section(x):
    """One cross-section of the hull at x: a flat bottom, a rounded chine, straight sides
    and a bulwark at the deck edge. The ends taper slightly, and the deck rises a
    little towards the bow."""
    taper = 1 - 0.1 * max(0.0, (abs(x) - 12.0) / 6.0) ** 2
    w = HALF_BEAM * taper
    d = DECK + 0.35 * max(0.0, (x - 10.0) / 8.0) ** 2
    wb = w * 0.82
    k = KEEL
    return [
        V(x, k, -wb), V(x, k, wb), V(x, k + 0.9, w), V(x, d - 0.5, w),
        V(x, d, w - 0.5), V(x, d, -(w - 0.5)), V(x, d - 0.5, -w), V(x, k + 0.9, -w),
    ]


def deck_height(x):
    return DECK + 0.35 * max(0.0, (x - 10.0) / 8.0) ** 2


def hull():
    xs = [-HALF_LENGTH + i * (2 * HALF_LENGTH) / 14 for i in range(15)]
    loft([section(x) for x in xs], "hull", caps=True, bevel=0.25)
    # the deck plating, on top of the hull's deck face (grit and paint lines)
    box((0.0, DECK + 0.03, 0.0), (2 * HALF_LENGTH - 1.6, 0.05, 2 * (HALF_BEAM - 0.6)), "deck", 0.0)
    # the bulwark caps and the rub strake along both sides
    for side in (-1, 1):
        z = side * (HALF_BEAM - 0.25)
        for x0, x1 in ((-HALF_LENGTH + 0.6, HALF_LENGTH - 0.6),):
            bar(V(x0, DECK + 0.02, z), V(x1, deck_height(x1) + 0.02, z), 0.2, "trim", 8)
        for i in range(12):
            x = -15.0 + i * 2.8
            streak(V(x, KEEL + 1.8, side * (HALF_BEAM * 0.9)), 0.8 + (i % 3) * 0.4, 0.12, 0.45 + 0.1 * (i % 4))
    # the waterline: a dark antifoul band under the hull
    for side in (-1, 1):
        for x in (-16.0, -8.0, 0.0, 8.0, 16.0):
            streak(V(x, KEEL + 0.4, side * (HALF_BEAM * 0.8)), 3.0, 0.2, 0.7)


def hatches():
    for x in HATCHES:
        top = DECK + 0.5
        w, half_len = 4.2, 3.4  # coaming outside size: half-width in z, half-length in x
        for sx in (-1, 1):  # the two ends of the coaming
            box((x + sx * half_len, top, 0.0), (0.4, 0.9, 2 * w), "steel", 0.06)
        for sz in (-1, 1):  # the two long sides
            box((x, top, sz * w), (2 * half_len, 0.9, 0.4), "steel", 0.06)
        # the cover, with its stiffeners and hatch clamps
        box((x, top + 0.2, 0.0), (2 * half_len - 0.5, 0.22, 2 * w - 0.5), "iron", 0.05)
        for z in (-2.2, 0.0, 2.2):
            bar(V(x - half_len + 0.4, top + 0.35, z), V(x + half_len - 0.4, top + 0.35, z), 0.07, "iron", 6)
        for sx in (-1, 1):
            for sz in (-1, 1):
                for k in (-1.4, 1.4):
                    cyl(V(x + sx * half_len * 0.8 + k * 0.3, top + 0.9, sz * w), V(x + sx * half_len * 0.8 + k * 0.3, top + 1.05, sz * w), 0.16, "iron", seg=8)
        streak(V(x, top + 0.1, -w - 0.25), 3.0, 0.2, 0.5, T.DIRT)


def bitts_and_bollards():
    # a pair of bitts at each end of the deck, for the tow's line
    for x in (-HALF_LENGTH + 2.0, HALF_LENGTH - 2.0):
        for z in (-2.6, 2.6):
            base = V(x, deck_height(x), z)
            cyl(base, base + V(0, 1.7, 0), 0.22, "iron", seg=10)
            cyl(base + V(0, 1.7, 0), base + V(0, 1.85, 0), 0.3, "iron", seg=10)
        bar(V(x, deck_height(x) + 1.55, -2.6), V(x, deck_height(x) + 1.55, 2.6), 0.14, "iron", 8)
    # the towing bollard at the bow: a heavy post with two horns
    bow = V(HALF_LENGTH - 4.0, deck_height(HALF_LENGTH - 4.0), 0.0)
    cyl(bow, bow + V(0, 1.6, 0), 0.5, "iron", seg=16)
    cyl(bow + V(0, 1.6, 0), bow + V(0, 1.85, 0), 0.62, "iron", seg=16)
    for z in (-0.7, 0.7):
        bar(bow + V(-0.3, 1.5, z * 0.4), bow + V(0.55, 1.5, z * 1.2), 0.2, "iron", 8)
    # fairleads: rings in the bulwark where the lines run out
    for side in (-1, 1):
        for x in (-14.0, -7.0, 0.0, 7.0, 14.0):
            torus(V(x, deck_height(x) + 0.6, side * (HALF_BEAM + 0.1)), (0, 0, 1), 0.36, 0.06, "iron", 18, 6)


def rails():
    for side in (-1, 1):
        z = side * (HALF_BEAM - 0.5)
        pts = [V(x, deck_height(x), z) for x in (-HALF_LENGTH + 1.0 + i * 0.5 for i in range(int((2 * HALF_LENGTH - 2) / 0.5) + 1))]
        rail(pts, height=0.95, kind="white", step=0.85, toe=True)


def lifebuoys_and_ladder():
    lifebuoy(V(HALF_LENGTH - 0.8, DECK + 1.6, 0.0), (1, 0, 0))
    lifebuoy(V(-HALF_LENGTH + 0.8, DECK + 1.6, 0.0), (-1, 0, 0))
    # a ladder down the side at the stern, from the deck to the bottom of the bulwark
    x0 = -HALF_LENGTH + 1.5
    for k in range(8):
        y = DECK + 0.25 + k * 0.42
        bar(V(x0 - 0.35, y, -HALF_BEAM - 0.05), V(x0 + 0.35, y, -HALF_BEAM - 0.05), 0.04, "steel", 6)
    bar(V(x0 - 0.35, DECK, -HALF_BEAM - 0.05), V(x0 - 0.35, DECK + 3.4, -HALF_BEAM - 0.05), 0.05, "steel", 6)
    bar(V(x0 + 0.35, DECK, -HALF_BEAM - 0.05), V(x0 + 0.35, DECK + 3.4, -HALF_BEAM - 0.05), 0.05, "steel", 6)


def rust_and_dirt():
    rng = T.rng
    for side in (-1, 1):
        for _ in range(26):
            x = rng.uniform(-HALF_LENGTH + 1.5, HALF_LENGTH - 1.5)
            y = rng.uniform(KEEL + 1.0, DECK - 0.6)
            streak(V(x, y, side * (HALF_BEAM * 0.96)), rng.uniform(0.8, 2.6), rng.uniform(0.05, 0.13), rng.uniform(0.25, 0.7))
    for x in np.linspace(-HALF_LENGTH + 2, HALF_LENGTH - 2, 9):
        streak(V(float(x), DECK + 0.04, 0.0), 2.0, 0.5, 0.25, T.DIRT)


def build():
    T.group = "low"
    hull()
    hatches()
    bitts_and_bollards()
    rails()
    lifebuoys_and_ladder()
    rust_and_dirt()


def main():
    np.seterr(over="ignore")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    T.OUT.mkdir(parents=True, exist_ok=True)
    build()
    obj = T.make_object()
    T.unwrap(obj)
    print("unwrapped")
    T.setup_cycles()
    T.textures(obj, "barge", T.SIZE, tug=False)
    T.export(obj, "barge", [0.0] * len(T.GROUPS))


if __name__ == "__main__":
    main()
