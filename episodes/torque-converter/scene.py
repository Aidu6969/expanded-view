"""How a torque converter actually works: visuals + sound plan. Every cue is tied to a narration word via F(line, word).

Scenes
  HOOK  (hook)        Driver's-seat POV at dusk: car ahead with brake lights on and an idling exhaust, our dash with
                      an idling tach (needle jitter) and the P R N D selector sliding into D. "WHY NO STALL?".
  WHAT  (what)        The dash zooms away; ENGINE block on the left, GEARBOX -> WHEELS on the right, a "?" between.
  SECTION (parts ..)  Flat HALF-SECTION of the converter about its axis (upper half + mirror), built as named:
                      housing (front cover bolted to the flexplate, shell = impeller), fluid, impeller fins (cyan),
                      turbine fins (red) splined to the gearbox input shaft, the gap between them, stator wedge
                      (yellow) on a one-way clutch on the fixed stator support, lock-up clutch on the front cover.
                      Fluid particles circulate round the torus (out through the impeller, across, in through the
                      turbine, back through the stator) at a speed set by the SLIP (impeller rpm - turbine rpm).
                      Top tiles: ENGINE/IMPELLER rpm and TURBINE/GEARBOX rpm with spinning fin icons (slowed).
  KEY  (key)          Tug-of-war bar: FLUID PUSH on the turbine vs BRAKE HOLD. Idle: push is small, brake wins,
                      turbine 0 rpm while the engine churns. Gas: engine rpm climbs, push passes the hold, car moves.
  STRIP (stator..)    The section moves up; an UNROLLED BLADE STRIP at the stator radius: TURBINE row (moving slowly),
                      STATOR row (locked), IMPELLER row (fast). The jet leaving the turbine points backwards
                      (against rotation) until the stator turns it around into the impeller's direction. At speed
                      the turbine catches up, the jet swings forward, hits the back of the stator blades and the
                      stator freewheels; torque ratio falls to 1.
  LOCKUP (lockup)     The lock-up clutch plate on the turbine clamps the front cover; both tiles read the same rpm.
Kinematics: absolute jet leaving the turbine = blade-relative exit (backwards) + turbine blade speed, so its direction
follows the speed ratio. Torque ratio (illustrative) 2.1 at stall falling to 1.0 at the coupling point (SR 0.88).
Audio synthesized here (idle engine note following the rpm curve, fluid churn following the slip).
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
T_DRIVE = F("hook", "drive,")
T_RUNNING = F("hook", "running,")
T_MOVING_H = F("hook", "moving.")
T_STALL = F("hook", "stall?")
T_WHAT = L("what")["start"]
T_REALLY = F("what", "really")
T_ENGINE_W = F("what", "engine")
T_WHEELS_W = F("what", "wheels.")
T_PARTS = L("parts")["start"]
T_ENGINE_P = F("parts", "engine")
T_SPINS = F("parts", "spins")
T_SEALED = F("parts", "sealed")
T_DRUM = F("parts", "drum")
T_FLUID_P = F("parts", "fluid.")
T_FINS = F("parts", "fins")
T_IMPELLER = F("parts", "impeller,")
T_FLING = F("parts", "fling")
T_OUTWARD = F("parts", "outward,")
T_FAN = F("parts", "fan.")
T_TURB_L = L("turbine")["start"]
T_SLAMS = F("turbine", "slams")
T_TURBINE = F("turbine", "turbine,")
T_GEARBOX = F("turbine", "gearbox.")
T_NEVER = F("turbine", "never")
T_TOUCH = F("turbine", "touch.")
T_KEY = L("key")["start"]
T_IDLE = F("key", "idle,")
T_SLOWLY = F("key", "slowly,")
T_NUDGES = F("key", "nudges")
T_BRAKE = F("key", "brake")
T_HOLDS = F("key", "holds")
T_CHURN = F("key", "churning.")
T_PRESS = F("key", "press")
T_PUSH = F("key", "push")
T_MOVE = F("key", "move")
T_RE = L("rehook")["start"]
T_TWISTS = F("rehook", "twists")
T_HARDER = F("rehook", "harder")
T_HOW = F("rehook", "how?")
T_STAT_L = L("stator")["start"]
T_LEAVING = F("stator", "leaving")
T_BACKWARDS = F("stator", "backwards,")
T_AGAINST = F("stator", "against")
T_THIRD = F("stator", "third")
T_MIDDLE = F("stator", "middle,")
T_STATOR = F("stator", "stator,")
T_TURNS = F("stator", "turns")
T_AROUND = F("stator", "around,")
T_ADDS = F("stator", "adds")
T_RES_L = L("result")["start"]
T_DOUBLE = F("result", "double")
T_LAUNCH = F("result", "launch.")
T_ATSPEED = F("result", "speed,")
T_FREE = F("result", "freewheels,")
T_TOGETHER = F("result", "together.")
T_LOCK_L = L("lockup")["start"]
T_LOCKUP = F("lockup", "lock")
T_LOCKS = F("lockup", "locks")
T_HALVES = F("lockup", "halves,")
T_SLIP = F("lockup", "slip.")
T_NOTHING = F("lockup", "nothing")
T_OUTRO = L("outro")["start"]


def appear(t, t0):
    return eout(lin(t, t0 - 0.15, t0 + 0.35))


C_STEEL = hx("#aab4c3")
C_DARK = hx("#2a3242")
C_FLUID = AMBER
C_IMP = CYAN
C_TUR = RED
C_STAT = YEL
C_LINING = hx("#8a6a4a")
ORANGE = hx("#ff6a2a")


# ================================================================== kinematics (rpm, illustrative)
def rpm_engine(t):
    e = 750 + 14 * math.sin(t * 6.3) + 8 * math.sin(t * 15.1)
    e += (1900 - 750) * ease(lin(t, T_PRESS, T_PUSH + 0.6))
    e += 200 * ease(lin(t, T_ATSPEED - 0.2, T_FREE + 0.3))
    e -= 100 * ease(lin(t, T_LOCKS - 0.1, T_HALVES + 0.4))
    if t > T_PRESS:
        e -= (14 * math.sin(t * 6.3) + 8 * math.sin(t * 15.1)) * clamp((t - T_PRESS) * 2)
    return e


def rpm_turbine(t):
    v = 300 * ease(lin(t, T_MOVE - 0.3, T_RE + 0.6))
    v += 60 * ease(lin(t, T_RE + 0.6, T_RES_L))
    target = 0.9 * 2100
    v += (target - 360) * ease(lin(t, T_ATSPEED - 0.2, T_FREE + 0.2))
    e = rpm_engine(t)
    lk = ease(lin(t, T_LOCKS - 0.1, T_HALVES + 0.4))
    return v + (e - v) * lk


def speed_ratio(t):
    return rpm_turbine(t) / max(1.0, rpm_engine(t))


SR_COUPLE = 0.88


def torque_ratio(t):
    return 2.1 - 1.1 * clamp(speed_ratio(t) / SR_COUPLE)


def slip_k(t):
    """Circulation strength 0..1 (impeller minus turbine)."""
    return max(0.0, rpm_engine(t) - rpm_turbine(t)) / 1900.0


def stator_speed(t):
    """Stator blade speed in the strip (fraction of the impeller's): 0 while locked, then forward."""
    return 0.85 * clamp((speed_ratio(t) - 0.8) / 0.1)


_TS = np.arange(0, T_TOTAL + 1.0, 1 / 120)
_E = np.array([rpm_engine(x) for x in _TS])
_T = np.array([rpm_turbine(x) for x in _TS])
_C = np.array([slip_k(x) for x in _TS])
_ST = np.array([stator_speed(x) * rpm_engine(x) for x in _TS])


def _cum(v):
    return np.concatenate([[0], np.cumsum((v[1:] + v[:-1]) / 2 * np.diff(_TS))])


SPIN = TAU / 60 * 0.028        # slowed: rpm -> rad/s on screen
_AE, _AT, _AS = _cum(_E) * SPIN, _cum(_T) * SPIN, _cum(_ST) * SPIN
_LK = np.array([ease(lin(x, T_LOCKS - 0.1, T_LOCKS + 0.35)) for x in _TS])
_AC = _cum((0.25 + 3.4 * _C) * (1 - _LK))    # circulation phase (rad)


def ang_e(t):
    return float(np.interp(t, _TS, _AE))


def ang_t(t):
    return float(np.interp(t, _TS, _AT))


def ang_s(t):
    return float(np.interp(t, _TS, _AS))


def circ_phase(t):
    return float(np.interp(t, _TS, _AC))


# ================================================================== HOOK: driver's-seat POV
HORIZON = 760
DASH_Y = 980


def sel_pos(t):
    """Selector highlight index (0=P .. 3=D): slides N -> D at the start."""
    return 2 + ease(lin(t, 0.15, T_DRIVE + 0.1))


def draw_hook(cv, t, k):
    if k <= 0:
        return
    zoom = ease(lin(t, T_WHAT - 0.1, T_REALLY + 0.4))
    cv.saveLayerAlpha(None, int(255 * k))
    cv.save()
    sway = 3 * math.sin(t * 1.7)
    cv.translate(0, sway)
    if zoom > 0:
        cv.translate(540, 1250)
        cv.scale(1 + 1.6 * zoom, 1 + 1.6 * zoom)
        cv.translate(-540, -1250)
    look.night_sky(cv, horizon=HORIZON, glow=hx("#ff7a3d"), glow_a=0.45, seed=5, stars=60, t=t)
    # road in perspective
    road = np.array([[500, HORIZON], [580, HORIZON], [1180, DASH_Y + 40], [-100, DASH_Y + 40]], float)
    cv.drawPath(poly_path(road), paint(hx("#121823")))
    for j in range(8):
        f0 = ((j + t * 0.0) / 8.0)
        y0 = HORIZON + (DASH_Y - HORIZON) * f0 ** 2
        y1 = HORIZON + (DASH_Y - HORIZON) * (f0 + 0.05) ** 2
        w0 = 2 + 10 * f0
        cv.drawLine(540, y0, 540, y1, paint(hx("#d9d2b8"), a=0.35, stroke=w0))
    # roadside lamps
    for x, y, r in ((150, 690, 6), (930, 700, 6), (300, 730, 4), (780, 735, 4)):
        cv.drawLine(x, y, x, HORIZON + (y - 680) * 3, paint(hx("#1c2432"), stroke=4))
        look.bloom(cv, x, y, r, hx("#ffd99a"), a=0.6)
    # car ahead (rear view, no badges)
    cx, by = 540, 870
    look.soft_shadow(cv, cx, by + 6, 430, 26, a=0.7)
    body = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(cx - 200, by - 170, cx + 200, by - 10), 34, 34)
    cv.drawRRect(body, paint(hx("#2c3a4e")))
    cv.drawRRect(body, paint(hx("#5d7290"), stroke=2.5))
    roof = np.array([[cx - 150, by - 168], [cx - 120, by - 250], [cx + 120, by - 250], [cx + 150, by - 168]], float)
    cv.drawPath(poly_path(roof), paint(hx("#23303f")))
    win_ = np.array([[cx - 132, by - 172], [cx - 108, by - 238], [cx + 108, by - 238], [cx + 132, by - 172]], float)
    gp = skia.Paint(AntiAlias=True)
    gp.setShader(lin_grad((cx, by - 238), (cx, by - 172), [hx("#7d98bf"), hx("#1a2638")]))
    cv.drawPath(poly_path(win_), gp)
    for sx in (-1, 1):
        cv.drawRect(skia.Rect.MakeXYWH(cx + sx * 175 - 22, by - 3, 44, 38), paint(hx("#0b0e13")))
        look.bloom(cv, cx + sx * 160, by - 110, 15, RED, a=0.95)
        cv.drawRect(skia.Rect.MakeXYWH(cx + sx * 160 - 26, by - 122, 52, 24), paint(RED, a=0.55))
    look.bloom(cv, cx, by - 244, 6, RED, a=0.9)
    cv.drawRect(skia.Rect.MakeXYWH(cx - 60, by - 90, 120, 40), paint(hx("#d9dde4"), a=0.25))
    look.wet_reflection(cv, cx - 160, by + 30, by + 120, 36, RED, a=0.25)
    look.wet_reflection(cv, cx + 160, by + 30, by + 120, 36, RED, a=0.25)
    # idling exhaust puffs
    for j in range(6):
        age = (t - j * 0.45) % 2.7
        look.puff(cv, cx - 120, by + 10, age, life=2.4, size=22, a=0.35, drift=(-70, -60))
    # our dashboard
    dash = skia.Path()
    dash.moveTo(-20, DASH_Y + 60)
    dash.quadTo(540, DASH_Y - 70, 1100, DASH_Y + 60)
    dash.lineTo(1100, H)
    dash.lineTo(-20, H)
    dash.close()
    dp = skia.Paint(AntiAlias=True)
    dp.setShader(lin_grad((0, DASH_Y - 20), (0, H), [hx("#141a24"), hx("#07090d")]))
    cv.drawPath(dash, dp)
    cv.drawPath(dash, paint(hx("#2a3446"), stroke=3))
    rpm = rpm_engine(t)
    brand.gauge(cv, 540, 1150, 185, rpm, vmax=8000, redline=6500, label="x1000 r/min", unit="RPM · IDLE")
    # selector P R N D
    f = font("inter_blk", 46)
    ys = [1040, 1110, 1180, 1250]
    p = sel_pos(t)
    hyp = np.interp(p, [0, 1, 2, 3], ys)
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(870 - 38, hyp - 52, 76, 70), 16, 16)
    lit = clamp(p - 2.0)
    cv.drawRRect(rr, paint(RED, a=0.4 * lit, blur=12))
    cv.drawRRect(rr, paint(mix(hx("#1a2130"), hx("#3a0b0b"), lit)))
    cv.drawRRect(rr, paint(mix(MUTED, RED, lit), stroke=3))
    for i, s in enumerate("PRND"):
        on = 1 - clamp(abs(p - i))
        draw_text(cv, s, 870, ys[i], f, mix(hx("#4a5366"), INK, on), align="center")
    cv.restore()
    look.vignette(cv, 0.35)
    cv.restore()
    kk = k * (1 - zoom)
    if kk > 0:
        draw_text(cv, "ILLUSTRATION", 70, 1330, font("inter_sb", 19), MUTED, a=0.9 * kk, tracking=2)
    fk = win(t, T_RUNNING - 0.1, T_WHAT + 0.2, 0.25, 0.3) * kk
    if fk > 0:
        pill(cv, 70, 960, "ENGINE: RUNNING", font("inter_xb", 28), INK, border=GREEN, a=fk, tracking=2, dot=GREEN)
    mk = win(t, T_MOVING_H - 0.1, T_WHAT + 0.2, 0.25, 0.3) * kk
    if mk > 0:
        pill(cv, 940, 960, "WHEELS: 0 MPH", font("inter_xb", 28), INK, border=RED, a=mk, tracking=2, dot=RED,
             align="right")
    brand.stamp(cv, t, "WHY NO STALL?", T_STALL - 0.05, dur=T_WHAT - T_STALL + 0.4, center=(540, 560))


