"""Anna's body for Chapter I, Scene 2: 5'5", lean. She wears John's dark work jacket,
open and too big, its sleeves past her wrists, over pale pyjamas, with bare feet.
Built on Anna's approved head (anna_head.py).

Run:    blender -b --factory-startup -P tools/anna_body.py -- <out_dir>
Writes the .blend and whole-body and hand renders to <out_dir>. Nothing goes into the
game: export follows once the renders are approved.
"""
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import anna_head as ah  # noqa: E402
import body_common as bc  # noqa: E402
import face_common as fc  # noqa: E402

LOOK = {
    "name": "Anna", "skin": 0xe6b59a, "height": 0.95, "rough_hands": 0.0,
    "top": 0x333b48, "weave": 0.06, "top_grow": 0.0, "jacket": True, "under_shirt": 0xb9cbd8,
    "trousers": 0xc9d6e0, "boots": False, "boot": 0x000000,
    "sleeves": True, "sleeve_grow": 0.004, "cuff_extra": 0.045, "jacket_grow": 0.004,
}


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = next((a for a in args if not a.startswith("--")), str(Path.cwd() / "anna_body"))
    fc.build(ah.FACE, ah.LOOK)
    parts = fc.Parts()
    rig = bc.build_body(parts, LOOK)
    bc.finish(parts, rig, LOOK)
    print(f"TRIANGLES {fc.triangles()}")
    bc.review_body(out)
    bpy.ops.wm.save_as_mainfile(filepath=str(Path(out) / "anna_body.blend"))


if __name__ == "__main__":
    main()
