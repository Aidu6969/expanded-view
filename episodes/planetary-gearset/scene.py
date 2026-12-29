"""How planetary gears actually work: visuals + sound plan. Cues tied to narration words via F(line, word).

Scenes
  HOOK    (hook)        DUSK DRIVEWAY, side profile of a generic car (no badges). Console selector inset: lever P -> R
                        on "reverse", R lights red, reverse lamps glow, the car rolls backwards. Claim pills "NO GEAR
                        SLIDES" / "NOTHING UNMESHES". On "backwards?" the body x-rays: engine, transmission (glowing),
                        driveshaft. HOW? stamp.
  SECTION (what,problem) Camera dives into the transmission: long x-ray section (converter, case, three planetary
                        slices in constant mesh, clutch packs between). Chips 1ST..4TH + R light on "every gear",
                        "reverse"; CONSTANT MESH stamp on "never come apart".
  FACE    (parts..outro) One gearset FACE-ON (oblique depth): sun 30 T, three planets 18 T on a carrier, ring 66 T with
                        internal teeth. Real kinematics: S*ws + R*wr = (S+R)*wc, planet spin from the meshes, tooth
                        phases set so every mesh interlocks (research.md). States are blended linearly (a blend of two
                        valid states is still valid). Hold = red band / red lock; drive = yellow; output = green.
                        Speed tiles SUN / CARRIER / RING. Closing table: which part is held for each gear.
Audio: gear whine (pitch from sun speed), selector clunk, idle, synthesized here (ElevenLabs paused).
"""
import math
import os

import numpy as np
import skia

from ev import brand, current, look
from ev.current import tl
from ev.gfx import *

F, L = tl.find, tl.line
T_TOTAL = tl.total
T_END, T_TOPIC = current.t_end, current.t_topic
T_HOOK_OUT = current.hook_out
TAU = 2 * math.pi

# ================================================================== cue times
T_REV = F("hook", "reverse.")
T_SLIDES = F("hook", "slides,")
T_NOTHING = F("hook", "nothing")
T_UNMESH = F("hook", "unmeshes.")
T_HOWH = F("hook", "how")
T_BACK = F("hook", "backwards?")
T_WHAT = L("what")["start"]
T_PLAN = F("what", "planetary")
T_PROB = L("problem")["start"]
T_EVERY = F("problem", "every")
T_REVP = F("problem", "reverse,")
T_GEARSETS = F("problem", "gearsets")
T_NEVER = F("problem", "never")
T_APART = F("problem", "apart.")
T_PARTS = L("parts")["start"]
T_SUN = F("parts", "sun")
T_MIDDLE = F("parts", "middle.")
T_PLANET = F("parts", "Planet")
T_ROLL = F("parts", "roll")
T_CARRIER = F("parts", "carrier,")
T_RING = F("parts", "ring")
T_TEETH = F("parts", "teeth")
T_INSIDE = F("parts", "inside.")
T_RULE = L("rule")["start"]
T_DRIVE = F("rule", "Drive")
T_HOLD = F("rule", "hold")
T_THIRD = F("rule", "third")
T_OUTPUT = F("rule", "output.")
T_LOW = L("low")["start"]
T_HOLD_R = F("low", "ring")
T_DRIVE_S = F("low", "drive")
T_SUN_L = F("low", "sun.")
T_WALK = F("low", "walk")
T_DRAG = F("low", "drag")
T_SLOWLY = F("low", "slowly.")
T_LOWG = F("low", "low")
T_TORQUE = F("low", "torque.")
T_RE = L("rehook")["start"]
T_HOLD_RE = F("rehook", "hold")
T_CARR_RE = F("rehook", "carrier")
T_KEY = L("key")["start"]
T_TRAVEL = F("key", "travel.")
T_SPIN = F("key", "spin")
T_PLACE = F("key", "place,")
T_PUSHED = F("key", "pushed")
T_OTHER = F("key", "other")
T_REVK = F("key", "reverse.")
T_DIR = L("direct")["start"]
T_LOCK = F("direct", "Lock")
T_TWO = F("direct", "two")
T_TOGETHER = F("direct", "together,")
T_WHOLE = F("direct", "whole")
T_BLOCK = F("direct", "block.")
T_DIRECT = F("direct", "Direct")
T_OUTRO = L("outro")["start"]
T_CLUTCH = F("outro", "Clutches")
T_BANDS = F("outro", "bands")
T_CHOOSE = F("outro", "choose")

S_HOOK = (0.0, T_PLAN + 0.6)
S_SEC = (T_PLAN - 0.3, T_PARTS + 0.6)
S_FACE = (T_PARTS + 0.0, T_END + 0.8)


def appear(t, t0, d=0.35):
    return eout(lin(t, t0 - 0.12, t0 + d))


C_STEEL = hx("#b3bccb")
C_GEAR = hx("#c3cbd7")
C_RINGC = hx("#9aa6b8")
C_CARR = hx("#3a7fa6")
C_TYRE = hx("#16191f")

# ================================================================== planetary geometry + kinematics
NS, NP, NR = 30, 18, 66
MOD = 8.0
RS, RP, RR = MOD * NS / 2, MOD * NP / 2, MOD * NR / 2       # 120, 72, 264 px pitch radii
RC = RS + RP                                              # 192 carrier (planet centre) radius
R_OUT = RR + 34.0
HT = 7.0                                                  # tooth half-height
GW = 46.0                                                 # gear width (depth)
CX, CY = 540.0, 830.0
BETA = [-math.pi / 2 + k * TAU / 3 for k in range(3)]     # planet positions on the carrier (top, lower right, left)


def st_build(t):
    """parts beat: sun held, carrier turns slowly, ring free -> (ws, wc, wr)."""
    k = appear(t, T_ROLL, 0.6) * (1 - ease(lin(t, T_INSIDE, T_RULE + 0.3)))
    wc = 0.55 * k
    return np.array([0.0, wc, (NS + NR) / NR * wc])


def st_low(t):
    k = appear(t, T_SUN_L - 0.1, 0.7) * (1 - ease(lin(t, T_RE, T_HOLD_RE + 0.2)))
    ws = 1.9 * k
    return np.array([ws, NS / (NS + NR) * ws, 0.0])


def st_rev(t):
    k = appear(t, T_KEY + 0.15, 0.7) * (1 - ease(lin(t, T_LOCK - 0.3, T_LOCK + 0.2)))
    ws = 1.9 * k
    return np.array([ws, 0.0, -NS / NR * ws])


def st_dir(t):
    k = appear(t, T_TOGETHER - 0.1, 0.7) * (1 - 0.5 * ease(lin(t, T_OUTRO, T_CLUTCH + 0.4)))
    k *= 1 - ease(lin(t, T_END + 0.2, T_END + 1.0))
    return np.array([1.3 * k, 1.3 * k, 1.3 * k])


def speeds(t):
    return st_build(t) + st_low(t) + st_rev(t) + st_dir(t)


def _sim():
    ts = np.arange(0, T_TOTAL + 1.0, 1 / 120)
    w = np.array([speeds(x) for x in ts])
    ang = np.concatenate([np.zeros((1, 3)), np.cumsum((w[1:] + w[:-1]) / 2 * np.diff(ts)[:, None], 0)])
    return ts, ang


