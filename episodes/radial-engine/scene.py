"""How a radial engine works, and why each row has an odd number of cylinders: visuals + sound plan.
Every cue is tied to a narration word via F(line, word).

Scenes
  HOOK   (hook)    Sunrise grass airfield, a vintage-style low-wing plane HEAD-ON, uncowled radial on the nose, prop
                   spinning (blur disc + stroboscopic blades). The engine counts its cylinders (number tags 1..9 pop
                   on "count"), then morphs 5 -> 7 -> 9 on the spoken numbers, an 8 with a red cross on "never
                   eight", back to 9 with a yellow "?".
  WHAT   (what)    World fades to the blueprint; the nose goes x-ray and the engine grows into a front section.
  STAR   (star)    Ring of cylinders, crankshaft hub, cyan air washing across the fins of every cylinder.
  PIN    (pin)     The single crank pin glows; nine ghost rods all aimed at it pile up -> NO ROOM.
  MASTER (master)  Master rod (yellow) on the pin; the eight link rods light up one by one; knuckle pins on its big end.
  STROKE (stroke)  Cylinder 1 isolated: intake / squeeze / bang / exhaust coloured in its chamber as spoken, turn
                   counter 0 -> 2, ONCE PER 2 TURNS.
  REHOOK (rehook)  "Which fires next?" -> "?".
  ORDER  (order)   Neighbour arrow crossed out, skip-one arrow; then the crank is keyed so each cylinder FIRES on its
                   spoken number (1-3-5-7-9-2-4-6-8), sequence tiles light, crank-degree readout 0 -> 640.
  KEY    (key)     Skip-one star polygon {9/2} drawn over the engine visits all nine; even 80-degree timeline;
                   then an 8-cylinder ring: skip-one closes a square (1-3-5-7) and the timeline gaps come out
                   90/90/90/135/90/90/90/45, uneven.
  OUTRO  (outro)   A second staggered row of nine appears behind: 2 x 9 = 18, then the end card.
Kinematics: real articulated (master + link) rod geometry: crank pin C at radius RC, master piston on cylinder 1 by
the slider-crank closure, knuckle pins fixed on the master rod's big end at the cylinders' angular offsets, each link
piston solved from its own rod length. Firing: cylinder k fires when the crank angle passes F_k (mod 720), F_k = its
axis angle for odd k, +360 for even k; that is exactly every 80 degrees in the order 1-3-5-7-9-2-4-6-8.
Audio synthesized here (idle-to-runup radial note from the firing model, one soft pop per firing event in the slowed
schematic, full 18-cylinder note in the outro).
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
T_COUNT = F("hook", "count")
T_CYLS_H = F("hook", "cylinders")
T_FIVE = F("hook", "five")
T_SEVEN = F("hook", "seven")
T_NINE = F("hook", "nine")
T_NEVER = F("hook", "never")
T_EIGHT_H = F("hook", "eight")
T_WHY = F("hook", "why")
T_ODD_H = F("hook", "odd")
T_WHAT = L("what")["start"]
T_REALLY = F("what", "really")
T_THERE = F("what", "there")
T_STAR = L("star")["start"]
T_RING = F("star", "ring")
T_ONE_S = F("star", "one")
T_CRANK_S = F("star", "crankshaft")
T_WIND = F("star", "wind")
T_AIR = F("star", "air")
T_COOL = F("star", "cool")
T_PIN_L = L("pin")["start"]
T_JUST = F("pin", "just")
T_CPIN = F("pin", "pin")
T_NINE_P = F("pin", "nine")
T_RODS_P = F("pin", "rods")
T_CANT = F("pin", "can't")
T_FIT = F("pin", "fit")
T_MA_L = L("master")["start"]
T_MASTER = F("master", "master")
T_RIDES = F("master", "rides")
T_OTHER = F("master", "other")
T_LINK = F("master", "link")
T_PINNED = F("master", "pinned")
T_BIG = F("master", "big")
T_ST_L = L("stroke")["start"]
T_FOUR_S = F("stroke", "four")
T_INTAKE = F("stroke", "intake")
T_SQUEEZE = F("stroke", "squeeze")
T_BANG = F("stroke", "bang")
T_EXHAUST = F("stroke", "exhaust")
T_FIRES_S = F("stroke", "fires")
T_ONCE = F("stroke", "once")
T_TWO_S = F("stroke", "two")
T_TURNS_S = F("stroke", "turns")
T_RE = L("rehook")["start"]
T_WHICH = F("rehook", "which")
T_NEXT = F("rehook", "next")
T_OR_L = L("order")["start"]
T_NEIGH = F("order", "neighbour")
T_SKIPS = F("order", "skips")
ORDER = [1, 3, 5, 7, 9, 2, 4, 6, 8]
_ONAMES = ["one", "three", "five", "seven", "nine", "two", "four", "six", "eight"]
T_ORD = [F("order", w, 1 if w == "one" else 0) for w in _ONAMES]
T_KEY = L("key")["start"]
T_ODD_K = F("key", "odd")
T_SKIPPING = F("key", "skipping")
T_LANDS = F("key", "lands")
T_EVERY1 = F("key", "every", 0)
T_CYL_K = F("key", "cylinder")
T_EVERY2 = F("key", "every", 1)
T_EIGHTY = F("key", "eighty")
T_DEGREES = F("key", "degrees")
T_TURNS_K = F("key", "turns")
T_TRY = F("key", "try")
T_EIGHT_K = F("key", "eight")
T_GAPS = F("key", "gaps")
T_UNEVEN = F("key", "uneven")
T_OUT = L("outro")["start"]
T_STACK = F("outro", "stack")
T_ROWS_O = F("outro", "rows")
T_EIGHTEEN = F("outro", "eighteen")
T_DOUBLE = F("outro", "double")
T_CORSAIR = F("outro", "corsair")
T_SKIP_O = F("outro", "skip")


def appear(t, t0, d=0.4):
    return eout(lin(t, t0 - 0.15, t0 + d))


# ================================================================== geometry (model px; engine centre = origin)
RC = 38.0          # crank throw (stroke 76)
LM = 170.0         # master rod, crank pin -> piston pin
RK = 52.0          # knuckle-pin radius on the master rod's big end
LL = LM - RK       # link rod length (keeps every piston's TDC height the same)
CASE_R = 128.0
BAR_R0, BAR_R1 = 120.0, 252.0
HEAD_R0, HEAD_R1 = 248.0, 304.0
TAG_R = 334.0
C_STEEL = hx("#9aa6b8")
C_HEAD = hx("#6f7b8e")
C_CASE = hx("#3a4558")


def axis_deg(k, n=9, rot0=0.0):
    return rot0 + 360.0 * (k - 1) / n


def u_of(deg):
    r = math.radians(deg)
    return np.array([math.sin(r), -math.cos(r)])


def n_of(deg):
    r = math.radians(deg)
    return np.array([math.cos(r), math.sin(r)])


def kinematics(theta, n=9, rot0=0.0):
    """Crank angle theta (deg, clockwise from cylinder 1's axis at rot0). Returns C, P[k], K[k], s[k] (k = 1..n)."""
    C = RC * u_of(rot0 + theta)
    a1 = axis_deg(1, n, rot0)
    u1, n1 = u_of(a1), n_of(a1)
    c_u, c_n = C @ u1, C @ n1
    s1 = c_u + math.sqrt(LM ** 2 - c_n ** 2)
    P = {1: s1 * u1}
    d = (P[1] - C) / LM
    phi = math.atan2(d[0], -d[1])              # master rod direction, clockwise-from-up
    K, S = {}, {1: s1}
    for k in range(2, n + 1):
        ak = axis_deg(k, n, rot0)
        kd = phi + math.radians(ak - a1)
        Kk = C + RK * np.array([math.sin(kd), -math.cos(kd)])
        uk, nk = u_of(ak), n_of(ak)
        sk = Kk @ uk + math.sqrt(LL ** 2 - (Kk @ nk) ** 2)
        K[k], S[k], P[k] = Kk, sk, sk * uk
    return C, P, K, S


def check_physics():
    bad = []
    tdc = []
    for k in range(1, 10):
        th = np.linspace(0, 360, 721)
        s = [kinematics(x)[3][k] for x in th]
        tdc.append(max(s))
        if max(s) + 26 > HEAD_R0 + 2:
            bad.append(f"piston {k} hits the head")
    if max(tdc) - min(tdc) > 6:
        bad.append("TDC heights differ too much")
    # firing intervals
    fa = sorted(FIRE_ANG[k] for k in range(1, 10))
    gaps = np.diff(fa + [fa[0] + 720])
    if not np.allclose(gaps, 80):
        bad.append(f"firing gaps not 80: {gaps}")
    return bad


# firing angles (crank deg mod 720) for 9 cylinders, and for the 8-cylinder thought experiment
FIRE_ANG = {k: axis_deg(k) + (0 if k % 2 else 360) for k in range(1, 10)}
EIGHT_FIRE = [axis_deg(k, 8) + (0 if k % 2 else 360) for k in (1, 3, 5, 7, 2, 4, 6, 8)]   # 0 90 180 270 405 ...

# ================================================================== crank angle (slowed, keyed to the narration)
_KEYS = [(0.0, -340.0), (T_WHAT, 0.0), (T_INTAKE, 1080.0), (T_SQUEEZE, 1260.0), (T_BANG, 1440.0),
         (T_EXHAUST, 1620.0), (T_EXHAUST + 0.58, 1800.0)]
_B = 2160.0
_KEYS += [(T_ORD[i], _B + FIRE_ANG[ORDER[i]]) for i in range(9)]
_KEYS += [(T_ORD[-1] + 1.2, _B + 640 + 70), (T_TOTAL + 1, _B + 710 + 60 * (T_TOTAL + 1 - T_ORD[-1] - 1.2))]


def _crank_table():
    from scipy.interpolate import PchipInterpolator
    ks = np.array(_KEYS)
    f = PchipInterpolator(ks[:, 0], ks[:, 1])
    ts = np.arange(0, T_TOTAL + 0.5, 1 / 240)
    return ts, f(ts)


_TS, _TH = _crank_table()


def crank(t):
    return float(np.interp(t, _TS, _TH))


def _fire_times():
    out = {k: [] for k in range(1, 10)}
    for k in range(1, 10):
        m = FIRE_ANG[k]
        j = np.floor((_TH - m) / 720.0)
        idx = np.where(np.diff(j) > 0)[0] + 1
        out[k] = [float(_TS[i]) for i in idx if _TS[i] > T_WHAT + 0.3]
    return out


FIRES = _fire_times()


def fire_k(t, k, tau=0.45):
    best = 0.0
    for tf in FIRES[k]:
        if tf <= t:
            best = max(best, math.exp(-(t - tf) / tau))
    return best


# ================================================================== layout / camera
def eng_pose(t):
    """Engine centre and scale on screen."""
    k1 = ease(lin(t, T_WHAT - 0.05, T_THERE + 0.4))
    cx, cy, s = 540.0, 860.0 + (790 - 860) * k1, 0.74 + (1.2 - 0.74) * k1
    k2 = ease(lin(t, T_RE - 0.2, T_RE + 0.6))
    cy += (760 - 790) * k2
    k3 = ease(lin(t, T_STACK - 0.3, T_STACK + 0.5))
    s -= 0.12 * k3
    cx += -14 * k3
    return cx, cy, s


def xray(t):
    return ease(lin(t, T_WHAT - 0.05, T_REALLY + 0.3))


def world_k(t):
    return 1 - ease(lin(t, T_WHAT, T_THERE + 0.2))


# ================================================================== hook world
def draw_world(cv, t, wk):
    if wk <= 0:
        return
    cv.saveLayerAlpha(None, int(255 * wk))
    hz = 1190
    p = skia.Paint()
    p.setShader(lin_grad((0, 0), (0, hz), [hx("#0a1630"), hx("#3a3f63"), hx("#c8724a"), hx("#f3a35c")],
                         [0, 0.45, 0.85, 1]))
    cv.drawRect(skia.Rect.MakeWH(W, hz + 2), p)
    g = skia.Paint()
    g.setShader(skia.GradientShader.MakeRadial(skia.Point(820, hz - 10), 520,
                                               [col(hx("#ffd08a", 0.75)), col(hx("#ff9a50", 0.0))]))
    cv.drawRect(skia.Rect.MakeWH(W, hz + 2), g)
    cv.drawCircle(820, hz - 8, 46, paint(hx("#ffe2a8"), a=0.95, blur=4))
    # treeline
    rng = np.random.default_rng(4)
    xs = np.linspace(-20, W + 20, 120)
    ys = hz - 22 - 18 * np.abs(np.sin(xs * 0.031 + 1.0)) - rng.uniform(0, 14, len(xs))
    cv.drawPath(poly_path(np.vstack([np.stack([xs, ys], 1), [[W + 20, hz + 5], [-20, hz + 5]]])),
                paint(hx("#141a2a")))
    # grass
    gp = skia.Paint()
    gp.setShader(lin_grad((0, hz), (0, H), [hx("#26341f"), hx("#141d14"), hx("#070a08")], [0, 0.4, 1]))
    cv.drawRect(skia.Rect.MakeLTRB(0, hz, W, H), gp)
    # mown stripes rushing toward the viewer (prop wash shimmer)
    for i in range(14):
        y = hz + 10 + (i ** 1.7) * 7
        cv.drawLine(0, y, W, y, paint(hx("#3b4a2c"), a=0.25, stroke=2 + i * 0.4))
    # sun glint on the grass
    cv.drawOval(skia.Rect.MakeXYWH(560, hz + 4, 520, 60), paint(hx("#ffb36b"), a=0.25, blur=20))
    cv.restore()


def draw_plane_back(cv, t, wk):
    """Wings, fuselage disc, canopy, gear: drawn behind the engine."""
    if wk <= 0:
        return
    cv.saveLayerAlpha(None, int(255 * wk))
    cx, cy = 540, 860
    body = hx("#4b5873")
    # tail fin peeking above
    cv.drawPath(poly_path(np.array([[530, 560], [550, 560], [556, 700], [524, 700]])), paint(shade(body, 0.8)))
    # wings (low wing, slight dihedral), shaded top edge from the sun
    for sg in (-1, 1):
        root = [(cx + sg * 120, cy + 150), (cx + sg * 120, cy + 205)]
        tip = [(cx + sg * 640, cy + 95), (cx + sg * 640, cy + 118)]
        pts = np.array([root[0], tip[0], tip[1], root[1]])
        cv.drawPath(poly_path(pts), paint(body))
        cv.drawLine(*root[0], *tip[0], paint(hx("#ffc58a"), a=0.55, stroke=3))
    # gear legs + wheels
    for sg in (-1, 1):
        x = cx + sg * 250
        cv.drawLine(x, cy + 175, x + sg * 10, cy + 380, paint(hx("#2a3142"), stroke=16, cap=skia.Paint.kRound_Cap))
        cv.drawRoundRect(skia.Rect.MakeXYWH(x + sg * 10 - 26, cy + 330, 52, 120), 24, 24, paint(hx("#14171e")))
        cv.drawRoundRect(skia.Rect.MakeXYWH(x + sg * 10 - 26, cy + 330, 52, 120), 24, 24,
                         paint(hx("#ffb070"), a=0.3, stroke=2))
        cv.drawOval(skia.Rect.MakeXYWH(x + sg * 10 - 70, cy + 440, 140, 22), paint(hx("#000000"), a=0.5, blur=8))
    # fuselage disc + cowl ring behind the cylinders
    fp = skia.Paint(AntiAlias=True)
    fp.setShader(skia.GradientShader.MakeRadial(skia.Point(cx - 60, cy - 80), 330,
                                                [col(hx("#5d6c8a")), col(hx("#2b3347"))]))
    cv.drawCircle(cx, cy, 205, fp)
    # canopy
    cv.drawOval(skia.Rect.MakeXYWH(cx - 80, cy - 300, 160, 110), paint(hx("#1b2740")))
    cv.drawOval(skia.Rect.MakeXYWH(cx - 64, cy - 292, 70, 40), paint(hx("#ffd2a0"), a=0.35, blur=3))
    cv.restore()


def draw_prop(cv, t, cx, cy, s, a):
    """Spinning prop: blur disc + stroboscopic 3-blade ghost (slowly turning like on camera)."""
    if a <= 0:
        return
    R = 400 * s
    g = skia.Paint(AntiAlias=True)
    g.setShader(skia.GradientShader.MakeRadial(skia.Point(cx, cy), R,
                                               [col(hx("#c9d3e6", 0.05)), col(hx("#c9d3e6", 0.16)),
                                                col(hx("#c9d3e6", 0.10)), col(hx("#c9d3e6", 0.0))],
                                               [0, 0.55, 0.93, 1]))
    cv.saveLayerAlpha(None, int(255 * a))
    cv.drawCircle(cx, cy, R, g)
    cv.drawCircle(cx, cy, R * 0.97, paint(hx("#ffe3b0"), a=0.18, stroke=3))
    base = 23.0 * t
    for i in range(3):
        for j, (off, aa) in enumerate(((0, 0.32), (-7, 0.16), (-14, 0.08))):
            ang = math.radians(base + 120 * i + off)
            d = np.array([math.sin(ang), -math.cos(ang)])
            nrm = np.array([d[1], -d[0]])
            pts = [np.array([cx, cy]) + d * 50 * s + nrm * 18 * s, np.array([cx, cy]) + d * R * 0.98 + nrm * 14 * s,
                   np.array([cx, cy]) + d * R * 0.98 - nrm * 12 * s, np.array([cx, cy]) + d * 50 * s - nrm * 18 * s]
            cv.drawPath(poly_path(np.array(pts)), paint(hx("#1a1d24"), a=aa))
    # spinner
    sp = skia.Paint(AntiAlias=True)
    sp.setShader(skia.GradientShader.MakeRadial(skia.Point(cx - 14 * s, cy - 16 * s), 70 * s,
                                                [col(hx("#e6ecf5")), col(hx("#59657a"))]))
    cv.drawCircle(cx, cy, 58 * s, sp)
    cv.restore()


# ================================================================== engine drawing
def _M(cx, cy, s):
    return lambda p: (cx + s * p[0], cy + s * p[1])


def draw_engine(cv, t, cx, cy, s, n=9, a=1.0, xr=1.0, theta=0.0, rot0=0.0, hl=None, dim=None, fires=None,
                ch1=None, nose=0.0, rear=False):
    """Front view of an n-cylinder radial. xr: 0 exterior .. 1 x-ray. hl: highlight dict. dim(k) -> 0..1 dimming.
    fires(k) -> 0..1 combustion glow. ch1: (colour, alpha) chamber fill for cylinder 1."""
    if a <= 0:
        return
    hl = hl or {}
    C, P, K, S = kinematics(theta, n, rot0) if n >= 3 else (None, {}, {}, {})
    cv.saveLayerAlpha(None, int(255 * clamp(a)))
    cv.save()
    cv.translate(cx, cy)
    cv.scale(s, s)
    sw = 1.0 / max(s, 0.3)
    dimk = (lambda k: 1.0) if dim is None else dim
    # crankcase
    cp = skia.Paint(AntiAlias=True)
    cp.setShader(skia.GradientShader.MakeRadial(skia.Point(-30, -40), CASE_R * 1.3,
                                                [col(shade(C_CASE, 1.35)), col(shade(C_CASE, 0.7))]))
    cp.setAlphaf(1 - 0.72 * xr)
    cv.drawCircle(0, 0, CASE_R, cp)
    cv.drawCircle(0, 0, CASE_R, paint(shade(C_STEEL, 0.8), a=0.6 + 0.4 * xr, stroke=2.5 * sw))
    # barrels (fill)
    for k in range(1, n + 1):
        ak = axis_deg(k, n, rot0)
        dk = dimk(k)
        cv.save()
        cv.rotate(ak)
        bp = skia.Paint(AntiAlias=True)
        bp.setShader(lin_grad((-46, 0), (46, 0), [shade(C_STEEL, 0.55), shade(C_STEEL, 1.1), shade(C_STEEL, 0.6)],
                              [0, 0.4, 1]))
        bp.setAlphaf((1 - 0.8 * xr) * dk)
        cv.drawRect(skia.Rect.MakeLTRB(-40, -BAR_R1, 40, -BAR_R0), bp)
        if xr > 0:
            cv.drawRect(skia.Rect.MakeLTRB(-28, -HEAD_R0, 28, -BAR_R0), paint(hx("#0a0f18"), a=0.55 * xr * dk))
        cv.restore()
    # crank + rods + pistons (inside, x-ray only)
    if xr > 0.01 and C is not None:
        ia = xr
        # counterweight + web
        ang = math.atan2(C[0], -C[1])
        cw = -C / RC * 46
        cv.drawCircle(cw[0], cw[1], 52, paint(hx("#55617a"), a=0.8 * ia))
        cv.drawLine(cw[0], cw[1], C[0], C[1], paint(hx("#6b7891"), a=0.9 * ia, stroke=44, cap=skia.Paint.kRound_Cap))
        cv.drawCircle(0, 0, 30, paint(hx("#8c98ad"), a=ia))
        hk = hl.get("crank", 0)
        if hk > 0:
            cv.drawCircle(0, 0, 40, paint(YEL, a=0.6 * hk * ia, blur=10))
            cv.drawCircle(0, 0, 30, paint(YEL, a=hk * ia, stroke=4))
        ghost = hl.get("ghost", 0)
        rods_a = hl.get("rods", 1.0) * ia
        # link rods
        for k in range(2, n + 1):
            dk = dimk(k)
            lk = hl.get("link", {}).get(k, 0) if isinstance(hl.get("link"), dict) else 0
            c = mix(hx("#7d889c"), CYAN, lk)
            aa = rods_a * dk
            if aa > 0:
                if lk > 0:
                    cv.drawLine(*K[k], *P[k], paint(CYAN, a=0.5 * lk * aa, stroke=22, blur=6))
                cv.drawLine(*K[k], *P[k], paint(c, a=aa, stroke=12, cap=skia.Paint.kRound_Cap))
                cv.drawCircle(*P[k], 8, paint(hx("#cfd6e2"), a=aa))
        # master rod
        mk = hl.get("master", 0)
        cm = mix(hx("#8b96aa"), YEL, mk)
        aa = rods_a * dimk(1)
        if aa > 0:
            d = (P[1] - C) / LM
            nrm = np.array([d[1], -d[0]])
            body = [C + nrm * 26, P[1] + nrm * 11, P[1] - nrm * 11, C - nrm * 26]
            if mk > 0:
                cv.drawPath(poly_path(np.array(body)), paint(YEL, a=0.5 * mk * aa, blur=10))
            cv.drawPath(poly_path(np.array(body)), paint(cm, a=aa))
            cv.drawCircle(C[0], C[1], RK + 16, paint(shade(cm, 0.85), a=aa))
            cv.drawCircle(C[0], C[1], RK + 16, paint(shade(cm, 0.5), a=aa, stroke=2 * sw))
            cv.drawCircle(*P[1], 9, paint(hx("#e1e6ee"), a=aa))
        # crank pin
        pk = hl.get("pin", 0)
        cv.drawCircle(C[0], C[1], 22, paint(mix(hx("#c5cdda"), YEL, pk), a=ia))
        if pk > 0:
            cv.drawCircle(C[0], C[1], 32, paint(YEL, a=0.7 * pk * ia, blur=9))
        # knuckle pins
        kn = hl.get("knuckle", 0)
        for k in range(2, n + 1):
            cv.drawCircle(*K[k], 7, paint(mix(hx("#d8dde6"), YEL, kn), a=rods_a * dimk(k)))
            if kn > 0:
                cv.drawCircle(*K[k], 13, paint(YEL, a=0.6 * kn * rods_a * dimk(k), blur=5))
        # ghost rods: every rod aimed straight at the pin (the problem)
        if ghost > 0:
            for k in range(1, n + 1):
                cv.drawLine(*P[k], C[0], C[1], paint(RED, a=0.75 * ghost, stroke=11, cap=skia.Paint.kRound_Cap))
            cv.drawCircle(C[0], C[1], 30, paint(RED, a=0.6 * ghost, blur=10))
        # pistons + chambers
        for k in range(1, n + 1):
            ak = axis_deg(k, n, rot0)
            dk = dimk(k)
            sk = S[k]
            cv.save()
            cv.rotate(ak)
            # chamber
            fk = fires(k) if fires else 0.0
            if k == 1 and ch1 is not None and ch1[1] > 0:
                cv.drawRect(skia.Rect.MakeLTRB(-27, -HEAD_R0 + 2, 27, -(sk + 26)), paint(ch1[0], a=0.75 * ch1[1] * ia))
            if fk > 0.01:
                cc = mix(AMBER, RED, 1 - fk)
                cv.drawRect(skia.Rect.MakeLTRB(-27, -HEAD_R0 + 2, 27, -(sk + 26)), paint(cc, a=0.95 * fk * ia * dk))
                cv.drawRect(skia.Rect.MakeLTRB(-30, -HEAD_R0 - 4, 30, -(sk + 22)), paint(AMBER, a=0.6 * fk * ia * dk,
                                                                                        blur=12))
            pp = skia.Paint(AntiAlias=True)
            pp.setShader(lin_grad((-27, 0), (27, 0), [hx("#8e99ab"), hx("#e3e8f0"), hx("#7f8a9c")], [0, 0.4, 1]))
            pp.setAlphaf(ia * dk)
            cv.drawRoundRect(skia.Rect.MakeLTRB(-26, -(sk + 26), 26, -(sk - 24)), 4, 4, pp)
            for yy in (sk + 18, sk + 11):
                cv.drawLine(-26, -yy, 26, -yy, paint(hx("#4d5666"), a=ia * dk, stroke=2 * sw))
            cv.restore()
    # barrel outlines, fins, heads
    fin_hl = hl.get("fins", 0)
    for k in range(1, n + 1):
        ak = axis_deg(k, n, rot0)
        dk = dimk(k)
        cv.save()
        cv.rotate(ak)
        oa = (0.95 - 0.35 * xr) * dk
        fc = mix(shade(C_STEEL, 0.9), CYAN, fin_hl)
        for i in range(11):
            y = BAR_R0 + 8 + i * 11.5
            w = 46 + 4 * (i % 2)
            cv.drawLine(-w, -y, w, -y, paint(fc, a=oa * (0.55 + 0.45 * fin_hl), stroke=3.2 * sw))
        cv.drawRect(skia.Rect.MakeLTRB(-40, -BAR_R1, 40, -BAR_R0), paint(shade(C_STEEL, 0.55), a=oa, stroke=2 * sw))
        # head
        hp = skia.Paint(AntiAlias=True)
        hp.setShader(lin_grad((-50, 0), (50, 0), [shade(C_HEAD, 0.6), shade(C_HEAD, 1.25), shade(C_HEAD, 0.65)],
                              [0, 0.45, 1]))
        hp.setAlphaf((1 - 0.55 * xr) * dk)
        hr = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-50, -HEAD_R1, 50, -HEAD_R0), 14, 14)
        cv.drawRRect(hr, hp)
        for i in range(4):
            y = HEAD_R0 + 9 + i * 12
            cv.drawLine(-52, -y, 52, -y, paint(mix(shade(C_HEAD, 1.4), CYAN, fin_hl), a=oa * 0.8, stroke=3 * sw))
        cv.drawRRect(hr, paint(shade(C_HEAD, 0.45), a=oa, stroke=2 * sw))
        # pushrod tubes + rocker boxes (exterior)
        ea = (1 - xr) * dk
        if ea > 0.01:
            for sg in (-1, 1):
                cv.drawLine(sg * 22, -82, sg * 16, -HEAD_R0 + 6, paint(hx("#2b3140"), a=ea, stroke=7))
                cv.drawLine(sg * 22, -82, sg * 16, -HEAD_R0 + 6, paint(hx("#c8d0dd"), a=0.35 * ea, stroke=2))
            cv.drawRoundRect(skia.Rect.MakeLTRB(-30, -HEAD_R1 - 14, 30, -HEAD_R1 + 6), 8, 8,
                             paint(hx("#545e70"), a=ea))
        cv.restore()
    # nose case (exterior)
    if nose > 0:
        np_ = skia.Paint(AntiAlias=True)
        np_.setShader(skia.GradientShader.MakeRadial(skia.Point(-30, -30), 110,
                                                     [col(hx("#aab5c6")), col(hx("#3e4759"))]))
        np_.setAlphaf(nose)
        cv.drawCircle(0, 0, 88, np_)
    cv.restore()
    cv.restore()
    return C, P, K, S


