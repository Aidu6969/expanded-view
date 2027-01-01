"""How an intercooler actually works: visuals + sound plan. Every cue is tied to a narration word via F(line, word).

Scenes
  HOOK    (hook)          HEAD-ON view of a generic hatchback driving at the camera on a blazing midday highway (heat
                          shimmer over the road, sun glare, lane dashes streaming past). The lower grille is an x-ray
                          window onto the core; IN 15 PSI / OUT 13 PSI tags on the end tanks, a -2 PSI chip, then the
                          MORE POWER? stamp. The camera dives into the grille.
  TURBO   (what, problem) Compressor housing top-left, spinning wheel, the boost pipe down the right edge straight to
                          the engine. PSI readout struck through on "not about pressure". Squeeze inset: a glass
                          cylinder, a piston halves... (volume ratio from the 15 psi example), molecules heat red,
                          charge temperature readout climbs to 110 C. "thin air" tag.
  CORE    (parts..rehook) The pipe detours into a 3/4 orthographic air-to-air core: end tanks, 7 flat tubes, zig-zag
                          fins. Charge particles run right -> left through the tubes; their colour is the temperature
                          from the exchanger model below. Outside air streaks along the depth axis through the fin
                          gaps and leaves warm (hottest where the tubes are hottest). Live IN / OUT tags.
  KEY     (key)           PRESSURE (crossed) vs OXYGEN (checked). Two equal glass cylinders: no intercooler (110 C,
                          15 psi) vs intercooled (45 C, 13 psi), filled with molecule dots whose counts come from the
                          ideal gas law (density ~ p/T): +12 %. Dots jiggle faster when hot (speed ~ sqrt(T)).
  RESULT  (result)        Fuel droplets in proportion to the air, power bars, knock-risk bars, RUN HARDER.
  OUTRO                   Recap chips -2 PSI / -65 C / +12 % AIR, then the end card.
Model: exchanger effectiveness eps ramps from 0.15 (no outside airflow yet) to 0.81 when outside air flows; charge
temperature along the tube T(u) = Ta + (Tin - Ta) exp(-a u) with exp(-a) = 1 - eps, so T_out = Tin - eps (Tin - Ta)
= 45 C for Tin 110 C, Ta 30 C. Numbers are examples (labelled on screen). Sounds synthesized here (ElevenLabs paused).
"""
import math
import os

import numpy as np
import skia

from ev import brand, current, look
from ev.current import tl
from ev.gfx import *
from ev.parts import arrow_head, flow, path_len, pipe, point_at

F, L = tl.find, tl.line
T_TOTAL = tl.total
T_END, T_TOPIC = current.t_end, current.t_topic
T_HOOK_OUT = current.hook_out
TAU = 2 * math.pi

# ================================================================== cue times
T_COSTS = F("hook", "costs")
T_FIFTEEN = F("hook", "Fifteen")
T_THIRTEEN = F("hook", "thirteen")
T_OUT1 = F("hook", "out.")
T_POWER = F("hook", "power?")
T_WHAT = L("what")["start"]
T_NOT = F("what", "not")
T_PRESSURE1 = F("what", "pressure")
T_PROB = L("problem")["start"]
T_SQUEEZE = F("problem", "Squeezing")
T_HEATS = F("problem", "heats")
T_TURBO = F("problem", "turbo,")
T_HUNDRED = F("problem", "hundred")
T_THIN = F("problem", "thin")
T_PARTS = L("parts")["start"]
T_DETOUR = F("parts", "detour,")
T_CORE = F("parts", "core")
T_TUBES = F("parts", "tubes")
T_FINS = F("parts", "fins,")
T_BUMPER = F("parts", "bumper.")
T_HOW = L("how")["start"]
T_OUTSIDE = F("how", "Outside")
T_HEAT = F("how", "heat")
T_RADIATOR = F("how", "radiator,")
T_BOOSTIN = F("how", "boost")
T_COOLANT = F("how", "coolant.")
T_RE = L("rehook")["start"]
T_COLDER = F("rehook", "colder,")
T_LOWER = F("rehook", "lower")
T_WHERE = F("rehook", "Where's")
T_KEY = L("key")["start"]
T_BURNP = F("key", "pressure.")
T_OXY = F("key", "oxygen.")
T_COLD = F("key", "Cold")
T_DENSER = F("key", "denser,")
T_MOLEC = F("key", "molecules")
T_CLOSER = F("key", "closer")
T_EVERY = F("key", "every")
T_FILLS = F("key", "fills")
T_MORE = F("key", "more")
T_LESS = F("key", "less")
T_RES = L("result")["start"]
T_FUEL = F("result", "fuel")
T_BURN = F("result", "burn,")
T_COOLER = F("result", "cooler")
T_KNOCK = F("result", "knock,")
T_TUNED = F("result", "tuned")
T_HARDER = F("result", "harder.")
T_OUTRO = L("outro")["start"]
T_ADD = F("outro", "add")
T_HEAT2 = F("outro", "heat")

S_HOOK = (0.0, T_WHAT + 0.9)


def appear(t, t0, d=0.35):
    return eout(lin(t, t0 - 0.12, t0 + d))


# ================================================================== model (see docstring)
P_IN, P_OUT = 15.0, 13.0            # psi gauge (Haltech's example)
T_IN, T_AMB = 110.0, 30.0           # C
EPS = 0.81                          # effectiveness -> T_out = 45 C
PATM = 14.7


def eps_t(t):
    """Effectiveness: small with no outside airflow, full once the outside air is flowing."""
    return 0.15 + (EPS - 0.15) * ease(lin(t, T_OUTSIDE + 0.2, T_HEAT + 0.9))


def charge_temp(u, t):
    """Charge temperature at fraction u (0 = inlet, 1 = outlet) of the tube."""
    e = min(eps_t(t), 0.97)
    a = -math.log(1 - e)
    return T_AMB + (T_IN - T_AMB) * math.exp(-a * u)


def t_out(t):
    return charge_temp(1.0, t)


def density(p_g, tc):
    return (p_g + PATM) / (tc + 273.15)


T_OUT_FULL = T_IN - EPS * (T_IN - T_AMB)
GAIN = density(P_OUT, T_OUT_FULL) / density(P_IN, T_IN)        # 1.12
N_HOT = 88
N_COOL = int(round(N_HOT * GAIN))


def check_physics():
    assert abs(T_OUT_FULL - 44.2) < 1.5, T_OUT_FULL
    assert 1.10 < GAIN < 1.14, GAIN
    assert N_COOL > N_HOT
    assert abs(charge_temp(1.0, T_TOTAL) - T_OUT_FULL) < 0.5


check_physics()


def temp_col(tc):
    u = clamp((tc - 35) / 70)
    return mix(CYAN, AMBER, clamp(u * 2)) if u < 0.5 else mix(AMBER, RED, clamp(u * 2 - 1))


# ================================================================== HOOK: head-on car on a hot highway
HZ = 830
VP = (540, HZ)


