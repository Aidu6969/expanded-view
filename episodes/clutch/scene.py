"""How a clutch actually works: visuals + sound plan. Every cue is tied to a narration word via F(line, word).

Scenes
  HOOK    (hook)    night street, a generic hatchback (no badges) braking to a red light. Panel above it: a clutch
                    pedal inset and two live bars, ENGINE (rpm) and WHEELS (mph). On "Press" the pedal goes down and the
                    LINKED chip breaks: the engine settles at idle while the wheels roll to a stop. On "apart?" the
                    car x-rays to the bell housing between engine and gearbox (WHAT CAME APART? stamp).
  STACK   (what, parts, clamp)  3/4 exploded stack along the crank axis, built as the parts are named: crank stub,
                    flywheel (ring gear), clutch disc (linings on both faces, damper springs, splined hub sliding on
                    the gearbox input shaft), pressure plate, dished diaphragm spring with fingers. On "squeezes" the
                    stack closes up; on "as one" everything turns together (ENGINE = GEARBOX readout, LOCKED stamp).
  SECTION (rehook, key, bite, outro)  half cross-section, axial motion exaggerated x3 with the real 4:1 lever: release
                    bearing pushes the fingers 8 mm, the spring pivots on its fulcrum ring, the plate backs off 2 mm
                    (GAP gauge), the disc floats free and the gearbox side spins down. Bite: plate re-clamps, the
                    gearbox speed catches up while the slip (speed difference) glows as heat on the linings.
Audio: engine hum synthesized here (4-cylinder firing pulses); everything else from the house library stand-ins.
"""
import math
import os

import numpy as np
import skia

from ev import brand, current, look
from ev.current import tl
from ev.gfx import *
from ev.parts import rev, ring, ring_front, _axmap

F, L = tl.find, tl.line
T_TOTAL = tl.total
T_END, T_TOPIC = current.t_end, current.t_topic
T_HOOK_OUT = current.hook_out
TAU = 2 * math.pi

# ================================================================== cue times
T_PRESS = F("hook", "press")
T_SPIN_H = F("hook", "spinning,")
T_WHEELS = F("hook", "wheels")
T_GO = F("hook", "go.")
T_SO_H = F("hook", "so")
T_FOOT_H = F("hook", "foot")
T_APART = F("hook", "apart?")
T_WHAT = L("what")["start"]
T_PARTS = L("parts")["start"]
T_FLY = F("parts", "flywheel")
T_BOLT = F("parts", "bolted")
T_CRANK = F("parts", "crankshaft,")
T_ALWAYS = F("parts", "always")
T_NEXT = F("parts", "next")
T_DISC = F("parts", "disc,")
T_FRIC = F("parts", "friction")
T_FACES = F("parts", "faces,")
T_SPLINE = F("parts", "splined")
T_SHAFT = F("parts", "shaft.")
T_CLAMP = L("clamp")["start"]
T_PRESSURE = F("clamp", "pressure")
T_DISHED = F("clamp", "dished")
T_SPRING = F("clamp", "spring.")
T_PEDAL = F("clamp", "pedal,")
T_SQUEEZE = F("clamp", "squeezes")
T_FLY_C = F("clamp", "flywheel.")
T_ENGINE_C = F("clamp", "engine")
T_ONE = F("clamp", "one.")
T_RE = L("rehook")["start"]
T_WORK = F("rehook", "work,")
T_PEDAL_R = F("rehook", "pedal")
T_KEY = L("key")["start"]
T_UNDO = F("key", "undoing")
T_BEARING = F("key", "bearing")
T_PRESSES = F("key", "presses")
T_FINGERS = F("key", "fingers")
T_PIVOTS = F("key", "pivots")
T_LEVER = F("key", "lever,")
T_BACKS = F("key", "backs")
T_TWO = F("key", "two")
T_MM = F("key", "millimeters.")
T_ENOUGH = F("key", "enough.")
T_FREE = F("key", "free.")
T_BITE = L("bite")["start"]
T_LET = F("bite", "let")
T_SLOWLY = F("bite", "slowly,")
T_CLAMPS = F("bite", "clamps")
T_HALF = F("bite", "halfway,")
T_SLIPS = F("bite", "slips")
T_CATCH = F("bite", "catches")
T_BITEW = F("bite", "bite")
T_HEAT = F("bite", "heat")
T_WEARS = F("bite", "wears")
T_OUTRO = L("outro")["start"]
T_NEVER = F("outro", "never")
T_HOLDS = F("outro", "holds")
T_LETS = F("outro", "lets")

S_HOOK = (0.0, T_WHAT + 0.35)
S_STACK = (T_WHAT - 0.15, T_RE + 0.35)
S_SEC = (T_RE - 0.1, T_TOTAL + 1.0)


def scene_k(t, s, fin=0.3, fout=0.3):
    return win(t, s[0], s[1], fin, fout)


# ================================================================== colours
C_FRIC = hx("#c98a3c")       # friction lining
C_STEEL = hx("#aab4c3")
C_DARK = hx("#5d6879")
C_SPRING = hx("#d7dde6")


# ================================================================== pedal + speed models
def pedal(t):
    """Clutch pedal position 0 (up, clamped) .. 1 (floored, released)."""
    if t < T_WHAT:
        return eout(lin(t, T_PRESS, T_PRESS + 0.6))
    if t < T_RE:
        # stack scene: pedal up ("with your foot off the pedal")
        return 0.0
    if t < T_BITE:
        return ease(lin(t, T_PRESSES, T_MM + 0.2))
    if t < T_OUTRO:
        # let up: fast to the edge of the bite, slow through it, then home
        if t < T_CLAMPS + 0.3:
            return 1.0 - 0.68 * ease(lin(t, T_LET, T_CLAMPS + 0.3))
        if t < T_BITEW:
            return 0.32 - 0.14 * lin(t, T_CLAMPS + 0.3, T_BITEW)
        return 0.18 * (1 - ease(lin(t, T_BITEW, T_WEARS)))
    return 0.0


# section geometry (drawn units; axial motion exaggerated x3, lever ratio 4:1 kept)
EXAG = 3.0
LIFT_MAX = 2.0 * EXAG           # 2 mm plate lift
TRAVEL_MAX = 4 * LIFT_MAX       # 8 mm at the fingers
SQUEEZE = 3.0                   # cushion compression of the disc when fully clamped (drawn units)
DISC_T = 12.0


def plate_front(p):
    """x of the pressure plate's friction face: 12 - squeeze when clamped, 12 + gap when released."""
    return DISC_T - SQUEEZE + (LIFT_MAX + SQUEEZE) * p


def clamp_k(p):
    return clamp((DISC_T - plate_front(p)) / SQUEEZE)


def gap_mm(p):
    return max(0.0, plate_front(p) - DISC_T) / EXAG


E_SEC = 2000.0