def tag_xy(k, cx, cy, s, n=9, rot0=0.0, r=TAG_R):
    p = r * u_of(axis_deg(k, n, rot0))
    return cx + s * p[0], cy + s * p[1]


def draw_tag(cv, x, y, num, a, lit=0.0, c=AMBER, big=False):
    if a <= 0:
        return
    r = 25 if not big else 30
    cv.drawCircle(x, y, r, paint(mix(hx("#0b111c"), shade(c, 0.45), lit), a=0.92 * a))
    cv.drawCircle(x, y, r, paint(mix(hx("#56627a"), c, lit), a=a, stroke=2.6))
    if lit > 0:
        cv.drawCircle(x, y, r + 6, paint(c, a=0.5 * lit * a, blur=10))
    draw_text(cv, str(num), x, y + 11, font("inter_blk", 31 if not big else 36), INK, a=a, align="center")


# ================================================================== scene state helpers
def n_hook(t):
    """Which cylinder count the hook engine shows (with crossfade weight)."""
    seq = [(-1, 9), (T_FIVE - 0.08, 5), (T_SEVEN - 0.08, 7), (T_NINE - 0.08, 9), (T_NEVER - 0.02, 8),
           (T_WHY - 0.08, 9)]
    cur, prev, t0 = 9, 9, -1
    for ts, n in seq:
        if t >= ts:
            prev, cur, t0 = cur, n, ts
    return cur, prev, clamp((t - t0) / 0.14)


