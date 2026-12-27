"""How a jet engine (high-bypass turbofan) works: visuals + sound plan. Every cue is tied to a narration word.

One 3D model, one camera that moves:
  HOOK   (hook)    Night takeoff roll. Camera just ahead of the left wing, looking into the intake of the engine:
                   spinning fan + spinner, pylon and wing above, runway edge lights streaming past. On "never" the
                   camera swings toward the side and the nacelle goes x-ray: a small glowing core inside, cold cyan
                   air streaming AROUND it. On "pushing" a forward THRUST arrow with a yellow "?".
  WHAT   (what)    The world fades to the blueprint; camera settles on a long 3/4 side view of the same engine.
  FAN    (fan)     Fan highlighted, air swallowed in front, splitter lip lights on "splits", two streams.
  CORE   (core)    Core stream only; booster + 5 HP compressor rows; dots bunch up (lower speed, same mass flow);
                   pressure readout 1x -> 40x.
  BURN   (burn)    Fuel spray, combustor flame, gas turns amber/red and speeds up through the turbines.
  SHAFTS (shafts)  Outer HP shaft glows linking HP turbine -> HP compressor; then a power pulse runs along the inner
                   LP shaft from the rear turbine all the way forward to the fan.
  REHOOK (rehook)  Core dims, bypass streams brighten, "?".
  BYPASS (bypass)  Bypass duct label, 10 : 1 air tally panel.
  KEY    (key)     Thrust bar: cold bypass air = MOST; comparison panel (lots of air a little faster vs a little air
                   very fast); QUIETER chip.
  OUTRO  (outro)   Fire -> turbine -> shaft -> fan pulse, then the end card.
Kinematics: two spools. LP spool (fan, booster, LP turbine, inner shaft) and HP spool (HP compressor, HP turbine,
outer shaft) turn the same way at different (slowed) speeds. Particle streams use a speed profile along the path
with a constant release interval, so dots bunch up where the gas slows (compressor) and spread where it speeds up.
Audio synthesized here (takeoff roar with fan whine, ignition whoomp, steady core rumble).
"""
import math
import os

import numpy as np
import skia

from ev import brand, current, look
from ev.current import tl
from ev.gfx import *
from ev.parts import rev, ring_front, wheel, resample, path_len, point_at

F, L = tl.find, tl.line
T_TOTAL = tl.total
T_END, T_TOPIC = current.t_end, current.t_topic
TAU = 2 * math.pi

# ================================================================== cue times
T_THRUST_H = F("hook", "thrust")
T_NEVER = F("hook", "never")
T_FIRE_H = F("hook", "fire")
T_SO_H = F("hook", "so")
T_PUSHING = F("hook", "pushing")
T_PLANE_H = F("hook", "plane")
T_WHAT = L("what")["start"]
T_REALLY = F("what", "really")
T_WORKS = F("what", "works")
T_FAN_L = L("fan")["start"]
T_FAN = F("fan", "fan")
T_SWALLOWS = F("fan", "swallows")
T_AIR1 = F("fan", "air")
T_SPLITS = F("fan", "splits")
T_PATHS = F("fan", "paths")
T_CORE_L = L("core")["start"]
T_SHARE = F("core", "share")
T_COREW = F("core", "core")
T_ROWS = F("core", "rows")
T_COMPRESSOR = F("core", "compressor")
T_SQUEEZE = F("core", "squeeze")
T_FORTY = F("core", "forty")
T_PRESSURE = F("core", "pressure")
T_BURN_L = L("burn")["start"]
T_FUEL = F("burn", "fuel")
T_BURNS = F("burn", "burns")
T_HOT = F("burn", "hot")
T_BLASTS = F("burn", "blasts")
T_TURBINES = F("burn", "turbines")
T_SPINS = F("burn", "spins")
T_SH_L = L("shafts")["start"]
T_FIRST = F("shafts", "first")
T_DRIVES = F("shafts", "drives")
T_COMP2 = F("shafts", "compressor")
T_REAR = F("shafts", "rear")
T_INNER = F("shafts", "inner")
T_SHAFT = F("shafts", "shaft")
T_RUNS = F("shafts", "runs")
T_FORWARD = F("shafts", "forward")
T_FAN2 = F("shafts", "fan")
T_RE = L("rehook")["start"]
T_AROUND_R = F("rehook", "around")
T_FIRE_R = F("rehook", "fire")
T_BY_L = L("bypass")["start"]
T_OUTER = F("bypass", "outer")
T_BYPASSW = F("bypass", "bypass")
T_NEWEST = F("bypass", "newest")
T_TEN = F("bypass", "ten")
T_AROUND_B = F("bypass", "around")
T_THROUGH = F("bypass", "through")
T_KEY = L("key")["start"]
T_COLD = F("key", "cold")
T_MOST = F("key", "most")
T_THRUSTK = F("key", "thrust")
T_LOT = F("key", "lot")
T_LITTLE1 = F("key", "little", 0)
T_WASTES = F("key", "wastes")
T_LITTLE2 = F("key", "little", 1)
T_VERY = F("key", "very")
T_QUIETER = F("key", "quieter")
T_OUT = L("outro")["start"]
T_ONLY = F("outro", "only")
T_SPINS_O = F("outro", "spins")
T_FAN_O = F("outro", "fan")
T_FIRE_O = F("outro", "fire", 1)
T_AIR_O = F("outro", "air")
T_PUSHES_O = F("outro", "pushes")


def appear(t, t0, d=0.4):
    return eout(lin(t, t0 - 0.15, t0 + d))