def car_bob(t):
    return 3.0 * math.sin(t * 7.3) + 1.5 * math.sin(t * 13.1)


def draw_world(cv, t):
    # hot midday sky
    sp = skia.Paint()
    sp.setShader(lin_grad((0, 0), (0, HZ), [hx("#0f2a4a"), hx("#3d6f96"), hx("#d9c9a0")], [0, 0.55, 1]))
    cv.drawRect(skia.Rect.MakeLTRB(0, 0, W, HZ + 2), sp)
    look.bloom(cv, 900, 600, 150, hx("#fff3d2"), a=0.55)
    cv.drawCircle(900, 600, 48, paint(hx("#fffbe9")))
    # far dunes / scrub
    xs = np.linspace(-20, W + 20, 60)
    y = HZ - 20 - 16 * np.sin(xs * 0.011 + 0.4) - 9 * np.sin(xs * 0.029 + 1.1)
    cv.drawPath(poly_path(np.vstack([np.stack([xs, y], 1), [[W + 20, HZ + 2], [-20, HZ + 2]]])),
                paint(hx("#a08a62")))
    # ground
    gp = skia.Paint()
    gp.setShader(lin_grad((0, HZ), (0, H), [hx("#b59c6a"), hx("#6e5a3a")]))
    cv.drawRect(skia.Rect.MakeLTRB(0, HZ, W, H), gp)
    # road (perspective)
    rp = skia.Paint()
    rp.setShader(lin_grad((0, HZ), (0, H), [hx("#8b8c8e"), hx("#3a3d43")]))
    cv.drawPath(poly_path([(VP[0] - 18, HZ), (VP[0] + 18, HZ), (1900, H), (-820, H)]), rp)
    # mirage shimmer band just above the road near the horizon
    for i in range(5):
        yy = HZ + 6 + i * 7
        wob = 6 * math.sin(t * 5 + i * 1.7)
        cv.drawLine(VP[0] - 150 - 30 * i + wob, yy, VP[0] + 150 + 30 * i - wob, yy,
                    paint(hx("#d8e6f5"), a=0.22 - 0.03 * i, stroke=4))
    # lane lines streaming toward the camera
    d = t * 2.4

    def proj(z, xo):
        s = 1.0 / z
        return VP[0] + xo * s * 330, HZ + 520 * s
    for xo in (-1.55, 1.55):
        for k in range(14):
            z = ((k - d) % 14) * 0.6 + 0.5
            z2 = z + 0.28
            p1, p2 = proj(z, xo), proj(z2, xo)
            if p1[1] > H + 50:
                continue
            w1, w2 = 24 / z, 24 / z2
            cv.drawPath(poly_path([(p1[0] - w1, p1[1]), (p1[0] + w1, p1[1]), (p2[0] + w2, p2[1]),
                                   (p2[0] - w2, p2[1])]), paint(hx("#f4f1e6"), a=0.85))
    for xo in (-3.3, 3.3):
        a0, b0 = proj(0.5, xo), proj(60, xo)
        cv.drawLine(a0[0], a0[1], b0[0], b0[1], paint(hx("#efe8d3"), a=0.8, stroke=5))
    # heat shimmer over the asphalt (wavy translucent streaks)
    for i in range(9):
        yy = 900 + i * 55
        ph = t * 4 + i * 0.9
        pts = [(x, yy + 4 * math.sin(x * 0.02 + ph)) for x in range(-20, W + 40, 40)]
        cv.drawPath(poly_path(pts, close=False), paint(hx("#ffffff"), a=0.05, stroke=3))


def draw_car(cv, t, xray):
    dy = car_bob(t)
    cv.save()
    cv.translate(0, dy)
    # shadow
    cv.drawOval(skia.Rect.MakeLTRB(120, 1300, 960, 1372), paint(hx("#000000"), a=0.5, blur=14))
    # tyres
    for x0 in (170, 830):
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x0, 1170, x0 + 82, 1335), 16, 16), paint(hx("#101216")))
    body = hx("#c8342c")
    # roof + windshield
    cv.drawPath(poly_path([(335, 735), (745, 735), (795, 785), (285, 785)]), paint(shade(body, 0.85)))
    wp = skia.Paint(AntiAlias=True)
    wp.setShader(lin_grad((0, 785), (0, 955), [hx("#5b7fa6"), hx("#1b2636"), hx("#2d3f57")], [0, 0.6, 1]))
    cv.drawPath(poly_path([(290, 785), (790, 785), (862, 955), (218, 955)]), wp)
    cv.drawPath(poly_path([(330, 800), (420, 800), (300, 945), (240, 945)]), paint(hx("#ffffff"), a=0.12))
    # mirrors
    for sx in (-1, 1):
        cx = 540 + sx * 355
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(cx - 34, 880, cx + 34, 925), 12, 12),
                     paint(shade(body, 0.8)))
    # hood
    hp = skia.Paint(AntiAlias=True)
    hp.setShader(lin_grad((0, 955), (0, 1068), [shade(body, 1.2), shade(body, 0.95)]))
    cv.drawPath(poly_path([(212, 955), (868, 955), (935, 1068), (145, 1068)]), hp)
    cv.drawLine(380, 960, 330, 1062, paint(hx("#ffffff"), a=0.12, stroke=3))
    cv.drawLine(700, 960, 750, 1062, paint(hx("#ffffff"), a=0.12, stroke=3))
    # bumper / front
    bpnt = skia.Paint(AntiAlias=True)
    bpnt.setShader(lin_grad((0, 1060), (0, 1295), [shade(body, 1.0), shade(body, 0.62)]))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(145, 1060, 935, 1295), 46, 46), bpnt)
    # headlights (glare)
    for sx in (-1, 1):
        pts = [(540 + sx * 385, 1078), (540 + sx * 215, 1090), (540 + sx * 225, 1124), (540 + sx * 375, 1118)]
        cv.drawPath(poly_path(pts), paint(hx("#e9f3ff")))
        look.bloom(cv, 540 + sx * 300, 1102, 60, hx("#fff8e0"), a=0.35)
    # upper grille slot
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(385, 1082, 695, 1118), 14, 14), paint(hx("#14171d")))
    # lower grille opening (the x-ray window)
    gr = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(290, 1148, 790, 1262), 30, 30)
    cv.drawRRect(gr, paint(hx("#14171d")))
    # plain mesh
    cv.save()
    cv.clipRRect(gr, doAntiAlias=True)
    for x in range(290, 800, 22):
        cv.drawLine(x, 1148, x + 40, 1262, paint(hx("#2a2f38"), stroke=3))
        cv.drawLine(x + 40, 1148, x, 1262, paint(hx("#2a2f38"), stroke=3))
    cv.restore()
    if xray > 0:
        draw_xray_core(cv, t, xray, gr)
    # number-plate blank
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(470, 1268, 610, 1292), 6, 6), paint(hx("#e8e8e2")))
    cv.restore()