def dim_fn(t):
    k_st = win(t, T_FOUR_S - 0.2, T_RE + 0.1, 0.3, 0.3)

    def d(k):
        return 1.0 if k == 1 else 1 - 0.65 * k_st
    return d


def chamber1(t, theta):
    k = win(t, T_FOUR_S - 0.2, T_RE + 0.1, 0.3, 0.3)
    if k <= 0:
        return None
    ph = theta % 720
    if 360 <= ph < 540:
        return (CYAN, 0.55 * k)            # intake: fresh charge
    if 540 <= ph < 720:
        return (CYAN, (0.55 + 0.4 * (ph - 540) / 180) * k)   # squeeze: denser
    if ph < 180:
        return None                         # power: fire glow handles it
    return (hx("#7d8597"), 0.6 * k)        # exhaust


def highlights(t):
    links = {}
    for i, k in enumerate(range(2, 10)):
        t0 = T_LINK - 0.25 + 0.11 * i
        links[k] = win(t, t0, T_ST_L, 0.2, 0.4)
    return {
        "crank": win(t, T_ONE_S - 0.1, T_WIND, 0.2, 0.3),
        "fins": win(t, T_WIND - 0.2, T_PIN_L + 0.2, 0.3, 0.4),
        "pin": clamp(win(t, T_CPIN - 0.15, T_MA_L + 0.2, 0.2, 0.3) + win(t, T_RIDES - 0.1, T_OTHER, 0.2, 0.3)),
        "ghost": win(t, T_NINE_P - 0.1, T_MA_L + 0.15, 0.25, 0.3),
        "rods": 0.35 + 0.65 * ease(lin(t, T_MA_L - 0.2, T_MASTER + 0.2)) - 0.35 * win(t, T_NINE_P - 0.1,
                                                                                         T_MA_L, 0.2, 0.2),
        "master": win(t, T_MASTER - 0.15, T_ST_L, 0.2, 0.4),
        "link": links,
        "knuckle": win(t, T_PINNED - 0.1, T_ST_L, 0.2, 0.4),
    }