# ================================================================== geometry (model units; X = axis, +X = intake)
SPIN_AS, SPIN_RS = [478, 462, 438, 404], [0, 30, 52, 64]
FAN_NOSE, FAN_BACK, FAN_HUB, FAN_TIP, FAN_NB = 408.0, 372.0, 66.0, 262.0, 18
NAC_AS = [505, 492, 470, 420, 250, 90, 30]
NAC_RS = [286, 302, 310, 314, 312, 296, 280]
NAC_IN = 284.0                                   # intake inner radius (lip)
CORE_AS = [352, 340, 300, 160, 20, -120, -250, -330]
CORE_RS = [140, 150, 162, 166, 168, 162, 148, 132]
PLUG_AS, PLUG_RS = [-150, -260, -340, -420], [86, 78, 56, 6]
BOOST = [(338.0, 76.0, 132.0), (312.0, 78.0, 130.0)]                  # (X, hub, tip) LP booster
HPC = [(262.0, 82.0, 128.0), (230.0, 86.0, 124.0), (198.0, 90.0, 120.0), (166.0, 93.0, 117.0), (134.0, 96.0, 114.0)]
COMB_X0, COMB_X1, COMB_R0, COMB_R1 = 110.0, 20.0, 92.0, 130.0
HPT = [(-5.0, 92.0, 130.0)]
LPT = [(-55.0, 86.0, 134.0), (-95.0, 84.0, 140.0), (-135.0, 82.0, 144.0)]
LP_SHAFT = (-160.0, 400.0, 17.0)
HP_SHAFT = (-15.0, 272.0, 32.0)

C_FAN = hx("#a9b6c8")
C_COMP = hx("#9aa8bd")
C_TURB = hx("#7a706a")
C_NAC = hx("#33445f")

# ================================================================== spools (slowed)
LP_KEYS = [(0, 2.4), (T_NEVER, 2.4), (T_WHAT + 0.4, 0.42), (T_TOTAL, 0.42)]
HP_KEYS = [(0, 3.2), (T_NEVER, 3.2), (T_WHAT + 0.4, 0.75), (T_TOTAL, 0.75)]


def _integ(keys):
    ts = np.arange(0, T_TOTAL + 1.0, 1 / 600)
    om = np.array([smooth(x, keys) for x in ts])
    return ts, np.concatenate([[0.0], np.cumsum(om[:-1]) / 600]) * TAU


_TS, _LPT = _integ(LP_KEYS)
_, _HPT = _integ(HP_KEYS)


def th_lp(t):
    return float(np.interp(t, _TS, _LPT))


def th_hp(t):
    return float(np.interp(t, _TS, _HPT))


def check_physics():
    bad = []
    if smooth(T_WHAT + 1, LP_KEYS) >= smooth(T_WHAT + 1, HP_KEYS):
        bad.append("LP spool should turn slower than HP spool")
    return bad


# ================================================================== camera
CAM_HOOK = dict(yaw=-24.0, pitch=7.0, s=1.25, ox=690.0, oy=900.0)
CAM_XRAY = dict(yaw=-44.0, pitch=9.0, s=1.05, ox=590.0, oy=860.0)
CAM_SYS = dict(yaw=-62.0, pitch=14.0, s=0.86, ox=575.0, oy=790.0)


def _lerp_cam(a, b, k):
    return {key: a[key] * (1 - k) + b[key] * k for key in a}


def cam(t):
    k1 = ease(lin(t, T_NEVER - 0.1, T_FIRE_H + 0.5))
    k2 = ease(lin(t, T_WHAT - 0.1, T_WORKS + 0.2))
    c = _lerp_cam(_lerp_cam(CAM_HOOK, CAM_XRAY, k1), CAM_SYS, k2)
    return Proj(c["ox"], c["oy"], c["s"], yaw=c["yaw"], pitch=c["pitch"])


PJS = Proj(CAM_SYS["ox"], CAM_SYS["oy"], CAM_SYS["s"], yaw=CAM_SYS["yaw"], pitch=CAM_SYS["pitch"])


def xray(t):
    return ease(lin(t, T_NEVER, T_FIRE_H + 0.2))


def world_k(t):
    """Real-world layer (sky, runway, wing) strength."""
    return 1 - ease(lin(t, T_WHAT, T_WORKS + 0.1))


# ================================================================== streams
def _path(pts_xr, n=240, sign=-1):
    """Model-space path in the z=0 section plane from (X, r) points; sign -1 = upper half, +1 = lower."""
    P = np.array([[x, sign * r, 0.0] for x, r in pts_xr], float)
    from ev.parts import spline
    return spline(P, n)


BYP_R = (196.0, 232.0, 266.0)
CORE_XR = [(660, 108), (470, 108), (380, 104), (345, 106), (300, 106), (230, 106), (150, 106), (100, 110),
           (60, 112), (20, 112), (-20, 112), (-80, 112), (-140, 114), (-230, 106), (-330, 96), (-460, 88), (-620, 82)]


def _byp_xr(r):
    return [(660, r), (470, r), (380, r), (200, r - 4 + (r - 196) * 0.1), (40, r - 10 + (r - 196) * 0.02),
            (-120, r * 0.93), (-300, r * 0.9), (-560, r * 0.88)]


def _speed_profile(P, kind):
    X = P[:, 0]
    if kind == "core":
        v = np.interp(X, [-620, -330, -140, 20, 100, 134, 262, 345, 660],
                      [260, 240, 190, 120, 50, 52, 85, 120, 125])
    else:
        v = np.interp(X, [-560, 20, 360, 660], [160, 150, 125, 125])
    return v


class Stream:
    def __init__(self, xr, kind, dt, sign, seed=0):
        self.P = _path(xr, 260, sign)
        seg = np.linalg.norm(np.diff(self.P, axis=0), axis=1)
        self.s = np.concatenate([[0], np.cumsum(seg)])
        v = _speed_profile(self.P, kind)
        vm = 0.5 * (v[1:] + v[:-1])
        self.tau = np.concatenate([[0], np.cumsum(seg / vm)])       # time to reach each point
        self.dt = dt
        self.kind = kind
        self.off = np.random.default_rng(seed).uniform(0, dt)

    def pts(self, t, t_start=0.0):
        """Model points + path fraction u of all live particles."""
        T = self.tau[-1]
        k0 = math.floor((t - T - self.off) / self.dt)
        k1 = math.floor((t - self.off) / self.dt)
        out = []
        for k in range(k0, k1 + 1):
            e = k * self.dt + self.off
            if e < t_start:
                continue
            age = t - e
            if age < 0 or age > T:
                continue
            i = int(np.searchsorted(self.tau, age))
            i = min(max(i, 1), len(self.tau) - 1)
            f = (age - self.tau[i - 1]) / max(self.tau[i] - self.tau[i - 1], 1e-9)
            p = self.P[i - 1] * (1 - f) + self.P[i] * f
            out.append((p, age / T, p[0]))
        return out


