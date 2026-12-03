"""CVT visuals + sound plan. Every cue is tied to a narration word via F(line, word).

Scenes
  RAMP    (hook)      side view of a generic car accelerating up an on-ramp at night; a tachometer frozen near the
                      top next to a speedometer that keeps climbing -> WHAT'S STRETCHING? X-ray into the gearbox.
  GRAPH   (problem)   engine RPM while accelerating with a stepped gearbox: the sweet-spot band, the sawtooth that
                      falls out of it after every shift.
  MECH    (parts/how) 3/4 view of the two cone pulleys (engine side, wheel side) on parallel shafts with the steel
                      belt. Each pulley = one fixed cone + one sliding cone (diagonally opposite, like real units);
                      the near cones are x-rayed so the belt is visible in the groove. Hydraulic squeeze -> belt
                      climbs on one pulley and sinks on the other; ratio read from the geometry.
  BELT    (rehook)    push-belt close-up: element cross-section with the two ring packs, and a side view of the
                      element stack being pushed (NOT PULLED -> PUSHED).
  MECH+G  (key)       full throttle: engine pulley at constant speed, ratio slides, RPM-vs-speed graph: flat CVT
                      line vs the gearbox sawtooth.
          (result)    THAT'S THE RUBBER BAND / NOTHING STRETCHES; simulated shifts: ratio held, then stepped.

Model: belt length is constant (exact open-belt length); for a drive radius r1 the driven radius r2 is solved so the
length matches. Belt speed v = w1 * r1 (engine pulley speed w1), driven pulley w2 = v / r2. Groove half-angle is the
real ~11 degrees; the belt sits where the groove width equals the belt width, so the sliding cone's position follows
from r. Animation slowed.
"""
import math
import os

import numpy as np
import skia

from ev import brand, current, look
from ev.current import tl
from ev.gfx import *
from ev.parts import flow, rev, ring_front, spline

F, L = tl.find, tl.line
T_TOTAL = tl.total
T_END, T_TOPIC = current.t_end, current.t_topic
T_HOOK_OUT = current.hook_out

# ================================================================== cue times
T_RUBBER = F("hook", "rubber")
T_NORUB = F("hook", "no")
T_STRETCH = F("hook", "stretching?")
T_WHAT = L("what")["start"]
T_FLOORW = F("what", "floor")
T_PROB = L("problem")["start"]
T_SWEET = F("problem", "sweet")
T_NARROW = F("problem", "narrow")
T_BEST = F("problem", "best")
T_NORMAL = F("problem", "normal")
T_JUMPS = F("problem", "jumps")
T_FIXED = F("problem", "fixed")
T_FALL = F("problem", "falling")
T_PARTS = L("parts")["start"]
T_CONT = F("parts", "continuously")
T_THROWS = F("parts", "throws")
T_PULLEYS = F("parts", "pulleys,")
T_CONES = F("parts", "cones,")
T_JOINED = F("parts", "joined")
T_BELT = F("parts", "belt.")
T_HOW = L("how")["start"]
T_HYD = F("how", "Hydraulic")
T_SQUEEZE = F("how", "squeezes")
T_HIGHER = F("how", "higher,")
T_CIRCLE = F("how", "circle.")
T_OTHER = F("how", "other")
T_SPREADS = F("how", "spreads,")
T_SINKS = F("how", "sinks.")
T_NOSHIFT = F("how", "No")
T_RE = L("rehook")["start"]
T_PULL = F("rehook", "pull.")
T_PUSHES = F("rehook", "pushes.")
T_HUNDREDS = F("rehook", "Hundreds")
T_BANDS = F("rehook", "bands,")
T_SHOVING = F("rehook", "shoving")
T_KEY = L("key")["start"]
T_FLOOR = F("key", "floor")
T_COMPUTER = F("key", "computer")
T_PEAK = F("key", "peak,")
T_SLIDES = F("key", "slides")
T_SPEED = F("key", "speed")
T_REVS = F("key", "revs")
T_PUT = F("key", "put")
T_CATCHES = F("key", "catches")
T_RES = L("result")["start"]
T_BAND = F("result", "band.")
T_NOTHING = F("result", "Nothing")
T_NEVER = F("result", "never")
T_CHANGING = F("result", "changing.")
T_FAKE = F("result", "fake")
T_GEAR = F("result", "gear")
T_SHIFTS = F("result", "shifts,")
T_NORMALR = F("result", "normal.")
T_OUTRO = L("outro")["start"]

# ================================================================== model
C = 440.0                 # centre distance (scene units)
R_SHEAVE = 175.0          # cone outer radius
R_HUB = 40.0
R_SHAFT = 24.0
TAN = math.tan(math.radians(11.0))   # groove flank angle (real ~11 deg)
BW = 60.0                 # belt width
R_MID = 110.0
R_LO, R_HI = 70.0, 150.0  # drive-pulley belt radius range
W1 = 1.7                  # engine pulley rad/s on screen (slowed)


def belt_len(r1, r2):
    phi = math.asin((r1 - r2) / C)
    return r1 * (math.pi + 2 * phi) + r2 * (math.pi - 2 * phi) + 2 * math.sqrt(C * C - (r1 - r2) ** 2)


L_BELT = belt_len(R_MID, R_MID)


def solve_r2(r1):
    lo, hi = 20.0, 200.0
    for _ in range(50):
        m = 0.5 * (lo + hi)
        if belt_len(r1, m) > L_BELT:
            hi = m
        else:
            lo = m
    return 0.5 * (lo + hi)


_RG = np.linspace(R_LO - 10, R_HI + 10, 200)
_R2G = np.array([solve_r2(x) for x in _RG])


def r2_of(r1):
    return float(np.interp(r1, _RG, _R2G))


def _steps(t, t0, levels, times, dur=0.18):
    """Hold-then-jump profile (simulated shifts)."""
    v = levels[0]
    for lv, tj in zip(levels[1:], times):
        v = v + (lv - v) * ease(lin(t, tj, tj + dur))
    return v


def r1_of(t):
    if t < T_RE:
        r = R_LO + (R_HI - R_LO) * ease(lin(t, T_SQUEEZE - 0.1, T_SINKS + 0.2))
        # exploded cones on "cones": belt radius unchanged
        return r
    if t < T_KEY:
        return R_HI + (R_LO - R_HI) * ease(lin(t, T_SHOVING, T_KEY - 0.1))
    if t < T_RES:
        return R_LO + (R_HI - R_LO) * ease(lin(t, T_SLIDES - 0.1, T_CATCHES + 0.6))
    if t < T_NEVER - 0.1:
        return R_HI + (R_LO - R_HI) * ease(lin(t, T_BAND, T_NOTHING + 0.6))
    if t < T_FAKE - 0.15:
        return R_LO + (105 - R_LO) * ease(lin(t, T_NEVER - 0.1, T_FAKE - 0.2))
    return _steps(t, T_FAKE, [105, 120, 135, 150], [T_FAKE - 0.05, T_SHIFTS - 0.05, T_NORMALR - 0.1])


