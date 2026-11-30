"""Shared builder for the story characters' heads (used by john_head.py).

Builds in Blender: a head whose face shape follows headPoint in render3d.js, with
eyelids that close over real eyeballs, lips that part onto teeth and a tongue,
ears, brows, hair, a 2048 px skin picture, a skeleton and the shape keys for the
mouth shapes, blinks and brows. Then renders close-ups for review.

Geometry is worked out in the game's head frame (metres from the middle of the
skull: x the person's left, y up, z forward) and turned to Blender's (x, -z, y)
when the meshes are made.
"""
import math
import os

import bpy
import numpy as np
from mathutils import Matrix, Vector

COLS = 96
HEAD_RY = 0.112
EYE_X, EYE_Y, EYE_Z = 0.031, 0.012, 0.069
EYE_R, LID_R = 0.0115, 0.0132
EYE_HALF = 0.0128          # half the width of the eye opening
MOUTH_HALF = 0.0235        # half the width of the mouth
JAW_PIVOT = np.array([0.0, -0.012, -0.010])
JAW_ANGLE = 0.24           # radians at a fully open mouth
TEXTURE_SIZE = 2048
eye_open = 1.0             # a character's own: set by build()
smile = 0.0                # metres the mouth's corners sit higher: set by build()
pointed_eyes = False       # lids that meet in a point at the corners: set by build()

# jaw 0..1 open, wide spreads the lips, round purses them, press closes them hard,
# tuck puts the lower lip under the upper teeth, lift raises the upper lip, tongue raises its tip
VISEMES = {
    "AI": {"jaw": 0.75, "wide": 0.15},
    "E": {"jaw": 0.30, "wide": 0.60, "lift": 0.7},
    "O": {"jaw": 0.55, "round": 0.70},
    "U": {"jaw": 0.24, "round": 1.00},
    "MBP": {"press": 1.0},
    "FV": {"jaw": 0.12, "tuck": 1.0, "lift": 0.5},
    "L": {"jaw": 0.40, "tongue": 1.0, "wide": 0.1},
    "WQ": {"jaw": 0.14, "round": 0.85},
}
EXPRESSIONS = {
    "Blink_L": {"blink_l": 1.0},
    "Blink_R": {"blink_r": 1.0},
    "Brow_Up": {"brow_up": 1.0},
    "Brow_Down": {"brow_down": 1.0},
}


