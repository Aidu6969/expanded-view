"""How landing gear works: visuals + sound plan. Every cue is tied to a narration word via F(line, word).

Scenes
  HOOK   (hook)          Dusk final approach: a side-on airliner gliding left over a cloud deck. A HYDRAULICS bar
                         drains 3,000 -> 0 PSI (red) on "loses ... power", yet on "comes down" the nose and main legs
                         swing down (free-fall wobble) and on "locks" three gear lamps go green. Yellow "?" on "what".
  WHAT   (what)          Zoom into the main gear: the FRONT VIEW schematic takes over.
  GEAR   (up..outro)     One front view of a side-retracting main gear (left side of the plane): oleo leg on a
                         trunnion under the wing root, twin tyres, hydraulic retraction actuator, two-link side brace
                         with a knee and a stop, lock spring, uplock hook + pin in the wheel well. Real linkage
                         kinematics: leg angle drives everything, the brace knee is the circle intersection of its two
                         links (fold branch above the line, locked branch a few degrees below it), the actuator length
                         follows the leg. Unlocking / locking needs the knee to pass straight, so the leg moves a hair
                         past "down" each time (as a real over-centre brace does).
  UP     (up)            Runway drops away; actuator shortens, knee breaks upward, leg swings into the wheel well.
  UPLOCK (uplock)        Hook closes on the pin; hydraulic pressure fades to 0 and the leg stays put.
  DOWN   (down)          Pressure back; hook opens; actuator pushes the leg down and over centre.
  REHOOK (rehook)        Plane's weight arrow, red ghost of the leg folding, "?".
  BRACE  (brace)         Slowed replay of the last 35 degrees; knee magnifier with the straight line, the angle past
                         it and the stop.
  LOCK   (lock)          Runway under the tyres; ground load arrow; brace compression pushes the knee INTO the stop
                         (green); lock spring glows; gear panel lamp turns green.
  KEY    (key)           Cut to gear up with hydraulics at 0 (actuator grey, no flow); manual extension handle inset
                         pulled; cable releases the uplock; the leg free-falls (accelerating, gravity arrow); springs
                         snap the brace over centre; DOWN & LOCKED.
  OUTRO  (outro)         Three green lamps pulse; end card.
Audio synthesized here (airflow over the airframe in the hook, hydraulic pump whine while the actuator moves, uplock
latch clicks, over-centre clunks, free-fall rattle + air rush).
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
TAU = 2 * math.pi
D2R = math.pi / 180

# ================================================================== cue times
T_LOSES = F("hook", "loses")
T_POWER = F("hook", "power")
T_COMES = F("hook", "comes")
T_LOCKS_H = F("hook", "locks")
T_WITH = F("hook", "with")
T_WHAT = L("what")["start"]
T_REALLY = F("what", "really")
T_WORKS = F("what", "works")
T_UP_L = L("up")["start"]
T_TAKEOFF = F("up", "takeoff")
T_ACTUATOR = F("up", "actuator")
T_SWINGS = F("up", "swings")
T_LEG = F("up", "leg")
T_WELL = F("up", "well")
T_WIND = F("up", "wind")
T_DRAG = F("up", "drag")
T_UPL_L = L("uplock")["start"]
T_TOP = F("uplock", "top")
T_HOOKW = F("uplock", "hook")
T_UPLOCK = F("uplock", "uplock")
T_GRABS = F("uplock", "grabs")
T_PIN = F("uplock", "pin")
T_STAYS = F("uplock", "stays")
T_PRESSURE = F("uplock", "pressure")
T_FADES = F("uplock", "fades")
T_DOWN_L = L("down")["start"]
T_LETS = F("down", "lets")
T_PUSHES = F("down", "pushes")
T_DOWNW = F("down", "down")
T_RE = L("rehook")["start"]
T_STOPS_R = F("rehook", "stops")
T_FOLDING = F("rehook", "folding")
T_WEIGHT = F("rehook", "weight")
T_PLANE = F("rehook", "plane")
T_BRACE_L = L("brace")["start"]
T_BRACE = F("brace", "brace")
T_HALVES = F("brace", "halves")
T_STRAIGHTEN = F("brace", "straighten")
T_THEN = F("brace", "then")
T_PAST = F("brace", "past")
T_STOP = F("brace", "stop")
T_LOCK_L = L("lock")["start"]
T_LOAD = F("lock", "load")
T_HARDER = F("lock", "harder")
T_STOP2 = F("lock", "stop")
T_NOT = F("lock", "not")
T_SPRING = F("lock", "spring")
T_LIGHT = F("lock", "light")
T_GREEN = F("lock", "green")
T_KEY = L("key")["start"]
T_NOHYD = F("key", "hydraulics")
T_PILOTS = F("key", "pilots")
T_PULL = F("key", "pull")
T_HANDLE = F("key", "handle")
T_RELEASES = F("key", "releases")
T_UPLOCKS = F("key", "uplocks")
T_FALLS = F("key", "falls")
T_OWN = F("key", "own")
T_WEIGHT2 = F("key", "weight")
T_SPRINGS = F("key", "springs")
T_LOCK_K = F("key", "lock")
T_CENTER = F("key", "center")
T_OUTRO = L("outro")["start"]
T_THREE = F("outro", "three")
T_GREENS = F("outro", "greens")
T_DOWN_O = F("outro", "down")
T_LOCKED_O = F("outro", "locked")


def appear(t, t0, d=0.4):
    return eout(lin(t, t0 - 0.15, t0 + d))


C_STEEL = hx("#b9c3d2")
C_STEEL_D = hx("#5d6879")
C_DARK = hx("#1b2230")
C_RUBBER = hx("#141820")
C_HULL = hx("#24324a")
C_WELL = hx("#070b12")

# ================================================================== geometry (front view, screen px, y down)
P = np.array([330.0, 610.0])       # trunnion (leg pivot) under the wing root
LEG = 500.0                         # trunnion -> axle
D_B = 200.0                         # brace attachment on the leg
D_E = 120.0                         # actuator attachment on the leg
D_PIN = 430.0                       # uplock pin on the leg
A = np.array([600.0, 600.0])        # side-brace anchor (wing root structure)
C = np.array([92.0, 540.0])         # actuator anchor (outboard wing spar)
ARM = 90.0                          # actuator crank arm, rigid with the leg, pointing up from the trunnion
HOOK = np.array([792.0, 572.0])     # uplock hook pivot (wheel-well roof)
TYRE_R, TYRE_W, TYRE_OFF = 105.0, 62.0, 56.0
GROUND_Y = P[1] + LEG + TYRE_R + 3
DELTA = 5.0                         # knee angle past straight when locked (exaggerated for visibility)


def ldir(th):
    r = th * D2R
    return np.array([math.sin(r), math.cos(r)])


def on_leg(th, d):
    return P + d * ldir(th)


_B0 = on_leg(0.0, D_B)
LB = float(np.linalg.norm(_B0 - A)) / 2 / math.cos(DELTA * D2R)    # each brace link


def _theta_straight():
    """Leg angle (slightly past 'down', negative) at which the brace is exactly straight."""
    th = 0.0
    while np.linalg.norm(on_leg(th, D_B) - A) < 2 * LB:
        th -= 0.005
    return th


TH_S = _theta_straight()


def knee(th, side):
    """Knee position: intersection of circles (A, LB) and (B, LB). side +1 = fold branch (above the A-B line),
    -1 = locked branch (below it, past centre)."""
    B = on_leg(th, D_B)
    d = B - A
    Ld = float(np.linalg.norm(d))
    u = d / Ld
    h = math.sqrt(max(0.0, LB * LB - (Ld / 2) ** 2))
    n = np.array([-u[1], u[0]])
    return (A + B) / 2 + side * h * n


def knee_angle(th, side):
    """Signed degrees the knee sits off the straight A-B line (+ folded, - past centre)."""
    B = on_leg(th, D_B)
    Ld = float(np.linalg.norm(B - A))
    return side * math.degrees(math.acos(min(1.0, Ld / (2 * LB))))


# ---------------------------------------------------------------- leg angle history (deg; 0 = down, 90 = stowed)
def _seg(t, t0, t1, a, b, f=ease):
    return a + (b - a) * f(lin(t, t0, t1))


T_UNL0, T_UNL1 = T_SWINGS - 0.25, T_SWINGS + 0.05          # unlock: knee breaks through straight
T_RET1 = T_WELL + 0.35                                     # stowed
T_EXT0 = T_PUSHES - 0.05
T_EXT1 = T_DOWNW + 0.25
T_LK1 = T_EXT1 + 0.3
T_RP0, T_RP1 = T_BRACE_L - 0.05, T_BRACE_L + 0.55          # replay rewind
T_RS1 = T_THEN - 0.02                                      # straight
T_RL1 = T_STOP + 0.1                                       # past centre, against the stop
T_CUT = T_KEY + 0.25                                       # jump cut to "gear up, hydraulics lost"
T_REL = T_RELEASES + 0.25                                  # uplock open
T_FF0 = T_FALLS - 0.15
T_FF1 = T_WEIGHT2 + 0.35                                   # free fall ends just short of straight
T_FL0, T_FL1 = T_LOCK_K - 0.15, T_LOCK_K + 0.3             # springs pull it over centre
TH_NEAR = 1.6


def gear_state(t):
    """Leg angle, brace branch and a 'powered' flag for the whole film (after the hook)."""
    if t < T_UNL0:
        return 0.0, -1, False
    if t < T_UNL1:
        return _seg(t, T_UNL0, T_UNL1, 0.0, TH_S), -1, True
    if t < T_RET1:
        return _seg(t, T_UNL1, T_RET1, TH_S, 90.0), 1, True
    if t < T_EXT0:
        return 90.0, 1, False
    if t < T_EXT1:
        return _seg(t, T_EXT0, T_EXT1, 90.0, TH_S), 1, True
    if t < T_LK1:
        return _seg(t, T_EXT1, T_LK1, TH_S, 0.0, eout), -1, True
    if t < T_RP0:
        return 0.0, -1, False
    if t < T_RP1:   # rewind for the slowed replay
        k = lin(t, T_RP0, T_RP1)
        if k < 0.25:
            return _seg(t, T_RP0, T_RP0 + 0.25 * (T_RP1 - T_RP0), 0.0, TH_S), -1, False
        return _seg(t, T_RP0 + 0.25 * (T_RP1 - T_RP0), T_RP1, TH_S, 35.0), 1, False
    if t < T_STRAIGHTEN - 0.2:
        return 35.0, 1, False
    if t < T_RS1:
        return _seg(t, T_STRAIGHTEN - 0.2, T_RS1, 35.0, TH_S), 1, True
    if t < T_RL1:
        return _seg(t, T_RS1, T_RL1, TH_S, 0.0), -1, True
    if t < T_CUT:
        return 0.0, -1, False
    if t < T_FF0:
        return 90.0, 1, False
    if t < T_FF1:
        k = lin(t, T_FF0, T_FF1)
        th = 90.0 - (90.0 - TH_NEAR) * k * k                  # accelerating fall under gravity
        return th, 1, False
    if t < T_FL0:
        k = t - T_FF1
        return TH_NEAR + 2.2 * math.sin(k * 14) * math.exp(-k * 7), 1, False   # bounces short of straight
    if t < T_FL1:
        k = lin(t, T_FL0, T_FL1)
        if k < 0.45:
            return _seg(t, T_FL0, T_FL0 + 0.45 * (T_FL1 - T_FL0), TH_NEAR, TH_S), 1, False
        return _seg(t, T_FL0 + 0.45 * (T_FL1 - T_FL0), T_FL1, TH_S, 0.0, eout), -1, False
    return 0.0, -1, False


def hook_angle(t):
    """Uplock hook rotation: 0 = closed round the pin, 1 = open."""
    if t < T_GRABS - 0.1:
        return 1.0
    if t < T_LETS:
        return 1.0 - eback(lin(t, T_GRABS - 0.1, T_GRABS + 0.15))
    if t < T_CUT:
        return ease(lin(t, T_LETS, T_LETS + 0.25))
    if t < T_RELEASES:
        return 0.0
    return ease(lin(t, T_RELEASES, T_REL))


def pressure(t):
    """System pressure (PSI) shown in the readout."""
    if t < T_PRESSURE:
        return 3000.0
    if t < T_DOWN_L:
        return 3000.0 * (1 - ease(lin(t, T_PRESSURE, T_FADES + 0.4)))
    if t < T_KEY:
        return 3000.0 * ease(lin(t, T_DOWN_L - 0.1, T_DOWN_L + 0.5))
    return 0.0


# ================================================================== drawing helpers
def bar(cv, p0, p1, w, c, a=1.0, hl=0.0, hl_c=YEL, edge=hx("#0d1220")):
    if a <= 0:
        return
    if hl > 0:
        cv.drawLine(p0[0], p0[1], p1[0], p1[1], paint(hl_c, a=0.55 * a * hl, stroke=w + 20, blur=10,
                                                       cap=skia.Paint.kRound_Cap))
    cv.drawLine(p0[0], p0[1], p1[0], p1[1], paint(edge, a=a, stroke=w + 5, cap=skia.Paint.kRound_Cap))
    cv.drawLine(p0[0], p0[1], p1[0], p1[1], paint(c, a=a, stroke=w, cap=skia.Paint.kRound_Cap))
    d = np.array(p1) - np.array(p0)
    n = np.array([-d[1], d[0]]) / (np.linalg.norm(d) + 1e-9)
    o = n * w * 0.22
    cv.drawLine(p0[0] - o[0], p0[1] - o[1], p1[0] - o[0], p1[1] - o[1],
                paint(hx("#ffffff"), a=0.28 * a, stroke=max(2.0, w * 0.16), cap=skia.Paint.kRound_Cap))


def joint(cv, p, r, a=1.0, c=C_STEEL):
    if a <= 0:
        return
    cv.drawCircle(p[0], p[1], r + 3, paint(hx("#0d1220"), a=a))
    cv.drawCircle(p[0], p[1], r, paint(c, a=a))
    cv.drawCircle(p[0], p[1], r * 0.38, paint(C_DARK, a=a))


def arrow(cv, p0, p1, c, a=1.0, w=10.0, head=26.0, glow=True):
    if a <= 0:
        return
    p0, p1 = np.array(p0, float), np.array(p1, float)
    d = p1 - p0
    Ld = np.linalg.norm(d)
    if Ld < 1:
        return
    u = d / Ld
    n = np.array([-u[1], u[0]])
    q = p1 - u * head
    if glow:
        cv.drawLine(p0[0], p0[1], q[0], q[1], paint(c, a=0.4 * a, stroke=w + 12, blur=8))
    cv.drawLine(p0[0], p0[1], q[0], q[1], paint(c, a=a, stroke=w, cap=skia.Paint.kRound_Cap))
    tri = np.array([p1, q + n * head * 0.62, q - n * head * 0.62])
    cv.drawPath(poly_path(tri), paint(c, a=a))


def dashed(cv, p0, p1, c, a=1.0, w=3.0, on=14, off=10):
    if a <= 0:
        return
    p = paint(c, a=a, stroke=w)
    p.setPathEffect(skia.DashPathEffect.Make([on, off], 0))
    cv.drawLine(p0[0], p0[1], p1[0], p1[1], p)


# ================================================================== airframe backdrop (front view)
HULL_C, HULL_R = np.array([1070.0, 245.0]), 480.0
WING = np.array([[40, 468], [770, 398], [770, 606], [40, 566]], float)
WELL = (548.0, 500.0, 950.0, 722.0)


def draw_airframe(cv, a, xray=1.0):
    if a <= 0:
        return
    # wheel well recess (behind everything)
    x0, y0, x1, y1 = WELL
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x0, y0, x1, y1), 26, 26)
    cv.drawRRect(rr, paint(C_WELL, a=0.92 * a))
    cv.drawRRect(rr, paint(hx("#3a4a66"), a=0.8 * a, stroke=2.5))
    # fuselage (x-ray: translucent skin, frames)
    cv.save()
    cv.clipRect(skia.Rect.MakeLTRB(0, 372, W, 780))
    gp = skia.Paint(AntiAlias=True)
    gp.setShader(skia.GradientShader.MakeRadial(skia.Point(HULL_C[0] - 120, HULL_C[1] - 80), HULL_R * 1.2,
                                                [col(hx("#3a5070", 0.55)), col(hx("#15203a", 0.35))]))
    gp.setAlphaf(a * 0.85)
    cv.drawCircle(HULL_C[0], HULL_C[1], HULL_R, gp)
    cv.drawCircle(HULL_C[0], HULL_C[1], HULL_R, paint(hx("#8aa3c7"), a=0.7 * a, stroke=3))
    cv.drawCircle(HULL_C[0], HULL_C[1], HULL_R - 26, paint(hx("#8aa3c7"), a=0.18 * a, stroke=2))
    # cabin floor + keel beam
    cv.drawLine(620, 360, W, 360, paint(hx("#8aa3c7"), a=0.35 * a, stroke=4))
    cv.drawLine(700, 520, W, 520, paint(hx("#8aa3c7"), a=0.4 * a, stroke=6))
    cv.restore()
    # wing (front view of the root: thick box, dihedral outboard)
    wp = skia.Paint(AntiAlias=True)
    wp.setShader(lin_grad((0, 430), (0, 606), [hx("#4a5f80"), hx("#22304a")]))
    wp.setAlphaf(a * (0.55 + 0.45 * (1 - xray)))
    cv.drawPath(poly_path(WING), wp)
    cv.drawPath(poly_path(WING), paint(hx("#8aa3c7"), a=0.75 * a, stroke=2.5))
    for x in (200, 380, 560):
        ya = WING[0, 1] + (WING[1, 1] - WING[0, 1]) * (x - 40) / 730
        yb = WING[3, 1] + (WING[2, 1] - WING[3, 1]) * (x - 40) / 730
        cv.drawLine(x, ya + 6, x, yb - 6, paint(hx("#8aa3c7"), a=0.18 * a, stroke=2))
    # trunnion bracket
    br = np.array([[P[0] - 46, 556], [P[0] + 46, 562], [P[0] + 22, P[1] + 4], [P[0] - 22, P[1] + 4]])
    cv.drawPath(poly_path(br), paint(hx("#3a4a66"), a=a))
    cv.drawPath(poly_path(br), paint(hx("#8aa3c7"), a=0.7 * a, stroke=2))
    # brace + actuator anchors
    for q in (A,):
        cv.drawCircle(q[0], q[1], 17, paint(hx("#3a4a66"), a=a))
        cv.drawCircle(q[0], q[1], 17, paint(hx("#8aa3c7"), a=0.7 * a, stroke=2))


def draw_tyres(cv, th, a, hl=0.0):
    u = ldir(th)
    n = np.array([u[1], -u[0]])              # axle direction (perpendicular to the leg)
    ax = on_leg(th, LEG)
    ang = math.degrees(math.atan2(u[1], u[0]))
    for s in (-1, 1):
        c = ax + n * TYRE_OFF * s
        cv.save()
        cv.translate(c[0], c[1])
        cv.rotate(ang)
        rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-TYRE_R, -TYRE_W / 2, 2 * TYRE_R, TYRE_W), 22, 22)
        if hl > 0:
            cv.drawRRect(rr, paint(YEL, a=0.4 * a * hl, stroke=14, blur=8))
        cv.drawRRect(rr, paint(C_RUBBER, a=a))
        cv.drawRRect(rr, paint(hx("#4a5568"), a=a, stroke=3))
        for k in (-0.55, 0.0, 0.55):
            cv.drawLine(-TYRE_R * 0.92, k * TYRE_W * 0.38, TYRE_R * 0.92, k * TYRE_W * 0.38,
                        paint(hx("#2a3242"), a=a, stroke=2.5))
        cv.restore()
    bar(cv, ax - n * (TYRE_OFF + 10), ax + n * (TYRE_OFF + 10), 14, C_STEEL_D, a=a)
    joint(cv, ax, 12, a)


def draw_leg(cv, th, a, hl=0.0):
    top = on_leg(th, -22)
    mid = on_leg(th, 300)
    ax = on_leg(th, LEG)
    bar(cv, mid, ax, 28, hx("#d9e1ec"), a=a, hl=hl)        # chrome piston
    bar(cv, top, mid, 46, C_STEEL, a=a, hl=hl)             # oleo cylinder
    # torque links (small scissor at the oleo joint)
    u = ldir(th)
    n = np.array([u[1], -u[0]])
    t1, t2, t3 = on_leg(th, 270) - n * 30, on_leg(th, 340) - n * 56, on_leg(th, 410) - n * 18
    bar(cv, t1, t2, 9, C_STEEL_D, a=a)
    bar(cv, t2, t3, 9, C_STEEL_D, a=a)
    joint(cv, t2, 6, a)
    joint(cv, P, 15, a)


def arm_pt(th):
    """Top of the crank arm (rigid with the leg, pointing the opposite way from the wheel)."""
    return P - ARM * ldir(th)


def draw_actuator(cv, th, t, a, hl=0.0, powered=False):
    E = arm_pt(th)
    d = E - C
    Ld = float(np.linalg.norm(d))
    u = d / Ld
    body_len = min(118.0, Ld - 34)
    p_body = C + u * body_len
    pr = pressure(t) / 3000.0
    fluid = mix(hx("#4b5566"), AMBER, pr)
    bar(cv, P, E, 20, C_STEEL, a=a)                                       # crank arm
    bar(cv, p_body - u * 20, E, 11, hx("#d9e1ec"), a=a)                  # rod
    bar(cv, C, p_body, 30, mix(C_STEEL_D, hx("#7a5a1a"), pr), a=a, hl=hl, hl_c=AMBER)
    cv.drawLine(C[0] + u[0] * 12, C[1] + u[1] * 12, p_body[0] - u[0] * 10, p_body[1] - u[1] * 10,
                paint(fluid, a=a * (0.35 + 0.55 * pr), stroke=12, cap=skia.Paint.kRound_Cap))
    if powered and pr > 0.2:
        n = 5
        for i in range(n):
            f = ((t * 2.2 + i / n) % 1.0)
            q = C + u * (12 + f * (body_len - 22))
            cv.drawCircle(q[0], q[1], 4.5, paint(INK, a=a * 0.8 * pr))
    joint(cv, C, 11, a)
    joint(cv, E, 10, a)
    hp_ = np.array([[C[0] - 4, C[1] - 14], [C[0] + 20, C[1] - 46], [C[0] + 160, C[1] - 52], [C[0] + 520, C[1] - 96]])
    cv.drawPath(poly_path(hp_, close=False), paint(fluid, a=a * (0.5 + 0.5 * pr), stroke=6,
                                                   cap=skia.Paint.kRound_Cap, join=skia.Paint.kRound_Join))


def draw_brace(cv, th, side, a, hl=0.0, spring_hl=0.0, stop_hl=0.0, stop_c=GREEN):
    B = on_leg(th, D_B)
    K = knee(th, side)
    bar(cv, A, K, 22, C_STEEL, a=a, hl=hl)
    bar(cv, K, B, 22, C_STEEL, a=a, hl=hl)
    # stop block on the upper link just behind the knee (lower side = past-centre side)
    uA = (K - A) / (np.linalg.norm(K - A) + 1e-9)
    dAB = B - A
    uAB = dAB / (np.linalg.norm(dAB) + 1e-9)
    nfold = np.array([-uAB[1], uAB[0]])
    sp = K - uA * 30 - nfold * 17
    cv.save()
    cv.translate(sp[0], sp[1])
    cv.rotate(math.degrees(math.atan2(uA[1], uA[0])))
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-14, -9, 28, 18), 4, 4)
    if stop_hl > 0:
        cv.drawRRect(rr, paint(stop_c, a=0.6 * a * stop_hl, stroke=14, blur=8))
    cv.drawRRect(rr, paint(mix(hx("#5d6879"), stop_c, stop_hl), a=a))
    cv.restore()
    # lock spring from the lower link to the leg (pulls the knee towards past-centre)
    q1 = K + (B - K) * 0.35
    q2 = on_leg(th, D_B + 120)
    pts = []
    for i in range(61):
        uu = i / 60
        p = q1 + (q2 - q1) * uu
        dd = (q2 - q1) / (np.linalg.norm(q2 - q1) + 1e-9)
        nn = np.array([-dd[1], dd[0]])
        amp = 9.0 if 0.12 < uu < 0.88 else 0.0
        pts.append(p + nn * amp * math.sin(uu * 9 * TAU))
    if spring_hl > 0:
        cv.drawPath(poly_path(np.array(pts), close=False), paint(YEL, a=0.6 * a * spring_hl, stroke=12, blur=6))
    cv.drawPath(poly_path(np.array(pts), close=False), paint(mix(hx("#c8d2e0"), YEL, spring_hl), a=a, stroke=3.5))
    joint(cv, A, 12, a)
    joint(cv, K, 13, a, c=hx("#e8eef7"))
    joint(cv, B, 11, a)
    return K


def draw_uplock(cv, th, t, a, hl=0.0):
    pin = on_leg(th, D_PIN)
    # pin on the leg
    cv.drawCircle(pin[0], pin[1], 13, paint(hx("#0d1220"), a=a))
    cv.drawCircle(pin[0], pin[1], 10, paint(YEL if hl > 0.3 else hx("#e8eef7"), a=a))
    # hook: pivots at HOOK, mouth wraps the pin from below when closed (rotation 0), swings up/out when open
    k = hook_angle(t)
    rot = -62.0 * k
    cv.save()
    cv.translate(HOOK[0], HOOK[1])
    cv.rotate(rot)
    pts = np.array([[-12, -10], [12, -10], [6, 40], [-14, 66], [-46, 66], [-52, 50], [-34, 50], [-22, 38],
                    [-12, 20]], float)
    if hl > 0:
        cv.drawPath(poly_path(pts), paint(YEL, a=0.55 * a * hl, stroke=14, blur=8))
    cv.drawPath(poly_path(pts), paint(mix(C_STEEL, hx("#ffe9a0"), 0.4 * hl), a=a))
    cv.drawPath(poly_path(pts), paint(hx("#0d1220"), a=a, stroke=2.5))
    cv.restore()
    joint(cv, HOOK, 9, a)
    # spring keeping the hook closed
    sp0, sp1 = HOOK + np.array([10, -8]), HOOK + np.array([70, -40])
    pts2 = []
    for i in range(41):
        uu = i / 40
        p = sp0 + (sp1 - sp0) * uu
        pts2.append(p + np.array([0.5, 1.0]) * 6 * math.sin(uu * 7 * TAU) * (0.12 < uu < 0.88))
    cv.drawPath(poly_path(np.array(pts2), close=False), paint(hx("#c8d2e0"), a=0.8 * a, stroke=2.5))


# ================================================================== HOOK: dusk final approach, side-on airliner
HZ = 1150


def draw_sky(cv, t):
    p = skia.Paint()
    p.setShader(lin_grad((0, 0), (0, HZ), [hx("#0a1224"), hx("#1c2f56"), hx("#6b4a63"), hx("#e48a4c")],
                         [0, 0.45, 0.82, 1.0]))
    cv.drawRect(skia.Rect.MakeLTRB(0, 0, W, H), p)
    look.bloom(cv, 860, HZ - 30, 50, hx("#ffcf8a"), a=0.85)
    # cloud deck below (scrolls right: plane flies left)
    rng = np.random.default_rng(4)
    off = t * 160
    for layer, (y, c, sp, a) in enumerate(((HZ - 10, hx("#5a4660"), 0.6, 0.9), (HZ + 60, hx("#3a3550"), 1.0, 0.95),
                                           (HZ + 170, hx("#252a40"), 1.5, 1.0))):
        xs = rng.uniform(0, W + 400, 9)
        for x in xs:
            xx = (x + off * sp) % (W + 400) - 200
            r = rng.uniform(70, 140)
            cv.drawCircle(xx, y, r, paint(c, a=a))
        cv.drawRect(skia.Rect.MakeLTRB(0, y, W, H), paint(c, a=a))
    # far runway lights
    for j in range(9):
        x = 140 + j * 95 + 4 * math.sin(t)
        cv.drawCircle(x, HZ + 330, 4, paint(hx("#ffe9b0"), a=0.7))


PLANE_O = np.array([540.0, 820.0])


def plane_pos(t):
    return PLANE_O + np.array([-8 * t, 10 * t + 4 * math.sin(t * 1.3)])


def hook_gear(t):
    """0 = up, 1 = down in the hook: free-falls from 'comes', settles on 'locks'."""
    k = lin(t, T_COMES - 0.05, T_LOCKS_H - 0.05)
    th = 1 - k * k
    if t > T_LOCKS_H - 0.05:
        q = t - (T_LOCKS_H - 0.05)
        return 1.0 - 0.0 + 0.0 * q, 0.06 * math.sin(q * 18) * math.exp(-q * 8)
    return 1 - th, 0.0


def draw_plane(cv, t):
    o = plane_pos(t)
    cv.save()
    cv.translate(o[0], o[1])
    cv.rotate(-2.0)
    # fuselage
    body = skia.Path()
    body.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-430, -58, 380, 58), 58, 58))
    gp = skia.Paint(AntiAlias=True)
    gp.setShader(lin_grad((0, -58), (0, 58), [hx("#7d93b5"), hx("#3b4d6c"), hx("#1d2840")]))
    cv.drawPath(body, gp)
    cv.drawPath(body, paint(hx("#a9bde0"), a=0.6, stroke=2))
    # tail cone + fin + stabiliser
    tail = np.array([[330, -58], [470, -36], [480, -10], [380, 58]], float)
    cv.drawPath(poly_path(tail), gp)
    fin = np.array([[330, -56], [420, -220], [470, -220], [460, -40]], float)
    fp = skia.Paint(AntiAlias=True)
    fp.setShader(lin_grad((0, -220), (0, -40), [hx("#566c90"), hx("#2c3b58")]))
    cv.drawPath(poly_path(fin), fp)
    cv.drawPath(poly_path(fin), paint(hx("#a9bde0"), a=0.5, stroke=2))
    cv.drawPath(poly_path(np.array([[380, -20], [500, -46], [520, -36], [430, -6]], float)),
                paint(hx("#33435f")))
    # cockpit + windows
    cv.drawPath(poly_path(np.array([[-405, -28], [-370, -40], [-340, -40], [-352, -18]], float)),
                paint(hx("#bcd2f0"), a=0.85))
    for i in range(16):
        x = -300 + i * 38
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, -30, 16, 20), 7, 7), paint(hx("#ffe2a8"), a=0.75))
    # nose gear (swings forward-down) and main gear (inward; seen from the side the leg grows downward)
    g, wob = hook_gear(t)
    th_n = (1 - g) * 90 + wob * 40
    nb = np.array([-300.0, 52.0])
    nd = np.array([-math.sin(th_n * D2R), math.cos(th_n * D2R)])
    na = nb + nd * 82
    if g > 0.02:
        cv.drawLine(nb[0], nb[1], na[0], na[1], paint(hx("#c7d0dd"), stroke=9, cap=skia.Paint.kRound_Cap))
        cv.drawCircle(na[0], na[1], 22, paint(C_RUBBER))
        cv.drawCircle(na[0], na[1], 9, paint(hx("#8592a6")))
    mb = np.array([30.0, 60.0])
    ml = 118 * max(0.0, math.sin(min(1.0, g + wob) * math.pi / 2))
    if ml > 4:
        ma = mb + np.array([0, ml])
        cv.drawLine(mb[0], mb[1], ma[0], ma[1], paint(hx("#c7d0dd"), stroke=14, cap=skia.Paint.kRound_Cap))
        for dx in (-26, 26):
            cv.drawCircle(ma[0] + dx, ma[1], 34, paint(C_RUBBER))
            cv.drawCircle(ma[0] + dx, ma[1], 14, paint(hx("#8592a6")))
    # wing (side view: a long swept shape across the body) + engine
    wing = np.array([[-90, 22], [120, 30], [300, 74], [270, 82], [40, 52], [-120, 44]], float)
    wpp = skia.Paint(AntiAlias=True)
    wpp.setShader(lin_grad((0, 20), (0, 84), [hx("#4a5f80"), hx("#1e2a42")]))
    cv.drawPath(poly_path(wing), wpp)
    eng = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-150, 50, 10, 108), 29, 29)
    cv.drawRRect(eng, paint(hx("#2d3b55")))
    cv.drawRRect(eng, paint(hx("#a9bde0"), a=0.5, stroke=2))
    cv.drawCircle(-150, 79, 27, paint(hx("#0e1422")))
    # lights
    look.bloom(cv, -150 + 20, 120, 8, hx("#fff1c9"), a=0.9)
    blink = 0.5 + 0.5 * math.sin(t * 9)
    look.bloom(cv, 452, -222, 7, RED, a=0.5 + 0.5 * blink)
    gl = win(t, T_LOCKS_H - 0.1, T_WHAT + 0.3, 0.1, 0.4)
    if gl > 0:
        cv.drawCircle(mb[0], mb[1] + 100, 80, paint(GREEN, a=0.35 * gl, blur=24))
    cv.restore()


def gear_lamps(cv, cx, cy, s, on, a, label=True):
    """Cockpit gear panel: nose lamp on top, two main lamps below."""
    if a <= 0:
        return
    w, h = 230 * s, 170 * s
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(cx - w / 2, cy - h / 2, w, h), 18 * s, 18 * s)
    cv.drawRRect(rr, paint(hx("#0b111c"), a=0.95 * a))
    cv.drawRRect(rr, paint(mix(hx("#3a4252"), GREEN, max(on)), a=a, stroke=3))
    pos = [(cx, cy - 30 * s), (cx - 62 * s, cy + 34 * s), (cx + 62 * s, cy + 34 * s)]
    for (x, y), o in zip(pos, on):
        cv.drawCircle(x, y, 26 * s, paint(hx("#1a2230"), a=a))
        if o > 0:
            cv.drawCircle(x, y, 34 * s, paint(GREEN, a=0.6 * a * o, blur=12 * s))
            cv.drawCircle(x, y, 24 * s, paint(mix(hx("#1a2230"), GREEN, o), a=a))
            cv.drawCircle(x - 7 * s, y - 7 * s, 7 * s, paint(hx("#e6ffef"), a=0.6 * a * o))
        cv.drawCircle(x, y, 26 * s, paint(hx("#4a5568"), a=a, stroke=2))
    if label:
        draw_text(cv, "GEAR", cx, cy - h / 2 - 14 * s, font("inter_xb", 22 * s), MUTED, a=a, align="center",
                  tracking=3)


def hyd_bar(cv, t, a, x0=110.0, y=1235.0, w=520.0):
    if a <= 0:
        return
    k = 1 - ease(lin(t, T_LOSES - 0.05, T_POWER + 0.35))
    c = mix(RED, AMBER, k)
    draw_text(cv, "HYDRAULICS", x0, y - 34, font("inter_xb", 26), MUTED, a=a, tracking=3)
    draw_text(cv, f"{int(round(3000 * k / 10.0)) * 10:,} PSI", x0 + w, y - 34, font("inter_blk", 34), c, a=a,
              align="right")
    cv.drawLine(x0, y, x0 + w, y, paint(hx("#263043"), a=a, stroke=18, cap=skia.Paint.kRound_Cap))
    if k > 0.01:
        cv.drawLine(x0, y, x0 + w * k, y, paint(c, a=a, stroke=18, cap=skia.Paint.kRound_Cap))
    if k < 0.05:
        fl = 0.5 + 0.5 * math.sin(t * 12)
        draw_text(cv, "FAILED", x0, y + 50, font("inter_blk", 30), RED, a=a * (0.6 + 0.4 * fl), tracking=4)


def draw_hook(cv, t, k):
    if k <= 0:
        return
    zoom = ease(lin(t, T_WHAT - 0.05, T_REALLY + 0.25))
    cv.saveLayerAlpha(None, int(255 * k))
    cv.save()
    if zoom > 0:
        o = plane_pos(t) + np.array([30, 150])
        z = 1 + 5.0 * zoom
        cv.translate(o[0], o[1])
        cv.scale(z, z)
        cv.translate(-o[0], -o[1])
    draw_sky(cv, t)
    draw_plane(cv, t)
    cv.restore()
    la = 1 - zoom
    if la > 0:
        hyd_bar(cv, t, la * appear(t, 0.1))
        on = [ease(lin(t, T_LOCKS_H - 0.05 + 0.08 * i, T_LOCKS_H + 0.15 + 0.08 * i)) for i in range(3)]
        gear_lamps(cv, 800, 1255, 0.9, on, la * appear(t, 0.1))
        qk = appear(t, T_WITH)
        if qk > 0:
            s = 0.6 + 0.4 * eback(lin(t, T_WITH - 0.1, T_WITH + 0.3))
            cv.save()
            cv.translate(870, 1010)
            cv.scale(s, s)
            draw_text(cv, "?", 0, 60, font("inter_blk", 170), YEL, a=qk * la, align="center", glow=16)
            cv.restore()
    cv.restore()


# ================================================================== schematic
def schem_k(t):
    """Fade/scale of the schematic: comes in from the zoom, dips at the jump cut in the key beat."""
    a = ease(lin(t, T_REALLY - 0.2, T_WORKS + 0.2))
    cut = 1 - 0.85 * win(t, T_CUT - 0.25, T_CUT + 0.25, 0.25, 0.25)
    return a * cut * (1 - current.ending_k(t))


def draw_schematic(cv, t, a):
    if a <= 0:
        return
    th, side, powered = gear_state(t)
    zin = ease(lin(t, T_REALLY - 0.2, T_WORKS + 0.2))
    s = 0.7 + 0.3 * zin
    cv.save()
    cv.translate(420, 860)
    cv.scale(s, s)
    cv.translate(-420, -860)
    cv.saveLayerAlpha(None, int(255 * clamp(a)))
    # runway: there before takeoff, drops away on "takeoff"; back for the landing-load beat and the outro
    ga = (1 - ease(lin(t, T_TAKEOFF, T_SWINGS + 0.2))) + win(t, T_LOCK_L - 0.2, T_KEY, 0.3, 0.2) + \
        appear(t, T_OUTRO - 0.1)
    gy = GROUND_Y + 260 * ease(lin(t, T_TAKEOFF, T_SWINGS + 0.2)) * (t < T_RE)
    if ga > 0:
        cv.drawRect(skia.Rect.MakeLTRB(60, gy, 940, gy + 90), paint(hx("#141a24"), a=0.95 * clamp(ga)))
        cv.drawLine(60, gy, 940, gy, paint(hx("#6b7891"), a=clamp(ga), stroke=4))
        for j in range(6):
            x = 90 + j * 160
            cv.drawLine(x, gy + 40, x + 80, gy + 40, paint(hx("#d9d2b8"), a=0.5 * clamp(ga), stroke=6))
    xr = 1.0
    draw_airframe(cv, 1.0, xray=xr)
    hl_leg = win(t, T_LEG - 0.1, T_LEG + 0.9, 0.2, 0.4)
    hl_act = win(t, T_ACTUATOR - 0.1, T_SWINGS + 0.6, 0.2, 0.4) + win(t, T_PUSHES - 0.1, T_DOWNW + 0.4, 0.2, 0.3)
    hl_brace = win(t, T_BRACE - 0.15, T_HALVES + 0.9, 0.2, 0.4) + win(t, T_SPRINGS - 0.1, T_CENTER + 0.5, 0.2, 0.3)
    hl_hook = win(t, T_UPLOCK - 0.1, T_PIN + 0.8, 0.2, 0.4) + win(t, T_RELEASES - 0.1, T_UPLOCKS + 0.6, 0.2, 0.3) \
        + win(t, T_LETS - 0.1, T_LETS + 0.6, 0.2, 0.3)
    stop_hl = win(t, T_STOP - 0.1, T_KEY, 0.2, 0.3) + win(t, T_LOCK_K - 0.1, T_CENTER + 0.6, 0.15, 0.4)
    spring_hl = win(t, T_SPRING - 0.1, T_LIGHT + 0.3, 0.2, 0.3) + win(t, T_SPRINGS - 0.1, T_CENTER + 0.4, 0.2, 0.3)
    draw_actuator(cv, th, t, 1.0, hl=clamp(hl_act), powered=powered)
    draw_brace(cv, th, side, 1.0, hl=clamp(hl_brace), spring_hl=clamp(spring_hl), stop_hl=clamp(stop_hl))
    draw_leg(cv, th, 1.0, hl=hl_leg)
    draw_tyres(cv, th, 1.0)
    draw_uplock(cv, th, t, 1.0, hl=clamp(hl_hook))
    cv.restore()
    cv.restore()


def S(p, t):
    """Schematic point -> screen (after the zoom-in scale)."""
    zin = ease(lin(t, T_REALLY - 0.2, T_WORKS + 0.2))
    s = 0.7 + 0.3 * zin
    return (420 + (p[0] - 420) * s, 860 + (p[1] - 860) * s)


# ================================================================== overlays on the schematic
def labels(cv, t, ke):
    if t < T_WORKS:
        return
    th, side, _ = gear_state(t)
    brand.label(cv, t, "HYDRAULIC ACTUATOR", S(C + (arm_pt(th) - C) * 0.3, t), (78, 720), AMBER,
                T_ACTUATOR - 0.1, T_UPL_L - 0.1)
    brand.label(cv, t, "LEG", S(on_leg(th, 330), t), (78, 1000), STEEL, T_LEG - 0.1, T_UPL_L - 0.1)
    brand.label(cv, t, "WHEEL WELL", S((640, 700), t), (78, 820), CYAN, T_WELL - 0.1, T_UPL_L - 0.1)
    brand.label(cv, t, "UPLOCK HOOK", S(HOOK + np.array([-20, 50]), t), (920, 850), YEL, T_HOOKW - 0.1,
                T_DOWN_L - 0.1, align="right")
    brand.label(cv, t, "PIN", S(on_leg(th, D_PIN), t), (78, 820), YEL, T_PIN - 0.1, T_DOWN_L - 0.1)
    K = knee(th, side)
    brand.label(cv, t, "SIDE BRACE", S((A + K) / 2, t), (78, 400), CYAN, T_BRACE - 0.1, T_LOCK_L - 0.1)
    brand.label(cv, t, "LOCK SPRING", S(K + (on_leg(th, D_B) - K) * 0.6 + np.array([0, 40]), t), (78, 760),
                YEL, T_SPRING - 0.1, T_KEY - 0.1)
    brand.label(cv, t, "UPLOCK", S(HOOK + np.array([-20, 50]), t), (920, 1260), YEL, T_RELEASES - 0.1,
                T_FALLS + 0.3, align="right")
    # less-drag chip
    kd = win(t, T_DRAG - 0.1, T_UPL_L + 0.2, 0.25, 0.3) * ke
    if kd > 0:
        brand.chips(cv, kd, 1330, [("LESS DRAG", appear(t, T_DRAG))], center=True)
    # stays up: pin/hook check
    ks = win(t, T_STAYS - 0.1, T_DOWN_L, 0.25, 0.3) * ke
    if ks > 0:
        brand.chips(cv, ks, 1330, [("HELD BY THE HOOK", appear(t, T_FADES))], center=True)


def weight_overlay(cv, t, ke):
    k = win(t, T_WEIGHT - 0.2, T_BRACE_L + 0.1, 0.3, 0.3) * ke
    if k <= 0:
        return
    p0, p1 = S((330, 330), t), S((330, 540), t)
    arrow(cv, p0, p1, RED, a=k, w=16, head=40)
    pill(cv, p0[0] + 36, p0[1] + 40, "WEIGHT OF THE PLANE", font("inter_xb", 26), INK, border=RED, a=k, tracking=1.5)
    # red ghost of the leg folding inward
    kg = win(t, T_FOLDING - 0.1, T_BRACE_L + 0.1, 0.3, 0.3) * ke
    if kg > 0:
        wob = 22 + 6 * math.sin((t - T_FOLDING) * 5)
        cv.save()
        zin = 1.0
        q0 = S(P, t)
        q1 = S(on_leg(wob, LEG), t)
        dashed(cv, q0, q1, RED, a=0.8 * kg, w=6)
        cv.drawCircle(q1[0], q1[1], 16, paint(RED, a=0.6 * kg))
        draw_text(cv, "FOLD?", q1[0] + 30, q1[1] + 10, font("inter_blk", 34), RED, a=kg, tracking=2)
        cv.restore()
    qk = win(t, T_PLANE - 0.3, T_BRACE_L + 0.1, 0.25, 0.3) * ke
    if qk > 0:
        draw_text(cv, "?", 800, 1180, font("inter_blk", 200), YEL, a=qk, align="center", glow=16)


MAG = (810.0, 950.0, 112.0, 2.4)     # knee magnifier: cx, cy, r, zoom


def knee_mag(cv, t, ke):
    k = win(t, T_HALVES - 0.2, T_KEY - 0.05, 0.3, 0.3) * ke
    if k <= 0:
        return
    th, side, _ = gear_state(t)
    K = knee(th, side)
    Bp = on_leg(th, D_B)
    cx, cy, r, z = MAG
    ks = S(K, t)
    cv.drawLine(ks[0], ks[1], cx - r * 0.8, cy - r * 0.6, paint(YEL, a=0.6 * k, stroke=2.5))
    cv.save()
    path = skia.Path()
    path.addCircle(cx, cy, r)
    cv.clipPath(path, doAntiAlias=True)
    cv.drawCircle(cx, cy, r, paint(hx("#070b12"), a=0.95 * k))
    cv.saveLayerAlpha(None, int(255 * k))
    cv.translate(cx, cy)
    cv.scale(z, z)
    cv.translate(-K[0], -K[1])
    # straight line A-B (dashed), then the links
    dashed(cv, A, Bp, YEL, a=0.95, w=2.6, on=7, off=5)
    stop_hl = win(t, T_STOP - 0.1, T_KEY, 0.2, 0.3)
    draw_brace(cv, th, side, 1.0, stop_hl=stop_hl)
    cv.restore()
    cv.restore()
    cv.drawCircle(cx, cy, r, paint(YEL, a=k, stroke=4))
    ang = knee_angle(th, side)
    if ang > 0.3:
        txt, c = f"{ang:.0f}\u00b0 FOLDED", CYAN
    elif ang > -0.3:
        txt, c = "STRAIGHT", YEL
    else:
        txt, c = f"{-ang:.0f}\u00b0 PAST STRAIGHT", GREEN
    pill(cv, cx, cy + r + 34, txt, font("inter_xb", 24), INK, border=c, a=k, align="center", tracking=1.5)
    draw_text(cv, "KNEE", cx, cy - r - 16, font("inter_xb", 22), YEL, a=k, align="center", tracking=4)


def load_overlay(cv, t, ke):
    k = win(t, T_LOAD - 0.2, T_KEY - 0.05, 0.3, 0.3) * ke
    if k <= 0:
        return
    th, side, _ = gear_state(t)
    ax = on_leg(th, LEG)
    base = S((ax[0], GROUND_Y + 80), t)
    tip = S((ax[0], GROUND_Y - 30), t)
    push = 0.85 + 0.15 * math.sin((t - T_LOAD) * 6)
    arrow(cv, base, (tip[0], base[1] - (base[1] - tip[1]) * push), RED, a=k, w=14, head=34)
    pill(cv, base[0] + 120, base[1] - 30, "LANDING LOAD", font("inter_xb", 26), INK, border=RED, a=k,
         align="left", tracking=1.5)
    # knee pushed towards the stop (away from the fold side)
    kh = win(t, T_HARDER - 0.2, T_KEY - 0.05, 0.25, 0.3) * ke
    if kh > 0:
        K = knee(th, side)
        B = on_leg(th, D_B)
        d = B - A
        u = d / np.linalg.norm(d)
        n = np.array([-u[1], u[0]])      # +n = fold side
        p0 = K + n * 10
        p1 = K - n * (60 + 8 * math.sin((t - T_HARDER) * 7))
        arrow(cv, S(p0, t), S(p1, t), GREEN, a=kh, w=9, head=22)
        kc = appear(t, T_STOP2)
        if kc > 0:
            cx, cy, r, _ = MAG
            check_icon(cv, cx + r - 6, cy - r + 6, 30, GREEN, a=kh * kc)
        kn = win(t, T_NOT - 0.1, T_SPRING, 0.2, 0.3) * ke
        if kn > 0:
            pf = K + n * 70
            q = S(pf, t)
            cross_icon(cv, q[0], q[1], 24, RED, a=kn)


def lamps_overlay(cv, t, ke):
    k = win(t, T_LIGHT - 0.3, T_KEY - 0.05, 0.3, 0.3) * ke
    kk = win(t, T_THREE - 0.4, T_END + 0.1, 0.3, 0.2) * ke
    if k > 0:
        on = [appear(t, T_GREEN)] * 3
        gear_lamps(cv, 545, 1130, 0.8, on, k)
    if kk > 0:
        on = [ease(lin(t, T_THREE - 0.1 + 0.15 * i, T_THREE + 0.15 + 0.15 * i)) for i in range(3)]
        s = 1.1 + 0.06 * math.sin((t - T_GREENS) * 8) * appear(t, T_GREENS)
        gear_lamps(cv, 770, 1010, s * 1.15, on, kk)


def handle_inset(cv, t, ke):
    k = win(t, T_PILOTS - 0.2, T_FALLS + 0.4, 0.3, 0.35) * ke
    if k <= 0:
        return
    cx, cy, w, h = 810.0, 1060.0, 240.0, 250.0
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(cx - w / 2, cy - h / 2, w, h), 20, 20)
    cv.drawRRect(rr, paint(hx("#0b111c"), a=0.95 * k))
    cv.drawRRect(rr, paint(YEL, a=k, stroke=3))
    draw_text(cv, "MANUAL", cx, cy - h / 2 + 40, font("inter_xb", 22), MUTED, a=k, align="center", tracking=3)
    draw_text(cv, "EXTENSION", cx, cy - h / 2 + 66, font("inter_xb", 22), MUTED, a=k, align="center", tracking=3)
    pullk = ease(lin(t, T_PULL - 0.05, T_HANDLE + 0.2))
    floor_y = cy + 70
    cv.drawLine(cx - 90, floor_y, cx + 90, floor_y, paint(hx("#4a5568"), a=k, stroke=4))
    hy = floor_y - 10 - 70 * pullk
    cv.drawLine(cx, floor_y + 20, cx, hy, paint(hx("#c8d2e0"), a=k, stroke=6))
    rr2 = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(cx - 55, hy - 26, 110, 30), 12, 12)
    cv.drawRRect(rr2, paint(mix(RED, YEL, 0.3), a=k))
    cv.drawRRect(rr2, paint(hx("#0d1220"), a=k, stroke=2))
    if pullk > 0.1:
        arrow(cv, (cx + 85, floor_y - 10), (cx + 85, floor_y - 10 - 70 * pullk), YEL, a=k * pullk, w=5, head=14,
              glow=False)
    # cable to the uplock
    kc = win(t, T_RELEASES - 0.25, T_FALLS + 0.4, 0.2, 0.35) * ke
    if kc > 0:
        q = S(HOOK, t)
        dashed(cv, (cx - 40, cy - h / 2), (q[0] - 10, q[1] + 40), YEL, a=kc, w=4)


def gravity_overlay(cv, t, ke):
    k = win(t, T_FALLS - 0.1, T_SPRINGS + 0.1, 0.25, 0.3) * ke
    if k <= 0:
        return
    th, _, _ = gear_state(t)
    ax = S(on_leg(th, LEG), t)
    arrow(cv, (ax[0] - 150, ax[1] - 40), (ax[0] - 150, ax[1] + 110), YEL, a=k, w=12, head=30)
    pill(cv, ax[0] - 150, ax[1] - 80, "GRAVITY", font("inter_xb", 26), INK, border=YEL, a=k, align="center",
         tracking=2)


def draw_header(cv, t):
    k = win(t, T_REALLY, T_END, 0.3, 0.3)
    sec = [(0, "", RED), (T_UP_L, "RETRACTION", CYAN), (T_UPL_L, "UPLOCK", YEL),
           (T_PRESSURE, "PRESSURE OFF · STILL UP", YEL), (T_DOWN_L, "EXTENSION", CYAN), (T_RE, "WHAT HOLDS IT?", RED),
           (T_BRACE_L, "OVER-CENTER BRACE", CYAN), (T_LOCK_L, "LOAD LOCKS IT", GREEN), (T_GREEN, "DOWN & LOCKED", GREEN),
           (T_KEY, "NO HYDRAULICS", RED), (T_FALLS, "GRAVITY FREE-FALL", YEL), (T_LOCK_K, "DOWN & LOCKED", GREEN)]
    txt, c = "", RED
    for ts, s, cc in sec:
        if t >= ts - 0.1:
            txt, c = s, cc
    if txt:
        brand.status_pill(cv, k, txt, c)
    pk = win(t, T_WORKS, T_END, 0.3, 0.3)
    if pk > 0:
        p = pressure(t)
        c = AMBER if p > 300 else RED
        brand.readout(cv, pk, f"{int(round(p / 10.0)) * 10:,}", "PSI · HYDRAULICS", frac=p / 3000.0, bar_color=c)
    na = win(t, T_BRACE_L, T_LOCK_L, 0.3, 0.3)
    if na > 0:
        brand.note(cv, "REPLAY · ANIMATION SLOWED", na)
    sa = win(t, T_WORKS, T_RE, 0.3, 0.3)
    if sa > 0:
        draw_text(cv, "FRONT VIEW · SIMPLIFIED · NOT TO SCALE", 70, 312, font("inter_sb", 18),
                  MUTED, a=0.85 * sa, tracking=2)
    ca = win(t, T_CUT - 0.05, T_PULL, 0.2, 0.3)
    if ca > 0:
        pill(cv, 540, 1330, "GEAR UP · HYDRAULICS LOST", font("inter_xb", 28), INK, border=RED, a=ca,
             align="center", tracking=2)


# ================================================================== draw
def draw(cv, t):
    ke = 1 - current.ending_k(t)
    draw_hook(cv, t, win(t, -1, T_REALLY + 0.3, 0.0, 0.4))
    draw_schematic(cv, t, schem_k(t))
    if t > T_WORKS - 0.3:
        labels(cv, t, ke)
        weight_overlay(cv, t, ke)
        knee_mag(cv, t, ke)
        load_overlay(cv, t, ke)
        handle_inset(cv, t, ke)
        gravity_overlay(cv, t, ke)
        lamps_overlay(cv, t, ke)
    brand.stamp(cv, t, "LOCKED UP", T_GRABS - 0.05, dur=T_PIN - T_GRABS + 0.5, center=(540, 1330), color=YEL,
                bg=hx("#2a2405"))
    brand.stamp(cv, t, "PAST CENTER", T_PAST - 0.05, dur=T_LOCK_L - T_PAST, center=(540, 1330), color=GREEN,
                bg=hx("#06281a"))
    brand.stamp(cv, t, "DOWN & LOCKED", T_LOCK_K, dur=T_OUTRO - T_LOCK_K - 0.1, center=(540, 1330), color=GREEN,
                bg=hx("#06281a"))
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


def _airflow(dur):
    """Airflow over an airliner on approach: broadband rush + a faint fan drone; gear-down roar after 'comes'."""
    rng = np.random.default_rng(2)
    n = int(dur * SR)
    tt = np.arange(n) / SR
    rush = _filt(rng.standard_normal(n), 900) - 0.6 * _filt(rng.standard_normal(n), 120)
    drone = 0.18 * np.sin(TAU * 118 * tt) + 0.1 * np.sin(TAU * 236 * tt + 1)
    gear = np.clip((tt - T_COMES) / 0.6, 0, 1) * _filt(rng.standard_normal(n), 450) * 0.8
    env = np.minimum(1, tt / 0.05) * np.minimum(1, (dur - tt) / 0.4)
    return _norm((rush + drone + gear) * env, 0.75)


def _pump(dur):
    """Hydraulic power unit whine while an actuator moves: a pitched tone with harmonics and a little hiss."""
    rng = np.random.default_rng(5)
    n = int(dur * SR)
    tt = np.arange(n) / SR
    f = 410 + 30 * np.minimum(1, tt / 0.3)
    ph = np.cumsum(f) / SR
    x = np.sin(TAU * ph) + 0.45 * np.sin(2 * TAU * ph) + 0.2 * np.sin(3 * TAU * ph + 0.5)
    x += 0.15 * _filt(rng.standard_normal(n), 3000, "high")
    env = np.minimum(1, tt / 0.12) * np.minimum(1, (dur - tt) / 0.25)
    return _norm(x * env, 0.7)


def _latch():
    """Uplock latch: two quick metallic clicks."""
    rng = np.random.default_rng(9)
    n = int(0.35 * SR)
    tt = np.arange(n) / SR
    x = np.zeros(n)
    for t0, g in ((0.0, 1.0), (0.06, 0.6)):
        m = tt >= t0
        q = np.maximum(0, tt - t0)
        x += m * g * (_filt(rng.standard_normal(n), 2500, "high") * np.exp(-q / 0.004)
                      + 0.6 * np.sin(TAU * 2400 * q) * np.exp(-q / 0.03))
    return _norm(x, 0.85)


def _thunk():
    """Over-centre lock: a heavy steel thunk."""
    rng = np.random.default_rng(12)
    n = int(0.9 * SR)
    tt = np.arange(n) / SR
    x = _filt(rng.standard_normal(n), 260) * np.exp(-tt / 0.07) * 3
    for f, d, g in ((180, 0.2, 0.8), (630, 0.09, 0.4), (1450, 0.05, 0.25)):
        x += g * np.sin(TAU * f * tt) * np.exp(-tt / d)
    x += _filt(rng.standard_normal(n), 3000, "high") * np.exp(-tt / 0.005)
    return _norm(x, 0.9)


def _freefall(dur):
    """Gear dropping into the airflow: rising air rush with a loose rattle."""
    rng = np.random.default_rng(14)
    n = int(dur * SR)
    tt = np.arange(n) / SR
    k = tt / dur
    nz = rng.standard_normal(n)
    rush = ((1 - k) * _filt(nz, 600) + k * _filt(nz, 2100)) * (0.3 + 0.7 * k * k)
    rat = np.zeros(n)
    for t0 in np.arange(0.05, dur - 0.05, 0.11):
        m = tt >= t0
        rat += m * _filt(rng.standard_normal(n), 2200, "high") * np.exp(-np.maximum(0, tt - t0) / 0.008) * 0.3
    return _norm(rush + rat, 0.8)


def _make_sfx():
    import soundfile as sf
    os.makedirs(SFX_DIR, exist_ok=True)
    clips = {"airflow": _airflow(T_REALLY + 0.8), "pump_up": _pump(T_RET1 - T_UNL0 + 0.2),
             "pump_down": _pump(T_LK1 - T_EXT0 + 0.1), "pump_replay": _pump(T_RL1 - T_STRAIGHTEN + 0.3),
             "latch": _latch(), "thunk": _thunk(), "freefall": _freefall(T_FF1 - T_FF0 + 0.2)}
    for name, x in clips.items():
        sf.write(os.path.join(SFX_DIR, f"{name}.wav"), x, SR)


BEAT_ANCHOR = T_FALLS
MUSIC_START = T_WHAT


def sound():
    _make_sfx()
    sfx = [(0.0, "airflow", 0.4), (T_LOSES - 0.05, "whoosh_down", 0.25), (T_POWER, "impact", 0.3),
           (T_COMES - 0.05, "freefall", 0.3), (T_LOCKS_H - 0.05, "thunk", 0.5), (T_WITH - 0.1, "impact", 0.3),
           (T_WHAT - 0.1, "whoosh_big", 0.3), (T_TAKEOFF - 0.1, "whoosh_up", 0.2),
           (T_UNL0, "thunk", 0.3), (T_UNL0, "pump_up", 0.3), (T_WELL - 0.05, "tick", 0.25),
           (T_DRAG - 0.05, "tick", 0.3), (T_GRABS - 0.05, "latch", 0.5), (T_PIN - 0.05, "tick", 0.25),
           (T_PRESSURE, "hiss", 0.3), (T_LETS - 0.03, "latch", 0.45), (T_EXT0, "pump_down", 0.3),
           (T_EXT1 + 0.05, "thunk", 0.45), (T_WEIGHT - 0.1, "impact", 0.3), (T_PLANE - 0.05, "tick", 0.3),
           (T_BRACE_L - 0.1, "whoosh_down", 0.25), (T_STRAIGHTEN - 0.2, "pump_replay", 0.22),
           (T_STOP - 0.05, "thunk", 0.5), (T_LOAD - 0.05, "impact", 0.3), (T_STOP2 - 0.05, "clunk", 0.3),
           (T_SPRING - 0.05, "tick", 0.25), (T_GREEN - 0.05, "tick", 0.35), (T_KEY - 0.1, "whoosh_big", 0.3),
           (T_NOHYD - 0.05, "impact", 0.3), (T_PULL, "ratchet", 0.3), (T_RELEASES + 0.1, "latch", 0.5),
           (T_FF0, "freefall", 0.45), (T_FL1 - 0.2, "thunk", 0.6), (T_FL1 - 0.15, "impact_long", 0.35),
           (T_THREE - 0.05, "tick", 0.3), (T_GREENS - 0.05, "tick", 0.3), (T_LOCKED_O - 0.05, "clunk", 0.35)]
    return {"build": (T_KEY, T_FALLS), "drop": (T_FALLS, T_OUTRO - 0.05), "sfx": sfx, "music_gain": 0.5}