BYP = [Stream(_byp_xr(r), "byp", 0.17, sg, seed=i * 2 + (sg > 0)) for i, r in enumerate(BYP_R) for sg in (-1, 1)]
CORE = [Stream(CORE_XR, "core", 0.17, sg, seed=11 + (sg > 0)) for sg in (-1, 1)]
HOT = hx("#ff5a2a")


def core_color(X, t):
    burn = ease(lin(t, T_BURNS - 0.1, T_BURNS + 0.5)) if t < T_OUT + 20 else 1
    heat_c = clamp((X - 140) / -60)                           # compression heats it a little
    c = mix(CYAN, hx("#7fe0ff"), 0.4 * heat_c * ease(lin(t, T_SQUEEZE, T_PRESSURE)))
    if X < 70:
        f = clamp((70 - X) / 60)
        hot = mix(AMBER, HOT, clamp((20 - X) / 120))
        hot = mix(hot, hx("#ff9a5a"), clamp((-330 - X) / 250))
        c = mix(c, hot, f * burn)
    return c


def draw_streams(cv, pj, t, a_byp, a_core, start_byp=-10.0, start_core=-10.0, r=5.2):
    if a_byp > 0:
        for st in BYP:
            for p, u, X in st.pts(t, start_byp):
                q = pj(*p)
                e = clamp(min(u, 1 - u) / 0.05)
                aa = a_byp * e
                cv.drawCircle(q[0], q[1], r * 2.1, paint(CYAN, a=0.3 * aa, blur=r))
                cv.drawCircle(q[0], q[1], r, paint(CYAN, a=aa))
    if a_core > 0:
        for st in CORE:
            for p, u, X in st.pts(t, start_core):
                q = pj(*p)
                e = clamp(min(u, 1 - u) / 0.05)
                c = core_color(X, t)
                aa = a_core * e
                cv.drawCircle(q[0], q[1], r * 2.2, paint(c, a=0.35 * aa, blur=r))
                cv.drawCircle(q[0], q[1], r, paint(c, a=aa))


# ================================================================== engine drawing
def blade_row(cv, pj, X, hub, tip, nb, th, base, w=12.0, a=1.0, hl=0.0, hl_c=YEL, twist=0.35, blur=0):
    rim = mix(shade(base, 0.6), hl_c, hl) if hl > 0 else None
    wheel(cv, pj, "x", (0, 0), X + w / 2, X - w / 2, lambda s: hub, lambda s: tip, nb, th, base,
          blade=shade(base, 1.05), twist=twist, bp_r=hub, bp_t=2.0, alpha=a, rim=rim, rim_a=0.9 * hl, n_s=4,
          blur=blur, blur_step=0.06)


def draw_engine(cv, pj, t, a=1.0, hl=None, xr=1.0, fan_a=1.0, core_dim=0.0, flame=0.0, blur=0):
    """Far -> near painter's order (exhaust far, intake near)."""
    if a <= 0:
        return
    hl = hl or {}
    lp, hp = th_lp(t), th_hp(t)
    cv.saveLayerAlpha(None, int(255 * clamp(a)))
    core_a = (1 - 0.55 * core_dim) * xr
    if core_a > 0.01:
        cv.saveLayerAlpha(None, int(255 * clamp(core_a)))
        # exhaust plug
        rev(cv, pj, "x", (0, 0), PLUG_AS, PLUG_RS, hx("#5a5f6b"))
        # shafts (inner LP longer than HP)
        x0, x1, r = LP_SHAFT
        rev(cv, pj, "x", (0, 0), [x0, x1], [r, r], STEEL, edge=mix(shade(STEEL, 0.3), RED, hl.get("lp", 0)),
            edge_w=1.5 + 2.5 * hl.get("lp", 0), glow=hl.get("lp", 0))
        x0, x1, r = HP_SHAFT
        rev(cv, pj, "x", (0, 0), [x0, x1], [r, r], hx("#7d8798"),
            edge=mix(shade(STEEL, 0.3), YEL, hl.get("hp", 0)), edge_w=1.5 + 2.5 * hl.get("hp", 0),
            glow=hl.get("hp", 0))
        # turbines (far end first)
        tc = mix(C_TURB, hx("#c0552a"), 0.5 * flame)
        for X, h, tp in LPT[::-1]:
            blade_row(cv, pj, X, h, tp, 30, lp, tc, hl=hl.get("lpt", 0), hl_c=RED)
        for X, h, tp in HPT:
            blade_row(cv, pj, X, h, tp, 34, hp, tc, hl=hl.get("hpt", 0))
        # combustor (annular liner) + flame
        fl = flame * (0.85 + 0.15 * math.sin(t * 23) * math.sin(t * 7.3))
        rev(cv, pj, "x", (0, 0), [COMB_X1, COMB_X1 + 10, COMB_X0 - 10, COMB_X0], [COMB_R0 + 8, COMB_R1 - 4,
            COMB_R1 - 4, COMB_R0 + 8], mix(hx("#5a4a3e"), hx("#a8502a"), fl), fill_a=0.55,
            edge=mix(AMBER, YEL, hl.get("comb", 0)), edge_w=2.0, glow=0.3 + 0.7 * max(fl, hl.get("comb", 0)))
        if fl > 0:
            for sg in (-1, 1):
                for X in (40.0, 65.0, 90.0):
                    q = pj(X, sg * 111.0, 0)
                    cv.drawCircle(q[0], q[1], 34 * pj.s, paint(hx("#ff7a1a"), a=0.5 * fl, blur=16 * pj.s))
                    cv.drawCircle(q[0], q[1], 14 * pj.s, paint(hx("#ffe0a0"), a=0.55 * fl, blur=6 * pj.s))
        # compressors (HP then booster, far -> near)
        for X, h, tp in HPC:
            blade_row(cv, pj, X, h, tp, 34, hp, C_COMP, hl=hl.get("hpc", 0))
        for X, h, tp in BOOST[::-1]:
            blade_row(cv, pj, X, h, tp, 30, lp, C_COMP, hl=hl.get("boost", 0), hl_c=RED)
        cv.restore()
    # core cowl (glass)
    ce = mix(hx("#6d86ad"), YEL, hl.get("core", 0))
    rev(cv, pj, "x", (0, 0), CORE_AS, CORE_RS, hx("#2c3a52"), fill_a=0.16 + 0.3 * (1 - xr), edge=ce,
        edge_w=1.8 + 1.5 * hl.get("core", 0), glow=0.2 + hl.get("core", 0), alpha=0.35 + 0.65 * xr)
    # splitter lip
    sl = hl.get("split", 0)
    if sl > 0:
        ring_front(cv, pj, "x", (0, 0), CORE_AS[0], CORE_RS[0], YEL, width=5, alpha=sl)
        ring_front(cv, pj, "x", (0, 0), CORE_AS[0], CORE_RS[0], YEL, width=3, alpha=0.6 * sl, back=True)
    # nacelle (opaque in the hook, glass after the x-ray)
    nac_fill = 1.0 - 0.86 * xr
    rev(cv, pj, "x", (0, 0), NAC_AS, NAC_RS, C_NAC, fill_a=nac_fill, caps=False,
        edge=mix(hx("#7d93b5"), mix(CYAN, YEL, hl.get("nac", 0)), xr), edge_w=2.0 + 1.5 * hl.get("nac", 0),
        glow=0.15 * xr + hl.get("nac", 0))
    # intake: dark inner disc (only while the nacelle is solid), fan, spinner, lip
    if nac_fill > 0.05:
        pts = pj(*_ring(NAC_AS[0] - 4, NAC_IN))
        p = skia.Paint(AntiAlias=True)
        c0 = pj(NAC_AS[0], 0, 0)
        p.setShader(skia.GradientShader.MakeRadial(skia.Point(*c0), NAC_IN * pj.s,
                                                   [col(hx("#0a0f18")), col(hx("#1a2436"))]))
        cv.saveLayerAlpha(None, int(255 * clamp(nac_fill)))
        cv.drawPath(poly_path(pts), p)
        cv.restore()
    fhl = hl.get("fan", 0)
    wheel(cv, pj, "x", (0, 0), FAN_NOSE, FAN_BACK, lambda s: FAN_HUB, lambda s: FAN_TIP, FAN_NB, lp, C_FAN,
          blade=hx("#c6d1e0"), twist=0.5, bp_r=FAN_HUB, bp_t=3.0, alpha=fan_a, rim=mix(CYAN, YEL, fhl),
          rim_a=0.3 + 0.6 * fhl, n_s=6, blur=blur, blur_step=0.05)
    rev(cv, pj, "x", (0, 0), SPIN_AS, SPIN_RS, hx("#c9d3e2"), alpha=max(fan_a, 0.6))
    # spinner swirl mark (shows the LP rotation)
    q0 = pj(450, 0, 0)
    sw = np.array([pj(450 - 6 * u, -38 * u * math.cos(lp + 2.2 * u), -38 * u * math.sin(lp + 2.2 * u))
                   for u in np.linspace(0.05, 1, 12)])
    cv.drawPath(poly_path(sw, close=False), paint(hx("#2a3446"), a=0.7 * max(fan_a, 0.6), stroke=4 * pj.s,
                                                 cap=skia.Paint.kRound_Cap))
    ring_front(cv, pj, "x", (0, 0), NAC_AS[0], NAC_IN + 4, mix(hx("#c9d6ea"), CYAN, xr), width=3.0,
               alpha=0.9)
    cv.restore()


