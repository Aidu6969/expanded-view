"""How a rear-loader garbage truck's compactor works: visuals + sound plan.
Every cue is tied to a narration word via F(line, word).

Scenes
  HOOK   (hook)    Early-morning residential street, generic rear-loader truck in SIDE PROFILE, tailgate ghosted so
                   the packer is visible. A bag is tossed into the hopper, the blade sweeps, the panel slides up:
                   HOPPER EMPTY. "Where did it go?" -> "?" over the (still opaque) body.
  WHAT   (what)    World fades to the blueprint; the body goes x-ray (the pile appears) and the camera dives into a
                   side section of the tailgate.
  HOPPER (hopper)  A bag batch + a cardboard box drop in; HOPPER label; slide panel + sweep blade, hinge glows.
  CYCLE..PACK      The real sweep-and-slide cycle as spoken, with step chips: UP & BACK, SLIDE DOWN, SWEEP (bags
                   scooped along the hopper arc, the box crumples on "breaks"), SLIDE UP (bags shoved into the body,
                   the pile squashes against the old trash).
  REHOOK (rehook)  Camera pulls out to the whole body: dashed "closed box", loose bags from a few streets pour in
                   and overflow in red -> "?".
  WALL   (wall)    The ejector (yellow) + its telescopic cylinder, SLIDES arrow.
  KEY    (key)     Sped-up cycles; a pack-pressure bar climbs to RELIEF on every stroke and only then the ejector
                   steps toward the cab; CRUSHED stamp; LOOSE vs PACKED volume bars (half or less).
  DUMP   (dump)    Landfill: the tailgate swings up on its hinge, the ejector pushes the whole load out; chunks fall
                   and heap on the ground.
  OUTRO  (outro)   1938 pill + 2x LOAD, then the end card.
Kinematics: carrier (slide) panel pivot P(s) runs on a straight inclined rail P0 -> P1; the sweep blade (length LB)
pivots at P; the hopper floor is an arc of radius RH > LB about P1, so the blade tip clears the floor by RH - LB in the
sweep. Bags are scooped: their polar angle about P1 is max(rest angle, blade angle + clearance), then they ride the
blade face up the rail. Pile: columns of squashed bags between the ejector and the body opening; the ejector moves
only during key strokes once the pressure bar reaches RELIEF (constant packed density after that).
Audio synthesized here (diesel idle, hydraulic pump whine following the panel speed, bag thumps, crunch, ejector
thunks, load slide).
"""
import math
import os

import numpy as np
import skia

from ev import brand, current
from ev.current import tl
from ev.gfx import *

F, L = tl.find, tl.line
T_TOTAL = tl.total
T_END, T_TOPIC = current.t_end, current.t_topic
TAU = 2 * math.pi

# ================================================================== cue times
T_SWALLOW = F("hook", "swallows")
T_TRASH_H = F("hook", "trash")
T_SECONDS = F("hook", "seconds")
T_LATER = F("hook", "later")
T_EMPTY = F("hook", "empty")
T_WHERE = F("hook", "where")
T_WHAT = L("what")["start"]
T_WORKS = F("what", "works")
T_HOP_L = L("hopper")["start"]
T_LANDS = F("hopper", "lands")
T_HOPPER = F("hopper", "hopper")
T_TROUGH = F("hopper", "trough")
T_ABOVE = F("hopper", "above")
T_PANELS = F("hopper", "panels")
T_HINGED = F("hopper", "hinged")
T_CY_L = L("cycle")["start"]
T_SWINGS = F("cycle", "swings")
T_TRASH_C = F("cycle", "trash")
T_SLIDES_C = F("cycle", "slides")
T_BEHIND = F("cycle", "behind")
T_SW_L = L("sweep")["start"]
T_SWEEPS = F("sweep", "sweeps")
T_HOPPER_S = F("sweep", "hopper")
T_POINTED = F("sweep", "pointed")
T_BREAKS = F("sweep", "breaks")
T_PK_L = L("pack")["start"]
T_SLIDES_P = F("pack", "slides")
T_BODY = F("pack", "body")
T_AGAINST = F("pack", "against")
T_RE = L("rehook")["start"]
T_CLOSED = F("rehook", "closed")
T_FILL = F("rehook", "fill")
T_STREETS = F("rehook", "streets")
T_WA_L = L("wall")["start"]
T_FAR = F("wall", "far")
T_SLIDING = F("wall", "sliding")
T_EJECTOR = F("wall", "ejector")
T_KEY = L("key")["start"]
T_BACKS = F("key", "backs")
T_PRESSURE = F("key", "pressure")
T_HIGH = F("key", "high")
T_CRUSHED = F("key", "crushed")
T_PUSHES_K = F("key", "pushes")
T_HALF = F("key", "half")
T_DU_L = L("dump")["start"]
T_LANDFILL = F("dump", "landfill")
T_TAILGATE = F("dump", "tailgate")
T_LIFTS = F("dump", "lifts")
T_WALL_D = F("dump", "wall")
T_LOAD = F("dump", "load")
T_OUT = L("outro")["start"]
T_FIRST = F("outro", "first")
T_NINETEEN = F("outro", "nineteen")
T_DOUBLED = F("outro", "doubled")


def appear(t, t0, d=0.4):
    return eout(lin(t, t0 - 0.15, t0 + d))


# ================================================================== geometry (model px; origin = body floor at the
# rear opening, x toward the rear, y down)
BODY_X0, BODY_X1, ROOF, FLOOR = -700.0, 0.0, -400.0, 0.0
P0 = np.array([60.0, -300.0])      # slide pivot, top of the rail
P1 = np.array([150.0, -40.0])      # slide pivot, bottom of the rail (centre of the hopper arc)
LB = 150.0                         # sweep blade length
RH = 165.0                         # hopper floor radius about P1
A_UP, A_HOME = -40.0, 165.0        # blade angles: raised (up and back) / home (pointing into the body)
D_UP = (P0 - P1) / np.linalg.norm(P0 - P1)
LC = 130.0                         # carrier panel length up the rail
HINGE = np.array([0.0, -432.0])    # tailgate hinge
GROUND = 200.0
WHEELS = [(-830.0, 132.0), (-235.0, 132.0), (-95.0, 132.0)]
WR = 68.0
C_BODY = hx("#c3ccd8")
C_BODY_D = hx("#7d8899")
C_STEEL = hx("#9aa6b8")
BAG_COLS = [hx("#20262c"), hx("#2c3a2a"), hx("#1b1f26"), hx("#3d4a3a"), hx("#4a3b2e"), hx("#2a2f3a"),
            hx("#c9cfd8"), hx("#5a4a30")]


def u(deg):
    r = math.radians(deg)
    return np.array([math.cos(r), math.sin(r)])


def P_of(s):
    return P0 + (P1 - P0) * s


# ================================================================== arm motion (keyframes tied to words)
KEYS = [(0.0, 1.0, A_UP)]
PACKS = []      # (t0, t1, kind, batch)
SWEEPS = []     # (t0, t1, batch)


def _k(t, s, a):
    t = max(t, KEYS[-1][0] + 0.25)
    KEYS.append((t, s, a))
    return t


