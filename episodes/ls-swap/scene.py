"""LS swap visuals + sound plan. Every cue is tied to a narration word via F(line, word).

Scenes
  GARAGE  (hook)     a V8 hangs from an engine crane and drops into three generic car silhouettes in turn (roadster,
                     boxy 4x4, sedan) as they are named -> WHY THIS ENGINE? -> push into the engine.
  SECTION (what ->)  3/4 front cross-section of one cylinder pair of a 90-degree V8: crank, rods, pistons, bores,
                     heads, valves. Starts as a generic FOUR-CAM V8 (two cams on each head, wide heads), then MORPHS
                     into the LS layout (cams vanish from the heads, heads shrink, one cam appears in the valley).
  TRAIN   (how)      zoom on the right bank: cam lobe -> roller lifter -> pushrod -> rocker arm -> valve, all driven by
                     one kinematic model (cam at half crank speed, lift from the lobe's polar profile).
  WIDTH   (key)      ghost outline of the four-cam engine behind the LS + dimension bars (~30 in vs ~24 in).
  RESULT  (result)   junkyard price tag, then the catch: pushrods highlighted + a tach that hits its limit.

Model (scene units, Y down, crank at origin): bank axes at +-45 deg. Crank throw 45, rod 140; piston pin distance
along the bank axis d = P.U + sqrt(L^2 - (P.V)^2). Cam centre (0,-150), base radius 30, lobe lift 14. Lifter axis
along U through the cam centre, so lifter lift = lobe radius in that direction - base radius. Rocker 40:56,
valve opens 1.4x lifter lift. Animation slowed; parts simplified, not to scale.
"""
import math
import os

import numpy as np
import skia

from ev import brand, current, look
from ev.current import tl
from ev.gfx import *
from ev.parts import spline

F, L = tl.find, tl.line
T_TOTAL = tl.total
T_END, T_TOPIC = current.t_end, current.t_topic
T_HOOK_OUT = current.hook_out

# ================================================================== cue times
T_SWAP = F("hook", "swap")
T_MIATA = F("hook", "Miatas,")
T_ROVER = F("hook", "Land")
T_LEXUS = F("hook", "Lexus")
T_ONEENG = F("hook", "one")
T_EVERY = F("hook", "everything?")
T_WHAT = L("what")["start"]
T_REALLY = F("what", "really")
T_PROB = L("problem")["start"]
T_ROWS = F("problem", "rows")
T_WIDE = F("problem", "wide.")
T_CAMS2 = F("problem", "camshafts")
T_TOP = F("problem", "top")
T_FOUR = F("problem", "Four")
T_OUTW = F("problem", "out")
T_PARTS = L("parts")["start"]
T_LS = F("parts", "LS,")
T_1997 = F("parts", "nineteen")
T_OLD = F("parts", "old")
T_ONE = F("parts", "One")
T_BURIED = F("parts", "buried")
T_MIDDLE = F("parts", "middle.")
T_HOW = L("how")["start"]
T_LOBE = F("how", "lobe")
T_LIFTER = F("how", "lifter", 0)
T_PUSHROD = F("how", "pushrod")
T_ROCKER = F("how", "rocker")
T_TIPS = F("how", "tips")
T_VALVE = F("how", "valve")
T_OPEN = F("how", "open.")
T_RE = L("rehook")["start"]
T_BIGGER = F("rehook", "bigger")
T_SMALLER = F("rehook", "smaller?")
T_KEY = L("key")["start"]
T_HEADS = F("key", "heads")
T_NOCAMS = F("key", "no")
T_SMALL = F("key", "small.")
T_NEXT = F("key", "Next")
T_FOURCAM = F("key", "four")
T_STOCK = F("key", "stock")
T_SIX = F("key", "six")
T_NARROW = F("key", "narrower.")
T_RES = L("result")["start"]
T_JUNK = F("result", "junkyard")
T_EVERYW = F("result", "everywhere,")
T_THOUS = F("result", "thousand")
T_CATCH = F("result", "catch?")
T_HARD = F("result", "hardware")
T_LIMITS = F("result", "limits")
T_REV = F("result", "rev.")
T_OUTRO = L("outro")["start"]

# ================================================================== engine model
S2 = math.sqrt(0.5)
R_THROW, ROD = 45.0, 160.0
CAM_C = np.array([0.0, -200.0])
RB, LIFT = 30.0, 14.0
DECK = 270.0
BORE = 70.0
ROCK_A, ROCK_B = 40.0, 56.0
CAM_HALF = 55.0                     # lobe half-width, cam degrees


def basis(side):
    U = np.array([side * S2, -S2])
    V = np.array([side * S2, S2])
    return U, V


def bk(side, u, v):
    U, V = basis(side)
    u = np.asarray(u, float)[..., None]
    v = np.asarray(v, float)[..., None]
    return u * U + v * V


def bpoly(side, pts):
    pts = np.asarray(pts, float)
    return bk(side, pts[:, 0], pts[:, 1])


def rrect_bank(u0, u1, v0, v1, r=10.0, n=5):
    """Rounded rectangle in bank coords -> (N,2) (u, v)."""
    pts = []
    for (cu, cv_, a0) in ((u1 - r, v1 - r, 0), (u1 - r, v0 + r, 90), (u0 + r, v0 + r, 180), (u0 + r, v1 - r, 270)):
        for a in np.linspace(a0, a0 + 90, n):
            pts.append((cu + r * math.cos(math.radians(a)), cv_ + r * math.sin(math.radians(a))))
    return np.array(pts)


# crank angle (degrees, clockwise from straight up). Slowed: one crank turn ~1.6 s, slower in the zoomed beat.
def _omega(t):
    slow = win(t, T_HOW - 0.4, T_RE + 0.2, 0.5, 0.5)
    return 230.0 - 100.0 * slow


DT = 1 / 120
_TG = np.arange(0, T_TOTAL + 1.5, DT)
_PSI = np.cumsum([_omega(x) for x in _TG]) * DT + 20.0