# ---------------------------------------------------------------------------
# Numbers
def sstep(a, b, x):
    t = np.clip((np.asarray(x, dtype=float) - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def gauss(dx, dy, sx, sy):
    return np.exp(-0.5 * ((dx / sx) ** 2 + (dy / sy) ** 2))


def noise(p, scale, seed=0.0):
    """Smooth value noise, 0..1, for an (..., 3) array of points."""
    q = p * scale + seed
    i = np.floor(q)
    f = q - i
    f = f * f * (3 - 2 * f)

    def h(dx, dy, dz):
        n = (i[..., 0] + dx) * 127.1 + (i[..., 1] + dy) * 311.7 + (i[..., 2] + dz) * 74.7
        s = np.sin(n) * 43758.5453
        return s - np.floor(s)

    def lerp(a, b, t):
        return a + (b - a) * t

    x, y, z = f[..., 0], f[..., 1], f[..., 2]
    return lerp(lerp(lerp(h(0, 0, 0), h(1, 0, 0), x), lerp(h(0, 1, 0), h(1, 1, 0), x), y),
                lerp(lerp(h(0, 0, 1), h(1, 0, 1), x), lerp(h(0, 1, 1), h(1, 1, 1), x), y), z)


def hexrgb(h):
    return np.array([(h >> 16) & 255, (h >> 8) & 255, h & 255], dtype=float) / 255.0


def mix(a, b, t):
    t = np.asarray(t)[..., None]
    return a + (np.asarray(b) - a) * t


# ---------------------------------------------------------------------------
# The face's shape
def mouth_line(x):
    return -0.053 + (0.0018 + smile) * np.minimum(1.0, np.abs(x) / 0.024) ** 2


def eye_edges(x):
    """The y of the upper and the lower eyelid's edge at x."""
    d = (np.abs(x) - EYE_X) / EYE_HALF
    arch = np.clip(1 - d * d, 0.0, 1.0)
    if pointed_eyes:
        arch = arch * sstep(1.0, 0.55, np.abs(d))
    tilt = 0.0007 * np.clip(d, -1, 1)            # the outer corner sits a touch higher
    return (EYE_Y + tilt + 0.00025 + 0.0047 * eye_open * arch ** 0.75,
            EYE_Y + tilt - 0.00025 - 0.0036 * eye_open * arch ** 0.85)


def head_surface(lat, lon, face):
    """(x, y, z) of the skull and face at latitude/longitude (lon 0 at the back)."""
    X = np.cos(lat) * np.sin(lon)
    Y = np.sin(lat)
    Z = -np.cos(lat) * np.cos(lon)
    x = X * 0.074 * face["w"]
    y = Y * HEAD_RY
    z = Z * 0.094
    low = sstep(0, -1, Y)
    x = x * (1 - 0.12 * low)
    # the jaw: its corners carried out, the chin end squared
    x = x * (1 + face["jaw"] * np.exp(-0.5 * (((y + 0.071) / np.where(y > -0.071, 0.0125, 0.020)) ** 2 + ((z - 0.018) / 0.040) ** 2)))
    # the chin's width, the hollow at the temples, a flatter underside
    x = x * (1 + face["chin_width"] * sstep(-0.062, -0.095, y) * sstep(0.0, 0.05, z))
    x = x * (1 - 0.035 * gauss(y - 0.042, z - 0.05, 0.015, 0.025))
    under = sstep(-0.095, -0.111, y) * sstep(0.0, 0.04, z)
    y = np.where(y < -0.092, -0.092 + (y + 0.092) * face["chin_flat"], y)
    z = z - 0.014 * under
    y = np.where(y < -0.064, -0.064 + (y + 0.064) * face.get("lower", 1.0), y)
    z = np.where(Z < 0, z * (1 - 0.3 * sstep(-0.15, -0.85, Y)) * (1 + 0.05 * np.maximum(0, Y)), z)
    z = np.where(z > 0.075, 0.075 + (z - 0.075) * 0.6, z)
    front = sstep(0.3, 0.8, Z)
    ax = np.abs(x)
    dz = -0.0095 * gauss(ax - 0.031, y - 0.012, 0.0145, 0.0105)               # eye sockets
    dz = dz + face["brow"] * gauss(ax - 0.03, y - 0.035, 0.022, 0.0075)       # brow ridge
    dz = dz + 0.002 * gauss(x, y - 0.03, 0.01, 0.01)
    t = np.clip((0.022 - y) / 0.048, 0, 1)
    nose = (0.004 + 0.0165 * t ** 1.15) * face["nose"]
    nose = nose * np.where(y < -0.024, np.exp(-((y + 0.024) / 0.0080) ** 2), 1.0)
    nose = nose * np.where(y > 0.022, np.exp(-((y - 0.022) / 0.008) ** 2), 1.0)
    nw = (0.0050 + 0.0068 * t) * face["nose_width"]
    dz = dz + nose * np.exp(-(x * x) / (2 * nw * nw))
    dz = dz + 0.0022 * face["nose"] * gauss(x, y + 0.0235, 0.0065, 0.0055)   # the round of the tip
    dz = dz + 0.0070 * face["nose"] * gauss(ax - 0.0122 * face["nose_width"], y + 0.029, 0.0052, 0.0058)  # nostril wings
    dz = dz - 0.0035 * gauss(ax - 0.0062, y + 0.0348, 0.0028, 0.0018)         # nostrils
    dz = dz - 0.0032 * gauss(ax - 0.0192 * face["nose_width"], y + 0.0285, 0.0022, 0.0065)  # crease round the wings
    dz = dz - face["hollow"] * gauss(ax - 0.044, y + 0.041, 0.012, 0.016)     # under the cheekbones
    lip = face["lip"]
    ml = mouth_line(x)
    dz = dz + 0.0052 * lip * gauss(x, y - (ml + 0.0058), 0.0165, 0.0042)      # upper lip
    dz = dz - 0.0013 * gauss(x, y + 0.041, 0.0025, 0.004)                     # the groove above it
    dz = dz + 0.0060 * lip * gauss(x, y - (ml - 0.0064), 0.0140, 0.0044)      # lower lip
    dz = dz - 0.0022 * gauss(x, y - ml, 0.021, 0.0013)
    dz = dz - 0.0030 * gauss(x, y + 0.0715, 0.015, 0.0035)
    dz = dz + 0.0085 * face["chin"] * gauss(x, y + 0.089, 0.018, 0.012)       # chin
    dz = dz + face["cheek"] * gauss(ax - 0.049, y + 0.004, 0.014, 0.012)      # cheekbones
    dz = dz - 0.0014 * gauss(ax - 0.026, y + 0.052, 0.004, 0.016)             # the lines by the mouth
    z = z + dz * front
    x = x + np.sign(x) * 0.004 * gauss(ax - 0.055, y + 0.01, 0.015, 0.02) * front
    return np.stack([x, y, z], axis=-1)


def lid_sphere_z(dx, dy, radius):
    return EYE_Z + np.sqrt(np.maximum(radius * radius - dx * dx - dy * dy, radius * radius * 0.12))


def wrap_lids(p):
    """Draws the skin round each eye over the eyeball, making the lids."""
    x, y, z = p[..., 0], p[..., 1], p[..., 2].copy()
    for s in (1, -1):
        dx = x - s * EYE_X
        dy = y - EYE_Y
        r = np.sqrt((dx / 0.0150) ** 2 + (dy / 0.0112) ** 2)
        w = sstep(1.5, 0.92, r) * (z > 0.045)
        target = lid_sphere_z(dx, dy, LID_R)
        z = z * (1 - w) + target * w
        upper, _ = eye_edges(x)
        z = z - 0.0013 * np.exp(-((y - (upper + 0.0045)) / 0.0011) ** 2) * w * (dy > 0)
    out = p.copy()
    out[..., 2] = z
    return out


# ---------------------------------------------------------------------------
# The pieces of a head, gathered before the meshes are made
class Parts:
    """Vertices with everything a shape key needs to know about each one."""

    FIELDS = ("jaw", "lip", "side", "taper", "tongue", "brow", "brow_in", "blink_l", "blink_r")

    def __init__(self):
        self.pos, self.col, self.uv, self.faces, self.mat, self.bone = [], [], [], [], [], []
        self.data = {f: [] for f in self.FIELDS}
        self.close = []            # where each vertex goes when its eye shuts

    def add(self, pos, col=(1, 1, 1), uv=(0, 0), bone="head", close=None, **fields):
        self.pos.append(np.asarray(pos, dtype=float))
        self.col.append(np.asarray(col, dtype=float))
        self.uv.append(uv)
        self.bone.append(bone)
        self.close.append(np.asarray(pos if close is None else close, dtype=float))
        for f in self.FIELDS:
            self.data[f].append(float(fields.get(f, 0.0)))
        return len(self.pos) - 1

    def quad(self, a, b, c, d, mat, uvs=None):
        self.faces.append((a, b, c, d))
        self.mat.append((mat, uvs))

    def strip(self, rows, mat, closed=False):
        """Joins rows (lists of vertex numbers, all the same length)."""
        for r0, r1 in zip(rows, rows[1:]):
            n = len(r0)
            for k in range(n if closed else n - 1):
                j = (k + 1) % n
                self.quad(r0[k], r1[k], r1[j], r0[j], mat)


def brow_weights(x, y, z):
    front = float(sstep(0.04, 0.065, z))
    ax = abs(x)
    return (float(gauss(ax - 0.033, y - 0.037, 0.017, 0.0085)) * front,
            float(gauss(ax - 0.015, y - 0.036, 0.0105, 0.0095)) * front)


def jaw_weight(x, y, z, lower):
    """How much a point of skin follows the jaw."""
    ax = abs(x)
    dy = y - float(mouth_line(x))
    front = float(sstep(-0.03, 0.025, z))
    if ax <= MOUTH_HALF:
        corner = 0.5 * float(sstep(0.010, MOUTH_HALF, ax))
        if lower:
            w = 1 - corner * float(sstep(-0.018, 0.0, dy))
        else:
            w = corner * float(sstep(0.018, 0.0, dy))
    else:
        w = float(sstep(0.017, -0.017, dy))
    neck = float(sstep(-0.088, -0.112, y))      # under the chin it dies away into the neck
    return w * front * (1 - 0.65 * neck)


def mouth_taper(x):
    """1 in the middle of the mouth, 0 at its corners: the lips only part between them."""
    return max(0.0, 1 - (x / (MOUTH_HALF * 0.98)) ** 2)


def lip_weight(x, y, z):
    dy = y - float(mouth_line(x))
    return float(math.exp(-(x / 0.029) ** 4 - (dy / 0.0135) ** 2) * sstep(0.045, 0.07, z))


# ---------------------------------------------------------------------------
# The skin of the head: a grid whose rows follow the eyelids and the mouth
def head_rows():
    """The rows as (line from, line to, steps); each line is y as a function of x."""
    def flat(v):
        return lambda x: np.full_like(x, v, dtype=float)

    upper = lambda x: eye_edges(x)[0]
    lower = lambda x: eye_edges(x)[1]
    crease = lambda x: upper(x) + 0.0048
    m_up = lambda x: mouth_line(x) + 0.00008
    m_low = lambda x: mouth_line(x) - 0.00008
    spans = [
        ("crown", flat(HEAD_RY), flat(0.043), 15),
        ("brow", flat(0.043), crease, 8),
        ("lid_up", crease, upper, 7),
        ("eye", upper, lower, 1),
        ("lid_low", lower, flat(0.0005), 6),
        ("cheek", flat(0.0005), flat(-0.034), 14),
        ("under_nose", flat(-0.034), flat(-0.043), 5),
        ("lip_up", flat(-0.043), m_up, 8),
        ("mouth", m_up, m_low, 1),
        ("lip_low", m_low, flat(-0.065), 9),
        ("chin", flat(-0.065), flat(-0.090), 9),
        ("under", flat(-0.090), flat(-HEAD_RY), 8),
    ]
    return spans


def head_grid(face):
    t = np.arange(COLS + 1) / COLS
    lons = 2 * math.pi * t + 0.55 * np.sin(2 * math.pi * t)      # closer columns on the face

    def lat_on(line):
        lat = np.zeros_like(lons)
        for _ in range(6):
            x = head_surface(lat, lons, face)[..., 0]
            lat = np.arcsin(np.clip(line(x) / HEAD_RY, -1, 1))
        return lat

    lats, labels = [], []
    for name, a, b, steps in head_rows():
        la, lb = lat_on(a), lat_on(b)
        for k in range(steps):
            lats.append(la + (lb - la) * k / steps)
            labels.append((name, k / steps))
    lats.append(lat_on(head_rows()[-1][2]))
    labels.append(("under", 1.0))
    lats = np.array(lats)
    grid = head_surface(lats, np.broadcast_to(lons, lats.shape), face)
    return wrap_lids(grid), labels


def add_skin(parts, face):
    grid, labels = head_grid(face)
    rows = len(labels)
    names = [n for n, _ in labels]
    first = {}
    for i, n in enumerate(names):
        first.setdefault(n, i)
    r_upper, r_lower = first["eye"], first["lid_low"]
    r_crease = first["lid_up"]
    r_mup, r_mlow = first["mouth"], first["lip_low"]
    index = np.zeros((rows, COLS + 1), dtype=int)
    for r in range(rows):
        for c in range(COLS + 1):
            x, y, z = grid[r, c]
            lower = r >= r_mlow
            browa, browi = brow_weights(x, y, z)
            close = None
            blink = {}
            if r_crease <= r <= r_upper and z > 0.045 and abs(abs(x) - EYE_X) < EYE_HALF:
                f = (r - r_crease) / (r_upper - r_crease)
                f = f ** 0.8
                up, low = eye_edges(x)
                ny = y - (float(up) - float(low) - 0.0004) * f
                dx = abs(x) - EYE_X
                nz = z + float(lid_sphere_z(dx, ny - EYE_Y, LID_R + 0.0002) - lid_sphere_z(dx, y - EYE_Y, LID_R)) * f
                if f > 0.15:
                    nz = max(nz, float(lid_sphere_z(dx, ny - EYE_Y, EYE_R + 0.0017)))
                close = (x, ny, nz)
                blink = {"blink_l": 1.0} if x > 0 else {"blink_r": 1.0}
            index[r, c] = parts.add(
                (x, y, z), uv=(c / COLS, 1 - r / (rows - 1)), close=close,
                jaw=jaw_weight(x, y, z, lower), lip=lip_weight(x, y, z),
                side=-1 if lower else 1, taper=mouth_taper(x), brow=browa, brow_in=browi, **blink)
    for r in range(rows - 1):
        for c in range(COLS):
            quad = (index[r, c], index[r + 1, c], index[r + 1, c + 1], index[r, c + 1])
            xs = [parts.pos[i][0] for i in quad]
            zs = min(parts.pos[i][2] for i in quad)
            mx = float(np.mean(xs))
            if zs > 0.04 and r == r_upper and abs(abs(mx) - EYE_X) < EYE_HALF * 0.985:
                continue                                   # the eye's opening
            if zs > 0.04 and r == r_mup and abs(mx) < MOUTH_HALF:
                continue                                   # the mouth's opening
            parts.quad(*quad, "skin")
    return grid, index, {"upper": r_upper, "lower": r_lower, "mup": r_mup, "mlow": r_mlow}


def add_eye_rims(parts, index, r, lash=1.0, lash_colour=None):
    """The thickness of the lids, turned in to the eyeball, and the lashes."""
    for s in (1, -1):
        for edge, row in (("up", r["upper"]), ("low", r["lower"])):
            cols = [c for c in range(COLS + 1)
                    if parts.pos[index[row, c]][2] > 0.045 and abs(parts.pos[index[row, c]][0] - s * EYE_X) <= EYE_HALF * 1.04]
            rim, lash0, lash1 = [], [], []
            for c in cols:
                i = index[row, c]
                p, q = parts.pos[i], parts.close[i]
                centre = np.array([s * EYE_X, EYE_Y, EYE_Z])

                def turned(v):
                    d = v - centre
                    return centre + d / np.linalg.norm(d) * (EYE_R + 0.0001)

                fields = {f: parts.data[f][i] for f in Parts.FIELDS}
                rim.append(parts.add(turned(p), col=hexrgb(0x9c5c52), close=turned(q), **fields))
                d = abs((abs(p[0]) - EYE_X) / EYE_HALF)
                length = lash * (0.0021 if edge == "up" else 0.0008) * max(0.0, 1 - d ** 4)
                tip = np.array([s * 0.00015 * length / 0.002, (-0.35 if edge == "up" else -0.8) * length, length])
                lash0.append(parts.add(p + (0, 0, 0.0002), col=hexrgb(lash_colour or 0x1d1210), close=q + (0, 0, 0.0002), **fields))
                lash1.append(parts.add(p + tip, col=hexrgb(lash_colour or 0x120b09), close=q + tip, **fields))
            edge_row = [index[row, c] for c in cols]
            parts.strip([edge_row, rim], "vcol")
            parts.strip([lash0, lash1], "hair")


def add_mouth(parts, grid, index, r, look):
    """The inside of the mouth, the teeth and the tongue."""
    cols = [c for c in range(COLS + 1)
            if parts.pos[index[r["mup"], c]][2] > 0.045 and abs(parts.pos[index[r["mup"], c]][0]) <= MOUTH_HALF + 0.001]
    centre = min(cols, key=lambda c: abs(parts.pos[index[r["mup"], c]][0]))
    lip_z = float(parts.pos[index[r["mup"], centre]][2])
    ml = float(mouth_line(0.0))
    for sign, row in ((1, r["mup"]), (-1, r["mlow"])):
        rings = [[index[row, c] for c in cols]]
        steps = [(0.0004, -0.0035, hexrgb(0x7a3430), 0.8), (0.0085, -0.0105, hexrgb(0x3a1212), 0.45),
                 (0.0075, -0.0240, hexrgb(0x1a0707), 0.15), (0.0, -0.0300, hexrgb(0x0c0303), 0.0)]
        for n, (dy, dz, colour, lipw) in enumerate(steps):
            ring = []
            for c in cols:
                i = index[row, c]
                p = parts.pos[i]
                q = p + np.array([-p[0] * 0.08 * n, sign * dy, dz])
                if n == len(steps) - 1:
                    q = np.array([p[0] * 0.7, mouth_line(p[0]), p[2] + dz])
                jw = parts.data["jaw"][i]
                if n >= 2:
                    jw = jw + (0.5 - jw) * (0.5 if n == 2 else 1.0)
                ring.append(parts.add(q, col=colour, jaw=jw, lip=parts.data["lip"][i] * lipw, side=sign, taper=mouth_taper(p[0])))
            rings.append(ring)
        parts.strip(rings, "vcol")

    # teeth: eight to a jaw, each a little curved slab on the arch
    for sign, jaw in ((1, 0.0), (-1, 1.0)):
        widths = [0.0034, 0.0038, 0.0034, 0.0041, 0.0041, 0.0034, 0.0038, 0.0034]
        if sign < 0:
            widths = [w * 0.9 for w in widths]
        x = -sum(widths) / 2
        for w in widths:
            rows = []
            for j, fy in enumerate((0.0, 0.35, 0.75, 1.0)):
                ring = []
                for k, fx in enumerate((0.04, 0.2, 0.5, 0.8, 0.96)):
                    px = x + w * fx
                    arch = (px / 0.017) ** 2 * 0.0062
                    bulge = 0.0009 * math.sin(math.pi * fx)
                    if sign > 0:
                        py = ml + 0.0072 - 0.0079 * fy + (0.0005 if fy == 1.0 and fx in (0.04, 0.96) else 0)
                        pz = lip_z - 0.0064 - arch + bulge
                    else:
                        py = ml - 0.0086 + 0.0069 * fy - (0.0004 if fy == 1.0 and fx in (0.04, 0.96) else 0)
                        pz = lip_z - 0.0086 - arch + bulge
                    shade = 0.72 + 0.28 * math.sin(math.pi * fx) - 0.12 * (px / 0.017) ** 2
                    ring.append(parts.add((px, py, pz), col=hexrgb(0xd8cdb6) * shade, jaw=jaw))
                rows.append(ring)
            parts.strip(rows, "vcol")
            x += w

    # tongue
    c = np.array([0.0, ml - 0.0092, lip_z - 0.024])
    rows = []
    for a in range(13):
        lat = -math.pi / 2 + math.pi * a / 12
        ring = []
        for b in range(18):
            lon = 2 * math.pi * b / 18
            d = np.array([math.cos(lat) * math.cos(lon) * 0.0145, math.sin(lat) * 0.0042, math.cos(lat) * math.sin(lon) * 0.0150])
            tip = float(sstep(-0.004, 0.015, d[2]))
            ring.append(parts.add(c + d, col=hexrgb(0x8c3f40) * (0.85 + 0.15 * math.sin(lat)), jaw=1.0, tongue=tip))
        rows.append(ring)
    parts.strip(rows, "vcol", closed=True)
    return lip_z


def add_ears(parts, face, skin):
    for s in (1, -1):
        c = np.array([s * (0.0705 * face["w"]), 0.003, -0.014])
        basis = [np.array([0.0, 0.0, -s]), np.array([0.0, 1.0, 0.12]), np.array([s, 0.0, 0.28])]
        basis = [b / np.linalg.norm(b) for b in basis]
        rows = []
        for a in range(13):
            lat = -math.pi / 2 + math.pi * a / 12
            ring = []
            for b in range(20):
                lon = 2 * math.pi * b / 20
                X, Y, Z = math.cos(lat) * math.cos(lon), math.sin(lat), math.cos(lat) * math.sin(lon)
                rx, ry, rz = 0.0175, 0.0295, 0.0085
                if Y < -0.5:
                    rx *= 0.8
                q = c + basis[0] * X * rx + basis[1] * Y * ry + basis[2] * Z * rz
                hollow = float(gauss(X * 0.0175 - 0.002, Y * 0.0295 + 0.002, 0.0072, 0.0115)) if Z > 0 else 0.0
                fold = float(gauss(math.hypot(X, Y) - 0.62, 0, 0.1, 1)) if Z > 0 else 0.0
                q = q - basis[2] * hollow * 0.0042 + basis[2] * fold * 0.0012
                colour = mix(skin, hexrgb(0x8e4a3e), 0.22 + 0.55 * hollow)
                ring.append(parts.add(q, col=colour))
            rows.append(ring)
        parts.strip(rows, "vcol", closed=True)


def add_neck(parts, look):
    skin = hexrgb(look["skin"])
    n = look["neck"]
    # rings: y, half width, half depth, z of the middle, follows the head
    rings = [(-0.052, 0.80, 0.82, -0.022, 1.0), (-0.078, 0.93, 0.95, -0.026, 0.85), (-0.100, 0.96, 0.97, -0.024, 0.55),
             (-0.125, 1.03, 1.00, -0.022, 0.2), (-0.148, 1.20, 1.07, -0.022, 0.0), (-0.168, 1.50, 1.15, -0.023, 0.0)]
    rows = []
    for y, wx, wz, z, _ in rings:
        ring = []
        for k in range(40):
            a = 2 * math.pi * k / 40
            sa, ca = math.sin(a), math.cos(a)
            adam = 0.0035 * look["adam"] * float(gauss(a - math.pi / 2, y + 0.112, 0.22, 0.012))
            q = np.array([ca * n * wx, y, z + sa * n * wz * 0.96 + adam])
            shade = 1 - 0.14 * float(sstep(-0.12, -0.07, y)) * max(0.0, sa)
            stub = look["stubble"] * float(sstep(-0.115, -0.085, y)) * max(0.0, sa)
            shade *= 0.93 + 0.12 * float(noise(q, 90, 2.0))
            colour = mix(skin * shade, hexrgb(0x5b4a42), 0.3 * stub)
            ring.append(parts.add(q, col=colour, bone="neck" if y < -0.095 else "head"))
        rows.append(ring)
    parts.strip(rows, "vcol", closed=True)
    # the neck of the shirt or jacket, so the head does not float
    cloth = hexrgb(look["collar"])
    rows = []
    for y, wx, wz, z in [(-0.150, 1.12, 1.12, -0.022), (-0.140, 1.18, 1.17, -0.023), (-0.158, 1.36, 1.28, -0.023),
                         (-0.185, 1.85, 1.45, -0.025), (-0.215, 2.7, 1.65, -0.028)]:
        y += look["collar_lift"]
        ring = []
        for k in range(48):
            a = 2 * math.pi * k / 48
            notch = look.get("collar_notch", 0.016) * float(gauss(a - math.pi / 2, 0, 0.35, 1))   # open at the throat
            weave = 0.9 + 0.2 * ((k % 2) ^ 1)
            wide = n * look.get("collar_scale", 1.0)
            q = np.array([math.cos(a) * wide * wx, y - notch, z + math.sin(a) * wide * wz])
            ring.append(parts.add(q, col=cloth * weave, bone="neck"))
        rows.append(ring)
    parts.strip(rows, "cloth", closed=True)
    if "under_collar" not in look:
        return
    under = hexrgb(look["under_collar"])
    rows = []
    for y, wx, wz, z in [(-0.146, 1.16, 1.11, -0.022), (-0.157, 1.26, 1.20, -0.023), (-0.178, 1.55, 1.34, -0.024),
                         (-0.205, 2.15, 1.50, -0.027)]:
        ring = []
        for k in range(48):
            a = 2 * math.pi * k / 48
            notch = 0.018 * float(gauss(a - math.pi / 2, 0, 0.28, 1))
            q = np.array([math.cos(a) * n * wx, y + look["collar_lift"] - notch, z + math.sin(a) * n * wz])
            ring.append(parts.add(q, col=under * (0.94 + 0.1 * ((k % 6) > 1)), bone="neck"))
        rows.append(ring)
    parts.strip(rows, "cloth", closed=True)


def lat_lon_of(x, y, face):
    lat = math.asin(max(-1.0, min(1.0, y / HEAD_RY)))
    lon = math.pi - math.asin(max(-1.0, min(1.0, x / (0.074 * face["w"] * math.cos(lat)))))
    return lat, lon


def add_brows(parts, face, look):
    """Brows as many short hairs lying along the brow ridge."""
    rng = np.random.default_rng(look["seed"])
    path = np.array(look["brow_path"])
    hair = hexrgb(look["hair"]) * 0.75
    for s in (1, -1):
        for _ in range(look["brow_hairs"]):
            t = rng.random()
            px = float(np.interp(t, np.linspace(0, 1, len(path)), path[:, 0]))
            py = float(np.interp(t, np.linspace(0, 1, len(path)), path[:, 1]))
            thick = look["brow_thick"] * (1 - 0.65 * t ** 2) * min(1.0, 0.35 + t * 5)
            py += (rng.random() - 0.5) * thick
            grow = np.array([0.55 + 0.45 * t, 0.65 * (1 - t) ** 2 - 0.18 * t])
            grow /= np.linalg.norm(grow)
            length = 0.0035 + 0.0025 * rng.random()
            side = np.array([-grow[1], grow[0]]) * 0.00022
            pts = []
            for u, w in ((0.0, 1.0), (0.55, 0.8), (1.0, 0.08)):
                at = np.array([px, py]) + grow * length * u
                for k in (-1, 1):
                    v = at + side * w * k
                    lat, lon = lat_lon_of(s * v[0], v[1], face)
                    q = head_surface(np.array(lat), np.array(lon), face) + np.array([0, 0, 0.00045 + 0.0006 * math.sin(math.pi * u)])
                    a, b = brow_weights(*q)
                    pts.append(parts.add(q, col=hair * (0.8 + 0.4 * rng.random()), brow=a, brow_in=b))
            parts.strip([pts[0:2], pts[2:4], pts[4:6]], "hair")


# ---------------------------------------------------------------------------
# The shape keys
def pose(parts_arrays, p):
    """Every vertex's place for a mouth shape or expression `p`."""
    base, close, d = parts_arrays
    q = base.copy()
    x, y = q[:, 0], q[:, 1]
    lip, side = d["lip"], d["side"]
    up, low = (side > 0), (side < 0)
    wide, rnd = p.get("wide", 0.0), p.get("round", 0.0)
    q[:, 0] = x * (1 + 0.20 * wide * lip - 0.36 * rnd * lip)
    q[:, 2] += rnd * 0.0065 * lip - wide * 0.0012 * lip
    taper = d["taper"]
    q[:, 1] += rnd * 0.0019 * lip * side * taper              # pursed lips open into a ring
    q[:, 1] += p.get("lift", 0.0) * 0.0026 * lip * up * taper
    press = p.get("press", 0.0)
    q[:, 1] += press * lip * taper * np.where(up, -0.0006, 0.0006) * (up | low)
    q[:, 2] -= press * 0.0022 * lip
    tuck = p.get("tuck", 0.0)
    q[:, 1] += tuck * 0.0046 * lip * low * taper
    q[:, 2] -= tuck * 0.0062 * lip * low
    tongue = p.get("tongue", 0.0)
    q[:, 1] += tongue * 0.0125 * d["tongue"]
    q[:, 2] += tongue * 0.0045 * d["tongue"]
    jaw = p.get("jaw", 0.0)
    if jaw:
        a = jaw * JAW_ANGLE * d["jaw"]
        ry = q[:, 1] - JAW_PIVOT[1]
        rz = q[:, 2] - JAW_PIVOT[2]
        q[:, 1] = JAW_PIVOT[1] + ry * np.cos(a) - rz * np.sin(a)
        q[:, 2] = JAW_PIVOT[2] + ry * np.sin(a) + rz * np.cos(a)
    for key in ("blink_l", "blink_r"):
        w = p.get(key, 0.0) * d[key]
        q += (close - base) * w[:, None]
    up_b, down_b = p.get("brow_up", 0.0), p.get("brow_down", 0.0)
    q[:, 1] += up_b * (0.0062 * d["brow"] + 0.002 * d["brow_in"])
    q[:, 1] -= down_b * (0.0052 * d["brow_in"] + 0.0012 * d["brow"])
    q[:, 0] -= down_b * 0.0022 * d["brow_in"] * np.sign(base[:, 0]) * sstep(0.002, 0.016, np.abs(base[:, 0]))
    return q


# ---------------------------------------------------------------------------
# The skin picture
def skin_picture(grid, face, look):
    size = TEXTURE_SIZE
    rows, cols = grid.shape[0], grid.shape[1]
    col_at = (np.arange(size) + 0.5) / size * (cols - 1)
    row_at = (1 - (np.arange(size) + 0.5) / size) * (rows - 1)
    c0 = np.minimum(col_at.astype(int), cols - 2)
    r0 = np.minimum(row_at.astype(int), rows - 2)
    fc = (col_at - c0)[None, :, None]
    fr = (row_at - r0)[:, None, None]
    g = grid
    p = ((g[r0][:, c0] * (1 - fc) + g[r0][:, c0 + 1] * fc) * (1 - fr)
         + (g[r0 + 1][:, c0] * (1 - fc) + g[r0 + 1][:, c0 + 1] * fc) * fr)
    x, y, z = p[..., 0], p[..., 1], p[..., 2]
    ax = np.abs(x)
    front = sstep(0.02, 0.06, z)
    skin = hexrgb(look["skin"])
    c = np.broadcast_to(skin, p.shape).copy()
    # uneven colour at three sizes, and pores
    blotch = look.get("mottle", 1.0)
    c *= 1 + blotch * ((noise(p, 55) - 0.5) * 0.09 + (noise(p, 220, 3.1) - 0.5) * 0.08 + (noise(p, 900, 7.7) - 0.5) * 0.07)[..., None]
    red = noise(p, 120, 11.0)
    c = mix(c, hexrgb(0xb86456), 0.22 * blotch * sstep(0.45, 0.8, red))
    c = mix(c, hexrgb(0xc9644f), look["flush"] * gauss(ax - 0.044, y + 0.018, 0.017, 0.014) * front)
    c = mix(c, hexrgb(0xc06a58), 0.28 * gauss(x, y + 0.024, 0.012, 0.009) * sstep(0.05, 0.09, z))
    c = mix(c, hexrgb(0x8a5a58), look["tired"] * gauss(ax - 0.030, y + 0.0015, 0.0115, 0.0042) * front)   # under the eyes
    c = mix(c, skin * 0.76, 0.30 * gauss(ax - 0.031, y - 0.021, 0.014, 0.0045) * front)                    # the lid fold
    upper, lower = eye_edges(x)
    eye_span = sstep(EYE_HALF * 1.05, EYE_HALF * 0.8, np.abs(ax - EYE_X)) * front
    c = mix(c, hexrgb(0x3d231c), look.get("lid_line", 0.75) * np.exp(-((y - upper - 0.0003) / 0.00055) ** 2) * eye_span)
    c = mix(c, hexrgb(0x7a4a3e), 0.45 * np.exp(-((y - lower + 0.0003) / 0.0005) ** 2) * eye_span)
    # creases: the corners of the eyes, the forehead, beside the mouth
    lines = look["lines"]
    for k, (slope, lift) in enumerate(((0.35, 0.0), (0.0, -0.003), (-0.35, -0.0058))):
        lane = np.exp(-((y - (EYE_Y + lift + slope * (ax - 0.047))) / 0.00045) ** 2) * gauss(ax - 0.049, 0 * y, 0.0048, 1)
        c = mix(c, skin * 0.68, lines * 0.55 * lane * front)
    for k, yy in enumerate((0.058, 0.0675)):
        wave = yy + 0.0012 * np.sin(x * 130 + k * 2)
        c = mix(c, skin * 0.74, lines * 0.35 * np.exp(-((y - wave) / 0.0006) ** 2) * sstep(0.045, 0.02, ax) * front)
    c = mix(c, skin * 0.72, lines * 0.45 * gauss(ax - (0.0215 + (-0.030 - y) * 0.28), y + 0.044, 0.0011, 0.0105) * front)
    c = mix(c, hexrgb(0x6a352a), 0.45 * gauss(ax - 0.0063, y + 0.0352, 0.0018, 0.0010) * front)   # inside the nostrils
    # lips: the upper one's bow, the fuller lower one
    ml = mouth_line(x)
    span = np.clip(1 - (x / (MOUTH_HALF * 1.04)) ** 2, 0, 1)
    top = ml + look["lip_h"] * span ** 0.8 * (1 - 0.16 * np.exp(-(x / 0.0032) ** 2))
    bottom = ml - look["lip_h"] * 1.18 * span ** 0.75
    dy = y - ml
    lips = sstep(-0.0008, 0.0008, np.where(dy >= 0, top - y, y - bottom)) * sstep(0.04, 0.07, z) * (span > 0)
    lip_colour = mix(skin, hexrgb(look["lip_colour"]), look["lip_strength"])
    ridges = 1 + (noise(p * np.array([4.0, 0.6, 1.0]), 300, 21.0) - 0.5) * 0.22
    lip_colour = lip_colour * ridges[..., None] * np.where(dy >= 0, 0.9, 1.04)[..., None]
    c = mix(c, lip_colour, lips * 0.92)
    c = mix(c, hexrgb(0x421a17), 0.8 * np.exp(-(dy / 0.0007) ** 2) * (span > 0) * sstep(0.04, 0.07, z))
    # stubble: jaw, chin and upper lip
    if look["stubble"]:
        beard = np.maximum.reduce([
            sstep(-0.022, -0.064, y) * sstep(-0.012, 0.028, z),
            gauss(x, y + 0.042, 0.017, 0.0055),
        ]) * (1 - lips) * (1 - 0.85 * gauss(ax - 0.044, y + 0.030, 0.017, 0.019))
        turn = np.array([[0.74, -0.46, 0.49], [0.58, 0.81, -0.11], [-0.34, 0.36, 0.87]])
        fine = noise(p @ turn, 1900, 5.0) * 0.6 + noise(p @ turn.T, 1300, 8.0) * 0.4
        dots = sstep(0.54, 0.74, fine) * (0.55 + 0.45 * noise(p, 260, 9.0))
        c = mix(c, hexrgb(0x4a4140), look["stubble"] * beard * 0.20)
        c = mix(c, hexrgb(0x2c201b), look["stubble"] * beard * dots * 0.55)
    # the scalp under the hair, so no skin shines between the locks
    lonw = np.arctan2(ax, z + 0.0)
    scalp = sstep(0.0, 0.007, y - hairline_y(np.degrees(lonw), look))
    c = mix(c, hexrgb(look["hair"]) * 0.75, 0.9 * scalp)
    c = np.clip(c, 0, 1)
    rgba = np.ones((size, size, 4), dtype=np.float32)
    rgba[..., :3] = c
    image = bpy.data.images.new(look["name"] + "_skin", size, size, alpha=True)
    image.pixels.foreach_set(rgba.ravel())
    return image


# ---------------------------------------------------------------------------
# Hair
def hairline_lat(lon_deg, look):
    """How far down the hair comes, as a latitude, `lon_deg` round from the front."""
    pts = np.array(look["hairline"], dtype=float)
    return np.interp(np.abs(lon_deg), pts[:, 0], pts[:, 1])


def hairline_y(lon_deg, look):
    return HEAD_RY * np.sin(hairline_lat(lon_deg, look))


def add_hair(parts, face, look):
    """A close-fitting cap under many curved locks, laid from the crown outwards."""
    rng = np.random.default_rng(look["seed"] + 1)
    hair = hexrgb(look["hair"])
    n_lon, n_lat = 64, 14
    rows = [[] for _ in range(n_lat + 1)]
    for k in range(n_lon):
        lon = 2 * math.pi * k / n_lon
        from_front = math.degrees(math.atan2(math.sin(lon - math.pi), math.cos(lon - math.pi)))
        jag = (float(noise(np.array([k * 0.55, 1.0, 2.0]), 1.0)) - 0.5) * 0.05
        line = float(hairline_lat(from_front, look)) + jag
        for r in range(n_lat + 1):
            u = r / n_lat
            lat = math.pi / 2 - (math.pi / 2 - line) * u
            p = head_surface(np.array(lat), np.array(lon), face)
            out = p * np.array([1.0, 0.6, 1.0])
            out /= np.linalg.norm(out)
            thick = 0.0022 * (1 - sstep(0.6, 1.0, u)) + 0.0003
            colour = mix(hair * (0.6 + 0.2 * rng.random()), hexrgb(look["skin"]) * 0.55, 0.65 * float(sstep(0.82, 1.0, u)))
            rows[r].append(parts.add(p + out * thick, col=colour))
    parts.strip(rows, "hair", closed=True)

    for n in range(look["locks"] + look["edge_locks"]):
        edge = n >= look["locks"]
        lon = math.pi + (rng.random() - 0.5) * 2.6 if edge else rng.random() * 2 * math.pi
        from_front = math.degrees(math.atan2(math.sin(lon - math.pi), math.cos(lon - math.pi)))
        line = float(hairline_lat(from_front, look))
        u = 0.90 + 0.11 * rng.random() if edge else math.sqrt(rng.random())
        lat = math.pi / 2 - (math.pi / 2 - line) * u * 0.99
        p0 = head_surface(np.array(lat), np.array(lon), face)
        flow = np.array(look["flow"](p0, from_front, u), dtype=float)
        normal = p0 / np.linalg.norm(p0)
        flow = flow - normal * float(flow @ normal)
        flow += rng.normal(0, look["mess"], 3)
        flow /= max(1e-6, np.linalg.norm(flow))
        length = look["length"](p0, from_front, u) * (0.75 + 0.5 * rng.random()) * (0.42 if edge else 1.0)
        across = np.cross(flow, normal)
        across /= max(1e-6, np.linalg.norm(across))
        width = look["lock_width"] * (0.7 + 0.6 * rng.random()) * (0.4 if edge else 1.0)
        lift = look["lift"](p0, from_front, u) * (0.6 + 0.8 * rng.random())
        shade = 0.7 + 0.75 * rng.random()
        pts = []
        for j, s in enumerate((0.0, 0.33, 0.66, 1.0)):
            at = p0 + flow * length * s
            # keep the lock on the skull as it runs
            rad = np.linalg.norm(at)
            on = at / rad
            la = math.asin(max(-1.0, min(1.0, on[1])))
            lo = math.atan2(on[0], -on[2])
            surf = head_surface(np.array(la), np.array(lo), face)
            if np.linalg.norm(at) < np.linalg.norm(surf) or look["hug"]:
                at = surf
            n = at / np.linalg.norm(at)
            at = at + n * ((0.0006 if edge else 0.0030) + lift * math.sin(math.pi * min(1.0, s * 0.85)))
            w = width * (1.0, 0.9, 0.62, 0.06)[j]
            for e in (-1, 1):
                pts.append(parts.add(at + across * w * e, col=hair * shade * (0.8 + 0.28 * s)))
        parts.strip([pts[0:2], pts[2:4], pts[4:6], pts[6:8]], "hair")


def strand_picture(seed):
    """Grey hair strands on clear ground: root at the top, tips thinning at the bottom."""
    w, h = 512, 1024
    rng = np.random.default_rng(seed)
    light = np.zeros((h, w))
    cover = np.zeros((h, w))
    down = np.linspace(0, 1, h)                       # 0 root, 1 tip
    xs = np.arange(w)
    for _ in range(430):
        x0 = rng.uniform(-4, w + 4)
        reach = rng.uniform(0.62, 1.0)
        half = rng.uniform(0.7, 1.9)
        tone = rng.uniform(0.55, 1.0)
        sway = rng.uniform(1.0, 5.0) * np.sin(down * rng.uniform(4, 11) + rng.uniform(0, 6))
        at = x0 + sway
        thick = half * np.clip((reach - down) / 0.22, 0, 1)
        a = np.clip(thick[:, None] - np.abs(xs[None, :] - at[:, None]) + 0.5, 0, 1)
        shine = tone * (0.86 + 0.14 * np.sin(down * 9 + x0))
        light = light * (1 - a) + a * shine[:, None]
        cover = cover + a * (1 - cover)
    # solid near the roots, so the scalp never shows
    root_cover = np.clip((0.16 - down) / 0.12, 0, 1)[:, None] * np.ones((1, w))
    light = np.where(cover > 0.05, light / np.maximum(cover, 0.05), 0.66)
    cover = np.maximum(cover, root_cover)
    across = (xs % 128) / 127.0                       # within one card
    wisps = np.clip(np.minimum(across, 1 - across) / 0.22, 0, 1)
    cover = cover * np.maximum(wisps[None, :], (cover > 0.9) * wisps[None, :] ** 0.4)
    rgba = np.ones((h, w, 4), dtype=np.float32)
    rgba[..., :3] = np.clip(light, 0.35, 1.0)[..., None]
    rgba[..., 3] = np.clip(cover, 0, 1)
    image = bpy.data.images.new("hair_strands", w, h, alpha=True)
    image.pixels.foreach_set(rgba[::-1].ravel())      # picture rows run bottom up
    return image


def card_material(image, rough, specular):
    """The strand picture, tinted by each card's colour, clear between the strands."""
    mat = vertex_material("HairCards", rough, specular)
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    bsdf = nodes.get("Principled BSDF")
    attr = next(n for n in nodes if n.bl_idname == "ShaderNodeVertexColor")
    tex = nodes.new("ShaderNodeTexImage")
    tex.image = image
    tint = nodes.new("ShaderNodeVectorMath")
    tint.operation = "MULTIPLY"
    links.new(tex.outputs["Color"], tint.inputs[0])
    links.new(attr.outputs["Color"], tint.inputs[1])
    links.new(tint.outputs[0], bsdf.inputs["Base Color"])
    links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
    return mat


def add_long_hair(parts, face, look):
    """Shoulder-length hair: strands from an off-centre parting, over the skull,
    then hanging in loose waves behind the face. Angles are round from the front,
    positive towards the person's left."""
    rng = np.random.default_rng(look["seed"] + 2)
    hair = hexrgb(look["hair"])
    long = look["long"]
    part_x = long["parting"]

    def on_head(d, thick):
        d = d / np.linalg.norm(d)
        lat = math.asin(max(-1.0, min(1.0, d[1])))
        lon = math.atan2(d[0], -d[2])
        p = head_surface(np.array(lat), np.array(lon), face)
        return p + p / np.linalg.norm(p) * thick

    def ribbon(path, width, shade):
        pts = []
        u0 = int(rng.integers(4)) * 0.25 + 0.004
        for j, at in enumerate(path):
            along = path[min(j + 1, len(path) - 1)] - path[max(j - 1, 0)]
            out = at * np.array([1.0, 0.25, 1.0])
            across = np.cross(along, out)
            across /= max(1e-9, np.linalg.norm(across))
            u = j / (len(path) - 1)
            w = width * (1 - 0.45 * float(sstep(0.75, 1.0, u))) * (0.5 + 0.5 * float(sstep(0.0, 0.18, u)))
            tone = shade * (0.82 + 0.3 * math.sin(math.pi * u) + 0.1 * u)
            for e in (-1, 1):
                pts.append(parts.add(at + across * w * e, col=hair * tone * 1.22,
                                     uv=(u0 + 0.121 * (e + 1), 1 - u)))
        parts.strip([pts[i:i + 2] for i in range(0, len(pts), 2)], "cards")

    for n in range(long["strands"]):
        side = 1 if rng.random() < 0.5 else -1
        # where it falls: beside the face (62 degrees) round to the middle of the back (180)
        phi = math.radians(62 + 118 * rng.random() ** 0.85)
        t = min(1.0, max(0.0, (math.degrees(phi) - 62) / 105 + rng.normal(0, 0.09)))
        z0 = 0.063 - 0.118 * t
        x0 = part_x + side * 0.0015 * rng.random()
        y0 = math.sqrt(max(0.02, 1 - (x0 / 0.074) ** 2 - (z0 / 0.096) ** 2))
        root = np.array([x0 / 0.074, y0, z0 / 0.096])
        root /= np.linalg.norm(root)
        drop_y = rng.uniform(-0.12, 0.12)
        release = np.array([side * math.sin(phi), drop_y, math.cos(phi)])
        release /= np.linalg.norm(release)
        angle = math.acos(max(-1.0, min(1.0, float(root @ release))))
        thick = 0.0030 + long["body"] * rng.random()
        path = []
        for j in range(9):
            u = j / 8
            d = (root * math.sin((1 - u) * angle) + release * math.sin(u * angle)) / max(1e-6, math.sin(angle))
            path.append(on_head(d, 0.0012 + thick * float(sstep(0.0, 0.5, u))))
        start = path[-1]
        radius = math.hypot(start[0], start[2] + 0.012)
        theta = math.atan2(start[0], start[2] + 0.012)
        end_y = long["end"] + rng.normal(0, 0.012) - 0.012 * float(sstep(2.2, 3.1, phi))
        phase = (theta * 3.1 + rng.random() * 1.4)
        for j in range(1, 10):
            v = j / 9
            y = start[1] + (end_y - start[1]) * v
            clear = 0.086 * float(sstep(-0.085, -0.150, y))          # over the collar, never through it
            r = max(radius * (1 - 0.20 * v) + 0.006 * math.sin(math.pi * v), clear + thick * 0.5)
            r -= 0.007 * v ** 3                                      # the ends turn under
            wave = long["wave"] * math.sin(v * 6.5 + phase) * min(1.0, v * 2.0)
            r += wave
            th = theta + side * (0.10 * v if phi < math.radians(95) else 0.0) + wave * 1.4
            path.append(np.array([r * math.sin(th), y, r * math.cos(th) - 0.012]))
        ribbon(path, long["width"] * (0.6 + 0.8 * rng.random()), 0.68 + 0.62 * rng.random())

    # a sheet behind the strands, so no gap shows through the back
    rows = []
    for j in range(9):
        v = j / 8
        ring = []
        for k in range(33):
            th = math.radians(100 + 160 * k / 32)
            y = 0.0 + (long["end"] + 0.022 - 0.0) * v
            lat = math.asin(max(-1.0, min(1.0, y / HEAD_RY)))
            skull = head_surface(np.array(max(lat, -0.35)), np.array(math.pi - th), face)
            r = math.hypot(skull[0], skull[2] + 0.012) * (1 - 0.16 * v)
            r = max(r, 0.082 * float(sstep(-0.085, -0.150, y)))
            edge = 0.9 + 0.1 * math.sin(math.pi * k / 32)
            ring.append(parts.add((r * edge * math.sin(th), y, r * edge * math.cos(th) - 0.012),
                                  col=hair * (0.46 + 0.12 * ((k * 7) % 5) / 4)))
        rows.append(ring)
    parts.strip(rows, "hair")


# ---------------------------------------------------------------------------
# Blender
def to_blender(v):
    return (float(v[0]), float(-v[2]), float(v[1]))


def srgb_to_linear(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def vertex_material(name, rough, specular=0.5, sss=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    bsdf = nodes.get("Principled BSDF")
    attr = nodes.new("ShaderNodeVertexColor")
    attr.layer_name = "Col"
    links.new(attr.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Specular IOR Level"].default_value = specular
    if sss:
        bsdf.inputs["Subsurface Weight"].default_value = sss
        bsdf.inputs["Subsurface Scale"].default_value = 0.0025
    return mat


def skin_material(image):
    mat = bpy.data.materials.new("Skin")
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    bsdf = nodes.get("Principled BSDF")
    tex = nodes.new("ShaderNodeTexImage")
    tex.image = image
    links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.5
    bsdf.inputs["Specular IOR Level"].default_value = 0.35
    bsdf.inputs["Subsurface Weight"].default_value = 0.25
    bsdf.inputs["Subsurface Scale"].default_value = 0.0022
    grain = nodes.new("ShaderNodeTexNoise")
    grain.inputs["Scale"].default_value = 1100.0
    coords = nodes.new("ShaderNodeTexCoord")
    links.new(coords.outputs["Object"], grain.inputs["Vector"])
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.25
    bump.inputs["Distance"].default_value = 0.0006
    links.new(grain.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_object(name, positions, faces, colours, uvs, mats, face_mats, bones, armature):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([to_blender(p) for p in positions], [], [tuple(int(i) for i in f) for f in faces])
    for m in mats:
        mesh.materials.append(m)
    colour = mesh.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
    linear = srgb_to_linear(np.clip(np.array(colours), 0, 1))
    colour.data.foreach_set("color", np.concatenate([linear, np.ones((len(linear), 1))], axis=1).ravel())
    uv = mesh.uv_layers.new(name="UVMap")
    for poly in mesh.polygons:
        poly.material_index = face_mats[poly.index]
        poly.use_smooth = True
        for li in poly.loop_indices:
            uv.data[li].uv = uvs[mesh.loops[li].vertex_index]
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    for bone in sorted(set(bones)):
        group = obj.vertex_groups.new(name=bone)
        group.add([i for i, b in enumerate(bones) if b == bone], 1.0, "REPLACE")
    modifier = obj.modifiers.new("Rig", "ARMATURE")
    modifier.object = armature
    obj.parent = armature
    return obj


def make_armature(name):
    data = bpy.data.armatures.new(name + "_rig")
    rig = bpy.data.objects.new(name + "_Rig", data)
    bpy.context.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")

    def bone(n, head, tail, parent=None):
        b = data.edit_bones.new(n)
        b.head, b.tail = to_blender(head), to_blender(tail)
        if parent:
            b.parent = data.edit_bones[parent]

    bone("neck", (0, -0.150, -0.020), (0, -0.065, -0.017))
    bone("head", (0, -0.065, -0.017), (0, 0.080, -0.010), "neck")
    for n, s in (("eyeL", 1), ("eyeR", -1)):
        bone(n, (s * EYE_X, EYE_Y, EYE_Z), (s * EYE_X, EYE_Y, EYE_Z + 0.02), "head")
    bpy.ops.object.mode_set(mode="OBJECT")
    return rig


def make_eye(name, s, look, mats, armature):
    iris = hexrgb(look["iris"])
    n_lat, n_lon = 24, 28
    positions, colours, uvs, faces = [], [], [], []
    centre = np.array([s * EYE_X, EYE_Y, EYE_Z])
    for a in range(n_lat + 1):
        # rings closer together over the iris
        t = a / n_lat
        th = math.pi * (t * t * 0.62 + t * 0.38)
        for b in range(n_lon):
            ph = 2 * math.pi * b / n_lon
            d = np.array([math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)])
            bulge = 1 + 0.045 * max(0.0, 1 - (th / 0.5) ** 2)
            positions.append(centre + d * EYE_R * bulge)
            lid_shade = 1 - 0.36 * float(sstep(0.0, 0.4, d[1])) - 0.15 * float(sstep(-0.15, -0.45, d[1]))
            if th < 0.17:
                col = np.array([0.025, 0.018, 0.016])
            elif th < 0.50:
                streak = 0.75 + 0.55 * float(noise(np.array([ph * 9.0, th * 14.0, s]), 1.0))
                base = iris
                if "iris_inner" in look:
                    base = mix(hexrgb(look["iris_inner"]), iris, float(sstep(0.22, 0.36, th)))
                col = base * streak * (1.2 - 0.35 * float(sstep(0.17, 0.5, th)))
                col = mix(col, np.array([0.07, 0.05, 0.05]), 0.75 * float(sstep(0.41, 0.50, th)))
            else:
                col = mix(hexrgb(0xd9d0c8), hexrgb(0xb08078), float(sstep(0.75, 1.5, th)) * 0.7)
            colours.append(col * lid_shade)
            uvs.append((b / n_lon, 1 - t))
    for a in range(n_lat):
        for b in range(n_lon):
            j = (b + 1) % n_lon
            faces.append((a * n_lon + b, (a + 1) * n_lon + b, (a + 1) * n_lon + j, a * n_lon + j))
    bones = [name] * len(positions)
    return make_object(look["name"] + "_" + name, positions, faces, colours, uvs, [mats["eye"]], [0] * len(faces), bones, armature)


def build(face, look):
    """Makes the head and its rig. Returns the objects that carry shape keys."""
    global eye_open, smile, pointed_eyes
    pointed_eyes = look.get("pointed_eyes", False)
    eye_open = look.get("eye_open", 1.0)
    smile = look.get("smile", 0.0)
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete()
    name = look["name"]
    rig = make_armature(name)

    parts = Parts()
    grid, index, rows = add_skin(parts, face)
    add_eye_rims(parts, index, rows, look.get("lash", 1.0), look.get("lash_colour"))
    lip_z = add_mouth(parts, grid, index, rows, look)
    add_brows(parts, face, look)
    add_ears(parts, face, hexrgb(look["skin"]))
    add_neck(parts, look)

    image = skin_picture(grid, face, look)
    mats = {
        "skin": skin_material(image),
        "vcol": vertex_material("Flesh", 0.5, 0.35, 0.1),
        "hair": vertex_material("Hair", look.get("hair_rough", 0.78), look.get("hair_shine", 0.10)),
        "cloth": vertex_material("Cloth", 0.95, 0.1),
        "eye": vertex_material("Eye", 0.06, 0.6),
    }
    order = ["skin", "vcol", "hair", "cloth"]
    face_mats = [order.index(m) for m, _ in parts.mat]
    head = make_object(name + "_Head", parts.pos, parts.faces, parts.col, parts.uv, [mats[m] for m in order], face_mats, parts.bone, rig)

    arrays = (np.array(parts.pos), np.array(parts.close), {f: np.array(v) for f, v in parts.data.items()})
    head.shape_key_add(name="Basis", from_mix=False)
    for key_name, params in {**VISEMES, **EXPRESSIONS}.items():
        key = head.shape_key_add(name=key_name, from_mix=False)
        moved = pose(arrays, params)
        coords = np.array([to_blender(p) for p in moved], dtype=np.float32)
        key.data.foreach_set("co", coords.ravel())
        key.value = 0.0                            # Blender 5 makes new keys at full value
        if np.abs(moved - arrays[0]).max() < 0.0005:
            raise RuntimeError(f"shape key {key_name} moves nothing")

    hair = Parts()
    add_hair(hair, face, look)
    if "long" in look:
        add_long_hair(hair, face, look)
    hair_mats = [mats["hair"]]
    if "long" in look:
        hair_mats.append(card_material(strand_picture(look["seed"]), look["hair_rough"], look["hair_shine"]))
    face_mats = [1 if m == "cards" else 0 for m, _ in hair.mat]
    make_object(name + "_Hair", hair.pos, hair.faces, hair.col, hair.uv, hair_mats, face_mats, hair.bone, rig)
    for n, s in (("eyeL", 1), ("eyeR", -1)):
        make_eye(n, s, look, mats, rig)
    return head, float(lip_z)


def triangles():
    total = 0
    for obj in bpy.context.scene.objects:
        if obj.type == "MESH" and not obj.name.startswith("Label"):
            total += sum(len(p.vertices) - 2 for p in obj.data.polygons)
    return total


# ---------------------------------------------------------------------------
# Close-up renders for review
def setup_render(samples=96):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "OPTIX"
        prefs.get_devices()
        for device in prefs.devices:
            device.use = device.type == "OPTIX"
        scene.cycles.device = "GPU" if any(d.use for d in prefs.devices) else "CPU"
    except (KeyError, TypeError):
        scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.transparent_max_bounces = 64                 # many layers of hair
    scene.cycles.use_denoising = True
    scene.view_settings.view_transform = "AgX"
    scene.world = bpy.data.worlds.new("Kitchen")
    scene.world.use_nodes = True
    background = scene.world.node_tree.nodes["Background"]
    background.inputs["Color"].default_value = (0.045, 0.052, 0.07, 1)
    background.inputs["Strength"].default_value = 1.0

    def light(name, kind, at, energy, colour, size=0.3):
        data = bpy.data.lights.new(name, type=kind)
        data.energy, data.color = energy, colour
        if kind == "AREA":
            data.size = size
        else:
            data.shadow_soft_size = size
        obj = bpy.data.objects.new(name, data)
        obj.location = at
        obj.rotation_euler = (-Vector(at)).to_track_quat("-Z", "Y").to_euler()
        bpy.context.collection.objects.link(obj)

    # the window is the key light (cool), the kitchen lamp a weak warm fill
    light("Window_Key", "AREA", (-0.75, -0.60, 0.30), 7.5, (0.80, 0.88, 1.0), 0.45)
    light("Lamp_Fill", "AREA", (0.80, -0.55, -0.05), 2.6, (1.0, 0.70, 0.45), 0.5)
    light("Window_Rim", "AREA", (0.55, 0.50, 0.35), 5.0, (0.65, 0.78, 1.0), 0.25)
    cam_data = bpy.data.cameras.new("Close")
    cam = bpy.data.objects.new("Close", cam_data)
    bpy.context.collection.objects.link(cam)
    scene.camera = cam


def render(path, target, distance, turn=0.0, lens=100.0, res=900):
    """`target` in the head frame; `turn` degrees round from the front."""
    scene = bpy.context.scene
    cam = scene.camera
    cam.data.lens = lens
    aim = Vector(to_blender(target))
    a = math.radians(turn)
    cam.location = aim + Vector((-math.sin(a) * distance, -math.cos(a) * distance, 0.0))
    cam.rotation_euler = (aim - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.render.resolution_x = scene.render.resolution_y = res
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


def label(text, at):
    curve = bpy.data.curves.new("Label", type="FONT")
    curve.body = text
    curve.size = 0.007
    obj = bpy.data.objects.new("Label_" + text, curve)
    obj.location = to_blender(at)
    obj.rotation_euler = (math.radians(90), 0, 0)
    mat = bpy.data.materials.new("LabelWhite")
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    emit = nodes.new("ShaderNodeEmission")
    links.new(emit.outputs[0], nodes["Material Output"].inputs["Surface"])
    curve.materials.append(mat)
    bpy.context.collection.objects.link(obj)
    return obj


def contact_sheet(paths, out, across):
    tiles = []
    for path in paths:
        image = bpy.data.images.load(path)
        w, h = image.size
        px = np.empty(w * h * 4, dtype=np.float32)
        image.pixels.foreach_get(px)
        tiles.append(px.reshape(h, w, 4))
    h, w = tiles[0].shape[:2]
    down = math.ceil(len(tiles) / across)
    sheet = np.zeros((h * down, w * across, 4), dtype=np.float32)
    sheet[..., 3] = 1
    for i, tile in enumerate(tiles):
        r, c = i // across, i % across
        y = (down - 1 - r) * h                      # picture rows run bottom up
        sheet[y:y + h, c * w:(c + 1) * w] = tile
    image = bpy.data.images.new("Sheet", w * across, h * down, alpha=True)
    image.pixels.foreach_set(sheet.ravel())
    image.filepath_raw = out
    image.file_format = "PNG"
    image.save()


def set_keys(head, **values):
    for key in head.data.shape_keys.key_blocks:
        key.value = values.get(key.name, 0.0)


def look_towards(yaw, pitch):
    """Turns both eye bones: yaw degrees to the person's left, pitch degrees up."""
    rig = next(o for o in bpy.context.scene.objects if o.type == "ARMATURE")
    turn = Matrix.Rotation(math.radians(yaw), 3, "Z") @ Matrix.Rotation(math.radians(-pitch), 3, "X")
    for name in ("eyeL", "eyeR"):
        bone = rig.pose.bones[name]
        rest = bone.bone.matrix_local.to_3x3()
        bone.rotation_mode = "QUATERNION"
        bone.rotation_quaternion = (rest.inverted() @ turn @ rest).to_quaternion()
    bpy.context.view_layer.update()


def review(head, lip_z, out_dir, quick=False):
    """The pictures for approval: the face from three sides, expressions and every mouth shape."""
    os.makedirs(out_dir, exist_ok=True)
    setup_render(32 if quick else 128)
    mid = (0.0, -0.022, 0.0)
    path = lambda n: os.path.join(out_dir, n + ".png")
    render(path("front"), mid, 0.82, 0, res=700 if quick else 1200)
    render(path("three_quarter"), mid, 0.82, 35, res=700 if quick else 1200)
    if quick:
        set_keys(head, AI=1.0)
        render(path("mouth_AI"), (0, -0.052, lip_z), 0.30, 0, res=500)
        set_keys(head)
        return
    render(path("profile"), mid, 0.82, 90, res=1200)
    faces = []
    for tag, values in (("neutral", {}), ("blink", {"Blink_L": 1, "Blink_R": 1}), ("brows_up", {"Brow_Up": 1}), ("brows_down", {"Brow_Down": 1})):
        set_keys(head, **values)
        text = label(tag, (-0.050, -0.040, 0.095))
        render(path("eyes_" + tag), (0.0, 0.012, 0.075), 0.37, 0, res=600)
        bpy.data.objects.remove(text)
        faces.append(path("eyes_" + tag))
    contact_sheet(faces, path("sheet_eyes"), 2)
    gazes = []
    for tag, yaw, pitch in (("looks_left", 24, 0), ("looks_right", -24, 0), ("looks_up", 0, 14), ("looks_down", 0, -18)):
        look_towards(yaw, pitch)
        text = label(tag, (-0.050, -0.040, 0.095))
        render(path("gaze_" + tag), (0.0, 0.012, 0.075), 0.37, 0, res=600)
        bpy.data.objects.remove(text)
        gazes.append(path("gaze_" + tag))
    look_towards(0, 0)
    contact_sheet(gazes, path("sheet_gaze"), 2)
    for turn, suffix in ((0, ""), (40, "_side")):
        shots = []
        for tag in ["Rest", *VISEMES]:
            set_keys(head, **({} if tag == "Rest" else {tag: 1.0}))
            text = label(tag, (-0.040, -0.088, 0.100)) if turn == 0 else None
            render(path(f"mouth_{tag}{suffix}"), (0, -0.054, lip_z - 0.004), 0.30, turn, res=500)
            if text:
                bpy.data.objects.remove(text)
            shots.append(path(f"mouth_{tag}{suffix}"))
        contact_sheet(shots, path("sheet_mouth" + suffix), 3)
    set_keys(head)