_TS, _ANG = _sim()
# sanity: the Willis relation holds for every sample
assert np.allclose(NS * _ANG[:, 0] + NR * _ANG[:, 2], (NS + NR) * _ANG[:, 1], atol=1e-6)


def kin(t):
    ws, wc, wr = speeds(t)
    a = np.array([np.interp(t, _TS, _ANG[:, i]) for i in range(3)])
    th_s, th_c, th_r = a
    phi = NR / NP * (th_r - th_c)          # planet spin relative to the carrier (= -S/P (th_s - th_c))
    return {"ws": ws, "wc": wc, "wr": wr, "s": th_s, "c": th_c, "r": th_r, "phi": phi}


# ================================================================== gear profiles
def gear_ext(cx, cy, r, n, rot, h=HT):
    pts = []
    da = TAU / n
    for j in range(n):
        a = rot + TAU * j / n
        for f, rr in ((-0.5, r - h), (-0.3, r - h), (-0.15, r + h), (0.15, r + h), (0.3, r - h)):
            pts.append((cx + rr * math.cos(a + f * da), cy + rr * math.sin(a + f * da)))
    return np.array(pts)


def gear_int(cx, cy, r, n, rot, h=HT):
    pts = []
    da = TAU / n
    for j in range(n):
        a = rot + TAU * j / n
        for f, rr in ((-0.5, r + h), (-0.3, r + h), (-0.15, r - h), (0.15, r - h), (0.3, r + h)):
            pts.append((cx + rr * math.cos(a + f * da), cy + rr * math.sin(a + f * da)))
    return np.array(pts)


def circ(cx, cy, r, n=96):
    a = np.linspace(0, TAU, n, endpoint=False)
    return np.stack([cx + r * np.cos(a), cy + r * np.sin(a)], 1)


# ================================================================== the face-on gearset
def fpj(sc=1.0, ox=CX, oy=CY):
    """World coords are absolute px; world (CX, CY) lands on screen (ox, oy)."""
    return Proj(ox - sc * CX, oy - sc * CY, sc, dx=0.30, dy=-0.26)


def held_k(t):
    """(ring_held, carrier_held, locked_two) 0..1"""
    ring = appear(t, T_HOLD_R - 0.1, 0.4) * (1 - ease(lin(t, T_HOLD_RE - 0.1, T_HOLD_RE + 0.4)))
    carr = appear(t, T_CARR_RE - 0.1, 0.4) * (1 - ease(lin(t, T_LOCK - 0.2, T_LOCK + 0.3)))
    lock = appear(t, T_TWO - 0.1, 0.5) * (1 - ease(lin(t, T_END - 0.2, T_END + 0.5)))
    return ring, carr, lock


def drive_k(t):
    return appear(t, T_DRIVE_S, 0.4) * (1 - ease(lin(t, T_LOCK - 0.2, T_LOCK + 0.3)))


def out_k(t):
    """which part is the output: (carrier in low, ring in reverse)"""
    c = appear(t, T_DRAG - 0.1, 0.4) * (1 - ease(lin(t, T_RE, T_RE + 0.4)))
    r = appear(t, T_PUSHED - 0.1, 0.4) * (1 - ease(lin(t, T_LOCK - 0.2, T_LOCK + 0.3)))
    return c, r


def rim_of(base, held, drive, out, lock):
    c, a = None, 0.0
    for cc, k in ((YEL, drive), (GREEN, out), (RED, held), (GREEN, lock)):
        if k > a:
            c, a = cc, k
    return c, a


def draw_ring_back(cv, pj, K, a, tint):
    off = np.array([pj.D[0], pj.D[1]]) * GW * pj.s
    o = pj(CX, CY, 0.0)
    rr = R_OUT * pj.s
    # side band: back disc + connecting hull
    cv.drawCircle(o[0] + off[0], o[1] + off[1], rr, paint(shade(mix(C_RINGC, RED, 0.35 * tint), 0.45), a=a))
    d = off / (np.linalg.norm(off) + 1e-9)
    nrm = np.array([-d[1], d[0]])
    quad = np.array([o + nrm * rr, o + nrm * rr + off, o - nrm * rr + off, o - nrm * rr])
    cv.drawPath(poly_path(quad), paint(shade(mix(C_RINGC, RED, 0.35 * tint), 0.55), a=a))
    # inner wall seen through the hole (darker)
    inner = pj.pts(gear_int(CX, CY, RR, NR, K["r"]), GW)
    cv.drawPath(poly_path(inner), paint(hx("#0d1422"), a=a))


def draw_ring_front(cv, pj, K, a, tint, rim, rim_a, glow=0.0):
    outer = pj.pts(circ(CX, CY, R_OUT, 120), 0.0)
    inner = pj.pts(gear_int(CX, CY, RR, NR, K["r"]), 0.0)
    pth = poly_path(outer)
    pth.addPath(poly_path(inner))
    pth.setFillType(skia.PathFillType.kEvenOdd)
    base = mix(C_RINGC, hx("#e07a7a"), 0.45 * tint)
    p = skia.Paint(AntiAlias=True)
    xs, ys = outer[:, 0], outer[:, 1]
    p.setShader(lin_grad((xs.min(), ys.min()), (xs.min() + (xs.max() - xs.min()) * 0.4, ys.max()),
                         [shade(base, 1.2), shade(base, 0.9), shade(base, 0.6)], [0, 0.45, 1]))
    p.setAlphaf(a)
    cv.drawPath(pth, p)
    cv.drawPath(poly_path(inner), paint(shade(base, 0.3), a=a, stroke=1.8 * pj.s))
    cv.drawPath(poly_path(outer), paint(shade(base, 0.3), a=a, stroke=1.8 * pj.s))
    # rotation marks on the face (so the ring's motion reads)
    for j in range(6):
        th = K["r"] + j * TAU / 6 + TAU / 12
        r0, r1 = RR + 14, R_OUT - 8
        P = pj(np.array([CX + r0 * math.cos(th), CX + r1 * math.cos(th)]),
               np.array([CY + r0 * math.sin(th), CY + r1 * math.sin(th)]), 0.0)
        cv.drawLine(*P[0], *P[1], paint(shade(base, 0.55), a=0.8 * a, stroke=5 * pj.s))
    if rim is not None and rim_a > 0:
        cv.drawPath(poly_path(outer), paint(rim, a=0.5 * rim_a * a, stroke=9 * pj.s, blur=8 * pj.s))
        cv.drawPath(poly_path(outer), paint(rim, a=rim_a * a, stroke=3.2 * pj.s))
        cv.drawPath(poly_path(inner), paint(rim, a=0.8 * rim_a * a, stroke=2.2 * pj.s))


def carrier_prof(th_c):
    pts = []
    for k in range(3):
        b = th_c + BETA[k]
        for f in np.linspace(-1.0, 1.0, 14):
            a = b + f * 0.62
            rr = RC + 44 * math.cos(f * math.pi / 2) ** 0.6
            pts.append((CX + rr * math.cos(a), CY + rr * math.sin(a)))
        for f in np.linspace(0.62, TAU / 3 - 0.62, 10):
            a = b + f
            pts.append((CX + (RC - 40) * math.cos(a), CY + (RC - 40) * math.sin(a)))
    return np.array(pts)