def psi_at(t):
    return float(np.interp(t, _TG, _PSI))


# valve timing: right bank TDC at psi = 45, left at -45; intake lift centred 110 deg after TDC (left one turn later)
CENTER = {+1: 45 + 110, -1: -45 + 110 + 360}


def bump(x, w):
    x = (x + 180) % 360 - 180
    return np.where(np.abs(x) < w, np.cos(np.pi * x / (2 * w)) ** 2, 0.0)


def lift(side, psi):
    """Lifter lift: lobe radius along this bank's lifter axis minus base radius (cam turns at half crank speed)."""
    return float(LIFT * bump((CENTER[side] - psi) / 2.0, CAM_HALF))


def lifter_dir_angle(side):
    U, _ = basis(side)
    return math.degrees(math.atan2(U[1], U[0]))


def cam_profile(psi, n=140):
    """Polar profile of the cam (both lobes merged for this slice), in screen-XY angle convention (Y down)."""
    th = psi / 2.0
    al = np.linspace(0, 360, n, endpoint=False)
    r = np.full(n, RB)
    for side in (+1, -1):
        nose = lifter_dir_angle(side) - CENTER[side] / 2.0 + th
        r = np.maximum(r, RB + LIFT * bump(al - nose, CAM_HALF))
    a = np.radians(al)
    return np.stack([CAM_C[0] + r * np.cos(a), CAM_C[1] + r * np.sin(a)], 1)


def pin_dist(side, psi):
    P = R_THROW * np.array([math.sin(math.radians(psi)), -math.cos(math.radians(psi))])
    U, V = basis(side)
    return float(P @ U + math.sqrt(ROD ** 2 - (P @ V) ** 2)), P


# ---------------------------------------------------------------- morph-dependent geometry (m: 0 = four-cam, 1 = LS)
def u_cam_c(side):
    U, V = basis(side)
    return float(CAM_C @ U), float(CAM_C @ V)


UC, VC = u_cam_c(1)          # 106, -106 (same for both banks by symmetry)


def head_box(m):
    """(u0, u1, v0, v1) of the cylinder head casting, and of the cam cover / valve cover."""
    head = (DECK, mix_f(435, 380, m), mix_f(-118, -130, m), mix_f(140, 100, m))
    cover = (head[1], mix_f(517, 447, m), mix_f(-115, -126, m), mix_f(152, 98, m))
    return head, cover


def mix_f(a, b, m):
    return a + (b - a) * m


def valve_v(m):
    return mix_f(-38, -12, m)


def valve_tip_u(m):
    return mix_f(427, ROCK_P[0] - 8, m)


def ohc_cams(m):
    """Two cams per head in the four-cam layout (u, v, r)."""
    return [(mix_f(461, 407, m), -38, 24.0), (mix_f(461, 407, m), 78, 24.0)]


ROCK_P = (427.0, -12 - ROCK_B)        # rocker pivot (u, v): valve tip side at v=-12, pushrod side at v=-12-96
PR_V = ROCK_P[1] - ROCK_A             # pushrod top v (-108); bottom sits on the lifter at VC (angled rod)


def outline_extent(m):
    """Profile outline (both banks) for the ghost overlay and the width measurement."""
    out = []
    for side in (-1, 1):
        head, cover = head_box(m)
        pts = [(DECK - 30, head[3]), (head[0], head[3]), (cover[0], cover[3]), (cover[1] - 20, cover[3]),
               (cover[1], cover[3] - 25), (cover[1], cover[2] + 25), (cover[1] - 20, cover[2]),
               (cover[0], cover[2]), (head[0], head[2])]
        out.append(bpoly(side, pts))
    return out


# ================================================================== projection + zoom
PJ = Proj(515, 1030, 0.86, yaw=72, pitch=16)
ZD = 190.0                       # section depth


def P3(xy, z=0.0):
    xy = np.asarray(xy, float)
    return PJ(xy[..., 0], xy[..., 1], z)


ZOOM_F = P3(bk(1, 285, -95))     # focus of the valvetrain zoom


def zoom_state(t):
    k = ease(lin(t, T_HOW - 0.35, T_HOW + 0.5)) * (1 - ease(lin(t, T_RE - 0.1, T_RE + 0.6)))
    z = 1 + 1.35 * k
    c = (1 - k) * ZOOM_F + k * np.array([540.0, 900.0])
    return z, c


def zmap(t, p):
    z, c = zoom_state(t)
    return (np.asarray(p, float) - ZOOM_F) * z + c


def engine_xf(t):
    """Engine group offset/scale for the result beat (moves up and shrinks to make room)."""
    k = ease(lin(t, T_RES - 0.2, T_RES + 0.6))
    return k


# ================================================================== drawing: engine
BLOCK_C = hx("#7d8798")
HEAD_C = hx("#a9b4c4")
DARK = hx("#0a0f18")


def fill(cv, pts, c, a=1.0):
    cv.drawPath(poly_path(pts), paint(c, a=a))


def stroke(cv, pts, c, w=2.0, a=1.0, close=True, blur=None):
    cv.drawPath(poly_path(pts, close), paint(c, a=a, stroke=w, blur=blur))


def block_profile():
    pts = []
    for side in (-1, 1):
        seq = [(DECK, -100), (DECK, 100)] if side == 1 else [(DECK, 100), (DECK, -100)]
        pts.append(bpoly(side, seq))
    L_, R_ = pts
    prof = np.vstack([
        [[-185, 140], [-205, 60], [-215, 0]],
        L_,
        [[-72, -255], [72, -255]],
        R_,
        [[215, 0], [205, 60], [185, 140]],
    ])
    return prof


BLOCK = block_profile()