def draw_xray_core(cv, t, k, gr):
    """The core seen through the bumper: tubes + fins in the opening, tanks ghosted beyond it."""
    cv.saveLayerAlpha(None, int(255 * clamp(k)))
    # ghost tanks through the bumper
    for x0, x1 in ((205, 290), (790, 875)):
        r = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x0, 1142, x1, 1268), 14, 14)
        p = paint(CYAN, a=0.75, stroke=3)
        p.setPathEffect(skia.DashPathEffect.Make([10, 7], 0))
        cv.drawRRect(r, p)
        cv.drawRRect(r, paint(CYAN, a=0.08))
    cv.save()
    cv.clipRRect(gr, doAntiAlias=True)
    cv.drawRRect(gr, paint(hx("#0b1422")))
    for i in range(6):
        y = 1158 + i * 19
        cv.drawLine(290, y, 790, y, paint(hx("#8e9bb0"), stroke=7))
        # hot charge in the tubes, cooling toward the left
        for x in range(300, 790, 26):
            u = (790 - x) / 500
            off = (t * 180 + i * 11) % 26
            cv.drawCircle(x + 26 - off, y, 3.2, paint(temp_col(110 - 60 * u), a=0.9))
    for x in range(290, 800, 8):
        cv.drawLine(x, 1148, x + 4, 1262, paint(hx("#4b5566"), a=0.55, stroke=1.6))
    cv.restore()
    cv.drawRRect(gr, paint(CYAN, a=0.85, stroke=3))
    cv.drawRRect(gr, paint(CYAN, a=0.35, stroke=9, blur=6))
    cv.restore()


def draw_hook(cv, t):
    if t > S_HOOK[1]:
        return
    k_out = ease(lin(t, T_WHAT - 0.1, T_WHAT + 0.6))
    a = 1 - clamp(lin(t, T_WHAT + 0.15, T_WHAT + 0.75))
    if a <= 0:
        return
    zoom = 1 + 4.0 * k_out
    fx, fy = 540, 1205
    cv.save()
    cv.translate(fx, fy)
    cv.scale(zoom, zoom)
    cv.translate(-fx, -fy)
    cv.saveLayerAlpha(None, int(255 * a))
    draw_world(cv, t)
    xray = appear(t, 0.35, 0.5)
    draw_car(cv, t, xray)
    cv.restore()
    cv.restore()
    ka = a * (1 - k_out)
    if ka <= 0:
        return
    dy = car_bob(t)
    # pressure tags under the car
    ki = appear(t, T_FIFTEEN, 0.3) * ka
    if ki > 0:
        leader(cv, 835, 1205 + dy, 835, 1362, AMBER, a=ki, prog=eout(lin(t, T_FIFTEEN, T_FIFTEEN + 0.3)))
        pill(cv, 930, 1382, "IN: 15 PSI", font("inter_xb", 32), INK, border=AMBER, a=ki, align="right", dot=AMBER,
             tracking=2)
    ko = appear(t, T_THIRTEEN, 0.3) * ka
    if ko > 0:
        leader(cv, 245, 1205 + dy, 245, 1362, CYAN, a=ko, prog=eout(lin(t, T_THIRTEEN, T_THIRTEEN + 0.3)))
        pill(cv, 150, 1382, "OUT: 13 PSI", font("inter_xb", 32), INK, border=CYAN, a=ko, dot=CYAN, tracking=2)
    kd = appear(t, T_OUT1, 0.3) * ka
    if kd > 0:
        pill(cv, 540, 1010 + dy - 40 * (1 - kd), "-2 PSI LOST", font("inter_blk", 34), INK, bg=hx("#2a0707"), border=RED, a=kd,
             align="center", tracking=2)
    brand.stamp(cv, t, "SO WHY MORE POWER?", T_POWER - 0.35, dur=1.4, center=(540, 620), color=YEL,
                bg=hx("#2a2405"))


# ================================================================== TURBO + CORE geometry
CX, CY, CR = 235, 600, 112          # compressor housing (front view of the volute)
WR = 80
PJ = Proj(540, 1000, 1.0, yaw=78, pitch=22)
XH, YH, ZD = 332.0, 180.0, 70.0     # core half-width, half-height, depth
TANK_W = 62.0
N_TUBES = 7
TUBE_Y = [-YH + (i + 0.5) * 2 * YH / N_TUBES for i in range(N_TUBES)]
TUBE_HH = 10.0
GAP_Y = [-YH + i * 2 * YH / N_TUBES for i in range(N_TUBES + 1)]


def P(X, Y, z=0.0):
    return PJ(X, Y, z)


R_TANK_TOP = P(XH + TANK_W / 2, -YH - 18, ZD / 2)
L_TANK_BOT = P(-XH - TANK_W / 2, YH + 18, ZD / 2)
HOT_PIPE = np.array([[CX + 78, CY - 70], [CX + 150, CY - 118], [880, CY - 118], [R_TANK_TOP[0], 640],
                     [R_TANK_TOP[0], R_TANK_TOP[1] + 6]], float)
HOT_PIPE_PRE = np.array([[CX + 78, CY - 70], [CX + 150, CY - 118], [880, CY - 118], [R_TANK_TOP[0], 640],
                         [R_TANK_TOP[0], 1360]], float)
COLD_PIPE = np.array([[L_TANK_BOT[0], L_TANK_BOT[1] - 6], [L_TANK_BOT[0], 1250], [L_TANK_BOT[0] + 10, 1360]], float)
AIR_IN = np.array([[CX - 20, CY + 220], [CX - 5, CY + 120], [CX, CY]], float)


def _smooth_path(p, n=90):
    from ev.parts import spline
    return spline(p, n)


HOT_PIPE_S = _smooth_path(HOT_PIPE)
HOT_PIPE_PRE_S = _smooth_path(HOT_PIPE_PRE)
COLD_PIPE_S = _smooth_path(COLD_PIPE, 40)


def housing(cv, cx, cy, r, a, hot=0.0):
    cv.drawCircle(cx, cy, r + 14, paint(mix(hx("#232a36"), hx("#5a1a0a"), hot), a=a))
    cv.drawCircle(cx, cy, r, paint(hx("#0c1320"), a=a))
    cv.drawCircle(cx, cy, r + 14, paint(mix(hx("#5a6474"), hx("#ff6a2a"), hot), a=a, stroke=4))
    cv.drawCircle(cx, cy, r, paint(hx("#3a4456"), a=a, stroke=2))
    for i in range(12):
        an = i * TAU / 12
        x0, y0 = cx + (r + 2) * math.cos(an), cy + (r + 2) * math.sin(an)
        x1, y1 = cx + (r + 12) * math.cos(an + 0.12), cy + (r + 12) * math.sin(an + 0.12)
        cv.drawLine(x0, y0, x1, y1, paint(hx("#5a6474"), a=0.5 * a, stroke=2))