def draw_gear(cv, pj, prof, cx, cy, base, rim, rim_a, a, marks_ang=None, r_marks=None, z0=4.0):
    if a <= 0:
        return
    extrude(cv, pj, prof, z0, z0 + GW - 8, base, alpha=a, rim=rim if rim_a > 0.05 else None,
            rim_w=2.6, rim_glow=rim_a)
    if marks_ang is not None:
        c = pj(cx, cy, z0)
        for k in range(3):
            th = marks_ang + k * TAU / 3
            p0 = pj(cx + 14 * math.cos(th), cy + 14 * math.sin(th), z0)
            p1 = pj(cx + r_marks * math.cos(th), cy + r_marks * math.sin(th), z0)
            cv.drawLine(*p0, *p1, paint(shade(base, 0.6), a=0.7 * a, stroke=4 * pj.s))
        cv.drawCircle(c[0], c[1], 11 * pj.s, paint(shade(base, 0.45), a=a))


def arc_arrow(cv, pj, r, a0, a1, c, a, w=7, head=20, z=0.0, cx=CX, cy=CY):
    """Curved arrow on the face plane from angle a0 to a1 (direction of a1 - a0)."""
    if a <= 0 or abs(a1 - a0) < 1e-3:
        return
    th = np.linspace(a0, a1, 40)
    P = pj(cx + r * np.cos(th), cy + r * np.sin(th), z)
    pth = skia.Path()
    pth.moveTo(*P[0])
    for q in P[1:]:
        pth.lineTo(*q)
    cv.drawPath(pth, paint(c, a=a, stroke=w * pj.s, cap=skia.Paint.kRound_Cap))
    d = P[-1] - P[-3]
    d = d / (np.linalg.norm(d) + 1e-9)
    n = np.array([-d[1], d[0]])
    tip = P[-1] + d * head * 0.6 * pj.s
    hp = poly_path(np.array([tip, P[-1] - d * head * 0.4 * pj.s + n * head * 0.55 * pj.s,
                             P[-1] - d * head * 0.4 * pj.s - n * head * 0.55 * pj.s]))
    cv.drawPath(hp, paint(c, a=a))


def lock_icon(cv, x, y, s, c, a):
    if a <= 0:
        return
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - 16 * s, y - 4 * s, 32 * s, 26 * s), 5 * s, 5 * s),
                 paint(c, a=a))
    pth = skia.Path()
    pth.addArc(skia.Rect.MakeXYWH(x - 11 * s, y - 20 * s, 22 * s, 30 * s), 180, 180)
    cv.drawPath(pth, paint(c, a=a, stroke=5 * s))
    cv.drawCircle(x, y + 8 * s, 4 * s, paint(hx("#0b111c"), a=a))


def draw_band(cv, pj, k, t):
    """Brake band wrapped round the ring (held = red), anchored at the top."""
    if k <= 0:
        return
    o = pj(CX, CY, GW * 0.5)
    r = (R_OUT + 12) * pj.s
    sweep = 330 * eout(k)
    rect = skia.Rect.MakeLTRB(o[0] - r, o[1] - r, o[0] + r, o[1] + r)
    pth = skia.Path()
    pth.addArc(rect, -90 + 15, sweep)
    cv.drawPath(pth, paint(RED, a=0.35 * k, stroke=26 * pj.s, blur=10 * pj.s))
    cv.drawPath(pth, paint(hx("#5a1616"), a=k, stroke=18 * pj.s))
    cv.drawPath(pth, paint(RED, a=k, stroke=3 * pj.s))
    # anchor block to the case
    ax, ay = o[0], o[1] - r
    cv.drawRect(skia.Rect.MakeXYWH(ax - 20 * pj.s, ay - 34 * pj.s, 40 * pj.s, 30 * pj.s), paint(hx("#2a3242"), a=k))
    cv.drawRect(skia.Rect.MakeXYWH(ax - 20 * pj.s, ay - 34 * pj.s, 40 * pj.s, 30 * pj.s), paint(RED, a=k, stroke=2))
    for i in range(4):
        xx = ax - 30 * pj.s + i * 18 * pj.s
        cv.drawLine(xx, ay - 34 * pj.s, xx + 12 * pj.s, ay - 48 * pj.s, paint(MUTED, a=k, stroke=2.5))