def explode(t):
    return win(t, T_CONES - 0.25, T_JOINED + 0.1, 0.35, 0.4)


DT = 1 / 120
_TG = np.arange(0, T_TOTAL + 1, DT)
_R1 = np.array([r1_of(float(x)) for x in _TG])
_R2 = np.interp(_R1, _RG, _R2G)
_W1 = np.full_like(_TG, W1)
_V = _W1 * _R1
_S = np.cumsum(_V) * DT                      # belt travel
_TH1 = -np.cumsum(_W1) * DT
_TH2 = -np.cumsum(_V / _R2) * DT


def st(t):
    i = min(len(_TG) - 1, max(0, int(t / DT)))
    return dict(r1=float(_R1[i]), r2=float(_R2[i]), s=float(_S[i]), th1=float(_TH1[i]), th2=float(_TH2[i]))


# ================================================================== 3D layout
PJ = Proj(395, 735, 1.0, yaw=44, pitch=20)
PULLEYS = [dict(X=0.0, sig=+1, name="drive"), dict(X=C, sig=-1, name="driven")]   # sig: fixed cone on +z (far) side


def z_fixed(p, rho):
    return p["sig"] * ((rho - R_MID) * TAN + BW / 2)


def z_moving(p, rho, r, ex=0.0):
    return z_fixed(p, rho) - p["sig"] * (BW + 2 * (rho - r) * TAN + ex)


def z_belt(p, r):
    return z_fixed(p, r) - p["sig"] * BW / 2


def P3(X, Y, z):
    return np.array(PJ(X, Y, z), float)


def sheave(cv, p, r, moving, alpha=1.0, fill_a=1.0, hl=0.0, ex=0.0, base=None, th=0.0):
    s = p["sig"] if not moving else -p["sig"]
    rh = R_HUB
    if moving:
        zf = lambda rho: z_moving(p, rho, r, ex)
    else:
        zf = lambda rho: z_fixed(p, rho)
    T = 16.0
    zs = [zf(rh), zf(R_SHEAVE), zf(R_SHEAVE) + s * T, zf(rh) + s * (T + 14)]
    rs = [rh, R_SHEAVE, R_SHEAVE, rh]
    base = base or (hx("#a8b4c6") if not moving else hx("#c2ccda"))
    edge = mix(hx("#d8e2f0"), YEL, hl) if hl > 0 else None
    rev(cv, PJ, "z", (p["X"], 0), zs, rs, base, alpha=alpha, fill_a=fill_a, edge=edge, glow=hl, n=72)
    # rotation marks on the face
    if alpha > 0:
        for k in range(3):
            a = th + k * 2 * math.pi / 3
            for rr in (R_SHEAVE - 18,):
                q = P3(p["X"] + rr * math.cos(a), rr * math.sin(a), zf(rr))
                cv.drawCircle(q[0], q[1], 6, paint(RED if k == 0 else hx("#2a3242"), a=alpha))
    if moving:
        # hub sleeve on the shaft
        z0 = zf(rh) + s * (T + 14)
        rev(cv, PJ, "z", (p["X"], 0), [z0, z0 + s * 40], [rh - 6, rh - 6], hx("#8f9aab"), alpha=alpha)


def piston(cv, p, r, alpha, press):
    """Hydraulic chamber behind the sliding cone."""
    s = -p["sig"]
    z0 = z_moving(p, R_SHEAVE, r) + s * 18
    zs = [z0, z0 + s * 10, z0 + s * 46, z0 + s * 52]
    base = mix(hx("#5d6a82"), hx("#8a6a2a"), 0.6 * press)
    rev(cv, PJ, "z", (p["X"], 0), zs, [R_SHEAVE * 0.72, R_SHEAVE * 0.78, R_SHEAVE * 0.78, R_SHEAVE * 0.7], base,
        alpha=alpha, edge=AMBER if press > 0.05 else None, glow=press)


def belt_loop(r1, r2, n_arc=90):
    """Closed belt path (X, Y) + per-point pulley weight (0 = drive, 1 = driven) for z interpolation."""
    nx = (r1 - r2) / C
    ny = math.sqrt(max(0.0, 1 - nx * nx))
    th_u = math.atan2(-ny, nx)
    th_l = math.atan2(ny, nx)
    pts, wts = [], []
    # drive arc: from th_u decreasing to th_l - 2pi (round the left side)
    for a in np.linspace(th_u, th_l - 2 * math.pi, n_arc):
        pts.append((r1 * math.cos(a), r1 * math.sin(a))); wts.append(0.0)
    p0 = np.array(pts[-1]); p1 = np.array((C + r2 * math.cos(th_l), r2 * math.sin(th_l)))
    for f in np.linspace(0, 1, 30)[1:-1]:
        q = p0 + (p1 - p0) * f
        pts.append(tuple(q)); wts.append(f)
    for a in np.linspace(th_l, th_u, n_arc):
        pts.append((C + r2 * math.cos(a), r2 * math.sin(a))); wts.append(1.0)
    p0 = np.array(pts[-1]); p1 = np.array(pts[0])
    for f in np.linspace(0, 1, 30)[1:-1]:
        q = p0 + (p1 - p0) * f
        pts.append(tuple(q)); wts.append(1 - f)
    return np.array(pts), np.array(wts)