def blade_wheel(cv, cx, cy, r, th, nb, a, c=hx("#c3cbd7"), sweep=0.55, blur=0.0):
    cv.drawCircle(cx, cy, r, paint(hx("#141a24"), a=a))
    for i in range(nb):
        a0 = th + i * TAU / nb
        pts = []
        for k in range(9):
            u = k / 8
            rr = r * (0.28 + 0.72 * u)
            an = a0 + sweep * u ** 1.4
            pts.append((cx + rr * math.cos(an), cy + rr * math.sin(an)))
        cv.drawPath(poly_path(pts, close=False), paint(c, a=a, stroke=9))
        cv.drawPath(poly_path(pts, close=False), paint(hx("#ffffff"), a=0.25 * a, stroke=2.5))
    if blur > 0:
        cv.drawCircle(cx, cy, r * 0.75, paint(c, a=0.12 * blur * a, stroke=r * 0.45))
    cv.drawCircle(cx, cy, r * 0.3, paint(shade(c, 0.8), a=a))
    cv.drawCircle(cx, cy, r * 0.12, paint(hx("#2a3140"), a=a))


def quad(cv, pts, c, a=1.0, stroke=None):
    cv.drawPath(poly_path(np.asarray(pts)), paint(c, a=a, stroke=stroke))


def box3(cv, x0, x1, y0, y1, z0, z1, base, a=1.0, rim=None):
    """Axis-aligned box; visible faces for this view: top (y0), right (x1), front (z0)."""
    top = [P(x0, y0, z0), P(x1, y0, z0), P(x1, y0, z1), P(x0, y0, z1)]
    right = [P(x1, y0, z0), P(x1, y1, z0), P(x1, y1, z1), P(x1, y0, z1)]
    front = [P(x0, y0, z0), P(x1, y0, z0), P(x1, y1, z0), P(x0, y1, z0)]
    quad(cv, top, shade(base, 1.2), a)
    quad(cv, right, shade(base, 0.6), a)
    fp = skia.Paint(AntiAlias=True)
    fr = np.asarray(front)
    fp.setShader(lin_grad(tuple(fr[0]), tuple(fr[2]), [shade(base, 1.05), shade(base, 0.72)]))
    fp.setAlphaf(clamp(a))
    cv.drawPath(poly_path(fr), fp)
    for f in (top, right, front):
        quad(cv, f, shade(base, 0.35), a, stroke=1.8)
    if rim is not None:
        quad(cv, front, rim, a, stroke=2.5)


def ambient_particles(cv, t, k, front_side):
    """Outside air moving along +z (into the screen) through the fin gaps; warms as it crosses the core."""
    if k <= 0:
        return
    sp = 240.0
    for gi in range(N_TUBES + 1):
        if gi in (0, N_TUBES):
            continue
        Y = GAP_Y[gi]
        for j in range(12):
            X = -XH + (j + 0.5) * 2 * XH / 12
            ph = (j * 0.37 + gi * 0.61) % 1.0
            z = -260 + ((t * sp / 520 + ph) % 1.0) * 520
            if front_side and z > 0:
                continue
            if not front_side and z < ZD:
                continue
            if 0 <= z <= ZD:
                continue
            u_core = (XH - X) / (2 * XH)
            tc = charge_temp(u_core, t)
            warm = T_AMB + 0.55 * (tc - T_AMB)
            c = hx("#d6f3ff") if z < 0 else temp_col(warm)
            fade = clamp((z + 260) / 80) * clamp((260 - z) / 80)
            p0 = P(X, Y, z)
            p1 = P(X, Y, z - 38)
            aa = k * fade * (0.75 if z < 0 else 0.95)
            cv.drawLine(p1[0], p1[1], p0[0], p0[1], paint(c, a=0.4 * aa, stroke=12, blur=4))
            cv.drawLine(p1[0], p1[1], p0[0], p0[1], paint(c, a=aa, stroke=5))
            cv.drawCircle(p0[0], p0[1], 5, paint(c, a=aa))


def draw_core(cv, t, a, k_tubes, k_fins, k_amb):
    if a <= 0:
        return
    cv.saveLayerAlpha(None, int(255 * clamp(a)))
    ambient_particles(cv, t, k_amb, front_side=False)
    # left tank (far side)
    box3(cv, -XH - TANK_W, -XH, -YH - 18, YH + 18, -4, ZD + 4, hx("#6b7688"))
    # core body
    top = [P(-XH, -YH, 0), P(XH, -YH, 0), P(XH, -YH, ZD), P(-XH, -YH, ZD)]
    quad(cv, top, hx("#4a5566"))
    front = np.array([P(-XH, -YH, 0), P(XH, -YH, 0), P(XH, YH, 0), P(-XH, YH, 0)])
    quad(cv, front, hx("#0c1320"))
    # fins (zig-zag) in each gap between tubes
    if k_fins > 0:
        fp = paint(hx("#9aa6b8"), a=0.75 * k_fins, stroke=1.6)
        for gi in range(N_TUBES + 1):
            y_top = TUBE_Y[gi - 1] + TUBE_HH if gi > 0 else -YH
            y_bot = TUBE_Y[gi] - TUBE_HH if gi < N_TUBES else YH
            xs = np.arange(-XH, XH + 0.1, 9.0)
            ys = np.where(np.arange(len(xs)) % 2 == 0, y_top, y_bot)
            cv.drawPath(poly_path(P(xs, ys, 0), close=False), fp)
    # tubes with the charge flowing right -> left, coloured by temperature
    if k_tubes > 0:
        for i, Y in enumerate(TUBE_Y):
            band = [P(-XH, Y - TUBE_HH, 0), P(XH, Y - TUBE_HH, 0), P(XH, Y + TUBE_HH, 0), P(-XH, Y + TUBE_HH, 0)]
            quad(cv, band, hx("#1a2331"), k_tubes)
            quad(cv, band, hx("#8e9bb0"), k_tubes, stroke=2)
            n = 16
            for j in range(n):
                u = ((j + 0.5) / n + t * 0.22 + i * 0.13) % 1.0
                X = XH - 2 * XH * u
                c = temp_col(charge_temp(u, t))
                p = P(X, Y, 0)
                cv.drawCircle(p[0], p[1], 9, paint(c, a=0.3 * k_tubes, blur=4))
                cv.drawCircle(p[0], p[1], 5, paint(c, a=0.95 * k_tubes))
    quad(cv, front, hx("#8e9bb0"), 1, stroke=2.5)
    # right tank (near side)
    box3(cv, XH, XH + TANK_W, -YH - 18, YH + 18, -4, ZD + 4, hx("#6b7688"))
    ambient_particles(cv, t, k_amb, front_side=True)
    cv.restore()


# ================================================================== squeeze inset (problem)
SQ = (190, 880, 700, 190)     # x, y, w, h of the glass cylinder
_rng = np.random.default_rng(12)
SQ_DOTS = _rng.uniform(0, 1, size=(46, 2))
V_RATIO = ((P_IN + PATM) / PATM) ** (1 / 1.4)      # adiabatic volume ratio for 15 psi gauge (~1.65)


def squeeze_k(t):
    return ease(lin(t, T_SQUEEZE - 0.1, T_HEATS + 0.5))