def draw_engine(cv, t, a, m, hl=None):
    """hl: dict of highlight weights: banks, ohc, cam, lifter, pushrod, rocker, valve, heads, push_red."""
    if a <= 0:
        return
    hl = hl or {}
    psi = psi_at(t)
    cv.saveLayerAlpha(None, int(255 * clamp(a)))
    # --- block (x-ray slab)
    extrude(cv, PJ, BLOCK, 0, ZD, BLOCK_C, alpha=0.95)
    # oil pan
    pan = np.array([[-180, 135], [180, 135], [160, 215], [-160, 215]])
    extrude(cv, PJ, pan, 0, ZD, hx("#5a6477"), alpha=0.95)
    # crankcase cavity + bores on the cut face
    cav = np.stack([110 * np.cos(np.linspace(0, 2 * np.pi, 60)), 110 * np.sin(np.linspace(0, 2 * np.pi, 60))], 1)
    fill(cv, P3(cav), DARK, 0.92)
    for side in (-1, 1):
        bore = bpoly(side, [(70, -BORE), (DECK, -BORE), (DECK, BORE), (70, BORE)])
        fill(cv, P3(bore), DARK, 0.92)
        hb = hl.get("banks", 0.0)
        if hb > 0:
            stroke(cv, P3(bore), CYAN, 3.5, a=hb)
            stroke(cv, P3(bore), CYAN, 10, a=0.4 * hb, blur=6)
    # valley cavity for the cam (LS) - lifter galley
    gal = np.stack([CAM_C[0] + 50 * np.cos(np.linspace(0, 2 * np.pi, 40)),
                    CAM_C[1] + 50 * np.sin(np.linspace(0, 2 * np.pi, 40))], 1)
    fill(cv, P3(gal), DARK, 0.92 * m)
    # --- crank: counterweight + pin
    P = R_THROW * np.array([math.sin(math.radians(psi)), -math.cos(math.radians(psi))])
    th = np.linspace(0, 2 * np.pi, 48, endpoint=False)
    rr = 55.0 + 26.0 * np.clip(-np.cos(th) * 1.6, 0, 1)
    base_ang = math.radians(psi)
    cwp = np.stack([rr * np.sin(th + base_ang), -rr * np.cos(th + base_ang)], 1)
    extrude(cv, PJ, cwp, -12, 30, hx("#6e7a8e"))
    # --- rods + pistons
    for side in (-1, 1):
        d, _ = pin_dist(side, psi)
        U, V = basis(side)
        pin = d * U
        dirv = pin - P
        dirv = dirv / np.linalg.norm(dirv)
        nrm = np.array([-dirv[1], dirv[0]])
        rod = np.array([P + nrm * 16, pin + nrm * 10, pin - nrm * 10, P - nrm * 16])
        extrude(cv, PJ, rod, -18, 14, hx("#9aa6b8"))
        pis = bpoly(side, [(d - 42, -BORE + 4), (d + 28, -BORE + 4), (d + 28, BORE - 4), (d - 42, BORE - 4)])
        extrude(cv, PJ, pis, -20, 40, hx("#c3ccd9"))
        cv.drawCircle(*P3(pin, -20), 6, paint(hx("#2a3242")))
    extrude(cv, PJ, np.stack([P[0] + 20 * np.cos(th), P[1] + 20 * np.sin(th)], 1), -24, 20, hx("#d0d8e4"))
    extrude(cv, PJ, np.stack([18 * np.cos(th), 18 * np.sin(th)], 1), -30, 40, hx("#8f9aab"))
    # --- central cam (LS)
    hc = hl.get("cam", 0.0)
    if m > 0.02:
        cv.saveLayerAlpha(None, int(255 * clamp(m)))
        extrude(cv, PJ, cam_profile(psi), -16, 26, mix(hx("#c9d2de"), YEL, 0.4 * hc), rim=YEL if hc > 0.02 else None,
                rim_glow=hc, rim_w=2.5)
        cv.drawCircle(*P3(CAM_C, -16), 7, paint(hx("#2a3242")))
        cv.restore()
    # --- heads (x-ray), chamber
    head, cover = head_box(m)
    hh = hl.get("heads", 0.0)
    for side in (-1, 1):
        hp = bpoly(side, rrect_bank(head[0], head[1], head[2], head[3], 8))
        extrude(cv, PJ, hp, 0, ZD, mix(HEAD_C, GREEN, 0.35 * hh), alpha=0.62,
                rim=GREEN if hh > 0.02 else None, rim_glow=hh, rim_w=2.5)
        ch = bpoly(side, [(DECK, -BORE + 6), (DECK + 14, -40), (DECK + 14, 40), (DECK, BORE - 6)])
        fill(cv, P3(ch), DARK, 0.9)
    # --- valvetrain per bank
    for side in (-1, 1):
        L_ = lift(side, psi)
        vv = valve_v(m)
        drop = L_ * ROCK_B / ROCK_A if m > 0.5 else L_ * 1.25
        tip = valve_tip_u(m) - drop
        hv = hl.get("valve", 0.0) if side == 1 else 0.0
        vc = mix(hx("#e0e6ef"), RED, 0.6 * hv)
        # valve: stem + head
        stem = bpoly(side, [(tip - 125, vv - 4), (tip, vv - 4), (tip, vv + 4), (tip - 125, vv + 4)])
        vh = bpoly(side, [(tip - 125, vv - 6), (tip - 132, vv - 24), (tip - 137, vv - 24), (tip - 137, vv + 24),
                          (tip - 132, vv + 24), (tip - 125, vv + 6)])
        extrude(cv, PJ, stem, -10, 6, vc)
        extrude(cv, PJ, vh, -12, 8, vc, rim=RED if hv > 0.02 else None, rim_glow=hv, rim_w=2)
        # spring (zig-zag between seat and retainer)
        s0, s1 = mix_f(347, 335, m), tip - 8
        zz = []
        for i in range(13):
            uu = s0 + (s1 - s0) * i / 12
            zz.append((uu, vv + (14 if i % 2 else -14)))
        stroke(cv, P3(bpoly(side, zz), -12), hx("#ffcf6b"), 3.0, close=False)
        # four-cam: cams on top of the valves
        oc = 1 - m
        if oc > 0.02:
            ho = hl.get("ohc", 0.0)
            for (cu, cvv, cr) in ohc_cams(m):
                c = bk(side, cu, cvv)
                th2 = np.linspace(0, 2 * np.pi, 40, endpoint=False)
                ang0 = math.radians(psi / 2 + (0 if side == 1 else 90) + (60 if cvv > 0 else 0))
                rr2 = cr + 9 * np.clip(np.cos(th2 - ang0), 0, 1) ** 4
                prof = np.stack([c[0] + rr2 * np.cos(th2), c[1] + rr2 * np.sin(th2)], 1)
                cv.saveLayerAlpha(None, int(255 * clamp(oc)))
                extrude(cv, PJ, prof, -14, 22, mix(hx("#c9d2de"), YEL, 0.5 * ho), rim=YEL if ho > 0.02 else None,
                        rim_glow=ho, rim_w=2.5)
                cv.restore()
        # LS: lifter, pushrod, rocker
        if m > 0.02:
            cv.saveLayerAlpha(None, int(255 * clamp(m)))
            lb = UC + RB + L_
            hlf = hl.get("lifter", 0.0) if side == 1 else 0.0
            hpr = hl.get("pushrod", 0.0) if side == 1 else 0.0
            hpr_red = hl.get("push_red", 0.0)
            hro = hl.get("rocker", 0.0) if side == 1 else 0.0
            # roller lifter
            lif = bpoly(side, [(lb + 10, VC - 13), (lb + 58, VC - 13), (lb + 58, VC + 13), (lb + 10, VC + 13)])
            extrude(cv, PJ, lif, -14, 14, mix(hx("#b8c2d0"), YEL, 0.5 * hlf), rim=YEL if hlf > 0.02 else None,
                    rim_glow=hlf, rim_w=2.2)
            rc = bk(side, lb + 9, VC)
            rol = np.stack([rc[0] + 9 * np.cos(th), rc[1] + 9 * np.sin(th)], 1)
            extrude(cv, PJ, rol, -14, 10, hx("#e6ebf2"))
            # pushrod: from the lifter cup to the rocker's pushrod end
            rock_ang = L_ / ROCK_A                      # small rocker rotation (rad)
            pu = ROCK_P[0] + ROCK_A * math.sin(rock_ang) - 8
            pv = ROCK_P[1] - ROCK_A * math.cos(rock_ang)
            prc = mix(mix(hx("#d7dde6"), YEL, 0.5 * hpr), RED, 0.6 * hpr_red)
            pr = bpoly(side, [(lb + 56, VC - 5), (pu, pv - 5), (pu, pv + 5), (lb + 56, VC + 5)])
            extrude(cv, PJ, pr, -12, 2, prc, rim=(RED if hpr_red > 0.02 else YEL) if max(hpr, hpr_red) > 0.02 else None,
                    rim_glow=max(hpr, hpr_red), rim_w=2.2)
            # rocker arm: rotates about the pivot; pushrod end goes up (toward +u), valve end goes down (-u)
            ca, sa = math.cos(rock_ang), math.sin(rock_ang)

            def rk(du, dv):
                # rotate (du, dv) about pivot by rock_ang in the (u, v) plane: +v arm moves to -u
                return (ROCK_P[0] + du * ca - dv * sa, ROCK_P[1] + du * sa + dv * ca)
            rock = [rk(-6, -ROCK_A - 8), rk(10, -ROCK_A - 8), rk(16, 0), rk(10, ROCK_B + 6), rk(-6, ROCK_B + 6),
                    rk(-10, 0)]
            # tip of the valve must sit under the rocker's valve end: rk(-6, ROCK_B)
            extrude(cv, PJ, bpoly(side, rock), -16, 12, mix(hx("#c9d2de"), YEL, 0.5 * hro),
                    rim=YEL if hro > 0.02 else None, rim_glow=hro, rim_w=2.2)
            cv.drawCircle(*P3(bk(side, *ROCK_P), -16), 5, paint(hx("#2a3242")))
            cv.restore()
        # cover (x-ray)
        cp = bpoly(side, rrect_bank(cover[0], cover[1], cover[2], cover[3], 22))
        fill(cv, P3(cp, -18), HEAD_C, 0.16)
        stroke(cv, P3(cp, -18), mix(hx("#c9d2de"), GREEN, hh), 2.4, a=0.85)
    cv.restore()