# ================================================================== SECTION geometry (local px; y = -r, axis at 0)
R0 = 150.0          # torus centre radius
RC, RB = 34.0, 84.0  # blade core / blade tip around the torus centre
RSH = 92.0          # shell radius
GAPU = 4.0          # half-gap between impeller and turbine at the split line
U_COVER = -124.0
U_FLEX = -138.0
U_ENG0, U_ENG1 = -330.0, -252.0
U_GB0, U_GB1 = 240.0, 330.0
LOOP_R = 60.0


def tp(th_deg, rad, du=0.0):
    th = math.radians(th_deg)
    return np.array([du + rad * math.cos(th), -(R0 + rad * math.sin(th))])


def sector(th0, th1, r0, r1, du, n=40):
    ths = np.linspace(th0, th1, n)
    outer = np.array([tp(x, r1, du) for x in ths])
    inner = np.array([tp(x, r0, du) for x in ths[::-1]])
    return np.vstack([outer, inner])


def arc_pts(th0, th1, rad, du, n=50):
    return np.array([tp(x, rad, du) for x in np.linspace(th0, th1, n)])


IMP_TH = (-55.0, 90.0)
TUR_TH = (90.0, 235.0)
STA_TH = (241.0, 299.0)


def section_view(t):
    """(cx, cy, s): big and central for parts/key, smaller and higher once the strip arrives."""
    k = ease(lin(t, T_STAT_L - 0.35, T_LEAVING + 0.3))
    k2 = ease(lin(t, T_LOCK_L - 0.3, T_LOCKUP + 0.2))
    k = k * (1 - k2)
    cx = 540
    cy = 870 + (715 - 870) * k
    s = 1.2 + (0.9 - 1.2) * k
    if k2 > 0:
        cy = 715 + (820 - 715) * k2
        s = 0.9 + (1.05 - 0.9) * k2
    return cx, cy, s