# hook: sweep + pack on "seconds later ... empty"
_t = _k(T_SECONDS - 0.15, 1.0, A_UP)
_t1 = _k(max(T_LATER + 0.25, _t + 0.7), 1.0, A_HOME)
SWEEPS.append((_t, _t1, 0))
_t2 = _k(max(T_EMPTY + 0.15, _t1 + 0.6), 0.0, A_HOME)
PACKS.append((_t1, _t2, "hook", 0))
# the spoken cycle
_t = _k(T_SWINGS - 0.15, 0.0, A_HOME)
_k(T_TRASH_C + 0.2, 0.0, A_UP)
_t = _k(T_SLIDES_C - 0.1, 0.0, A_UP)
_k(T_BEHIND + 0.3, 1.0, A_UP)
_t = _k(T_SWEEPS - 0.15, 1.0, A_UP)
_t1 = _k(T_HOPPER_S + 0.35, 1.0, A_HOME)
SWEEPS.append((_t, _t1, 1))
_t = _k(T_SLIDES_P - 0.1, 1.0, A_HOME)
_t1 = _k(T_BODY + 0.25, 0.0, A_HOME)
PACKS.append((_t, _t1, "spoken", 1))
# key: sped-up cycles
KEY_CYCLES = []
_c0 = T_KEY - 0.1
_DUR = (0.42, 0.42, 0.55, 0.75)
_ncyc = 0
while _c0 + sum(_DUR) < T_DU_L - 0.15 and _ncyc < 5:
    b = 2 + _ncyc
    t_a = _k(_c0, 0.0, A_HOME)
    t_b = _k(t_a + _DUR[0], 0.0, A_UP)
    t_c = _k(t_b + _DUR[1], 1.0, A_UP)
    t_d = _k(t_c + _DUR[2], 1.0, A_HOME)
    t_e = _k(t_d + _DUR[3], 0.0, A_HOME)
    SWEEPS.append((t_c, t_d, b))
    PACKS.append((t_d, t_e, "key", b))
    KEY_CYCLES.append((t_a, t_e, b))
    _c0 = t_e + 0.08
    _ncyc += 1
KEYS.append((T_TOTAL + 2, 0.0, A_HOME))
_KT = np.array([k[0] for k in KEYS])


def arm(t):
    """Slide position s (0 top .. 1 bottom) and blade angle (deg) at time t."""
    i = int(np.searchsorted(_KT, t, side="right")) - 1
    i = max(0, min(i, len(KEYS) - 2))
    t0, s0, a0 = KEYS[i]
    t1, s1, a1 = KEYS[i + 1]
    f = ease(clamp((t - t0) / max(1e-6, t1 - t0)))
    return s0 + (s1 - s0) * f, a0 + (a1 - a0) * f


def pack_frac(t, kind=None):
    for t0, t1, kd, b in PACKS:
        if t0 <= t <= t1 and (kind is None or kd == kind):
            return (t - t0) / (t1 - t0), kd, b
    return None


# ================================================================== trash batches
_rng = np.random.default_rng(12)


def _batch(n, seed, box=False):
    r = np.random.default_rng(seed)
    bags = []
    angs = np.linspace(60, 140, n) + r.uniform(-6, 6, n)
    for i in range(n):
        size = r.uniform(26, 34)
        rr = RH - size - 4 - (r.uniform(0, 30) if i % 2 else 0)
        bags.append({"r": rr, "a": float(angs[i]), "size": size, "c": BAG_COLS[int(r.integers(0, 6))],
                     "rot": r.uniform(0, 360), "box": False})
    if box:
        bags.append({"r": RH - 40, "a": 112.0, "size": 36, "c": hx("#9b7650"), "rot": 8, "box": True})
    return bags


BATCHES = {0: {"bags": [{"r": RH - 36, "a": 95.0, "size": 32, "c": BAG_COLS[1], "rot": 30, "box": False}],
               "drop": T_SWALLOW - 0.55, "toss": True}}
BATCHES[1] = {"bags": _batch(3, 5, box=True), "drop": T_LANDS - 0.35, "toss": False}
for _, _, b in KEY_CYCLES:
    t_a = next(c[0] for c in KEY_CYCLES if c[2] == b)
    BATCHES[b] = {"bags": _batch(3, 20 + b), "drop": t_a + 0.15, "toss": False}
for b, bt in BATCHES.items():
    bt["sweep"] = next(((s0, s1) for s0, s1, bb in SWEEPS if bb == b), None)
    bt["pack"] = next(((p0, p1) for p0, p1, _, bb in PACKS if bb == b), None)


def _clear(bag):
    return math.degrees(math.asin(min(0.95, (bag["size"] + 9) / max(bag["r"], 1))))


def bag_state(b, bag, t):
    """(model pos, alpha, crumple 0..1) of one bag or None."""
    bt = BATCHES[b]
    rest = P1 + bag["r"] * u(bag["a"])
    t_land = bt["drop"] + (0.75 if bt["toss"] else 0.42)
    if t < bt["drop"]:
        return None
    crum = clamp((t - T_BREAKS + 0.05) / 0.3) if (bag["box"]) else 0.0
    if t < t_land:
        f = (t - bt["drop"]) / (t_land - bt["drop"])
        if bt["toss"]:
            p0 = np.array([600.0, 120.0])
            pos = p0 + (rest - p0) * f + np.array([0.0, -320.0 * 4 * f * (1 - f)])
        else:
            p0 = rest + np.array([40.0, -330.0])
            pos = p0 + (rest - p0) * (f * f)
        return pos, 1.0, crum
    _, ang = arm(t)
    sw, pk = bt["sweep"], bt["pack"]
    cl = _clear(bag)
    if sw is None or t < sw[0]:
        return rest, 1.0, crum
    s, _ = arm(t)
    a_end = A_HOME + cl
    a_now = min(max(bag["a"], ang + cl), a_end)
    if pk is None or t < pk[0]:
        return P1 + bag["r"] * u(a_now), 1.0, crum
    if t < pk[1]:
        f = (t - pk[0]) / (pk[1] - pk[0])
        pos = P_of(s) + bag["r"] * u(a_end)
        # squeezed against the old trash at the opening
        pos[0] = min(pos[0], 30.0 - 60 * f)
        return pos, 1.0 - clamp((f - 0.75) / 0.25), crum
    return None


# ================================================================== pile + ejector
COL0 = 6
X_E0 = -230.0
ADD = {"hook": 1, "spoken": 2, "key": 3}


def cols_at(t):
    """Number of trash columns in the body (float; fractional part = the newest column fading in)."""
    n = float(COL0)
    for t0, t1, kd, b in PACKS:
        if t >= t1 - 0.2:
            n += ADD[kd] * clamp((t - (t1 - 0.2)) / 0.25)
    return n


RHO = (COL0 + ADD["hook"] + ADD["spoken"]) / (-X_E0)     # packed density reached before the key strokes


def ejector_x(t):
    x = X_E0
    for t0, t1, kd, b in PACKS:
        if kd != "key" or t < t0:
            continue
        f = clamp(((t - t0) / (t1 - t0) - 0.45) / 0.55)
        x -= ADD["key"] / RHO * ease(f)
    return x


X_E_FULL = ejector_x(T_DU_L)


def push_dump(t):
    """How far the ejector has pushed rearward during the dump."""
    return (-12.0 - X_E_FULL) * ease(lin(t, T_WALL_D - 0.2, T_LOAD + 0.9))


def pressure(t):
    pf = pack_frac(t)
    if pf is None:
        # decay after a stroke
        best = 0.0
        for t0, t1, kd, b in PACKS:
            if t1 <= t < t1 + 0.5:
                peak = {"hook": 0.3, "spoken": 0.62, "key": 1.0}[kd]
                best = max(best, peak * (1 - (t - t1) / 0.5))
        return best
    f, kd, b = pf
    if kd == "key":
        return min(1.0, ease(clamp(f / 0.45)))
    peak = {"hook": 0.3, "spoken": 0.62}[kd]
    return peak * ease(clamp(f / 0.8))


def tailgate_ang(t):
    return -72.0 * ease(lin(t, T_TAILGATE - 0.1, T_LIFTS + 0.6))


# ================================================================== camera / modes
CAMS = {
    "truck": (741.0, 922.0, 0.68),
    "tail": (416.0, 1030.0, 1.55),
    "body": (684.0, 925.0, 0.78),
    "dump": (553.0, 900.0, 0.66),
}