def _sim_speeds():
    """Gearbox-side speed in the section scenes: spins down when free, dragged up by friction when clamped."""
    ts = np.arange(T_RE - 0.5, T_TOTAL + 1.0, 1 / 120)
    g = np.zeros_like(ts)
    heat = np.zeros_like(ts)
    gv, hv = E_SEC, 0.0
    for i, tt in enumerate(ts):
        c = clamp_k(pedal(tt))
        dt = 1 / 120
        if c > 0.999:
            gv = E_SEC
        else:
            gv += dt * (2.4 * c * (E_SEC - gv) - 0.55 * (1 - c) * gv)
        slip = (E_SEC - gv) / E_SEC
        hv += dt * (3.5 * c * slip - 0.45 * hv)
        g[i], heat[i] = gv, hv
    return ts, g, heat


_TS, _GS, _HS = _sim_speeds()


def g_speed(t):
    if t < T_RE - 0.5:
        return E_SEC
    return float(np.interp(t, _TS, _GS))


def heat_k(t):
    if t < T_RE - 0.5:
        return 0.0
    return clamp(float(np.interp(t, _TS, _HS)) * 1.6)


# ================================================================== small shared widgets
def draw_pedal(cv, x, y, p, a, hl=0.0, label=True):
    """Side view of a hanging clutch pedal: pivot at (x, y), pad swings forward as p goes 0 -> 1."""
    if a <= 0:
        return
    cv.saveLayerAlpha(None, int(255 * clamp(a)))
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x - 70, y - 40, x + 150, y + 190), 22, 22)
    cv.drawRRect(rr, paint(hx("#07101a"), a=0.92))
    cv.drawRRect(rr, paint(mix(hx("#1f3a4a"), YEL, hl), stroke=2.5))
    ang = math.radians(-18 + 34 * p)
    L_ = 130
    tip = (x + L_ * math.sin(ang), y + L_ * math.cos(ang))
    cv.drawLine(x, y, *tip, paint(C_DARK, stroke=12, cap=skia.Paint.kRound_Cap))
    cv.drawLine(x, y, *tip, paint(C_STEEL, stroke=5, cap=skia.Paint.kRound_Cap))
    cv.drawCircle(x, y, 10, paint(C_STEEL))
    # pad
    cv.save()
    cv.translate(*tip)
    cv.rotate(math.degrees(-ang))
    pad = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-10, -26, 10, 26), 6, 6)
    cv.drawRRect(pad, paint(mix(C_STEEL, YEL, p)))
    cv.restore()
    # floor
    cv.drawLine(x - 50, y + 172, x + 130, y + 150, paint(hx("#2a3446"), stroke=4))
    if label:
        draw_text(cv, "CLUTCH", x + 40, y - 12, font("inter_xb", 20), MUTED, align="center", tracking=3)
    if p > 0.05:
        draw_text(cv, "DOWN" if p > 0.6 else "", x + 120, y + 100, font("inter_xb", 18), YEL, align="right",
                  tracking=2)
    cv.restore()


def mini_spin(cv, cx, cy, r, ang, c, a):
    cv.drawCircle(cx, cy, r, paint(hx("#0a121e"), a=a))
    cv.drawCircle(cx, cy, r, paint(c, a=a, stroke=3))
    for j in range(3):
        an = ang + j * TAU / 3
        cv.drawLine(cx, cy, cx + r * 0.8 * math.cos(an), cy + r * 0.8 * math.sin(an), paint(c, a=a, stroke=4))
    cv.drawCircle(cx + r * 0.8 * math.cos(ang), cy + r * 0.8 * math.sin(ang), 5, paint(YEL, a=a))


def speed_bar(cv, y, name, val, vmax, unit, c, a, ang=None, x0=190, x1=760):
    if a <= 0:
        return
    draw_text(cv, name, x0, y - 18, font("inter_xb", 22), c, a=a, tracking=3)
    cv.drawLine(x0, y + 8, x1, y + 8, paint(hx("#263043"), a=a, stroke=16, cap=skia.Paint.kRound_Cap))
    fr = clamp(val / vmax)
    if fr > 0.002:
        cv.drawLine(x0, y + 8, x0 + (x1 - x0) * fr, y + 8, paint(c, a=a, stroke=16, cap=skia.Paint.kRound_Cap))
    draw_text(cv, f"{int(round(val / 10) * 10) if vmax > 100 else int(round(val)):,}", 900, y + 14,
              font("inter_blk", 46), INK, a=a, align="right")
    draw_text(cv, unit, 900, y + 40, font("inter_sb", 18), MUTED, a=a, align="right", tracking=2)
    if ang is not None:
        mini_spin(cv, 118, y, 30, ang, c, a)


# ================================================================== HOOK (night street, red light)
ROAD_Y = 1290.0
CAR_PROF = np.array([[0, -20], [-6, -58], [10, -86], [120, -96], [190, -150], [330, -152], [372, -112],
                     [400, -96], [404, -60], [400, -20], [340, -12], [60, -12]], float)
WHEEL_X = (78.0, 330.0)
WHEEL_R = 34.0
C_TIRE = hx("#15171b")
C_BODY = hx("#2f5b7a")
STOP_X = 330.0     # screen x of the car's rear when stopped


def car_v(t):
    """Car speed (mph): braking from 24 to a stop by 'go.'"""
    return 24.0 * (1 - ease(lin(t, 0.0, T_GO + 0.2)))


def _car_x():
    ts = np.linspace(0, T_WHAT + 0.5, 400)
    v = np.array([car_v(x) for x in ts])
    d = np.concatenate([[0], np.cumsum((v[1:] + v[:-1]) / 2 * np.diff(ts))]) * 26.0
    return ts, d - d[-1]


_CXT, _CXD = _car_x()


def car_dx(t):
    return float(np.interp(t, _CXT, _CXD))


def engine_rpm_hook(t):
    linked = 1 - eout(lin(t, T_PRESS, T_PRESS + 0.5))
    v_rpm = car_v(t) / 24.0 * 1700 + 300
    idle = 800 + 25 * math.sin(t * 9)
    return linked * v_rpm + (1 - linked) * idle