def to_screen(t, u, y):
    cx, cy, s = section_view(t)
    return (cx + s * u, cy + s * y)


def lock_shift(t):
    return -4.0 * ease(lin(t, T_LOCKS - 0.1, T_LOCKS + 0.35))


def draw_half(cv, t, st, mirror):
    """One half of the section (upper; lower drawn with a y-flip)."""
    a_h, a_fl, a_imp, a_tur, a_sta = st["housing"], st["fluid"], st["imp"], st["tur"], st["sta"]
    # fluid fill
    if a_fl > 0:
        ring = sector(0, 360, RC - 4, RSH - 4, 0.0, n=90)
        cv.drawPath(poly_path(ring), paint(C_FLUID, a=0.16 * a_fl))
        gap = skia.Rect.MakeLTRB(U_COVER + 4, -(R0 + RSH + 6), -RSH - 4, -(R0 - 40))
        cv.drawRect(gap, paint(C_FLUID, a=0.10 * a_fl))
    # impeller blades (fins between core and shell, attached to the housing shell)
    if a_imp > 0:
        hl = st["hl_imp"]
        sec = sector(IMP_TH[0], IMP_TH[1], RC, RB, GAPU)
        cv.drawPath(poly_path(sec), paint(mix(shade(C_IMP, 0.35), C_IMP, 0.35 + 0.5 * hl), a=0.85 * a_imp))
        if hl > 0:
            cv.drawPath(poly_path(sec), paint(C_IMP, a=0.45 * hl * a_imp, blur=10))
        cv.drawPath(poly_path(sec), paint(C_IMP, a=a_imp, stroke=2.5))
        for th in (-30, 10, 50):
            p0, p1 = tp(th, RC + 4, GAPU), tp(th, RB - 2, GAPU)
            cv.drawLine(*p0, *p1, paint(shade(C_IMP, 0.5), a=0.8 * a_imp, stroke=2))
        # core ring piece
        cv.drawPath(poly_path(arc_pts(IMP_TH[0], IMP_TH[1], RC, GAPU), close=False),
                    paint(C_STEEL, a=a_imp, stroke=5))
    if a_tur > 0:
        hl = st["hl_tur"]
        sec = sector(TUR_TH[0], TUR_TH[1], RC, RB, -GAPU)
        cv.drawPath(poly_path(sec), paint(mix(shade(C_TUR, 0.35), C_TUR, 0.3 + 0.5 * hl), a=0.85 * a_tur))
        if hl > 0:
            cv.drawPath(poly_path(sec), paint(C_TUR, a=0.45 * hl * a_tur, blur=10))
        cv.drawPath(poly_path(sec), paint(C_TUR, a=a_tur, stroke=2.5))
        for th in (130, 170, 210):
            p0, p1 = tp(th, RC + 4, -GAPU), tp(th, RB - 2, -GAPU)
            cv.drawLine(*p0, *p1, paint(shade(C_TUR, 0.5), a=0.8 * a_tur, stroke=2))
        cv.drawPath(poly_path(arc_pts(TUR_TH[0], TUR_TH[1], RC, -GAPU), close=False),
                    paint(C_STEEL, a=a_tur, stroke=5))
        # turbine shell + hub (splined to the input shaft)
        sh = arc_pts(TUR_TH[0], TUR_TH[1], RSH - 4, -GAPU)
        e = sh[-1]
        pth = poly_path(np.vstack([sh, [[-62, -44]], [[-62, -24]]]), close=False)
        cv.drawPath(pth, paint(mix(hx("#c9d1dc"), C_TUR, 0.35 + 0.4 * hl), a=a_tur, stroke=7,
                               join=skia.Paint.kRound_Join))
        hub = skia.Rect.MakeLTRB(-80, -42, -46, -22)
        cv.drawRect(hub, paint(mix(C_STEEL, C_TUR, 0.3), a=a_tur))
        cv.drawRect(hub, paint(C_TUR, a=a_tur, stroke=2))
        # lock-up clutch plate (on the turbine) + friction lining
        ls = lock_shift(t)
        lk = st["lock"]
        cv.drawLine(-104 + ls, -(R0 - 34), -104 + ls, -(R0 + 76), paint(mix(C_STEEL, C_TUR, 0.4), a=a_tur, stroke=6))
        cv.drawLine(-104 + ls, -(R0 - 34), -96, -(R0 - 34), paint(mix(C_STEEL, C_TUR, 0.4), a=a_tur, stroke=4))
        lc = mix(C_LINING, RED, lk)
        cv.drawLine(-110.5 + ls, -(R0 + 14), -110.5 + ls, -(R0 + 70), paint(lc, a=a_tur, stroke=5))
        if lk > 0:
            cv.drawLine(-110.5 + ls, -(R0 + 14), -110.5 + ls, -(R0 + 70), paint(RED, a=0.6 * lk * a_tur, stroke=12,
                                                                                blur=6))
    # stator wedge + one-way clutch + fixed support
    if a_sta > 0:
        hl = st["hl_sta"]
        sec = sector(STA_TH[0], STA_TH[1], RC + 2, RB - 2, 0.0)
        cv.drawPath(poly_path(sec), paint(mix(shade(C_STAT, 0.35), C_STAT, 0.3 + 0.5 * hl), a=0.9 * a_sta))
        if hl > 0:
            cv.drawPath(poly_path(sec), paint(C_STAT, a=0.45 * hl * a_sta, blur=10))
        cv.drawPath(poly_path(sec), paint(C_STAT, a=a_sta, stroke=2.5))
        # stator hub down to the one-way clutch
        cv.drawRect(skia.Rect.MakeLTRB(-14, -(R0 - RB + 2), 14, -60), paint(mix(C_STEEL, C_STAT, 0.25), a=a_sta))
        owc = skia.Rect.MakeLTRB(-16, -60, 16, -44)
        cv.drawRect(owc, paint(hx("#20262f"), a=a_sta))
        cv.drawRect(owc, paint(mix(C_STEEL, C_STAT, st["hl_owc"]), a=a_sta, stroke=2))
        for j in range(3):
            cv.drawCircle(-9 + 9 * j, -52, 3.2, paint(mix(C_STEEL, C_STAT, st["hl_owc"]), a=a_sta))
    # housing: front cover + outer shell (= impeller shell) + pump hub, bolted to the flexplate
    if a_h > 0:
        hl = st["hl_h"]
        c = mix(hx("#c9d1dc"), C_IMP, 0.25 + 0.55 * hl)
        sh = arc_pts(90, IMP_TH[0] - 3, RSH, GAPU)
        pts = np.vstack([[[U_COVER, -40]], [[U_COVER, -228]], [[U_COVER + 18, -(R0 + RSH)]], sh, [[62, -54]],
                         [[150, -54]]])
        pth = poly_path(pts, close=False)
        if hl > 0:
            cv.drawPath(pth, paint(C_IMP, a=0.5 * hl * a_h, stroke=20, blur=8, join=skia.Paint.kRound_Join))
        cv.drawPath(pth, paint(c, a=a_h, stroke=9, join=skia.Paint.kRound_Join))
        cv.drawLine(62, -44, 150, -44, paint(c, a=a_h, stroke=5))
        # bolts to the flexplate
        cv.drawRect(skia.Rect.MakeLTRB(U_FLEX - 2, -238, U_COVER - 3, -224), paint(C_STEEL, a=a_h))
        cv.drawLine(U_FLEX, -4, U_FLEX, -262, paint(hx("#8a96a8"), a=a_h, stroke=5))