def cam(t):
    keys = [(0.0, "truck"), (T_WHAT - 0.05, "truck"), (T_HOP_L - 0.1, "tail"), (T_RE - 0.35, "tail"),
            (T_RE + 0.5, "body"), (T_DU_L - 0.3, "body"), (T_LANDFILL + 0.3, "dump"), (T_TOTAL + 1, "dump")]
    for i in range(len(keys) - 1):
        ta, ca = keys[i]
        tb, cb = keys[i + 1]
        if ta <= t <= tb:
            f = ease(clamp((t - ta) / max(1e-6, tb - ta)))
            A, B = CAMS[ca], CAMS[cb]
            return tuple(A[j] + (B[j] - A[j]) * f for j in range(3))
    return CAMS["dump"]


def xray(t):
    return ease(lin(t, T_WHAT - 0.05, T_WORKS + 0.2))


def world_k(t):
    return 1 - ease(lin(t, T_WHAT, T_WORKS + 0.1))


# ================================================================== hook world (screen coords)
def draw_world(cv, t, wk, gy):
    if wk <= 0:
        return
    cv.saveLayerAlpha(None, int(255 * wk))
    p = skia.Paint()
    p.setShader(lin_grad((0, 0), (0, gy), [hx("#081226"), hx("#1d2a4d"), hx("#5a4a6e"), hx("#d98a6a")],
                         [0, 0.45, 0.82, 1]))
    cv.drawRect(skia.Rect.MakeWH(W, gy + 2), p)
    # houses (silhouettes, lit windows)
    rng = np.random.default_rng(3)
    x = -40
    while x < W + 40:
        w = rng.uniform(170, 240)
        h = rng.uniform(150, 220)
        base = gy - 40
        roof = np.array([[x, base - h], [x + w / 2, base - h - rng.uniform(60, 95)], [x + w, base - h]])
        cv.drawRect(skia.Rect.MakeLTRB(x, base - h, x + w, base), paint(hx("#161b2c")))
        cv.drawPath(poly_path(roof), paint(hx("#161b2c")))
        for j in range(2):
            if rng.uniform() < 0.6:
                wx, wy = x + 30 + j * (w - 90), base - h + 40
                if wy + 46 > gy - 150 and 0 < wx < 760:
                    continue
                cv.drawRect(skia.Rect.MakeXYWH(wx, wy, 34, 40), paint(hx("#ffc46b"), a=0.85))
                cv.drawRect(skia.Rect.MakeXYWH(wx - 6, wy - 6, 46, 52), paint(hx("#ffb050"), a=0.25, blur=10))
        x += w + rng.uniform(30, 70)
    # hedges / fences between the houses
    hp_ = np.linspace(-20, W + 20, 90)
    hy = gy - 95 - 14 * np.abs(np.sin(hp_ * 0.05)) - rng.uniform(0, 10, len(hp_))
    cv.drawPath(poly_path(np.vstack([np.stack([hp_, hy], 1), [[W + 20, gy - 38], [-20, gy - 38]]])),
                paint(hx("#10141f")))
    # street lamp glow
    for lx in (140, 880):
        cv.drawLine(lx, gy - 40, lx, gy - 330, paint(hx("#0d1120"), stroke=8))
        cv.drawCircle(lx + 18, gy - 330, 10, paint(hx("#ffe0a0")))
        cv.drawCircle(lx + 18, gy - 330, 70, paint(hx("#ffc070"), a=0.25, blur=30))
    # pavement + road
    cv.drawRect(skia.Rect.MakeLTRB(0, gy - 40, W, gy), paint(hx("#2a2f3d")))
    cv.drawLine(0, gy - 2, W, gy - 2, paint(hx("#8a8fa0"), a=0.6, stroke=4))
    rp = skia.Paint()
    rp.setShader(lin_grad((0, gy), (0, H), [hx("#1c202b"), hx("#0b0d12")]))
    cv.drawRect(skia.Rect.MakeLTRB(0, gy, W, H), rp)
    for i in range(6):
        cv.drawRect(skia.Rect.MakeXYWH(40 + i * 190, gy + 230, 110, 10), paint(hx("#c9b26a"), a=0.35))
    cv.restore()


# ================================================================== truck drawing (model coords, canvas transformed)
def draw_cab_chassis(cv, t, xr):
    ea = 1 - 0.75 * xr
    # chassis rails
    cv.drawRect(skia.Rect.MakeLTRB(-950, 18, 40, 46), paint(hx("#2a303c"), a=0.9))
    # cab
    cab = np.array([[-940, -40], [-930, -300], [-880, -360], [-712, -360], [-712, 60], [-940, 60]])
    cp = skia.Paint(AntiAlias=True)
    cp.setShader(lin_grad((0, -360), (0, 60), [hx("#e7ecf3"), hx("#aeb8c6")]))
    cp.setAlphaf(ea)
    cv.drawPath(poly_path(cab), cp)
    cv.drawPath(poly_path(cab), paint(C_BODY_D, a=0.9, stroke=3))
    win_ = np.array([[-920, -170], [-910, -290], [-872, -334], [-800, -334], [-800, -170]])
    cv.drawPath(poly_path(win_), paint(hx("#1a2640"), a=0.95))
    cv.drawPath(poly_path(np.array([[-905, -260], [-880, -320], [-860, -320], [-885, -260]])),
                paint(hx("#ffd2a0"), a=0.25))
    cv.drawRect(skia.Rect.MakeLTRB(-790, -330, -722, -170), paint(hx("#1a2640"), a=0.95))
    cv.drawLine(-800, -150, -800, 50, paint(C_BODY_D, a=ea, stroke=3))
    # amber beacon + headlight
    bk = 0.5 + 0.5 * math.sin(t * 9)
    cv.drawRoundRect(skia.Rect.MakeLTRB(-820, -385, -780, -360), 6, 6, paint(AMBER, a=0.6 + 0.4 * bk))
    cv.drawCircle(-800, -375, 40, paint(AMBER, a=0.35 * bk, blur=18))
    cv.drawRect(skia.Rect.MakeLTRB(-948, -10, -930, 30), paint(hx("#fff2c8")))
    cv.drawCircle(-960, 10, 50, paint(hx("#fff2c8"), a=0.35, blur=20))
    cv.drawRect(skia.Rect.MakeLTRB(-955, 40, -900, 64), paint(hx("#3a4150")))
    # wheels
    for wx, wy in WHEELS:
        cv.drawCircle(wx, wy, WR, paint(hx("#111318")))
        cv.drawCircle(wx, wy, WR * 0.55, paint(hx("#6b7484")))
        cv.drawCircle(wx, wy, WR * 0.22, paint(hx("#2a2f38")))
        for i in range(8):
            q = np.array([wx, wy]) + WR * 0.4 * u(i * 45 + 10)
            cv.drawCircle(*q, 4, paint(hx("#2a2f38")))
    for x0, x1 in ((-905, -755), (-310, -20)):
        cv.drawPath(poly_path(np.array([[x0, 60], [x0 + 20, 40], [x1 - 20, 40], [x1, 60]]), close=False),
                    paint(hx("#2a303c"), stroke=10))


def draw_body_back(cv, t, xr):
    """Interior of the body (seen in x-ray)."""
    if xr <= 0:
        return
    cv.drawRect(skia.Rect.MakeLTRB(BODY_X0, ROOF, BODY_X1, FLOOR), paint(hx("#080c14"), a=0.75 * xr))
    for i in range(1, 7):
        x = BODY_X0 + i * 100
        cv.drawLine(x, ROOF, x, FLOOR, paint(hx("#1a2333"), a=0.8 * xr, stroke=2))