def draw_face(cv, t, a):
    if a <= 0:
        return
    K = kin(t)
    endk = current.ending_k(t)
    dim = 1 - 0.75 * appear(t, T_CLUTCH - 0.1, 0.5)
    a = a * (1 - endk)
    if a <= 0:
        return
    intro = ease(lin(t, T_PARTS - 0.2, T_PARTS + 0.5))
    sc = 0.55 + 0.45 * intro
    pj = fpj(sc, CX, CY + (1 - intro) * 40)
    ring_h, carr_h, lock = held_k(t)
    drv = drive_k(t)
    out_c, out_r = out_k(t)
    ka_sun = appear(t, T_SUN, 0.4)
    ka_pl = appear(t, T_PLANET, 0.4)
    ka_car = appear(t, T_CARRIER, 0.4)
    ka_ring = appear(t, T_RING, 0.45)
    ga = a * dim
    cv.saveLayerAlpha(None, int(255 * clamp(ga)))
    # 1. ring back (furthest)
    if ka_ring > 0:
        draw_ring_back(cv, pj, K, ka_ring, ring_h)
    # 2. carrier back plate
    if ka_car > 0:
        base = mix(C_CARR, hx("#c04848"), 0.6 * carr_h)
        rim, ra = rim_of(base, carr_h, 0, out_c, lock)
        extrude(cv, pj, carrier_prof(K["c"]), GW - 2, GW + 12, base, alpha=ka_car,
                rim=rim if ra > 0.05 else None, rim_w=2.6, rim_glow=ra)
        # output hub mark on the plate (behind the sun): carrier rotation tick
        for k in range(3):
            th = K["c"] + BETA[k] + math.pi / 3
            p = pj(CX + (RC - 18) * math.cos(th), CY + (RC - 18) * math.sin(th), GW - 2)
            cv.drawCircle(p[0], p[1], 7 * pj.s, paint(shade(base, 0.6), a=ka_car))
    # 3. planets
    if ka_pl > 0:
        for k in range(3):
            b = K["c"] + BETA[k]
            px, py = CX + RC * math.cos(b), CY + RC * math.sin(b)
            rot = b + K["phi"] + math.pi + math.pi / NP
            spin_hl = appear(t, T_SPIN - 0.1, 0.3) * (1 - ease(lin(t, T_PUSHED + 0.3, T_PUSHED + 0.8)))
            rim, ra = (CYAN, 0.6 * spin_hl) if spin_hl > 0 else (None, 0)
            ka = ka_pl * eout(lin(t, T_PLANET - 0.1 + 0.12 * k, T_PLANET + 0.35 + 0.12 * k))
            draw_gear(cv, pj, gear_ext(px, py, RP, NP, rot), px, py, C_GEAR, rim, ra, ka,
                      marks_ang=rot, r_marks=RP - 18)
            # planet pin (part of the carrier)
            if ka_car > 0:
                pc = pj(px, py, 4.0)
                base = mix(C_CARR, hx("#c04848"), 0.6 * carr_h)
                cv.drawCircle(pc[0], pc[1], 17 * pj.s, paint(shade(base, 1.15), a=ka_car))
                cv.drawCircle(pc[0], pc[1], 17 * pj.s, paint(shade(base, 0.4), a=ka_car, stroke=2))
                if carr_h > 0:
                    lock_icon(cv, pc[0], pc[1] - 6 * pj.s, 0.7 * pj.s, RED, carr_h * ka_car)
    # 4. sun
    if ka_sun > 0:
        rim, ra = rim_of(C_GEAR, 0, drv, 0, lock)
        draw_gear(cv, pj, gear_ext(CX, CY, RS, NS, K["s"]), CX, CY, C_GEAR, rim, ra, ka_sun,
                  marks_ang=K["s"], r_marks=RS - 22)
        c = pj(CX, CY, 4.0)
        cv.drawCircle(c[0], c[1], 26 * pj.s, paint(hx("#2a3242"), a=ka_sun))
        cv.drawCircle(c[0], c[1], 26 * pj.s, paint(YEL if drv > 0.3 else MUTED, a=ka_sun, stroke=3))
    # 5. ring front face (nearest)
    if ka_ring > 0:
        rim, ra = rim_of(C_RINGC, ring_h, 0, out_r, lock)
        draw_ring_front(cv, pj, K, ka_ring, ring_h, rim, ra)
        th_hl = appear(t, T_TEETH - 0.1, 0.3) * (1 - ease(lin(t, T_RULE, T_RULE + 0.4)))
        if th_hl > 0:
            inner = pj.pts(gear_int(CX, CY, RR, NR, K["r"]), 0.0)
            cv.drawPath(poly_path(inner), paint(YEL, a=th_hl, stroke=3.5 * pj.s))
            cv.drawPath(poly_path(inner), paint(YEL, a=0.4 * th_hl, stroke=10 * pj.s, blur=6))
    draw_band(cv, pj, ring_h * ka_ring, t)
    # direct drive: sun + carrier locked together (green link)
    if lock > 0:
        c = pj(CX, CY, 0.0)
        for k in range(3):
            b = K["c"] + BETA[k]
            p = pj(CX + RC * math.cos(b), CY + RC * math.sin(b), 0.0)
            q0 = c + (p - c) * 0.16
            q1 = c + (p - c) * eout(lin(t, T_TWO - 0.1, T_TOGETHER + 0.2)) * 0.9
            cv.drawLine(*q0, *q1, paint(GREEN, a=0.45 * lock, stroke=18 * pj.s, blur=6))
            cv.drawLine(*q0, *q1, paint(GREEN, a=lock, stroke=6 * pj.s, cap=skia.Paint.kRound_Cap))
        cv.drawCircle(c[0], c[1], 30 * pj.s, paint(GREEN, a=lock, stroke=5 * pj.s))
        blk = appear(t, T_WHOLE, 0.4) * (1 - ease(lin(t, T_OUTRO, T_OUTRO + 0.6)))
        if blk > 0:
            o = pj(CX, CY, 0)
            cv.drawCircle(o[0], o[1], (R_OUT + 6) * pj.s, paint(GREEN, a=0.6 * blk, stroke=12, blur=10))
            cv.drawCircle(o[0], o[1], (R_OUT + 6) * pj.s, paint(GREEN, a=blk, stroke=4))
    # motion arrows
    ak = 1.0
    sa = drv * ak
    arc_arrow(cv, pj, RS - 50, K["s"] + 0.2, K["s"] + 1.6, YEL, sa * (1 - lock), w=7, head=22)
    if out_c > 0:   # carrier output: slow green arrow outside the planets
        arc_arrow(cv, pj, RC, K["c"] + 0.3 - math.pi / 2 + math.pi / 3, K["c"] - math.pi / 2 + math.pi / 3 + 1.0,
                  GREEN, out_c, w=8, head=24)
    if out_r > 0:   # ring turning the other way: red arrow outside the ring
        arc_arrow(cv, pj, R_OUT + 32, K["r"] - 0.6 + math.pi / 2, K["r"] - 1.9 + math.pi / 2, RED, out_r, w=9, head=28)
    if t > T_SPIN - 0.2 and t < T_PUSHED + 0.9:
        sk = win(t, T_SPIN - 0.1, T_PUSHED + 0.8, 0.25, 0.3)
        for k in range(3):
            b = BETA[k]
            px, py = CX + RC * math.cos(b), CY + RC * math.sin(b)
            # planets spin opposite to the sun
            arc_arrow(cv, pj, RP + 18, -K["phi"] * 0 + K["phi"] + 0.6, K["phi"] - 0.9, CYAN, sk, w=5, head=16,
                      cx=px, cy=py)
    if t > T_WALK - 0.2 and t < T_RE + 0.5:   # dashed orbit of the planets when they walk round in low
        wk = win(t, T_WALK - 0.1, T_RE + 0.3, 0.3, 0.3)
        o = pj(CX, CY, 4.0)
        pth = skia.Path()
        pth.addCircle(o[0], o[1], RC * pj.s)
        p = paint(GREEN, a=0.6 * wk, stroke=3)
        p.setPathEffect(skia.DashPathEffect.Make([16, 12], (t * 30) % 28))
        cv.drawPath(pth, p)
    cv.restore()
    # ---- labels (parts beat)
    o = pj(CX, CY, 0)
    brand.label(cv, t, "SUN GEAR", tuple(pj(CX + 40, CY - 60, 0)), (620, 470), YEL, T_SUN - 0.05, T_RULE)
    b0 = K["c"] + BETA[2]
    brand.label(cv, t, "PLANET GEARS", tuple(pj(CX + RC * math.cos(b0), CY + RC * math.sin(b0) - 40, 0)),
                (70, 470), CYAN, T_PLANET - 0.05, T_RULE)
    b1 = K["c"] + BETA[1] + math.pi / 3
    brand.label(cv, t, "CARRIER", tuple(pj(CX + (RC - 18) * math.cos(b1), CY + (RC - 18) * math.sin(b1), GW)),
                (650, 1215), CYAN, T_CARRIER - 0.05, T_RULE)
    brand.label(cv, t, "RING GEAR", tuple(pj(CX - R_OUT * 0.7, CY + R_OUT * 0.72, 0)), (70, 1215), RED,
                T_RING - 0.05, T_RULE)
    # held labels in the demos
    brand.label(cv, t, "BAND HOLDS THE RING", tuple(pj(CX, CY - R_OUT - 40, GW * 0.5)), (70, 470), RED,
                T_HOLD_R - 0.05, T_HOLD_RE + 0.2)
    brand.label(cv, t, "CARRIER HELD", tuple(pj(CX + RC * math.cos(BETA[0]), CY + RC * math.sin(BETA[0]), 0)),
                (70, 470), RED, T_CARR_RE, T_LOCK - 0.1)
    brand.label(cv, t, "SUN + CARRIER LOCKED", tuple(pj(CX + RC * math.cos(K["c"] + BETA[1]) * 0.5,
                                                        CY + RC * math.sin(K["c"] + BETA[1]) * 0.5, 0)),
                (70, 470), GREEN, T_TOGETHER - 0.1, T_OUTRO + 0.2)


# ================================================================== speed tiles + rule chips + readout
def pct(w, ws_ref):
    return int(round(100 * w / ws_ref)) if abs(ws_ref) > 1e-6 else 0


