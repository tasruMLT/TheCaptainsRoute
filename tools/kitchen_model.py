"""The kitchen for Chapter I, Scene 2 ("The Flat"): a small room before dawn, window
in the back wall, the fridge with the house brochure, the stove with a cooling kettle,
the table with study books and a cold cup of tea.

Run:    blender -b --factory-startup -P tools/kitchen_model.py -- <out_dir>
Writes kitchen.blend and review renders to <out_dir>. Nothing goes into the game
until the renders are approved.
Coordinates: metres, Z up, the room runs from y = 0 (front, open) to y = 1.7 (back wall).
"""
import math
import os
import sys

import bmesh
import bpy
from mathutils import Vector

OUT = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else os.path.join(os.getcwd(), "kitchen")
os.makedirs(OUT, exist_ok=True)

ROOM_W = 2.0           # half width (x from -2 to 2)
ROOM_D = 1.7           # depth (y from 0 to 1.7)
ROOM_H = 2.9
WINDOW = (-0.7, 0.7, 1.0, 2.0)   # x from, x to, z from, z to, on the back wall
DOOR_Y0, DOOR_Y1, DOOR_H = 0.05, 0.75, 2.05   # the doorway in the left wall (front to back: y)
TABLE_X = 0.2                   # the middle of the table, across the room
TABLE_TOP = 0.75                # table top height
SEAT = 0.46                     # chair seat height
WORKTOP = 0.92                  # kitchen worktop height


def material(name, rgb, rough=0.6, emit=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*rgb, 1)
    bsdf.inputs["Roughness"].default_value = rough
    if emit:
        bsdf.inputs["Emission Color"].default_value = (*rgb, 1)
        bsdf.inputs["Emission Strength"].default_value = emit
    return mat


MATS = {
    "wall": material("Wall", (0.80, 0.76, 0.68), 0.9),
    "floor": material("Floor", (0.42, 0.28, 0.18), 0.55),
    "cabinet": material("Cabinet", (0.86, 0.85, 0.82), 0.45),
    "worktop": material("Worktop", (0.30, 0.28, 0.26), 0.35),
    "fridge": material("Fridge", (0.92, 0.92, 0.94), 0.3),
    "table": material("Table", (0.50, 0.34, 0.22), 0.5),
    "chair": material("Chair", (0.35, 0.25, 0.18), 0.5),
    "steel": material("Steel", (0.55, 0.56, 0.58), 0.25),
    "kettle": material("Kettle", (0.12, 0.13, 0.14), 0.3),
    "ring": material("Ring", (0.05, 0.05, 0.05), 0.6),
    "book_a": material("BookA", (0.15, 0.25, 0.45), 0.7),
    "book_b": material("BookB", (0.55, 0.15, 0.12), 0.7),
    "book_c": material("BookC", (0.85, 0.80, 0.55), 0.8),
    "cup": material("Cup", (0.92, 0.90, 0.86), 0.2),
    "tea": material("Tea", (0.22, 0.12, 0.05), 0.1),
    "brochure": material("Brochure", (0.93, 0.93, 0.88), 0.6),
    "door": material("GreenDoor", (0.18, 0.42, 0.25), 0.5),
    "glass": material("Window", (0.05, 0.07, 0.12), 0.9, emit=0.35),
    "magnet": material("Magnet", (0.75, 0.10, 0.10), 0.4),
}


def bevelled_box(name, centre, size, mat, bevel=0.012):
    mesh = bpy.data.meshes.new(name)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    if bevel:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=2, affect="EDGES")
    bm.to_mesh(mesh)
    bm.free()
    obj.location = Vector(centre)
    mesh.materials.append(MATS[mat])
    for p in mesh.polygons:
        p.use_smooth = True
    return obj


def cylinder(name, centre, radius, height, mat, segments=28, axis="Z"):
    mesh = bpy.data.meshes.new(name)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segments,
                          radius1=radius, radius2=radius, depth=height)
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(0.006, radius * 0.3), segments=2, affect="EDGES")
    bm.to_mesh(mesh)
    bm.free()
    if axis == "X":
        obj.rotation_euler = (0, math.radians(90), 0)
    elif axis == "Y":
        obj.rotation_euler = (math.radians(90), 0, 0)
    obj.location = Vector(centre)
    mesh.materials.append(MATS[mat])
    for p in mesh.polygons:
        p.use_smooth = True
    return obj


def plane(name, centre, width, height, mat, normal_y=-1.0):
    mesh = bpy.data.meshes.new(name)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    x, z = width / 2, height / 2
    mesh.from_pydata([(-x, 0, -z), (x, 0, -z), (x, 0, z), (-x, 0, z)], [], [(0, 1, 2, 3)])
    mesh.materials.append(MATS[mat])
    obj.location = Vector(centre)
    obj.rotation_euler = (0, 0, 0) if normal_y < 0 else (math.radians(180), 0, 0)
    return obj