def draw_body_shell(cv, t, xr, hl_box=0.0):
    ea = 1 - 0.9 * xr
    outer = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(BODY_X0 - 12, ROOF - 40, 4, FLOOR + 14), 26, 26)
    if ea > 0.02:
        bp = skia.Paint(AntiAlias=True)
        bp.setShader(lin_grad((0, ROOF - 40), (0, FLOOR + 14), [hx("#e1e7ef"), C_BODY, hx("#9aa5b5")],
                              [0, 0.5, 1]))
        bp.setAlphaf(ea)
        cv.drawRRect(outer, bp)
        for i in range(1, 7):
            x = BODY_X0 + i * 100
            cv.drawLine(x, ROOF - 30, x, FLOOR + 4, paint(C_BODY_D, a=0.5 * ea, stroke=3))
        cv.drawRect(skia.Rect.MakeLTRB(BODY_X0 + 40, -230, BODY_X0 + 640, -190), paint(hx("#2f8f5f"), a=0.8 * ea))
    cv.drawRRect(outer, paint(mix(STEEL, YEL, hl_box), a=0.7 + 0.3 * xr, stroke=3 + 2 * hl_box))
    # inner walls (x-ray): roof, floor, front wall
    if xr > 0:
        a = xr
        for (x0, y0, x1, y1) in ((BODY_X0, ROOF, BODY_X1, ROOF), (BODY_X0, FLOOR, BODY_X1, FLOOR),
                                 (BODY_X0, ROOF, BODY_X0, FLOOR)):
            cv.drawLine(x0, y0, x1, y1, paint(mix(C_STEEL, YEL, hl_box), a=a, stroke=6))


def pile_draw(cv, t, xe, push=0.0, alpha=1.0):
    """Columns of squashed bags between the ejector face and the opening; during the dump the block moves rearward
    by `push` and anything past the opening falls to the ground."""
    n = cols_at(t)
    ni = int(math.ceil(n - 1e-6))
    x0 = xe + 9
    Lp = BODY_X1 - x0
    w = Lp / max(n, 1e-6)
    rows = 12
    hrow = (FLOOR - ROOF - 8) / rows
    out = []
    for i in range(ni):
        fade = clamp(n - i) if i == ni - 1 else 1.0
        r = np.random.default_rng(1000 + i)
        for j in range(rows):
            cx = x0 + (i + 0.5) * w + r.uniform(-0.18, 0.18) * w + push
            cy = ROOF + 4 + (j + 0.5) * hrow + r.uniform(-5, 5)
            c = BAG_COLS[int(r.integers(0, len(BAG_COLS)))]
            out.append((cx, cy, w, hrow, c, fade, r.uniform(-25, 25), r.uniform(), i, j))
    return out


def draw_pile_items(cv, items, t, alpha, dumping=False):
    for (cx, cy, w, hrow, c, fade, rot, rr, i, j) in items:
        a = alpha * fade
        if a <= 0:
            continue
        x, y = cx, cy
        if dumping and cx > 18:
            x, y, rot2 = _fall(t, i, j, cx, cy)
            rot = rot + rot2
        rx, ry = max(8.0, w * 0.62), hrow * 0.62
        if dumping and cx > 18:
            rx, ry = 22, 18
        cv.save()
        cv.translate(x, y)
        cv.rotate(rot * 0.3)
        cv.drawOval(skia.Rect.MakeLTRB(-rx, -ry, rx, ry), paint(c, a=0.95 * a))
        cv.drawOval(skia.Rect.MakeLTRB(-rx * 0.7, -ry * 0.75, rx * 0.2, -ry * 0.1), paint(INK, a=0.08 * a))
        cv.drawOval(skia.Rect.MakeLTRB(-rx, -ry, rx, ry), paint(hx("#000000"), a=0.5 * a, stroke=2))
        cv.restore()


# dump fall: per item, the time it crossed the opening (from the push curve), then a ballistic drop to a heap
_DT = np.linspace(T_DU_L - 0.5, T_TOTAL + 1, 900)


def _fall(t, i, j, cx, cy):
    r = np.random.default_rng(5000 + i * 31 + j)
    x_start = cx - push_dump(t)          # where the item was before the push
    pushes = np.array([push_dump(x) for x in _DT])
    need = 18 - x_start
    idx = int(np.searchsorted(pushes, need))
    tc = _DT[min(idx, len(_DT) - 1)]
    dt = max(0.0, t - tc)
    vx = r.uniform(60, 220)
    land_x = 30 + vx * 0.9 + r.uniform(0, 120)
    heap = 150 * math.exp(-((land_x - 170) / 140) ** 2) * clamp((tc - T_WALL_D) / 2.0 + 0.3)
    land_y = GROUND - 18 - r.uniform(0, 1) * heap
    tf = math.sqrt(max(1.0, land_y - cy) / 1400.0)
    f = clamp(dt / tf)
    x = 18 + (land_x - 18) * f
    y = cy + (land_y - cy) * f * f
    return x, y, 200 * f * (r.uniform() - 0.5)


def draw_ejector(cv, t, xe, hl=0.0, xr=1.0):
    if xr <= 0:
        return
    a = xr
    # telescopic cylinder from the front wall to the panel
    xa, xb = BODY_X0 + 6, xe - 8
    Lc = xb - xa
    yc = -205
    widths = (34, 26, 18)
    for k in range(3):
        s0 = xa + Lc * k / 3.0
        s1 = xb if k == 2 else xa + Lc * (k + 1) / 3.0 + 10
        cv.drawRect(skia.Rect.MakeLTRB(s0, yc - widths[k] / 2, s1, yc + widths[k] / 2),
                    paint(mix(hx("#7a8598"), YEL, hl * 0.7), a=a))
        cv.drawRect(skia.Rect.MakeLTRB(s0, yc - widths[k] / 2, s1, yc + widths[k] / 2),
                    paint(hx("#2a3140"), a=a, stroke=2))
    # panel
    if hl > 0:
        cv.drawRect(skia.Rect.MakeLTRB(xe - 14, ROOF + 2, xe + 14, FLOOR - 2), paint(YEL, a=0.5 * hl * a, blur=12))
    ep = skia.Paint(AntiAlias=True)
    ep.setShader(lin_grad((xe - 10, 0), (xe + 10, 0), [hx("#8b96aa"), hx("#e1e6ee"), hx("#7c879a")]))
    ep.setAlphaf(a)
    cv.drawRect(skia.Rect.MakeLTRB(xe - 10, ROOF + 3, xe + 10, FLOOR - 3), ep)
    cv.drawRect(skia.Rect.MakeLTRB(xe - 10, ROOF + 3, xe + 10, FLOOR - 3), paint(mix(hx("#3a4252"), YEL, hl),
                                                                               a=a, stroke=3))
    for yy in (ROOF + 8, FLOOR - 8):
        cv.drawCircle(xe, yy, 8, paint(hx("#cfd6e2"), a=a))