def draw_car(cv, pj, xray=0.0, spin=0.0, glow=0.0):
    zf, zb = -80.0, 80.0
    for x in WHEEL_X:
        cv_ = pj(x, -WHEEL_R, zb)
        cv.drawCircle(*cv_, WHEEL_R * pj.s, paint(C_TIRE))
    extrude(cv, pj, CAR_PROF, zf, zb, C_BODY, alpha=1 - 0.65 * xray)
    sw = pj(np.array([132, 196, 318, 356, 330, 140]), np.array([-96, -142, -144, -110, -100, -96]),
            np.full(6, zf - 1))
    g = skia.Paint(AntiAlias=True)
    g.setShader(lin_grad(tuple(sw[1]), tuple(sw[4]), [hx("#8fb3df"), hx("#0f1a2b")]))
    g.setAlphaf(1 - 0.6 * xray)
    cv.drawPath(poly_path(sw), g)
    if xray > 0:
        # engine at the front, gearbox behind it, clutch between them
        eng = pj(np.array([300, 396, 396, 300]), np.array([-92, -92, -36, -36]), np.zeros(4))
        cv.drawPath(poly_path(eng), paint(hx("#06202c"), a=0.9 * xray))
        cv.drawPath(poly_path(eng), paint(CYAN, a=0.8 * xray, stroke=2))
        gb = pj(np.array([214, 278, 278, 214]), np.array([-80, -80, -40, -40]), np.zeros(4))
        cv.drawPath(poly_path(gb), paint(hx("#06202c"), a=0.9 * xray))
        cv.drawPath(poly_path(gb), paint(CYAN, a=0.8 * xray, stroke=2))
        cl = pj(np.array([278, 300, 300, 278]), np.array([-88, -88, -36, -36]), np.zeros(4))
        cv.drawPath(poly_path(cl), paint(mix(STEEL_D, RED, glow), a=xray))
        if glow > 0:
            cv.drawPath(poly_path(cl), paint(RED, a=0.7 * glow * xray, blur=10))
        cv.drawPath(poly_path(cl), paint(RED, a=xray, stroke=2.5))
    for x in WHEEL_X:
        hub = pj(x, -WHEEL_R, zf - 4)
        r = WHEEL_R * pj.s
        cv.drawCircle(*hub, r, paint(C_TIRE))
        cv.drawCircle(*hub, r * 0.66, paint(hx("#9aa3b2")))
        for k in range(5):
            an = -spin + k * TAU / 5
            cv.drawLine(hub[0], hub[1], hub[0] + r * 0.62 * math.cos(an), hub[1] + r * 0.62 * math.sin(an),
                        paint(hx("#2b3240"), stroke=4.0 * pj.s / 1.5))
        cv.drawCircle(*hub, 5 * pj.s, paint(hx("#2b3240")))
    hl = pj(402, -70, zf + 20)
    look.bloom(cv, hl[0], hl[1], 7 * pj.s, hx("#fff4d6"), a=0.95)
    brake = clamp(1 - lin(car_v(cv_t[0]), 0, 24)) if cv_t else 0
    tlp = pj(-4, -74, zf + 18)
    look.bloom(cv, tlp[0], tlp[1], (5 + 4 * brake) * pj.s, RED, a=0.6 + 0.4 * brake)
    return hl


cv_t = [0.0]


def draw_street(cv, t, x_off):
    look.night_sky(cv, 1000, glow=hx("#5a7bd0"), glow_a=0.2, t=t, stars=50)
    rng = np.random.default_rng(8)
    for layer, (par, top0, c) in enumerate(((0.3, 700, hx("#0d1626")), (0.6, 820, hx("#111b2d")))):
        ws = rng.uniform(130, 230, 24)
        hs = rng.uniform(0, 220, 24)
        x = -((x_off * par) % ws.sum()) - ws.sum()
        for i in range(80):
            w_, h_ = ws[i % 24], hs[i % 24]
            if x > W:
                break
            if x + w_ > 0:
                y0 = top0 + h_ - 30 * layer
                cv.drawRect(skia.Rect.MakeLTRB(x, y0, x + w_ - 8, ROAD_Y - 70), paint(c))
                wr = np.random.default_rng(i % 24 + 50 * layer)
                for yy in np.arange(y0 + 24, ROAD_Y - 110, 38):
                    for xx in np.arange(x + 16, x + w_ - 24, 30):
                        if wr.random() < 0.25:
                            cv.drawRect(skia.Rect.MakeXYWH(xx, yy, 12, 16), paint(hx("#ffd99a"), a=0.3 + 0.3 * layer))
            x += w_
    top = ROAD_Y - 70
    rp = skia.Paint()
    rp.setShader(lin_grad((0, top), (0, H), [hx("#1b1f27"), hx("#0b0d11")]))
    cv.drawRect(skia.Rect.MakeLTRB(0, top, W, H), rp)
    cv.drawLine(0, top, W, top, paint(hx("#5d6676"), stroke=4))
    off = x_off % 240
    for i in range(-2, 7):
        xx = i * 240 + off
        cv.drawRect(skia.Rect.MakeXYWH(xx, ROAD_Y + 100, 120, 10), paint(hx("#d9d2b8"), a=0.5))
    # stop line + traffic light (fixed in the world: it slides in with the road until the car stops)
    sx = 900 + x_off * 1.0
    cv.drawRect(skia.Rect.MakeXYWH(sx - 6, top + 4, 12, 210), paint(hx("#e8e4d6"), a=0.7))
    px = sx + 40
    cv.drawLine(px, top, px, top - 260, paint(hx("#2b313d"), stroke=10))
    box = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(px - 34, top - 440, px + 34, top - 240), 14, 14)
    cv.drawRRect(box, paint(hx("#141820")))
    cv.drawRRect(box, paint(hx("#3a4252"), stroke=3))
    for j, (c, on) in enumerate(((RED, 1.0), (AMBER, 0.08), (GREEN, 0.08))):
        cy = top - 410 + j * 64
        cv.drawCircle(px, cy, 22, paint(c, a=0.25 + 0.75 * on))
        if on > 0.5:
            look.bloom(cv, px, cy, 26, c, a=0.9)
            look.wet_reflection(cv, px, top + 10, top + 240, 40, c, a=0.22)


def draw_hook(cv, t, k):
    if k <= 0:
        return
    cv_t[0] = t
    cv.saveLayerAlpha(None, int(255 * k))
    dx = car_dx(t)
    draw_street(cv, t, -dx)
    push = ease(lin(t, T_SO_H - 0.1, T_WHAT + 0.3))
    s = 1.45 + 0.7 * push
    focus = 200 + (290 - 200) * push
    x0 = 540 - focus * s * 0.98
    y0 = ROAD_Y + 40 + 90 * push
    dive = 4 * math.sin(math.pi * clamp(lin(t, T_GO - 0.6, T_GO + 0.3)))   # nose dip as it stops
    pj = Proj(x0, y0, s, yaw=80, pitch=8)
    look.soft_shadow(cv, x0 + 200 * s, y0 + 4, 460 * s, 36 * s / 0.66, a=0.6)
    pj2 = pj.shifted(dy=dive)
    xray = eout(lin(t, T_APART - 0.4, T_APART + 0.2))
    glow = 0.5 + 0.5 * math.sin(t * 20) if t > T_APART - 0.3 else 0.0
    hl = draw_car(cv, pj2, xray=xray, spin=-dx / (WHEEL_R * s), glow=glow)
    look.beam(cv, hl, (hl[0] + 520, hl[1] + 40), 8, 100, a=0.18)
    look.vignette(cv, 0.45)
    cv.restore()
    # panel: pedal + engine/wheels bars
    pk = k * eout(lin(t, 0.0, 0.35)) * (1 - eout(lin(t, T_APART - 0.1, T_WHAT + 0.2)))
    if pk > 0:
        cv.saveLayerAlpha(None, int(255 * pk))
        rr = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(60, 500, 1020, 760), 24, 24)
        cv.drawRRect(rr, paint(hx("#07101a"), a=0.88))
        cv.drawRRect(rr, paint(hx("#1f3a4a"), stroke=2))
        cv.restore()
        draw_pedal(cv, 150, 545, pedal(t), pk, hl=win(t, T_PRESS - 0.1, T_SPIN_H, 0.1, 0.3))
        e = engine_rpm_hook(t)
        speed_bar(cv, 580, "ENGINE", e, 2200, "RPM", CYAN, pk, x0=330, x1=740)
        speed_bar(cv, 690, "WHEELS", car_v(t), 30, "MPH", AMBER, pk, x0=330, x1=740)
        lk = 1 - eout(lin(t, T_PRESS + 0.1, T_PRESS + 0.5))
        txt = "LINKED" if lk > 0.5 else "UNLINKED"
        pill(cv, 540, 636, txt, font("inter_xb", 22), INK, border=GREEN if lk > 0.5 else RED, a=pk,
             align="center", tracking=3, dot=GREEN if lk > 0.5 else RED)
    brand.stamp(cv, t, "WHAT CAME APART?", T_APART - 0.25, dur=T_WHAT - T_APART + 0.5, center=(540, 640))
    if t > T_APART - 0.3:
        q = pj2(289, -88, 0)
        brand.label(cv, t, "CLUTCH", tuple(q), (560, 860), RED, T_APART, T_WHAT + 0.3)