def _ring(X, r, n=72):
    th = np.linspace(0, TAU, n, endpoint=False)
    return np.full(n, X), r * np.cos(th), r * np.sin(th)


# ================================================================== hook world
def draw_world(cv, t, k, pj):
    if k <= 0:
        return
    cv.saveLayerAlpha(None, int(255 * k))
    HZ = 1060
    look.night_sky(cv, horizon=HZ, glow=hx("#3d6aff"), glow_a=0.25, t=t, stars=90)
    # tarmac
    p = skia.Paint()
    p.setShader(lin_grad((0, HZ), (0, H), [hx("#141a26"), hx("#06080d")]))
    cv.drawRect(skia.Rect.MakeLTRB(0, HZ, W, H), p)
    # distant airport lights on the horizon
    rng = np.random.default_rng(8)
    for x in rng.uniform(0, W, 40):
        cv.drawCircle(x, HZ - rng.uniform(2, 14), rng.uniform(1.2, 2.6), paint(hx("#ffd8a0"), a=0.6))
    # runway edge + centreline lights streaming toward the camera (takeoff roll)
    vp = np.array([700.0, HZ])
    for side, cx_ in ((-1, 0), (1, 0), (0, 0)):
        for j in range(14):
            d = ((j / 14.0) + t * 0.55) % 1.0
            z = d ** 2.4
            if side == 0:
                x = vp[0] + (-260) * z
            else:
                x = vp[0] + side * 1400 * z - 260 * z
            y = vp[1] + 700 * z
            rr = 1.5 + 9 * z
            c = hx("#fff1c9") if side else hx("#bfe6ff")
            cv.drawCircle(x, y, rr * 2.4, paint(c, a=0.25, blur=rr))
            cv.drawCircle(x, y, rr, paint(c, a=0.9))
            if z > 0.15:
                cv.drawLine(x, y, x - (x - vp[0]) * 0.06, y - (y - vp[1]) * 0.06,
                            paint(c, a=0.35, stroke=rr * 0.9, cap=skia.Paint.kRound_Cap))
    cv.restore()


def draw_wing(cv, t, k, pj):
    """Pylon + wing above the nacelle, attached to the nacelle top in screen space."""
    if k <= 0:
        return
    top_f = pj(380, -300, 0)
    top_b = pj(60, -290, 0)
    cv.saveLayerAlpha(None, int(255 * k))
    pyl = np.array([top_f + [0, 4], top_b + [0, 4], top_b + [30, -150], top_f + [60, -200]])
    pp = skia.Paint(AntiAlias=True)
    pp.setShader(lin_grad(tuple(top_f), tuple(top_b), [hx("#4a5f80"), hx("#24324a")]))
    cv.drawPath(poly_path(pyl), pp)
    wy = top_f[1] - 190
    wing = np.array([[-40, wy - 30], [W + 60, wy - 330], [W + 60, wy - 230], [-40, wy + 70]])
    wp = skia.Paint(AntiAlias=True)
    wp.setShader(lin_grad((0, wy - 300), (0, wy + 70), [hx("#2a3a58"), hx("#121a2a")]))
    cv.drawPath(poly_path(wing), wp)
    cv.drawLine(-40, wy + 70, W + 60, wy - 230, paint(hx("#7d93b5"), a=0.5, stroke=2))
    blink = 0.5 + 0.5 * math.sin(t * 7)
    look.bloom(cv, 120, wy + 40, 7, hx("#ffffff"), a=0.4 + 0.5 * blink)
    cv.restore()