def draw_tiles(cv, t):
    k = win(t, T_SUN_L - 0.2, T_CLUTCH, 0.35, 0.3) * (1 - current.ending_k(t))
    if k <= 0:
        return
    # show the steady-state value of the active demo (not the ramps)
    if t < T_RE + 0.2:
        vals, mode = (100, 31, 0), "low"
    elif t < T_LOCK - 0.1:
        vals, mode = (100, 0, -45), "rev"
    else:
        vals, mode = (100, 100, 100), "dir"
    if T_RE - 0.1 < t < T_KEY + 0.2:
        vals = (0, 0, 0) if t > T_HOLD_RE else vals
    held = {"low": 2, "rev": 1, "dir": None}[mode]
    outi = {"low": 1, "rev": 2, "dir": None}[mode]
    names = ["SUN", "CARRIER", "RING"]
    x0, wt, gap, y = 110, 270, 20, 1248
    for i in range(3):
        x = x0 + i * (wt + gap)
        c = MUTED if vals[i] == 0 and i != held else YEL if i == 0 else (RED if i == held else (GREEN if i == outi else (GREEN if mode == "dir" else CYAN)))
        rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, wt, 104), 16, 16)
        cv.drawRRect(rr, paint(hx("#0b111c"), a=0.92 * k))
        cv.drawRRect(rr, paint(c, a=k, stroke=3))
        draw_text(cv, names[i], x + 18, y + 34, font("inter_xb", 24), MUTED, a=k, tracking=2)
        v = vals[i]
        txt = "HELD" if (i == held and v == 0) else f"{v:+d}%" if v < 0 else f"{v}%"
        draw_text(cv, txt, x + 18, y + 86, font("inter_blk", 46), INK if v >= 0 else RED, a=k)
        if v != 0:
            # direction glyph: curved arrow, flipped for negative
            gx, gy = x + wt - 48, y + 62
            sgn = 1 if v > 0 else -1
            th = np.linspace(-2.2, 0.6, 20) * sgn
            P = np.stack([gx + 22 * np.cos(th), gy + 22 * np.sin(th)], 1)
            pth = skia.Path()
            pth.moveTo(*P[0])
            for q in P[1:]:
                pth.lineTo(*q)
            cv.drawPath(pth, paint(c, a=k, stroke=5, cap=skia.Paint.kRound_Cap))
            d = P[-1] - P[-2]
            d /= np.linalg.norm(d) + 1e-9
            n = np.array([-d[1], d[0]])
            cv.drawPath(poly_path(np.array([P[-1] + d * 10, P[-1] - d * 4 + n * 9, P[-1] - d * 4 - n * 9])),
                        paint(c, a=k))
        elif i == held:
            lock_icon(cv, x + wt - 48, y + 52, 0.9, c, k)
    draw_text(cv, "SPEED VS THE SUN", 540, y - 16, font("inter_sb", 20), MUTED, a=k, align="center", tracking=3)


def draw_rule(cv, t):
    k = win(t, T_DRIVE - 0.2, T_HOLD_R + 0.2, 0.3, 0.3) * (1 - current.ending_k(t))
    if k <= 0:
        return
    items = [("DRIVE ONE", YEL, T_DRIVE), ("HOLD ONE", RED, T_HOLD), ("THIRD = OUTPUT", GREEN, T_OUTPUT - 0.25)]
    f = font("inter_blk", 34)
    ws = [text_w(s, f, 2) + 60 for s, _, _ in items]
    x = (W - (sum(ws) + 20 * 2)) / 2
    for (s, c, t0), w in zip(items, ws):
        kk = k * eback(lin(t, t0 - 0.1, t0 + 0.25))
        if kk > 0:
            rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, 1265, w, 70), 35, 35)
            cv.drawRRect(rr, paint(hx("#0b111c"), a=0.92 * clamp(kk)))
            cv.drawRRect(rr, paint(c, a=clamp(kk), stroke=3.5))
            draw_text(cv, s, x + w / 2, 1312, f, INK, a=clamp(kk), align="center", tracking=2)
        x += w + 20


def draw_readout(cv, t):
    k_low = win(t, T_LOWG - 0.2, T_RE + 0.2, 0.3, 0.3)
    k_rev = win(t, T_REVK - 0.6, T_LOCK, 0.3, 0.3)
    k_dir = win(t, T_DIRECT - 0.3, T_CLUTCH, 0.3, 0.3)
    brand.readout(cv, k_low, "3.2 : 1", "SUN TURNS PER CARRIER TURN")
    brand.readout(cv, k_rev, "-2.2 : 1", "SUN TURNS PER RING TURN")
    brand.readout(cv, k_dir, "1 : 1", "EVERYTHING TOGETHER")
    na = win(t, T_SUN_L, T_CLUTCH, 0.3, 0.3)
    brand.note(cv, "ANIMATION SLOWED", 0.9 * na)


def draw_stamps(cv, t):
    c = (540, 452)
    brand.stamp(cv, t, "LOW GEAR", T_LOWG - 0.1, dur=T_RE - T_LOWG + 0.2, center=c, color=GREEN, bg=hx("#06281a"))
    brand.stamp(cv, t, "?", T_CARR_RE - 0.1, dur=T_KEY - T_CARR_RE + 0.3, center=c, color=YEL, bg=hx("#2a2405"))
    brand.stamp(cv, t, "REVERSE", T_REVK - 0.1, dur=T_DIR - T_REVK + 0.25, center=c)
    brand.stamp(cv, t, "DIRECT DRIVE", T_DIRECT - 0.1, dur=T_OUTRO - T_DIRECT + 0.3, center=c, color=GREEN,
                bg=hx("#06281a"))


def draw_table(cv, t):
    k = win(t, T_CLUTCH - 0.1, T_END + 0.1, 0.35, 0.3) * (1 - current.ending_k(t))
    if k <= 0:
        return
    rows = [("LOW", "HOLD THE RING", GREEN), ("REVERSE", "HOLD THE CARRIER", RED), ("DIRECT", "LOCK ANY TWO", GREEN)]
    f1, f2 = font("inter_blk", 40), font("inter_xb", 34)
    for i, (a, b, c) in enumerate(rows):
        kk = k * eout(lin(t, T_CLUTCH - 0.1 + 0.18 * i, T_CLUTCH + 0.3 + 0.18 * i))
        y = 640 + 150 * i
        rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(110, y, 860 - 110 + 0, 112), 20, 20)
        cv.drawRRect(rr, paint(hx("#0b111c"), a=0.94 * kk))
        cv.drawRRect(rr, paint(c, a=kk, stroke=3))
        draw_text(cv, a, 150, y + 72, f1, c, a=kk, tracking=3)
        draw_text(cv, b, 830, y + 70, f2, INK, a=kk, align="right", tracking=1.5)
    brand.chips(cv, k * appear(t, T_CLUTCH, 0.3), 1140, [("CLUTCHES", appear(t, T_CLUTCH + 0.2, 0.3)),
                                                         ("BANDS", appear(t, T_BANDS, 0.3))], center=True)


# ================================================================== HOOK: dusk driveway, side profile
ROAD_Y = 1150.0
CS = 1.22
WR = 64 * CS
CAR = np.array([[-300, -18], [-298, -70], [-270, -96], [-150, -104], [-95, -158], [-20, -170], [80, -168],
                [150, -112], [262, -98], [300, -70], [304, -18], [270, 0], [-270, 0]], float) * CS
