"""Anna's head for Chapter I, Scene 2 (see the character sheet): 30, a soft oval
face, hazel eyes, medium-light brown shoulder-length hair, loose and a little
waved, no make-up, John's work jacket over pale pyjamas.

Run:    blender -b --factory-startup -P tools/anna_head.py -- <out_dir> [--quick]
Writes the .blend and close-up renders to <out_dir>. Nothing goes into the game:
export follows only once the renders are approved.
"""
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import face_common as fc  # noqa: E402

FACE = {
    "w": 0.965, "jaw": 0.015, "chin_width": -0.015, "chin_flat": 0.66, "chin": 0.92, "lower": 0.80,
    "nose": 0.74, "nose_width": 0.88, "brow": 0.0026, "lip": 1.22, "cheek": 0.0062, "hollow": 0.0008,
}


def still(p, from_front, u):
    return (0.0, -1.0, 0.0)


def nothing(p, from_front, u):
    return 0.0


LOOK = {
    "name": "Anna", "seed": 30,
    "skin": 0xe6b59a, "iris": 0x434a2c, "iris_inner": 0x5a3a18, "hair": 0x6b4630,
    "lip_colour": 0xb5605a, "lip_strength": 0.72, "lip_h": 0.0084,
    "stubble": 0.0, "tired": 0.18, "lines": 0.08, "flush": 0.30, "mottle": 0.45,
    "eye_open": 1.34, "lash": 1.05, "lash_colour": 0x59392a, "lid_line": 0.40, "smile": 0.0013, "pointed_eyes": True,
    # the neck, then John's jacket, hanging open and too big, over a pale pyjama top
    "neck": 0.047, "adam": 0.0, "collar": 0x333b48, "collar_lift": 0.012,
    "collar_scale": 1.22, "collar_notch": 0.052, "under_collar": 0xb9cbd8,
    "brow_path": [(0.0110, 0.0332), (0.0240, 0.0352), (0.0375, 0.0348), (0.0490, 0.0312)],
    "brow_thick": 0.0042, "brow_hairs": 170,
    # hairline: [degrees round from the front, latitude]
    "hairline": [(0, 0.66), (25, 0.68), (45, 0.55), (62, 0.30), (76, 0.08), (90, -0.04), (110, -0.18),
                 (140, -0.46), (180, -0.56)],
    # no short locks: only the cap under the long strands
    "locks": 0, "edge_locks": 0, "lock_width": 0.0, "mess": 0.0, "hug": False,
    "flow": still, "length": nothing, "lift": nothing,
    "long": {"parting": 0.021, "strands": 390, "end": -0.150, "wave": 0.0032, "width": 0.0088, "body": 0.0085},
    "hair_rough": 0.74, "hair_shine": 0.08,
}


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = next((a for a in args if not a.startswith("--")), str(Path.cwd() / "anna_head"))
    head, lip_z = fc.build(FACE, LOOK)
    print(f"TRIANGLES {fc.triangles()}  KEYS {', '.join(k.name for k in head.data.shape_keys.key_blocks)}")
    fc.review(head, lip_z, out, quick="--quick" in args)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(Path(out) / "anna_head.blend"))


if __name__ == "__main__":
    main()