def draw_hook_overlay(cv, t):
    k = win(t, T_PUSHING - 0.1, T_WHAT + 0.3, 0.25, 0.35)
    if k > 0:
        # forward thrust arrow under the engine (the intake faces forward = screen left)
        y = 1250.0
        x1 = 820 - 470 * eout(lin(t, T_PUSHING - 0.1, T_PUSHING + 0.4))
        cv.drawLine(820, y, x1, y, paint(GREEN, a=0.4 * k, stroke=34, blur=10))
        cv.drawLine(820, y, x1, y, paint(GREEN, a=k, stroke=18, cap=skia.Paint.kRound_Cap))
        tri = np.array([[x1 - 44, y], [x1, y - 36], [x1, y + 36]])
        cv.drawPath(poly_path(tri), paint(GREEN, a=k))
        pill(cv, 600, y + 70, "THRUST", font("inter_xb", 30), INK, border=GREEN, a=k, align="center", tracking=3)
        qk = appear(t, T_PLANE_H - 0.2)
        if qk > 0:
            s = 0.6 + 0.4 * eback(lin(t, T_PLANE_H - 0.3, T_PLANE_H + 0.1))
            cv.save()
            cv.translate(250, y + 50)
            cv.scale(s, s)
            draw_text(cv, "?", 0, 0, font("inter_blk", 150), YEL, a=qk * k, align="center", glow=16)
            cv.restore()
    kf = win(t, T_FIRE_H - 0.1, T_PUSHING - 0.1, 0.2, 0.3)
    if kf > 0:
        pj = cam(t)
        q = pj(60, 140, 0)
        pill(cv, 540, 1250, "COLD AIR GOES AROUND THE FIRE", font("inter_xb", 30), INK, border=CYAN, a=kf,
             align="center", tracking=2)


# ================================================================== schematic overlays
def S(X, r, z=0.0):
    return tuple(PJS(X, -r, z))


def S_lo(X, r, z=0.0):
    return tuple(PJS(X, r, z))


def labels(cv, t, ke):
    if ke <= 0:
        return
    lab = brand.label
    lab(cv, t, "FAN", S(390, 250), (90, 440), CYAN, T_FAN - 0.05, T_SPLITS - 0.25)
    lab(cv, t, "SPLITTER", S(352, 150), (90, 440), YEL, T_SPLITS - 0.05, T_CORE_L + 0.3)
    lab(cv, t, "CORE", S(200, 170), (420, 410), YEL, T_COREW - 0.05, T_ROWS + 0.4)
    lab(cv, t, "COMPRESSOR", S(200, 120), (90, 440), CYAN, T_COMPRESSOR - 0.05, T_BURN_L)
    lab(cv, t, "FUEL", S(105, 112), (420, 410), AMBER, T_FUEL - 0.05, T_HOT)
    lab(cv, t, "COMBUSTOR", S(65, 125), (420, 410), AMBER, T_BURNS - 0.05, T_SH_L)
    lab(cv, t, "TURBINES", S(-70, 140), (930, 440), RED, T_TURBINES - 0.05, T_SH_L, align="right")
    lab(cv, t, "HIGH-PRESSURE SHAFT", S(130, 32), (90, 1120), YEL, T_DRIVES - 0.05, T_REAR + 0.1)
    lab(cv, t, "LOW-PRESSURE SHAFT", S_lo(330, 17), (90, 1120), RED, T_INNER - 0.05, T_RE)
    lab(cv, t, "BYPASS DUCT", S(140, 240), (420, 410), CYAN, T_BYPASSW - 0.05, T_KEY + 0.2)
    k = win(t, T_COREW, T_RE, 0.3, 0.3)
    if k > 0:
        draw_text(cv, "INTAKE", 120, 1060, font("inter_xb", 24), MUTED, a=k * ke, tracking=3)
        draw_text(cv, "EXHAUST", 930, 560, font("inter_xb", 24), MUTED, a=k * ke, align="right", tracking=3)


def shaft_pulses(cv, t, ke):
    """Power flow: HP turbine -> HP compressor along the outer shaft; LP turbine -> fan along the inner shaft."""
    def pulse(X0, X1, r, c, t0, t1, a):
        if a <= 0:
            return
        u = eout(lin(t, t0, t1))
        pts = np.array([S(X0 + (X1 - X0) * v, r * 0) for v in np.linspace(0, u, 30)])
        if len(pts) > 1:
            brand.curve(cv, pts, c, a=a, width=9)
            cv.drawCircle(*pts[-1], 16, paint(c, a=0.6 * a, blur=8))
    k1 = win(t, T_DRIVES - 0.2, T_REAR, 0.2, 0.3) * ke
    pulse(-5, 262, 0, YEL, T_FIRST, T_COMP2 + 0.3, k1)
    k2 = win(t, T_INNER - 0.2, T_RE + 0.2, 0.2, 0.4) * ke
    pulse(-135, 400, 0, RED, T_INNER - 0.1, T_FAN2 + 0.1, k2)
    k3 = win(t, T_ONLY - 0.1, T_END, 0.2, 0.3) * ke
    pulse(60, -135, 0, AMBER, T_ONLY - 0.1, T_SPINS_O + 0.1, k3)
    k4 = win(t, T_SPINS_O, T_END, 0.2, 0.3) * ke
    pulse(-135, 400, 0, RED, T_SPINS_O, T_FAN_O + 0.2, k4)