# ================================================================== STACK (3/4 exploded view along the crank axis)
# Axial coordinate X (mm-ish), radius r. +X points toward the viewer (gearbox side).
R_FLY, R_DISC, R_PLATE = 140.0, 118.0, 124.0


def explode(t):
    return 1 - ease(lin(t, T_SQUEEZE - 0.1, T_FLY_C + 0.1))


def part_x(name, t):
    e = explode(t)
    base = {"crank": -70.0, "fly": -30.0, "disc": 0.0, "plate": 12.0, "spring": 30.0, "bearing": 66.0}[name]
    off = {"crank": 0.0, "fly": 0.0, "disc": 70.0, "plate": 140.0, "spring": 190.0, "bearing": 250.0}[name]
    return base + off * e


def stack_pj(t):
    kz = ease(lin(t, T_WHAT - 0.1, T_PARTS + 0.6))
    s = 1.45 + 0.3 * kz
    cx = 250 + 90 * ease(lin(t, T_SQUEEZE, T_FLY_C + 0.3)) + 60 * (1 - kz)
    return Proj(cx, 880, s, yaw=52, pitch=20)


def rot_angle(t, which):
    """Engine side always turns (slowed); the gearbox side only once clamped (stack scene)."""
    a_eng = 1.4 * t
    if which == "eng":
        return a_eng
    lock = ease(lin(t, T_FLY_C, T_ENGINE_C))
    return a_eng * lock + 0.0 * (1 - lock)


def appear(t, t0):
    return eout(lin(t, t0 - 0.15, t0 + 0.35))


def draw_marks(cv, pj, X, r, ang, n, c, a, w=3.0):
    for j in range(n):
        th = ang + j * TAU / n
        p0 = pj(*_axmap("x", X, r * 0.55, th, (0, 0)))
        p1 = pj(*_axmap("x", X, r * 0.92, th, (0, 0)))
        cv.drawLine(*p0, *p1, paint(c, a=a, stroke=w))