def draw_belt(cv, t, S, alpha=1.0, hl=0.0):
    if alpha <= 0:
        return
    r1, r2 = S["r1"], S["r2"]
    xy, w = belt_loop(r1, r2)
    zb = (1 - w) * z_belt(PULLEYS[0], r1) + w * z_belt(PULLEYS[1], r2)
    A = PJ(xy[:, 0], xy[:, 1], zb - BW / 2)
    B = PJ(xy[:, 0], xy[:, 1], zb + BW / 2)
    cv.saveLayerAlpha(None, int(255 * clamp(alpha)))
    n = len(xy)
    base = mix(hx("#9fb0c4"), YEL, 0.35 * hl)
    for i in range(n):
        j = (i + 1) % n
        q = np.array([A[i], A[j], B[j], B[i]])
        # outward radial normal Y-component -> top run lit, bottom run darker
        ny = (xy[i, 1])
        k = 0.95 if ny < 0 else 0.62
        cv.drawPath(poly_path(q), paint(shade(base, k)))
    cv.drawPath(poly_path(A), paint(hx("#2a3242"), stroke=2))
    cv.drawPath(poly_path(B), paint(hx("#2a3242"), stroke=2))
    # moving element lines
    seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([xy, xy[:1]]), axis=0), axis=1))]
    tot = seg[-1]
    sp = 16.0
    off = S["s"] % sp
    for d in np.arange(off, tot, sp):
        i = int(np.searchsorted(seg, d)) - 1
        i = max(0, min(n - 1, i))
        f = (d - seg[i]) / max(1e-6, seg[i + 1] - seg[i])
        j = (i + 1) % n
        a = A[i] + (A[j] - A[i]) * f
        b = B[i] + (B[j] - B[i]) * f
        cv.drawLine(a[0], a[1], b[0], b[1], paint(hx("#3a4456"), stroke=1.6))
    if hl > 0:
        cv.drawPath(poly_path(A), paint(YEL, a=0.8 * hl, stroke=3))
        cv.drawPath(poly_path(B), paint(YEL, a=0.8 * hl, stroke=3))
    cv.restore()


def draw_mech(cv, t, a, hl_drive=0.0, hl_driven=0.0, hl_cones=0.0, hl_belt=0.0, press=(0.0, 0.0)):
    if a <= 0:
        return
    S = st(t)
    ex = 70 * explode(t)
    cv.saveLayerAlpha(None, int(255 * clamp(a)))
    rs = (S["r1"], S["r2"])
    ths = (S["th1"], S["th2"])
    hls = (hl_drive, hl_driven)
    # shafts (behind everything)
    for p in PULLEYS:
        rev(cv, PJ, "z", (p["X"], 0), [-170, 170], [R_SHAFT, R_SHAFT], hx("#6b7890"))
    # far cones: drive fixed (+z), driven moving (+z)
    for p, r, th, hl in zip(PULLEYS, rs, ths, hls):
        moving = p["sig"] < 0
        if moving:
            piston(cv, p, r, 1.0, press[1])
        sheave(cv, p, r, moving, hl=max(hl, hl_cones), ex=ex if moving else 0.0, th=th)
    draw_belt(cv, t, S, hl=hl_belt)
    # near cones, x-rayed
    for p, r, th, hl in zip(PULLEYS, rs, ths, hls):
        moving = p["sig"] > 0
        sheave(cv, p, r, moving, fill_a=0.42, hl=max(hl, hl_cones), ex=ex if moving else 0.0, th=th)
        if moving:
            piston(cv, p, r, 0.9, press[0])
        # near shaft stub
        rev(cv, PJ, "z", (p["X"], 0), [-170, -100], [R_SHAFT, R_SHAFT], hx("#6b7890"))
    cv.restore()


# ================================================================== hook: on-ramp at night
def car_speed(t):
    """mph shown on the hook speedometer."""
    return 22 + 48 * ease(lin(t, 0.2, T_WHAT + 0.3))


def tach(t):
    return 5600 * eout(lin(t, 0.05, 0.6)) + 60 * math.sin(t * 19) * clamp(lin(t, 0.6, 1.0))


def draw_car(cv, x, y, s, t, a=1.0, xray=0.0):
    """Generic hatchback side profile (no brand), facing right."""
    cv.save()
    cv.translate(x, y)
    cv.scale(s, s)
    body = skia.Path()
    body.moveTo(-270, 20)
    body.lineTo(-268, -40)
    body.cubicTo(-262, -70, -240, -78, -215, -82)
    body.lineTo(-150, -140)
    body.cubicTo(-120, -160, -40, -165, 40, -158)
    body.cubicTo(90, -150, 120, -120, 150, -92)
    body.lineTo(240, -78)
    body.cubicTo(268, -72, 280, -50, 280, -20)
    body.lineTo(278, 20)
    body.close()
    gp = skia.Paint(AntiAlias=True)
    gp.setShader(lin_grad((0, -160), (0, 30), [hx("#3b4a63"), hx("#1a2232")]))
    cv.saveLayerAlpha(None, int(255 * clamp(a * (1 - 0.75 * xray))))
    cv.drawPath(body, gp)
    win_ = skia.Path()
    win_.moveTo(-200, -84); win_.lineTo(-145, -132); win_.cubicTo(-110, -148, -40, -150, 30, -146)
    win_.cubicTo(70, -140, 95, -118, 120, -92); win_.close()
    cv.drawPath(win_, paint(hx("#0b111c")))
    cv.drawLine(-40, -150, -40, -88, paint(hx("#2a3446"), stroke=5))
    cv.drawRect(skia.Rect.MakeLTRB(262, -60, 280, -44), paint(hx("#fff1c9")))
    cv.drawRect(skia.Rect.MakeLTRB(-272, -56, -262, -38), paint(RED))
    cv.restore()
    cv.drawPath(body, paint(mix(hx("#7a8aa6"), CYAN, xray), a=a, stroke=3))
    if xray > 0:
        # engine + transmission glowing under the hood
        cv.drawRoundRect(skia.Rect.MakeLTRB(150, -70, 250, 0), 10, 10, paint(AMBER, a=0.5 * xray * a))
        cv.drawRoundRect(skia.Rect.MakeLTRB(95, -50, 160, 5), 10, 10, paint(CYAN, a=0.7 * xray * a))
        cv.drawRoundRect(skia.Rect.MakeLTRB(95, -50, 160, 5), 10, 10, paint(CYAN, a=0.9 * xray * a, blur=12))
    for wx in (-180, 175):
        cv.drawCircle(wx, 22, 56, paint(hx("#07090e"), a=a))
        cv.drawCircle(wx, 22, 36, paint(hx("#5a6577"), a=a))
        ang = -t * car_speed(t) * 0.25
        for k in range(5):
            aa = ang + k * 2 * math.pi / 5
            cv.drawLine(wx, 22, wx + 30 * math.cos(aa), 22 + 30 * math.sin(aa), paint(hx("#20283a"), a=a, stroke=6))
        cv.drawCircle(wx, 22, 8, paint(hx("#9aa6b8"), a=a))
    cv.restore()