def q_mark(cv, t, t0, t1, x, y, ke):
    k = win(t, t0 - 0.1, t1, 0.25, 0.3) * ke
    if k <= 0:
        return
    s = 0.6 + 0.4 * eback(lin(t, t0 - 0.15, t0 + 0.25))
    cv.save()
    cv.translate(x, y)
    cv.scale(s, s)
    draw_text(cv, "?", 0, 50, font("inter_blk", 150), YEL, a=k, align="center", glow=16)
    cv.restore()


def tally_panel(cv, t, ke):
    k = win(t, T_NEWEST - 0.2, T_KEY + 0.1, 0.3, 0.35) * ke
    if k <= 0:
        return
    x0, y0, w, h = 70, 1110, 940 - 70, 270
    brand.panel(cv, x0, y0, w, h, "AIR THROUGH THE FAN", CYAN, a=k)
    # 10 cyan blocks around + 1 amber block through
    bx, by, bw, bh, gap = x0 + 30, y0 + 92, 52, 62, 10
    for i in range(10):
        ki = eback(lin(t, T_TEN - 0.1 + 0.07 * i, T_TEN + 0.2 + 0.07 * i))
        if ki <= 0:
            continue
        rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(bx + i * (bw + gap), by + bh * (1 - ki) * 0.5, bw, bh * ki),
                                   10, 10)
        cv.drawRRect(rr, paint(CYAN, a=0.25 * k, blur=6))
        cv.drawRRect(rr, paint(CYAN, a=0.85 * k))
    kx = eback(lin(t, T_THROUGH - 0.15, T_THROUGH + 0.2))
    xa = bx + 10 * (bw + gap) + 30
    if kx > 0:
        rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(xa, by + bh * (1 - kx) * 0.5, bw, bh * kx), 10, 10)
        cv.drawRRect(rr, paint(AMBER, a=0.9 * k))
    ka = appear(t, T_AROUND_B)
    draw_text(cv, "AROUND THE CORE", bx, by + bh + 52, font("inter_xb", 26), CYAN, a=k * ka, tracking=2)
    draw_text(cv, "THROUGH", xa + bw / 2, by + bh + 52, font("inter_xb", 26), AMBER, a=k * kx, align="center",
              tracking=2)
    kr = appear(t, T_TEN + 0.6)
    draw_text(cv, "ABOUT 10 : 1", x0 + w - 24, y0 + 46, font("inter_blk", 34), INK, a=k * kr, align="right",
              tracking=2)


def thrust_panel(cv, t, ke):
    k = win(t, T_KEY - 0.1, T_END, 0.3, 0.3) * ke
    if k <= 0:
        return
    x0, y0, w = 70, 1110, 870
    kb = 1 - ease(lin(t, T_LOT - 0.4, T_LOT + 0.1))
    if kb > 0:
        brand.panel(cv, x0, y0, w, 270, "WHERE THE THRUST COMES FROM", GREEN, a=k * kb)
        bx0, bx1, by = x0 + 30, x0 + w - 30, y0 + 140
        cv.drawRoundRect(skia.Rect.MakeLTRB(bx0, by - 30, bx1, by + 30), 14, 14, paint(hx("#1a2232"), a=k * kb))
        g = ease(lin(t, T_COLD - 0.1, T_THRUSTK + 0.2))
        split = bx0 + (bx1 - bx0) * 0.85 * g
        if g > 0:
            cv.drawRoundRect(skia.Rect.MakeLTRB(bx0, by - 30, split, by + 30), 14, 14, paint(CYAN, a=0.9 * k * kb))
            cv.drawRoundRect(skia.Rect.MakeLTRB(split + 6, by - 30, bx0 + (bx1 - bx0) * (0.85 * g + 0.15 * g),
                                                by + 30), 14, 14, paint(AMBER, a=0.9 * k * kb))
        ka = appear(t, T_MOST)
        draw_text(cv, "COLD BYPASS AIR · MOST", bx0, by + 84, font("inter_xb", 28), CYAN, a=k * kb * ka, tracking=2)
        draw_text(cv, "CORE", bx1, by + 84, font("inter_xb", 28), AMBER, a=k * kb * ka, align="right", tracking=2)
    # comparison: lots of air a little faster vs a little air very fast
    kc = ease(lin(t, T_LOT - 0.2, T_LOT + 0.3)) * (1 - ease(lin(t, T_QUIETER + 1.2, T_QUIETER + 1.6)))
    if kc > 0:
        for i, (title, good, t0, wide) in enumerate((("LOTS OF AIR · A LITTLE FASTER", True, T_LOT, True),
                                                      ("A LITTLE AIR · VERY FAST", False, T_LITTLE2, False))):
            yy = y0 + 20 + i * 140
            ki = appear(t, t0) * k * kc
            if ki <= 0:
                continue
            c = CYAN if good else AMBER
            rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x0, yy, w, 120), 18, 18)
            cv.drawRRect(rr, paint(hx("#0b111c"), a=0.9 * ki))
            cv.drawRRect(rr, paint(c, a=0.8 * ki, stroke=2.5))
            draw_text(cv, title, x0 + 24, yy + 42, font("inter_xb", 27), INK, a=ki, tracking=1.5)
            # arrow: wide + short vs thin + long, with moving dashes
            ax0, ay = x0 + 24, yy + 84
            ln = 300 if wide else 560
            th = 30 if wide else 9
            cv.drawLine(ax0, ay, ax0 + ln, ay, paint(c, a=0.35 * ki, stroke=th))
            sp = 60 if wide else 220
            for j in range(12):
                dx = (j * 50 + t * sp) % ln
                cv.drawLine(ax0 + dx, ay, ax0 + min(ln, dx + 22), ay, paint(c, a=ki, stroke=th * 0.7))
            if good:
                check_icon(cv, x0 + w - 70, yy + 64, 34, GREEN, a=ki, prog=eout(lin(t, T_WASTES, T_WASTES + 0.4)))
                draw_text(cv, "LESS FUEL", x0 + w - 110, yy + 94, font("inter_xb", 22), GREEN,
                          a=ki * appear(t, T_WASTES), align="right", tracking=2)
            else:
                cross_icon(cv, x0 + w - 70, yy + 64, 30, RED, a=ki * appear(t, T_VERY + 0.2))
                draw_text(cv, "MORE FUEL", x0 + w - 110, yy + 94, font("inter_xb", 22), RED,
                          a=ki * appear(t, T_VERY + 0.2), align="right", tracking=2)
    kq = win(t, T_QUIETER - 0.1, T_END, 0.2, 0.3) * k
    if kq > 0:
        pill(cv, 540, 1090, "AND QUIETER", font("inter_xb", 30), INK, border=GREEN, a=kq * appear(t, T_QUIETER),
             align="center", tracking=3, dot=GREEN)