def draw_stack(cv, t, k):
    if k <= 0:
        return
    pj = stack_pj(t)
    ae = rot_angle(t, "eng")
    ag = rot_angle(t, "gb")
    hl_fly = win(t, T_FLY - 0.1, T_DISC - 0.2, 0.2, 0.3)
    hl_disc = win(t, T_DISC - 0.1, T_PRESSURE - 0.2, 0.2, 0.3)
    hl_fric = win(t, T_FRIC - 0.1, T_SPLINE, 0.2, 0.3)
    hl_sh = win(t, T_SPLINE - 0.1, T_PRESSURE, 0.2, 0.3)
    hl_pl = win(t, T_PRESSURE - 0.1, T_DISHED, 0.2, 0.3)
    hl_sp = win(t, T_DISHED - 0.1, T_PEDAL, 0.2, 0.3)
    lock = win(t, T_ENGINE_C - 0.1, T_RE + 0.3, 0.2, 0.2)
    a_crank = appear(t, T_CRANK) * 0.9 + 0.1 * appear(t, T_WHAT)
    a_fly = max(appear(t, T_FLY), 0.4 * appear(t, T_WHAT))
    a_disc = max(appear(t, T_DISC), 0.4 * appear(t, T_WHAT))
    a_sh = max(appear(t, T_SPLINE), 0.4 * appear(t, T_WHAT))
    a_pl = max(appear(t, T_PRESSURE), 0.4 * appear(t, T_WHAT))
    a_sp = max(appear(t, T_DISHED), 0.4 * appear(t, T_WHAT))
    cv.saveLayerAlpha(None, int(255 * clamp(k)))
    # ---- engine block stub (far) + crank
    xc = part_x("crank", t)
    epts = pj(np.array([-240, -110, -110, -240]), np.array([-190, -190, 170, 170]), np.zeros(4))
    cv.drawPath(poly_path(epts), paint(hx("#0e1828"), a=0.9))
    cv.drawPath(poly_path(epts), paint(CYAN, a=0.35, stroke=2))
    draw_text(cv, "ENGINE", max(110.0, float(pj(-175, -215, 0)[0])), float(pj(-175, -215, 0)[1]) + 10, font("inter_xb", 22), MUTED, align="center", tracking=3)
    rev(cv, pj, "x", (0, 0), [xc - 40, xc + 40], [26, 26], C_STEEL, alpha=a_crank)
    # ---- flywheel
    xf = part_x("fly", t)
    rev(cv, pj, "x", (0, 0), [xf, xf, xf + 30, xf + 30], [26, R_FLY, R_FLY, 26], hx("#7d8798"), alpha=a_fly,
        edge=mix(STEEL_D, CYAN, hl_fly + lock), glow=hl_fly)
    ring_front(cv, pj, "x", (0, 0), xf + 30, R_FLY - 3, hx("#c5ccd8"), width=2.0, alpha=a_fly)
    # ring-gear teeth
    for j in range(72):
        th = ae + j * TAU / 72
        p0 = pj(*_axmap("x", xf + 30, R_FLY, th, (0, 0)))
        p1 = pj(*_axmap("x", xf + 30, R_FLY + 7, th, (0, 0)))
        cv.drawLine(*p0, *p1, paint(hx("#9aa3b2"), a=a_fly * 0.8, stroke=2))
    draw_marks(cv, pj, xf + 30, R_FLY, ae, 6, YEL, a_fly * 0.9)
    # ---- input shaft (gearbox side), drawn in pieces between parts for correct overlap
    xd = part_x("disc", t)
    xp = part_x("plate", t)
    xs = part_x("spring", t)
    xb = part_x("bearing", t)

    def shaft(x0, x1):
        if x1 > x0:
            rev(cv, pj, "x", (0, 0), [x0, x1], [11, 11], hx("#b5bfcd"), alpha=a_sh,
                edge=mix(hx("#3a4456"), CYAN, hl_sh), glow=hl_sh)
            # spline lines
            for j in range(10):
                th = ag + j * TAU / 10
                p0 = pj(*_axmap("x", x0, 11.5, th, (0, 0)))
                p1 = pj(*_axmap("x", x1, 11.5, th, (0, 0)))
                if (_axmap("x", 0, 1, th, (0, 0))[2] * 1.0) < 0.3:
                    cv.drawLine(*p0, *p1, paint(hx("#5d6879"), a=a_sh * 0.8, stroke=1.6))

    shaft(xf + 30, xd)
    # ---- clutch disc
    hub = [xd - 2, xd + 16]
    rev(cv, pj, "x", (0, 0), [xd, xd, xd + DISC_T, xd + DISC_T], [30, R_DISC, R_DISC, 30],
        mix(C_FRIC, AMBER, hl_fric * 0.5), alpha=a_disc, edge=mix(hx("#6b4a20"), AMBER, hl_disc + hl_fric),
        glow=hl_disc + hl_fric)
    # steel core visible between the two linings
    ring_front(cv, pj, "x", (0, 0), xd + DISC_T / 2, R_DISC + 1, hx("#dfe5ee"), width=3.0, alpha=a_disc)
    # front face: lining ring + steel centre + damper springs + hub
    cf = xd + DISC_T
    inner = ring(pj, "x", (0, 0), cf + 0.2, 66, 48)
    cv.drawPath(poly_path(inner), paint(hx("#9aa4b3"), a=a_disc))
    cv.drawPath(poly_path(inner), paint(hx("#3a4456"), a=a_disc, stroke=1.5))
    for j in range(4):
        th = ag + math.pi / 4 + j * TAU / 4
        c0 = _axmap("x", cf + 1, 46, th, (0, 0))
        p0 = pj(*_axmap("x", cf + 1, 46, th - 0.22, (0, 0)))
        p1 = pj(*_axmap("x", cf + 1, 46, th + 0.22, (0, 0)))
        cv.drawLine(*p0, *p1, paint(hx("#2a3140"), a=a_disc, stroke=11, cap=skia.Paint.kRound_Cap))
        cv.drawLine(*p0, *p1, paint(CYAN, a=a_disc * 0.9, stroke=5, cap=skia.Paint.kRound_Cap))
    for j in range(14):
        th = ag + j * TAU / 14
        p0 = pj(*_axmap("x", cf, 70, th, (0, 0)))
        p1 = pj(*_axmap("x", cf, R_DISC - 2, th, (0, 0)))
        cv.drawLine(*p0, *p1, paint(hx("#7a5426"), a=a_disc * 0.7, stroke=2))
    rev(cv, pj, "x", (0, 0), hub, [22, 22], hx("#c3cad6"), alpha=a_disc)
    draw_marks(cv, pj, cf, R_DISC, ag, 2, YEL, a_disc * 0.9)
    shaft(xd + 16, xp)
    # ---- pressure plate (annulus)
    rev(cv, pj, "x", (0, 0), [xp, xp, xp + 18, xp + 18], [70, R_PLATE, R_PLATE, 70], hx("#8f9aab"), alpha=a_pl,
        edge=mix(STEEL_D, CYAN, hl_pl + lock), glow=hl_pl)
    hole = ring(pj, "x", (0, 0), xp + 18.2, 70, 48)
    cv.drawPath(poly_path(hole), paint(hx("#101826"), a=a_pl))
    draw_marks(cv, pj, xp + 18, R_PLATE, ae, 3, YEL, a_pl * 0.9)
    shaft(xp + 18, xs + 20)
    # ---- diaphragm spring: dished cone, outer edge on the plate, fingers toward the bearing
    rev(cv, pj, "x", (0, 0), [xs, xs + 4, xs + 24], [R_PLATE - 2, 104, 44], C_SPRING, alpha=a_sp,
        edge=mix(hx("#5d6879"), GREEN if t > T_SQUEEZE else CYAN, max(hl_sp, lock)), glow=hl_sp)
    for j in range(18):
        th = ae + j * TAU / 18
        p0 = pj(*_axmap("x", xs + 6, 98, th, (0, 0)))
        p1 = pj(*_axmap("x", xs + 24, 44, th, (0, 0)))
        cv.drawLine(*p0, *p1, paint(hx("#4b5566"), a=a_sp, stroke=2.4))
    # ---- release bearing (introduced later, in the section scene; faint here)
    a_b = 0.25 * appear(t, T_WHAT)
    rev(cv, pj, "x", (0, 0), [xb, xb, xb + 18, xb + 18], [16, 34, 34, 16], hx("#c3cad6"), alpha=a_b)
    shaft(max(xb + 18, xs + 20), 360)
    # ---- gearbox stub (near)
    gpts = pj(np.array([360, 470, 470, 360]), np.array([-120, -120, 130, 130]), np.zeros(4))
    cv.drawPath(poly_path(gpts), paint(hx("#0e1828"), a=0.75 * a_sh))
    cv.drawPath(poly_path(gpts), paint(CYAN, a=0.35 * a_sh, stroke=2))
    gl = pj(415, -175, 0)
    draw_text(cv, "GEARBOX", gl[0], gl[1] + 10, font("inter_xb", 22), MUTED, a=a_sh, align="center", tracking=3)
    cv.restore()

    # ---- labels
    brand.label(cv, t, "FLYWHEEL", tuple(pj(xf + 15, -R_FLY, 0)), (90, 560), CYAN, T_FLY - 0.1, T_NEXT)
    brand.label(cv, t, "CRANKSHAFT", tuple(pj(xc, 20, 0)), (70, 1180), CYAN, T_CRANK - 0.1, T_NEXT)
    brand.label(cv, t, "CLUTCH DISC", tuple(pj(xd + 6, -R_DISC, -40)), (470, 560), AMBER, T_DISC - 0.1, T_SPLINE)
    brand.label(cv, t, "FRICTION LINING", tuple(pj(xd + 6, R_DISC - 10, 40)), (300, 1230), AMBER, T_FRIC - 0.05,
                T_SPLINE + 0.4)
    brand.label(cv, t, "SPLINED SHAFT", tuple(pj(xs + 60, -11, 0)), (600, 1180), CYAN, T_SPLINE - 0.05,
                T_PRESSURE - 0.1)
    brand.label(cv, t, "PRESSURE PLATE", tuple(pj(xp + 9, -R_PLATE, 0)), (60, 520), CYAN, T_PRESSURE - 0.1,
                T_SQUEEZE)
    brand.label(cv, t, "DIAPHRAGM SPRING", tuple(pj(xs + 14, -70, -30)), (60, 590), GREEN, T_DISHED - 0.1,
                T_SQUEEZE)
    fk = win(t, T_FACES - 0.3, T_SPLINE, 0.2, 0.3) * k
    if fk > 0:
        pill(cv, 540, 1320, "LINING ON BOTH FACES", font("inter_xb", 30), INK, border=AMBER, a=fk, align="center",
             tracking=2, dot=AMBER)
    sk = win(t, T_SPLINE - 0.05, T_PRESSURE, 0.2, 0.3) * k
    if sk > 0:
        pill(cv, 540, 1320, "SLIDES ON THE SPLINES", font("inter_xb", 30), INK, border=CYAN, a=sk, align="center",
             tracking=2, dot=CYAN)
    tk = win(t, T_ALWAYS - 0.1, T_DISC - 0.1, 0.2, 0.3) * k
    if tk > 0:
        pill(cv, 540, 1320, "ALWAYS TURNING", font("inter_xb", 30), INK, border=YEL, a=tk, align="center",
             tracking=2, dot=YEL)
    # pedal inset during "foot off the pedal"
    pk = win(t, T_PEDAL - 0.4, T_RE + 0.2, 0.25, 0.3) * k
    draw_pedal(cv, 830, 470, 0.0, pk, hl=win(t, T_PEDAL - 0.3, T_SQUEEZE + 0.3, 0.2, 0.3))
    if pk > 0:
        draw_text(cv, "PEDAL UP", 870, 690, font("inter_xb", 22), GREEN, a=pk, align="center", tracking=3)
    brand.stamp(cv, t, "SQUEEZED", T_SQUEEZE - 0.05, dur=T_ENGINE_C - T_SQUEEZE, center=(540, 1290), color=GREEN,
                bg=hx("#06281a"))
    # engine = gearbox readouts
    if lock > 0:
        e = 1500.0
        speed_bar(cv, 1220, "ENGINE", e, 2200, "RPM · ILLUSTRATIVE", CYAN, lock * k, ang=ae, x0=190, x1=720)
        speed_bar(cv, 1310, "GEARBOX", e * ease(lin(t, T_ENGINE_C - 0.1, T_ONE)), 2200, "RPM", GREEN, lock * k,
                  ang=ag, x0=190, x1=720)
    brand.stamp(cv, t, "TURNING AS ONE", T_ONE - 0.1, dur=T_RE - T_ONE + 0.3, center=(540, 560), color=GREEN,
                bg=hx("#06281a"))