def anchor(t, side, u, v, z=-16):
    return zmap(t, P3(bk(side, u, v), z))


def draw_width_bar(cv, t, y, x0, x1, c, text, a):
    if a <= 0:
        return
    cv.drawLine(x0, y, x1, y, paint(c, a=a, stroke=4))
    for x in (x0, x1):
        cv.drawLine(x, y - 18, x, y + 18, paint(c, a=a, stroke=4))
    pill(cv, (x0 + x1) / 2, y, text, font("inter_blk", 34), INK, border=c, a=a, align="center", tracking=2)


def engine_width_px(m):
    pts = np.vstack(outline_extent(m))
    q = P3(pts, -18)
    return q[:, 0].min(), q[:, 0].max()


# ================================================================== hook: garage + crane
ROADSTER = np.array([[-1.0, 0.0], [-0.98, -0.42], [-0.62, -0.5], [-0.3, -0.52], [-0.12, -0.86], [0.12, -0.9],
                     [0.3, -0.55], [0.95, -0.42], [1.02, -0.18], [1.0, 0.12], [0.92, 0.22], [-0.95, 0.22]])
BOXY = np.array([[-1.0, 0.18], [-1.0, -0.98], [-0.9, -1.12], [0.35, -1.14], [0.5, -0.62], [0.96, -0.58],
                 [1.0, -0.3], [1.0, 0.16], [-0.95, 0.2]])
SEDAN = np.array([[-1.0, 0.04], [-0.98, -0.36], [-0.7, -0.48], [-0.4, -0.86], [0.15, -0.9], [0.42, -0.5],
                  [0.96, -0.4], [1.02, -0.12], [1.0, 0.16], [0.92, 0.22], [-0.95, 0.22]])