def build_room():
    x0, x1, z0, z1 = WINDOW
    bevelled_box("Floor", (0, ROOM_D / 2, -0.025), (ROOM_W * 2, ROOM_D, 0.05), "floor", 0.004)
    bevelled_box("Ceiling", (0, ROOM_D / 2, ROOM_H + 0.025), (ROOM_W * 2 + 0.1, ROOM_D + 0.1, 0.05), "wall", 0.004)
    # the doorway in the left wall: y from DOOR_Y0 to DOOR_Y1, height DOOR_H
    dy0, dy1 = DOOR_Y0, DOOR_Y1
    bevelled_box("WallLeftFront", (-ROOM_W - 0.05, dy0 / 2, ROOM_H / 2), (0.1, dy0, ROOM_H), "wall", 0.004)
    bevelled_box("WallLeftDoorSide", (-ROOM_W - 0.05, (dy1 + ROOM_D) / 2, ROOM_H / 2),
                 (0.1, ROOM_D - dy1, ROOM_H), "wall", 0.004)
    bevelled_box("WallLeftLintel", (-ROOM_W - 0.05, (dy0 + dy1) / 2, (DOOR_H + ROOM_H) / 2),
                 (0.1, dy1 - dy0, ROOM_H - DOOR_H), "wall", 0.004)
    bevelled_box("WallRight", (ROOM_W + 0.05, ROOM_D / 2, ROOM_H / 2), (0.1, ROOM_D, ROOM_H), "wall", 0.004)
    back = ROOM_D + 0.05
    bevelled_box("BackLeft", ((-ROOM_W + x0) / 2, back, ROOM_H / 2), (x0 + ROOM_W, 0.1, ROOM_H), "wall", 0.004)
    bevelled_box("BackRight", ((x1 + ROOM_W) / 2, back, ROOM_H / 2), (ROOM_W - x1, 0.1, ROOM_H), "wall", 0.004)
    bevelled_box("BackLow", ((x0 + x1) / 2, back, z0 / 2), (x1 - x0, 0.1, z0), "wall", 0.004)
    bevelled_box("BackHigh", ((x0 + x1) / 2, back, (z1 + ROOM_H) / 2), (x1 - x0, 0.1, ROOM_H - z1), "wall", 0.004)
    plane("WindowGlass", ((x0 + x1) / 2, back - 0.02, (z0 + z1) / 2), x1 - x0, z1 - z0, "glass", normal_y=-1.0)
    # the dawn light outside, a little bright above the glass
    bevelled_box("Sill", ((x0 + x1) / 2, back - 0.06, z0), (x1 - x0 + 0.1, 0.12, 0.03), "cabinet", 0.004)