def draw_shafts(cv, t, st):
    """Shafts that cross the axis: crank (engine), input shaft (turbine -> gearbox), stator support (fixed)."""
    a_e, a_gb = st["eng"], st["gb"]
    if a_e > 0:
        hl = st["hl_e"]
        eng = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(U_ENG0, -160, U_ENG1, 160), 22, 22)
        cv.drawRRect(eng, paint(hx("#18202d"), a=a_e))
        cv.drawRRect(eng, paint(mix(hx("#5d6879"), C_IMP, hl), a=a_e, stroke=3))
        for j in range(4):
            y = -112 + j * 75
            cv.drawRect(skia.Rect.MakeLTRB(U_ENG0 + 18, y, U_ENG1 - 18, y + 34), paint(hx("#232d3d"), a=a_e))
        crank = skia.Rect.MakeLTRB(U_ENG1, -24, U_FLEX, 24)
        cv.drawRect(crank, paint(mix(C_STEEL, C_IMP, 0.3 * hl), a=a_e))
        cv.drawRect(crank, paint(hx("#3a4456"), a=a_e, stroke=2))
        # rotation stripes on the crank (turn with the engine)
        ph = (ang_e(t) * 30) % 40
        for j in range(-1, 6):
            x = U_ENG1 + ph + j * 40
            if U_ENG1 < x < U_FLEX - 4:
                cv.drawLine(x, -22, x + 10, 22, paint(hx("#5d6879"), a=a_e, stroke=3))
    if a_gb > 0:
        hl = st["hl_gb"]
        gb = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(U_GB0, -130, U_GB1, 130), 22, 22)
        cv.drawRRect(gb, paint(hx("#18202d"), a=a_gb))
        cv.drawRRect(gb, paint(mix(hx("#5d6879"), C_TUR, hl), a=a_gb, stroke=3))
        for j in range(3):
            cx = U_GB0 + 52
            cy = -70 + j * 70
            cv.drawCircle(cx, cy, 24, paint(hx("#232d3d"), a=a_gb))
            cv.drawCircle(cx, cy, 24, paint(hx("#3a4456"), a=a_gb, stroke=2))
    a_tur, a_sta = st["tur"], st["sta"]
    if a_tur > 0:
        hl = st["hl_tur"] + st["hl_gb"]
        r = skia.Rect.MakeLTRB(-80, -20, U_GB0 + 6, 20)
        cv.drawRect(r, paint(mix(C_STEEL, C_TUR, 0.25 + 0.4 * clamp(hl)), a=a_tur))
        cv.drawRect(r, paint(hx("#3a4456"), a=a_tur, stroke=2))
        ph = (ang_t(t) * 30) % 40
        for j in range(-1, 12):
            x = -70 + ph + j * 40
            if -78 < x < U_GB0 - 8:
                cv.drawLine(x, -18, x + 10, 18, paint(shade(C_TUR, 0.6), a=0.8 * a_tur, stroke=3))
    if a_sta > 0:
        for sg in (-1, 1):
            r = skia.Rect.MakeLTRB(-16, -40 if sg < 0 else 26, U_GB0 + 6, -26 if sg < 0 else 40)
            cv.drawRect(r, paint(hx("#3b4352"), a=a_sta))
            for j in range(0, 30):
                x = -10 + j * 10
                if x < U_GB0:
                    y0, y1 = (r.top(), r.bottom())
                    cv.drawLine(x, y1, x + 8, y0, paint(hx("#596274"), a=a_sta, stroke=1.5))


def draw_particles(cv, t, st, mirror):
    a = st["fluid"] * st["flow"]
    if a <= 0:
        return
    full = st["tur"]
    ph = circ_phase(t)
    n = 30
    for i in range(n):
        th = math.degrees(ph + TAU * i / n) % 360.0
        th = th if th < 300 else th - 360
        vis = 1.0
        if th > 95:
            vis = full
        if vis <= 0:
            continue
        for k in range(3):
            tk = th - k * 7
            p = tp(tk, LOOP_R + 6 * math.sin(i * 1.7), 0.0)
            cv.drawCircle(*p, 5.0 - k * 1.3, paint(hx("#ffd27a") if k == 0 else C_FLUID,
                                                     a=a * vis * (0.95 - 0.3 * k)))