CARS = [(ROADSTER, 160, hx("#2d4a6a"), "MIATA"), (BOXY, 200, hx("#3d4a3a"), "LAND ROVER"),
        (SEDAN, 175, hx("#4a3a4a"), "LEXUS")]


def car_idx(t):
    if t < T_ROVER - 0.1:
        return 0
    if t < T_LEXUS - 0.1:
        return 1
    return 2


def draw_v8_side(cv, x, y, s, a, glow=1.0):
    """Generic V8 from the side: block, valve cover, intake, front pulleys (no badges)."""
    cv.saveLayerAlpha(None, int(255 * clamp(a)))
    c = CYAN
    body = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - 95 * s, y - 40 * s, 190 * s, 85 * s), 10 * s, 10 * s)
    cv.drawRRect(body, paint(hx("#1a2a3c")))
    cv.drawRRect(body, paint(c, stroke=3 * s))
    cv.drawRRect(body, paint(c, a=0.35 * glow, stroke=10 * s, blur=8 * s))
    vc = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - 88 * s, y - 70 * s, 170 * s, 30 * s), 12 * s, 12 * s)
    cv.drawRRect(vc, paint(hx("#22374f")))
    cv.drawRRect(vc, paint(c, stroke=3 * s))
    for k in range(4):
        cv.drawLine(x - 70 * s + k * 42 * s, y - 70 * s, x - 70 * s + k * 42 * s, y - 92 * s, paint(c, stroke=4 * s))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - 75 * s, y - 104 * s, 150 * s, 16 * s), 6 * s, 6 * s),
                 paint(c, stroke=3 * s))
    cv.drawCircle(x + 110 * s, y + 5 * s, 26 * s, paint(c, stroke=3 * s))
    cv.drawCircle(x + 110 * s, y + 5 * s, 8 * s, paint(c))
    pan = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - 80 * s, y + 45 * s, 150 * s, 22 * s), 8 * s, 8 * s)
    cv.drawRRect(pan, paint(c, stroke=3 * s))
    cv.restore()


def draw_garage(cv, t):
    a = clamp(1 - lin(t, T_WHAT + 0.0, T_WHAT + 0.4))
    if a <= 0:
        return
    zoom = 1 + 0.7 * ease(lin(t, T_EVERY + 0.2, T_WHAT + 0.4))
    cv.saveLayerAlpha(None, int(255 * a))
    cv.save()
    cv.translate(640, 1000)
    cv.scale(zoom, zoom)
    cv.translate(-640, -1000)
    # garage: back wall, floor, a hanging lamp
    cv.drawRect(skia.Rect.MakeLTRB(-200, 1230, 1300, 1700), paint(hx("#0c121c")))
    cv.drawRect(skia.Rect.MakeLTRB(-200, 1228, 1300, 1232), paint(hx("#3b6fb5"), a=0.5))
    look.bloom(cv, 330, 560, 26, hx("#ffe9a8"), a=0.6)
    look.beam(cv, (330, 570), (330, 1230), 30, 520, a=0.12)
    # crane: mast, boom, chain
    cv.drawLine(980, 1230, 980, 600, paint(hx("#c0392b"), stroke=22))
    cv.drawLine(1010, 1230, 900, 1230, paint(hx("#c0392b"), stroke=18))
    cv.drawLine(980, 620, 700, 600, paint(hx("#c0392b"), stroke=18))
    # engine drop per car
    i = car_idx(t)
    t_in = [T_MIATA, T_ROVER, T_LEXUS][i]
    if t < T_MIATA - 0.1:
        drop = 0.0
        sway = 10 * math.sin(t * 3.2)
    else:
        drop = ease(lin(t, t_in - 0.05, t_in + 0.55))
        sway = 6 * math.sin(t * 3.2) * (1 - drop)
    shape, hgt, body_c, name = CARS[i]
    slide = 1 - ease(lin(t, t_in - 0.12, t_in + 0.18)) if t >= T_MIATA - 0.1 else 0.0
    cx = 470 - 900 * slide
    car_y = 1220
    # car
    W_, H_ = 640, hgt
    body = np.stack([cx + shape[:, 0] * W_ / 2, car_y - 60 + shape[:, 1] * H_], 1)
    pth = poly_path(spline(np.vstack([body, body[:1]]), 110))
    cv.drawPath(pth, paint(hx("#7fa7d9"), a=0.35, stroke=12, blur=12))
    p = skia.Paint(AntiAlias=True)
    p.setShader(lin_grad((cx, car_y - H_ - 60), (cx, car_y + 30), [body_c, hx("#1a2436"), hx("#0d1320")]))
    cv.drawPath(pth, p)
    cv.drawPath(pth, paint(hx("#9fc3ee"), a=0.85, stroke=2.5))
    for wx in (-0.6, 0.62):
        wcx, wcy, r = cx + wx * W_ / 2, car_y - 22, 56
        cv.drawCircle(wcx, wcy, r, paint(hx("#0a0f18")))
        cv.drawCircle(wcx, wcy, r, paint(hx("#3a4456"), stroke=5))
        cv.drawCircle(wcx, wcy, r * 0.55, paint(hx("#5a6577")))
    # open hood (raised panel over the engine bay)
    bay_x = cx + 0.62 * W_ / 2
    bay_y = car_y - 60 - 0.45 * H_
    cv.save()
    cv.translate(bay_x - 120, bay_y)
    cv.rotate(-38)
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(0, -8, 200, 14), 6, 6), paint(body_c))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(0, -8, 200, 14), 6, 6), paint(hx("#9fc3ee"), stroke=2))
    cv.restore()
    # engine on the chain
    ex = 700 + sway
    ey0, ey1 = 720, bay_y + 40
    ey = ey0 + (ey1 - ey0) * drop
    ex = ex + (bay_x - 20 - ex) * drop
    cv.drawLine(700, 600, ex, ey - 110, paint(hx("#c9d2e0"), stroke=4))
    draw_v8_side(cv, ex, ey, 0.85, 1.0)
    # name pill
    if t >= T_MIATA - 0.1:
        kn = win(t, t_in - 0.05, (T_ROVER, T_LEXUS, T_EVERY + 0.6)[i] - 0.1, 0.15, 0.15)
        pill(cv, 300, 840, name, font("inter_xb", 34), INK, border=CYAN, a=kn, align="center", tracking=3,
             dot=GREEN if drop > 0.95 else CYAN)
    cv.restore()
    cv.restore()
    kls = win(t, T_SWAP - 0.1, T_MIATA - 0.1, 0.2, 0.2)
    if kls > 0:
        pill(cv, 700, 560, "LS V8", font("inter_blk", 38), INK, border=CYAN, a=kls * a, align="center", tracking=4)