def build_kitchen():
    counter_y = ROOM_D - 0.3
    bevelled_box("Cabinets", (1.36, counter_y, 0.44), (1.2, 0.56, 0.88), "cabinet", 0.01)
    bevelled_box("Worktop", (1.36, counter_y, 0.92), (1.22, 0.6, 0.04), "worktop", 0.006)
    bevelled_box("UpperCabinets", (1.36, ROOM_D - 0.16, 1.72), (1.2, 0.32, 0.52), "cabinet", 0.01)
    # the stove on the worktop: four rings and a kettle left on the back ring
    for i, (rx, ry) in enumerate(((1.10, counter_y - 0.12), (1.62, counter_y - 0.12),
                                  (1.10, counter_y + 0.12), (1.62, counter_y + 0.12))):
        cylinder(f"Ring{i}", (rx, ry, 0.95), 0.085, 0.01, "ring")
    cylinder("KettleBody", (1.10, counter_y + 0.12, 1.06), 0.085, 0.22, "kettle")
    cylinder("KettleLid", (1.10, counter_y + 0.12, 1.18), 0.06, 0.02, "kettle")
    cylinder("KettleSpout", (1.10 + 0.02, counter_y + 0.12, 1.05), 0.018, 0.08, "kettle", segments=16, axis="X")
    bevelled_box("Handle", (1.00, counter_y + 0.12, 1.06), (0.02, 0.02, 0.12), "kettle", 0.002)
    # the fridge on the left with the brochure under a magnet on its front
    bevelled_box("Fridge", (-1.66, ROOM_D - 0.3, 0.95), (0.6, 0.62, 1.9), "fridge", 0.014)
    bevelled_box("FridgeDoor", (-1.66, ROOM_D - 0.3 - 0.315, 0.95), (0.58, 0.02, 1.88), "fridge", 0.006)
    # the brochure itself is drawn by the game (it carries words); here, its magnet
    front = ROOM_D - 0.3 - 0.33
    cylinder("Magnet", (-1.66, front - 0.008, 1.362), 0.012, 0.012, "magnet", segments=16, axis="Y")
    # the key hook beside the door (the keys and the fob are the game's: John takes them)
    cylinder("KeyHook", (-1.96, 0.9, 1.55), 0.008, 0.08, "steel", segments=10, axis="X")
    # the table with study books and a cold cup of tea
    table_y = 0.55
    bevelled_box("TableTop", (TABLE_X, table_y, 0.75), (1.0, 0.7, 0.04), "table", 0.008)
    for i, (lx, ly) in enumerate(((TABLE_X - 0.47, table_y - 0.30), (TABLE_X + 0.47, table_y - 0.30),
                                  (TABLE_X - 0.47, table_y + 0.30), (TABLE_X + 0.47, table_y + 0.30))):
        cylinder(f"TableLeg{i}", (lx, ly, 0.37), 0.024, 0.74, "table", segments=16)
    bevelled_box("BookA", (TABLE_X - 0.2, table_y - 0.05, 0.79), (0.22, 0.16, 0.025), "book_a", 0.004)
    bevelled_box("BookB", (TABLE_X - 0.19, table_y - 0.04, 0.815), (0.2, 0.15, 0.024), "book_b", 0.004)
    bevelled_box("BookC", (TABLE_X - 0.21, table_y - 0.05, 0.84), (0.21, 0.155, 0.02), "book_c", 0.004)
    # two chairs, one pulled out
    for i, (cx, cy) in enumerate(((TABLE_X - 0.05, table_y + 0.56),)):
        bevelled_box(f"Seat{i}", (cx, cy, 0.46), (0.42, 0.42, 0.04), "chair", 0.006)
        for j, (lx, ly) in enumerate(((cx - 0.17, cy - 0.17), (cx + 0.17, cy - 0.17),
                                      (cx - 0.17, cy + 0.17), (cx + 0.17, cy + 0.17))):
            cylinder(f"Leg{i}{j}", (lx, ly, 0.22), 0.016, 0.44, "chair", segments=12)
        bevelled_box(f"Back{i}", (cx, cy - 0.19 if i == 0 else cy + 0.19, 0.76), (0.42, 0.04, 0.6), "chair", 0.006)