def draw_squeeze(cv, t):
    k = win(t, T_SQUEEZE - 0.25, T_PARTS + 0.1, 0.3, 0.35) * (1 - current.ending_k(t))
    if k <= 0:
        return
    x, y, w, h = SQ
    s = squeeze_k(t)
    px = x + w * (1 - 1 / V_RATIO) * s            # piston face
    temp = 20 + (110 - 20) * ease(lin(t, T_SQUEEZE, T_HUNDRED + 0.3))
    cv.saveLayerAlpha(None, int(255 * k))
    r = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), 24, 24)
    cv.drawRRect(r, paint(hx("#0a1220"), a=0.9))
    cv.drawRRect(r, paint(hx("#5d7499"), stroke=4))
    # molecules in the remaining volume, jiggling faster when hot
    spd = math.sqrt((temp + 273) / 293)
    c = temp_col(temp)
    for i, (u, v) in enumerate(SQ_DOTS):
        jx = 6 * spd * math.sin(t * 9 * spd + i * 1.7)
        jy = 6 * spd * math.cos(t * 7.3 * spd + i * 2.3)
        dx = px + 22 + u * (x + w - 22 - px - 22) + jx
        dy = y + 22 + v * (h - 44) + jy
        cv.drawCircle(dx, dy, 11, paint(c, a=0.3, blur=5))
        cv.drawCircle(dx, dy, 7, paint(c))
    # piston + rod
    cv.drawRect(skia.Rect.MakeLTRB(px - 30, y + 8, px, y + h - 8), paint(hx("#b3bccb")))
    cv.drawRect(skia.Rect.MakeLTRB(px - 30, y + 8, px, y + h - 8), paint(hx("#5a6474"), stroke=2))
    cv.drawRect(skia.Rect.MakeLTRB(x - 120, y + h / 2 - 12, px - 30, y + h / 2 + 12), paint(hx("#8f9aab")))
    arrow_head(cv, [(px - 120, y - 30), (px - 20, y - 30)], INK, size=22, a=win(t, T_SQUEEZE, T_HEATS + 0.6, .2, .3))
    cv.drawLine(px - 160, y - 30, px - 40, y - 30, paint(INK, a=win(t, T_SQUEEZE, T_HEATS + 0.6, .2, .3), stroke=5))
    # temperature readout on the glass
    draw_text(cv, f"{temp:.0f} °C", x + w - 24, y + h + 70, font("inter_blk", 60), c, align="right")
    draw_text(cv, "AIR TEMPERATURE", x + w - 24, y + h + 104, font("inter_sb", 22), MUTED, align="right", tracking=3)
    kt = appear(t, T_THIN, 0.3)
    if kt > 0:
        pill(cv, x, y + h + 60, "HOT AIR = THIN AIR", font("inter_xb", 28), INK, border=RED, a=kt, dot=RED,
             tracking=2)
    cv.restore()


# ================================================================== the system scene (what .. rehook)
def theta(t):
    return t * 9.0


def draw_system(cv, t):
    k_in = ease(lin(t, T_WHAT + 0.15, T_WHAT + 0.75))
    k_out = 1 - ease(lin(t, T_KEY - 0.2, T_KEY + 0.5))
    a = k_in * k_out * (1 - current.ending_k(t))
    if a <= 0:
        return
    k_core = appear(t, T_DETOUR - 0.1, 0.5)
    k_tubes = appear(t, T_TUBES - 0.15, 0.4)
    k_fins = appear(t, T_FINS - 0.15, 0.4)
    k_amb = appear(t, T_OUTSIDE, 0.5)
    hot_air = ease(lin(t, T_SQUEEZE, T_HUNDRED + 0.3))           # air leaving the compressor heats up
    cv.saveLayerAlpha(None, int(255 * clamp(a)))
    # intake air into the compressor eye
    flow(cv, AIR_IN, t, 180, 34, CYAN, r=5, seed=3)
    # pipes
    if k_core < 1:
        pipe(cv, HOT_PIPE_PRE_S, 46, hx("#5a6474"), a=1 - k_core, glass=True)
        flow(cv, HOT_PIPE_PRE_S, t, 260, 40, CYAN, r=6, a=1 - k_core,
             color_at=lambda u: temp_col(35 + (110 - 35) * hot_air * clamp(u * 4)), seed=1)
        draw_text(cv, "TO ENGINE", R_TANK_TOP[0] - 40, 1380, font("inter_sb", 22), MUTED, a=1 - k_core,
                  align="right", tracking=2)
    if k_core > 0:
        pipe(cv, HOT_PIPE_S, 46, hx("#5a6474"), a=k_core, glass=True)
        flow(cv, HOT_PIPE_S, t, 260, 40, RED, r=6, a=k_core,
             color_at=lambda u: temp_col(35 + (110 - 35) * hot_air * clamp(u * 4)), seed=1)
        pipe(cv, COLD_PIPE_S, 46, hx("#5a6474"), a=k_core, glass=True)
        flow(cv, COLD_PIPE_S, t, 200, 40, CYAN, r=6, a=k_core * k_tubes,
             color_at=lambda u: temp_col(t_out(t)), seed=2)
        draw_text(cv, "TO ENGINE", L_TANK_BOT[0] + 40, 1372, font("inter_sb", 22), MUTED, a=k_core, tracking=2)
        # ghost bumper outline in front of the core ("often right behind the bumper")
        kb = win(t, T_BUMPER - 0.2, T_OUTSIDE + 0.4, 0.3, 0.4)
        draw_core(cv, t, k_core, k_tubes, k_fins, k_amb)
        if kb > 0:
            r = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(120, 640, 960, 1210), 60, 60)
            bp = paint(shade(hx("#c8342c"), 1.1), a=0.9 * kb, stroke=4)
            bp.setPathEffect(skia.DashPathEffect.Make([16, 10], 0))
            cv.drawRRect(r, bp)
            draw_text(cv, "BUMPER", 140, 690, font("inter_xb", 24), hx("#ff8f86"), a=kb, tracking=4)
    # compressor housing + wheel
    housing(cv, CX, CY, CR, 1)
    blade_wheel(cv, CX, CY, WR, theta(t), 7, 1, blur=0.6)
    cv.restore()


def tag(cv, x, y, lines, c, a, align="left"):
    if a <= 0:
        return
    f1, f2 = font("inter_blk", 40), font("inter_sb", 20)
    w = max(text_w(lines[0], f1), text_w(lines[1], f2, 2)) + 36
    x0 = x if align == "left" else x - w
    r = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x0, y - 44, w, 96), 18, 18)
    cv.drawRRect(r, paint(hx("#0b111c"), a=0.9 * a))
    cv.drawRRect(r, paint(c, a=a, stroke=3))
    draw_text(cv, lines[0], x0 + 18, y + 4, f1, INK, a=a)
    draw_text(cv, lines[1], x0 + 18, y + 36, f2, MUTED, a=a, tracking=2)


