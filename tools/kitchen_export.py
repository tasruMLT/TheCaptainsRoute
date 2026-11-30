"""Exports the Scene 2 kitchen (kitchen_model.py) to the game's model format.

Run:    blender -b --factory-startup -P tools/kitchen_export.py
Writes assets/models/kitchen.bin and kitchen_color.jpg, kitchen_orm.jpg, kitchen_normal.jpg.

Format: the same "TUG2" layout that render3d.js reads for tug and cruise. One part
per material. Each material owns a block of a shared colour picture, so every part
needs only one set of pictures.
Game axes: x = Blender x, y = Blender z (up), z = -Blender y (the room's open front
comes out at +z, towards the camera).
"""
import struct
import sys
from pathlib import Path

import bpy
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import kitchen_model as km  # noqa: E402

OUT = HERE.parent / "assets" / "models"
GRID = 8
BLOCK = 128
SIZE = GRID * BLOCK


def to_game(v):
    return (v.x, v.z, -v.y)


def scene_meshes():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete()
    km.build_room()
    km.build_kitchen()
    km.build_details()
    bpy.context.view_layer.update()                       # world positions, before anything is exported
    return [o for o in bpy.data.objects if o.type == "MESH"]


def material_colour(mat):
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    return np.array(bsdf.inputs["Base Color"].default_value[:3], dtype=np.float32)


def atlas_for(names):
    """Colour picture: one block per material."""
    pixels = np.zeros((SIZE, SIZE, 4), dtype=np.float32)
    pixels[..., 3] = 1.0
    centres = {}
    for i, name in enumerate(names):
        row, col = divmod(i, GRID)
        y0, x0 = row * BLOCK, col * BLOCK
        pixels[y0:y0 + BLOCK, x0:x0 + BLOCK, :3] = material_colour(bpy.data.materials[name])
        centres[name] = ((x0 + BLOCK / 2) / SIZE, (y0 + BLOCK / 2) / SIZE)
    return pixels, centres


def save_picture(name, pixels):
    image = bpy.data.images.new(name, SIZE, SIZE, alpha=False)
    image.pixels.foreach_set(pixels.ravel())
    image.file_format = "JPEG"
    image.filepath_raw = str(OUT / f"{name}.jpg")
    image.save()


def collect(objects, names, centres):
    parts = {n: {"pos": [], "nrm": [], "uv": [], "idx": []} for n in names}
    for ob in objects:
        mesh = ob.data
        if not mesh.materials:
            continue
        name = mesh.materials[0].name
        part = parts[name]
        mesh.calc_loop_triangles()
        rot = ob.matrix_world.to_3x3()
        seen = {}
        for tri in mesh.loop_triangles:
            for li in tri.loops:
                vi = mesh.loops[li].vertex_index
                if vi not in seen:
                    seen[vi] = len(part["pos"])
                    vert = mesh.vertices[vi]
                    part["pos"].append(to_game(ob.matrix_world @ vert.co))
                    part["nrm"].append(to_game((rot @ vert.normal).normalized()))
                    part["uv"].append(centres[name])
                part["idx"].append(seen[vi])
    return parts


def write_bin(parts, names):
    out = bytearray(b"TUG2")
    out += struct.pack("<I", len(names))
    for name in names:
        part = parts[name]
        n = len(part["pos"])
        out += struct.pack("<II", n, len(part["idx"]))
        out += np.asarray(part["pos"], dtype="<f4").tobytes()
        out += np.round(np.asarray(part["nrm"]) * 32767).astype("<i2").tobytes()
        out += np.round(np.asarray(part["uv"]) * 65535).astype("<u2").tobytes()
        while len(out) % 4:
            out += b"\0"
        out += np.asarray(part["idx"], dtype="<u4").tobytes()
    (OUT / "kitchen.bin").write_bytes(bytes(out))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    objects = scene_meshes()
    names = sorted({o.data.materials[0].name for o in objects if o.data.materials})
    pixels, centres = atlas_for(names)
    save_picture("kitchen_color", pixels)
    flat = np.zeros((SIZE, SIZE, 4), dtype=np.float32)
    flat[..., 3] = 1.0
    orm = flat.copy()
    orm[..., :3] = (1.0, 0.6, 0.0)                        # occlusion 1, rough 0.6, not metal
    save_picture("kitchen_orm", orm)
    normal = flat.copy()
    normal[..., :3] = (0.5, 0.5, 1.0)                     # flat surfaces
    save_picture("kitchen_normal", normal)
    parts = collect(objects, names, centres)
    write_bin(parts, names)
    print("EXPORTED", len(names), "parts", sum(len(p["idx"]) // 3 for p in parts.values()), "triangles")


if __name__ == "__main__":
    main()