# ================================================================== overlays
def draw_hook_overlay(cv, t, cx, cy, s):
    # counting tags on the hook engine
    cur, prev, w = n_hook(t)
    ka = win(t, T_COUNT + 0.3, T_WHAT + 0.2, 0.2, 0.3)
    if ka > 0:
        for nn, aa in ((prev, 1 - w), (cur, w)):
            if aa <= 0:
                continue
            for k in range(1, nn + 1):
                tk = T_CYLS_H + 0.12 + (k - 1) * 0.29 if t < T_FIVE else -1
                kk = eback(lin(t, tk, tk + 0.25)) if tk > 0 else 1.0
                x, y = tag_xy(k, cx, cy, s, nn, r=350)
                lit = 0.0 if t >= T_FIVE else clamp(1 - (t - tk) / 0.5) * (t >= tk)
                draw_tag(cv, x, y, k, ka * aa * clamp(kk), lit=lit, c=YEL)
    # big count pill
    kc = win(t, T_FIVE - 0.1, T_WHAT, 0.1, 0.3)
    if kc > 0:
        lab = {5: "5", 7: "7", 9: "9", 8: "8"}[cur]
        bad = cur == 8
        c = RED if bad else GREEN
        pill(cv, 540, 1360, lab + " CYLINDERS", font("inter_blk", 46), INK, border=c, a=kc, align="center",
             tracking=3)
        if bad:
            cross_icon(cv, 540, 1270, 90, RED, a=kc * w)
        if t >= T_WHY - 0.1:
            draw_text(cv, "?", 540, 1300, font("pop_b", 150), YEL, a=kc * appear(t, T_ODD_H - 0.2), align="center",
                      glow=14, glow_c=YEL)


