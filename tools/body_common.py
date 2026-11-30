"""Shared builder for the story characters' bodies (used by john_body.py, anna_body.py).

The body joins the head built by face_common.py. Both use the head's frame (metres
from the middle of the skull: x the person's left, y up, z forward), so the
proportions come from render3d.js (bodyJoints and the torso rings) with its
origin moved to the skull's middle. The floor is at y = -1.555.
"""
import math
import os

import bpy
import numpy as np

import face_common as fc

HEAD_TOP_GAME_Y = 1.555
FLOOR = -1.555
NECK = -0.15
HEAD_Z = 0.012


def G(x, y, z, height=1.0):
    """A point in the game's person space, moved into the head frame.

    `height` shortens the body below the neck and keeps the floor where it is."""
    yh = y - HEAD_TOP_GAME_Y
    if yh < NECK:
        yh = FLOOR + (yh - FLOOR) * height
    return np.array([x, yh, z - HEAD_Z])


def frame(d):
    d = d / np.linalg.norm(d)
    u = np.cross(d, np.array([0.0, 0.0, 1.0]))
    if np.linalg.norm(u) < 1e-6:
        u = np.cross(d, np.array([1.0, 0.0, 0.0]))
    u /= np.linalg.norm(u)
    v = np.cross(d, u)
    return u, v / np.linalg.norm(v)


def dome(rings, end):
    """Rounded rings that close a tube's end: they shrink to a point beyond it."""
    c, rx, rz = rings[end]
    inner = rings[1 if end == 0 else -2][0]
    d = c - inner
    d = d / np.linalg.norm(d)
    out = [(c + d * max(rx, rz) * math.sin(th), rx * math.cos(th), rz * math.cos(th))
           for th in (0.5, 1.0, 1.3, 1.5)]
    return out[::-1] if end == 0 else out


class Tube:
    """Rings of vertices, skinned to one bone, with an optional opening at the front."""

    def __init__(self, parts, mat, bone):
        self.parts, self.mat, self.bone = parts, mat, bone

    def build(self, rings, colour, segments=28, opening=None, caps=True):
        """rings: [(centre, rx, rz)]; colour(i, k, point) -> rgb."""
        parts = self.parts
        if caps:
            rings = dome(rings, 0) + rings + dome(rings, -1)
            caps = False
        rows = []
        for i, (c, rx, rz) in enumerate(rings):
            prev = rings[max(0, i - 1)][0]
            nxt = rings[min(len(rings) - 1, i + 1)][0]
            u, v = frame(nxt - prev)
            row = []
            for k in range(segments):
                t = 2 * math.pi * k / segments
                p = c + u * rx * math.cos(t) + v * rz * math.sin(t)
                row.append(parts.add(p, col=colour(i, k, p), bone=self.bone))
            rows.append(row)
        skip = set()
        if opening:
            y0, y1, half = opening
            for i, (c, _, _) in enumerate(rings):
                if y0 <= c[1] <= y1:
                    for k in range(segments):
                        p = parts.pos[rows[i][k]]
                        if abs(p[0] - c[0]) < half and p[2] > c[2]:
                            skip.add((i, k))
        for i in range(len(rows) - 1):
            for k in range(segments):
                j = (k + 1) % segments
                if (i, k) in skip:
                    continue
                parts.faces.append((rows[i][k], rows[i + 1][k], rows[i + 1][j], rows[i][j]))
                parts.mat.append((self.mat, None))
        if caps:
            for row, (cen, _, _) in ((rows[0], rings[0]), (rows[-1], rings[-1])):
                hub = parts.add(cen, col=colour(0, 0, cen), bone=self.bone)
                for k in range(segments):
                    parts.faces.append((hub, row[k], row[(k + 1) % segments]))
                    parts.mat.append((self.mat, None))
        return rows