def draw_bag(cv, pos, bag, a, crum=0.0):
    if a <= 0:
        return
    x, y = pos
    sz = bag["size"]
    cv.save()
    cv.translate(x, y)
    cv.rotate(bag["rot"] * 0.2)
    if bag["box"]:
        k = 1 - 0.45 * crum
        pts = np.array([[-sz, -sz * 0.8 * k], [sz, -sz * 0.8 * k], [sz, sz * 0.8], [-sz, sz * 0.8]])
        if crum > 0:
            pts = np.array([[-sz * 0.9, -sz * 0.35], [-sz * 0.2, -sz * 0.55], [sz * 0.3, -sz * 0.2],
                            [sz * 0.95, -sz * 0.45], [sz * 0.8, sz * 0.8], [-sz * 0.85, sz * 0.8]]) * (1 - 0.15 * crum)
            pts = pts * crum + np.array([[-sz, -sz * 0.8], [-sz * 0.3, -sz * 0.8], [sz * 0.3, -sz * 0.8],
                                         [sz, -sz * 0.8], [sz, sz * 0.8], [-sz, sz * 0.8]]) * (1 - crum)
        cv.drawPath(poly_path(pts), paint(bag["c"], a=a))
        cv.drawPath(poly_path(pts), paint(hx("#3a2a18"), a=a, stroke=3))
        cv.drawLine(-sz * 0.2, -sz * 0.6, -sz * 0.2, sz * 0.8, paint(hx("#c9a475"), a=0.6 * a, stroke=6))
    else:
        cv.drawOval(skia.Rect.MakeLTRB(-sz, -sz * 0.86, sz, sz * 0.86), paint(bag["c"], a=a))
        cv.drawOval(skia.Rect.MakeLTRB(-sz * 0.7, -sz * 0.7, sz * 0.1, -sz * 0.1), paint(INK, a=0.12 * a))
        cv.drawOval(skia.Rect.MakeLTRB(-sz, -sz * 0.86, sz, sz * 0.86), paint(hx("#000000"), a=0.55 * a, stroke=2))
        # tie
        cv.drawPath(poly_path(np.array([[-6, -sz * 0.8], [0, -sz * 1.25], [6, -sz * 0.8]])), paint(bag["c"], a=a))
        cv.drawLine(-8, -sz * 0.95, 8, -sz * 0.95, paint(YEL, a=0.6 * a, stroke=3))
    cv.restore()


def tail_shell_pts():
    """Tailgate outer outline (closed polygon, model coords before the lift rotation)."""
    arc = [P1 + (RH + 14) * u(a) for a in np.linspace(5, 172, 40)]
    pts = [HINGE, np.array([235.0, -418.0]), np.array([305.0, -330.0]), np.array([338.0, -150.0]),
           np.array([338.0, -30.0])] + arc[::-1][:0]
    pts = [HINGE, np.array([235.0, -418.0]), np.array([305.0, -330.0]), np.array([338.0, -150.0]),
           P1 + (RH + 14) * u(2)] + arc + [np.array([-6.0, 12.0])]
    return np.array(pts)


def draw_tailgate(cv, t, xtail, hl, s, ang):
    """Everything in the tailgate, model coords (lift rotation applied by the caller)."""
    sw_ = 1.0
    shell = tail_shell_pts()
    # interior back (dark)
    cv.drawPath(poly_path(shell), paint(hx("#070b12"), a=0.85))
    # hopper floor arc (thick steel)
    floor = np.array([P1 + RH * u(a) for a in np.linspace(2, 168, 50)])
    fh = hl.get("hopper", 0)
    if fh > 0:
        cv.drawPath(poly_path(floor, close=False), paint(CYAN, a=0.6 * fh, stroke=22, blur=8))
    cv.drawPath(poly_path(floor, close=False), paint(mix(C_STEEL, CYAN, fh), stroke=9, cap=skia.Paint.kRound_Cap))
    # rails
    ra, rb = P0 + D_UP * 30, P1 - D_UP * 25
    nrm = np.array([D_UP[1], -D_UP[0]])
    for off in (-14, 14):
        cv.drawLine(*(ra + nrm * off), *(rb + nrm * off), paint(hx("#4b5566"), stroke=5))
    # bags
    for b, bt in BATCHES.items():
        for bag in bt["bags"]:
            st = bag_state(b, bag, t)
            if st is not None:
                draw_bag(cv, st[0], bag, st[1], st[2])
    # carrier (slide) panel
    P = P_of(s)
    top = P + D_UP * LC
    ck = hl.get("carrier", 0)
    if ck > 0:
        cv.drawLine(*P, *top, paint(YEL, a=0.55 * ck, stroke=40, blur=10))
    cpaint = paint(mix(hx("#8b96aa"), YEL, ck), stroke=24, cap=skia.Paint.kRound_Cap)
    cv.drawLine(*P, *top, cpaint)
    cv.drawLine(*P, *top, paint(hx("#3a4252"), stroke=2))
    # sweep blade: plate with a pointed edge
    d = u(ang)
    n_ = np.array([-d[1], d[0]])
    tip = P + d * LB
    bk = hl.get("blade", 0)
    pk = hl.get("point", 0)
    body = np.array([P + n_ * 14, tip - d * 26 + n_ * 12, tip, tip - d * 26 - n_ * 10, P - n_ * 14])
    if bk > 0:
        cv.drawPath(poly_path(body), paint(CYAN, a=0.55 * bk, blur=10))
    bp = paint(mix(hx("#a7b1c2"), CYAN, bk))
    cv.drawPath(poly_path(body), bp)
    cv.drawPath(poly_path(body), paint(hx("#3a4252"), stroke=2.5))
    if pk > 0:
        cv.drawCircle(*tip, 22, paint(RED, a=0.7 * pk, blur=10))
        cv.drawCircle(*tip, 9, paint(RED, a=pk))
    # sweep cylinder: carrier -> blade horn
    Q = P + D_UP * 105 + np.array([D_UP[1], -D_UP[0]]) * 18
    horn = P + 42 * u(ang - 95)
    cv.drawLine(*P, *horn, paint(hx("#8b96aa"), stroke=14, cap=skia.Paint.kRound_Cap))
    v = horn - Q
    Lv = max(np.linalg.norm(v), 1e-6)
    e = Q + v / Lv * min(70, Lv)
    cv.drawLine(*Q, *e, paint(AMBER, a=0.9, stroke=16, cap=skia.Paint.kRound_Cap))
    cv.drawLine(*e, *horn, paint(hx("#dfe5ee"), stroke=7, cap=skia.Paint.kRound_Cap))
    # hinge pin
    hk = hl.get("hinge", 0)
    cv.drawCircle(*P, 13, paint(mix(hx("#d8dde6"), YEL, hk)))
    if hk > 0:
        cv.drawCircle(*P, 26, paint(YEL, a=0.7 * hk, blur=9))
    # shell (exterior side wall, ghosted by xtail)
    ea = 1 - xtail
    if ea > 0.01:
        sp = skia.Paint(AntiAlias=True)
        sp.setShader(lin_grad((0, -430), (0, 180), [hx("#e1e7ef"), C_BODY, hx("#9aa5b5")]))
        sp.setAlphaf(ea)
        cv.drawPath(poly_path(shell), sp)
    cv.drawPath(poly_path(shell), paint(mix(STEEL, YEL, hl.get("box", 0)), a=0.9, stroke=3.5))
    cv.drawCircle(*HINGE, 10, paint(hx("#cfd6e2")))
    # rear light
    cv.drawRect(skia.Rect.MakeLTRB(330, -300, 344, -250), paint(RED, a=0.8))


# ================================================================== highlights
def highlights(t):
    return {
        "hopper": win(t, T_HOPPER - 0.15, T_ABOVE, 0.2, 0.3),
        "carrier": win(t, T_PANELS - 0.15, T_CY_L, 0.2, 0.3) + win(t, T_SLIDES_C - 0.1, T_BEHIND + 0.3, 0.2, 0.3)
        + win(t, T_SLIDES_P - 0.1, T_BODY + 0.3, 0.2, 0.3),
        "blade": win(t, T_PANELS - 0.15, T_CY_L, 0.2, 0.3) + win(t, T_SWINGS - 0.1, T_TRASH_C + 0.3, 0.2, 0.3)
        + win(t, T_SWEEPS - 0.1, T_HOPPER_S + 0.4, 0.2, 0.3),
        "hinge": win(t, T_HINGED - 0.15, T_CY_L + 0.2, 0.2, 0.3),
        "point": win(t, T_POINTED - 0.1, T_PK_L, 0.2, 0.3),
    }