def q_mark(cv, t, t0, t1, x, y):
    k = win(t, t0 - 0.1, t1, 0.15, 0.3)
    if k <= 0:
        return
    sc = 1 + 0.3 * (1 - eback(lin(t, t0 - 0.1, t0 + 0.3)))
    cv.save()
    cv.translate(x, y)
    cv.scale(sc, sc)
    draw_text(cv, "?", 0, 50, font("pop_b", 150), YEL, a=k, align="center", glow=14, glow_c=YEL)
    cv.restore()


def labels(cv, t, cx, cy, s, C, P):
    M = _M(cx, cy, s)
    # ring of cylinders: dashed circle through the barrels
    kr = win(t, T_RING - 0.15, T_ONE_S + 0.2, 0.25, 0.3)
    if kr > 0:
        p = paint(YEL, a=0.9 * kr, stroke=4)
        p.setPathEffect(skia.DashPathEffect.Make([16, 12], t * 40))
        cv.drawCircle(cx, cy, s * 190 * eout(lin(t, T_RING - 0.15, T_RING + 0.4)), p)
    brand.label(cv, t, "ONE SHORT CRANKSHAFT", M((0, 0)), (650, 1195), YEL, T_ONE_S, T_WIND - 0.1)
    if C is not None:
        brand.label(cv, t, "ONE CRANK PIN", M(C), (620, 1195), YEL, T_CPIN - 0.1, T_NINE_P - 0.2)
        brand.label(cv, t, "MASTER ROD", M((C + P[1]) / 2), (640, 1210), YEL, T_MASTER - 0.1, T_ST_L)
        brand.label(cv, t, "8 LINK RODS", M(P[6] * 0.7 + C * 0.3), (100, 1290), CYAN, T_LINK - 0.1, T_ST_L)
        brand.label(cv, t, "PINNED TO ITS BIG END", M(C + (P[6] - C) / np.linalg.norm(P[6] - C) * (RK + 4)),
                    (500, 1290), YEL, T_PINNED - 0.05, T_ST_L)
    # air over the fins
    ka = win(t, T_WIND - 0.15, T_PIN_L, 0.25, 0.4)
    if ka > 0:
        for k in range(1, 10):
            ak = axis_deg(k)
            u, nn = u_of(ak), n_of(ak)
            for j in range(5):
                rr = 150 + j * 26 + 10 * math.sin(k * 1.7 + j)
                ph = ((t * 1.6 + j * 0.37 + k * 0.23) % 1.0)
                q0 = u * rr + nn * (-75 + 150 * ph)
                q1 = u * rr + nn * (-75 + 150 * min(1, ph + 0.18))
                x0, y0 = M(q0)
                x1, y1 = M(q1)
                fa = ka * math.sin(math.pi * ph)
                cv.drawLine(x0, y0, x1, y1, paint(CYAN, a=0.9 * fa, stroke=4, cap=skia.Paint.kRound_Cap))
        pill(cv, 540, 1240, "EVERY CYLINDER IN THE AIRSTREAM", font("inter_xb", 30), INK, border=CYAN,
             a=ka * appear(t, T_AIR), align="center", tracking=2, dot=CYAN)