def cloth(rgb, weave=0.08, seed=0):
    base = fc.hexrgb(rgb)

    def colour(i, k, p):
        n = fc.noise(p.reshape(1, 3), 240, seed)[0]
        return base * (1 - weave + 2 * weave * n)
    return colour


def skin_colour(rgb, rough=0.0, seed=0, creases=False):
    base = fc.hexrgb(rgb)

    def colour(i, k, p):
        n = fc.noise(p.reshape(1, 3), 320, seed)[0]
        c = base * (0.94 + 0.12 * n)
        if creases and rough > 0:
            dirt = fc.noise(p.reshape(1, 3), 900, seed + 3)[0]
            c = c * (1 - 0.35 * rough * fc.sstep(0.62, 0.8, dirt))
            c = fc.mix(c, fc.hexrgb(0x4a3328), 0.35 * rough * fc.sstep(0.7, 0.9, dirt))
        return c
    return colour


def make_rig(name, bones):
    """bones: {name: (head, tail)} in the head frame."""
    data = bpy.data.armatures.new(name + "_body_rig")
    rig = bpy.data.objects.new(name + "_Body_Rig", data)
    bpy.context.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    for n, (a, b) in bones.items():
        eb = data.edit_bones.new(n)
        eb.head, eb.tail = fc.to_blender(a), fc.to_blender(b)
    bpy.ops.object.mode_set(mode="OBJECT")
    return rig


def body_bones():
    bones = {
        "hips": ((0, -0.62, 0), (0, -0.45, 0)),
        "chest": ((0, -0.45, 0), (0, -0.2, 0)),
    }
    for s, S in ((1, "L"), (-1, "R")):
        bones["thigh" + S] = ((s * 0.09, -0.62, 0), (s * 0.10, -1.07, 0))
        bones["shin" + S] = ((s * 0.10, -1.07, 0), (s * 0.10, -1.47, 0))
        bones["foot" + S] = ((s * 0.10, -1.47, 0), (s * 0.10, -1.55, 0.18))
        bones["arm" + S] = ((s * 0.155, -0.20, -0.014), (s * 0.18, -0.485, -0.032))
        bones["fore" + S] = ((s * 0.18, -0.485, -0.032), (s * 0.19, -0.735, -0.006))
        bones["hand" + S] = ((s * 0.19, -0.735, -0.006), (s * 0.19, -0.84, 0))
    return bones


# game-space rings from render3d.js: y, half width, half depth, z
TORSO = [
    (0.875, 0.158, 0.113, -0.008), (0.89, 0.156, 0.112, -0.008), (0.95, 0.146, 0.104, -0.01),
    (1.03, 0.137, 0.098, -0.012), (1.11, 0.144, 0.101, -0.012), (1.19, 0.155, 0.106, -0.012),
    (1.26, 0.170, 0.106, -0.015), (1.31, 0.182, 0.098, -0.018), (1.35, 0.178, 0.088, -0.02),
    (1.385, 0.150, 0.077, -0.022), (1.408, 0.104, 0.066, -0.022), (1.425, 0.072, 0.060, -0.022),
    (1.44, 0.066, 0.056, -0.020),
]
SEAT = [
    (1.01, 0.138, 0.095, -0.010), (0.96, 0.150, 0.104, -0.012), (0.91, 0.158, 0.110, -0.016),
    (0.86, 0.153, 0.108, -0.014), (0.82, 0.130, 0.095, -0.010), (0.795, 0.085, 0.070, -0.005),
]


