"""Builds the harbour seawall of the opening: a stone wall with a capstone, bollards,
a rail and a lamp post, with painted textures.

Run (Blender, or bpy as in the milestone notes):
    blender -b --factory-startup -P tools/seawall_model.py
    add `-- --quick` for a fast low-resolution check (written to the temp folder)

Writes assets/models/seawall.bin and seawall_color/orm/normal.jpg, loaded the same way
as the tug and barge. Units are the game's model units: x along the wall (the sea is
to +z), y up. The helpers and painting come from tug_model.py.
"""
import sys
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tug_model as T  # noqa: E402  (shared helpers, painting and export)
from tug_model import V, bar, box, cyl, rail, streak  # noqa: E402

LENGTH = 60.0  # along the wall
TOP = 3.2  # the wall's top
FACE = 0.0  # the sea face, at z = 0
DEPTH = 3.0  # how far the wall stands out over the sea
COURSE = 1.0  # a row of stones
STONE = (2.6, 1.0, 1.7)  # a stone's length, height and depth (x, y, z)


def stones():
    """Courses of dressed stone, each stone a little off its neighbours."""
    rng = T.rng
    rows = int(TOP / COURSE)
    for row in range(-2, rows):  # two courses below the water line
        y = row * COURSE + COURSE / 2
        offset = (row % 2) * STONE[0] / 2
        x = -LENGTH / 2 - offset
        while x < LENGTH / 2:
            sx = STONE[0] * rng.uniform(0.95, 1.05)
            sz = DEPTH * rng.uniform(0.92, 1.04)
            cx = x + sx / 2
            box((cx, y, FACE - sz / 2 + DEPTH * 0.25), (sx - 0.08, STONE[1] - 0.06, sz), "concrete", 0.06)
            if rng.random() < 0.35:
                streak(V(cx, y - 0.2, FACE + 0.02), rng.uniform(0.6, 1.6), rng.uniform(0.05, 0.1), rng.uniform(0.2, 0.55))
            x += sx
    # the sea wears the foot of the wall: weed and dark water-line streaks
    for x in np.linspace(-LENGTH / 2, LENGTH / 2, 40):
        streak(V(float(x), -1.2, FACE + 0.05), T.rng.uniform(0.8, 2.2), 0.08, T.rng.uniform(0.3, 0.7), T.DIRT)


def capstone():
    """The coping that runs along the top of the wall, with a worn edge."""
    box((0.0, TOP + 0.3, FACE - DEPTH * 0.2), (LENGTH + 1.0, 0.6, DEPTH * 0.6), "concrete", 0.12)
    box((0.0, TOP + 0.65, FACE - DEPTH * 0.45), (LENGTH + 1.0, 0.1, DEPTH * 0.1), "concrete", 0.04)
    for x in np.linspace(-LENGTH / 2 + 3, LENGTH / 2 - 3, 9):
        streak(V(float(x), TOP + 0.62, FACE - DEPTH * 0.4), T.rng.uniform(1.0, 2.4), 0.12, 0.6, T.DIRT)


def bollards():
    """Mooring bollards set into the coping, every 9 units, on the harbour side."""
    for x in (-24.0, -15.0, -6.0, 3.0, 12.0, 21.0):
        base = V(x, TOP + 0.6, FACE - DEPTH * 0.55)
        cyl(base, base + V(0, 0.9, 0), 0.32, "iron", seg=14)
        cyl(base + V(0, 0.9, 0), base + V(0, 1.05, 0), 0.42, "iron", seg=14)
        bar(base + V(-0.5, 0.75, -0.2), base + V(0.5, 0.75, -0.2), 0.1, "iron", 6)


def rail_and_lamp():
    """A rail along the top of the wall, on the sea side, and a lamp post at each end."""
    pts = [V(x, TOP + 0.65, FACE - DEPTH * 0.12) for x in np.linspace(-LENGTH / 2 + 0.5, LENGTH / 2 - 0.5, 90)]
    rail(pts, height=0.95, kind="iron", step=0.9, toe=False)
    for x in (-LENGTH / 2 + 2.0, LENGTH / 2 - 2.0):
        base = V(x, TOP + 0.6, FACE - DEPTH * 0.7)
        cyl(base, base + V(0, 4.6, 0), 0.14, "iron", seg=10)
        cyl(base + V(0, 4.6, 0), base + V(0, 4.8, 0), 0.28, "iron", seg=10)
        box(base + V(0, 5.0, 0), (0.6, 0.5, 0.6), "iron", 0.08)


def build():
    T.group = "low"
    stones()
    capstone()
    bollards()
    rail_and_lamp()


def main():
    np.seterr(over="ignore")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    T.OUT.mkdir(parents=True, exist_ok=True)
    build()
    obj = T.make_object()
    T.unwrap(obj)
    print("unwrapped")
    T.setup_cycles()
    T.textures(obj, "seawall", T.SIZE, tug=False)
    T.export(obj, "seawall", [0.0] * len(T.GROUPS))


if __name__ == "__main__":
    main()