def stroke_overlay(cv, t):
    k = win(t, T_INTAKE - 0.2, T_FIRES_S, 0.2, 0.3)
    if k > 0:
        items = [("INTAKE", T_INTAKE, CYAN), ("SQUEEZE", T_SQUEEZE, CYAN), ("BANG", T_BANG, RED),
                 ("EXHAUST", T_EXHAUST, MUTED)]
        f = font("inter_xb", 30)
        ws = [text_w(s_, f, 2) + 44 for s_, _, _ in items]
        x = (W - (sum(ws) + 14 * 3)) / 2
        for (name, t0, c), w in zip(items, ws):
            on = appear(t, t0, 0.25)
            cur = win(t, t0 - 0.05, t0 + 0.55, 0.05, 0.25) if name != "EXHAUST" else win(t, t0 - 0.05, T_FIRES_S,
                                                                                         0.05, 0.3)
            rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, 1240 - 30, w, 60), 30, 30)
            cv.drawRRect(rr, paint(mix(hx("#0b111c"), shade(c, 0.4), cur), a=0.92 * k * on))
            cv.drawRRect(rr, paint(c, a=k * on, stroke=2.6))
            draw_text(cv, name, x + w / 2, 1251, f, INK, a=k * on, align="center", tracking=2)
            x += w + 14
    brand.stamp(cv, t, "ONCE PER 2 TURNS", T_ONCE - 0.05, dur=T_RE - T_ONCE, center=(540, 1250), color=AMBER,
                bg=hx("#2a1a05"))


def order_overlay(cv, t, cx, cy, s):
    # neighbour arrow (crossed) and skip-one arrow
    def arc(k0, k1, c, a, prog=1.0, r=TAG_R + 46):
        a0, a1 = axis_deg(k0), axis_deg(k1)
        if a1 < a0:
            a1 += 360
        ths = np.linspace(a0, a0 + (a1 - a0) * clamp(prog), 30)
        pts = np.array([(cx + s * r * math.sin(math.radians(x)), cy - s * r * math.cos(math.radians(x)))
                        for x in ths])
        cv.drawPath(poly_path(pts, close=False), paint(c, a=a, stroke=7, cap=skia.Paint.kRound_Cap))
        return pts[-1]
    kn = win(t, T_NEIGH - 0.15, T_ORD[0] - 0.2, 0.2, 0.3)
    if kn > 0:
        e = arc(1, 2, RED, kn, eout(lin(t, T_NEIGH - 0.15, T_NEIGH + 0.3)), r=TAG_R + 40)
        cross_icon(cv, e[0] + 10, e[1] - 30, 40, RED, a=kn * appear(t, T_NEIGH + 0.2))
    ks = win(t, T_SKIPS - 0.15, T_ORD[0] - 0.2, 0.2, 0.3)
    if ks > 0:
        e = arc(1, 3, GREEN, ks, eout(lin(t, T_SKIPS - 0.15, T_SKIPS + 0.4)), r=TAG_R + 62)
        check_icon(cv, e[0] + 40, e[1], 40, GREEN, a=ks * appear(t, T_SKIPS + 0.3))
    # sequence tiles
    k = win(t, T_ORD[0] - 0.3, T_EIGHTY - 0.2, 0.25, 0.3)
    if k > 0:
        f = font("inter_blk", 40)
        n, w, gap = 9, 78, 14
        x0 = (W - (n * w + (n - 1) * gap)) / 2
        for i, num in enumerate(ORDER):
            on = appear(t, T_ORD[i] - 0.05, 0.2)
            lit = clamp(1 - (t - T_ORD[i]) / 0.6) if t >= T_ORD[i] - 0.03 else 0
            x = x0 + i * (w + gap)
            rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, 1215, w, 78), 16, 16)
            c = AMBER
            cv.drawRRect(rr, paint(mix(hx("#0b111c"), shade(c, 0.5), lit), a=0.9 * k))
            cv.drawRRect(rr, paint(mix(hx("#3a4252"), c, max(on * 0.6, lit)), a=k, stroke=2.6))
            draw_text(cv, str(num), x + w / 2, 1268, f, mix(MUTED, INK, on), a=k, align="center")
        tk = appear(t, T_ORD[5] - 0.25)
        if tk > 0:
            xm = x0 + 5 * (w + gap) - gap / 2
            cv.drawLine(xm, 1205, xm, 1303, paint(YEL, a=k * tk, stroke=3))
            draw_text(cv, "TURN 1", x0, 1340, font("inter_xb", 22), MUTED, a=k, tracking=3)
            draw_text(cv, "TURN 2", x0 + n * w + (n - 1) * gap, 1340, font("inter_xb", 22), MUTED, a=k * tk,
                      align="right", tracking=3)


def star_polygon(cv, t, cx, cy, s, ke):
    """Skip-one path over the 9 cylinder tags: the {9/2} star."""
    k = win(t, T_SKIPPING - 0.2, T_TRY + 0.1, 0.2, 0.35) * ke
    if k <= 0:
        return
    seq = ORDER + [1]
    pts = np.array([tag_xy(c, cx, cy, s, r=TAG_R - 20) for c in seq])
    prog = ease(lin(t, T_SKIPPING - 0.1, T_CYL_K + 0.6)) * (len(seq) - 1)
    for i in range(len(seq) - 1):
        f = clamp(prog - i)
        if f <= 0:
            break
        p0, p1 = pts[i], pts[i] + (pts[i + 1] - pts[i]) * f
        cv.drawLine(*p0, *p1, paint(YEL, a=0.45 * k, stroke=16, blur=7))
        cv.drawLine(*p0, *p1, paint(YEL, a=k, stroke=6, cap=skia.Paint.kRound_Cap))
    done = appear(t, T_CYL_K + 0.6)
    if done > 0:
        pill(cv, 540, 300, "ALL 9 · EQUAL GAPS", font("inter_xb", 32), INK, border=GREEN, a=k * done, align="center",
             tracking=2, dot=GREEN)


def eight_ring(cv, t, cx, cy, s, ke):
    k = win(t, T_EIGHT_K - 0.25, T_OUT + 0.2, 0.25, 0.35) * ke
    if k <= 0:
        return
    pts = {c: tag_xy(c, cx, cy, s, n=8, r=TAG_R - 20) for c in range(1, 9)}
    # faint ring of 8 heads
    for c in range(1, 9):
        x, y = tag_xy(c, cx, cy, s, n=8, r=270)
        cv.save()
        cv.translate(x, y)
        cv.rotate(axis_deg(c, 8))
        cv.drawRoundRect(skia.Rect.MakeLTRB(-44, -40, 44, 40), 12, 12, paint(hx("#5b667a"), a=0.8 * k))
        cv.restore()
    seq = [1, 3, 5, 7, 1]
    prog = ease(lin(t, T_EIGHT_K + 0.05, T_GAPS - 0.1)) * 4
    for i in range(4):
        f = clamp(prog - i)
        if f <= 0:
            break
        p0 = np.array(pts[seq[i]])
        p1 = p0 + (np.array(pts[seq[i + 1]]) - p0) * f
        cv.drawLine(*p0, *p1, paint(RED, a=0.45 * k, stroke=16, blur=7))
        cv.drawLine(*p0, *p1, paint(RED, a=k, stroke=6, cap=skia.Paint.kRound_Cap))
    for c in range(1, 9):
        x, y = pts[c]
        miss = c % 2 == 0
        draw_tag(cv, x, y, c, k, lit=0.0 if miss else appear(t, T_EIGHT_K + 0.1 * c), c=RED)
    km = appear(t, T_GAPS - 0.3)
    if km > 0:
        pill(cv, 540, 300, "SKIP ONE · BACK TO 1 AFTER 4", font("inter_xb", 30), INK, border=RED, a=k * km,
             align="center", tracking=2, dot=RED)