def draw_core_tags(cv, t):
    k = win(t, T_HOW - 0.1, T_KEY + 0.1, 0.35, 0.35) * (1 - current.ending_k(t))
    if k <= 0:
        return
    tin, to = T_IN, t_out(t)
    fl_c = win(t, T_COLDER - 0.1, T_COLDER + 1.0, 0.1, 0.4)
    fl_p = win(t, T_LOWER - 0.1, T_LOWER + 1.0, 0.1, 0.4)
    # IN (right, above the tank) / OUT (left, under the tank)
    tag(cv, 930, 660, [f"{tin:.0f} °C  {P_IN:.0f} PSI", "INTO THE CORE"], RED, k, align="right")
    c_out = mix(temp_col(to), CYAN, fl_c)
    tag(cv, 290, 1300, [f"{to:.0f} °C  {P_OUT:.0f} PSI", "OUT TO THE ENGINE"], c_out, k)
    if fl_c > 0:
        cv.drawCircle(335, 1304, 40, paint(CYAN, a=0.35 * fl_c * k, blur=18))
    if fl_p > 0:
        x0 = 290 + 18 + text_w(f"{to:.0f} °C  ", font("inter_blk", 40))
        cv.drawLine(x0, 1290, x0 + text_w(f"{P_OUT:.0f} PSI", font("inter_blk", 40)), 1290,
                    paint(RED, a=fl_p * k, stroke=5))


def draw_system_labels(cv, t):
    ke = 1 - current.ending_k(t)
    if ke <= 0 or t > T_KEY:
        return
    brand.label(cv, t, "TURBO COMPRESSOR", (CX + 40, CY + 80), (110, 815), CYAN, T_TURBO - 0.1, T_DETOUR)
    mid = P(0, -YH - 4, ZD / 2)
    brand.label(cv, t, "INTERCOOLER CORE", (mid[0], mid[1]), (560, 640), INK, T_CORE - 0.1, T_HOW, align="left")
    tp = P(-XH * 0.5, TUBE_Y[3], 0)
    brand.label(cv, t, "TUBES: CHARGE AIR", (tp[0], tp[1]), (390, 1335), RED, T_TUBES - 0.05, T_BUMPER)
    fp = P(XH * 0.3, (TUBE_Y[4] + TUBE_Y[5]) / 2, 0)
    brand.label(cv, t, "FINS", (fp[0], fp[1]), (930, 1335), STEEL, T_FINS - 0.05, T_BUMPER, align="right")
    ap = P(-XH * 0.15, GAP_Y[2], -150)
    brand.label(cv, t, "OUTSIDE AIR", (ap[0], ap[1]), (930, 1335), hx("#d6f3ff"), T_OUTSIDE + 0.2, T_RADIATOR,
                align="right")


def draw_radiator_chip(cv, t):
    k = win(t, T_RADIATOR - 0.1, T_RE + 0.1, 0.25, 0.3)
    if k <= 0:
        return
    sw = appear(t, T_BOOSTIN - 0.05, 0.3)
    f = font("inter_xb", 30)
    y = 545
    if sw < 1:
        pill(cv, 540, y, "JUST LIKE A RADIATOR", f, INK, border=STEEL, a=k * (1 - sw), align="center", tracking=2)
    if sw > 0:
        pill(cv, 540, y, "BOOST INSIDE, NOT COOLANT", f, INK, border=AMBER, a=k * sw, align="center", dot=AMBER,
             tracking=2)


# ================================================================== KEY: cylinders
CYL = [(290, RED, "NO INTERCOOLER", T_IN, P_IN, N_HOT, 21), (790, CYAN, "INTERCOOLED", T_OUT_FULL, P_OUT, N_COOL, 22)]
CY0, CY1, CRAD = 640, 1010, 165


def cyl_dots(seed, n):
    rng = np.random.default_rng(seed)
    pts = []
    while len(pts) < n:
        u, v = rng.uniform(-1, 1), rng.uniform(0, 1)
        pts.append((u, v))
    return np.array(pts)


DOTS = {seed: cyl_dots(seed, n) for _, _, _, _, _, n, seed in CYL}


def draw_cylinders(cv, t):
    k_in = appear(t, T_COLD - 0.1, 0.5)
    a = k_in * (1 - ease(lin(t, T_OUTRO - 0.1, T_OUTRO + 0.5))) * (1 - current.ending_k(t))
    if a <= 0:
        return
    fill = ease(lin(t, T_DENSER - 0.1, T_CLOSER + 0.6))
    k_fuel = ease(lin(t, T_FUEL - 0.1, T_BURN + 0.4))
    fire = win(t, T_BURN, T_BURN + 0.9, 0.05, 0.6)
    cv.saveLayerAlpha(None, int(255 * clamp(a)))
    for cx, c, name, tc, pg, n, seed in CYL:
        # header
        draw_text(cv, name, cx, CY0 - 112, font("inter_xb", 32), c, align="center", tracking=3)
        draw_text(cv, f"{tc:.0f} °C · {pg:.0f} PSI", cx, CY0 - 66, font("inter_b", 30), INK, align="center")
        # glass bore
        r = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(cx - CRAD, CY0 - 30, cx + CRAD, CY1 + 40), 20, 20)
        cv.drawRRect(r, paint(hx("#0a1220"), a=0.92))
        cv.drawRRect(r, paint(hx("#5d7499"), stroke=4))
        # combustion glow
        if fire > 0:
            cv.drawRect(skia.Rect.MakeLTRB(cx - CRAD + 6, CY0 - 24, cx + CRAD - 6, CY1 + 20),
                        paint(AMBER, a=0.35 * fire * (n / N_COOL)))
        # molecules
        spd = math.sqrt((tc + 273) / 318)
        m = int(round(n * fill))
        dc = temp_col(tc)
        for i in range(m):
            u, v = DOTS[seed][i]
            jx = 5 * spd * math.sin(t * 8 * spd + i * 1.9)
            jy = 5 * spd * math.cos(t * 6.7 * spd + i * 2.7)
            x = cx + u * (CRAD - 24) + jx
            y = CY0 + v * (CY1 - CY0 - 10) + jy
            pop = eback(lin(t, T_DENSER + i * 0.02, T_DENSER + i * 0.02 + 0.25))
            if pop <= 0:
                continue
            cv.drawCircle(x, y, 10 * pop, paint(dc, a=0.28, blur=4))
            cv.drawCircle(x, y, 6.5 * pop, paint(dc))
        # fuel droplets, in proportion to the air
        nf = int(round(n / 8 * k_fuel))
        for i in range(nf):
            u, v = DOTS[seed][(i * 7) % n]
            x = cx + u * (CRAD - 30) * 0.9
            y = CY0 + (1 - v) * (CY1 - CY0 - 20)
            cv.drawCircle(x, y, 7, paint(AMBER))
            cv.drawCircle(x, y, 12, paint(AMBER, a=0.35, blur=5))
        # piston
        pr = skia.Rect.MakeLTRB(cx - CRAD + 8, CY1 + 40, cx + CRAD - 8, CY1 + 110)
        pp = skia.Paint(AntiAlias=True)
        pp.setShader(lin_grad((cx - CRAD, 0), (cx + CRAD, 0), [hx("#7d8798"), hx("#d5dbe4"), hx("#6b7688")]))
        cv.drawRect(pr, pp)
        for j in range(2):
            cv.drawLine(cx - CRAD + 8, CY1 + 56 + 14 * j, cx + CRAD - 8, CY1 + 56 + 14 * j,
                        paint(hx("#3a4252"), stroke=3))
        # count
        kc = appear(t, T_MORE - 0.05, 0.3)
        if kc > 0:
            pct = 100 * n / N_HOT
            draw_text(cv, f"{pct:.0f} %", cx, CY1 + 180, font("inter_blk", 54), INK, a=kc, align="center")
            draw_text(cv, "AIR PER FILL", cx, CY1 + 214, font("inter_sb", 20), MUTED, a=kc, align="center",
                      tracking=3)
    # "same volume" bracket
    kv = win(t, T_MOLEC - 0.1, T_EVERY + 0.4, 0.3, 0.3)
    if kv > 0:
        pill(cv, 540, (CY0 + CY1) / 2, "SAME VOLUME", font("inter_xb", 24), INK, border=STEEL, a=kv, align="center",
             tracking=2)
    # "even on a little less boost": the 13 psi flashes
    kl = win(t, T_LESS - 0.1, T_LESS + 1.2, 0.1, 0.4)
    if kl > 0:
        cx = CYL[1][0]
        w = text_w(f"{T_OUT_FULL:.0f} °C · {P_OUT:.0f} PSI", font("inter_b", 30))
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(cx - w / 2 - 14, CY0 - 104, w + 28, 52), 16, 16),
                     paint(RED, a=kl, stroke=3))
    cv.restore()


