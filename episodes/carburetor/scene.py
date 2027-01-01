"""How a carburetor actually works: visuals + sound plan. Cues tied to narration via F(line, word).

Scenes
  HOOK   (hook, what)   FROSTY MORNING, looking DOWN into a classic pickup's open engine bay: raised hood, fenders,
                        round chrome air cleaner on a V8, grille + headlamps, breath-like steam. A myth pill
                        "THE ENGINE SUCKS THE FUEL IN" is struck through on "nothing really sucks", stamp
                        "WHAT PUSHES IT?". On "what" the air-cleaner lid lifts off, a crossed "COMPUTER" chip, and
                        the view dives down the carburetor throat.
  MIX    (problem)      1 : 14.7 by weight: one amber fuel block against air blocks stacking to fifteen, then a
                        throttle sweep IDLE -> FLAT OUT with the ratio held (check).
  SECTION (parts..outro) FLAT VERTICAL SECTION of a single-barrel downdraft carb: air horn + choke plate, venturi
                        waist, main nozzle, throttle plate, manifold to the engine; float bowl with float + needle valve
                        (the float level is simulated: fuel out vs needle inflow), vent tube, main jet and the passage
                        up to the nozzle. Air particles move in a volume coordinate (continuity: speed = Q / width),
                        the pressure profile (left graph) is Bernoulli dp ~ Q^2 (1/A^2 - 1/A0^2) plus choke and
                        throttle losses, fuel flow ~ sqrt(dp at the nozzle). The ratio readout is computed from that,
                        so it holds ~14.7 across the throttle range and drops (richer) when the choke closes.
Colours: CYAN air / baseline, AMBER fuel + pressure push, YEL annotations, RED key moment, GREEN checks.
Audio: synthesized V8 idle + intake rush (level from the airflow model), needle ticks, plate clunks (ElevenLabs paused).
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
T_EVERYONE = F("hook", "everyone")
T_SUCKS = F("hook", "sucks")
T_NOTHING = F("hook", "nothing")
T_REALLY = F("hook", "really")
T_SUCKS2 = F("hook", "sucks.")
T_WHATS = F("hook", "what's")
T_PUSHING = F("hook", "pushing")
T_WHAT = L("what")["start"]
T_CARB_W = F("what", "carburetor")
T_ACTUALLY = F("what", "actually")
T_COMPUTER = F("what", "computer")
T_PROB = L("problem")["start"]
T_GASOLINE = F("problem", "gasoline")
T_FIFTEEN = F("problem", "fifteen")
T_WEIGHT = F("problem", "weight")
T_BURN = F("problem", "burn")
T_MIXW = F("problem", "mix")
T_IDLE = F("problem", "idle")
T_FLAT = F("problem", "flat")
T_PARTS = L("parts")["start"]
T_BOWL = F("parts", "bowl.")
T_FLOAT = F("parts", "float", 1)
T_NEEDLE = F("parts", "needle")
T_LEVEL = F("parts", "level")
T_PUT = F("parts", "put.")
T_TUBE = F("parts", "tube")
T_NARROW = F("parts", "narrow")
T_WAIST_P = F("parts", "waist,")
T_VENTURI = F("parts", "venturi.")
T_HOW = L("how")["start"]
T_OPEN = F("how", "open")
T_THROTTLE = F("how", "throttle")
T_RUSHES = F("how", "rushes")
T_SPEEDS = F("how", "speeds")
T_PRESSURE_H = F("how", "pressure")
T_DROPS = F("how", "drops.")
T_RE = L("rehook")["start"]
T_SHOVES = F("rehook", "shoves")
T_TUBE_R = F("rehook", "tube?")
T_KEY = L("key")["start"]
T_SITTING = F("key", "sitting")
T_BOWL_K = F("key", "bowl.")
T_VENTED = F("key", "vented,")
T_PRESSES = F("key", "presses")
T_FORCES = F("key", "forces")
T_LOWP = F("key", "low")
T_MIST = F("key", "mist.")
T_RES = L("result")["start"]
T_MORE1 = F("result", "more", 0)
T_LOWER = F("result", "lower")
T_MORE3 = F("result", "more", 1)
T_AIRFLOW = F("result", "airflow")
T_METERS = F("result", "meters")
T_TINY = F("result", "tiny")
T_JET = F("result", "jet")
T_RATIO = F("result", "ratio.")
T_CHOKE_L = L("choke")["start"]
T_COLD = F("choke", "cold")
T_CHOKE = F("choke", "choke")
T_CLOSES = F("choke", "closes")
T_FALLS = F("choke", "falls")
T_RICHER = F("choke", "richer.")
T_OUTRO = L("outro")["start"]
T_SENSORS = F("outro", "sensors")
T_COMP_O = F("outro", "computer,")
T_JUST = F("outro", "just")

S_HOOK = (0.0, T_PROB + 0.5)
S_MIX = (T_PROB - 0.1, T_PARTS - 0.02)
S_SEC = (T_PARTS - 0.3, T_END + 0.8)


def appear(t, t0, d=0.35):
    return eout(lin(t, t0 - 0.12, t0 + d))


C_BODY = hx("#3b4556")
C_BODY_L = hx("#566175")
C_FUEL = AMBER
C_FUEL_D = hx("#7a5208")
C_PLATE = hx("#c7d0dc")

# ================================================================== carburetor geometry (flat section, screen px)
CX = 400.0                  # throat centre line
Y_IN = 470.0                # air particles start (above the horn)
Y_HORN = 560.0              # top of the body / air horn
Y_CHOKE = 620.0
Y_C0, Y_W, Y_D1 = 665.0, 800.0, 935.0   # converge start, waist, diverge end
Y_THR = 1010.0
Y_BOT = 1130.0              # bottom of the carb body (manifold flange)
Y_OUTF = 1215.0             # particles end (in the manifold)
HW_HORN, HW_W, HW_LOW = 120.0, 58.0, 108.0
BX0, BX1 = 232.0, 578.0     # body outer x
BOWL = (578.0, 770.0, 882.0, 1040.0)    # bowl outer box
BIN = (596.0, 788.0, 864.0, 1022.0)     # bowl cavity
Y_LVL0 = 862.0              # float level when the needle is shut
Y_SEAT = 788.0
X_NEEDLE = 748.0
X_VENT = 622.0
Y_VENT_TOP = 600.0
JET = (626.0, 1002.0)       # main jet (in the bowl floor corner)
X_WELL = 540.0              # vertical passage inside the throat wall
NOZ_TIP = (CX + 8.0, 798.0)


def hw(y):
    """Throat half width at screen height y."""
    if y < Y_C0:
        return HW_HORN
    if y < Y_W:
        u = (y - Y_C0) / (Y_W - Y_C0)
        return HW_W + (HW_HORN - HW_W) * 0.5 * (1 + math.cos(math.pi * u))
    if y < Y_D1:
        u = (y - Y_W) / (Y_D1 - Y_W)
        return HW_W + (HW_LOW - HW_W) * 0.5 * (1 - math.cos(math.pi * u))
    return HW_LOW


_YS = np.linspace(Y_IN, Y_OUTF, 600)
_AS = np.array([2 * hw(y) for y in _YS])
_VS = np.concatenate([[0.0], np.cumsum(0.5 * (_AS[1:] + _AS[:-1]) * np.diff(_YS))])   # volume coordinate
V_TOT = _VS[-1]
A_IN = 2 * HW_HORN
A_W = 2 * HW_W
_BERN = 1.0 / (1.0 / A_W ** 2 - 1.0 / A_IN ** 2)


def y_of_v(v):
    return float(np.interp(v, _VS, _YS))


# ================================================================== control inputs (throttle, choke) vs time
def throttle(t):
    """Throttle opening 0 (shut) .. 1 (wide open)."""
    return smooth(t, [(0.0, 0.0), (T_OPEN - 0.05, 0.0), (T_RUSHES + 0.2, 0.62), (T_RES - 0.2, 0.62),
                      (T_MORE1 + 0.1, 0.62), (T_LOWER + 0.1, 1.0), (T_METERS, 1.0), (T_TINY, 0.55),
                      (T_CHOKE_L - 0.1, 0.55), (T_COLD + 0.2, 0.32), (T_OUTRO + 0.2, 0.32), (T_SENSORS + 0.4, 0.55),
                      (T_TOTAL + 1, 0.55)])


def choke(t):
    """Choke closure 0 (open) .. 1 (closed as far as it goes)."""
    return smooth(t, [(0.0, 0.0), (T_CHOKE - 0.05, 0.0), (T_CLOSES + 0.45, 1.0), (T_OUTRO - 0.1, 1.0),
                      (T_SENSORS + 0.3, 0.0), (T_TOTAL + 1, 0.0)])


def airflow(t):
    """Airflow Q, 0..1 (engine demand through the throttle)."""
    ps = throttle(t)
    return 0.0 if ps <= 0 else 0.08 + 0.92 * ps ** 0.9


KC = 0.95   # choke loss coefficient (pressure drop below the closed choke, in units of the venturi drop)


def dp_at(y, q, ch, ps):
    """Pressure drop below atmospheric at height y (normalised: 1 = full-throttle venturi drop)."""
    a = 2 * hw(y)
    d = q * q * _BERN * (1.0 / a ** 2 - 1.0 / A_IN ** 2)
    if y > Y_CHOKE:
        d += KC * ch * q * q * 1.0
    if y > Y_THR:
        d += 0.55 * (1 - ps) ** 2 * (q > 0)     # manifold vacuum below a nearly shut throttle
    return max(0.0, d)


def dp_nozzle(t):
    q, ch, ps = airflow(t), choke(t), throttle(t)
    return dp_at(Y_W, q, ch, ps)


def fuel_flow(t):
    """Fuel flow (same units as airflow / 14.7): fuel ~ sqrt(pressure difference at the nozzle)."""
    return math.sqrt(dp_nozzle(t))


def ratio(t):
    q = airflow(t)
    qf = fuel_flow(t)
    if q < 0.02 or qf < 1e-3:
        return None
    return 14.7 * q / qf


# ---- float level simulation: fuel leaves through the jet, the needle lets fuel in when the float drops
def _sim():
    dt = 1.0 / 120
    ts = np.arange(0.0, T_TOTAL + 1.0, dt)
    lvl = np.zeros_like(ts)          # level drop in px below Y_LVL0 (>= 0); starts empty before the fill
    fill = np.zeros_like(ts)
    drop = 0.0
    for i, x in enumerate(ts):
        if x < T_PARTS + 0.2:
            drop = 140.0             # bowl empty-ish before the fill
        else:
            out = 7.0 * fuel_flow(x)
            inflow = 60.0 * clamp(drop / 10.0)            # needle opening grows with the float drop
            if x < T_BOWL + 0.2:
                inflow = 0.0
            drop = max(0.0, drop + (out - inflow) * dt)
        lvl[i] = drop
        fill[i] = 60.0 * clamp(drop / 10.0) if x > T_BOWL + 0.2 else 0.0
    return ts, lvl, fill


_TS, _DROP, _INFL = _sim()


def level_y(t):
    return Y_LVL0 + float(np.interp(t, _TS, _DROP))


def inflow(t):
    return float(np.interp(t, _TS, _INFL))


def vol_pos(t):
    """Integrated air volume (px^2 of section) that has passed, for the particle positions."""
    return float(np.interp(t, _TS, _VPOS))


def _vpos():
    dt = 1.0 / 120
    v = np.zeros_like(_TS)
    acc = 0.0
    for i, x in enumerate(_TS):
        acc += airflow(x) * 1.15e5 * dt
        v[i] = acc
    return v


_VPOS = _vpos()


def check_physics():
    bad = []
    r_open = [ratio(x) for x in np.linspace(T_RUSHES + 0.5, T_CHOKE - 0.2, 60)]
    r_open = [r for r in r_open if r is not None]
    if r_open and (max(r_open) - min(r_open)) > 0.05:
        bad.append("ratio not held without choke")
    rc = ratio(T_CLOSES + 0.6)
    if rc is None or rc > 12.5:
        bad.append("choke does not richen")
    if max(level_y(x) for x in np.linspace(T_PUT, T_END, 80)) > Y_LVL0 + 12:
        bad.append("float level not held")
    return bad


assert not check_physics(), check_physics()


# ================================================================== HOOK: frosty engine bay from above
HOOK_CARB = (540.0, 880.0)


def draw_bay(cv, t):
    p = skia.Paint()
    p.setShader(lin_grad((0, 0), (0, H), [hx("#0c1424"), hx("#18243a"), hx("#0a0f18")], [0, 0.5, 1]))
    cv.drawRect(skia.Rect.MakeWH(W, H), p)
    # raised hood (underside) at the top
    hood = np.array([[150, 150], [930, 150], [980, 560], [100, 560]])
    hp = skia.Paint(AntiAlias=True)
    hp.setShader(lin_grad((0, 150), (0, 560), [hx("#1a2333"), hx("#2a3447")]))
    cv.drawPath(poly_path(hood), hp)
    for i in range(4):
        cv.drawLine(230 + i * 30, 200 + i * 80, 850 - i * 30, 200 + i * 80, paint(hx("#3a4559"), a=0.6, stroke=3))
    cv.drawLine(150, 150, 100, 560, paint(hx("#4a5568"), stroke=3))
    cv.drawLine(930, 150, 980, 560, paint(hx("#4a5568"), stroke=3))
    # fenders
    for x0, x1 in ((40, 178), (902, 1040)):
        fp = skia.Paint(AntiAlias=True)
        fp.setShader(lin_grad((x0, 0), (x1, 0), [hx("#24545a"), hx("#3f7e84"), hx("#24545a")]))
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x0, 560, x1, 1300), 40, 40), fp)
    # engine bay opening
    bay = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(178, 560, 902, 1250), 30, 30)
    cv.drawRRect(bay, paint(hx("#07090e")))
    cv.drawRRect(bay, paint(hx("#2f3a4d"), stroke=3))
    # valve covers + intake manifold (V8 from above)
    for x0 in (238, 702):
        vp = skia.Paint(AntiAlias=True)
        vp.setShader(lin_grad((x0, 0), (x0 + 140, 0), [hx("#4a1f22"), hx("#7a3236"), hx("#4a1f22")]))
        rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x0, 660, 140, 470), 40, 40)
        cv.drawRRect(rr, vp)
        cv.drawRRect(rr, paint(hx("#a0545a"), a=0.6, stroke=2))
        for j in range(4):
            yy = 720 + j * 110
            px = x0 - 14 if x0 < 540 else x0 + 154
            cv.drawCircle(px, yy, 9, paint(hx("#d9d2c4")))
            cv.drawLine(px, yy, 540, 1175, paint(hx("#1b1b1b"), a=0.9, stroke=5))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(398, 700, 682, 1120), 24, 24), paint(hx("#5a6374")))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(398, 700, 682, 1120), 24, 24),
                 paint(hx("#8a94a5"), a=0.6, stroke=2))
    cv.drawCircle(540, 1175, 34, paint(hx("#2a2f38")))
    cv.drawCircle(540, 1175, 34, paint(hx("#6c7687"), stroke=3))
    # radiator + grille + bumper + headlamps (front of the truck at the bottom)
    cv.drawRect(skia.Rect.MakeLTRB(250, 1205, 830, 1245), paint(hx("#1b222e")))
    for i in range(30):
        cv.drawLine(255 + i * 19.3, 1207, 255 + i * 19.3, 1243, paint(hx("#2c3646"), stroke=2))
    gp = skia.Paint(AntiAlias=True)
    gp.setShader(lin_grad((0, 1300), (0, 1400), [hx("#d7dde6"), hx("#7d8796"), hx("#c8cfd9")]))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(60, 1310, 1020, 1400), 30, 30), gp)
    for x in (200, 880):
        look.bloom(cv, x, 1275, 24, hx("#fff1cf"), a=0.85)
    # frost specks
    rng = np.random.default_rng(11)
    for _ in range(170):
        x, y = rng.uniform(40, 1040), rng.uniform(560, 1400)
        if 178 < x < 902 and 560 < y < 1250:
            continue
        cv.drawCircle(x, y, rng.uniform(1, 3), paint(hx("#dfeaff"), a=rng.uniform(0.3, 0.8)))


def draw_air_cleaner(cv, t, lift):
    x, y = HOOK_CARB
    # carburetor top revealed under the lid: throat opening + choke plate edge-on
    cv.drawCircle(x, y, 150, paint(hx("#4b5566")))
    cv.drawCircle(x, y, 150, paint(MUTED, stroke=3))
    cv.drawCircle(x, y, 88, paint(hx("#05070b")))
    cv.drawCircle(x, y, 88, paint(CYAN, a=0.5 + 0.5 * lift, stroke=3))
    cv.drawLine(x - 84, y, x + 84, y, paint(C_PLATE, a=0.7, stroke=7))
    cv.drawCircle(x, y, 7, paint(INK))
    if lift < 1:
        a = 1 - lift
        dy = -260 * ease(lift)
        cv.save()
        cv.translate(0, dy)
        look.soft_shadow(cv, x, y + 30 - dy * 0.4, 380, 80, a=0.5 * a)
        lp = skia.Paint(AntiAlias=True)
        lp.setShader(skia.GradientShader.MakeRadial(skia.Point(x - 60, y - 60), 260,
                                                    [col(hx("#f2f5fa")), col(hx("#8d97a8")), col(hx("#4b5566"))],
                                                    [0, 0.55, 1]))
        lp.setAlphaf(a)
        cv.drawCircle(x, y, 178, lp)
        cv.drawCircle(x, y, 178, paint(hx("#ffffff"), a=0.5 * a, stroke=3))
        cv.drawCircle(x, y, 118, paint(hx("#ffffff"), a=0.25 * a, stroke=2))
        cv.drawCircle(x, y, 22, paint(hx("#cfd6e0"), a=a))
        cv.drawRect(skia.Rect.MakeXYWH(x - 40, y - 6, 80, 12), paint(hx("#aeb7c4"), a=a))
        cv.restore()


def draw_hook(cv, t, k):
    if k <= 0:
        return
    zoom = ease(lin(t, T_COMPUTER + 0.35, T_PROB + 0.35))
    lift = ease(lin(t, T_CARB_W - 0.1, T_CARB_W + 0.8))
    cv.saveLayerAlpha(None, int(255 * k * (1 - ease(lin(t, T_PROB - 0.6, T_PROB + 0.4)))))
    cv.save()
    push = 1 + 0.04 * lin(t, 0, T_WHAT)
    s = push * (1 + 7.0 * zoom ** 1.6)
    x, y = HOOK_CARB
    cv.translate(540, 880 + (1 - zoom) * 0)
    cv.scale(s, s)
    cv.translate(-x, -y)
    draw_bay(cv, t)
    draw_air_cleaner(cv, t, lift)
    # steam / breath drifting up out of the bay
    for i in range(7):
        t0 = i * 0.9
        age = (t - t0) % 6.3
        look.puff(cv, 260 + i * 95, 1230, age, life=6.0, size=55, c=hx("#c9d6ea"), a=0.22, drift=(40, -420))
    cv.restore()
    look.vignette(cv, 0.45)
    cv.restore()
    kk = k * (1 - zoom)
    if kk <= 0:
        return
    # myth pill, struck through on "nothing really sucks"
    km = kk * appear(t, T_EVERYONE, 0.3) * (1 - ease(lin(t, T_WHAT, T_WHAT + 0.5)))
    if km > 0:
        f = font("inter_blk", 35)
        s = "\u201cTHE ENGINE SUCKS THE FUEL IN\u201d"
        x0, bw, bh = pill(cv, 540, 560, s, f, INK, border=MUTED, a=km, align="center", tracking=1, pad=(26, 16))
        hl = appear(t, T_SUCKS, 0.25)
        sx0 = x0 + 26 + text_w("\u201cTHE ENGINE ", f, 1)
        sx1 = sx0 + text_w("SUCKS", f, 1)
        cv.drawRect(skia.Rect.MakeLTRB(sx0 - 4, 540, sx1 + 4, 580), paint(YEL, a=0.18 * km * hl))
        st = ease(lin(t, T_SUCKS2 - 0.35, T_SUCKS2 + 0.05))
        if st > 0:
            cv.drawLine(x0 + 14, 562, x0 + 14 + (bw - 28) * st, 558, paint(RED, a=km, stroke=7))
            cross_icon(cv, x0 + bw + 8, 520, 46 * st, RED, a=km)
    brand.stamp(cv, t, "WHAT PUSHES IT?", T_WHATS - 0.1, dur=T_WHAT - T_WHATS + 0.3, center=(540, 1120),
                color=YEL, bg=hx("#2a2405"))
    # "no computer" chip during "what"
    kc = k * appear(t, T_COMPUTER - 0.05, 0.3) * (1 - ease(lin(t, T_PROB - 0.5, T_PROB)))
    if kc > 0:
        x0, bw, bh = pill(cv, 540, 1300, "COMPUTER", font("inter_xb", 36), MUTED, border=RED, a=kc, align="center",
                          tracking=3, pad=(30, 14))
        cv.drawLine(x0 + 18, 1300, x0 + bw - 18, 1300, paint(RED, a=kc, stroke=5))
        cross_icon(cv, x0 + bw + 30, 1300, 40, RED, a=kc)
    if t > T_CARB_W - 0.1:
        brand.label(cv, t, "CARBURETOR", (540, 880 - 90), (560, 640), CYAN, T_CARB_W - 0.05, T_COMPUTER + 0.2)


# ================================================================== MIX: air to fuel by weight
def draw_mix(cv, t, a):
    if a <= 0:
        return
    cv.saveLayerAlpha(None, int(255 * a))
    y0 = 700
    # fuel block (left)
    kf = appear(t, T_GASOLINE, 0.35)
    bs = 62
    if kf > 0:
        fx, fy = 300, y0 + 300
        r = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(fx - bs / 2, fy - bs / 2 + (1 - kf) * 40, bs, bs), 10, 10)
        cv.drawRRect(r, paint(C_FUEL, a=0.45 * kf, blur=12))
        cv.drawRRect(r, paint(C_FUEL, a=kf))
        draw_text(cv, "FUEL", fx, fy + 82, font("inter_xb", 30), C_FUEL, a=kf, align="center", tracking=3)
        draw_text(cv, "1", fx, fy - 56, font("inter_blk", 56), INK, a=kf, align="center")
    # air blocks stacking to fifteen (3 columns x 5)
    n = int(round(15 * ease(lin(t, T_FIFTEEN - 0.25, T_WEIGHT + 0.5))))
    kg = appear(t, T_GASOLINE + 0.2, 0.4)
    if kg > 0:
        for i in range(n, 15):
            c, r_ = i % 3, i // 3
            x = 560 + c * (bs + 12)
            y = y0 + 330 - r_ * (bs + 12)
            rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - bs / 2, y - bs / 2, bs, bs), 10, 10)
            p = paint(CYAN, a=0.35 * kg, stroke=2)
            p.setPathEffect(skia.DashPathEffect.Make([8, 6], 0))
            cv.drawRRect(rr, p)
        draw_text(cv, "?", 800, y0 + 90, font("inter_blk", 56), MUTED, a=kg * (1 - appear(t, T_FIFTEEN, 0.2)))
    if n > 0 or t > T_FIFTEEN - 0.3:
        for i in range(n):
            c, r_ = i % 3, i // 3
            x = 560 + c * (bs + 12)
            y = y0 + 330 - r_ * (bs + 12)
            rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - bs / 2, y - bs / 2, bs, bs), 10, 10)
            cv.drawRRect(rr, paint(CYAN, a=0.25))
            cv.drawRRect(rr, paint(CYAN, stroke=3))
        ka = appear(t, T_FIFTEEN, 0.3)
        draw_text(cv, "AIR", 634, y0 + 412, font("inter_xb", 30), CYAN, a=ka, align="center", tracking=3)
        draw_text(cv, str(n) if n < 15 else "14.7", 800, y0 + 90, font("inter_blk", 56), INK, a=ka, align="left")
        draw_text(cv, ":", 440, y0 + 320, font("inter_blk", 90), MUTED, a=ka, align="center")
    kw = appear(t, T_WEIGHT, 0.3)
    if kw > 0:
        pill(cv, 540, y0 - 40, "BY WEIGHT", font("inter_xb", 30), INK, border=YEL, a=kw, align="center", tracking=3)
    kb = appear(t, T_BURN, 0.3)
    if kb > 0:
        chips_y = y0 + 520
        brand.chips(cv, kb, chips_y, [("BURNS COMPLETELY", kb)], center=True)
    # throttle sweep: idle -> flat out, ratio held
    kt = appear(t, T_MIXW, 0.3)
    if kt > 0:
        sw = ease(lin(t, T_IDLE - 0.1, T_FLAT + 0.4))
        bx0, bx1, by = 200, 880, y0 + 640
        cv.drawLine(bx0, by, bx1, by, paint(hx("#263043"), a=kt, stroke=14, cap=skia.Paint.kRound_Cap))
        cv.drawLine(bx0, by, bx0 + (bx1 - bx0) * (0.08 + 0.92 * sw), by,
                    paint(RED, a=kt, stroke=14, cap=skia.Paint.kRound_Cap))
        draw_text(cv, "IDLE", bx0, by + 50, font("inter_xb", 26), MUTED, a=kt, tracking=2)
        draw_text(cv, "FLAT OUT", bx1, by + 50, font("inter_xb", 26), MUTED, a=kt, align="right", tracking=2)
        draw_text(cv, "THROTTLE", bx0, by - 30, font("inter_xb", 24), MUTED, a=kt, tracking=3)
        hold = appear(t, T_FLAT, 0.3)
        if hold > 0:
            brand.chips(cv, kt * hold, by + 118, [("MIX HOLDS 14.7 : 1", hold)], center=True)
    cv.restore()


# ================================================================== SECTION drawing
def rect(cv, x0, y0, x1, y1, c, a=1.0, r=4.0):
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x0, y0, x1, y1), r, r), paint(c, a=a))


def throat_poly(side):
    ys = np.linspace(Y_HORN, Y_BOT, 120)
    return np.array([[CX + side * hw(y), y] for y in ys])


def body_path():
    """Carb body outline minus the throat: drawn as two wall polygons."""
    left = np.vstack([[[BX0, Y_HORN]], throat_poly(-1), [[BX0, Y_BOT]]])
    right = np.vstack([[[BX1, Y_HORN]], throat_poly(+1), [[BX1, Y_BOT]]])
    return left, right


def hatch(cv, poly, a):
    cv.save()
    cv.clipPath(poly_path(poly), skia.ClipOp.kIntersect, True)
    for i in range(-40, 60):
        x = 100 + i * 22
        cv.drawLine(x, 500, x + 700, 1200, paint(hx("#4d586b"), a=0.35 * a, stroke=2))
    cv.restore()


def plate(cv, cx, cy, half, phi, a, c=C_PLATE, glow=0.0):
    """Butterfly plate in section. phi = 0 open (edge-on, vertical), pi/2 shut (horizontal)."""
    dx, dy = half * math.sin(phi), half * math.cos(phi)
    if glow > 0:
        cv.drawLine(cx - dx, cy - dy, cx + dx, cy + dy, paint(c, a=0.5 * a * glow, stroke=20, blur=8))
    p = paint(c, a=a, stroke=9)
    p.setStrokeCap(skia.Paint.kRound_Cap)
    cv.drawLine(cx - dx, cy - dy, cx + dx, cy + dy, p)
    cv.drawCircle(cx, cy, 9, paint(hx("#1a2130"), a=a))
    cv.drawCircle(cx, cy, 9, paint(INK, a=a, stroke=2.5))


def thr_phi(t):
    ps = throttle(t)
    return math.radians(84) * (1 - ps) + math.radians(8) * ps


def choke_phi(t):
    return math.radians(0) + math.radians(72) * choke(t)


def passage_pts():
    """Main circuit: jet -> along the bowl floor -> up the well in the wall -> nozzle into the waist."""
    x_j, y_j = JET
    return np.array([[x_j + 30, y_j], [x_j, y_j], [x_j - 60, y_j], [X_WELL, y_j], [X_WELL, y_j - 100],
                     [X_WELL, Y_W + 60], [X_WELL, Y_W - 2], [X_WELL - 40, Y_W - 2], [CX + 60, Y_W - 2],
                     [NOZ_TIP[0], NOZ_TIP[1]]])


def _pdist(pts):
    d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(pts, axis=0).T))])
    return d


def passage_fill_pts(t):
    """Part of the passage filled with fuel: up to the bowl level while still, all of it while flowing."""
    pts = passage_pts()
    lvl = level_y(t)
    qf = fuel_flow(t)
    d = _pdist(pts)
    # static: fuel stands in the well at the bowl level
    d_static = d[5] - (Y_W + 60 - lvl) if lvl > Y_W + 60 else d[5]
    d_static = float(np.interp(lvl, [Y_W + 60, JET[1]], [d[5], d[3]])) if lvl < JET[1] else d[3]
    full = d[-1]
    k = clamp((qf - 0.05) / 0.15)
    return pts, d, d_static + (full - d_static) * k


def draw_passage(cv, t, a, prog):
    if a <= 0 or prog <= 0:
        return
    pts = passage_pts()
    from ev.parts import pipe
    pipe(cv, pts, 16, hx("#3a4556"), a=a, prog=prog, glass=True)
    pts_, d, dfill = passage_fill_pts(t)
    if dfill > 1 and prog >= 1:
        # polyline prefix up to dfill
        out = [pts[0]]
        for i in range(1, len(pts)):
            if d[i] <= dfill:
                out.append(pts[i])
            else:
                u = (dfill - d[i - 1]) / (d[i] - d[i - 1])
                out.append(pts[i - 1] + (pts[i] - pts[i - 1]) * u)
                break
        pth = poly_path(np.array(out), close=False)
        pp = paint(C_FUEL, a=0.85 * a, stroke=9)
        pp.setStrokeCap(skia.Paint.kRound_Cap)
        pp.setStrokeJoin(skia.Paint.kRound_Join)
        cv.drawPath(pth, pp)
    qf = fuel_flow(t)
    if qf > 0.2 and prog >= 1:
        from ev.parts import flow
        flow(cv, pts, t, 60 + 160 * qf, 34, hx("#ffe3a1"), r=3.5, a=a * clamp((qf - 0.2) / 0.2), glow=False,
             offset=vol_pos(t) * 0.0)
    # nozzle tip
    cv.drawCircle(NOZ_TIP[0], NOZ_TIP[1], 8, paint(hx("#8d97ab"), a=a * clamp(prog)))


def draw_mist(cv, t, a):
    qf = fuel_flow(t)
    if a <= 0 or qf < 0.15:
        return
    k = clamp((qf - 0.15) / 0.2) * a
    rng = np.random.default_rng(5)
    q = airflow(t)
    n = int(40 + 60 * qf)
    life = 0.9
    vp = vol_pos(t)
    for i in range(n):
        ph = rng.uniform(0, 1)
        age = ((t * (0.9 + 0.9 * q)) + ph) % life
        u = age / life
        spread = rng.uniform(-1, 1)
        y = NOZ_TIP[1] + 8 + u * (Y_OUTF - NOZ_TIP[1])
        x = NOZ_TIP[0] + spread * hw(y) * 0.8 * u ** 0.6
        r = 3.0 + 3.5 * (1 - u)
        cv.drawCircle(x, y, r * 2.2, paint(C_FUEL, a=0.18 * k * (1 - u), blur=3))
        cv.drawCircle(x, y, r, paint(hx("#ffd479"), a=0.8 * k * (1 - 0.7 * u)))


def draw_air(cv, t, a):
    q = airflow(t)
    if a <= 0 or q <= 0.001:
        return
    vp = vol_pos(t)
    lanes = np.linspace(-0.75, 0.75, 5)
    dv = 6200.0
    k = a * clamp(q / 0.1)
    ch = choke(t)
    for li, s in enumerate(lanes):
        n = int(V_TOT / dv) + 2
        for j in range(n):
            v = (vp + j * dv + li * dv * 0.37) % V_TOT
            y = y_of_v(v)
            # lanes squeeze toward the gaps around a closing choke plate
            ss = s
            if ch > 0 and Y_CHOKE - 40 < y < Y_CHOKE + 60:
                ss = math.copysign(0.75 + 0.2 * abs(s), s) * ch + s * (1 - ch)
            x = CX + ss * hw(y)
            sp = q / (2 * hw(y)) * 240           # relative speed (1 at the horn at full flow)
            ln = 10 + 46 * sp
            edge = clamp(min(v, V_TOT - v) / (dv * 1.2))
            c = mix(CYAN, hx("#e4f7ff"), clamp((sp - 1.2) / 0.8))
            cv.drawLine(x, y - ln, x, y, paint(c, a=0.4 * k * edge, stroke=4, cap=skia.Paint.kRound_Cap))
            cv.drawCircle(x, y, 4.5, paint(c, a=0.85 * k * edge))


def draw_bowl(cv, t, a, kfloat, kneedle, kvent):
    x0, y0, x1, y1 = BOWL
    ix0, iy0, ix1, iy1 = BIN
    rect(cv, x0, y0, x1, y1, C_BODY, a=a, r=14)
    rect(cv, ix0, iy0, ix1, iy1, hx("#070a10"), a=a, r=8)
    hatch(cv, np.array([[x0, y0], [x1, y0], [x1, y1], [x0, y1], [x0, iy1], [ix1, iy1], [ix1, iy0], [x0, iy0]]), a)
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x0, y0, x1, y1), 14, 14), paint(C_BODY_L, a=a, stroke=2.5))
    # fuel
    ly = level_y(t)
    if ly < iy1:
        fp = skia.Paint(AntiAlias=True)
        fp.setShader(lin_grad((0, ly), (0, iy1), [C_FUEL, C_FUEL_D]))
        fp.setAlphaf(0.9 * a)
        cv.drawRect(skia.Rect.MakeLTRB(ix0, ly, ix1, iy1), fp)
        wob = 2.0 * math.sin(t * 5.0)
        cv.drawLine(ix0, ly + wob * 0.3, ix1, ly - wob * 0.3, paint(hx("#ffe0a0"), a=0.9 * a, stroke=3))
    # float + needle
    fy = min(ly, iy1 - 40) - 22            # float top rides on the fuel (about half submerged)
    if kfloat > 0:
        fr = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(668, fy, 830, fy + 48), 22, 22)
        cv.drawRRect(fr, paint(hx("#b9c3d1"), a=a * kfloat))
        cv.drawRRect(fr, paint(INK, a=0.6 * a * kfloat, stroke=2))
        cv.drawLine(668, fy + 24, 612, fy + 10, paint(hx("#9aa5b5"), a=a * kfloat, stroke=5))
        cv.drawCircle(612, fy + 10, 6, paint(INK, a=a * kfloat))
    # inlet (from the tank) + seat
    from ev.parts import pipe, flow
    inlet = np.array([[948, 712], [X_NEEDLE, 712], [X_NEEDLE, Y_SEAT - 8]])
    pipe(cv, inlet, 20, hx("#3a4556"), a=a * kneedle, glass=True)
    rect(cv, X_NEEDLE - 20, Y_SEAT - 22, X_NEEDLE + 20, Y_SEAT, C_BODY_L, a=a * kneedle, r=3)
    needle_top = fy - 58 + 0.0
    nt = max(Y_SEAT - 2, needle_top)
    if kneedle > 0:
        cv.drawPath(poly_path(np.array([[X_NEEDLE - 8, fy], [X_NEEDLE + 8, fy], [X_NEEDLE + 8, nt + 14],
                                        [X_NEEDLE, nt], [X_NEEDLE - 8, nt + 14]])), paint(hx("#e2e7ee"), a=a * kneedle))
        fin = inflow(t)
        if fin > 3:
            flow(cv, inlet, t, 160, 26, hx("#ffd479"), r=4, a=a * kneedle * clamp(fin / 20), glow=False)
            for i in range(5):
                u = ((t * 2.2 + i / 5) % 1.0)
                cv.drawCircle(X_NEEDLE + 14 * math.sin(i * 2.1), Y_SEAT + u * (ly - Y_SEAT), 3.5,
                              paint(hx("#ffd479"), a=0.8 * a * clamp(fin / 20) * (1 - u)))
    # vent tube
    if kvent > 0:
        vent = np.array([[X_VENT, iy0 + 4], [X_VENT, Y_VENT_TOP + 20], [X_VENT, Y_VENT_TOP]])
        pipe(cv, vent, 18, hx("#3a4556"), a=a * kvent, glass=True)
        cv.drawLine(X_VENT - 16, Y_VENT_TOP, X_VENT + 16, Y_VENT_TOP, paint(C_BODY_L, a=a * kvent, stroke=4))
    return fy


def draw_engine_below(cv, t, a):
    """Manifold flange + 'to the engine' arrows under the carb."""
    if a <= 0:
        return
    rect(cv, CX - 150, Y_BOT, CX + 150, Y_BOT + 26, C_BODY, a=a, r=4)
    rect(cv, CX - HW_LOW, Y_BOT - 4, CX + HW_LOW, Y_BOT + 30, hx("#070a10"), a=a, r=2)
    mp = np.array([[CX - HW_LOW, Y_BOT + 26], [CX - HW_LOW - 30, Y_BOT + 110], [CX + HW_LOW + 30, Y_BOT + 110],
                   [CX + HW_LOW, Y_BOT + 26]])
    cv.drawPath(poly_path(mp), paint(hx("#0a0f18"), a=a))
    cv.drawPath(poly_path(mp), paint(C_BODY_L, a=a, stroke=2))
    draw_text(cv, "TO THE ENGINE", CX, Y_BOT + 150, font("inter_xb", 24), MUTED, a=a, align="center", tracking=3)
    q = airflow(t)
    if q > 0.01:
        for i, dx in enumerate((-90, 0, 90)):
            u = (t * (0.6 + q) + i * 0.33) % 1.0
            yy = Y_BOT + 40 + u * 50
            cv.drawLine(CX + dx, yy - 18, CX + dx, yy, paint(CYAN, a=a * (1 - u) * clamp(q * 4), stroke=4))


# ---- pressure profile graph (left), aligned with the throat's height
GX1, GX0 = 206.0, 86.0         # atmospheric line, max drop


def draw_pressure(cv, t, a):
    if a <= 0:
        return
    cv.saveLayerAlpha(None, int(255 * a))
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(64, 520, 224, 1150), 18, 18)
    cv.drawRRect(rr, paint(hx("#0b111c"), a=0.9))
    cv.drawRRect(rr, paint(hx("#2a3446"), stroke=2))
    draw_text(cv, "PRESSURE", 144, 552, font("inter_xb", 20), MUTED, align="center", tracking=3)
    p = paint(AMBER, a=0.7, stroke=3)
    p.setPathEffect(skia.DashPathEffect.Make([10, 8], 0))
    cv.drawLine(GX1, 570, GX1, 1130, p)
    draw_text(cv, "AIR", GX1 - 6, 1142, font("inter_sb", 15), AMBER, align="right", tracking=1)
    q, ch, ps = airflow(t), choke(t), throttle(t)
    ys = np.linspace(580, 1120, 110)
    pts = []
    for y in ys:
        d = dp_at(y, q, ch, ps)
        pts.append([GX1 - (GX1 - GX0) * clamp(d / 1.6), y])
    pts = np.array(pts)
    prog = ease(lin(t, T_PRESSURE_H - 0.1, T_DROPS + 0.4))
    brand.curve(cv, pts, CYAN, a=1.0, prog=prog, width=4)
    # waist marker
    dw = dp_at(Y_W, q, ch, ps)
    xw = GX1 - (GX1 - GX0) * clamp(dw / 1.6)
    if prog > 0.5:
        cv.drawCircle(xw, Y_W, 9, paint(RED, a=0.6, blur=5))
        cv.drawCircle(xw, Y_W, 5, paint(INK))
        draw_text(cv, "LOW", xw - 4, Y_W - 16, font("inter_blk", 20), RED, align="left" if xw < 120 else "right")
    kd = win(t, T_PRESSES - 0.2, T_RES + 0.2, 0.3, 0.3)
    if kd > 0 and xw < GX1 - 20:
        yy = Y_W + 34
        cv.drawLine(xw + 4, yy, GX1 - 4, yy, paint(YEL, a=kd, stroke=4))
        from ev.parts import arrow_head
        arrow_head(cv, np.array([[GX1, yy], [xw + 2, yy]]), YEL, size=16, a=kd)
        draw_text(cv, "PUSH", (xw + GX1) / 2, yy + 30, font("inter_blk", 20), YEL, a=kd, align="center", tracking=2)
    cv.restore()


def sec_hl(t):
    return {
        "bowl": win(t, T_BOWL - 0.6, T_FLOAT - 0.1, 0.2, 0.3),
        "waist": win(t, T_NARROW - 0.1, T_HOW, 0.2, 0.4) + win(t, T_SPEEDS - 0.1, T_DROPS + 0.4, 0.2, 0.3),
        "tube": win(t, T_TUBE - 0.1, T_NARROW, 0.2, 0.3) + win(t, T_SHOVES - 0.1, T_KEY + 0.3, 0.2, 0.3),
        "jet": win(t, T_TINY - 0.1, T_CHOKE_L, 0.2, 0.3),
        "choke": win(t, T_CHOKE - 0.1, T_FALLS + 0.3, 0.2, 0.3),
        "thr": win(t, T_OPEN - 0.1, T_RUSHES + 0.5, 0.2, 0.3),
    }


def draw_section(cv, t, a):
    if a <= 0:
        return
    a = a * (1 - 0.85 * current.ending_k(t))
    cv.saveLayerAlpha(None, int(255 * a))
    hl = sec_hl(t)
    k_body = appear(t, T_PARTS, 0.5)
    k_float = appear(t, T_FLOAT, 0.3)
    k_needle = appear(t, T_FLOAT + 0.1, 0.3)
    k_tube = ease(lin(t, T_TUBE - 0.1, T_NARROW + 0.2))
    k_vent = appear(t, T_KEY, 0.4) if t < T_KEY + 1 else 1.0
    # throat interior glow
    if k_body > 0:
        left, right = body_path()
        thr = np.vstack([throat_poly(-1), throat_poly(+1)[::-1]])
        cv.drawPath(poly_path(thr), paint(hx("#0b1626"), a=k_body))
        for poly in (left, right):
            cv.drawPath(poly_path(poly), paint(C_BODY, a=k_body))
            hatch(cv, poly, k_body)
            cv.drawPath(poly_path(poly), paint(C_BODY_L, a=k_body, stroke=2.5))
        if hl["waist"] > 0:
            for side in (-1, 1):
                seg = np.array([[CX + side * hw(y), y] for y in np.linspace(Y_C0 + 40, Y_D1 - 40, 40)])
                cv.drawPath(poly_path(seg, close=False), paint(YEL, a=0.9 * min(1, hl["waist"]), stroke=6))
                cv.drawPath(poly_path(seg, close=False), paint(YEL, a=0.4 * min(1, hl["waist"]), stroke=16, blur=8))
        draw_engine_below(cv, t, k_body)
    draw_air(cv, t, k_body)
    fy = draw_bowl(cv, t, k_body, k_float, k_needle, k_vent)
    if hl["bowl"] > 0:
        x0, y0, x1, y1 = BOWL
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x0 - 6, y0 - 6, x1 + 6, y1 + 6), 18, 18),
                     paint(YEL, a=0.8 * min(1, hl["bowl"]), stroke=4))
    # level-held marker
    kl = win(t, T_LEVEL - 0.1, T_TUBE + 0.4, 0.2, 0.3)
    if kl > 0:
        p = paint(YEL, a=kl, stroke=3)
        p.setPathEffect(skia.DashPathEffect.Make([12, 8], 0))
        cv.drawLine(BIN[0] - 30, Y_LVL0, BIN[2] + 40, Y_LVL0, p)
    draw_passage(cv, t, k_body, k_tube)
    if hl["tube"] > 0 and k_tube > 0:
        pth = poly_path(passage_pts(), close=False)
        cv.drawPath(pth, paint(YEL, a=0.35 * min(1, hl["tube"]), stroke=26, blur=10))
    if hl["jet"] > 0:
        cv.drawCircle(JET[0], JET[1], 22, paint(YEL, a=0.8 * min(1, hl["jet"]), stroke=4))
    # main jet body
    rect(cv, JET[0] - 10, JET[1] - 14, JET[0] + 10, JET[1] + 14, hx("#c9a04a"), a=k_body * k_tube, r=3)
    draw_mist(cv, t, k_body)
    # plates
    if k_body > 0:
        plate(cv, CX, Y_CHOKE, HW_HORN - 3, choke_phi(t), k_body, glow=min(1, hl["choke"]))
        plate(cv, CX, Y_THR, HW_LOW - 3, thr_phi(t), k_body, glow=min(1, hl["thr"]))
    draw_atmosphere(cv, t, fy)
    cv.restore()


def draw_atmosphere(cv, t, fy):
    """Key beat: atmospheric pressure presses down through the vent onto the fuel."""
    k = win(t, T_SITTING - 0.2, T_RES + 0.3, 0.35, 0.4) + win(t, T_JUST - 0.2, T_END + 0.6, 0.3, 0.3)
    k = min(1.0, k)
    if k <= 0:
        return
    # big arrows from the sky into the vent
    for i, dx in enumerate((-46, 0, 46)):
        u = (t * 1.1 + i * 0.3) % 1.0
        y0 = 452 + u * 110
        pts = np.array([[X_VENT + dx * (1 - u), y0 - 40], [X_VENT + dx * (1 - u) * 0.6, y0]])
        cv.drawLine(*pts[0], *pts[1], paint(AMBER, a=k * (1 - u * 0.5), stroke=8))
        from ev.parts import arrow_head
        arrow_head(cv, pts, AMBER, size=28, a=k * (1 - u * 0.5))
    # chevrons down the vent tube into the bowl's air space
    for i in range(4):
        u = (t * 1.3 + i / 4) % 1.0
        y = Y_VENT_TOP + 10 + u * (BIN[1] - Y_VENT_TOP)
        cv.drawPath(poly_path(np.array([[X_VENT - 8, y - 6], [X_VENT, y + 4], [X_VENT + 8, y - 6]]), close=False),
                    paint(hx("#ffe3a1"), a=k * 0.9, stroke=3))
    # press arrows on the fuel surface (either side of the float)
    ly = level_y(t)
    press = 0.5 + 0.5 * math.sin(t * 6)
    from ev.parts import arrow_head
    for x in (BIN[0] + 24, BIN[0] + 52, BIN[2] - 22):
        y1 = ly - 4
        cv.drawLine(x, y1 - 62 - 10 * press, x, y1 - 10, paint(AMBER, a=k, stroke=7))
        arrow_head(cv, np.array([[x, y1 - 60], [x, y1 - 4]]), AMBER, size=24, a=k)
    pill(cv, 690, 560, "ATMOSPHERE", font("inter_xb", 28), INK, border=AMBER, a=k, tracking=3, dot=AMBER)
    kv = win(t, T_VENTED - 0.1, T_FORCES + 0.3, 0.2, 0.3)
    if kv > 0:
        cv.drawLine(X_VENT, Y_VENT_TOP, X_VENT, BIN[1], paint(YEL, a=0.5 * kv, stroke=30, blur=10))


def draw_labels(cv, t, a):
    if a <= 0:
        return
    ly = level_y(t)
    brand.label(cv, t, "FLOAT BOWL", (BOWL[2] - 20, BOWL[3] - 30), (930, 1110), YEL, T_BOWL - 0.6, T_FLOAT + 0.2,
                align="right")
    brand.label(cv, t, "FLOAT", (800, ly - 10), (930, 1180), CYAN, T_FLOAT - 0.05, T_LEVEL, align="right")
    brand.label(cv, t, "NEEDLE VALVE", (X_NEEDLE, Y_SEAT - 10), (930, 640), CYAN, T_NEEDLE - 0.05, T_PUT + 0.4,
                align="right")
    brand.label(cv, t, "LEVEL HELD", (BIN[2] + 40, Y_LVL0), (930, 1180), YEL, T_LEVEL, T_TUBE + 0.3, align="right")
    brand.label(cv, t, "MAIN NOZZLE", (X_WELL, Y_W + 120), (930, 1250), YEL, T_TUBE - 0.05, T_WAIST_P, align="right")
    brand.label(cv, t, "VENTURI", (CX - HW_W, Y_W), (74, 800), RED, T_VENTURI - 0.3, T_HOW + 0.8)
    brand.label(cv, t, "THROTTLE", (CX - 70, Y_THR), (74, 1060), CYAN, T_THROTTLE - 0.1, T_SPEEDS)
    brand.label(cv, t, "MAIN JET", (JET[0], JET[1] + 10), (930, 1250), YEL, T_TINY - 0.05, T_CHOKE_L + 0.1,
                align="right")
    brand.label(cv, t, "CHOKE PLATE", (CX + 60, Y_CHOKE + 30), (930, 520), RED, T_CHOKE - 0.05, T_FALLS + 0.3,
                align="right")
    # "?" at the tube during the rehook
    kq = win(t, T_SHOVES - 0.1, T_KEY + 0.2, 0.2, 0.3)
    if kq > 0:
        draw_text(cv, "?", X_WELL + 44, Y_W + 70, font("inter_blk", 96), YEL, a=kq, align="center", glow=14)


def draw_jet_inset(cv, t):
    k = win(t, T_TINY - 0.1, T_CHOKE_L + 0.1, 0.3, 0.3)
    if k <= 0:
        return
    cx, cy, r = 800, 1290, 100
    cv.drawLine(JET[0] + 18, JET[1] + 12, cx - r * 0.7, cy - r * 0.7, paint(YEL, a=0.8 * k, stroke=3))
    cv.drawCircle(cx, cy, r + 6, paint(hx("#000000"), a=0.5 * k, blur=10))
    cv.drawCircle(cx, cy, r, paint(hx("#0b111c"), a=0.96 * k))
    cv.drawCircle(cx, cy, r, paint(YEL, a=k, stroke=3))
    # jet in section: brass plug with a drilled hole
    jp = skia.Paint(AntiAlias=True)
    jp.setShader(lin_grad((cx - 50, 0), (cx + 50, 0), [hx("#8a6a2a"), hx("#e5c06a"), hx("#8a6a2a")]))
    jp.setAlphaf(k)
    cv.drawRect(skia.Rect.MakeLTRB(cx - 52, cy - 42, cx - 7, cy + 42), jp)
    cv.drawRect(skia.Rect.MakeLTRB(cx + 7, cy - 42, cx + 52, cy + 42), jp)
    cv.drawRect(skia.Rect.MakeLTRB(cx - 7, cy - 42, cx + 7, cy + 42), paint(C_FUEL, a=0.9 * k))
    for i in range(4):
        u = (t * 1.6 + i / 4) % 1.0
        cv.drawCircle(cx, cy + 42 - u * 84, 3, paint(hx("#fff0c8"), a=k * (1 - u)))
    draw_text(cv, "HOLE SIZE = RATIO", cx, cy - r - 18, font("inter_xb", 22), YEL, a=k, align="center", tracking=2)


def draw_result_chips(cv, t):
    k = win(t, T_MORE1 - 0.15, T_TINY - 0.1, 0.25, 0.3)
    if k <= 0:
        return
    items = [("MORE AIR", appear(t, T_MORE1, 0.2)), ("LOWER PRESSURE", appear(t, T_LOWER, 0.2)),
             ("MORE FUEL", appear(t, T_MORE3, 0.2))]
    brand.chips(cv, k, 1345, items, center=True)


def draw_outro_chips(cv, t):
    k = win(t, T_SENSORS - 0.15, T_END + 0.2, 0.25, 0.3)
    if k <= 0:
        return
    f = font("inter_xb", 30)
    x = 160
    for s, t0 in (("SENSORS", T_SENSORS), ("COMPUTER", T_COMP_O)):
        kk = k * appear(t, t0, 0.2)
        if kk <= 0:
            continue
        x0, bw, bh = pill(cv, x, 1345, s, f, MUTED, border=RED, a=kk, tracking=2)
        cv.drawLine(x0 + 14, 1345, x0 + bw - 14, 1345, paint(RED, a=kk, stroke=4))
        x += bw + 18
    kj = k * appear(t, T_JUST, 0.25)
    if kj > 0:
        pill(cv, x, 1345, "JUST PRESSURE", f, INK, border=GREEN, a=kj, tracking=2, dot=GREEN)


# ================================================================== header + stamps + draw
def draw_header(cv, t):
    k = win(t, T_HOOK_OUT + 0.2, T_END, 0.3, 0.3)
    if k <= 0:
        return
    sec = [(0, "COLD MORNING · V8", CYAN), (T_WHAT, "UNDER THE AIR CLEANER", CYAN), (T_PROB, "THE RECIPE", AMBER),
           (T_PARTS, "THE FLOAT BOWL", CYAN), (T_TUBE, "THE MAIN CIRCUIT", CYAN), (T_OPEN, "THROTTLE OPEN", RED),
           (T_RE, "WHAT PUSHES IT?", YEL), (T_KEY, "AIR PRESSURE PUSHES", AMBER), (T_RES, "SELF-METERING", GREEN),
           (T_COLD, "COLD START · CHOKE", RED), (T_SENSORS, "NO ELECTRONICS", GREEN)]
    txt, c = sec[0][1], sec[0][2]
    for ts, s, cc in sec:
        if t >= ts - 0.1:
            txt, c = s, cc
    brand.status_pill(cv, k, txt, c)
    kr = k * appear(t, T_RUSHES, 0.4) * (1 - current.ending_k(t))
    if kr > 0:
        r = ratio(t)
        val = "--" if r is None else f"{r:4.1f}"
        brand.readout(cv, kr, val + " : 1", "AIR : FUEL BY WEIGHT", frac=airflow(t), bar_color=CYAN)
    if t < T_PROB:
        brand.note(cv, "ILLUSTRATION", 0.9 * k, dy=-90)
    elif t < T_PARTS:
        brand.note(cv, "STOICHIOMETRIC, ROUNDED", 0.9 * k * (1 - kr), dy=-90)
    else:
        brand.note(cv, "SIMPLIFIED · ONE BARREL", 0.9 * k, dy=20)
        brand.note(cv, "ANIMATION SLOWED", 0.9 * k, dy=46)


def draw_stamps(cv, t):
    brand.stamp(cv, t, "THE AIR PUSHES", T_KEY - 0.05, dur=T_BOWL_K - T_KEY + 0.5, center=(540, 1290),
                color=AMBER, bg=hx("#2a1d05"))
    brand.stamp(cv, t, "RICHER", T_RICHER - 0.1, dur=0.9, center=(540, 1290))


def draw(cv, t):
    draw_hook(cv, t, win(t, S_HOOK[0], S_HOOK[1], 0.0, 0.3))
    draw_mix(cv, t, win(t, S_MIX[0], S_MIX[1], 0.4, 0.4))
    ks = win(t, S_SEC[0], S_SEC[1], 0.5, 0.4)
    draw_section(cv, t, ks)
    draw_pressure(cv, t, ks * appear(t, T_PRESSURE_H - 0.2, 0.4) * (1 - current.ending_k(t)))
    if ks > 0:
        draw_labels(cv, t, ks)
    draw_jet_inset(cv, t)
    draw_result_chips(cv, t)
    draw_outro_chips(cv, t)
    draw_stamps(cv, t)
    draw_header(cv, t)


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


def _v8(rpm_fn, dur, seed=3):
    """Generic cross-plane V8: 8 pulses per 720 deg; per-bank uneven spacing gives the burble."""
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    tt = np.arange(n) / SR
    rpm = np.interp(tt, tt[::240], np.array([rpm_fn(x) for x in tt[::240]]))
    ph = np.cumsum(rpm / 120.0) / SR
    c = ph % 1.0
    pulse = np.zeros(n)
    order = [0, 1, 0, 0, 1, 1, 0, 1]       # bank of each firing in order (cross-plane: uneven per bank)
    for i, b in enumerate(order):
        d = (c - i / 8) % 1.0
        g = 1.0 if b == 0 else 0.75
        pulse += g * np.exp(-d / 0.018) * (d < 0.12)
    x = _lp(pulse, 700) - _lp(pulse, 30)
    x += 0.15 * _hp(_lp(rng.standard_normal(n), 1500), 150)
    return _norm(np.tanh(x * 2.2), 0.7)


def _intake(t0, dur, seed=9):
    """Intake rush: band-limited noise following the airflow model."""
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    tt = t0 + np.arange(n) / SR
    qs = np.interp(tt, tt[::480], np.array([airflow(x) for x in tt[::480]]))
    nz = rng.standard_normal(n)
    lo = _hp(_lp(nz, 900), 120)
    hi = _hp(_lp(nz, 4200), 1200)
    x = lo * (0.3 + 0.7 * qs) + hi * qs ** 2 * 0.8
    x *= np.clip(qs * 3, 0, 1)
    return _norm(x, 0.7)


def _make_sfx():
    import soundfile as sf
    os.makedirs(SFX_DIR, exist_ok=True)
    clips = {
        "v8_idle": _v8(lambda u: 720 + 25 * math.sin(u * 1.7), T_PROB + 0.6),
        "v8_run": _v8(lambda u: 750 + 2600 * throttle(u + T_OPEN - 0.2) ** 1.2 + 350 * choke(u + T_OPEN - 0.2),
                      T_END - T_OPEN + 1.2, seed=5),
        "intake": _intake(T_OPEN - 0.2, T_END - T_OPEN + 1.2),
    }
    for name, x in clips.items():
        sf.write(os.path.join(SFX_DIR, f"{name}.wav"), x, SR)


BEAT_ANCHOR = T_KEY
MUSIC_START = T_WHAT


def sound():
    _make_sfx()
    sfx = [(0.0, "v8_idle", 0.3), (T_SUCKS2 - 0.15, "impact", 0.3), (T_WHATS - 0.1, "impact", 0.3),
           (T_CARB_W - 0.05, "clunk", 0.35), (T_ACTUALLY, "whoosh_big", 0.35), (T_GASOLINE, "tick", 0.3),
           (T_WEIGHT, "tick", 0.3), (T_FLAT - 0.2, "whoosh_up", 0.25), (T_PARTS - 0.2, "whoosh_down", 0.25),
           (T_BOWL, "hiss", 0.2), (T_NEEDLE + 0.2, "tick", 0.45), (T_PUT, "clunk", 0.25),
           (T_VENTURI - 0.1, "impact", 0.25), (T_OPEN - 0.2, "v8_run", 0.32), (T_OPEN - 0.2, "intake", 0.35),
           (T_OPEN, "clunk", 0.3), (T_DROPS - 0.1, "impact", 0.25), (T_SHOVES - 0.1, "impact", 0.25),
           (T_KEY - 0.1, "impact_long", 0.4), (T_VENTED, "whoosh_down", 0.3), (T_MIST - 0.1, "hiss", 0.3),
           (T_LOWER, "whoosh_up", 0.25), (T_TINY, "tick", 0.35), (T_CLOSES, "clunk", 0.4),
           (T_RICHER - 0.1, "impact", 0.3), (T_SENSORS, "clunk", 0.3), (T_JUST - 0.1, "impact", 0.3)]
    return {"build": (T_RE, T_KEY), "drop": (T_KEY, T_CHOKE_L - 0.05), "sfx": sfx, "music_gain": 0.55}