def draw_ramp(cv, t, a):
    if a <= 0:
        return
    cv.saveLayerAlpha(None, int(255 * clamp(a)))
    look.night_sky(cv, horizon=1060, t=t, glow=hx("#ff7a3d"), glow_a=0.25)
    look.mountains(cv, 1060, layers=2, offset=-t * 6)
    # road
    rp = skia.Paint(AntiAlias=True)
    rp.setShader(lin_grad((0, 1060), (0, 1420), [hx("#1a2130"), hx("#0c1018")]))
    cv.drawRect(skia.Rect.MakeLTRB(0, 1060, 1080, 1420), rp)
    cv.drawLine(0, 1066, 1080, 1066, paint(hx("#3a4559"), stroke=3))
    # travelled distance -> lane dashes and posts slide left
    d = 0.0
    tt = np.linspace(0, t, 60)
    d = float(np.trapezoid([car_speed(x) for x in tt], tt)) * 14 if t > 0 else 0.0
    for k in range(-1, 9):
        x = (k * 180 - d) % 1440 - 180
        cv.drawRect(skia.Rect.MakeLTRB(x, 1300, x + 100, 1312), paint(hx("#ffd43b"), a=0.75))
    for k in range(-1, 6):
        x = (k * 300 - d * 0.6) % 1500 - 200
        cv.drawLine(x, 1066, x, 980, paint(hx("#3a4559"), stroke=6))
        cv.drawCircle(x, 976, 6, paint(hx("#fff1c9"), a=0.6))
    # speed streaks
    for k in range(7):
        yy = 1090 + 26 * k
        x = (k * 233 - d * 1.3) % 1300 - 200
        cv.drawLine(x, yy, x + 140, yy, paint(hx("#8fb3ff"), a=0.18, stroke=3))
    draw_car(cv, 520, 1180, 1.12, t, xray=ease(lin(t, T_STRETCH - 0.1, T_WHAT + 0.2)))
    cv.restore()


def draw_hook_gauges(cv, t, a):
    if a <= 0:
        return
    cv.saveLayerAlpha(None, int(255 * clamp(a)))
    sc = 0.62
    for cx, val, kw in ((290, tach(t), "tach"), (790, car_speed(t), "spd")):
        cv.save()
        cv.translate(cx, 720)
        cv.scale(sc, sc)
        if kw == "tach":
            brand.gauge(cv, 0, 0, 200, val, vmax=8000, redline=6500, step_minor=500, step_major=1000,
                        readout="", unit="", label="")
        else:
            brand.gauge(cv, 0, 0, 200, val, vmax=140, redline=None, step_minor=10, step_major=20, label="",
                        digits_div=1, readout=f"{int(val)}", unit="MPH")
        cv.restore()
    k1 = eout(lin(t, 1.0, 1.4))
    draw_text(cv, "RPM: STUCK", 290, 885, font("inter_xb", 30), RED, a=k1, align="center", tracking=2)
    draw_text(cv, "SPEED: CLIMBING", 790, 885, font("inter_xb", 30), CYAN, a=k1, align="center", tracking=2)
    # the "rubber band": an elastic line between the two needles' hubs that stretches as speed climbs
    kb = eout(lin(t, T_RUBBER - 0.1, T_RUBBER + 0.3))
    if kb > 0:
        sag = 40 + 50 * (1 - lin(t, T_RUBBER, T_WHAT))
        p = skia.Path()
        p.moveTo(380, 720)
        p.cubicTo(480, 720 + sag, 600, 720 + sag, 700, 720)
        cv.drawPath(p, paint(AMBER, a=0.5 * kb, stroke=12, blur=6))
        cv.drawPath(p, paint(AMBER, a=kb, stroke=6))
    cv.restore()


# ================================================================== problem: stepped gearbox graph
GEARS = [(0.00, 0.20, 0.30), (0.20, 0.43, 0.52), (0.43, 0.70, 0.60), (0.70, 1.00, 0.64)]  # x0, x1, rpm start
BAND = (0.70, 0.88)