# ================================================================== overlays
def draw_labels(cv, t):
    # problem: banks, cams
    def lab(text, side, u, v, pos, c, t0, t1, align="left", z=-16):
        p = anchor(t, side, u, v, z)
        brand.label(cv, t, text, p, pos, c, t0, t1, align=align)
    lab("TWO BANKS", -1, 150, 0, (110, 1290), CYAN, T_ROWS - 0.1, T_CAMS2 - 0.2)
    lab("2 CAMS PER HEAD", 1, 424, -38, (930, 650), YEL, T_CAMS2 - 0.1, T_PARTS - 0.1, align="right")
    lab("ONE CAM, IN THE BLOCK", 1, UC - 30, VC - 25, (930, 1290), YEL, T_ONE - 0.1, T_HOW - 0.1, align="right")
    # how (zoomed): labels on the right bank train
    psi = psi_at(t)
    L_ = lift(1, psi)
    lab("LOBE", 1, UC + RB + 2, VC + 20, (110, 1300), YEL, T_LOBE - 0.1, T_RE - 0.2)
    lab("LIFTER", 1, UC + RB + L_ + 34, VC + 13, (110, 1210), YEL, T_LIFTER - 0.1, T_RE - 0.2)
    lab("PUSHROD", 1, 330, -128, (110, 640), YEL, T_PUSHROD - 0.1, T_RE - 0.2)
    lab("ROCKER ARM", 1, ROCK_P[0] + 10, ROCK_P[1] - 20, (930, 560), YEL, T_ROCKER - 0.1, T_RE - 0.2, align="right")
    lab("VALVE", 1, valve_tip_u(1) - 134 - L_ * 1.4, -12, (930, 1300), RED, T_VALVE - 0.1, T_RE - 0.2,
        align="right")


def draw_hud(cv, t):
    k1 = win(t, T_PROB, T_LS - 0.05, 0.25, 0.2)
    brand.status_pill(cv, k1, "FOUR-CAM V8", RED)
    k2 = win(t, T_LS - 0.05, T_RES - 0.1, 0.2, 0.25)
    brand.status_pill(cv, k2, "LS · PUSHROD V8", CYAN)
    kc = win(t, T_CAMS2 - 0.1, T_HOW - 0.1, 0.25, 0.3)
    if kc > 0:
        n = "4" if t < T_ONE - 0.05 else "1"
        brand.readout(cv, kc, n, "CAMSHAFTS")
    kn = win(t, T_HOW - 0.2, T_RE + 0.2, 0.3, 0.3)
    if kn > 0:
        brand.note(cv, "ANIMATION SLOWED · SIMPLIFIED", kn, dy=-60)
    k97 = win(t, T_1997 - 0.1, T_OLD + 0.6, 0.2, 0.3)
    if k97 > 0:
        pill(cv, 70, 310, "SINCE 1997", font("inter_xb", 30), INK, border=AMBER, a=k97, tracking=3)


def draw_problem_width(cv, t):
    k = win(t, T_WIDE - 0.15, T_LS - 0.1, 0.25, 0.3) + win(t, T_OUTW - 0.1, T_LS - 0.1, 0.2, 0.3) * 0
    if k <= 0:
        return
    x0, x1 = engine_width_px(0.0)
    draw_width_bar(cv, t, 540, x0, x1, RED, "WIDE", clamp(k))


def draw_key_width(cv, t):
    k = win(t, T_NEXT - 0.15, T_RES - 0.1, 0.3, 0.3)
    if k <= 0:
        return
    # ghost of the four-cam engine
    for poly in outline_extent(0.0):
        q = P3(poly, -18)
        stroke(cv, q, RED, 3.0, a=0.85 * k, close=False)
        stroke(cv, q, RED, 10, a=0.3 * k, close=False, blur=6)
    xa0, xa1 = engine_width_px(0.0)
    xb0, xb1 = engine_width_px(1.0)
    draw_width_bar(cv, t, 500, xa0, xa1, RED, "FOUR-CAM 5.0 ≈ 30 IN", clamp(k))
    kb = win(t, T_STOCK - 0.1, T_RES - 0.1, 0.25, 0.3)
    draw_width_bar(cv, t, 590, xb0, xb1, CYAN, "LS ≈ 24 IN", clamp(kb))
    kn = win(t, T_SIX - 0.1, T_RES - 0.1, 0.25, 0.3)
    if kn > 0:
        draw_text(cv, "APPROXIMATE OVERALL WIDTHS", 540, 652, font("inter_sb", 20), MUTED, a=kn, align="center",
                  tracking=2)