GLASS = np.array([[-140, -108], [-90, -152], [-24, -162], [70, -160], [130, -112]], float) * CS
W_REAR, W_FRONT = -190.0 * CS, 182.0 * CS
TRANS_U = (40.0 * CS, -40.0 * CS)       # transmission centre in car coords (behind the engine)


def car_x(t):
    """Car rolls backwards (to the left) once it's in reverse."""
    k = lin(t, T_SLIDES - 0.3, T_WHAT + 1.0)
    return 560.0 - 150.0 * k ** 1.6


def draw_drive(cv):
    p = skia.Paint()
    p.setShader(lin_grad((0, 150), (0, ROAD_Y), [hx("#0a1020"), hx("#1d2340"), hx("#5a3a52")], [0, 0.6, 1]))
    cv.drawRect(skia.Rect.MakeLTRB(0, 0, W, ROAD_Y), p)
    look.bloom(cv, 860, ROAD_Y - 120, 70, hx("#ff9a5a"), a=0.25)
    # house wall + garage door at the left, hedge at the right
    cv.drawRect(skia.Rect.MakeLTRB(-10, 640, 330, ROAD_Y), paint(hx("#141a2a")))
    cv.drawRect(skia.Rect.MakeLTRB(30, 760, 300, ROAD_Y), paint(hx("#1c2438")))
    for i in range(6):
        cv.drawLine(30, 790 + i * 60, 300, 790 + i * 60, paint(hx("#2a3450"), stroke=3))
    look.bloom(cv, 318, 720, 10, hx("#ffd99a"), a=0.9)
    cv.drawPath(poly_path(np.array([[-10, 640], [165, 520], [345, 640]])), paint(hx("#101626")))
    cv.drawRect(skia.Rect.MakeLTRB(330, 1040, 1090, ROAD_Y), paint(hx("#0e1a18")))
    for i in range(14):
        cv.drawCircle(350 + i * 56, 1040, 34, paint(hx("#10201c")))
    g = skia.Paint()
    g.setShader(lin_grad((0, ROAD_Y), (0, 1500), [hx("#3a3f4c"), hx("#1a1e27"), hx("#0c0f15")]))
    cv.drawRect(skia.Rect.MakeLTRB(0, ROAD_Y, W, 1600), g)
    for i in range(5):
        y = ROAD_Y + 40 + i * i * 22
        cv.drawLine(0, y, W, y, paint(hx("#4a5060"), a=0.25, stroke=2))


def draw_wheel(cv, cx, cy, ang, xray):
    cv.drawCircle(cx, cy, WR, paint(C_TYRE))
    cv.drawCircle(cx, cy, WR, paint(hx("#3a4252"), stroke=2))
    cv.drawCircle(cx, cy, WR * 0.66, paint(hx("#7d8796"), a=1 - 0.7 * xray))
    for j in range(5):
        th = ang + j * TAU / 5
        cv.drawLine(cx + 8 * math.cos(th), cy + 8 * math.sin(th), cx + WR * 0.62 * math.cos(th),
                    cy + WR * 0.62 * math.sin(th), paint(hx("#2b3240"), a=1 - 0.7 * xray, stroke=7))


def draw_car(cv, t, x, xray):
    y = ROAD_Y
    rev_on = appear(t, T_REV + 0.1, 0.3)
    look.soft_shadow(cv, x, y + 6, 760, 30, a=0.6)
    body = CAR + np.array([x, y - WR + 8])
    cv.drawPath(poly_path(body), paint(hx("#5a2f3a"), a=1 - 0.65 * xray))
    cv.drawPath(poly_path(body), paint(hx("#d68a9a") if xray < 0.5 else CYAN, a=0.7, stroke=2.5))
    gl = GLASS + np.array([x, y - WR + 8])
    gp = skia.Paint(AntiAlias=True)
    gp.setShader(lin_grad((x, y - 280), (x, y - 180), [hx("#6f95c4"), hx("#0f1a2b")]))
    gp.setAlphaf(1 - 0.6 * xray)
    cv.drawPath(poly_path(gl), gp)
    by = y - WR + 8
    cv.drawLine(x - 30 * CS, by - 92 * CS, x - 30 * CS, by - 8 * CS, paint(hx("#2a1820"), stroke=2, a=1 - xray))
    cv.drawLine(x + 132 * CS, by - 92 * CS, x + 132 * CS, by - 8 * CS, paint(hx("#2a1820"), stroke=2, a=1 - xray))
    # head lamp, tail lamp, reverse lamp
    look.bloom(cv, x + 296 * CS, by - 64 * CS, 9, hx("#fff4d6"), a=0.95)
    look.bloom(cv, x - 294 * CS, by - 70 * CS, 8, RED, a=0.6)
    if rev_on > 0:
        look.bloom(cv, x - 296 * CS, by - 52 * CS, 9 + 6 * rev_on, hx("#ffffff"), a=rev_on)
        look.beam(cv, (x - 300 * CS, by - 50 * CS), (x - 700 * CS, by + 30), 8, 80, a=0.25 * rev_on)
        look.wet_reflection(cv, x - 296 * CS, y + 8, y + 150, 30, hx("#ffffff"), a=0.25 * rev_on)
    ang = -(560.0 - car_x(t)) / WR
    if xray > 0:
        cv.saveLayerAlpha(None, int(255 * xray))
        ex, ey = x + 190 * CS, by - 52 * CS
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(ex - 70 * CS, ey - 34 * CS, 130 * CS, 70 * CS), 10, 10),
                     paint(hx("#4b5566")))
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(ex - 70 * CS, ey - 34 * CS, 130 * CS, 70 * CS), 10, 10),
                     paint(MUTED, stroke=2))
        tx, ty = x + TRANS_U[0], by + TRANS_U[1] - 10 * CS
        tr = np.array([[tx + 80 * CS, ty - 32 * CS], [tx - 10 * CS, ty - 22 * CS], [tx - 90 * CS, ty - 12 * CS],
                       [tx - 90 * CS, ty + 12 * CS], [tx - 10 * CS, ty + 22 * CS], [tx + 80 * CS, ty + 32 * CS]])
        glow = 0.6 + 0.4 * math.sin(t * 7)
        cv.drawPath(poly_path(tr), paint(CYAN, a=0.35 * glow, blur=14))
        cv.drawPath(poly_path(tr), paint(hx("#1d4a66")))
        cv.drawPath(poly_path(tr), paint(CYAN, stroke=3))
        for k in range(3):
            xx = tx + 40 * CS - k * 45 * CS
            cv.drawLine(xx, ty - 18 * CS + k * 3, xx, ty + 18 * CS - k * 3, paint(CYAN, a=0.7, stroke=3))
        cv.drawLine(tx - 90 * CS, ty, x + W_REAR, y - WR + 4, paint(STEEL, stroke=6))
        cv.restore()
    draw_wheel(cv, x + W_REAR, y - WR + 4, ang, xray)
    draw_wheel(cv, x + W_FRONT, y - WR + 4, ang, xray)
    return (x + TRANS_U[0], by + TRANS_U[1] - 10 * CS)