# ================================================================== SECTION (half cross-section)
SX0, SY0, SS = 300.0, 1060.0, 3.6     # screen x of the flywheel face, screen y of the axis, px per unit
FUL = (40.0, 108.0)                   # fulcrum ring (x, r)
O_REL = (-6.0, 16.0)                  # outer edge relative to fulcrum
I_REL = (24.0, -64.0)                 # finger tip relative to fulcrum (|I| = 4 |O|)


def S(x, r):
    return (SX0 + SS * x, SY0 - SS * r)


def poly(pts_xr):
    return np.array([S(x, r) for x, r in pts_xr])


def spring_pts(p):
    """Rigid lever about the fulcrum. Finger travel = TRAVEL_MAX * p toward the flywheel (-x)."""
    al = -TRAVEL_MAX * p / abs(I_REL[1])        # small rotation (rad); dx_tip = 64 * al
    ca, sa = math.cos(al), math.sin(al)

    def rot(v):
        return (FUL[0] + v[0] * ca - v[1] * sa, FUL[1] + v[0] * sa + v[1] * ca)

    return rot(O_REL), rot(I_REL)


def draw_section(cv, t, k, p, show_bearing=1.0, glow_spring=0.0, heat=0.0, hl_gap=0.0, ke=1.0):
    if k <= 0:
        return
    a = k * ke
    cv.saveLayerAlpha(None, int(255 * clamp(a)))
    # axis
    for xx in np.arange(40, 1040, 36):
        cv.drawLine(xx, SY0, xx + 18, SY0, paint(MUTED, a=0.5, stroke=2))
    # crankshaft end + flywheel
    cv.drawPath(poly_path(poly([(-62, 0), (-36, 0), (-36, 34), (-62, 34)])), paint(hx("#5d6879")))
    fly = poly([(-36, 22), (0, 22), (0, 140), (-8, 140), (-8, 150), (-30, 150), (-30, 140), (-36, 140)])
    cv.drawPath(poly_path(fly), paint(hx("#7d8798")))
    cv.drawPath(poly_path(fly), paint(mix(hx("#c5ccd8"), CYAN, 0.3), stroke=2.5))
    for j in range(6):
        y = S(0, 152 - j * 2.0)[1]
        cv.drawLine(S(-30, 0)[0], y, S(-8, 0)[0], y, paint(hx("#5d6879"), stroke=1))
    # input shaft
    shp = poly([(-30, 0), (260, 0), (260, 11), (-30, 11)])
    cv.drawPath(poly_path(shp), paint(hx("#b5bfcd")))
    for xx in np.arange(-26, 30, 5):
        cv.drawLine(*S(xx, 11), *S(xx + 2.5, 11), paint(hx("#4b5566"), stroke=3))
    # clutch disc: lining | steel core | lining, floats in the gap when released
    pf = plate_front(p)
    gap = max(0.0, pf - DISC_T)
    dx0 = gap / 2
    th_ = min(DISC_T, pf)                   # squeezed thickness
    sc = th_ / DISC_T
    l1 = (dx0, dx0 + 4 * sc)
    c1 = (dx0 + 4 * sc, dx0 + 8 * sc)
    l2 = (dx0 + 8 * sc, dx0 + th_)
    core = poly([(c1[0] + 1, 26), (c1[1] - 1, 26), (c1[1] - 1, 122), (c1[0] + 1, 122)])
    cv.drawPath(poly_path(core), paint(hx("#c3cad6")))
    hot = mix(C_FRIC, mix(AMBER, RED, clamp(heat * 1.4 - 0.4)), clamp(heat))
    for (x0, x1) in (l1, l2):
        lp = poly([(x0, 70), (x1, 70), (x1, R_DISC), (x0, R_DISC)])
        cv.drawPath(poly_path(lp), paint(hot))
        cv.drawPath(poly_path(lp), paint(hx("#5a3a14"), stroke=1.5))
        if heat > 0.05:
            cv.drawPath(poly_path(lp), paint(mix(AMBER, RED, heat), a=0.8 * heat, blur=14))
    # disc hub on the splines + damper spring window
    hubp = poly([(dx0 - 2, 11), (dx0 + 16, 11), (dx0 + 16, 30), (dx0 - 2, 30)])
    cv.drawPath(poly_path(hubp), paint(hx("#9aa4b3")))
    cv.drawPath(poly_path(hubp), paint(hx("#3a4456"), stroke=1.5))
    dmp = poly([(c1[0] - 3, 40), (c1[1] + 3, 40), (c1[1] + 3, 56), (c1[0] - 3, 56)])
    cv.drawPath(poly_path(dmp), paint(CYAN, a=0.7))
    # pressure plate (lifts with the spring's outer edge)
    pp = poly([(pf, 70), (pf + 18, 70), (pf + 18, 112), (pf + 22, 112), (pf + 22, 122), (pf + 18, 122),
               (pf + 18, R_PLATE), (pf, R_PLATE)])
    cv.drawPath(poly_path(pp), paint(hx("#8f9aab")))
    cv.drawPath(poly_path(pp), paint(hx("#c5ccd8"), stroke=2.5))
    # cover (bolted to the flywheel) with the fulcrum ring
    cov = poly([(-8, 136), (-8, 146), (50, 146), (50, 104), (46, 104), (46, 140), (-2, 140), (-2, 136)])
    cv.drawPath(poly_path(cov), paint(hx("#1c2636"), a=0.85))
    cv.drawPath(poly_path(cov), paint(hx("#6b7688"), stroke=2))
    cv.drawCircle(*S(*FUL), 2.6 * SS, paint(YEL))
    # diaphragm spring as a rigid lever
    o, i_ = spring_pts(p)
    so, si = S(*o), S(*i_)
    sc_ = mix(C_SPRING, GREEN, glow_spring)
    if glow_spring > 0:
        cv.drawLine(*so, *si, paint(GREEN, a=0.6 * glow_spring, stroke=26, blur=12))
    cv.drawLine(*so, *si, paint(hx("#2a3140"), stroke=20, cap=skia.Paint.kRound_Cap))
    cv.drawLine(*so, *si, paint(sc_, stroke=13, cap=skia.Paint.kRound_Cap))
    # release bearing on its sleeve, touching the finger tips
    if show_bearing > 0:
        bx = i_[0]
        cv.saveLayerAlpha(None, int(255 * clamp(show_bearing)))
        sl = poly([(bx + 2, 11), (bx + 60, 11), (bx + 60, 22), (bx + 2, 22)])
        cv.drawPath(poly_path(sl), paint(hx("#5d6879")))
        brg = poly([(bx + 1, 22), (bx + 20, 22), (bx + 20, i_[1] + 2), (bx + 1, i_[1] + 2)])
        cv.drawPath(poly_path(brg), paint(hx("#c3cad6")))
        cv.drawPath(poly_path(brg), paint(hx("#4b5566"), stroke=2))
        cv.drawCircle(*S(bx + 10, (22 + i_[1]) / 2), 4 * SS, paint(hx("#4b5566"), stroke=2))
        if False:  # fork (not named; hidden)
            fk_ = [S(bx + 32, 22), S(bx + 50, 70), S(bx + 30, 150)]
            cv.drawLine(*fk_[0], *fk_[1], paint(hx("#3a4456"), stroke=10, cap=skia.Paint.kRound_Cap))
            cv.drawLine(*fk_[1], *fk_[2], paint(hx("#3a4456"), stroke=10, cap=skia.Paint.kRound_Cap))
            cv.drawCircle(*fk_[1], 7, paint(hx("#8f9aab")))
        cv.restore()
    # gap highlight
    if hl_gap > 0 and gap > 0.2:
        for (x0, x1) in ((0, dx0), (dx0 + th_, pf)):
            gp = poly([(x0, 72), (x1, 72), (x1, 116), (x0, 116)])
            cv.drawPath(poly_path(gp), paint(YEL, a=0.35 * hl_gap))
            cv.drawPath(poly_path(gp), paint(YEL, a=0.9 * hl_gap, stroke=2))
    cv.restore()