def saw_pts(gx, gy, gw, gh, n=240):
    pts = []
    for x0, x1, y0 in GEARS:
        for f in np.linspace(0, 1, n // 4):
            x = x0 + (x1 - x0) * f
            y = y0 + (0.93 - y0) * f ** 0.85
            pts.append((gx + gw * x, gy + gh * (1 - y)))
    return np.array(pts)


def draw_band(cv, rect, a, label=True):
    gx, gy, gw, gh = rect
    y0, y1 = gy + gh * (1 - BAND[1]), gy + gh * (1 - BAND[0])
    cv.drawRect(skia.Rect.MakeLTRB(gx, y0, gx + gw, y1), paint(GREEN, a=0.16 * a))
    cv.drawLine(gx, y0, gx + gw, y0, paint(GREEN, a=0.6 * a, stroke=2))
    cv.drawLine(gx, y1, gx + gw, y1, paint(GREEN, a=0.6 * a, stroke=2))
    if label:
        draw_text(cv, "■ SWEET SPOT", gx + gw, gy - 12, font("inter_xb", 22), GREEN, a=a, align="right", tracking=2)


def draw_problem_graph(cv, t):
    k = win(t, T_PROB - 0.1, T_PARTS + 0.2, 0.35, 0.35)
    if k <= 0:
        return
    cv.saveLayerAlpha(None, int(255 * k))
    rect = (150, 640, 790, 520)
    gx, gy, gw, gh = rect
    brand.graph_box(cv, rect, "ENGINE RPM · STEPPED GEARBOX", "ROAD SPEED →")
    draw_text(cv, "RPM", gx - 6, gy + 24, font("inter_xb", 20), MUTED, align="right", tracking=2)
    kb = eout(lin(t, T_SWEET - 0.1, T_SWEET + 0.4))
    if kb > 0:
        draw_band(cv, rect, kb)
    prog = lin(t, T_JUMPS - 0.3, T_FALL + 0.4)
    if prog > 0:
        pts = saw_pts(*rect)
        brand.curve(cv, pts, CYAN, prog=prog)
        n = max(2, int(len(pts) * prog))
        brand.dot(cv, pts[n - 1][0], pts[n - 1][1], CYAN)
        for i, (x0, x1, y0) in enumerate(GEARS):
            if prog >= x0:
                kk = eout(lin(prog, x0, x0 + 0.05))
                draw_text(cv, f"{i + 1}", gx + gw * (x0 + x1) / 2, gy + 40, font("inter_blk", 34), INK, a=kk,
                          align="center")
                if i > 0:
                    xx, yy = gx + gw * x0, gy + gh * (1 - y0)
                    ko = kk * eout(lin(t, T_FALL - 0.2, T_FALL + 0.2))
                    cv.drawCircle(xx, yy, 14, paint(RED, a=0.5 * ko, blur=6))
                    cv.drawCircle(xx, yy, 8, paint(RED, a=ko))
        draw_text(cv, "GEAR", gx + 4, gy + 40, font("inter_xb", 18), MUTED, a=eout(lin(prog, 0, 0.05)), tracking=2)
    cv.restore()


# ================================================================== key/result: RPM vs speed, CVT vs gears
KRECT = (150, 1100, 790, 250)


def draw_key_graph(cv, t):
    k = win(t, T_FLOOR - 0.2, T_END, 0.35, 0.3)
    if k <= 0:
        return
    cv.saveLayerAlpha(None, int(255 * k))
    gx, gy, gw, gh = KRECT
    brand.graph_box(cv, KRECT, "ENGINE RPM WHILE YOU ACCELERATE", "ROAD SPEED →")
    draw_band(cv, KRECT, 0.8, label=False)
    pts = saw_pts(*KRECT)
    brand.curve(cv, pts, MUTED, dashed=True)
    draw_text(cv, "GEARS", gx + gw * 0.08, gy + gh - 12, font("inter_xb", 18), MUTED, tracking=2)
    # CVT line: snaps to the peak, then flat while speed rises
    prog = lin(t, T_COMPUTER - 0.1, T_CATCHES + 0.6)
    xs = np.linspace(0, 1, 120)
    ys = np.where(xs < 0.06, 0.3 + (0.8 - 0.3) * np.sqrt(xs / 0.06), 0.8)
    cpts = np.stack([gx + gw * xs, gy + gh * (1 - ys)], 1)
    if prog > 0:
        brand.curve(cv, cpts, RED, prog=prog)
        n = max(2, int(len(cpts) * prog))
        brand.dot(cv, cpts[n - 1][0], cpts[n - 1][1], RED)
        kt = eout(lin(t, T_PEAK - 0.1, T_PEAK + 0.3))
        draw_text(cv, "CVT: HELD AT THE PEAK", gx + gw - 6, gy + gh * (1 - BAND[0]) + 30, font("inter_xb", 22), RED,
                  a=kt, align="right", tracking=2)
    # simulated shifts: small steps around the peak
    kf = eout(lin(t, T_FAKE - 0.1, T_FAKE + 0.4))
    if kf > 0:
        sp = []
        segs = [(0.0, 0.33, 0.70), (0.33, 0.66, 0.73), (0.66, 1.0, 0.75)]
        for x0, x1, y0 in segs:
            for f in np.linspace(0, 1, 30):
                sp.append((gx + gw * (x0 + (x1 - x0) * f), gy + gh * (1 - (y0 + (0.86 - y0) * f))))
        brand.curve(cv, np.array(sp), AMBER, a=kf, prog=lin(t, T_FAKE - 0.1, T_NORMALR + 0.3), width=4)
        draw_text(cv, "SIMULATED SHIFTS", gx + gw - 6, gy + gh - 14, font("inter_xb", 22), AMBER, a=kf, align="right",
                  tracking=2)
    cv.restore()


# ================================================================== rehook: push-belt close-up
EL_POLY = np.array([(-60, -95), (60, -95), (72, -55), (16, -55), (16, -15), (122, -15), (100, 95), (-100, 95),
                    (-122, -15), (-16, -15), (-16, -55), (-72, -55)], float)


def draw_element_xsec(cv, cx, cy, s, a, k_ring):
    pts = EL_POLY * s + np.array([cx, cy])
    ep = skia.Paint(AntiAlias=True)
    ep.setShader(lin_grad((cx, cy - 95 * s), (cx, cy + 95 * s), [hx("#d6dee9"), hx("#7a879c")]))
    cv.saveLayerAlpha(None, int(255 * clamp(a)))
    cv.drawPath(poly_path(pts), ep)
    cv.drawPath(poly_path(pts), paint(hx("#2a3242"), stroke=3))
    # ring packs in the two slots: stacked thin bands
    for side in (-1, 1):
        x0, x1 = (20 * s, 116 * s) if side > 0 else (-116 * s, -20 * s)
        for j in range(9):
            y = cy - 52 * s + j * 4.1 * s
            c = mix(hx("#8d97ab"), CYAN, k_ring)
            cv.drawLine(cx + x0, y, cx + x1, y, paint(c, stroke=3.2 * s))
        if k_ring > 0:
            cv.drawRect(skia.Rect.MakeLTRB(cx + x0, cy - 54 * s, cx + x1, cy - 16 * s), paint(CYAN, a=0.35 * k_ring,
                                                                                              blur=10))
    # flank angle hint (the cones grip these sides)
    for side in (-1, 1):
        cv.drawLine(cx + side * 122 * s, cy - 15 * s, cx + side * 100 * s, cy + 95 * s,
                    paint(YEL, a=0.8, stroke=4))
    cv.restore()


def draw_belt_closeup(cv, t, a):
    if a <= 0:
        return
    cv.saveLayerAlpha(None, int(255 * clamp(a)))
    # panel
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(80, 500, 920, 880), 30, 30)
    cv.drawRRect(rr, paint(hx("#0b111c"), a=0.92))
    cv.drawRRect(rr, paint(hx("#2a3446"), stroke=2))
    draw_text(cv, "THE STEEL PUSH BELT", 120, 560, font("inter_xb", 26), MUTED, tracking=4)
    k_ring = win(t, T_BANDS - 0.4, T_SHOVING + 0.6, 0.25, 0.3)
    draw_element_xsec(cv, 540, 760, 1.35, 1.0, k_ring)
    # side view: stack of elements moving right, compression pulses
    y0, y1 = 1000, 1150
    sp = 22.0
    v = 90.0 if t < T_PUSHES else 160.0
    d = (t - T_RE) * v
    push = win(t, T_PUSHES - 0.1, T_KEY, 0.2, 0.3)
    shove = clamp(lin(t, T_SHOVING - 0.2, T_SHOVING + 0.2))
    nlit = int(clamp(lin(t, T_HUNDREDS - 0.1, T_BANDS)) * 46)
    for k in range(-2, 46):
        x = 110 + k * sp + (d % sp)
        if x < 110 or x > 960:
            continue
        # compression wave: elements squeeze slightly together where the pulse passes
        ph = (x - 110 - (t - T_SHOVING) * 420) / 120.0
        wave = shove * math.exp(-ph * ph) if t > T_SHOVING - 0.2 else 0.0
        c = mix(hx("#aab6c6"), YEL, 0.8 * wave)
        if k < nlit:
            c = mix(c, hx("#d6dee9"), 0.4)
        cv.drawRect(skia.Rect.MakeLTRB(x, y0, x + sp - 4 - 3 * wave, y1), paint(c))
        cv.drawRect(skia.Rect.MakeLTRB(x, y0, x + sp - 4 - 3 * wave, y1), paint(hx("#2a3242"), stroke=1.5))
    # ring band running through the stack
    cv.drawRect(skia.Rect.MakeLTRB(100, y0 + 22, 970, y0 + 40), paint(mix(hx("#6b7890"), CYAN, k_ring), a=0.95))
    # NOT PULLED / PUSHED
    kp = win(t, T_PULL - 0.3, T_PUSHES, 0.2, 0.2)
    if kp > 0:
        p = np.array([[960, 1210], [760, 1210]])
        cv.drawLine(960, 1215, 780, 1215, paint(RED, a=kp, stroke=8))
        cv.drawPath(poly_path(np.array([[960, 1200], [985, 1215], [960, 1230]])), paint(RED, a=kp))
        cross_icon(cv, 870, 1215, 44, RED, a=kp)
        draw_text(cv, "PULLED?", 120, 1228, font("inter_xb", 34), RED, a=kp, tracking=3)
    kq = push
    if kq > 0:
        cv.drawLine(120, 1215, 330 + 40 * kq, 1215, paint(GREEN, a=kq, stroke=8))
        cv.drawPath(poly_path(np.array([[330 + 40 * kq, 1198], [362 + 40 * kq, 1215], [330 + 40 * kq, 1232]])),
                    paint(GREEN, a=kq))
        draw_text(cv, "PUSHED", 960, 1228, font("inter_xb", 34), GREEN, a=kq, align="right", tracking=3)
    cv.restore()
    brand.label(cv, t, "HUNDREDS OF STEEL BLOCKS", (450, 840), (120, 940), YEL, T_HUNDREDS - 0.05, T_KEY - 0.2)
    brand.label(cv, t, "THIN STEEL BANDS", (660, 700), (960, 620), CYAN, T_BANDS - 0.1, T_KEY - 0.2, align="right")