def build_body(parts, look):
    """Adds the body to `parts` and returns its armature."""
    rig = make_rig(look["name"], body_bones())
    h = look["height"]
    skin = skin_colour(look["skin"], rough=look["rough_hands"], seed=5, creases=True)
    smooth = skin_colour(look["skin"], seed=8)
    top = cloth(look["top"], look["weave"], 1)

    torso = [(G(0, y, zc, h), rx + look["top_grow"], rz + look["top_grow"]) for y, rx, rz, zc in TORSO[3:]]
    if look["jacket"]:
        under = [(G(0, y, zc, h), rx, rz) for y, rx, rz, zc in TORSO[3:]]
        Tube(parts, "vcol", "chest").build(under, cloth(look["under_shirt"], 0.03, 2), segments=36)
        Tube(parts, "cloth", "chest").build(
            [(c, rx + look["jacket_grow"], rz + look["jacket_grow"]) for c, rx, rz in torso], top, segments=36,
            opening=(-0.32, -0.12, 0.034))
    else:
        Tube(parts, "cloth", "chest").build(torso, top, segments=36)

    seat = [(G(0, y, zc, h), rx, rz) for y, rx, rz, zc in SEAT]
    Tube(parts, "cloth", "hips").build(seat, cloth(look["trousers"], 0.05, 4), segments=36)
    crotch = [
        (G(0, 0.99, -0.01, h), 0.105, 0.110),
        (G(0, 0.92, -0.01, h), 0.080, 0.100),
        (G(0, 0.85, -0.01, h), 0.052, 0.082),
        (G(0, 0.79, -0.01, h), 0.030, 0.050),
    ]
    Tube(parts, "cloth", "hips").build(crotch, cloth(look["trousers"], 0.05, 4), segments=24, caps=False)
    grow = look["sleeve_grow"]
    for s, S in ((1, "L"), (-1, "R")):
        legcloth = cloth(look["trousers"], 0.05, 4)
        Tube(parts, "cloth", "thigh" + S).build([
            (G(s * 0.09, 0.93, 0.0, h), 0.100, 0.104),
            (G(s * 0.095, 0.80, 0.0, h), 0.094, 0.096),
            (G(s * 0.10, 0.66, 0.0, h), 0.082, 0.084),
            (G(s * 0.10, 0.52, 0.0, h), 0.070, 0.070),
        ], legcloth, segments=28)
        Tube(parts, "cloth", "shin" + S).build([
            (G(s * 0.10, 0.52, 0.0, h), 0.070, 0.070),
            (G(s * 0.10, 0.36, 0.0, h), 0.066, 0.066),
            (G(s * 0.10, 0.16, 0.0, h), 0.054, 0.052),
            (G(s * 0.10, 0.05, 0.0, h), 0.050, 0.050),
        ], legcloth, segments=28)

        fz = G(s * 0.10, 0.0, 0.0, h)[2]
        if look["boots"]:
            stack = [(0.004, 0.044, 0.122, 0.030), (0.03, 0.049, 0.116, 0.046), (0.07, 0.050, 0.074, 0.064)]
            foot_colour = cloth(look["boot"], 0.04, 6)
            foot_mat = "leather"
        else:
            stack = [(0.004, 0.038, 0.108, 0.022), (0.03, 0.040, 0.096, 0.040), (0.06, 0.044, 0.066, 0.056)]
            foot_colour = smooth
            foot_mat = "vcol"
        rings = [(np.array([s * 0.10, FLOOR + y, fz + dz]), rx, rz) for y, rx, rz, dz in stack]
        Tube(parts, foot_mat, "foot" + S).build(rings, foot_colour, segments=24)

        sleeve = look["sleeves"]
        arm_mat, arm_colour = ("cloth", top) if sleeve else ("vcol", smooth)
        arm_rings = [
            (G(s * 0.175, 1.33, -0.014, h), 0.058 + grow, 0.056 + grow),
            (G(s * 0.18, 1.29, -0.014, h), 0.050 + grow, 0.050 + grow),
            (G(s * 0.18, 1.22, -0.02, h), 0.046 + grow, 0.046 + grow),
            (G(s * 0.175, 1.16, -0.02, h), 0.044 + grow, 0.044 + grow),
            (G(s * 0.18, 1.07, -0.032, h), 0.040 + grow, 0.040 + grow),
        ]
        Tube(parts, arm_mat, "arm" + S).build(arm_rings, arm_colour, segments=24, caps=False)
        cuff = look["cuff_extra"]
        fore_rings = [
            (G(s * 0.18, 1.07, -0.032, h), 0.040 + grow, 0.040 + grow),
            (G(s * 0.185, 0.93, -0.02, h), 0.036 + grow, 0.036 + grow),
            (G(s * 0.19, 0.825 - cuff, -0.008, h), 0.031 + grow, 0.030 + grow),
        ]
        Tube(parts, arm_mat, "fore" + S).build(fore_rings, arm_colour, segments=24)

        wx, wz = s * 0.19, G(0, 0, -0.006, h)[2]
        wy = G(0, 0.825, 0, h)[1]
        hand_top = wy + 0.03
        Tube(parts, "vcol", "hand" + S).build([
            (np.array([wx, hand_top, wz]), 0.030, 0.015),
            (np.array([wx, wy - 0.02, wz + 0.001]), 0.035, 0.014),
            (np.array([wx, wy - 0.06, wz + 0.002]), 0.037, 0.013),
            (np.array([wx, wy - 0.085, wz + 0.003]), 0.034, 0.011),
        ], skin, segments=24)
        # index, middle, ring, little: each from the palm's edge, tips at different heights
        for o, length in ((-0.0255, 0.082), (-0.0085, 0.090), (0.0085, 0.084), (0.0255, 0.068)):
            finger = []
            start = wy - 0.07
            for v in (0.0, 0.33, 0.66, 1.0):
                y = start - length * v
                z = wz + 0.004 + 0.010 * v * v
                r = 0.0082 - 0.0016 * v
                finger.append((np.array([wx + s * o, y, z]), r, r))
            Tube(parts, "vcol", "hand" + S).build(finger, skin, segments=12)
        thumb = []
        for v in (0.0, 0.5, 1.0):
            p = np.array([wx - s * 0.026, wy - 0.03, wz + 0.01]) * (1 - v) + np.array(
                [wx - s * 0.042, wy - 0.11, wz + 0.045]) * v
            thumb.append((p, 0.0105 - 0.003 * v, 0.0105 - 0.003 * v))
        Tube(parts, "vcol", "hand" + S).build(thumb, skin, segments=12)
    return rig