def draw_sec_scene(cv, t, k):
    if k <= 0:
        return
    p = pedal(t)
    ke = 1 - current.ending_k(t)
    gs = win(t, T_OUTRO - 0.2, T_END, 0.3, 0.3) + win(t, T_RE, T_UNDO, 0.3, 0.3)
    hk = heat_k(t)
    hl_gap = win(t, T_BACKS - 0.1, T_FREE + 0.4, 0.2, 0.4)
    draw_section(cv, t, k, p, show_bearing=eout(lin(t, T_RE - 0.1, T_RE + 0.5)), glow_spring=clamp(gs),
                 heat=hk, hl_gap=hl_gap, ke=ke)
    kk = k * ke
    draw_text(cv, "HALF SECTION · MOTION ×3", 280, 470, font("inter_sb", 21), MUTED, a=kk * 0.9, tracking=3)
    # labels
    o, i_ = spring_pts(p)
    brand.label(cv, t, "RELEASE BEARING", S(i_[0] + 18, i_[1] - 4), (640, 960), CYAN, T_BEARING - 0.1, T_PIVOTS)
    brand.label(cv, t, "FINGERS", S(*i_), (640, 830), YEL, T_FINGERS - 0.1, T_BACKS)
    brand.label(cv, t, "PIVOT", S(*FUL), (600, 690), YEL, T_PIVOTS - 0.1, T_TWO)
    brand.label(cv, t, "PRESSURE PLATE", S(plate_front(p) + 9, 96), (640, 760), CYAN, T_BACKS - 0.1, T_ENOUGH)
    brand.label(cv, t, "DISC", S(gap_mm(p) * EXAG / 2 + 6, 100), (60, 470), AMBER, T_FREE - 0.3, T_BITE + 0.3)
    brand.label(cv, t, "FLYWHEEL", S(-18, 146), (60, 470), CYAN, T_RE - 0.05, T_UNDO)
    brand.label(cv, t, "SPRING", S(*o), (560, 560), GREEN, T_RE - 0.05, T_UNDO)
    # pedal inset (top right)
    pk = win(t, T_PEDAL_R - 0.3, T_END, 0.3, 0.3) * ke
    draw_pedal(cv, 820, 420, p, pk, hl=win(t, T_LETS - 0.2, T_END, 0.2, 0.3) + win(t, T_PRESSES - 0.2, T_MM, 0.2, 0.3))
    # rehook
    qk = win(t, T_RE + 0.05, T_KEY + 0.1, 0.25, 0.2) * k
    if qk > 0:
        draw_text(cv, "?", 800, 860, font("inter_blk", 200), YEL, a=qk, align="center", glow=14)
    brand.stamp(cv, t, "WHAT'S THE PEDAL FOR?", T_PEDAL_R - 0.3, dur=T_KEY - T_PEDAL_R + 0.4, center=(540, 1350),
                color=YEL, bg=hx("#2a2405"))
    # lever readout + gap gauge
    lk = win(t, T_LEVER - 0.2, T_FREE + 0.3, 0.2, 0.3) * kk
    if lk > 0:
        trav = TRAVEL_MAX * p / EXAG
        pill(cv, 680, 900, f"FINGERS {trav:.1f} MM", font("inter_xb", 26), INK, border=YEL, a=lk, tracking=2)
        pill(cv, 680, 960, "LEVER 4 : 1", font("inter_xb", 26), INK, border=YEL, a=lk, tracking=2)
    gk = win(t, T_BACKS - 0.2, T_BITE + 0.4, 0.2, 0.3) * kk
    if gk > 0:
        g = gap_mm(p)
        draw_text(cv, f"{g:.1f}", 900, 258, font("inter_blk", 64), INK, a=gk, align="right")
        draw_text(cv, "MM GAP · PLATE LIFT", 900, 292, font("inter_sb", 22), MUTED, a=gk, align="right", tracking=3)
    brand.stamp(cv, t, "ABOUT 2 MM", T_TWO - 0.05, dur=T_ENOUGH - T_TWO + 0.2, center=(540, 1350))
    brand.stamp(cv, t, "DISC SPINS FREE", T_FREE - 0.35, dur=T_BITE - T_FREE + 0.5, center=(540, 1350),
                color=CYAN, bg=hx("#06202a"))
    # speeds (key + bite)
    sk = win(t, T_ENOUGH - 0.3, T_OUTRO + 0.3, 0.3, 0.3) * kk
    if sk > 0:
        g = g_speed(t)
        ae = 1.4 * t
        speed_bar(cv, 1140, "ENGINE SIDE", E_SEC, 2200, "RPM · ILLUSTRATIVE", CYAN, sk, ang=ae, x0=190, x1=700)
        speed_bar(cv, 1230, "DISC + GEARBOX", g, 2200, "RPM", GREEN, sk, ang=None, x0=190, x1=700)
        mini_spin(cv, 118, 1230, 30, _gang(t), GREEN, sk)
    # bite
    bk = win(t, T_HALF - 0.2, T_WEARS + 0.4, 0.2, 0.3) * kk
    if bk > 0:
        pill(cv, 680, 900, f"SLIP {int(round((E_SEC - g_speed(t)) / 10) * 10):,} RPM", font("inter_xb", 26), INK,
             border=AMBER, a=bk, tracking=2, dot=AMBER)
        pill(cv, 680, 960, "SLIP = HEAT", font("inter_xb", 26), INK, border=RED, a=bk * clamp(hk * 2), tracking=2,
             dot=RED)
    brand.stamp(cv, t, "BITE POINT", T_BITEW - 0.1, dur=T_HEAT - T_BITEW + 0.2, center=(540, 1350), color=AMBER,
                bg=hx("#2a1d05"))
    brand.stamp(cv, t, "WEAR", T_WEARS - 0.1, dur=T_OUTRO - T_WEARS + 0.1, center=(540, 1350))
    # outro
    rk = eback(lin(t, T_HOLDS - 0.25, T_HOLDS + 0.1)) * kk
    if rk > 0:
        pill(cv, 540, 1350, "SPRING: CLAMPED BY DEFAULT", font("inter_xb", 28), INK, border=GREEN, a=clamp(rk),
             align="center", tracking=2, dot=GREEN)