def section_state(t):
    st = {
        "eng": appear(t, T_ENGINE_W), "gb": appear(t, T_WHEELS_W),
        "housing": appear(t, T_DRUM), "fluid": appear(t, T_FLUID_P), "imp": appear(t, T_FINS),
        "tur": appear(t, T_TURBINE), "sta": 0.25 * appear(t, T_TURBINE) + 0.75 * appear(t, T_STATOR),
        "flow": appear(t, T_FLING - 0.2),
        "hl_e": win(t, T_ENGINE_P - 0.1, T_SEALED, 0.2, 0.3) + win(t, T_IDLE - 0.1, T_SLOWLY + 0.3, 0.2, 0.3),
        "hl_h": win(t, T_SEALED - 0.1, T_FLUID_P + 0.3, 0.2, 0.3),
        "hl_imp": win(t, T_FINS - 0.1, T_TURB_L, 0.2, 0.3) + win(t, T_ADDS - 0.1, T_RES_L, 0.2, 0.3),
        "hl_tur": win(t, T_TURBINE - 0.15, T_NEVER, 0.2, 0.3) + win(t, T_NUDGES - 0.1, T_BRAKE + 0.2, 0.2, 0.3),
        "hl_gb": win(t, T_GEARBOX - 0.15, T_NEVER, 0.2, 0.3),
        "hl_sta": win(t, T_STATOR - 0.15, T_RES_L, 0.2, 0.3),
        "hl_owc": win(t, T_FREE - 0.2, T_TOGETHER + 0.3, 0.2, 0.3),
        "lock": ease(lin(t, T_LOCKS - 0.1, T_LOCKS + 0.35)),
    }
    for kk in ("hl_e", "hl_imp", "hl_tur"):
        st[kk] = clamp(st[kk])
    return st


def draw_section(cv, t, k):
    if k <= 0:
        return
    st = section_state(t)
    cx, cy, s = section_view(t)
    cv.saveLayerAlpha(None, int(255 * clamp(k)))
    cv.save()
    cv.translate(cx, cy)
    cv.scale(s, s)
    # axis line
    cv.drawLine(U_ENG1 - 10, 0, U_GB1 + 10, 0, paint(MUTED, a=0.35 * st["eng"], stroke=1.5))
    draw_shafts(cv, t, st)
    for mirror in (False, True):
        cv.save()
        if mirror:
            cv.scale(1, -1)
        draw_half(cv, t, st, mirror)
        draw_particles(cv, t, st, mirror)
        cv.restore()
    cv.restore()
    cv.restore()
    sk = clamp(k)
    # in-section arrows (screen space)
    ok = win(t, T_FLING - 0.1, T_TURB_L + 0.3, 0.25, 0.3) * sk
    if ok > 0:
        p0 = to_screen(t, *tp(-10, LOOP_R + 30, 0))
        p1 = to_screen(t, *tp(60, LOOP_R + 30, 0))
        arrow(cv, p0, p1, C_FLUID, ok, w=7, head=18)
        pill(cv, 940, 1180, "FLUNG OUTWARD", font("inter_xb", 24), INK, border=C_FLUID, a=ok, align="right",
             tracking=1.5, dot=C_FLUID)
    gk = win(t, T_NEVER - 0.1, T_KEY + 0.2, 0.2, 0.3) * sk
    if gk > 0:
        for sg in (1, -1):
            a0 = to_screen(t, 0, -sg * (R0 + RB + 2))
            a1 = to_screen(t, 0, -sg * (R0 + RC - 2))
            cv.drawLine(*a0, *a1, paint(YEL, a=gk, stroke=4))
            cv.drawLine(*a0, *a1, paint(YEL, a=0.5 * gk, stroke=12, blur=6))
    # big "?" between engine and gearbox during WHAT
    qk = win(t, T_REALLY - 0.1, T_DRUM, 0.25, 0.3) * sk
    if qk > 0:
        draw_text(cv, "?", cx, cy + 70, font("inter_blk", 230), YEL, a=qk, align="center", glow=18)
    # labels (as named)
    lab = brand.label
    eng_pt = to_screen(t, (U_ENG0 + U_ENG1) / 2, 160)
    gb_pt = to_screen(t, (U_GB0 + U_GB1) / 2, 130)
    lab(cv, t, "ENGINE", eng_pt, (90, 1180), CYAN, T_ENGINE_W - 0.1, T_FINS)
    lab(cv, t, "GEARBOX → WHEELS", gb_pt, (940, 1180), RED, T_WHEELS_W - 0.1, T_FINS, align="right")
    lab(cv, t, "HOUSING (THE DRUM)", to_screen(t, -60, -(R0 + RSH)), (90, 545), CYAN, T_DRUM - 0.1, T_FINS + 0.3)
    lab(cv, t, "TRANSMISSION FLUID", to_screen(t, -112, R0 + 60), (90, 1180), AMBER, T_FLUID_P - 0.1,
        T_TURB_L)
    lab(cv, t, "IMPELLER", to_screen(t, *tp(30, 60, GAPU)), (700, 545), CYAN, T_IMPELLER - 0.15, T_TURB_L + 0.2)
    lab(cv, t, "TURBINE", to_screen(t, *tp(150, 60, -GAPU) * np.array([1, -1])), (90, 1180), RED, T_TURBINE - 0.15,
        T_NEVER + 0.2)
    lab(cv, t, "TO GEARBOX", to_screen(t, 200, 0), (940, 1180), RED, T_GEARBOX - 0.15, T_NEVER + 0.2, align="right")
    lab(cv, t, "NEVER TOUCH", to_screen(t, 0, -(R0 + RB + 2)), (700, 545), YEL, T_NEVER - 0.1, T_KEY + 0.2)
    lab(cv, t, "STATOR", to_screen(t, 0, R0 - 60), (90, 930), YEL, T_STATOR - 0.15, T_RES_L + 0.3)
    lab(cv, t, "ONE-WAY CLUTCH", to_screen(t, 16, 52), (940, 930), YEL, T_FREE - 0.2, T_LOCK_L, align="right")
    lab(cv, t, "LOCK-UP CLUTCH", to_screen(t, -110, -(R0 + 50)), (90, 500), GREEN, T_LOCKUP - 0.15, T_END)


def arrow(cv, p0, p1, c, a, w=8, head=20):
    if a <= 0:
        return
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    d = p1 - p0
    L_ = np.hypot(*d)
    if L_ < 1:
        return
    u = d / L_
    n = np.array([-u[1], u[0]])
    q = p1 - u * head
    cv.drawLine(*p0, *q, paint(c, a=0.45 * a, stroke=w * 2.2, blur=6))
    cv.drawLine(*p0, *q, paint(c, a=a, stroke=w, cap=skia.Paint.kRound_Cap))
    tri = np.array([p1, q + n * head * 0.7, q - n * head * 0.7])
    cv.drawPath(poly_path(tri), paint(c, a=a))


# ================================================================== top tiles: rpm (+ torque)
def fin_icon(cv, x, y, r, ang, c, a):
    cv.drawCircle(x, y, r, paint(hx("#0b111c"), a=a))
    cv.drawCircle(x, y, r, paint(c, a=a, stroke=2.5))
    for j in range(8):
        th = ang + j * TAU / 8
        cv.drawLine(x + 0.25 * r * math.cos(th), y + 0.25 * r * math.sin(th), x + 0.88 * r * math.cos(th + 0.35),
                    y + 0.88 * r * math.sin(th + 0.35), paint(c, a=a, stroke=4, cap=skia.Paint.kRound_Cap))
    cv.drawCircle(x, y, 0.22 * r, paint(c, a=a))