def outro_overlay(cv, t, ke):
    k = win(t, T_FIRE_O - 0.1, T_END + 0.3, 0.2, 0.3)
    if k <= 0:
        return
    # big rear-ward jet arrows of cold air (the push) on "air pushes"
    ka = appear(t, T_AIR_O)
    if ka > 0:
        for sg in (-1, 1):
            p0 = np.array(PJS(-200, sg * 230, 0))
            p1 = np.array(PJS(-560, sg * 205, 0))
            cv.drawLine(*p0, *p1, paint(CYAN, a=0.35 * ka * k, stroke=30, blur=10))
            cv.drawLine(*p0, *p1, paint(CYAN, a=ka * k, stroke=12, cap=skia.Paint.kRound_Cap))


def draw_header(cv, t):
    k = win(t, T_WORKS, T_END, 0.3, 0.3)
    sec = [(T_FAN_L, "THE FAN", CYAN), (T_CORE_L, "THE CORE", CYAN), (T_BURN_L, "COMBUSTION", AMBER),
           (T_SH_L, "TWO SHAFTS", YEL), (T_RE, "WHY GO AROUND?", RED), (T_BY_L, "BYPASS AIR", CYAN),
           (T_COLD, "COLD AIR · MOST THRUST", GREEN), (T_OUT, "FIRE TURNS IT", AMBER),
           (T_AIR_O, "AIR PUSHES IT", CYAN)]
    txt, c = "", RED
    for ts, s, cc in sec:
        if t >= ts - 0.1:
            txt, c = s, cc
    if txt:
        brand.status_pill(cv, k, txt, c)
    pk = win(t, T_SQUEEZE - 0.1, T_RE, 0.3, 0.3)
    if pk > 0:
        p = 1 + 39 * ease(lin(t, T_SQUEEZE, T_PRESSURE + 0.2))
        brand.readout(cv, pk, f"{p:.0f}×", "PRESSURE VS OUTSIDE", frac=p / 40.0, bar_color=CYAN)
    na = win(t, T_WORKS, T_RE, 0.3, 0.3)
    if na > 0:
        brand.note(cv, "SIMPLIFIED · NOT TO SCALE · SLOWED", na, dy=0 if pk > 0 else -80)


# ================================================================== draw
def highlights(t):
    return {
        "fan": clamp(win(t, T_FAN - 0.1, T_SWALLOWS + 0.6) + win(t, T_FAN2 - 0.2, T_RE, 0.2, 0.3)
                     + win(t, T_FAN_O - 0.2, T_END, 0.2, 0.3)),
        "split": win(t, T_SPLITS - 0.1, T_CORE_L + 0.4, 0.2, 0.3),
        "core": win(t, T_COREW - 0.1, T_ROWS + 0.4, 0.2, 0.3),
        "hpc": clamp(win(t, T_ROWS - 0.1, T_PRESSURE + 0.5, 0.2, 0.3) + win(t, T_COMP2 - 0.2, T_REAR, 0.2, 0.3)),
        "boost": win(t, T_ROWS - 0.1, T_PRESSURE + 0.5, 0.2, 0.3),
        "comb": win(t, T_BURNS - 0.1, T_HOT + 0.4, 0.2, 0.3),
        "hpt": clamp(win(t, T_TURBINES - 0.1, T_SH_L, 0.2, 0.3) + win(t, T_FIRST - 0.1, T_REAR, 0.2, 0.3)),
        "lpt": clamp(win(t, T_TURBINES - 0.1, T_SH_L, 0.2, 0.3) + win(t, T_REAR - 0.1, T_RE, 0.2, 0.3)
                     + win(t, T_ONLY, T_END, 0.2, 0.3)),
        "hp": win(t, T_DRIVES - 0.1, T_REAR, 0.2, 0.3),
        "lp": clamp(win(t, T_INNER - 0.1, T_RE, 0.2, 0.3) + win(t, T_SPINS_O, T_END, 0.2, 0.3)),
        "nac": 0.5 * win(t, T_OUTER - 0.1, T_TEN, 0.2, 0.3),
    }


def draw(cv, t):
    ke = 1 - current.ending_k(t)
    pj = cam(t)
    wk = world_k(t)
    draw_world(cv, t, wk, pj)
    xr = xray(t)
    sys_k = ease(lin(t, T_WHAT, T_WORKS))
    # core dimming during the bypass story; fan see-through once we explain the inside
    core_dim = clamp(win(t, T_RE - 0.1, T_COLD + 0.3, 0.3, 0.4) * 1.0)
    fan_a = 1 - 0.55 * ease(lin(t, T_SPLITS, T_CORE_L + 0.5)) + 0.0
    fan_a = max(fan_a, 1 - 0.55 * (1 - win(t, T_FAN2 - 0.3, T_RE, 0.2, 0.3)) * ease(lin(t, T_SPLITS, T_CORE_L + 0.5)))
    flame = clamp(0.8 * xr * (1 - sys_k) + ease(lin(t, T_BURNS - 0.1, T_BURNS + 0.4)))
    blur = 3 if t < T_WHAT + 0.3 else 0
    a_eng = ke
    if a_eng > 0:
        cv.saveLayerAlpha(None, int(255 * a_eng))
        # streams behind the glass: bypass from the hook x-ray, core from "core"
        a_byp = (xr * (1 - sys_k) + sys_k * ease(lin(t, T_SWALLOWS - 0.2, T_SWALLOWS + 0.3)))
        a_byp *= 1 - 0.7 * win(t, T_SHARE - 0.1, T_RE - 0.2, 0.3, 0.4)
        a_core = xr * (1 - sys_k) * 0.8 + sys_k * ease(lin(t, T_SPLITS - 0.1, T_SPLITS + 0.3))
        a_core *= 1 - 0.65 * core_dim
        draw_engine(cv, pj, t, a=1.0, hl=highlights(t), xr=xr, fan_a=fan_a, core_dim=core_dim, flame=flame,
                    blur=blur)
        draw_streams(cv, pj, t, a_byp, a_core, r=5.2 * (pj.s / 0.8) ** 0.5)
        cv.restore()
    draw_wing(cv, t, wk, pj)
    draw_hook_overlay(cv, t)
    if t > T_WORKS - 0.3:
        labels(cv, t, ke)
        shaft_pulses(cv, t, ke)
        q_mark(cv, t, T_FIRE_R, T_BY_L + 0.3, 800, 1200, ke)
        tally_panel(cv, t, ke)
        thrust_panel(cv, t, ke)
        outro_overlay(cv, t, ke)
    brand.stamp(cv, t, "SQUEEZED", T_FORTY - 0.05, dur=T_BURN_L - T_FORTY, center=(540, 1240), color=CYAN,
                bg=hx("#06202a"))
    brand.stamp(cv, t, "MOST OF THE THRUST", T_MOST - 0.05, dur=T_LOT - T_MOST - 0.3, center=(540, 430),
                color=GREEN, bg=hx("#06281a"))
    draw_header(cv, t)