_GANG = None


def _gang(t):
    global _GANG
    if _GANG is None:
        ts = _TS
        ang = np.concatenate([[0], np.cumsum(_GS[1:] / E_SEC * 1.4 / 120)])
        _GANG = ang
    if t < _TS[0]:
        return 1.4 * t
    return float(np.interp(t, _TS, _GANG)) + 1.4 * _TS[0]


# ================================================================== header
def draw_header(cv, t):
    k = win(t, T_WHAT + 0.2, T_END, 0.3, 0.3)
    if k <= 0:
        return
    sec = [(T_WHAT, "THE CLUTCH", RED), (T_PARTS, "ENGINE SIDE", CYAN), (T_DISC, "THE DISC", AMBER),
           (T_PRESSURE, "THE CLAMP", GREEN), (T_RE, "THE PEDAL", YEL), (T_KEY, "RELEASED", RED),
           (T_BITE, "BITE POINT", AMBER), (T_OUTRO, "THE CLUTCH", RED)]
    txt, c = "THE CLUTCH", RED
    for ts, s, cc in sec:
        if t >= ts - 0.1:
            txt, c = s, cc
    brand.status_pill(cv, k, txt, c)
    if t < T_RE - 0.2:
        brand.note(cv, "ILLUSTRATION · ANIMATION SLOWED", 0.9 * k, dy=-40)


# ================================================================== draw
def draw(cv, t):
    draw_hook(cv, t, scene_k(t, S_HOOK, 0.0, 0.35))
    draw_stack(cv, t, scene_k(t, S_STACK))
    draw_sec_scene(cv, t, scene_k(t, S_SEC))
    draw_header(cv, t)


# ================================================================== sound (synthesized here; ElevenLabs paused)
SR = 48000
SFX_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sfx")


def _lp(x, fc):
    from scipy import signal
    b, a = signal.butter(2, fc / (SR / 2))
    return signal.lfilter(b, a, x)


def _norm(x, pk=0.9):
    x = np.asarray(x, np.float64)
    x = x / (np.abs(x).max() + 1e-9) * pk
    n = int(0.03 * SR)
    x[:n] *= np.linspace(0, 1, n)
    x[-n:] *= np.linspace(1, 0, n)
    return x.astype(np.float32)


def _engine(dur, rpm_fn, seed=7):
    """Inline-four hum: two soft firing pulses per crank turn, low-passed."""
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    tt = np.arange(n) / SR
    rpm = rpm_fn(tt)
    fr = rpm * 2 / 60.0
    ph = np.cumsum(fr) / SR
    frr = ph % 1.0
    idx = np.floor(ph).astype(int)
    amp = 0.85 + 0.15 * rng.standard_normal(idx.max() + 2)[idx]
    x = np.sin(np.pi * np.clip(frr / 0.6, 0, 1)) ** 2 * amp
    noise = rng.standard_normal(n)
    x = _lp(x, 500) * 1.2 + _lp(noise * x, 300) * 0.35
    x = x - _lp(x, 35)
    env = np.minimum(1, tt / 0.1) * np.minimum(1, (dur - tt) / 0.4)
    return _norm(np.tanh(1.3 * x) * env, 0.8)


def _rub(dur):
    """Friction rub for the bite point: band-passed noise with a slight squeal."""
    rng = np.random.default_rng(4)
    n = int(dur * SR)
    tt = np.arange(n) / SR
    x = _lp(rng.standard_normal(n), 1800) - _lp(rng.standard_normal(n), 200) * 0.3
    x += 0.15 * np.sin(TAU * 820 * tt + 0.3 * np.sin(TAU * 5 * tt))
    env = np.sin(np.pi * np.clip(tt / dur, 0, 1)) ** 1.5
    return _norm(x * env, 0.7)


def _hook_rpm_arr(tt):
    g = np.linspace(0, tt[-1] + 0.01, 400)
    return np.interp(tt, g, np.array([engine_rpm_hook(x) for x in g]))


def _make_sfx():
    import soundfile as sf
    os.makedirs(SFX_DIR, exist_ok=True)
    clips = {
        "hatch_stop": _engine(T_WHAT + 0.4, _hook_rpm_arr, seed=3),
        "idle_hum": _engine(T_TOTAL - T_WHAT, lambda tt: 900 + 0 * tt, seed=5),
        "clutch_rub": _rub(T_BITEW - T_HALF + 1.0),
    }
    for name, x in clips.items():
        sf.write(os.path.join(SFX_DIR, f"{name}.wav"), x, SR)


BEAT_ANCHOR = T_BACKS
MUSIC_START = T_WHAT


def sound():
    _make_sfx()
    sfx = [(0.0, "hatch_stop", 0.5), (T_WHAT - 0.1, "idle_hum", 0.12),
           (T_PRESS + 0.05, "clunk", 0.3), (T_APART - 0.25, "impact", 0.4), (T_HOOK_OUT - 0.1, "whoosh_big", 0.4),
           (T_FLY - 0.1, "whoosh_up", 0.3), (T_BOLT, "clunk", 0.3), (T_DISC - 0.1, "tick", 0.3),
           (T_SPLINE, "tick", 0.3), (T_PRESSURE - 0.1, "tick", 0.3), (T_DISHED, "tick", 0.3),
           (T_SQUEEZE + 0.3, "clunk", 0.45), (T_ONE - 0.1, "impact", 0.35), (T_RE - 0.15, "whoosh_down", 0.3),
           (T_PEDAL_R - 0.3, "impact", 0.3), (T_PRESSES, "ratchet", 0.2), (T_PIVOTS, "tick", 0.3),
           (T_TWO - 0.05, "impact", 0.4), (T_FREE - 0.35, "whoosh_up", 0.3), (T_HALF - 0.4, "clutch_rub", 0.35),
           (T_BITEW - 0.1, "impact", 0.35), (T_HOLDS - 0.2, "clunk", 0.35)]
    return {"build": (T_RE, T_BACKS), "drop": (T_BACKS, T_OUTRO - 0.05), "sfx": sfx, "music_gain": 0.55}