# ================================================================== overlays (screen coords)
def M_of(c):
    ox, oy, s = c
    return lambda p: (ox + s * p[0], oy + s * p[1])


def step_chips(cv, t):
    k = win(t, T_SWINGS - 0.3, T_RE - 0.2, 0.25, 0.3)
    if k <= 0:
        return
    items = [("1 UP & BACK", T_SWINGS, T_SLIDES_C), ("2 SLIDE DOWN", T_SLIDES_C, T_SWEEPS),
             ("3 SWEEP", T_SWEEPS, T_SLIDES_P), ("4 SLIDE UP", T_SLIDES_P, T_RE)]
    f = font("inter_xb", 25)
    ws = [text_w(s_, f, 1.5) + 36 for s_, _, _ in items]
    x = (W - (sum(ws) + 10 * 3)) / 2
    for (name, t0, t1), w in zip(items, ws):
        on = appear(t, t0, 0.25)
        cur = win(t, t0 - 0.1, t1 - 0.1, 0.1, 0.2)
        c = YEL
        rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, 1335 - 27, w, 54), 27, 27)
        cv.drawRRect(rr, paint(mix(hx("#0b111c"), shade(c, 0.4), cur), a=0.92 * k))
        cv.drawRRect(rr, paint(mix(hx("#3a4252"), c, max(0.35 * on, cur)), a=k, stroke=2.4))
        draw_text(cv, name, x + w / 2, 1344, f, mix(MUTED, INK, max(on * 0.6, cur)), a=k, align="center",
                  tracking=1.5)
        x += w + 10


def labels(cv, t, c):
    M = M_of(c)
    s_, ang = arm(t)
    P = P_of(s_)
    brand.label(cv, t, "HOPPER", M(P1 + RH * u(80)), (560, 1300), CYAN, T_HOPPER - 0.1, T_ABOVE + 0.1)
    brand.label(cv, t, "SLIDE PANEL", M(P + D_UP * LC * 0.7), (110, 1240), YEL, T_PANELS - 0.1, T_CY_L - 0.1)
    brand.label(cv, t, "SWEEP BLADE", M(P + u(ang) * LB * 0.6), (110, 1320), CYAN, T_PANELS + 0.05, T_CY_L - 0.1)
    brand.label(cv, t, "HINGE", M(P), (600, 1240), YEL, T_HINGED - 0.1, T_CY_L - 0.1)
    brand.label(cv, t, "POINTED EDGE", M(P + u(ang) * LB), (110, 1245), RED, T_POINTED - 0.1, T_PK_L - 0.05)
    brand.label(cv, t, "OLD TRASH", M((-120, -150)), (110, 1245), MUTED, T_AGAINST - 0.1, T_RE - 0.3)
    # bulky box: "BREAKS UP"
    if t >= T_BREAKS - 0.1:
        bag = BATCHES[1]["bags"][-1]
        st = bag_state(1, bag, t)
        if st is not None:
            brand.label(cv, t, "BROKEN UP", M(st[0]), (600, 1245), RED, T_BREAKS - 0.05, T_PK_L + 0.2)


def hook_overlay(cv, t, c):
    M = M_of(c)
    k = win(t, T_EMPTY - 0.1, T_WHAT, 0.2, 0.3)
    if k > 0:
        x, y = M((180, 150))
        pill(cv, x, y + 70, "HOPPER EMPTY", font("inter_xb", 30), INK, border=GREEN, a=k, align="center",
             tracking=2, dot=GREEN)
    kq = win(t, T_WHERE - 0.1, T_WHAT + 0.35, 0.15, 0.3)
    if kq > 0:
        x, y = M((-350, -200))
        sc = 1 + 0.3 * (1 - eback(lin(t, T_WHERE - 0.1, T_WHERE + 0.3)))
        cv.save()
        cv.translate(x, y)
        cv.scale(sc, sc)
        draw_text(cv, "?", 0, 55, font("pop_b", 170), YEL, a=kq, align="center", glow=14, glow_c=YEL)
        cv.restore()


def rehook_overlay(cv, t, c):
    M = M_of(c)
    k = win(t, T_CLOSED - 0.15, T_WA_L + 0.1, 0.25, 0.3) * (1 - current.ending_k(t))
    if k <= 0:
        return
    x0, y0 = M((BODY_X0, ROOF))
    x1, y1 = M((BODY_X1, FLOOR))
    p = paint(YEL, a=0.9 * k, stroke=5)
    p.setPathEffect(skia.DashPathEffect.Make([18, 12], t * 40))
    cv.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), p)
    pill(cv, (x0 + x1) / 2, y0 - 40, "CLOSED BOX", font("inter_xb", 28), INK, border=YEL, a=k * appear(t, T_CLOSED),
         align="center", tracking=2)
    # loose bags from a few streets pour in and overflow
    kf = lin(t, T_FILL - 0.1, T_STREETS + 0.5)
    if kf > 0:
        sc = c[2]
        n = 56
        rng = np.random.default_rng(77)
        for i in range(n):
            ti = i / n
            if kf < ti:
                break
            col_, row_ = i % 9, i // 9
            bx = BODY_X0 + 40 + col_ * 72 + rng.uniform(-10, 10)
            by = FLOOR - 34 - row_ * 64 + rng.uniform(-6, 6)
            f = clamp((kf - ti) / 0.08)
            yy = by - (1 - f) ** 2 * 200
            X, Y = M((bx, yy))
            over = by < ROOF + 20
            cc = RED if over else hx("#5d6b80")
            cv.drawOval(skia.Rect.MakeLTRB(X - 30 * sc, Y - 26 * sc, X + 30 * sc, Y + 26 * sc),
                        paint(cc, a=0.75 * k * f))
            cv.drawOval(skia.Rect.MakeLTRB(X - 30 * sc, Y - 26 * sc, X + 30 * sc, Y + 26 * sc),
                        paint(hx("#000000"), a=0.5 * k * f, stroke=2))
        ko = appear(t, T_STREETS)
        if ko > 0:
            pill(cv, 540, 1200, "LOOSE TRASH WON'T FIT", font("inter_xb", 30), INK, border=RED, a=k * ko,
                 align="center", tracking=2, dot=RED)
    kq = win(t, T_STREETS + 0.2, T_WA_L + 0.1, 0.15, 0.3)
    if kq > 0:
        x, y = M((-350, -250))
        draw_text(cv, "?", x, y + 55, font("pop_b", 170), YEL, a=kq, align="center", glow=14, glow_c=YEL)


def wall_overlay(cv, t, c, xe):
    M = M_of(c)
    brand.label(cv, t, "EJECTOR", M((xe, -330)), (110, 1215), YEL, T_EJECTOR - 0.1, T_KEY + 0.05)
    brand.label(cv, t, "TELESCOPIC CYLINDER", M(((BODY_X0 + xe) / 2, -205)), (420, 1215), AMBER, T_EJECTOR + 0.2,
                T_KEY + 0.05)
    k = win(t, T_SLIDING - 0.1, T_KEY + 0.05, 0.2, 0.3)
    if k > 0:
        y = M((0, FLOOR + 40))[1]
        xa, xb = M((BODY_X0 + 40, 0))[0], M((xe - 20, 0))[0]
        cv.drawLine(xa, y, xb, y, paint(YEL, a=k, stroke=5))
        for xx, sg in ((xa, 1), (xb, -1)):
            cv.drawPath(poly_path(np.array([[xx, y], [xx + sg * 22, y - 13], [xx + sg * 22, y + 13]])),
                        paint(YEL, a=k))
        draw_text(cv, "SLIDES", (xa + xb) / 2, y - 14, font("inter_xb", 24), YEL, a=k, align="center", tracking=3)


