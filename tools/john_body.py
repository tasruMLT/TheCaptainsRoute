"""John's body for Chapter I, Scene 2: broad-shouldered, 5'11", a navy knit work shirt,
dark wool work trousers, worn leather boots and rough working hands. Built on John's
approved head (john_head.py).

Run:    blender -b --factory-startup -P tools/john_body.py -- <out_dir>
Writes the .blend and whole-body and hand renders to <out_dir>. Nothing goes into the
game: export follows once the renders are approved.
"""
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import body_common as bc  # noqa: E402
import face_common as fc  # noqa: E402
import john_head as jh  # noqa: E402

LOOK = {
    "name": "John", "skin": 0xd39a7a, "height": 1.0, "rough_hands": 1.0,
    "top": 0x22304d, "weave": 0.10, "top_grow": 0.006, "jacket": False, "under_shirt": 0xd8dde4,
    "trousers": 0x3b3c40, "boots": True, "boot": 0x3a2418,
    "sleeves": True, "sleeve_grow": 0.006, "cuff_extra": 0.0, "jacket_grow": 0.0,
}


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = next((a for a in args if not a.startswith("--")), str(Path.cwd() / "john_body"))
    fc.build(jh.FACE, jh.LOOK)
    parts = fc.Parts()
    rig = bc.build_body(parts, LOOK)
    bc.finish(parts, rig, LOOK)
    print(f"TRIANGLES {fc.triangles()}")
    bc.review_body(out)
    bpy.ops.wm.save_as_mainfile(filepath=str(Path(out) / "john_body.blend"))


if __name__ == "__main__":
    main()