def draw_selector(cv, t, a):
    if a <= 0:
        return
    x0, y0, w, h = 700, 520, 200, 300
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x0, y0, w, h), 24, 24)
    cv.drawRRect(rr, paint(hx("#000000"), a=0.5 * a, blur=16))
    cv.drawRRect(rr, paint(hx("#0b111c"), a=0.95 * a))
    cv.drawRRect(rr, paint(hx("#3a4252"), a=a, stroke=2.5))
    letters = ["P", "R", "N", "D"]
    pos = smooth(t, [(0, 0.0), (T_REV - 0.35, 0.0), (T_REV + 0.05, 1.0)])
    f = font("inter_blk", 48)
    for i, s in enumerate(letters):
        yy = y0 + 62 + i * 64
        on = clamp(1 - abs(pos - i))
        c = mix(MUTED, RED if s == "R" else INK, on)
        draw_text(cv, s, x0 + 56, yy + 17, f, c, a=a, align="center", glow=14 if (s == "R" and on > 0.5) else None)
    # gate slot + lever knob
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x0 + 116, y0 + 40, 22, 4 * 64 - 20), 11, 11),
                 paint(hx("#05070b"), a=a))
    ky = y0 + 62 + pos * 64
    cv.drawCircle(x0 + 127, ky, 30, paint(hx("#000000"), a=0.5 * a, blur=8))
    cv.drawCircle(x0 + 127, ky, 28, paint(hx("#5b6577"), a=a))
    cv.drawCircle(x0 + 127, ky, 28, paint(INK, a=0.6 * a, stroke=2))
    cv.drawCircle(x0 + 119, ky - 8, 9, paint(hx("#ffffff"), a=0.25 * a))


def draw_hook(cv, t, k):
    if k <= 0:
        return
    zoom = ease(lin(t, T_WHAT - 0.2, T_PLAN + 0.6))
    x = car_x(t)
    tc = (x + TRANS_U[0], ROAD_Y - WR + 8 + TRANS_U[1] - 10 * CS)
    cv.saveLayerAlpha(None, int(255 * k))
    cv.save()
    if zoom > 0:
        s = 1 + 4.0 * zoom
        cv.translate(540 * zoom + tc[0] * (1 - zoom), 830 * zoom + tc[1] * (1 - zoom))
        cv.scale(s, s)
        cv.translate(-tc[0], -tc[1])
    draw_drive(cv)
    xray = eout(lin(t, T_HOWH - 0.2, T_BACK + 0.2))
    draw_car(cv, t, x, xray)
    cv.restore()
    look.vignette(cv, 0.35)
    cv.restore()
    kk = k * (1 - zoom)
    draw_selector(cv, t, kk * appear(t, 0.0, 0.3))
    for i, (s, t0) in enumerate((("NO GEAR SLIDES", T_SLIDES - 0.15), ("NOTHING UNMESHES", T_UNMESH - 0.15))):
        pk = kk * appear(t, t0, 0.3) * (1 - ease(lin(t, T_HOWH - 0.2, T_HOWH + 0.3)))
        if pk > 0:
            pill(cv, 70, 560 + 90 * i, s, font("inter_xb", 34), INK, border=CYAN, a=pk, tracking=2, dot=CYAN)
    brand.stamp(cv, t, "SO HOW?", T_BACK - 0.1, dur=T_PLAN - T_BACK + 0.1, center=(400, 620))
    brand.label(cv, t, "TRANSMISSION", (tc[0], tc[1]), (70, 880), CYAN, T_BACK - 0.05, T_WHAT + 0.4)


# ================================================================== SECTION: transmission x-ray
SEC_Y = 830.0
SLICES = [400.0, 590.0, 780.0]


def draw_section(cv, t, a):
    if a <= 0:
        return
    intro = ease(lin(t, T_PLAN - 0.3, T_PROB + 0.2))
    outk = ease(lin(t, T_PARTS - 0.3, T_PARTS + 0.5))
    cv.saveLayerAlpha(None, int(255 * a))
    cv.save()
    s = 0.6 + 0.4 * intro + 1.4 * outk
    piv = (SLICES[1], SEC_Y)
    cv.translate(540 + (piv[0] - 540) * (1 - outk) * 0, SEC_Y)
    cv.scale(s, s)
    cv.translate(-piv[0] * outk - 540 * (1 - outk), -SEC_Y)
    y = SEC_Y
    # housing (bell + case), x-ray
    case = np.array([[110, y - 300], [260, y - 300], [300, y - 230], [880, y - 230], [930, y - 170], [930, y + 170],
                     [880, y + 230], [300, y + 230], [260, y + 300], [110, y + 300]])
    cv.drawPath(poly_path(case), paint(hx("#10243a"), a=0.85))
    cv.drawPath(poly_path(case), paint(CYAN, a=0.8, stroke=3))
    # torque converter
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(140, y - 260, 240, y + 260), 40, 40),
                 paint(hx("#2a3a52")))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(140, y - 260, 240, y + 260), 40, 40),
                 paint(MUTED, stroke=2))
    draw_text(cv, "CONVERTER", 190, y + 300 + 44, font("inter_sb", 20), MUTED, align="center", tracking=2)
    # shaft
    cv.drawRect(skia.Rect.MakeLTRB(240, y - 14, 960, y + 14), paint(STEEL))
    pulse = appear(t, T_EVERY, 0.4)
    mesh = appear(t, T_NEVER - 0.1, 0.4)
    for i, sx in enumerate(SLICES):
        hl = mesh * (0.7 + 0.3 * math.sin(t * 6 + i))
        rc = mix(C_RINGC, RED, 0.0)
        for sg in (-1, 1):
            # ring (outer), planets, sun, in section
            cv.drawRect(skia.Rect.MakeXYWH(sx - 45, y + sg * 200 - 22, 90, 44), paint(rc))
            cv.drawRect(skia.Rect.MakeXYWH(sx - 32, y + sg * 128 - 34, 64, 68), paint(C_GEAR))
            cv.drawRect(skia.Rect.MakeXYWH(sx - 32, y + sg * 128 - 34, 64, 68), paint(shade(C_GEAR, 0.4), stroke=2))
            cv.drawRect(skia.Rect.MakeXYWH(sx - 40, y + sg * 58 - 30, 80, 60), paint(C_GEAR))
            # carrier side plates + pin
            for dx in (-40, 40):
                cv.drawRect(skia.Rect.MakeXYWH(sx + dx - 4, y + sg * 128 - 60, 8, 120), paint(C_CARR))
            cv.drawLine(sx - 44, y + sg * 128, sx + 44, y + sg * 128, paint(hx("#6aa9cc"), stroke=6))
            # mesh lines glow
            if hl > 0:
                for yy in (y + sg * 166, y + sg * 92):
                    cv.drawLine(sx - 30, yy, sx + 30, yy, paint(AMBER, a=hl, stroke=4))
                    cv.drawLine(sx - 30, yy, sx + 30, yy, paint(AMBER, a=0.5 * hl, stroke=12, blur=6))
        # clutch pack after each slice
        cx0 = sx + 70
        for j in range(6):
            c = C_CARR if j % 2 else STEEL
            cv.drawRect(skia.Rect.MakeXYWH(cx0 + j * 11, y - 190, 6, 120), paint(c))
            cv.drawRect(skia.Rect.MakeXYWH(cx0 + j * 11, y + 70, 6, 120), paint(c))
        draw_text(cv, f"SET {i + 1}", sx, y - 250, font("inter_xb", 22), CYAN if pulse > 0 else MUTED,
                  a=0.4 + 0.6 * pulse, align="center", tracking=2)
    cv.restore()
    cv.restore()
    kk = a * (1 - outk)
    brand.label(cv, t, "PLANETARY GEARSETS", (SLICES[0], SEC_Y - 260), (70, 470), CYAN, T_GEARSETS - 0.05,
                T_PARTS - 0.2)
    brand.label(cv, t, "CLUTCH PACKS", (SLICES[1] + 98, SEC_Y + 150), (560, 1150), CYAN, T_GEARSETS + 0.3,
                T_PARTS - 0.2)
    # gear chips
    if kk > 0:
        items = [(s, appear(t, T_EVERY + 0.12 * i, 0.25)) for i, s in enumerate(["1ST", "2ND", "3RD", "4TH"])]
        items.append(("R", appear(t, T_REVP - 0.05, 0.25)))
        brand.chips(cv, kk * appear(t, T_EVERY - 0.1, 0.3), 1232, items, center=True)
    brand.stamp(cv, t, "CONSTANT MESH", T_NEVER - 0.05, dur=T_PARTS - T_NEVER + 0.1, center=(540, 1365))