def draw_result(cv, t):
    k = win(t, T_JUNK - 0.15, T_CATCH - 0.15, 0.3, 0.3)
    if k > 0:
        cx, cy = 540, 560
        s = 1 + 0.2 * (1 - eback(lin(t, T_JUNK - 0.15, T_JUNK + 0.25)))
        cv.save()
        cv.translate(cx, cy)
        cv.rotate(-4)
        cv.scale(s, s)
        tag = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-250, -95, 500, 190), 22, 22)
        cv.drawRRect(tag, paint(GREEN, a=0.4 * k, blur=18))
        cv.drawRRect(tag, paint(hx("#07261a"), a=0.95 * k))
        cv.drawRRect(tag, paint(GREEN, a=k, stroke=4))
        cv.drawCircle(-215, 0, 12, paint(GREEN, a=k, stroke=4))
        draw_text(cv, "JUNKYARD 5.3 L", 20, -30, font("inter_xb", 34), MUTED, a=k, align="center", tracking=3)
        kp = win(t, T_THOUS - 0.2, T_CATCH, 0.2, 0.3)
        draw_text(cv, "OFTEN < $1,000", 20, 48, font("inter_blk", 62), INK, a=k * (0.25 + 0.75 * kp), align="center")
        cv.restore()
    kg = win(t, T_CATCH - 0.1, T_END + 0.2, 0.3, 0.3)
    if kg > 0:
        # tach: revs climb and bounce off a limit
        v = 1500 + 4800 * ease(lin(t, T_CATCH, T_LIMITS + 0.2))
        if t > T_LIMITS + 0.2:
            v = 6300 - 350 * abs(math.sin((t - T_LIMITS) * 14))
        brand.gauge(cv, 540, 590, 236, v, vmax=9000, redline=6500, readout="", unit="", alpha=kg)
        kl = win(t, T_LIMITS - 0.1, T_END + 0.2, 0.2, 0.3)
        if kl > 0:
            pill(cv, 540, 920, "PUSHROD MASS LIMITS RPM", font("inter_xb", 30), INK, border=RED, a=kl,
                 align="center", tracking=2, dot=RED)


def draw_stamps(cv, t):
    brand.stamp(cv, t, "WHY THIS ENGINE?", T_ONEENG - 0.05, dur=T_WHAT - T_ONEENG + 0.2, center=(540, 1340),
                color=YEL, bg=hx("#2a2405"))
    brand.stamp(cv, t, "X-RAY VIEW", T_REALLY - 0.1, dur=T_PROB - T_REALLY, center=(540, 1320),
                color=CYAN, bg=hx("#06202a"))
    brand.stamp(cv, t, "4 CAMS", T_FOUR - 0.05, dur=T_LS - T_FOUR, center=(540, 1320))
    brand.stamp(cv, t, "1 CAM", T_ONE - 0.05, dur=T_BURIED - T_ONE + 0.1, center=(540, 590), color=YEL,
                bg=hx("#2a2405"))
    brand.stamp(cv, t, "BIGGER BUT SMALLER?", T_BIGGER - 0.05, dur=T_KEY - T_BIGGER + 0.15, center=(540, 520),
                color=YEL, bg=hx("#2a2405"))
    brand.stamp(cv, t, "NO CAMS UP TOP", T_NOCAMS - 0.05, dur=T_NEXT - T_NOCAMS, center=(540, 1320), color=GREEN,
                bg=hx("#07261a"))
    brand.stamp(cv, t, "≈ 6 IN NARROWER", T_SIX - 0.05, dur=T_RES - T_SIX + 0.05, center=(540, 1320), color=CYAN,
                bg=hx("#06202a"))
    brand.stamp(cv, t, "THE CATCH", T_CATCH - 0.05, dur=T_LIMITS - T_CATCH, center=(540, 920))


def draw_chips(cv, t):
    k = win(t, T_BIGGER - 0.1, T_KEY + 0.1, 0.25, 0.3)
    if k > 0:
        pill(cv, 300, 625, "LS: 5.7 L", font("inter_xb", 34), INK, border=CYAN, a=k, align="center", tracking=2)
        pill(cv, 780, 625, "FOUR-CAM: 5.0 L", font("inter_xb", 34), INK, border=RED, a=k, align="center", tracking=2)


# ================================================================== compose
def morph(t):
    return ease(lin(t, T_OLD - 0.1, T_ONE - 0.05))


def draw(cv, t):
    kE = 1 - current.ending_k(t)
    cv.saveLayerAlpha(None, int(255 * clamp(kE)))
    draw_garage(cv, t)
    k_eng = win(t, T_WHAT + 0.25, T_END + 0.3, 0.4, 0.3)
    if k_eng > 0:
        m = morph(t)
        hl = {
            "banks": win(t, T_ROWS - 0.1, T_CAMS2 - 0.1, 0.2, 0.3),
            "ohc": win(t, T_CAMS2 - 0.1, T_OLD - 0.1, 0.2, 0.3),
            "cam": win(t, T_ONE - 0.1, T_HOW + 0.2, 0.2, 0.3) + win(t, T_LOBE - 0.1, T_LIFTER, 0.15, 0.2),
            "lifter": win(t, T_LIFTER - 0.1, T_PUSHROD, 0.15, 0.2),
            "pushrod": win(t, T_PUSHROD - 0.1, T_ROCKER, 0.15, 0.2),
            "rocker": win(t, T_ROCKER - 0.1, T_VALVE, 0.15, 0.2),
            "valve": win(t, T_VALVE - 0.1, T_RE, 0.15, 0.3),
            "heads": win(t, T_HEADS - 0.1, T_NEXT, 0.2, 0.3),
            "push_red": win(t, T_HARD - 0.15, T_END, 0.2, 0.3),
        }
        hl = {kk: clamp(v) for kk, v in hl.items()}
        kr = engine_xf(t)
        zf, c = zoom_state(t)
        cv.save()
        # result beat: engine slides down and shrinks under the price tag / tach
        cv.translate(540, 1300)
        cv.scale(1 - 0.38 * kr, 1 - 0.38 * kr)
        cv.translate(-540, -1300 + 110 * kr)
        cv.translate(c[0], c[1])
        cv.scale(zf, zf)
        cv.translate(-ZOOM_F[0], -ZOOM_F[1])
        # a gentle push-in as the section appears
        draw_engine(cv, t, clamp(k_eng), m, hl)
        cv.restore()
        if kr < 0.05:
            draw_labels(cv, t)
            draw_problem_width(cv, t)
            draw_key_width(cv, t)
    draw_chips(cv, t)
    draw_result(cv, t)
    draw_hud(cv, t)
    draw_stamps(cv, t)
    cv.restore()