def finish(parts, rig, look):
    """Makes the body's object, with its materials, from the rings."""
    mats = {
        "cloth": fc.vertex_material(look["name"] + "_Cloth", 0.92, 0.12),
        "vcol": fc.vertex_material(look["name"] + "_Skin", 0.5, 0.35, 0.1),
        "leather": fc.vertex_material(look["name"] + "_Leather", 0.38, 0.5),
    }
    order = ["cloth", "vcol", "leather"]
    face_mats = [order.index(m) for m, _ in parts.mat]
    uvs = [(0.0, 0.0)] * len(parts.pos)
    return fc.make_object(look["name"] + "_Body", parts.pos, parts.faces, parts.col, uvs,
                          [mats[m] for m in order], face_mats, parts.bone, rig)


def review_body(out_dir):
    """Whole-body pictures and a close-up of the hands, for approval."""
    os.makedirs(out_dir, exist_ok=True)
    fc.setup_render(96)
    path = lambda n: os.path.join(out_dir, n + ".png")
    whole = (0.0, -0.80, 0.0)
    fc.render(path("body_front"), whole, 2.7, 0, lens=50, res=900)
    fc.render(path("body_three_quarter"), whole, 2.7, 35, lens=50, res=900)
    fc.render(path("body_side"), whole, 2.7, 90, lens=50, res=900)
    fc.render(path("hands_front"), (0.0, -0.80, 0.0), 1.05, 0, lens=50, res=900)
    fc.render(path("hands_close"), (0.20, -0.88, 0.0), 0.42, 0, lens=100, res=900)