def tiles(cv, t, a):
    if a <= 0:
        return
    rows = [("ENGINE · IMPELLER", rpm_engine(t), ang_e(t), C_IMP, appear(t, T_ENGINE_P), 60.0),
            ("TURBINE · GEARBOX", rpm_turbine(t), ang_t(t), C_TUR, appear(t, T_TURBINE), 520.0)]
    tq = appear(t, T_TWISTS)
    for i, (name, rpm, ang, c, on, x) in enumerate(rows):
        if on <= 0:
            continue
        w, y, h = 420.0, 290.0, 112.0
        rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), 18, 18)
        cv.drawRRect(rr, paint(hx("#0b111c"), a=0.92 * a * on))
        cv.drawRRect(rr, paint(c, a=a * on, stroke=2.5))
        fin_icon(cv, x + 58, y + h / 2, 36, ang, c, a * on)
        draw_text(cv, name, x + 112, y + 34, font("inter_xb", 19), c, a=a * on, tracking=2)
        val = f"{int(round(rpm / 10) * 10):,}"
        draw_text(cv, val, x + 112, y + 90, font("inter_blk", 50), INK, a=a * on)
        draw_text(cv, "RPM", x + 112 + text_w(val, font("inter_blk", 50)) + 10, y + 90, font("inter_sb", 20), MUTED,
                  a=a * on, tracking=2)
        if tq > 0:
            if i == 0:
                txt, cc = "TORQUE 1×", INK
            else:
                if t < T_DOUBLE - 0.1:
                    txt, cc = "TORQUE ?", YEL
                else:
                    txt, cc = f"TORQUE {torque_ratio(t):.1f}×", RED if torque_ratio(t) > 1.05 else INK
            draw_text(cv, txt, x + 6 if i == 0 else x + w - 6, 444, font("inter_blk", 28), cc, a=a * on * tq,
                      align="left" if i == 0 else "right")
    # slip between the tiles once both exist
    sk = appear(t, T_TURBINE) * a
    if sk > 0:
        slip = max(0.0, 1 - speed_ratio(t))
        draw_text(cv, f"SLIP {int(round(100 * slip))}%", 540, 436, font("inter_xb", 22),
                  GREEN if slip < 0.02 else MUTED, a=sk, align="center", tracking=3)
    nk = a * appear(t, T_ENGINE_P)
    draw_text(cv, "RPM ILLUSTRATIVE · ANIMATION SLOWED", 940, 278, font("inter_sb", 16), MUTED, a=0.85 * nk,
              align="right", tracking=2)


# ================================================================== KEY: push vs brake
def push_k(t):
    """Fluid push on the turbine (0..1 of the bar)."""
    e = rpm_engine(t)
    return clamp(0.06 + 0.8 * ((e - 600) / 1300.0) ** 1.6) if e > 600 else 0.06


HOLD = 0.42


def tug(cv, t, a):
    if a <= 0:
        return
    x0, x1, y = 120.0, 940.0, 1280.0
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x0 - 40, y - 95, x1 + 0, y + 95), 22, 22)
    cv.drawRRect(rr, paint(hx("#07101a"), a=0.94 * a))
    cv.drawRRect(rr, paint(hx("#2a3446"), a=a, stroke=2))
    draw_text(cv, "FLUID PUSH ON THE TURBINE", x0, y - 52, font("inter_xb", 22), AMBER, a=a, tracking=3)
    bx0, bx1 = x0, x1 - 50
    cv.drawLine(bx0, y, bx1, y, paint(hx("#263043"), a=a, stroke=30, cap=skia.Paint.kRound_Cap))
    p = push_k(t) * appear(t, T_NUDGES)
    if p > 0.01:
        xe = bx0 + (bx1 - bx0) * p
        cv.drawLine(bx0, y, xe, y, paint(AMBER, a=0.45 * a, stroke=40, blur=8, cap=skia.Paint.kRound_Cap))
        cv.drawLine(bx0, y, xe, y, paint(AMBER, a=a, stroke=30, cap=skia.Paint.kRound_Cap))
    bk = appear(t, T_BRAKE) * (1 - ease(lin(t, T_MOVE - 0.3, T_MOVE + 0.2)))
    if bk > 0:
        xh = bx0 + (bx1 - bx0) * HOLD
        cv.drawLine(xh, y - 34, xh, y + 34, paint(RED, a=a * bk, stroke=6))
        cv.drawLine(xh, y - 34, xh, y + 34, paint(RED, a=0.5 * a * bk, stroke=14, blur=6))
        draw_text(cv, "BRAKE HOLDS", xh, y + 66, font("inter_xb", 22), RED, a=a * bk, align="center", tracking=2)
    mk = appear(t, T_MOVE)
    if mk > 0:
        draw_text(cv, "CAR MOVES", bx1, y + 66, font("inter_xb", 22), GREEN, a=a * mk, align="right", tracking=2)
        check_icon(cv, bx1 + 28, y, 30, GREEN, a=a * mk)
    ik = appear(t, T_NUDGES) * (1 - appear(t, T_PRESS))
    if ik > 0:
        draw_text(cv, "IDLE: A NUDGE", bx0, y + 66, font("inter_xb", 22), INK, a=a * ik, tracking=2)


# ================================================================== STRIP: unrolled blades at the stator radius
SX0, SX1 = 70.0, 940.0
SY0, SY1 = 975.0, 1395.0
ROW_T = (1030.0, 1110.0)   # turbine row (y range)
ROW_S = (1170.0, 1240.0)   # stator row
ROW_I = (1300.0, 1370.0)   # impeller row
PITCH = 86.0
STRIP_SPEED = 0.2          # px per rpm-ish per second scaling (slowed)


def jet_vx(t):
    """Direction (dx per unit dy) of the jet leaving the turbine: backwards at stall, forward at coupling."""
    return -1.0 + 2.0 * clamp(speed_ratio(t) / SR_COUPLE) ** 1.2


def stator_out_vx(t):
    """Jet direction after the stator: turned forward while the stator is held; unchanged once it freewheels."""
    fw = clamp((speed_ratio(t) - 0.8) / 0.1)
    return 0.9 + (jet_vx(t) - 0.9) * fw


def _cum_px(v):
    return _cum(v)


_PX_T = _cum(_T * STRIP_SPEED)
_PX_I = _cum(_E * STRIP_SPEED)
_PX_S = _cum(_ST * STRIP_SPEED)


def strip_off(arr, t):
    return float(np.interp(t, _TS, arr))


def blade_row(cv, y0, y1, off, kind, c, a, hl=0.0):
    """Curved blades repeating every PITCH px, translated by `off` (engine rotation = +x)."""
    h = y1 - y0
    x = SX0 + 20 + (off % PITCH) - PITCH
    cv.save()
    cv.clipRect(skia.Rect.MakeLTRB(SX0 + 6, y0 - 8, SX1 - 6, y1 + 8))
    while x < SX1 + PITCH:
        if kind == "turbine":     # inlet vertical at top, exit leaning back (-x) at the bottom
            pts = [(x, y0), (x - 4, y0 + 0.4 * h), (x - 18, y0 + 0.8 * h), (x - 34, y1)]
        elif kind == "stator":    # inlet from up-right (receives a backward jet), exit leaning forward (+x)
            pts = [(x + 26, y0), (x + 4, y0 + 0.35 * h), (x + 6, y0 + 0.7 * h), (x + 30, y1)]
        else:                     # impeller inlet leaning forward
            pts = [(x - 26, y0), (x - 6, y0 + 0.4 * h), (x, y0 + 0.8 * h), (x, y1)]
        pth = skia.Path()
        pth.moveTo(*pts[0])
        pth.cubicTo(*pts[1], *pts[2], *pts[3])
        if hl > 0:
            cv.drawPath(pth, paint(c, a=0.5 * hl * a, stroke=16, blur=6))
        cv.drawPath(pth, paint(shade(c, 0.55), a=a, stroke=11, cap=skia.Paint.kRound_Cap))
        cv.drawPath(pth, paint(c, a=a, stroke=6, cap=skia.Paint.kRound_Cap))
        x += PITCH
    cv.restore()