# ================================================================== sound (synthesized here)
SR = 48000
SFX_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sfx")
# cross-plane V8 firing order 1-8-4-3-6-5-7-2, odd cylinders on the left bank -> per-bank uneven pulses (burble)
ORDER_BANK = [0, 1, 1, 0, 1, 0, 0, 1]


def _norm(x, pk=0.9):
    x = np.asarray(x, np.float64)
    x = x / (np.abs(x).max() + 1e-9) * pk
    n = int(0.005 * SR)
    x[:n] *= np.linspace(0, 1, n)
    x[-n:] *= np.linspace(1, 0, n)
    return x.astype(np.float32)


def _v8(dur, rpm0, rpm1=None, limiter_at=None, seed=3):
    from scipy import signal
    rpm1 = rpm0 if rpm1 is None else rpm1
    rng = np.random.default_rng(seed)
    N = int(dur * SR)
    tt = np.arange(N) / SR
    rpm = rpm0 + (rpm1 - rpm0) * np.clip(tt / max(1e-3, (limiter_at or dur)), 0, 1) ** 1.3
    ang = np.cumsum(rpm * 6.0 / SR)
    x = np.zeros(N)
    k = np.floor(ang / 90.0)
    idx = np.where(np.diff(k) > 0)[0] + 1
    for n_, j in enumerate(idx):
        if limiter_at is not None and tt[j] > limiter_at and (n_ // 6) % 2 == 1:
            continue                                     # limiter: cut groups of fires
        g = 1.0 if ORDER_BANK[n_ % 8] == 0 else 0.6
        tau = min(0.02, 0.5 * 60.0 / rpm[j] / 4.0)
        m = min(N - j, int(6 * tau * SR))
        e = np.exp(-np.arange(m) / (tau * SR))
        x[j:j + m] += g * rng.uniform(0.85, 1.1) * e * (0.7 + 0.3 * rng.standard_normal(m))
    b, a = signal.butter(2, [30 / (SR / 2), (420 if rpm1 < 2000 else 1800) / (SR / 2)], "band")
    x = signal.lfilter(b, a, x)
    env = np.clip(tt / 0.05, 0, 1) * np.clip((dur - tt) / 0.3, 0, 1)
    return _norm(x * env, 0.85)


def _chain(dur=0.7, seed=4):
    from scipy import signal
    rng = np.random.default_rng(seed)
    N = int(dur * SR)
    x = np.zeros(N)
    for c in rng.uniform(0, dur - 0.05, 14):
        j = int(c * SR)
        m = int(0.03 * SR)
        x[j:j + m] += rng.uniform(0.4, 1) * np.exp(-np.arange(m) / (0.005 * SR)) * rng.standard_normal(m)
    b, a = signal.butter(2, [1500 / (SR / 2), 9000 / (SR / 2)], "band")
    return _norm(signal.lfilter(b, a, x), 0.6)


def _tick_train(dur):
    """Valvetrain tick: a click each time the right-bank valve opens/closes during the slowed beat."""
    from scipy import signal
    rng = np.random.default_rng(8)
    N = int(dur * SR)
    x = np.zeros(N)
    t0 = T_HOW - 0.3
    prev = 0.0
    for i in range(N // 240):
        t = t0 + i * 240 / SR
        l = lift(1, psi_at(t))
        if (prev < 0.5 <= l) or (prev >= 0.5 > l):
            j = i * 240
            m = min(N - j, int(0.02 * SR))
            x[j:j + m] += np.exp(-np.arange(m) / (0.003 * SR)) * rng.standard_normal(m)
        prev = l
    b, a = signal.butter(2, [2000 / (SR / 2), 8000 / (SR / 2)], "band")
    return _norm(signal.lfilter(b, a, x), 0.5)


def _make_sfx():
    import soundfile as sf
    os.makedirs(SFX_DIR, exist_ok=True)
    clips = {"v8_idle": _v8(max(0.5, T_WHAT + 0.4), 780, seed=3),
             "chain": _chain(),
             "ticks": _tick_train(max(0.5, T_RE - T_HOW + 0.3)),
             "v8_rev": _v8(max(0.5, T_END - T_CATCH + 0.2), 1500, 6300, limiter_at=T_LIMITS + 0.2 - T_CATCH, seed=5)}
    for name, x in clips.items():
        sf.write(os.path.join(SFX_DIR, f"{name}.wav"), x, SR)


BEAT_ANCHOR = T_NEXT
MUSIC_START = T_WHAT


def sound():
    _make_sfx()
    sfx = [(0.02, "v8_idle", 0.45), (0.1, "chain", 0.35), (T_MIATA + 0.4, "clunk", 0.45),
           (T_ROVER - 0.12, "whoosh_up", 0.3), (T_ROVER + 0.4, "clunk", 0.45), (T_LEXUS - 0.12, "whoosh_up", 0.3),
           (T_LEXUS + 0.4, "clunk", 0.45), (T_ONEENG, "impact", 0.3), (T_WHAT, "whoosh_big", 0.4),
           (T_ROWS, "tick", 0.3), (T_WIDE, "tick", 0.3), (T_CAMS2, "tick", 0.3), (T_FOUR, "impact", 0.3),
           (T_OLD - 0.1, "whoosh_down", 0.3), (T_ONE, "impact", 0.3), (T_HOW - 0.3, "ticks", 0.5),
           (T_LOBE, "tick", 0.25), (T_PUSHROD, "tick", 0.25), (T_ROCKER, "tick", 0.25), (T_VALVE, "tick", 0.25),
           (T_RE, "whoosh_big", 0.35), (T_BIGGER, "tick", 0.3), (T_NOCAMS, "impact", 0.3), (T_NEXT, "whoosh_up", 0.3),
           (T_SIX, "impact_long", 0.38), (T_JUNK, "clunk", 0.4), (T_THOUS, "tick", 0.3),
           (T_CATCH - 0.05, "v8_rev", 0.5)]
    return {"build": (T_RE, T_KEY), "drop": (T_NEXT, T_OUTRO - 0.05), "sfx": sfx, "music_gain": 0.7}