# ================================================================== header + draw
def draw_header(cv, t):
    k = win(t, T_HOOK_OUT + 0.2, T_END, 0.3, 0.3)
    if k <= 0:
        return
    sec = [(0, "IN REVERSE", RED), (T_WHAT, "INSIDE THE GEARBOX", CYAN), (T_PARTS, "ONE GEARSET", CYAN),
           (T_RULE, "THE RULE", YEL), (T_LOW, "RING HELD", GREEN), (T_RE, "WHAT IF...", YEL),
           (T_KEY, "CARRIER HELD", RED), (T_DIR, "TWO LOCKED", GREEN), (T_OUTRO, "WHO STANDS STILL", YEL)]
    txt, c = sec[0][1], sec[0][2]
    for ts, s, cc in sec:
        if t >= ts - 0.1:
            txt, c = s, cc
    brand.status_pill(cv, k, txt, c)


def draw(cv, t):
    draw_hook(cv, t, win(t, S_HOOK[0], S_HOOK[1], 0.0, 0.5))
    draw_section(cv, t, win(t, S_SEC[0], S_SEC[1], 0.5, 0.5))
    draw_face(cv, t, win(t, S_FACE[0], S_FACE[1], 0.5, 0.3))
    draw_rule(cv, t)
    draw_tiles(cv, t)
    draw_readout(cv, t)
    draw_stamps(cv, t)
    draw_table(cv, t)
    draw_header(cv, t)
    if t < T_PROB:
        brand.note(cv, "ILLUSTRATION", 0.9 * win(t, T_HOOK_OUT + 0.2, T_PROB, 0.3, 0.3), dy=-40)


# ================================================================== sound (synthesized here; ElevenLabs paused)
SR = 48000
SFX_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sfx")


def _lp(x, fc):
    from scipy import signal
    b, a = signal.butter(2, fc / (SR / 2))
    return signal.lfilter(b, a, x)


def _hp(x, fc):
    from scipy import signal
    b, a = signal.butter(2, fc / (SR / 2), "high")
    return signal.lfilter(b, a, x)


def _norm(x, pk=0.9):
    x = np.asarray(x, np.float64)
    x = x / (np.abs(x).max() + 1e-9) * pk
    n = int(0.03 * SR)
    x[:n] *= np.linspace(0, 1, n)
    x[-n:] *= np.linspace(1, 0, n)
    return x.astype(np.float32)


def _idle(dur):
    """Car idling: low firing pulses (~750 rpm four-cylinder) + soft rumble."""
    rng = np.random.default_rng(3)
    n = int(dur * SR)
    tt = np.arange(n) / SR
    ph = tt * 750 * 2 / 60.0
    pulse = np.sin(np.pi * np.clip((ph % 1.0) / 0.5, 0, 1)) ** 3
    x = _lp(pulse, 500) - _lp(pulse, 40)
    x += 0.25 * _lp(rng.standard_normal(n), 300)
    env = np.minimum(1, tt / 0.1) * np.minimum(1, (dur - tt) / 0.8)
    return _norm(np.tanh(x * 1.2) * env, 0.7)


def _whine(t0, dur):
    """Gear whine: mesh frequency follows the sun speed in the animation (scaled up to audio)."""
    n = int(dur * SR)
    tt = np.arange(n) / SR
    ws = np.array([abs(speeds(t0 + x)[0]) + 0.6 * abs(speeds(t0 + x)[1]) for x in tt[::480]])
    ws = np.interp(tt, tt[::480], ws)
    f = 180 + 260 * ws
    ph = TAU * np.cumsum(f) / SR
    x = 0.6 * np.sin(ph) + 0.25 * np.sin(2 * ph) + 0.1 * np.sin(3.01 * ph)
    rng = np.random.default_rng(7)
    x += 0.15 * _hp(_lp(rng.standard_normal(n), 3000), 800)
    amp = np.clip(ws / 1.5, 0, 1)
    return _norm(x * amp, 0.55)


def _make_sfx():
    import soundfile as sf
    os.makedirs(SFX_DIR, exist_ok=True)
    clips = {
        "idle": _idle(T_PLAN + 0.8),
        "whine": _whine(T_PARTS, T_END + 1.0 - T_PARTS),
    }
    for name, x in clips.items():
        sf.write(os.path.join(SFX_DIR, f"{name}.wav"), x, SR)


BEAT_ANCHOR = T_TRAVEL
MUSIC_START = T_WHAT


def sound():
    _make_sfx()
    sfx = [(0.0, "idle", 0.35), (T_REV - 0.1, "clunk", 0.4), (T_SLIDES - 0.1, "tick", 0.3),
           (T_UNMESH - 0.1, "tick", 0.3), (T_BACK - 0.15, "whoosh_big", 0.35), (T_BACK + 0.1, "impact", 0.3),
           (T_WHAT - 0.1, "whoosh_down", 0.3), (T_EVERY - 0.05, "tick", 0.25), (T_REVP - 0.05, "tick", 0.3),
           (T_NEVER - 0.1, "impact", 0.3), (T_PARTS - 0.1, "whoosh_up", 0.3),
           (T_SUN - 0.05, "clunk", 0.25), (T_PLANET - 0.05, "ratchet", 0.2), (T_CARRIER - 0.05, "clunk", 0.25),
           (T_RING - 0.05, "clunk", 0.3), (T_PARTS, "whine", 0.18),
           (T_DRIVE - 0.05, "tick", 0.3), (T_HOLD - 0.05, "tick", 0.3), (T_OUTPUT - 0.3, "tick", 0.3),
           (T_HOLD_R - 0.1, "clunk", 0.35), (T_LOWG - 0.1, "impact", 0.3),
           (T_CARR_RE - 0.15, "clunk", 0.35), (T_TRAVEL - 0.1, "impact", 0.3), (T_REVK - 0.15, "impact", 0.4),
           (T_TWO - 0.1, "clunk", 0.35), (T_DIRECT - 0.1, "impact", 0.35),
           (T_CLUTCH - 0.1, "whoosh_down", 0.3)]
    return {"build": (T_RE, T_TRAVEL), "drop": (T_TRAVEL, T_OUTRO - 0.05), "sfx": sfx, "music_gain": 0.55}
