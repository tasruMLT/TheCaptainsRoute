"""John's head for Chapter I, Scene 2 (see the character sheet): 32, broad and
square in the face, blue-grey eyes, short dark brown hair, overnight stubble,
tired but watchful.

Run:    blender -b --factory-startup -P tools/john_head.py -- <out_dir> [--quick]
Writes the .blend and close-up renders to <out_dir>. Nothing goes into the game:
export follows only once the renders are approved.
"""
import math
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import face_common as fc  # noqa: E402

FACE = {
    "w": 1.0, "jaw": 0.17, "chin_width": 0.17, "chin_flat": 0.55, "chin": 1.18,
    "nose": 0.98, "nose_width": 1.04, "brow": 0.0068, "lip": 0.85, "cheek": 0.0064, "hollow": 0.0046,
}


def flow(p, from_front, u):
    """Short and practical: pushed forward and a little across on top, down at the sides."""
    x, y, z = p
    if y > 0.075:
        return (0.55, -0.15, 0.8)
    if abs(from_front) < 45:
        return (0.5, 0.2, 0.7)
    return (0.1 * math.copysign(1, x), -1.0, -0.25)


def length(p, from_front, u):
    return 0.021 if p[1] > 0.065 else 0.012


def lift(p, from_front, u):
    return 0.0022 if p[1] > 0.07 and abs(from_front) < 90 else 0.0003


LOOK = {
    "name": "John", "seed": 32,
    # the boy on the seawall has 0x56778a: the same blue-grey, greyer and deeper with the years
    "skin": 0xd39a7a, "iris": 0x425058, "hair": 0x2e1d13,
    "lip_colour": 0x9c4f49, "lip_strength": 0.62, "lip_h": 0.0072,
    "stubble": 1.0, "tired": 0.42, "lines": 0.75, "flush": 0.20,
    "neck": 0.062, "adam": 1.0, "collar": 0x2b3140, "collar_lift": 0.024,
    "brow_path": [(0.0090, 0.0272), (0.022, 0.0300), (0.036, 0.0308), (0.0495, 0.0272)],
    "brow_thick": 0.0070, "brow_hairs": 170,
    # hairline: [degrees round from the front, latitude]
    "hairline": [(0, 0.76), (25, 0.74), (45, 0.62), (62, 0.34), (76, 0.16), (84, 0.02), (92, 0.28),
                 (112, 0.22), (128, -0.14), (150, -0.44), (180, -0.50)],
    "locks": 1200, "edge_locks": 260, "lock_width": 0.0022, "mess": 0.13, "hug": False,
    "flow": flow, "length": length, "lift": lift,
}


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = next((a for a in args if not a.startswith("--")), str(Path.cwd() / "john_head"))
    head, lip_z = fc.build(FACE, LOOK)
    print(f"TRIANGLES {fc.triangles()}  KEYS {', '.join(k.name for k in head.data.shape_keys.key_blocks)}")
    fc.review(head, lip_z, out, quick="--quick" in args)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(Path(out) / "john_head.blend"))


if __name__ == "__main__":
    main()