# ================================================================== cross-section inset (parts/how)
XS_Y = 1372          # axis line on screen
XS_K = 1.0           # radius scale
XS_KZ = 1.7          # axial scale (groove exaggerated for legibility)


def draw_xsec(cv, t):
    k = win(t, T_CONES - 0.25, T_RE + 0.05, 0.35, 0.35)
    if k <= 0:
        return
    S = st(t)
    ex = 70 * explode(t)
    cv.saveLayerAlpha(None, int(255 * k))
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(100, 1118, 880, 290), 24, 24)
    cv.drawRRect(rr, paint(hx("#0b111c"), a=0.9))
    cv.drawRRect(rr, paint(hx("#2a3446"), stroke=2))
    draw_text(cv, "CUT IN HALF", 540, 1152, font("inter_xb", 20), MUTED, align="center", tracking=3)
    press = win(t, T_HYD - 0.1, T_SINKS + 0.3, 0.3, 0.4)
    for p, r, cx, name in ((PULLEYS[0], S["r1"], 330, "ENGINE SIDE"), (PULLEYS[1], S["r2"], 750, "WHEEL SIDE")):
        def Q(z, rho):
            return (cx + XS_KZ * z, XS_Y - XS_K * rho)
        cv.drawLine(cx - 150, XS_Y, cx + 150, XS_Y, paint(hx("#6b7890"), stroke=10))
        for moving in (False, True):
            sgn = (-p["sig"]) if moving else p["sig"]
            zf = (lambda rho: z_moving(p, rho, r, ex)) if moving else (lambda rho: z_fixed(p, rho))
            T = 16.0
            poly = [Q(zf(R_HUB), R_HUB), Q(zf(R_SHEAVE), R_SHEAVE), Q(zf(R_SHEAVE) + sgn * T, R_SHEAVE),
                    Q(zf(R_HUB) + sgn * (T + 14), R_HUB)]
            base = hx("#c2ccda") if moving else hx("#a8b4c6")
            cv.drawPath(poly_path(np.array(poly)), paint(shade(base, 0.85)))
            cv.drawPath(poly_path(np.array(poly)), paint(hx("#2a3242"), stroke=2))
            if moving and p is PULLEYS[0] and press > 0:
                # hydraulic push arrow toward the belt
                zb = zf(R_SHEAVE * 0.55) + sgn * 40
                a0 = Q(zb + sgn * 30, R_SHEAVE * 0.55)
                a1 = Q(zb, R_SHEAVE * 0.55)
                cv.drawLine(a0[0], a0[1], a1[0], a1[1], paint(AMBER, a=press, stroke=7))
                d = -sgn
                cv.drawPath(poly_path(np.array([(a1[0] + d * 12, a1[1]), (a1[0] - d * 4, a1[1] - 11),
                                                (a1[0] - d * 4, a1[1] + 11)])), paint(AMBER, a=press))
        # belt block in the groove
        h = 16.0
        blk = [Q(z_fixed(p, r - h), r - h), Q(z_fixed(p, r + h), r + h), Q(z_moving(p, r + h, r, ex), r + h),
               Q(z_moving(p, r - h, r, ex), r - h)]
        cv.drawPath(poly_path(np.array(blk)), paint(mix(hx("#ffd43b"), hx("#e0e6ef"), 0.2)))
        cv.drawPath(poly_path(np.array(blk)), paint(hx("#2a3242"), stroke=2))
        # belt radius marker
        y = XS_Y - XS_K * r
        cv.drawLine(cx - 120, y, cx - 60, y, paint(YEL, a=0.6, stroke=2))
        draw_text(cv, name, cx, 1152, font("inter_xb", 20), CYAN, align="center", tracking=2)
    cv.restore()


# ================================================================== labels / HUD
def draw_labels(cv, t):
    S = st(t)
    d0, d1 = PULLEYS
    brand.label(cv, t, "ENGINE SIDE", tuple(P3(0, -R_SHEAVE, 20)), (90, 520), CYAN, T_PULLEYS - 0.3, T_CONES - 0.1)
    brand.label(cv, t, "WHEEL SIDE", tuple(P3(C, -R_SHEAVE, -20)), (920, 520), CYAN, T_PULLEYS - 0.1, T_CONES - 0.1,
                align="right")
    brand.label(cv, t, "STEEL CONES", tuple(P3(0, -R_SHEAVE * 0.8, -40)), (90, 520), YEL, T_CONES - 0.15,
                T_BELT - 0.1)
    brand.label(cv, t, "STEEL BELT", tuple(P3(C / 2, -(S["r1"] + S["r2"]) / 2 - 6, 0)), (600, 500), YEL,
                T_BELT - 0.1, T_HOW + 0.2, align="right")
    brand.label(cv, t, "HYDRAULIC PRESSURE", tuple(P3(0, -R_SHEAVE * 0.6, z_moving(d0, R_SHEAVE, S["r1"]) - 40)),
                (90, 520), AMBER, T_HYD - 0.1, T_HIGHER - 0.15)
    brand.label(cv, t, "BIGGER CIRCLE", tuple(P3(-S["r1"] * 0.7, -S["r1"] * 0.7, 0)), (90, 520), RED,
                T_HIGHER - 0.1, T_RE)
    brand.label(cv, t, "SMALLER CIRCLE", tuple(P3(C + S["r2"] * 0.7, -S["r2"] * 0.7, 0)), (920, 520), CYAN,
                T_SINKS - 0.4, T_RE, align="right")