def draw_strip(cv, t, k):
    if k <= 0:
        return
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(SX0 - 10, SY0, SX1 + 0, SY1), 22, 22)
    cv.drawRRect(rr, paint(hx("#07101a"), a=0.95 * k))
    cv.drawRRect(rr, paint(hx("#2a3446"), a=k, stroke=2))
    draw_text(cv, "BLADES UNROLLED", SX0 + 14, SY0 + 34, font("inter_xb", 19), MUTED, a=k, tracking=3)
    # rotation direction
    arrow(cv, (SX1 - 250, SY0 + 27), (SX1 - 30, SY0 + 27), MUTED, 0.9 * k, w=4, head=12)
    draw_text(cv, "ENGINE ROTATION", SX1 - 260, SY0 + 34, font("inter_xb", 17), MUTED, a=k, align="right",
              tracking=2)
    sa = appear(t, T_STATOR)
    # rows
    blade_row(cv, *ROW_T, strip_off(_PX_T, t), "turbine", C_TUR, k)
    if sa > 0:
        blade_row(cv, *ROW_S, strip_off(_PX_S, t), "stator", C_STAT, k * sa,
                  hl=win(t, T_STATOR - 0.1, T_ADDS, 0.2, 0.3))
    blade_row(cv, *ROW_I, strip_off(_PX_I, t), "impeller", C_IMP, k, hl=win(t, T_ADDS - 0.1, T_RES_L, 0.2, 0.3))
    fr = font("inter_xb", 18)
    for (name, (y0, y1), c, a) in (("TURBINE", ROW_T, C_TUR, 1.0), ("STATOR", ROW_S, C_STAT, sa),
                                   ("IMPELLER", ROW_I, C_IMP, 1.0)):
        draw_text(cv, name, SX0 + 14, (y0 + y1) / 2 + 7, fr, c, a=k * a, tracking=2, stroke=8,
                  stroke_c=hx("#07101a"))
    # jets: leaving the turbine (A) and leaving the stator (C), drawn as streams of particles + arrows
    cv.save()
    cv.clipRect(skia.Rect.MakeLTRB(SX0, SY0 + 40, SX1 - 4, SY1 - 6))
    vx_a = jet_vx(t)
    vx_c = stator_out_vx(t) if sa > 0.5 else vx_a
    n = 9
    for i in range(n):
        xb = SX0 + 150 + i * (SX1 - SX0 - 220) / (n - 1)
        for j in range(4):
            ph = (t * 0.9 + j / 4 + i * 0.13) % 1.0
            # segment through the gap below the turbine, then the stator row (or straight on), then down to impeller
            yA0, yA1 = ROW_T[1], ROW_I[0]
            y = yA0 + (yA1 - yA0) * ph
            ys = ROW_S[0] + 0.5 * (ROW_S[1] - ROW_S[0])
            if y < ys:
                x = xb + vx_a * (y - yA0)
            else:
                x = xb + vx_a * (ys - yA0) + vx_c * (y - ys)
            cv.drawCircle(x, y, 5, paint(hx("#ffd27a"), a=0.8 * k * math.sin(math.pi * ph)))
    cv.restore()
    # big direction arrows
    ka = k * appear(t, T_LEAVING)
    xa = 640.0
    col_a = RED if vx_a < -0.2 else (GREEN if vx_a > 0.2 else AMBER)
    arrow(cv, (xa, ROW_T[1] + 6), (xa + vx_a * 52, ROW_T[1] + 58), col_a, ka, w=7, head=18)
    if sa > 0.5:
        col_c = GREEN if vx_c > 0.2 else AMBER
        arrow(cv, (xa + 60, ROW_S[1] + 4), (xa + 60 + vx_c * 50, ROW_S[1] + 54), col_c, k * sa, w=7, head=18)
    # pills
    bk = win(t, T_BACKWARDS - 0.1, T_STATOR, 0.2, 0.3) * k
    if bk > 0:
        pill(cv, 540, (ROW_T[1] + ROW_S[0]) / 2 + 4, "← BACKWARDS · AGAINST THE ENGINE", font("inter_xb", 24), INK,
             border=RED, a=bk, align="center", tracking=1.5, dot=RED)
    hk = win(t, T_AGAINST - 0.1, T_STATOR, 0.2, 0.3) * k
    if hk > 0:
        pill(cv, 540, ROW_I[0] - 22, "WOULD HIT THE IMPELLER'S BACKS", font("inter_xb", 22), INK, border=RED, a=hk,
             align="center", tracking=1)
        cross_icon(cv, 860, ROW_I[0] - 22, 30, RED, a=hk)
    tk = win(t, T_AROUND - 0.1, T_RES_L + 0.2, 0.2, 0.3) * k
    if tk > 0:
        pill(cv, 540, (ROW_S[1] + ROW_I[0]) / 2 + 2, "TURNED AROUND →", font("inter_xb", 24), INK, border=GREEN, a=tk,
             align="center", tracking=1.5, dot=GREEN)
    lk = win(t, T_STATOR - 0.1, T_ATSPEED, 0.2, 0.3) * k
    if lk > 0:
        pill(cv, SX1 - 20, (ROW_S[0] + ROW_S[1]) / 2, "HELD STILL", font("inter_xb", 20), INK, border=YEL, a=lk,
             align="right", tracking=2)
    fk = win(t, T_FREE - 0.15, T_LOCK_L + 0.3, 0.2, 0.3) * k
    if fk > 0:
        pill(cv, SX1 - 20, (ROW_S[0] + ROW_S[1]) / 2, "FREEWHEELING", font("inter_xb", 20), INK, border=GREEN, a=fk,
             align="right", tracking=2, dot=GREEN)
    ak = win(t, T_ADDS - 0.1, T_RES_L + 0.2, 0.2, 0.3) * k
    if ak > 0:
        pill(cv, SX1 - 20, (ROW_I[0] + ROW_I[1]) / 2, "ADDS TO THE PUSH", font("inter_xb", 20), INK, border=CYAN,
             a=ak, align="right", tracking=2)
        check_icon(cv, SX1 - 250, (ROW_I[0] + ROW_I[1]) / 2, 26, GREEN, a=ak)


# ================================================================== lockup panel (bottom, after the strip)
def lock_panel(cv, t, a):
    if a <= 0:
        return
    y = 1330.0
    lk = ease(lin(t, T_LOCKS - 0.1, T_LOCKS + 0.35))
    pill(cv, 540, y - 60, "TURBINE + DRUM LOCKED TOGETHER" if lk > 0.5 else "LOCK-UP CLUTCH OPEN",
         font("inter_xb", 28), INK, border=GREEN if lk > 0.5 else MUTED, a=a, align="center", tracking=2,
         dot=GREEN if lk > 0.5 else MUTED)
    sk = appear(t, T_NOTHING)
    if sk > 0:
        pill(cv, 540, y + 30, "ALMOST NOTHING LOST TO SLIP", font("inter_xb", 26), INK, border=GREEN, a=a * sk,
             align="center", tracking=2)