def gap_timeline(cv, t, ke):
    k = win(t, T_EIGHTY - 0.2, T_OUT + 0.2, 0.25, 0.35) * ke
    if k <= 0:
        return
    x0, x1 = 210, 900
    rows = [("9 CYL", [FIRE_ANG[c] for c in ORDER], T_EIGHTY, GREEN, True),
            ("8 CYL", EIGHT_FIRE, T_GAPS, RED, False)]
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(70, 1165, 870, 245), 22, 22)
    cv.drawRRect(rr, paint(hx("#0b111c"), a=0.9 * k))
    cv.drawRRect(rr, paint(hx("#2a3446"), a=k, stroke=2))
    draw_text(cv, "FIRING ACROSS TWO TURNS (720°)", 96, 1203, font("inter_xb", 22), MUTED, a=k, tracking=3)
    for ri, (name, angs, t0, c, even) in enumerate(rows):
        y = 1265 + ri * 92
        kr = appear(t, t0) * k
        if kr <= 0:
            continue
        draw_text(cv, name, 96, y + 10, font("inter_xb", 28), INK, a=kr, tracking=2)
        cv.drawLine(x0, y, x1, y, paint(hx("#3a4559"), a=kr, stroke=3))
        xs = [x0 + (x1 - x0) * a_ / 720.0 for a_ in angs]
        for i, xx in enumerate(xs):
            ki = appear(t, t0 + 0.07 * i, 0.2) * kr
            cv.drawLine(xx, y - 22, xx, y + 22, paint(c if even else INK, a=ki, stroke=6, cap=skia.Paint.kRound_Cap))
        if even:
            kl = appear(t, T_DEGREES)
            for i in range(len(xs) - 1):
                draw_text(cv, "80°", (xs[i] + xs[i + 1]) / 2, y - 30, font("inter_xb", 21), GREEN, a=kr * kl,
                          align="center")
            check_icon(cv, 900, y - 50, 30, GREEN, a=kr * appear(t, T_TURNS_K), prog=eout(lin(t, T_TURNS_K,
                                                                                               T_TURNS_K + 0.4)))
        else:
            ku = appear(t, T_UNEVEN - 0.1)
            for i in range(len(xs) - 1):
                g = angs[i + 1] - angs[i]
                bad = abs(g - 90) > 1
                cc = RED if bad else MUTED
                if bad:
                    cv.drawLine(xs[i] + 6, y, xs[i + 1] - 6, y, paint(RED, a=kr * ku, stroke=8))
                draw_text(cv, f"{g:.0f}°", (xs[i] + xs[i + 1]) / 2, y - 30, font("inter_xb", 21), cc,
                          a=kr * (ku if bad else appear(t, T_GAPS + 0.3)), align="center")
            g_last = 720 - angs[-1] + angs[0]
            draw_text(cv, f"+{g_last:.0f}°", x1 + 2, y - 30, font("inter_xb", 21), RED, a=kr * ku, align="right")


def outro_overlay(cv, t, ke):
    k = win(t, T_STACK - 0.1, T_END + 0.3, 0.25, 0.3) * ke
    if k <= 0:
        return
    pill(cv, 540, 1240, "2 ROWS × 9 = 18 CYLINDERS", font("inter_xb", 32), INK, border=CYAN,
         a=k * appear(t, T_EIGHTEEN), align="center", tracking=2, dot=CYAN)
    pill(cv, 540, 1320, "R-2800 DOUBLE WASP", font("inter_xb", 26), INK, border=YEL, a=k * appear(t, T_DOUBLE),
         align="center", tracking=3)


def draw_header(cv, t):
    k = win(t, T_THERE - 0.2, T_END, 0.3, 0.3)
    sec = [(T_WHAT, "INSIDE A 9-CYLINDER RADIAL", RED), (T_STAR, "A STAR OF CYLINDERS", CYAN),
           (T_PIN_L, "ONE CRANK PIN", YEL), (T_MA_L, "MASTER + LINK RODS", YEL), (T_ST_L, "FOUR-STROKE", AMBER),
           (T_RE, "WHO FIRES NEXT?", RED), (T_OR_L, "SKIP ONE", AMBER), (T_KEY, "WHY ODD WORKS", GREEN),
           (T_TRY, "NOW TRY EIGHT", RED), (T_OUT, "TWO ROWS", CYAN)]
    txt, c = "", RED
    for ts, s_, cc in sec:
        if t >= ts - 0.1:
            txt, c = s_, cc
    if txt:
        brand.status_pill(cv, k, txt, c)
    # turn counter during the stroke beat
    kt = win(t, T_INTAKE - 0.2, T_RE, 0.25, 0.3)
    if kt > 0:
        th = crank(t)
        turns = clamp((th - 1080) / 720.0, 0, 1) * 2
        brand.readout(cv, kt, f"{turns:.1f}", "CRANK TURNS", frac=turns / 2, bar_color=AMBER)
    ko = win(t, T_ORD[0] - 0.2, T_LANDS, 0.25, 0.3)
    if ko > 0:
        d = clamp(crank(t) - _B, 0, 720)
        brand.readout(cv, ko, f"{d:.0f}°", "CRANK DEGREES", frac=d / 720.0, bar_color=AMBER)
    na = win(t, T_THERE, T_INTAKE - 0.3, 0.3, 0.3)
    if na > 0:
        brand.note(cv, "ANIMATION SLOWED · SIMPLIFIED", na, dy=-60)


# ================================================================== draw
def draw(cv, t):
    ke = 1 - current.ending_k(t)
    wk = world_k(t)
    xr = xray(t)
    cx, cy, s = eng_pose(t)
    th = crank(t)
    draw_world(cv, t, wk)
    draw_plane_back(cv, t, wk)
    C = P = None
    # rear row (outro): staggered by 20 degrees, dimmer, behind
    kr = ease(lin(t, T_STACK - 0.2, T_ROWS_O + 0.4)) * ke
    if kr > 0:
        draw_engine(cv, t, cx + 44 * s, cy - 48 * s, s * 0.96, n=9, a=kr * 0.75, xr=0.15, theta=th + 180, rot0=20.0,
                    nose=0.0)
    if t < T_WHAT + 0.6:
        cur, prev, w = n_hook(t)
        if w < 1:
            draw_engine(cv, t, cx, cy, s, n=prev, a=(1 - w), xr=xr, theta=th, nose=1 - xr)
        res = draw_engine(cv, t, cx, cy, s, n=cur, a=w if w < 1 else 1.0, xr=xr, theta=th, nose=1 - xr,
                          fires=lambda k: fire_k(t, k))
        if cur == 9 and res:
            C, P = res[0], res[1]
    else:
        e8 = ease(lin(t, T_EIGHT_K - 0.25, T_EIGHT_K + 0.2)) * (1 - ease(lin(t, T_STACK - 0.4, T_STACK + 0.1)))
        a_eng = ke * (1 - 0.82 * e8)
        res = draw_engine(cv, t, cx, cy, s, n=9, a=a_eng, xr=xr, theta=th, hl=highlights(t), dim=dim_fn(t),
                          fires=lambda k: fire_k(t, k), ch1=chamber1(t, th))
        if res:
            C, P = res[0], res[1]
    draw_prop(cv, t, cx, cy, s, a=1 - ease(lin(t, T_WHAT - 0.05, T_WHAT + 0.45)))
    if t < T_WHAT + 0.4:
        draw_hook_overlay(cv, t, cx, cy, s)
    # cylinder tags with firing lights (rehook onward)
    kt = win(t, T_RE - 0.1, T_TRY - 0.1, 0.3, 0.3) * ke
    if kt > 0:
        for kk in range(1, 10):
            x, y = tag_xy(kk, cx, cy, s)
            draw_tag(cv, x, y, kk, kt, lit=fire_k(t, kk, 0.55), c=AMBER)
    if t > T_THERE - 0.3 and C is not None:
        labels(cv, t, cx, cy, s, C, P)
    q_mark(cv, t, T_NEXT - 0.1, T_OR_L + 0.2, cx + s * 120, cy - s * 30)
    stroke_overlay(cv, t)
    order_overlay(cv, t, cx, cy, s)
    star_polygon(cv, t, cx, cy, s, ke)
    eight_ring(cv, t, cx, cy, s, ke)
    gap_timeline(cv, t, ke)
    outro_overlay(cv, t, ke)
    brand.stamp(cv, t, "NO ROOM", T_CANT - 0.05, dur=T_MA_L - T_CANT + 0.1, center=(540, 1250), color=RED)
    brand.stamp(cv, t, "UNEVEN", T_UNEVEN - 0.05, dur=T_OUT - T_UNEVEN, center=(540, 760), color=RED)
    draw_header(cv, t)