def draw_hud(cv, t):
    S = st(t)
    k_how = win(t, T_HYD - 0.2, T_RE, 0.25, 0.3)
    if k_how > 0:
        brand.status_pill(cv, k_how, "SHIFTING · NO GEARS", AMBER)
        ratio = S["r2"] / S["r1"]
        brand.readout(cv, k_how, f"{ratio:.1f} : 1", "RATIO IN THIS ANIMATION",
                      frac=(S["r1"] - R_LO) / (R_HI - R_LO), bar_color=RED)
    k_key = win(t, T_FLOOR - 0.15, T_RES + 0.2, 0.25, 0.3)
    if k_key > 0:
        brand.status_pill(cv, k_key, "FULL THROTTLE", RED)
        frac = (S["r1"] - R_LO) / (R_HI - R_LO)
        brand.readout(cv, k_key, "HELD", "ENGINE RPM", frac=0.82, bar_color=RED)
    k_res = win(t, T_RES - 0.1, T_END, 0.25, 0.3)
    if k_res > 0:
        brand.status_pill(cv, k_res, "SIMULATED SHIFTS" if t > T_FAKE - 0.1 else "RATIO ALWAYS MOVING",
                          AMBER if t > T_FAKE - 0.1 else CYAN)
    k_note = win(t, T_WHAT + 0.3, T_RE, 0.3, 0.3) + win(t, T_KEY, T_END, 0.3, 0.3)
    if k_note > 0:
        brand.note(cv, "SIMPLIFIED · SLOWED", clamp(k_note) * 0.9, dy=(30 if (k_how > 0 or k_key > 0) else 0))


def draw_speed_bar(cv, t):
    """Road speed climbing under the mech during the key beat (car catching up)."""
    k = win(t, T_SLIDES - 0.2, T_RES + 0.3, 0.3, 0.3)
    if k <= 0:
        return
    S = st(t)
    frac = (S["r1"] - R_LO) / (R_HI - R_LO)
    y = 1010
    draw_text(cv, "ROAD SPEED", 150, y + 10, font("inter_xb", 22), MUTED, a=k, tracking=2)
    cv.drawLine(330, y, 930, y, paint(hx("#263043"), a=k, stroke=14, cap=skia.Paint.kRound_Cap))
    cv.drawLine(330, y, 330 + 600 * clamp(0.15 + 0.85 * frac), y, paint(CYAN, a=k, stroke=14,
                                                                        cap=skia.Paint.kRound_Cap))


# ================================================================== compose
def draw(cv, t):
    kE = 1 - current.ending_k(t)
    cv.saveLayerAlpha(None, int(255 * clamp(kE)))
    # hook: on-ramp, then push into the gearbox
    if t < T_WHAT + 0.9:
        z = 1 + 2.2 * ease(lin(t, T_WHAT - 0.1, T_WHAT + 0.8))
        fa = 1 - ease(lin(t, T_WHAT + 0.3, T_WHAT + 0.85))
        cv.save()
        cv.translate(660, 1160)
        cv.scale(z, z)
        cv.translate(-660, -1160)
        draw_ramp(cv, t, fa)
        cv.restore()
        draw_hook_gauges(cv, t, 1 - ease(lin(t, T_WHAT - 0.2, T_WHAT + 0.3)))
        brand.stamp(cv, t, "WHAT'S STRETCHING?", T_STRETCH - 0.05, dur=T_WHAT - T_STRETCH + 0.1, center=(540, 960),
                    color=YEL, bg=hx("#2a2405"))
    # mechanism visibility
    k_in = win(t, T_WHAT + 0.4, T_RE + 0.2, 0.4, 0.35) + win(t, T_KEY - 0.3, T_END, 0.35, 0.3)
    k_dim = 1 - 0.85 * win(t, T_PROB + 0.1, T_PARTS - 0.1, 0.4, 0.5)
    hl_drive = win(t, T_PULLEYS - 0.3, T_CONES - 0.2, 0.2, 0.3)
    hl_cones = win(t, T_CONES - 0.15, T_JOINED, 0.2, 0.3)
    hl_belt = win(t, T_BELT - 0.15, T_HOW + 0.2, 0.2, 0.3) + win(t, T_SHOVING - 0.2, T_KEY, 0.2, 0.2) * 0
    press0 = win(t, T_HYD - 0.1, T_SINKS + 0.3, 0.3, 0.4) + 0.7 * win(t, T_SLIDES - 0.1, T_CATCHES + 0.6, 0.3, 0.4)
    press1 = 0.0
    zi = (0.82 + 0.18 * ease(lin(t, T_WHAT + 0.2, T_WHAT + 1.0))) * (1 - 0.22 * ease(lin(t, T_KEY - 0.4, T_KEY)))
    cv.save()
    cv.translate(540, 700)
    cv.scale(zi, zi)
    cv.translate(-540, -800)
    draw_mech(cv, t, clamp(k_in) * k_dim, hl_drive=hl_drive, hl_driven=hl_drive, hl_cones=hl_cones,
              hl_belt=clamp(hl_belt), press=(clamp(press0), press1))
    cv.restore()
    if k_in > 0.05:
        draw_labels(cv, t)
    draw_problem_graph(cv, t)
    draw_xsec(cv, t)
    k_belt = win(t, T_RE - 0.1, T_KEY + 0.1, 0.35, 0.35)
    draw_belt_closeup(cv, t, k_belt)
    draw_key_graph(cv, t)
    draw_speed_bar(cv, t)
    draw_hud(cv, t)
    # stamps
    brand.stamp(cv, t, "SLOWED WAY DOWN", F("what", "really") - 0.05, dur=T_PROB - F("what", "really"),
                center=(540, 1265), color=CYAN, bg=hx("#06202a"))
    brand.stamp(cv, t, "REVS FALL OUT", T_FALL - 0.1, dur=T_PARTS - T_FALL + 0.1, center=(540, 1265))
    brand.stamp(cv, t, "NO GEARS", T_THROWS - 0.05, dur=T_PULLEYS - T_THROWS + 0.1, center=(540, 1265))
    brand.stamp(cv, t, "SQUEEZE = BELT CLIMBS", T_HIGHER - 0.05, dur=T_OTHER - T_HIGHER + 0.2, center=(540, 1020),
                color=RED, bg=hx("#2a0707"))
    brand.stamp(cv, t, "SPREAD = BELT SINKS", T_SINKS - 0.5, dur=T_NOSHIFT - T_SINKS + 0.4, center=(540, 1020),
                color=CYAN, bg=hx("#06202a"))
    brand.stamp(cv, t, "NO SHIFT", T_NOSHIFT - 0.05, dur=T_RE - T_NOSHIFT + 0.1, center=(540, 1020), color=GREEN,
                bg=hx("#07261a"))
    brand.stamp(cv, t, "REVS STAY PUT", T_REVS - 0.1, dur=T_RES - T_REVS - 0.05, center=(540, 935), color=RED)
    brand.stamp(cv, t, "THAT'S THE RUBBER BAND", T_RES - 0.05, dur=T_NOTHING - T_RES + 0.05, center=(540, 935),
                color=YEL, bg=hx("#2a2405"))
    brand.stamp(cv, t, "NOTHING STRETCHES", T_NOTHING - 0.05, dur=T_FAKE - T_NOTHING - 0.1, center=(540, 935),
                color=GREEN, bg=hx("#07261a"))
    cv.restore()