# ================================================================== sound (synthesized here; ElevenLabs paused)
SR = 48000
SFX_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sfx")


def _filt(x, fc, kind="low"):
    from scipy import signal
    b, a = signal.butter(2, fc / (SR / 2), kind)
    return signal.lfilter(b, a, x)


def _norm(x, pk=0.9):
    x = np.asarray(x, np.float64)
    x = x / (np.abs(x).max() + 1e-9) * pk
    n = int(0.01 * SR)
    x[:n] *= np.linspace(0, 1, n)
    x[-n:] *= np.linspace(1, 0, n)
    return x.astype(np.float32)


def _roar(dur):
    """Turbofan at takeoff thrust heard from near the intake: broadband roar + fan blade-pass whine + buzz."""
    rng = np.random.default_rng(3)
    n = int(dur * SR)
    tt = np.arange(n) / SR
    nz = rng.standard_normal(n)
    roar = _filt(nz, 700) * 1.0 + 0.5 * _filt(nz, 160) + 0.25 * _filt(rng.standard_normal(n), 4000, "high")
    f = 1850 + 40 * np.sin(TAU * 0.3 * tt)
    ph = np.cumsum(f) / SR
    whine = 0.10 * np.sin(TAU * ph) + 0.05 * np.sin(2 * TAU * ph)
    buzz = 0.08 * np.sign(np.sin(TAU * 95 * tt)) * 0.5
    fade = np.clip(1 - (tt - (T_WHAT - 0.2)) / 1.6, 0, 1)
    env = np.minimum(1, tt / 0.05) * fade
    return _norm((roar + whine + buzz) * env, 0.8)


def _whoomp():
    """Ignition: soft low 'whoomp' with a crackle."""
    rng = np.random.default_rng(6)
    n = int(1.4 * SR)
    tt = np.arange(n) / SR
    body = _filt(rng.standard_normal(n), 220) * np.exp(-tt / 0.35) * np.minimum(1, tt / 0.04) * 3
    crk = _filt(rng.standard_normal(n), 3000, "high") * np.exp(-tt / 0.5) * (rng.uniform(0, 1, n) > 0.97) * 0.6
    return _norm(body + crk, 0.85)


def _rumble(dur):
    """Steady core rumble under the schematic once the combustor is lit."""
    rng = np.random.default_rng(9)
    n = int(dur * SR)
    tt = np.arange(n) / SR
    x = _filt(rng.standard_normal(n), 240) + 0.3 * np.sin(TAU * 62 * tt)
    env = np.minimum(1, tt / 0.8) * np.minimum(1, (dur - tt) / 1.0)
    return _norm(x * env, 0.6)


def _make_sfx():
    import soundfile as sf
    os.makedirs(SFX_DIR, exist_ok=True)
    clips = {"roar": _roar(T_WORKS + 1.5), "whoomp": _whoomp(), "rumble": _rumble(T_END - T_BURNS)}
    for name, x in clips.items():
        sf.write(os.path.join(SFX_DIR, f"{name}.wav"), x, SR)


BEAT_ANCHOR = T_MOST
MUSIC_START = T_WHAT


def sound():
    _make_sfx()
    sfx = [(0.0, "roar", 0.5), (T_NEVER - 0.1, "whoosh_down", 0.25), (T_FIRE_H - 0.05, "impact", 0.3),
           (T_PLANE_H - 0.1, "tick", 0.3), (T_WHAT - 0.1, "whoosh_big", 0.3), (T_FAN - 0.05, "spool", 0.25),
           (T_SPLITS - 0.05, "tick", 0.3), (T_COREW - 0.05, "tick", 0.25), (T_SQUEEZE - 0.1, "whoosh_up", 0.2),
           (T_FORTY - 0.05, "impact", 0.3), (T_FUEL - 0.05, "hiss", 0.3), (T_BURNS - 0.05, "whoomp", 0.55),
           (T_BURNS + 0.3, "rumble", 0.18), (T_TURBINES - 0.05, "spool", 0.25), (T_DRIVES - 0.05, "tick", 0.3),
           (T_INNER - 0.05, "whoosh_up", 0.2), (T_FAN2 - 0.05, "clunk", 0.35), (T_FIRE_R - 0.1, "impact", 0.3),
           (T_BYPASSW - 0.05, "whoosh_big", 0.25), (T_TEN - 0.05, "tick", 0.3), (T_THROUGH - 0.05, "tick", 0.3),
           (T_MOST - 0.05, "impact_long", 0.4), (T_LOT - 0.05, "whoosh_up", 0.2), (T_VERY - 0.05, "hiss", 0.3),
           (T_QUIETER - 0.05, "tick", 0.3), (T_ONLY - 0.05, "whoosh_up", 0.2), (T_FAN_O - 0.05, "clunk", 0.3)]
    return {"build": (T_RE, T_MOST), "drop": (T_MOST, T_OUT - 0.05), "sfx": sfx, "music_gain": 0.5}