# ================================================================== header
def draw_header(cv, t):
    k = win(t, T_HOOK_OUT + 0.2, T_END, 0.3, 0.3)
    if k <= 0:
        return
    sec = [(0, "IN DRIVE · STOPPED", RED), (T_WHAT, "THE QUESTION", YEL), (T_PARTS, "1 · THE IMPELLER", CYAN),
           (T_TURB_L, "2 · THE TURBINE", RED), (T_KEY, "AT IDLE", YEL), (T_PRESS, "PULLING AWAY", GREEN),
           (T_RE, "THE QUESTION", YEL), (T_STAT_L, "3 · THE STATOR", YEL), (T_RES_L, "TORQUE MULTIPLIED", RED),
           (T_ATSPEED, "AT SPEED", CYAN), (T_LOCK_L, "4 · LOCK-UP", GREEN), (T_OUTRO, "TORQUE CONVERTER", RED)]
    txt, c = sec[0][1], sec[0][2]
    for ts, s, cc in sec:
        if t >= ts - 0.1:
            txt, c = s, cc
    brand.status_pill(cv, k, txt, c)


# ================================================================== draw
def draw(cv, t):
    ke = 1 - current.ending_k(t)
    draw_hook(cv, t, win(t, -1, T_REALLY + 0.5, 0.0, 0.4))
    sk = win(t, T_REALLY - 0.4, T_TOTAL + 1, 0.4, 0.2) * ke
    draw_section(cv, t, sk)
    tiles(cv, t, win(t, T_ENGINE_P - 0.3, T_TOTAL + 1, 0.3, 0.2) * ke)
    tug(cv, t, win(t, T_NUDGES - 0.2, T_RE + 0.3, 0.3, 0.3) * ke)
    # rehook
    qk = win(t, T_HOW - 0.25, T_STAT_L + 0.2, 0.2, 0.25) * ke
    if qk > 0:
        draw_text(cv, "?", 540, 1330, font("inter_blk", 220), YEL, a=qk, align="center", glow=16)
    brand.stamp(cv, t, "MORE TORQUE?", T_HARDER - 0.1, dur=T_HOW - T_HARDER + 0.1,
                center=(540, 1250), color=YEL, bg=hx("#2a2405"))
    draw_strip(cv, t, win(t, T_LEAVING - 0.25, T_LOCK_L + 0.2, 0.35, 0.35) * ke)
    lock_panel(cv, t, win(t, T_LOCKUP - 0.1, T_END, 0.3, 0.3) * ke)
    # stamps
    brand.stamp(cv, t, "NO SOLID LINK", T_HOLDS - 0.05, dur=T_CHURN - T_HOLDS + 0.6, center=(540, 870))
    brand.stamp(cv, t, "≈2× TORQUE", T_DOUBLE - 0.1, dur=T_ATSPEED - T_DOUBLE, center=(540, 715))
    brand.stamp(cv, t, "SPINS AS ONE", T_TOGETHER - 0.1, dur=T_LOCK_L - T_TOGETHER + 0.15, center=(540, 715),
                color=CYAN, bg=hx("#06202a"))
    brand.stamp(cv, t, "LOCKED", T_LOCKS - 0.05, dur=T_SLIP - T_LOCKS, center=(540, 1160), color=GREEN,
                bg=hx("#06281a"))
    nk = sk * (1 - win(t, T_END - 0.4, T_TOTAL + 1, 0.2, 0.1))
    draw_text(cv, "SIMPLIFIED HALF-SECTION · GAPS EXAGGERATED", 540, 500, font("inter_sb", 18), MUTED,
              a=0.85 * nk * (1 - win(t, T_LEAVING - 0.3, T_TOTAL + 1, 0.2, 0.2)), align="center", tracking=2)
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


def _engine(dur):
    """Generic 4-cylinder note from inside the car: firing pulses at 2 per rev follow the rpm curve."""
    rng = np.random.default_rng(21)
    n = int(dur * SR)
    tt = np.arange(n) / SR
    rpm = np.interp(tt, _TS, _E)
    fire = rpm * 2 / 60.0
    ph = np.cumsum(fire) / SR
    pulse = np.exp(-((ph % 1.0) / 0.18)) * (1 + 0.15 * rng.standard_normal(n))
    br = np.clip((rpm - 750) / 1350, 0, 1)
    x = _lp(pulse, 320) * (1 - br) + _lp(pulse, 850) * br - _lp(pulse, 30)
    x = x + 0.15 * _lp(rng.standard_normal(n), 300)
    lvl = 0.55 + 0.45 * (rpm - 750) / 1350
    env = np.minimum(1, tt / 0.05) * np.minimum(1, (dur - tt) / 0.8)
    return _norm(np.tanh(x * 2.0) * lvl * env, 0.8)


def _churn(dur, t0):
    """Fluid churning inside the converter: filtered noise swelling with the slip."""
    rng = np.random.default_rng(5)
    n = int(dur * SR)
    tt = np.arange(n) / SR
    s = np.interp(tt + t0, _TS, _C)
    x = _hp(_lp(rng.standard_normal(n), 1400), 180)
    x = x * (0.15 + 0.85 * s) * (1 + 0.3 * np.sin(TAU * 3.1 * tt))
    env = np.minimum(1, tt / 0.6) * np.minimum(1, (dur - tt) / 0.6)
    return _norm(x * env, 0.6)


def _make_sfx():
    import soundfile as sf
    os.makedirs(SFX_DIR, exist_ok=True)
    clips = {
        "engine_idle": _engine(T_END + 0.5),
        "fluid_churn": _churn(T_END - T_FLUID_P + 0.5, T_FLUID_P),
    }
    for name, x in clips.items():
        sf.write(os.path.join(SFX_DIR, f"{name}.wav"), x, SR)


BEAT_ANCHOR = T_TURNS
MUSIC_START = T_WHAT


def sound():
    _make_sfx()
    sfx = [(0.0, "engine_idle", 0.3), (0.2, "tick", 0.25), (T_DRIVE - 0.05, "clunk", 0.35),
           (T_STALL - 0.1, "impact", 0.35), (T_HOOK_OUT - 0.1, "whoosh_big", 0.3), (T_REALLY - 0.2, "whoosh_down", 0.3),
           (T_ENGINE_W - 0.05, "tick", 0.3), (T_WHEELS_W - 0.05, "tick", 0.3), (T_DRUM - 0.05, "clunk", 0.3),
           (T_FLUID_P - 0.1, "fluid_churn", 0.18), (T_IMPELLER - 0.05, "tick", 0.3),
           (T_FLING - 0.1, "whoosh_up", 0.22), (T_SLAMS - 0.05, "impact", 0.25), (T_TURBINE - 0.05, "tick", 0.3),
           (T_NEVER - 0.05, "tick", 0.3), (T_BRAKE - 0.05, "clunk", 0.3), (T_HOLDS - 0.1, "impact", 0.35),
           (T_PRESS - 0.1, "whoosh_up", 0.25), (T_MOVE - 0.05, "clunk", 0.25), (T_HOW - 0.15, "impact", 0.35),
           (T_LEAVING - 0.2, "whoosh_down", 0.25), (T_STATOR - 0.05, "clunk", 0.3), (T_TURNS - 0.1, "whoosh_up", 0.25),
           (T_DOUBLE - 0.1, "impact", 0.4), (T_FREE - 0.1, "ratchet", 0.25), (T_LOCKS - 0.05, "clunk", 0.45),
           (T_SLIP - 0.1, "tick", 0.3)]
    return {"build": (T_RE, T_TURNS), "drop": (T_TURNS, T_OUTRO - 0.05), "sfx": sfx, "music_gain": 0.5}