# ================================================================== sound (synthesized here)
SR = 48000
SFX_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sfx")


def _norm(x, pk=0.9):
    x = np.asarray(x, np.float64)
    x = x / (np.abs(x).max() + 1e-9) * pk
    n = int(0.004 * SR)
    x[:n] *= np.linspace(0, 1, n)
    x[-n:] *= np.linspace(1, 0, n)
    return x.astype(np.float32)


def _drone(dur, seed=1, steps=None):
    """CVT acceleration: engine note jumps up and then HOLDS (constant pitch), while wind/road noise keeps rising.
    steps: optional list of times (s) where the revs dip and climb again (simulated shifts)."""
    from scipy import signal
    rng = np.random.default_rng(seed)
    N = int(dur * SR)
    tt = np.arange(N) / SR
    rpm = 1500 + 4000 * (1 - np.exp(-tt / 0.25))
    for ts in steps or []:
        dip = np.where(tt >= ts, 600 * np.exp(-(tt - ts) / 0.35), 0.0)
        rpm = rpm - dip
    ff = rpm / 60 * 2                                   # four-cylinder firing frequency
    ph = 2 * np.pi * np.cumsum(ff) / SR
    eng = np.maximum(0, np.sin(ph)) ** 3 + 0.5 * np.sin(2 * ph) + 0.25 * np.sin(3 * ph)
    b, a = signal.butter(2, 2200 / (SR / 2), "low")
    eng = signal.lfilter(b, a, eng * (1 + 0.25 * rng.standard_normal(N)))
    b2, a2 = signal.butter(2, [400 / (SR / 2), 4000 / (SR / 2)], "band")
    wind = signal.lfilter(b2, a2, rng.standard_normal(N)) * (0.15 + 0.85 * tt / dur)
    env = np.clip(tt / 0.04, 0, 1) * np.clip((dur - tt) / 0.4, 0, 1)
    return _norm((eng * 1.0 + wind * 0.5) * env, 0.8)


def _hyd(dur=1.4):
    from scipy import signal
    rng = np.random.default_rng(5)
    N = int(dur * SR)
    tt = np.arange(N) / SR
    b, a = signal.butter(2, [600 / (SR / 2), 2500 / (SR / 2)], "band")
    x = signal.lfilter(b, a, rng.standard_normal(N)) * np.clip(tt / 0.1, 0, 1) * np.exp(-tt / 0.8)
    hum = 0.3 * np.sin(2 * np.pi * 120 * tt) * np.exp(-tt / 1.0)
    return _norm(x + hum, 0.6)


def _make_sfx():
    import soundfile as sf
    os.makedirs(SFX_DIR, exist_ok=True)
    clips = {"drone_hook": _drone(max(0.5, T_WHAT + 0.4), 1),
             "drone_key": _drone(max(0.5, T_RES - T_FLOOR + 0.3), 2),
             "drone_fake": _drone(max(0.5, T_OUTRO - T_FAKE + 0.2), 3,
                                  steps=[0.05, T_SHIFTS - T_FAKE - 0.05, T_NORMALR - T_FAKE - 0.1]),
             "hydraulic": _hyd()}
    for name, x in clips.items():
        sf.write(os.path.join(SFX_DIR, f"{name}.wav"), x, SR)


BEAT_ANCHOR = T_FLOOR
MUSIC_START = T_WHAT


def sound():
    _make_sfx()
    sfx = [(0.05, "drone_hook", 0.5), (T_STRETCH, "whoosh_up", 0.3), (T_WHAT, "whoosh_big", 0.4),
           (T_SWEET, "tick", 0.3)]
    for i, (x0, x1, y0) in enumerate(GEARS[1:]):
        tg = T_JUMPS - 0.3 + (T_FALL + 0.7 - T_JUMPS) * x0
        sfx.append((tg, "clunk", 0.35))
    sfx += [(T_THROWS, "impact", 0.3), (T_PULLEYS, "tick", 0.3), (T_CONES, "whoosh_up", 0.25), (T_BELT, "tick", 0.3),
            (T_HYD, "hydraulic", 0.5), (T_SINKS - 0.3, "tick", 0.3), (T_NOSHIFT, "impact", 0.25),
            (T_RE, "whoosh_big", 0.35), (T_PULL, "tick", 0.35), (T_PUSHES, "clunk", 0.45),
            (T_SHOVING, "whoosh_up", 0.3), (T_FLOOR, "drone_key", 0.5), (T_SLIDES, "hydraulic", 0.3),
            (T_REVS, "tick", 0.3), (T_RES, "impact", 0.3), (T_NOTHING, "tick", 0.3),
            (T_FAKE - 0.05, "drone_fake", 0.4)]
    return {"build": (T_RE, T_KEY), "drop": (T_FLOOR, T_OUTRO - 0.05), "sfx": sfx, "music_gain": 0.75}