# ================================================================== sound (synthesized; ElevenLabs paused)
SR = 48000
SFX_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sfx")


def _radial_note(dur, rpm_fn, rows=1, seed=3, bright=0.0):
    """Radial exhaust note from the firing model: one pulse every 80 crank degrees per row (order 1-3-5-7-9-2-4-6-8),
    each cylinder with its own small level and timing scatter (short individual stacks) -> the classic lope."""
    from scipy import signal
    N = int(dur * SR)
    tt = np.arange(N) / SR
    rpm = np.interp(tt, tt[::64], np.array([rpm_fn(x) for x in tt[::64]]))
    ang = np.cumsum(rpm * 6.0 / SR)
    x = np.zeros(N)
    rng = np.random.default_rng(seed)
    gains = rng.uniform(0.75, 1.1, 18)
    for r in range(rows):
        for c in range(1, 10):
            m = FIRE_ANG[c] + r * 40.0
            j = np.floor((ang - m) / 720.0)
            idx = np.where(np.diff(j) > 0)[0] + 1
            for i in idx:
                gap = 60.0 / rpm[i] * 80.0 / 360.0 / rows
                i2 = i + int(rng.uniform(0, 0.08) * gap * SR)
                if i2 >= N:
                    continue
                tau = min(0.018, 0.45 * gap)
                n = min(N - i2, int(6 * tau * SR))
                e = np.exp(-np.arange(n) / (tau * SR))
                x[i2:i2 + n] += gains[c - 1 + 9 * r] * rng.uniform(0.85, 1.1) * e * (
                    0.6 + 0.4 * rng.standard_normal(n))
    b, a = signal.butter(2, [30 / (SR / 2), (600 + 2600 * bright) / (SR / 2)], "band")
    y = signal.lfilter(b, a, x)
    y = np.tanh(1.7 * y / (np.abs(y).max() + 1e-9))
    # prop swish
    sw = signal.lfilter(*signal.butter(2, [300 / (SR / 2), 1800 / (SR / 2)], "band"), rng.standard_normal(N))
    y = y + 0.12 * sw / (np.abs(sw).max() + 1e-9)
    n = int(0.08 * SR)
    y[:n] *= np.linspace(0, 1, n)
    y[-n:] *= np.linspace(1, 0, n)
    return (y / (np.abs(y).max() + 1e-9) * 0.85).astype(np.float32)


def _pop():
    """One firing in the slowed schematic: a soft low thump with a little crackle."""
    from scipy import signal
    rng = np.random.default_rng(11)
    n = int(0.5 * SR)
    tt = np.arange(n) / SR
    body = signal.lfilter(*signal.butter(2, 180 / (SR / 2)), rng.standard_normal(n)) * np.exp(-tt / 0.07) * 4
    body += 0.6 * np.sin(TAU * 70 * tt) * np.exp(-tt / 0.09)
    crk = signal.lfilter(*signal.butter(2, 2500 / (SR / 2), "high"), rng.standard_normal(n)) * np.exp(-tt / 0.05)
    x = body + 0.25 * crk
    x = x / (np.abs(x).max() + 1e-9) * 0.85
    x[-200:] *= np.linspace(1, 0, 200)
    return x.astype(np.float32)


def _hook_rpm(x):
    return 950 + 650 * clamp((x - 3.8) / 2.5) ** 1.5


CUES = {
    "hook_run": (0.0, T_WHAT + 0.9, _hook_rpm, 1, 0.2),
    "outro_run": (T_STACK - 0.2, T_END + 0.6, lambda x: 1100 + 900 * min(x / 3.0, 1) ** 1.4, 2, 0.4),
}


def _make_sfx():
    import soundfile as sf
    os.makedirs(SFX_DIR, exist_ok=True)
    for i, (name, (t0, t1, fn, rows, br)) in enumerate(CUES.items()):
        sf.write(os.path.join(SFX_DIR, f"{name}.wav"), _radial_note(max(t1 - t0, 0.5), fn, rows, 31 + i, br), SR)
    sf.write(os.path.join(SFX_DIR, "pop.wav"), _pop(), SR)


BEAT_ANCHOR = T_ORD[0]
MUSIC_START = T_WHAT


def sound():
    _make_sfx()
    sfx = [(0.0, "hook_run", 0.6), (CUES["outro_run"][0], "outro_run", 0.42)]
    # one pop per firing event in the schematic (louder during the stroke and order beats)
    for k in range(1, 10):
        for tf in FIRES[k]:
            if tf > T_STACK - 0.3:
                continue
            loud = (T_FOUR_S - 0.3 <= tf <= T_RE) or (T_ORD[0] - 0.1 <= tf <= T_ORD[-1] + 0.2)
            if k != 1 and T_FOUR_S - 0.3 <= tf <= T_RE:
                loud = False
            sfx.append((tf - 0.01, "pop", 0.42 if loud else 0.16))
    sfx += [(T_FIVE - 0.05, "tick", 0.3), (T_SEVEN - 0.05, "tick", 0.3), (T_NINE - 0.05, "tick", 0.3),
            (T_NEVER - 0.05, "impact", 0.3), (T_WHAT - 0.1, "whoosh_big", 0.3), (T_RING - 0.05, "whoosh_up", 0.2),
            (T_WIND - 0.1, "hiss", 0.25), (T_CPIN - 0.05, "tick", 0.3), (T_CANT - 0.05, "impact", 0.3),
            (T_MASTER - 0.05, "clunk", 0.35), (T_LINK - 0.05, "tick", 0.25), (T_PINNED - 0.05, "clunk", 0.25),
            (T_ONCE - 0.05, "impact", 0.28), (T_NEXT - 0.1, "whoosh_down", 0.2), (T_NEIGH, "tick", 0.3),
            (T_SKIPS, "tick", 0.3), (T_SKIPPING - 0.05, "whoosh_up", 0.2), (T_CYL_K + 0.5, "impact_long", 0.38),
            (T_EIGHT_K - 0.05, "whoosh_down", 0.25), (T_UNEVEN - 0.05, "impact", 0.32),
            (T_STACK - 0.05, "whoosh_big", 0.3), (T_EIGHTEEN - 0.05, "tick", 0.3)]
    return {"build": (T_RE, T_CYL_K + 0.5), "drop": (T_CYL_K + 0.5, T_OUT - 0.05), "sfx": sfx, "music_gain": 0.5}