def pressure_bar(cv, t, c):
    k = win(t, T_KEY + 0.2, T_DU_L, 0.3, 0.3)
    if k <= 0:
        return
    x0, x1, y = 230, 890, 1160
    p = pressure(t)
    draw_text(cv, "PACK", 70, y - 4, font("inter_xb", 24), MUTED, a=k, tracking=3)
    draw_text(cv, "PRESSURE", 70, y + 24, font("inter_xb", 24), MUTED, a=k, tracking=3)
    cv.drawRoundRect(skia.Rect.MakeLTRB(x0, y - 16, x1, y + 16), 16, 16, paint(hx("#1a2232"), a=k))
    cc = mix(AMBER, RED, clamp((p - 0.8) / 0.2))
    if p > 0.01:
        cv.drawRoundRect(skia.Rect.MakeLTRB(x0, y - 16, x0 + (x1 - x0) * p, y + 16), 16, 16, paint(cc, a=k))
    xr_ = x0 + (x1 - x0) * 0.97
    cv.drawLine(xr_, y - 28, xr_, y + 28, paint(INK, a=k, stroke=4))
    draw_text(cv, "RELIEF", xr_, y - 36, font("inter_xb", 20), INK, a=k, align="center", tracking=2)
    if p > 0.97:
        draw_text(cv, "EJECTOR BACKS UP", (x0 + x1) / 2, y + 62, font("inter_xb", 26), RED, a=k, align="center",
                  tracking=2)
    else:
        draw_text(cv, "EJECTOR HOLDS", (x0 + x1) / 2, y + 62, font("inter_xb", 26), GREEN, a=k * 0.9,
                  align="center", tracking=2)


def volume_bars(cv, t):
    k = win(t, T_HALF - 0.25, T_DU_L + 0.1, 0.25, 0.3)
    if k <= 0:
        return
    x0, x1 = 250, 890
    rows = [("LOOSE", 1.0, MUTED, T_HALF - 0.2), ("PACKED", 0.45, GREEN, T_HALF + 0.15)]
    for i, (name, frac, cc, t0) in enumerate(rows):
        y = 1255 + i * 70
        kr = appear(t, t0) * k
        draw_text(cv, name, 70, y + 11, font("inter_xb", 30), INK, a=kr, tracking=2)
        cv.drawRoundRect(skia.Rect.MakeLTRB(x0, y - 18, x0 + (x1 - x0) * frac * eout(lin(t, t0, t0 + 0.4)), y + 18),
                         18, 18, paint(cc, a=kr))
    draw_text(cv, "≤ ½", x0 + (x1 - x0) * 0.45 + 24, 1336, font("inter_blk", 40), GREEN, a=k * appear(t, T_HALF + 0.4))


def outro_overlay(cv, t):
    k = win(t, T_FIRST - 0.1, T_END + 0.2, 0.25, 0.3)
    if k <= 0:
        return
    pill(cv, 540, 1230, "1938 · FIRST TRUCK COMPACTOR", font("inter_xb", 32), INK, border=CYAN,
         a=k * appear(t, T_NINETEEN), align="center", tracking=2, dot=CYAN)
    pill(cv, 540, 1310, "2× THE LOAD", font("inter_xb", 32), INK, border=GREEN, a=k * appear(t, T_DOUBLED),
         align="center", tracking=3, dot=GREEN)


def draw_header(cv, t):
    k = win(t, T_WHAT + 0.2, T_END, 0.3, 0.3)
    sec = [(T_WHAT, "INSIDE A REAR LOADER", RED), (T_HOP_L, "THE HOPPER", CYAN), (T_CY_L, "THE PACKING CYCLE", YEL),
           (T_RE, "WHY ISN'T IT FULL?", RED), (T_WA_L, "THE EJECTOR", YEL), (T_KEY, "BACK PRESSURE", RED),
           (T_DU_L, "AT THE LANDFILL", CYAN), (T_OUT, "1938", CYAN)]
    txt, c = "", RED
    for ts, s_, cc in sec:
        if t >= ts - 0.1:
            txt, c = s_, cc
    if txt:
        brand.status_pill(cv, k, txt, c)
    na = win(t, T_HOP_L, T_RE, 0.3, 0.3)
    if na > 0:
        brand.note(cv, "SIMPLIFIED SECTION · SLOWED", na, dy=-80)
    nk = win(t, T_KEY - 0.1, T_DU_L, 0.3, 0.3)
    if nk > 0:
        brand.note(cv, "ANIMATION SPED UP", nk, dy=-80)


# ================================================================== draw
def draw(cv, t):
    ke = 1 - current.ending_k(t)
    c = cam(t)
    ox, oy, s = c
    gy = oy + GROUND * s
    wk = world_k(t)
    draw_world(cv, t, wk, gy)
    xr = xray(t)
    xtail = 0.55 + 0.45 * xr
    s_, ang = arm(t)
    xe = ejector_x(t)
    dumping = t >= T_DU_L - 0.2
    push = push_dump(t) if dumping else 0.0
    hl = highlights(t)
    cv.saveLayerAlpha(None, int(255 * clamp(ke)))
    cv.save()
    cv.translate(ox, oy)
    cv.scale(s, s)
    # ground line on the blueprint (dump)
    kg = win(t, T_DU_L - 0.2, T_END + 1, 0.4, 0.3)
    if kg > 0:
        gp = paint(MUTED, a=0.6 * kg, stroke=3)
        gp.setPathEffect(skia.DashPathEffect.Make([14, 10], 0))
        cv.drawLine(-1000, GROUND, 900, GROUND, gp)
    if wk > 0:
        cv.drawOval(skia.Rect.MakeLTRB(-980, GROUND - 14, 380, GROUND + 18), paint(hx("#000000"), a=0.5 * wk, blur=10))
    draw_cab_chassis(cv, t, xr)
    draw_body_back(cv, t, xr)
    items = pile_draw(cv, t, xe, push)
    if xr > 0:
        draw_pile_items(cv, [it for it in items if not (dumping and it[0] > 18)], t, xr)
    draw_ejector(cv, t, xe + push, hl=win(t, T_FAR - 0.1, T_PRESSURE, 0.2, 0.3), xr=xr)
    draw_body_shell(cv, t, xr, hl_box=win(t, T_CLOSED - 0.15, T_FILL, 0.2, 0.3))
    # tailgate (rotates up about its hinge in the dump)
    ta = tailgate_ang(t)
    cv.save()
    cv.translate(*HINGE)
    cv.rotate(ta)
    cv.translate(-HINGE[0], -HINGE[1])
    draw_tailgate(cv, t, xtail, hl, s_, ang)
    cv.restore()
    if dumping:
        draw_pile_items(cv, [it for it in items if it[0] > 18], t, 1.0, dumping=True)
    cv.restore()
    cv.restore()
    if t < T_WHAT + 0.5:
        hook_overlay(cv, t, c)
    if T_HOP_L - 0.5 < t < T_RE + 0.5:
        labels(cv, t, c)
    step_chips(cv, t)
    rehook_overlay(cv, t, c)
    if T_WA_L - 0.3 < t < T_KEY + 1:
        wall_overlay(cv, t, c, xe)
    pressure_bar(cv, t, c)
    brand.stamp(cv, t, "CRUSHED", T_CRUSHED - 0.05, dur=T_HALF - T_CRUSHED - 0.25, center=(540, 1300), color=RED)
    volume_bars(cv, t)
    if T_DU_L - 0.2 < t < T_OUT + 0.3:
        kk = win(t, T_WALL_D - 0.1, T_OUT + 0.2, 0.2, 0.3)
        pill(cv, 540, 1240, "SAME WALL PUSHES IT OUT", font("inter_xb", 30), INK, border=YEL, a=kk, align="center",
             tracking=2, dot=YEL)
    outro_overlay(cv, t)
    draw_header(cv, t)