def draw_what_gauge(cv, t):
    k = win(t, T_WHAT + 0.35, T_PROB + 0.25, 0.35, 0.35)
    if k <= 0:
        return
    brand.gauge(cv, 540, 960, 190, P_IN * ease(lin(t, T_WHAT + 0.35, T_WHAT + 1.3)), vmax=30, redline=22,
                step_minor=1, step_major=5, label=None, unit="PSI BOOST", digits_div=1, readout=f"{P_IN:.0f}",
                alpha=k)
    x = appear(t, T_PRESSURE1, 0.25) * k
    if x > 0:
        cross_icon(cv, 540, 960, 300 * (0.8 + 0.2 * x), RED, a=0.9 * x)


def draw_press_vs_oxy(cv, t):
    k = win(t, T_KEY + 0.1, T_COLD + 0.1, 0.3, 0.35) * (1 - current.ending_k(t))
    if k <= 0:
        return
    f = font("pop_b", 76)
    k1 = appear(t, T_KEY + 0.2, 0.3)
    x1 = appear(t, T_BURNP, 0.25)
    k2 = appear(t, T_OXY - 0.2, 0.3)
    draw_text(cv, "PRESSURE", 540, 760, f, INK, a=k * k1 * (1 - 0.5 * x1), align="center")
    if x1 > 0:
        w = text_w("PRESSURE", f)
        cv.drawLine(540 - w / 2 - 10, 735, 540 - w / 2 - 10 + (w + 20) * x1, 735, paint(RED, a=k, stroke=10))
        cross_icon(cv, 540 - w / 2 - 60, 735, 50, RED, a=k * x1)
    draw_text(cv, "OXYGEN", 540, 960, f, GREEN, a=k * k2, align="center", glow=14)
    if k2 > 0:
        w = text_w("OXYGEN", f)
        check_icon(cv, 540 - w / 2 - 60, 935, 56, GREEN, a=k * k2)
    draw_text(cv, "WHAT THE ENGINE BURNS", 540, 1060, font("inter_xb", 26), MUTED, a=k * k2, align="center",
              tracking=3)


def draw_result_bars(cv, t):
    k = win(t, T_FUEL - 0.2, T_OUTRO + 0.2, 0.3, 0.4) * (1 - current.ending_k(t))
    if k <= 0:
        return
    rows = [("POWER", appear(t, T_BURN, 0.5), [1.0, GAIN], [RED, CYAN]),
            ("KNOCK RISK", appear(t, T_KNOCK - 0.2, 0.5), [0.85, 0.35], [RED, GREEN])]
    # drawn over the count area once the result starts
    y0 = 1340
    f = font("inter_xb", 22)
    for j, (name, kk, vals, cols) in enumerate(rows):
        if kk <= 0:
            continue
        y = 1290 + 55 * j
        for (cx, _, _, _, _, _, _), v, c in zip(CYL, vals, cols):
            x0 = cx - 150
            cv.drawLine(x0, y, x0 + 300, y, paint(hx("#263043"), a=k * kk, stroke=16))
            cv.drawLine(x0, y, x0 + 300 * clamp(v / 1.15) * kk, y, paint(c, a=k * kk, stroke=16))
        draw_text(cv, name, 540, y + 8, f, INK, a=k * kk, align="center", tracking=2)


def draw_status(cv, t):
    ke = 1 - current.ending_k(t)
    if t < T_WHAT + 0.5 or ke <= 0:
        return
    k = appear(t, T_WHAT + 0.5, 0.4) * ke
    if t < T_PROB:
        brand.status_pill(cv, k, "TURBO MAKING BOOST", AMBER)
        brand.readout(cv, k, f"{P_IN:.0f}", "PSI BOOST", frac=P_IN / 25, bar_color=AMBER)
        x1 = appear(t, T_PRESSURE1, 0.25)
        if x1 > 0:
            cv.drawLine(760, 238, 760 + 115 * x1, 238, paint(RED, a=k, stroke=8))
        return
    if t < T_PARTS:
        brand.status_pill(cv, k, "SQUEEZING HEATS AIR", RED)
        brand.note(cv, "EXAMPLE NUMBERS", k * 0.9, dy=-96)
        return
    if t < T_KEY:
        brand.status_pill(cv, k, "AIR-TO-AIR INTERCOOLER", CYAN)
        to = t_out(t) if t > T_TUBES else T_IN
        brand.readout(cv, k, f"{to:.0f} °C", "CHARGE TO ENGINE", frac=(to - 20) / 100, bar_color=temp_col(to))
        brand.note(cv, "ANIMATION SLOWED · EXAMPLE", k * 0.9)
        return
    if t < T_RES:
        brand.status_pill(cv, k, "DENSITY, NOT PRESSURE", GREEN)
        if t > T_MORE:
            brand.readout(cv, k * appear(t, T_MORE, 0.3), f"+{(GAIN - 1) * 100:.0f} %", "AIR PER CYLINDER",
                          frac=GAIN - 1, bar_color=GREEN)
        return
    if t < T_OUTRO:
        brand.status_pill(cv, k, "MORE OXYGEN, MORE FUEL", AMBER)
        return


