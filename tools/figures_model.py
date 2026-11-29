"""Builds the two figures of the opening: John and Marco, full body, with painted textures.

Run (Blender, or bpy as in the milestone notes):
    blender -b --factory-startup -P tools/figures_model.py
    add `-- --quick` for a fast low-resolution check (written to the temp folder)

Each figure is written as one model with separate parts, so the game can turn the head
and raise an arm without a skeleton: figure_john.bin and figure_marco.bin (groups: torso,
head, arm_l, arm_r, legs), with their painted pictures. Units: the game's model units;
x across the body (the figure's left is +x), y up, z forward (the sea side, +z); feet at
y = 0. The helpers and painting come from tug_model.py.
"""
import math
import sys
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tug_model as T  # noqa: E402  (shared helpers, painting and export)
from tug_model import V, box, cyl, ellipsoid, loft, tube, torus  # noqa: E402

PARTS = ("torso", "head", "arm_l", "arm_r", "legs")
# two kinds the tug does not use, appended so the tug's own indices do not change
T.KINDS.append(("skin", (206, 160, 128), 0.62, 0.0))
T.K["skin"] = len(T.KINDS) - 1
T.KINDS.append(("hair", (44, 34, 28), 0.78, 0.0))
T.K["hair"] = len(T.KINDS) - 1


def ring(y, rx, rz, cx=0.0, cz=0.0, n=18):
    return [V(cx + rx * math.cos(2 * math.pi * i / n), y, cz + rz * math.sin(2 * math.pi * i / n)) for i in range(n)]


def use(part):
    T.group = part


def torso(cloth, collar_kind="white", width=1.0):
    use("torso")
    rings = [
        ring(2.95, 0.42 * width, 0.24),  # hips
        ring(3.4, 0.37 * width, 0.2),  # waist
        ring(4.0, 0.5 * width, 0.25),  # chest
        ring(4.5, 0.56 * width, 0.23),  # shoulders
        ring(4.8, 0.3 * width, 0.19),  # the neck's base
    ]
    loft(rings, cloth, caps=True, bevel=0.07)
    # collar and front opening
    torus(V(0, 4.78, 0.0), (0, 1, 0), 0.27, 0.035, collar_kind, 24, 6)
    box(V(0, 3.9, 0.255), (0.05, 1.3, 0.03), collar_kind, 0.01)
    for y in (3.55, 3.95, 4.35):
        ellipsoid(V(0.0, y, 0.27), (0.03, 0.03, 0.015), collar_kind, 8, 4)
    # a belt
    torus(V(0, 3.3, 0.0), (0, 1, 0), 0.4, 0.04, "soot", 24, 6)


def neck():
    use("head")
    cyl(V(0, 4.72, 0), V(0, 4.98, 0), 0.14, "skin", seg=12)


def head(hair, fringe=False, long_hair=False):
    use("head")
    ellipsoid(V(0, 5.25, 0.0), (0.2, 0.27, 0.23), "skin", 22, 14)
    ellipsoid(V(0, 5.05, 0.06), (0.16, 0.1, 0.18), "skin", 18, 10)  # jaw
    for side in (-1, 1):
        ellipsoid(V(side * 0.2, 5.22, 0.0), (0.04, 0.08, 0.05), "skin", 10, 6)  # ears
        ellipsoid(V(side * 0.08, 5.3, 0.215), (0.045, 0.026, 0.02), "white", 12, 6)  # eyes
        ellipsoid(V(side * 0.08, 5.3, 0.232), (0.02, 0.02, 0.01), "soot", 10, 5)  # pupils
        ellipsoid(V(side * 0.09, 5.37, 0.205), (0.05, 0.012, 0.01), hair, 10, 4)  # brows
    ellipsoid(V(0, 5.2, 0.25), (0.03, 0.05, 0.04), "skin", 10, 6)  # nose
    bar_pts = [V(-0.06, 5.08, 0.215), V(0.0, 5.075, 0.225), V(0.06, 5.08, 0.215)]
    tube(bar_pts, 0.012, "soot", 6)  # mouth
    if long_hair:
        ellipsoid(V(0, 5.36, -0.04), (0.23, 0.17, 0.26), hair, 22, 12)
    else:
        ellipsoid(V(0, 5.42, -0.02), (0.21, 0.12, 0.22), hair, 22, 10)
    if fringe:
        ellipsoid(V(0, 5.46, 0.13), (0.2, 0.06, 0.1), hair, 18, 8)


def arm(side, sleeve, cuff_kind, watch=False):
    use("arm_l" if side > 0 else "arm_r")
    shoulder = V(side * 0.6, 4.5, 0.0)
    elbow = V(side * 0.68, 3.72, 0.06)
    wrist = V(side * 0.72, 3.2, 0.24)
    tube([shoulder, elbow], 0.15, sleeve, 12)
    tube([elbow, wrist], 0.13, sleeve, 12)
    ellipsoid(wrist + V(0, 0.02, 0.0), (0.16, 0.14, 0.14), cuff_kind, 14, 8)  # cuff
    ellipsoid(wrist + V(0, -0.2, 0.05), (0.1, 0.17, 0.08), "skin", 14, 8)  # hand
    if watch:
        torus(wrist + V(0, 0.0, 0.0), (0, 1, 0), 0.15, 0.03, "chrome", 16, 6)


def legs(trousers, shoes, shoe_kind):
    use("legs")
    for side in (-1, 1):
        hip = V(side * 0.2, 2.95, 0.0)
        knee = V(side * 0.21, 1.8, 0.04)
        ankle = V(side * 0.21, 0.42, 0.0)
        tube([hip, knee], 0.18, trousers, 12)
        tube([knee, ankle], 0.14, trousers, 12)
        ellipsoid(V(side * 0.21, 0.2, 0.13), (0.15, 0.14, 0.3), shoes, 16, 10)  # shoe
        box(V(side * 0.21, 0.07, 0.13), (0.3, 0.06, 0.34), shoe_kind, 0.02)  # sole


def build_john():
    torso("blue", "white")
    head("hair")
    neck()
    arm(+1, "blue", "white", watch=True)  # his left arm, with a watch
    arm(-1, "blue", "white")
    legs("soot", "soot", "soot")


def build_marco():
    torso("yellow", "orange", width=0.95)
    head("hair", fringe=True, long_hair=True)
    neck()
    arm(+1, "yellow", "orange")
    arm(-1, "yellow", "orange")
    legs("blue", "white", "white")


def export_figure(name, builder):
    for var in ("VERTS", "FACES", "FACE_KIND", "FACE_GROUP", "STREAKS"):
        getattr(T, var).clear()
    T.GROUPS = PARTS
    T.group = "torso"
    builder()
    obj = T.make_object()
    T.unwrap(obj)
    T.setup_cycles()
    T.textures(obj, name, T.SIZE, tug=False)
    T.export(obj, name, [0.0] * len(PARTS))


def main():
    np.seterr(over="ignore")
    T.OUT.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    export_figure("figure_john", build_john)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    export_figure("figure_marco", build_marco)


if __name__ == "__main__":
    main()