# ================================================================== sound (synthesized; ElevenLabs paused)
SR = 48000
SFX_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sfx")


def _speed_track():
    """Panel speed (normalised) on a 200 Hz grid: drives the hydraulic whine."""
    ts = np.arange(0, T_TOTAL + 1, 1 / 200)
    ss = np.array([arm(x)[0] for x in ts])
    aa = np.array([arm(x)[1] for x in ts])
    v = np.abs(np.gradient(ss, ts)) * 1.0 + np.abs(np.gradient(aa, ts)) / 205.0
    xe = np.array([ejector_x(x) + (push_dump(x) if x > T_DU_L - 0.2 else 0) for x in ts])
    v = v + np.abs(np.gradient(xe, ts)) / 400.0
    tg = np.array([tailgate_ang(x) for x in ts])
    v = v + np.abs(np.gradient(tg, ts)) / 60.0
    return ts, np.clip(v / 1.6, 0, 1)


def _hydraulics(dur):
    from scipy import signal
    ts, v = _speed_track()
    N = int(dur * SR)
    tt = np.arange(N) / SR
    env = np.interp(tt, ts, v)
    env = signal.lfilter(*signal.butter(1, 12 / (SR / 2)), env)
    # loaded pump: pitch drops a little under load
    f0 = 220 * (1.0 - 0.08 * env)
    ph = np.cumsum(f0 / SR) * TAU
    rng = np.random.default_rng(4)
    tone = sum(np.sin(k * ph) / k ** 1.1 for k in range(1, 9))
    hissn = signal.lfilter(*signal.butter(2, [900 / (SR / 2), 5000 / (SR / 2)], "band"), rng.standard_normal(N))
    x = (0.7 * tone / 3 + 0.25 * hissn / (np.abs(hissn).max() + 1e-9)) * env
    return (x / (np.abs(x).max() + 1e-9) * 0.8).astype(np.float32)


def _idle(dur):
    """Diesel idle: ~6-cylinder firing at ~700 rpm (35 Hz) with a knock, plus low rumble."""
    from scipy import signal
    N = int(dur * SR)
    tt = np.arange(N) / SR
    rng = np.random.default_rng(9)
    fire = 35.0
    x = np.zeros(N)
    per = int(SR / fire)
    pulse = np.exp(-np.arange(int(0.02 * SR)) / (0.004 * SR))
    for i in range(0, N, per):
        j = i + int(rng.uniform(0, 0.002) * SR)
        n = min(N - j, len(pulse))
        if n > 0:
            x[j:j + n] += rng.uniform(0.7, 1.0) * pulse[:n]
    x = signal.lfilter(*signal.butter(2, [25 / (SR / 2), 900 / (SR / 2)], "band"), x)
    r = signal.lfilter(*signal.butter(2, 120 / (SR / 2)), rng.standard_normal(N))
    y = x / (np.abs(x).max() + 1e-9) + 0.5 * r / (np.abs(r).max() + 1e-9)
    n = int(0.3 * SR)
    y[:n] *= np.linspace(0, 1, n)
    y[-n:] *= np.linspace(1, 0, n)
    return (y / (np.abs(y).max() + 1e-9) * 0.7).astype(np.float32)


def _thump(seed=1):
    from scipy import signal
    rng = np.random.default_rng(seed)
    n = int(0.35 * SR)
    tt = np.arange(n) / SR
    b = signal.lfilter(*signal.butter(2, 300 / (SR / 2)), rng.standard_normal(n)) * np.exp(-tt / 0.05) * 3
    b += 0.5 * np.sin(TAU * 90 * tt) * np.exp(-tt / 0.06)
    crinkle = signal.lfilter(*signal.butter(2, 3000 / (SR / 2), "high"), rng.standard_normal(n)) * np.exp(-tt / 0.08)
    x = b + 0.15 * crinkle * (rng.uniform(size=n) > 0.7)
    x[-200:] *= np.linspace(1, 0, 200)
    return (x / (np.abs(x).max() + 1e-9) * 0.85).astype(np.float32)


def _crunch():
    from scipy import signal
    rng = np.random.default_rng(21)
    n = int(0.7 * SR)
    tt = np.arange(n) / SR
    x = np.zeros(n)
    for _ in range(40):
        i = int(rng.uniform(0, 0.45) * SR)
        m = int(0.012 * SR)
        x[i:i + m] += rng.uniform(0.3, 1.0) * rng.standard_normal(m) * np.exp(-np.arange(m) / (0.003 * SR))
    x = signal.lfilter(*signal.butter(2, [400 / (SR / 2), 7000 / (SR / 2)], "band"), x)
    x += 0.4 * signal.lfilter(*signal.butter(2, 200 / (SR / 2)), rng.standard_normal(n)) * np.exp(-tt / 0.15)
    x[-200:] *= np.linspace(1, 0, 200)
    return (x / (np.abs(x).max() + 1e-9) * 0.85).astype(np.float32)


def _slide(dur=2.5):
    from scipy import signal
    rng = np.random.default_rng(33)
    n = int(dur * SR)
    tt = np.arange(n) / SR
    x = signal.lfilter(*signal.butter(2, [60 / (SR / 2), 1500 / (SR / 2)], "band"), rng.standard_normal(n))
    env = np.minimum(1, tt / 0.4) * np.minimum(1, (dur - tt) / 0.8)
    x = x * env * (0.7 + 0.3 * np.sin(TAU * 3 * tt))
    return (x / (np.abs(x).max() + 1e-9) * 0.8).astype(np.float32)


def _make_sfx():
    import soundfile as sf
    os.makedirs(SFX_DIR, exist_ok=True)
    sf.write(os.path.join(SFX_DIR, "hydraulics.wav"), _hydraulics(T_TOTAL + 0.5), SR)
    sf.write(os.path.join(SFX_DIR, "idle.wav"), _idle(T_TOTAL + 0.5), SR)
    sf.write(os.path.join(SFX_DIR, "thump.wav"), _thump(), SR)
    sf.write(os.path.join(SFX_DIR, "crunch.wav"), _crunch(), SR)
    sf.write(os.path.join(SFX_DIR, "load_slide.wav"), _slide(), SR)


BEAT_ANCHOR = T_KEY
MUSIC_START = T_WHAT


def sound():
    _make_sfx()
    sfx = [(0.0, "idle", 0.32), (0.0, "hydraulics", 0.3)]
    for b, bt in BATCHES.items():
        t_land = bt["drop"] + (0.75 if bt["toss"] else 0.42)
        sfx.append((t_land - 0.02, "thump", 0.4 if b <= 1 else 0.2))
    sfx.append((T_BREAKS - 0.05, "crunch", 0.45))
    for t0, t1, kd, b in PACKS:
        if kd == "key":
            sfx.append((t0 + 0.45 * (t1 - t0), "clunk", 0.3))
    sfx += [(T_WHERE - 0.05, "impact", 0.28), (T_WHAT - 0.1, "whoosh_big", 0.3), (T_HOPPER - 0.05, "tick", 0.25),
            (T_HINGED - 0.05, "tick", 0.25), (T_RE - 0.3, "whoosh_down", 0.22), (T_STREETS, "impact", 0.28),
            (T_EJECTOR - 0.05, "clunk", 0.32), (T_CRUSHED - 0.05, "impact", 0.32),
            (T_HALF + 0.1, "impact_long", 0.32), (T_LIFTS - 0.2, "hiss", 0.3), (T_WALL_D, "load_slide", 0.5),
            (T_NINETEEN - 0.05, "tick", 0.25)]
    return {"build": (T_RE, T_CRUSHED), "drop": (T_CRUSHED, T_DU_L), "sfx": sfx, "music_gain": 0.45}