def draw_recap(cv, t):
    k = win(t, T_ADD - 0.2, T_END + 0.3, 0.3, 0.3) * (1 - current.ending_k(t))
    if k <= 0:
        return
    items = [("-2 PSI", RED, T_ADD), ("-65 °C", CYAN, T_HEAT2), (f"+{(GAIN - 1) * 100:.0f} % AIR", GREEN, T_HEAT2 + 0.5)]
    f = font("inter_blk", 64)
    for i, (txt, c, tt) in enumerate(items):
        ki = appear(t, tt, 0.35) * k
        pill(cv, 540, 700 + 150 * i, txt, f, INK, border=c, a=ki, align="center", pad=(36, 24), tracking=3)


def draw_stamps(cv, t):
    brand.stamp(cv, t, "NOT ABOUT PRESSURE", T_NOT - 0.05, dur=1.5, center=(540, 1250), color=RED)
    brand.stamp(cv, t, "WHERE'S THE GAIN?", T_WHERE - 0.1, dur=1.5, center=(540, 470), color=YEL,
                bg=hx("#2a2405"))
    brand.stamp(cv, t, f"+{(GAIN - 1) * 100:.0f} % AIR", T_MORE - 0.05, dur=1.4, center=(540, 425), color=GREEN,
                bg=hx("#06281a"))
    brand.stamp(cv, t, "RUN HARDER, SAFELY", T_TUNED - 0.05, dur=1.4, center=(540, 425), color=GREEN,
                bg=hx("#06281a"))


def draw(cv, t):
    draw_hook(cv, t)
    draw_system(cv, t)
    draw_squeeze(cv, t)
    draw_what_gauge(cv, t)
    draw_core_tags(cv, t)
    draw_system_labels(cv, t)
    draw_radiator_chip(cv, t)
    draw_press_vs_oxy(cv, t)
    draw_cylinders(cv, t)
    draw_result_bars(cv, t)
    draw_recap(cv, t)
    draw_status(cv, t)
    draw_stamps(cv, t)


# ================================================================== sound (synthesized here)
SR = 48000
SFX_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sfx")


def _norm(x, pk=0.9):
    x = np.asarray(x, np.float64)
    x = x / (np.abs(x).max() + 1e-9) * pk
    n = int(0.005 * SR)
    x[:n] *= np.linspace(0, 1, n)
    x[-n:] *= np.linspace(1, 0, n)
    return x.astype(np.float32)


def _bp(x, lo, hi):
    from scipy import signal
    b, a = signal.butter(2, [lo / (SR / 2), hi / (SR / 2)], "band")
    return signal.lfilter(b, a, x)


def _drive(dur):
    """Generic turbo 4-cylinder cruising toward the camera + tyre/road roar."""
    rng = np.random.default_rng(1)
    N = int(dur * SR)
    tt = np.arange(N) / SR
    rpm = 3200 + 300 * np.sin(tt * 0.7)
    ph = TAU * np.cumsum(rpm / 60.0) / SR
    x = np.zeros(N)
    for o, aa in {1.0: 0.2, 2.0: 1.0, 4.0: 0.4, 6.0: 0.18}.items():
        x += aa * np.sin(o * ph + o)
    x = np.tanh(1.1 * x) * 0.7
    x += 0.5 * _bp(rng.standard_normal(N), 80, 900)
    whine = 0.08 * np.sin(TAU * np.cumsum(np.full(N, 3900.0)) / SR)
    env = np.minimum(1, tt / 0.3) * np.minimum(1, (tt[-1] - tt) / 0.6)
    return _norm((x + whine) * env, 0.85)


def _wind(dur):
    """Outside air rushing through the fins."""
    rng = np.random.default_rng(5)
    N = int(dur * SR)
    tt = np.arange(N) / SR
    x = _bp(rng.standard_normal(N), 250, 3500) * (0.8 + 0.2 * np.sin(tt * 3.1))
    env = np.minimum(1, tt / 0.6) * np.minimum(1, (tt[-1] - tt) / 0.8)
    return _norm(x * env, 0.7)


def _whistle(dur):
    N = int(dur * SR)
    tt = np.arange(N) / SR
    ph = TAU * np.cumsum(np.full(N, 3600.0) + 80 * np.sin(tt * 1.3)) / SR
    env = np.minimum(1, tt / 0.5) * np.minimum(1, (tt[-1] - tt) / 0.5)
    return _norm((np.sin(ph) + 0.25 * np.sin(2.01 * ph)) * env, 0.5)


def _knock():
    """Detonation ping: a few metallic rings."""
    N = int(1.0 * SR)
    tt = np.arange(N) / SR
    x = np.zeros(N)
    for t0 in (0.0, 0.17, 0.31):
        m = tt >= t0
        u = tt[m] - t0
        for f0, d in ((6100, 0.03), (8300, 0.02), (4200, 0.05)):
            x[m] += np.sin(TAU * f0 * u) * np.exp(-u / d)
    return _norm(x, 0.8)


def _make_sfx():
    import soundfile as sf
    os.makedirs(SFX_DIR, exist_ok=True)
    clips = {
        "drive": _drive(T_WHAT + 0.8),
        "wind": _wind(T_KEY - T_OUTSIDE),
        "whistle": _whistle(T_KEY - T_WHAT),
        "knock": _knock(),
    }
    for name, x in clips.items():
        sf.write(os.path.join(SFX_DIR, f"{name}.wav"), x, SR)


BEAT_ANCHOR = T_OXY
MUSIC_START = T_WHAT


def sound():
    _make_sfx()
    sfx = [(0.0, "drive", 0.35), (0.35, "whoosh_up", 0.2), (T_FIFTEEN, "tick", 0.3), (T_THIRTEEN, "tick", 0.3),
           (T_OUT1, "hiss", 0.25), (T_POWER - 0.35, "impact", 0.35), (T_WHAT - 0.1, "whoosh_big", 0.35),
           (T_WHAT, "whistle", 0.18), (T_NOT - 0.05, "impact", 0.25), (T_SQUEEZE - 0.1, "clunk", 0.3),
           (T_THIN, "tick", 0.25), (T_DETOUR - 0.1, "whoosh_down", 0.3), (T_CORE, "clunk", 0.3),
           (T_TUBES, "tick", 0.25), (T_FINS, "tick", 0.25), (T_OUTSIDE, "wind", 0.3),
           (T_RADIATOR, "tick", 0.2), (T_WHERE - 0.1, "impact", 0.3), (T_KEY - 0.1, "whoosh_down", 0.3),
           (T_BURNP, "clunk", 0.3), (T_OXY - 0.1, "impact", 0.35), (T_DENSER, "whoosh_up", 0.25),
           (T_MORE - 0.05, "impact", 0.3), (T_BURN, "impact", 0.2), (T_KNOCK - 0.05, "knock", 0.3),
           (T_TUNED - 0.05, "impact", 0.25), (T_ADD, "tick", 0.3), (T_HEAT2, "tick", 0.3),
           (T_HEAT2 + 0.5, "tick", 0.3)]
    return {"build": (T_RE, T_OXY), "drop": (T_OXY, T_OUTRO - 0.05), "sfx": sfx, "music_gain": 0.6}