def build_details():
    counter_y = ROOM_D - 0.3
    front = counter_y - 0.28
    for i, cx in enumerate((0.96, 1.36, 1.76)):
        bevelled_box(f"Door{i}", (cx, front - 0.004, 0.44), (0.37, 0.008, 0.8), "cabinet", 0.004)
        bevelled_box(f"Handle{i}", (cx, front - 0.012, 0.78), (0.1, 0.008, 0.012), "steel", 0.002)
    bevelled_box("DrawerLine", (1.36, front - 0.006, 0.84), (1.18, 0.004, 0.006), "worktop", 0.001)
    for i, cx in enumerate((0.96, 1.36, 1.76)):
        bevelled_box(f"UpperDoor{i}", (cx, ROOM_D - 0.16 - 0.17, 1.72), (0.37, 0.008, 0.48), "cabinet", 0.004)
    for cx in (1.1, 1.62):
        for dy in (-0.12, 0.12):
            bevelled_box(f"Grate{cx}{dy}", (cx, counter_y + dy, 0.975), (0.2, 0.012, 0.01), "ring", 0.002)
            bevelled_box(f"GrateB{cx}{dy}", (cx, counter_y + dy, 0.975), (0.01, 0.012, 0.01), "ring", 0.002)
    bevelled_box("TapBase", (1.94, ROOM_D - 0.08, 1.06), (0.04, 0.04, 0.16), "steel", 0.004)
    bevelled_box("TapSpout", (1.94, ROOM_D - 0.18, 1.15), (0.03, 0.2, 0.03), "steel", 0.004)
    bevelled_box("FridgeHandle", (-1.36, ROOM_D - 0.3 - 0.33, 1.2), (0.03, 0.02, 0.5), "steel", 0.006)
    for s, (zc, h) in enumerate(((0.55, 0.6), (1.75, 0.2))):
        bevelled_box(f"Skirting{s}", (-0.0, ROOM_D - 0.01, zc * 0.0 + 0.05), (3.9, 0.02, 0.1), "cabinet", 0.003)
    for i in range(9):
        bevelled_box(f"Board{i}", (-1.98 + i * 0.44, ROOM_D / 2, -0.001), (0.01, ROOM_D - 0.01, 0.002), "floor", 0.0005)
    bevelled_box("FrameL", (-0.73, ROOM_D + 0.01, 1.5), (0.06, 0.03, 1.1), "cabinet", 0.004)
    bevelled_box("FrameR", (0.73, ROOM_D + 0.01, 1.5), (0.06, 0.03, 1.1), "cabinet", 0.004)
    bevelled_box("FrameT", (0.0, ROOM_D + 0.01, 2.03), (1.52, 0.03, 0.06), "cabinet", 0.004)
    bevelled_box("FrameMid", (0.0, ROOM_D + 0.01, 1.5), (0.02, 0.03, 1.0), "cabinet", 0.002)
    bevelled_box("FrameMidH", (0.0, ROOM_D + 0.01, 1.5), (1.44, 0.03, 0.02), "cabinet", 0.002)
    for i, (x, y) in enumerate(((-0.82, 0.22), (-0.82, 0.88), (0.12, 0.22), (0.12, 0.88))):
        pass
    cylinder("PendantCord", (TABLE_X, 0.3, (ROOM_H + 1.93) / 2), 0.004, ROOM_H - 1.93, "steel", segments=8)
    cylinder("PendantShade", (TABLE_X, 0.3, 1.93), 0.16, 0.1, "cabinet", segments=28)
    cylinder("PendantBulb", (TABLE_X, 0.3, 1.87), 0.03, 0.03, "glass", segments=16)
    cylinder("Saucer", (TABLE_X + 0.42, 0.4, 0.774), 0.06, 0.008, "cup", segments=24)
    bevelled_box("Socket", (-1.92, ROOM_D - 0.03, 0.4), (0.08, 0.01, 0.12), "cabinet", 0.002)
    for i in range(3):
        bevelled_box(f"Slat{i}", (TABLE_X - 0.05, 1.11 + 0.19, 0.84 + i * 0.09), (0.42, 0.02, 0.05), "chair", 0.003)
    for x in (TABLE_X - 0.47, TABLE_X + 0.47):
        bevelled_box(f"Apron{x:.2f}", (x, 0.55, 0.7), (0.02, 0.6, 0.06), "table", 0.003)
    bevelled_box("ApronFront", (TABLE_X, 0.55 - 0.3, 0.7), (0.92, 0.02, 0.06), "table", 0.003)
    bevelled_box("ApronBack", (TABLE_X, 0.55 + 0.3, 0.7), (0.92, 0.02, 0.06), "table", 0.003)


def lights():
    window = bpy.data.lights.new("Dawn_Window", type="AREA")
    window.energy = 260
    window.size = 1.5
    window.size_y = 0.9
    window.color = (0.72, 0.82, 1.0)
    obj = bpy.data.objects.new("Dawn_Window", window)
    obj.location = (0.0, ROOM_D + 0.6, 1.5)
    obj.rotation_euler = (math.radians(-90), 0, 0)
    obj.visible_camera = False                   # the light itself is not a shape in the room
    bpy.context.collection.objects.link(obj)
    lamp = bpy.data.lights.new("Kitchen_Lamp", type="POINT")
    lamp.energy = 60
    lamp.color = (1.0, 0.72, 0.46)
    lamp.shadow_soft_size = 0.2
    lobj = bpy.data.objects.new("Kitchen_Lamp", lamp)
    lobj.location = (-0.3, 0.9, 2.2)
    bpy.context.collection.objects.link(lobj)


def camera(loc, target, lens=35):
    cam_data = bpy.data.cameras.new("Room")
    cam_data.lens = lens
    cam = bpy.data.objects.new("Room", cam_data)
    bpy.context.collection.objects.link(cam)
    cam.location = Vector(loc)
    cam.rotation_euler = (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = cam


def render(path, res=1100):
    scene = bpy.context.scene
    scene.render.resolution_x = res
    scene.render.resolution_y = int(res * 0.75)
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


def main():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete()
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 64
    scene.cycles.use_denoising = True
    scene.view_settings.view_transform = "AgX"
    scene.world = bpy.data.worlds.new("Dark")
    scene.world.use_nodes = True
    scene.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.02, 0.025, 0.035, 1)
    build_room()
    build_kitchen()
    build_details()
    lights()
    camera((0.0, -1.9, 1.35), (0.0, 0.8, 1.05), lens=35)
    render(os.path.join(OUT, "room_wide.png"))
    camera((-0.45, -0.85, 1.05), (-0.5, 0.55, 0.85), lens=50)
    render(os.path.join(OUT, "table_books_tea.png"))
    camera((0.2, -0.9, 1.25), (-1.4, 1.2, 1.15), lens=45)
    render(os.path.join(OUT, "fridge_brochure.png"))
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "kitchen.blend"))


if __name__ == "__main__":
    main()
