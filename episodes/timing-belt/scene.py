"""What happens when a timing belt breaks (interference engines): visuals + sound plan.
Every cue is tied to a narration word via F(line, word).

Scenes
  HOOK   (hook)          Dawn motorway, side-on car driving left with an x-ray window on the engine bay: a tiny belt
                         drive spinning. On "snaps" the belt parts, ends whip loose, the cam pulley stops, the car
                         slows. Two dash lamps: WRECKED (red) / JUST STOPS (cyan), then a yellow "?".
  WHAT   (what)          Zoom through the x-ray window into the schematic.
  ENGINE (belt..snap)    One FRONT SCHEMATIC: cam pulley (40 teeth) above, crank pulley (20 teeth) below, toothed belt
                         loop, one cylinder cut away inside the loop (piston, rod, crank throw), head with ONE valve,
                         bucket tappet, spring and cam lobe. Real kinematics: slider-crank piston, cam = crank / 2,
                         valve lift from the lobe (open -10..230 deg crank, max at 110). Turn counters (crank 2 : cam 1).
                         SHARED SPACE band = crown at TDC .. valve face at full lift. Live graph (right): piston crown
                         and valve face height over the last 540 deg of crank: they enter the band, never together.
  SNAP   (snap)          Belt breaks on the right span; cam freezes with the valve almost fully open; crank keeps
                         turning; crown meets the valve face exactly at "slams": valve bends, crown cracks.
  FREE   (free)          Interference engine shrinks left (wrecked); a free-running twin (deck higher: full-lift valve
                         face above the crown at TDC) does the same snap and coasts past TDC with a green gap.
  WHY    (rehook,reason) "?"; then both cylinders on the compression stroke: the interference chamber is smaller,
                         so the charge is squeezed harder (brighter amber), chips MORE POWER / MORE EFFICIENCY.
  OUTRO  (outro)         Fresh engine running again, new belt glows, service tile 60,000-100,000 MILES, CHECK YOUR
                         MANUAL; "apart" pulses the belt and the band. End card.
Audio synthesized here (cruising engine note in the hook that dies at the snap, belt snap crack, metal strike at the
slam, soft valvetrain ticks while the schematic runs).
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
D2R = math.pi / 180

# ================================================================== cue times
T_SNAPS_H = F("hook", "snaps")
T_WRECKS = F("hook", "wrecks")
T_SPLIT = F("hook", "split")
T_ANOTHER = F("hook", "another")
T_STOPS_H = F("hook", "stops")
T_WHY = F("hook", "why")
T_WHAT = L("what")["start"]
T_REALLY = F("what", "really")
T_INSIDE = F("what", "inside")
T_BELT_L = L("belt")["start"]
T_TOOTHED = F("belt", "toothed")
T_BELT_W = F("belt", "belt")
T_CRANKSHAFT = F("belt", "crankshaft")
T_CAMSHAFT = F("belt", "camshaft")
T_HALF = F("belt", "half")
T_VALV_L = L("valves")["start"]
T_LOBES = F("valves", "lobes")
T_VALVES_W = F("valves", "valves")
T_OPEN = F("valves", "open")
T_SPRINGS = F("valves", "springs")
T_SHUT = F("valves", "shut")
T_STEP = F("valves", "step")
T_PISTON_V = F("valves", "piston")
T_KEY = L("key")["start"]
T_INTERF = F("key", "interference")
T_WIDE = F("key", "wide")
T_REACHES = F("key", "reaches")
T_SPACE = F("key", "space")
T_NEEDS = F("key", "needs")
T_SHARE = F("key", "share")
T_NEVER = F("key", "never")
T_SAMETIME = F("key", "time")
T_SNAP_L = L("snap")["start"]
T_BREAKS = F("snap", "breaks")
T_CAMSTOPS = F("snap", "stops")
T_HOLDING = F("snap", "holding")
T_CRANK_S = F("snap", "crank")
T_SPINNING = F("snap", "spinning")
T_SLAMS = F("snap", "slams")
T_BEND = F("snap", "bend")
T_PISTONS_B = F("snap", "pistons")
T_BREAK2 = F("snap", "break")
T_FREE_L = L("free")["start"]
T_FREE = F("free", "free")
T_ROOM = F("free", "room")
T_SPARE = F("free", "spare")
T_WIDE2 = F("free", "wide")
T_JSTOPS = F("free", "stops")
T_RE = L("rehook")["start"]
T_WHY2 = F("rehook", "why")
T_REASON = L("reason")["start"]
T_SHRINKS = F("reason", "shrinks")
T_CHAMBER = F("reason", "chamber")
T_HIGHER = F("reason", "higher")
T_COMPRESSION = F("reason", "compression")
T_POWER = F("reason", "power")
T_EFF = F("reason", "efficiency")
T_OUTRO = L("outro")["start"]
T_REPLACE = F("outro", "replace")
T_SIXTY = F("outro", "sixty")
T_MILES = F("outro", "miles")
T_APART = F("outro", "apart")

T_BREAK = T_BREAKS - 0.05          # belt parts
T_SLAM = T_SLAMS + 0.06            # crown meets the valve face


def appear(t, t0, d=0.4):
    return eout(lin(t, t0 - 0.15, t0 + d))


C_STEEL = hx("#aab4c3")
C_STEEL_D = hx("#5d6879")
C_DARK = hx("#1b2230")
C_BLOCK = hx("#2a3446")
C_RUBBER = hx("#171b22")
C_BORE = hx("#0c1119")

# ================================================================== geometry (engine-local px, crank centre = 0,0, y down)
R_CRANK = 58.0          # crank throw
ROD = 190.0
PIN_H = 42.0            # crown above the piston pin
PISTON_H = 80.0
BORE = 62.0             # piston half width
WALL = 20.0
Y_CAM = -560.0
RB = 34.0               # cam base circle
LMAX = 54.0             # valve lift
R_P1 = 140.0            # cam pulley (40 teeth)
R_P2 = 70.0             # crank pulley (20 teeth)
N_P1, N_P2 = 40, 20
TDC_CROWN = -(R_CRANK + ROD) - PIN_H          # -290
DECK_INT = TDC_CROWN - 26.0                   # interference: full-lift face at -262 (below the TDC crown)
DECK_FREE = TDC_CROWN - LMAX - 18.0           # free-running: full-lift face 18 px above the TDC crown
HEAD_TOP = -420.0
TAP_H = 24.0
VALVE_W = 34.0


def pin_y(th):
    s, c = math.sin(th * D2R), math.cos(th * D2R)
    return -(R_CRANK * c + math.sqrt(ROD * ROD - (R_CRANK * s) ** 2))


def crown_y(th):
    return pin_y(th) - PIN_H


def bump(x):
    return math.cos(math.pi * x / 2) ** 2 if abs(x) < 1 else 0.0


def lift_of(th):
    """Valve lift for crank angle th (deg, 720 cycle): opens at -10, max at 110, shut at 230."""
    d = (th - 110.0 + 360.0) % 720.0 - 360.0
    return LMAX * bump(d / 120.0)


# ---- crank angle history (slowed): fast while the parts are named, slow from the key beat, anchored so the
# ---- belt breaks at 125 deg (valve ~96% open) and the crown reaches the stuck valve exactly at T_SLAM.
TH_B = 125.0
L_B = lift_of(TH_B)


def _theta_c():
    y = DECK_INT + L_B
    th = TH_B
    while th < TH_B + 360:
        if th > 180 and crown_y(th) <= y:
            return th
        th += 0.01
    raise RuntimeError("no collision")


TH_C = _theta_c()
W_SLOW = (TH_C - TH_B) / (T_SLAM - T_BREAK)
W_FAST = 110.0     # tuned so the valve is fully open on "open" and seats on "shut"
_TS = np.arange(0.0, T_TOTAL + 1.0, 1 / 240)


def _omega(t):
    return W_FAST + (W_SLOW - W_FAST) * ease(lin(t, T_PISTON_V - 0.2, T_INTERF + 0.3))


_W = np.array([_omega(x) for x in _TS])
_CUM = np.concatenate([[0], np.cumsum((_W[1:] + _W[:-1]) / 2 * np.diff(_TS))])
_CUM_B = float(np.interp(T_BREAK, _TS, _CUM))


def theta_main(t):
    """Main engine crank angle (deg). Before the slam: the integrated speed history; after: stopped (tiny rebound)."""
    if t <= T_SLAM:
        return TH_B + float(np.interp(t, _TS, _CUM)) - _CUM_B
    k = t - T_SLAM
    return TH_C - 2.5 * math.sin(min(k, 0.5) / 0.5 * math.pi) * math.exp(-k * 3)


def main_state(t):
    th = theta_main(t)
    broke = t >= T_BREAK
    cam_th = TH_B if broke else th
    lift = L_B if broke else lift_of(th)
    return dict(th=th, cam_th=cam_th, lift=lift, deck=DECK_INT, broke=broke, t_break=T_BREAK,
                belt_s=(TH_B if broke else th) * D2R * R_P2,
                bent=ease(lin(t, T_SLAM, T_SLAM + 0.25)), crack=ease(lin(t, T_PISTONS_B - 0.1, T_PISTONS_B + 0.3)),
                hit=t >= T_SLAM, t_slam=T_SLAM)


# free-running twin: belt breaks at the start of "free", same frozen cam, crank coasts past TDC and stops
T_FB = T_FREE - 0.1
TH_F_END = TH_B + 330.0


def free_state(t):
    k = eout(lin(t, T_FB, T_JSTOPS + 0.2))
    th = TH_B + (TH_F_END - TH_B) * k
    if t < T_FB:
        th = TH_B - W_SLOW * (T_FB - t)
    broke = t >= T_FB
    lift = L_B if broke else lift_of(th)
    return dict(th=th, cam_th=TH_B if broke else th, lift=lift, deck=DECK_FREE, broke=broke, t_break=T_FB,
                belt_s=(TH_B if broke else th) * D2R * R_P2, bent=0.0, crack=0.0, hit=False, t_slam=1e9)


def fresh_state(t, th, deck):
    return dict(th=th, cam_th=th, lift=lift_of(th), deck=deck, broke=False, t_break=1e9, belt_s=th * D2R * R_P2,
                bent=0.0, crack=0.0, hit=False, t_slam=1e9)


def compress_theta(t):
    return 235.0 + 125.0 * ease(lin(t, T_SHRINKS - 0.4, T_COMPRESSION + 0.2))


# ================================================================== belt geometry
_SA = 1.0 * (R_P1 - R_P2) / (0 - Y_CAM)
_ALPHA = math.asin(_SA)


def _arc(cx, cy, r, a0, a1, n):
    return [np.array([cx + r * math.cos(a), cy + r * math.sin(a)]) for a in np.linspace(a0, a1, n)]


def make_belt():
    ca, sa = math.cos(_ALPHA), math.sin(_ALPHA)
    b0 = np.array([R_P2 * ca, -R_P2 * sa])            # right tangent on crank pulley (angle -alpha)
    a0 = np.array([R_P1 * ca, Y_CAM - R_P1 * sa])     # right tangent on cam pulley
    a1 = np.array([-R_P1 * ca, Y_CAM - R_P1 * sa])
    b1 = np.array([-R_P2 * ca, -R_P2 * sa])
    pts = [b0 + (a0 - b0) * u for u in np.linspace(0, 1, 40)]
    # cam arc: angle -alpha -> -(pi - alpha) through -pi/2 (top), counter-clockwise on screen = decreasing angle
    pts += _arc(0, Y_CAM, R_P1, -_ALPHA, -(math.pi - _ALPHA), 120)[1:]
    pts += [a1 + (b1 - a1) * u for u in np.linspace(0, 1, 40)][1:]
    # crank arc: angle pi + alpha (= -(pi - alpha)) -> 2 pi - alpha through pi/2 (bottom)... going down and round
    pts += _arc(0, 0, R_P2, -(math.pi - _ALPHA) + 2 * math.pi * 0, -(math.pi - _ALPHA) - (math.pi + 2 * _ALPHA), 80)[1:-1]
    return np.array(pts), (0, 39)


BELT, SPAN_R = make_belt()
_BSEG = np.linalg.norm(np.diff(np.vstack([BELT, BELT[:1]]), axis=0), axis=1)
_BCUM = np.concatenate([[0], np.cumsum(_BSEG)])
BELT_LEN = float(_BCUM[-1])
PITCH = TAU * R_P2 / N_P2


def belt_at(d):
    d = d % BELT_LEN
    i = int(np.searchsorted(_BCUM, d, side="right") - 1)
    i = min(i, len(BELT) - 1)
    p0, p1 = BELT[i], BELT[(i + 1) % len(BELT)]
    u = (d - _BCUM[i]) / max(1e-6, _BSEG[i])
    tg = (p1 - p0) / max(1e-6, np.linalg.norm(p1 - p0))
    return p0 + (p1 - p0) * u, tg


# ================================================================== engine drawing (engine-local coords)
def _steel_paint(x0, y0, x1, y1, c0=hx("#d6dde8"), c1=hx("#6f7a8c"), a=1.0):
    p = skia.Paint(AntiAlias=True)
    p.setShader(lin_grad((x0, y0), (x1, y1), [c0, c1]))
    p.setAlphaf(a)
    return p


def draw_pulley(cv, cx, cy, r, nt, ang, a, face_a=0.22, mark=True, hl=0.0):
    """Toothed pulley seen from the front (it sits in front of the cam/crank): translucent face, toothed rim, hub."""
    if a <= 0:
        return
    cv.drawCircle(cx, cy, r, paint(hx("#55657f"), a=face_a * a))
    # teeth
    path = skia.Path()
    n = nt * 8
    for i in range(n + 1):
        u = i / n
        th = ang + TAU * u
        ph = (u * nt) % 1.0
        rr = r + (4.5 if 0.25 < ph < 0.75 else 0.0)
        x, y = cx + rr * math.cos(th), cy + rr * math.sin(th)
        path.moveTo(x, y) if i == 0 else path.lineTo(x, y)
    path.close()
    cv.drawPath(path, paint(hx("#8592a6"), a=0.9 * a, stroke=3.0))
    cv.drawCircle(cx, cy, r - 14, paint(hx("#8592a6"), a=0.55 * a, stroke=2.0))
    # spokes (thin, so what is behind stays readable)
    for k in range(3):
        th = ang + TAU * k / 3 + 0.5
        cv.drawLine(cx + 22 * math.cos(th), cy + 22 * math.sin(th), cx + (r - 14) * math.cos(th),
                    cy + (r - 14) * math.sin(th), paint(hx("#8592a6"), a=0.45 * a, stroke=5))
    cv.drawCircle(cx, cy, 22, _steel_paint(cx - 22, cy - 22, cx + 22, cy + 22, a=a))
    cv.drawCircle(cx, cy, 22, paint(hx("#1b2230"), a=a, stroke=2))
    cv.drawCircle(cx, cy, 7, paint(hx("#1b2230"), a=a))
    if mark:
        mx, my = cx + (r - 8) * math.cos(ang - math.pi / 2), cy + (r - 8) * math.sin(ang - math.pi / 2)
        cv.drawCircle(mx, my, 7.5, paint(YEL, a=a))
        if hl > 0:
            cv.drawCircle(mx, my, 16, paint(YEL, a=0.5 * a * hl, blur=8))
    if hl > 0:
        cv.drawCircle(cx, cy, r + 6, paint(YEL, a=0.35 * a * hl, stroke=4, blur=3))


def draw_belt(cv, st, t, a, glow=0.0, scale_w=1.0):
    if a <= 0:
        return
    w = 15.0 * scale_w
    col_ = mix(CYAN, RED, 1.0 if st["broke"] else 0.0)
    if not st["broke"]:
        p = poly_path(BELT, close=True)
        if glow > 0:
            cv.drawPath(p, paint(CYAN, a=0.5 * a * glow, stroke=w + 16, blur=10))
        cv.drawPath(p, paint(C_RUBBER, a=a, stroke=w, join=skia.Paint.kRound_Join))
        cv.drawPath(p, paint(col_, a=0.75 * a, stroke=2.2))
        # cross-ribs (the teeth seen edge-on) moving with the belt
        s0 = st["belt_s"]
        n = int(BELT_LEN / PITCH)
        for i in range(n):
            pt, tg = belt_at(-s0 + i * PITCH)
            nx, ny = -tg[1], tg[0]
            cv.drawLine(pt[0] - nx * w * 0.42, pt[1] - ny * w * 0.42, pt[0] + nx * w * 0.42, pt[1] + ny * w * 0.42,
                        paint(hx("#4a5568"), a=0.9 * a, stroke=2.4))
        return
    # broken: right span gone, two loose ends hinged at the tangent points whip outward, then hang
    k = t - st["t_break"]
    rest = BELT[SPAN_R[1]:]
    p = poly_path(rest, close=False)
    cv.drawPath(p, paint(C_RUBBER, a=a, stroke=w, join=skia.Paint.kRound_Join, cap=skia.Paint.kRound_Cap))
    cv.drawPath(p, paint(RED, a=0.6 * a, stroke=2.2))
    b0, a0 = BELT[0], BELT[SPAN_R[1]]
    span = np.linalg.norm(a0 - b0)
    seg = span * 0.48
    swing = math.exp(-k * 2.2)
    for hinge, base_dir, sgn in ((a0, (b0 - a0) / span, 1), (b0, (a0 - b0) / span, -1)):
        ang0 = math.atan2(base_dir[1], base_dir[0])
        if sgn > 0:   # upper end: flings out, then hangs down
            target = math.pi / 2 - 0.18
            ang = ang0 + (target - ang0) * (1 - swing) + 0.9 * swing * math.sin(k * 11)
        else:         # lower end: flips out and drops
            target = 0.35
            ang = ang0 + (target - ang0) * (1 - swing) - 0.8 * swing * math.sin(k * 10 + 0.6)
        pts = []
        for u in np.linspace(0, 1, 24):
            bend = 0.55 * math.sin(u * math.pi * 0.9) * (0.3 + swing) * sgn
            aa = ang + bend * u
            pts.append(hinge + np.array([math.cos(aa), math.sin(aa)]) * seg * u)
        pp = poly_path(np.array(pts), close=False)
        cv.drawPath(pp, paint(C_RUBBER, a=a, stroke=w, cap=skia.Paint.kRound_Cap))
        cv.drawPath(pp, paint(RED, a=0.8 * a, stroke=2.2))
        e = pts[-1]
        cv.drawCircle(e[0], e[1], 4, paint(RED, a=a))
    # frayed break flash
    fk = 1 - clamp(k / 0.45)
    if fk > 0:
        mid = (a0 + b0) / 2
        cv.drawCircle(mid[0], mid[1], 70 * (1.2 - fk), paint(RED, a=0.55 * a * fk, blur=14))
        for j in range(9):
            th = j * 0.7 + 0.3
            r0, r1 = 20 + 60 * (1 - fk), 50 + 110 * (1 - fk)
            cv.drawLine(mid[0] + r0 * math.cos(th), mid[1] + r0 * math.sin(th), mid[0] + r1 * math.cos(th),
                        mid[1] + r1 * math.sin(th), paint(YEL, a=a * fk, stroke=3, cap=skia.Paint.kRound_Cap))


def lobe_path(cam_th):
    """Cam lobe outline: radius RB + LMAX * bump(angle from nose / 60 deg). The nose points straight down (at the
    tappet) when the crank is at 110 deg; the cam turns clockwise at half crank speed."""
    nose = math.pi / 2 + (cam_th - 110.0) / 2 * D2R
    path = skia.Path()
    for i in range(181):
        a = TAU * i / 180
        d = ((a - nose + math.pi) % TAU) - math.pi
        r = RB + LMAX * bump(d / (60 * D2R))
        x, y = r * math.cos(a), Y_CAM + r * math.sin(a)
        path.moveTo(x, y) if i == 0 else path.lineTo(x, y)
    path.close()
    return path, nose


def draw_spring(cv, x0, x1, y_top, y_bot, coils, a, c=hx("#c8d2e0")):
    pts = []
    n = 160
    for i in range(n + 1):
        u = i / n
        y = y_top + (y_bot - y_top) * u
        x = (x0 + x1) / 2 + (x1 - x0) / 2 * math.sin(u * coils * TAU)
        pts.append((x, y))
    cv.drawPath(poly_path(np.array(pts), close=False), paint(c, a=a, stroke=4.5, cap=skia.Paint.kRound_Cap))


def draw_engine(cv, ox, oy, s, st, t, a, opts=None):
    """The whole schematic at screen (ox, oy) = crank centre, scale s."""
    if a <= 0:
        return
    o = opts or {}
    th, lift, deck = st["th"], st["lift"], st["deck"]
    cv.save()
    cv.translate(ox, oy)
    cv.scale(s, s)
    cv.saveLayerAlpha(None, int(255 * clamp(a)))
    crown = crown_y(th)
    py = pin_y(th)
    cx_pin, cy_pin = R_CRANK * math.sin(th * D2R), -R_CRANK * math.cos(th * D2R)
    y_vface = deck + lift
    # ---- crankcase hint
    cv.drawCircle(0, 0, 104, paint(hx("#5f8fd6"), a=0.25, stroke=2))
    # ---- cylinder block (cut away)
    top_blk, bot_blk = deck, -150.0
    cv.drawRect(skia.Rect.MakeLTRB(-BORE - WALL, top_blk, BORE + WALL, bot_blk), paint(C_BLOCK))
    bp = skia.Paint(AntiAlias=True)
    bp.setShader(lin_grad((-BORE, 0), (BORE, 0), [hx("#0a0e15"), hx("#182131"), hx("#0a0e15")]))
    cv.drawRect(skia.Rect.MakeLTRB(-BORE - 2, top_blk, BORE + 2, bot_blk + 2), bp)
    for sx in (-1, 1):
        cv.drawLine(sx * (BORE + 2), top_blk, sx * (BORE + 2), bot_blk, paint(hx("#7f8ea6"), a=0.7, stroke=2))
        cv.drawLine(sx * (BORE + WALL), top_blk, sx * (BORE + WALL), bot_blk, paint(hx("#7f8ea6"), a=0.5, stroke=2))
    # ---- shared-space band (interference only)
    band = o.get("band", 0.0)
    if band > 0:
        y0b, y1b = TDC_CROWN, deck + LMAX
        if y1b > y0b:
            cv.save()
            cv.clipRect(skia.Rect.MakeLTRB(-BORE, y0b, BORE, y1b))
            cv.drawRect(skia.Rect.MakeLTRB(-BORE, y0b, BORE, y1b), paint(AMBER, a=0.22 * band))
            for j in range(-8, 12):
                xx = -BORE + j * 14
                cv.drawLine(xx, y1b, xx + (y1b - y0b), y0b, paint(AMBER, a=0.55 * band, stroke=2))
            cv.restore()
            for yy in (y0b, y1b):
                cv.drawLine(-BORE - 30, yy, BORE + 30, yy, paint(AMBER, a=0.9 * band, stroke=2.5))
    # ---- gas charge (compression demo)
    gas = o.get("gas", 0.0)
    if gas > 0:
        heat = clamp(1.0 - (crown - deck - 20.0) / 160.0)   # brighter as the gap shrinks
        cv.drawRect(skia.Rect.MakeLTRB(-BORE + 1, deck, BORE - 1, crown), paint(mix(hx("#7a4a0a"), AMBER, heat),
                                                                                 a=(0.35 + 0.55 * heat) * gas))
        if heat > 0.5:
            cv.drawRect(skia.Rect.MakeLTRB(-BORE + 1, deck, BORE - 1, crown), paint(AMBER, a=0.4 * gas * heat, blur=10))
    # ---- crank web (rotating) + rod
    web = skia.Path()
    ang = th * D2R
    for i in range(41):
        u = i / 40
        aa = ang + math.pi + (u - 0.5) * 2.2
        x, y = 52 * math.sin(aa), -52 * math.cos(aa)
        web.moveTo(x, y) if i == 0 else web.lineTo(x, y)
    web.lineTo(cx_pin + 22 * math.cos(ang), cy_pin + 22 * math.sin(ang))
    web.lineTo(cx_pin - 22 * math.cos(ang), cy_pin - 22 * math.sin(ang))
    web.close()
    cv.drawPath(web, _steel_paint(-50, -50, 50, 50, hx("#8d98aa"), hx("#465163")))
    cv.drawPath(web, paint(hx("#1b2230"), stroke=2))
    # rod: tapered from the big end to the small end
    dxr, dyr = 0 - cx_pin, py - cy_pin
    lr = math.hypot(dxr, dyr)
    ux, uy = dxr / lr, dyr / lr
    nx, ny = -uy, ux
    rod = np.array([[cx_pin + nx * 15, cy_pin + ny * 15], [0 + nx * 9, py + ny * 9], [0 - nx * 9, py - ny * 9],
                    [cx_pin - nx * 15, cy_pin - ny * 15]])
    cv.drawPath(poly_path(rod), _steel_paint(-20, py, 20, cy_pin, hx("#c3ccd9"), hx("#6c778a")))
    cv.drawCircle(cx_pin, cy_pin, 22, _steel_paint(cx_pin - 22, cy_pin - 22, cx_pin + 22, cy_pin + 22))
    cv.drawCircle(cx_pin, cy_pin, 22, paint(hx("#1b2230"), stroke=2))
    cv.drawCircle(0, 0, 14, paint(hx("#2a3242")))
    # ---- piston
    pr = skia.Rect.MakeLTRB(-BORE + 2, crown, BORE - 2, crown + PISTON_H)
    cv.drawRect(pr, _steel_paint(-BORE, 0, BORE, 0, hx("#e6ebf2"), hx("#7d889a")))
    for j in range(3):
        yy = crown + 10 + 9 * j
        cv.drawLine(-BORE + 2, yy, BORE - 2, yy, paint(hx("#4b5566"), stroke=2.2))
    cv.drawCircle(0, py, 12, paint(hx("#4b5566")))
    cv.drawCircle(0, py, 12, paint(hx("#1b2230"), stroke=2))
    if st["crack"] > 0:
        ck = st["crack"]
        pts = np.array([[-30, crown], [-18, crown + 14], [-24, crown + 26], [-8, crown + 40], [-14, crown + 56]])
        n = 1 + int(ck * (len(pts) - 1))
        cv.drawPath(poly_path(pts[:n + 1], close=False), paint(RED, stroke=4, join=skia.Paint.kRound_Join))
        cv.drawPath(poly_path(pts[:n + 1], close=False), paint(RED, a=0.5, stroke=10, blur=6))
    if o.get("ghost_piston", 0.0) > 0:
        g = o["ghost_piston"]
        rr = skia.Rect.MakeLTRB(-BORE + 2, TDC_CROWN, BORE - 2, TDC_CROWN + PISTON_H)
        gp = paint(INK, a=0.8 * g, stroke=2.5)
        gp.setPathEffect(skia.DashPathEffect.Make([10, 7], 0))
        cv.drawRect(rr, gp)
    # ---- cylinder head
    head_top = HEAD_TOP
    cv.drawRect(skia.Rect.MakeLTRB(-BORE - WALL - 6, head_top, BORE + WALL + 6, deck), paint(hx("#33405a")))
    cv.drawRect(skia.Rect.MakeLTRB(-BORE - WALL - 6, head_top, BORE + WALL + 6, deck), paint(hx("#7f8ea6"), a=0.6,
                                                                                              stroke=2))
    # intake port (curving out to the left) + valve pocket
    port = skia.Path()
    port.moveTo(-VALVE_W, deck)
    port.cubicTo(-VALVE_W, deck - 40, -50, deck - 62, -BORE - WALL - 6, deck - 66)
    port.lineTo(-BORE - WALL - 6, deck - 30)
    port.cubicTo(-60, deck - 30, -12, deck - 26, -8, deck - 14)
    port.lineTo(VALVE_W, deck - 14)
    port.lineTo(VALVE_W, deck)
    port.close()
    cv.drawPath(port, paint(hx("#0d131d")))
    # valve guide
    cv.drawRect(skia.Rect.MakeLTRB(-9, head_top, 9, deck - 28), paint(hx("#4f5d75")))
    # ---- valve (stem + head), bent after the hit
    tap_top = Y_CAM + RB + lift
    ret_y = tap_top + TAP_H
    head_y = y_vface
    bend = st["bent"]
    kink_y = head_y - 46
    tilt = -0.32 * bend
    stem_c = hx("#d0d8e4")
    cv.drawLine(0, ret_y, 0, kink_y, paint(stem_c, stroke=10))
    # lower stem + head rotate about the kink
    cv.save()
    cv.translate(0, kink_y)
    cv.rotate(tilt * 180 / math.pi)
    hl = head_y - kink_y
    cv.drawLine(0, 0, 0, hl - 14, paint(stem_c, stroke=10))
    vh = np.array([[-6, hl - 18], [6, hl - 18], [VALVE_W, hl - 4], [VALVE_W, hl], [-VALVE_W, hl], [-VALVE_W, hl - 4]])
    vcol = mix(CYAN, RED, bend)
    cv.drawPath(poly_path(vh), _steel_paint(-VALVE_W, 0, VALVE_W, 0, hx("#eef2f7"), hx("#8a95a7")))
    cv.drawPath(poly_path(vh), paint(vcol, stroke=2.5))
    cv.restore()
    if o.get("ghost_valve", 0.0) > 0:
        g = o["ghost_valve"]
        yv = deck + LMAX
        gv = np.array([[-6, yv - 18], [6, yv - 18], [VALVE_W, yv - 4], [VALVE_W, yv], [-VALVE_W, yv], [-VALVE_W, yv - 4]])
        gp = paint(CYAN, a=0.9 * g, stroke=2.5)
        gp.setPathEffect(skia.DashPathEffect.Make([9, 6], 0))
        cv.drawPath(poly_path(gv), gp)
    # spring between retainer and head
    draw_spring(cv, -24, 24, ret_y + 4, head_top, 5.5, 1.0)
    cv.drawRect(skia.Rect.MakeLTRB(-30, ret_y - 2, 30, ret_y + 5), paint(hx("#c8d2e0")))
    # bucket tappet
    cv.drawRect(skia.Rect.MakeLTRB(-28, tap_top, 28, ret_y), _steel_paint(-28, 0, 28, 0, hx("#d9e0ea"), hx("#7a8597")))
    cv.drawRect(skia.Rect.MakeLTRB(-28, tap_top, 28, ret_y), paint(hx("#1b2230"), stroke=2))
    # ---- cam lobe + camshaft
    lp, nose = lobe_path(st["cam_th"])
    cv.drawPath(lp, _steel_paint(-60, Y_CAM - 60, 60, Y_CAM + 60, hx("#e2e8f0"), hx("#6f7a8c")))
    cv.drawPath(lp, paint(hx("#1b2230"), stroke=2))
    if o.get("lobe_hl", 0.0) > 0:
        cv.drawPath(lp, paint(YEL, a=o["lobe_hl"], stroke=4))
    cv.drawCircle(0, Y_CAM, 16, paint(hx("#2a3242")))
    # ---- impact flash
    if st["hit"]:
        k = t - st["t_slam"]
        fk = 1 - clamp(k / 0.55)
        if fk > 0:
            cy_ = y_vface
            cv.drawCircle(0, cy_, 40 + 90 * (1 - fk), paint(RED, a=0.7 * fk, blur=16))
            for j in range(12):
                aa = j * TAU / 12 + 0.2
                r0, r1 = 30 + 40 * (1 - fk), 60 + 120 * (1 - fk)
                cv.drawLine(r0 * math.cos(aa), cy_ + r0 * math.sin(aa) * 0.6, r1 * math.cos(aa),
                            cy_ + r1 * math.sin(aa) * 0.6, paint(YEL, a=fk, stroke=3.5, cap=skia.Paint.kRound_Cap))
    # ---- pulleys + belt (in front)
    cam_ang = st["cam_th"] / 2 * D2R
    crank_ang = th * D2R
    draw_pulley(cv, 0, Y_CAM, R_P1, N_P1, cam_ang, 1.0, hl=o.get("mark_hl", 0.0))
    draw_pulley(cv, 0, 0, R_P2, N_P2, crank_ang, 1.0, hl=o.get("mark_hl", 0.0))
    draw_belt(cv, st, t, o.get("belt_a", 1.0), glow=o.get("belt_glow", 0.0))
    cv.restore()
    cv.restore()


def to_screen(ox, oy, s, x, y):
    return (ox + s * x, oy + s * y)


# ================================================================== HOOK: dawn motorway, side-on car with x-ray window
HZ = 1010
CAR_X, WHEEL_Y, WR = 540, 1090, 60
XR = (318, 968, 108)    # x-ray window (cx, cy, r)


def road_pos(t):
    """Road scroll (px): cruising, then the car loses drive at the snap and slows."""
    v0 = 1400.0
    if t < T_SNAPS_H:
        return v0 * t
    k = t - T_SNAPS_H
    tau = 1.6
    return v0 * T_SNAPS_H + v0 * tau * (1 - math.exp(-k / tau))


def hook_theta(t):
    """Mini engine in the hook: brisk crank (visual only); cam stops at the snap, crank winds down."""
    w = 900.0
    if t < T_SNAPS_H:
        return w * t
    k = t - T_SNAPS_H
    return w * T_SNAPS_H + w * 0.9 * (1 - math.exp(-k / 0.9))


def draw_sky(cv):
    p = skia.Paint()
    p.setShader(lin_grad((0, 0), (0, HZ), [hx("#0b1426"), hx("#1d3157"), hx("#6a4a5e"), hx("#e08a4a")],
                         [0, 0.45, 0.8, 1.0]))
    cv.drawRect(skia.Rect.MakeLTRB(0, 0, W, HZ), p)
    look.bloom(cv, 820, HZ - 10, 46, hx("#ffcf8a"), a=0.9)


def draw_car(cv, t, shake):
    cv.save()
    cv.translate(shake * math.sin(t * 61), shake * 0.6 * math.cos(t * 47))
    x0 = CAR_X - 370
    body = np.array([[x0 + 10, 1062], [x0, 1010], [x0 + 18, 988], [x0 + 250, 952], [x0 + 330, 880], [x0 + 400, 866],
                     [x0 + 560, 864], [x0 + 650, 884], [x0 + 720, 952], [x0 + 740, 975], [x0 + 742, 1050],
                     [x0 + 724, 1064]], float)
    look.soft_shadow(cv, CAR_X, 1150, 760, 26, a=0.7)
    gp = skia.Paint(AntiAlias=True)
    gp.setShader(lin_grad((0, 864), (0, 1064), [hx("#4a5f80"), hx("#2b384d"), hx("#1a2333")]))
    cv.drawPath(poly_path(body), gp)
    cv.drawPath(poly_path(body), paint(hx("#8aa3c7"), a=0.7, stroke=2.5))
    win_ = np.array([[x0 + 270, 950], [x0 + 340, 888], [x0 + 400, 878], [x0 + 470, 878], [x0 + 470, 950]], float)
    win2 = np.array([[x0 + 490, 950], [x0 + 490, 878], [x0 + 556, 878], [x0 + 630, 893], [x0 + 690, 950]], float)
    for wpts in (win_, win2):
        wp = skia.Paint(AntiAlias=True)
        wp.setShader(lin_grad((0, 878), (0, 950), [hx("#9fb8dc"), hx("#2a3a55")]))
        cv.drawPath(poly_path(wpts), wp)
    cv.drawLine(x0 + 60, 1000, x0 + 710, 1000, paint(hx("#8aa3c7"), a=0.35, stroke=2))
    # lights
    look.bloom(cv, x0 + 14, 1000, 12, hx("#fff1c9"), a=0.95)
    look.beam(cv, (x0 + 10, 1000), (x0 - 260, 1040), 14, 120, a=0.25)
    look.bloom(cv, x0 + 736, 985, 9, RED, a=0.9)
    # wheels (car drives left -> wheels turn anticlockwise)
    rot = -road_pos(t) / WR
    for wx in (x0 + 150, x0 + 590):
        cv.drawCircle(wx, WHEEL_Y, WR + 8, paint(hx("#0b0f16")))
        cv.drawCircle(wx, WHEEL_Y, WR, paint(hx("#151a22")))
        cv.drawCircle(wx, WHEEL_Y, WR * 0.62, paint(hx("#8592a6")))
        for k in range(5):
            a = rot + TAU * k / 5
            cv.drawLine(wx, WHEEL_Y, wx + WR * 0.58 * math.cos(a), WHEEL_Y + WR * 0.58 * math.sin(a),
                        paint(hx("#2a3242"), stroke=7))
        cv.drawCircle(wx, WHEEL_Y, 10, paint(hx("#2a3242")))
    cv.restore()


def draw_mini_drive(cv, cx, cy, s, t, a):
    """The belt drive inside the x-ray window (same geometry as the schematic, scaled)."""
    th = hook_theta(t)
    broke = t >= T_SNAPS_H
    st = dict(th=th, cam_th=(hook_theta(T_SNAPS_H) if broke else th), broke=broke, t_break=T_SNAPS_H,
              belt_s=(hook_theta(T_SNAPS_H) if broke else th) * D2R * R_P2)
    cv.save()
    cv.translate(cx, cy + 280 * s)
    cv.scale(s, s)
    cv.saveLayerAlpha(None, int(255 * a))
    draw_pulley(cv, 0, Y_CAM, R_P1, N_P1, st["cam_th"] / 2 * D2R, 1.0, face_a=0.35)
    draw_pulley(cv, 0, 0, R_P2, N_P2, th * D2R, 1.0, face_a=0.35)
    draw_belt(cv, st, t, 1.0)
    cv.restore()
    cv.restore()


def draw_hook(cv, t, k):
    if k <= 0:
        return
    zoom = ease(lin(t, T_WHAT - 0.1, T_INSIDE + 0.2))
    cv.saveLayerAlpha(None, int(255 * k))
    cv.save()
    if zoom > 0:
        z = 1 + 5.5 * zoom
        cv.translate(XR[0], XR[1])
        cv.scale(z, z)
        cv.translate(-XR[0], -XR[1])
    draw_sky(cv)
    look.mountains(cv, HZ, layers=3, offset=road_pos(t) * 0.02, seed=7)
    look.haze(cv, HZ - 120, HZ, a=0.18)
    # road
    cv.drawRect(skia.Rect.MakeLTRB(0, HZ, W, 1240), paint(hx("#141a24")))
    cv.drawLine(0, HZ + 4, W, HZ + 4, paint(hx("#3a465c"), stroke=6))
    # barrier posts and lane dashes scroll right (car drives left)
    off = road_pos(t)
    for j in range(-1, 14):
        x = (j * 120 + off * 0.55) % (W + 240) - 120
        cv.drawLine(x, HZ - 28, x, HZ + 2, paint(hx("#55617a"), stroke=6))
    cv.drawLine(0, HZ - 24, W, HZ - 24, paint(hx("#6b7891"), stroke=4))
    for j in range(-1, 8):
        x = (j * 220 + off) % (W + 440) - 220
        cv.drawLine(x, 1175, x + 120, 1175, paint(hx("#d9d2b8"), a=0.6, stroke=8))
    cv.drawRect(skia.Rect.MakeLTRB(0, 1240, W, H), paint(hx("#0c1118")))
    shake = 4.0 * win(t, T_SNAPS_H, T_SNAPS_H + 1.4, 0.02, 0.8)
    draw_car(cv, t, shake)
    # x-ray window over the engine bay
    cx, cy, r = XR
    ring_a = appear(t, 0.05)
    cv.save()
    path = skia.Path()
    path.addCircle(cx, cy, r)
    cv.clipPath(path, doAntiAlias=True)
    cv.drawCircle(cx, cy, r, paint(hx("#070b12"), a=0.92))
    gp = paint(hx("#5f8fd6"), a=0.12, stroke=1.2)
    for g in range(-5, 6):
        cv.drawLine(cx + g * 22, cy - r, cx + g * 22, cy + r, gp)
        cv.drawLine(cx - r, cy + g * 22, cx + r, cy + g * 22, gp)
    draw_mini_drive(cv, cx, cy, 0.21, t, 1.0)
    cv.restore()
    rc = mix(CYAN, RED, ease(lin(t, T_SNAPS_H, T_SNAPS_H + 0.2)))
    cv.drawCircle(cx, cy, r, paint(rc, a=ring_a, stroke=4))
    cv.drawCircle(cx, cy, r + 6, paint(rc, a=0.35 * ring_a, stroke=8, blur=6))
    if t < T_WHAT:
        draw_text(cv, "X-RAY", cx, cy - r - 18, font("inter_xb", 22), rc, a=ring_a * (1 - zoom), align="center",
                  tracking=4)
    fl = win(t, T_SNAPS_H - 0.03, T_SNAPS_H + 0.35, 0.03, 0.3)
    if fl > 0:
        cv.drawCircle(cx, cy, r * 1.6, paint(RED, a=0.35 * fl, blur=30))
    cv.restore()
    # verdict lamps + "?"
    la = (1 - zoom) * (1 - ease(lin(t, T_WHAT, T_WHAT + 0.3)))
    if la > 0:
        lk1 = appear(t, T_WRECKS)
        lk2 = appear(t, T_ANOTHER)
        if lk1 > 0:
            cv.save()
            cv.translate(0, 30 * (1 - lk1))
            cv.saveLayerAlpha(None, int(255 * lk1 * la))
            brand.lamp(cv, 290, 1330, "WRECKED", 1.0 * win(t, T_WRECKS, 99, 0.05, 0.1), w=330, h=72)
            cv.restore()
            cv.restore()
        if lk2 > 0:
            cv.save()
            cv.translate(0, 30 * (1 - lk2))
            cv.saveLayerAlpha(None, int(255 * lk2 * la))
            rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(790 - 165, 1330 - 36, 330, 72), 16, 16)
            cv.drawRRect(rr, paint(hx("#06202a"), a=0.95))
            cv.drawRRect(rr, paint(CYAN, stroke=3.5))
            draw_text(cv, "JUST STOPS", 790, 1342, font("inter_blk", 34), CYAN, align="center", tracking=3)
            cv.restore()
            cv.restore()
        qk = appear(t, T_WHY)
        if qk > 0:
            s = 0.6 + 0.4 * eback(lin(t, T_WHY - 0.1, T_WHY + 0.3))
            cv.save()
            cv.translate(540, 1330)
            cv.scale(s, s)
            draw_text(cv, "?", 0, 50, font("inter_blk", 150), YEL, a=qk * la, align="center", glow=16)
            cv.restore()
    cv.restore()


# ================================================================== the schematic in its layouts
MAIN = (430.0, 1190.0, 1.08)
LEFT = (290.0, 1235.0, 0.76)
RIGHT = (790.0, 1235.0, 0.76)


def lerp3(a, b, k):
    return tuple(a[i] + (b[i] - a[i]) * k for i in range(3))


def main_layout(t):
    k_in = ease(lin(t, T_REALLY - 0.3, T_INSIDE + 0.3))
    start = (XR[0], XR[1] + 280 * 0.21 * 6.5, 0.21 * 6.5)
    lay = lerp3(start, MAIN, k_in) if k_in < 1 else MAIN
    k_l = ease(lin(t, T_FREE_L - 0.35, T_FREE + 0.25))
    lay = lerp3(lay, LEFT, k_l)
    k_b = ease(lin(t, T_OUTRO - 0.35, T_OUTRO + 0.35))
    return lerp3(lay, MAIN, k_b)


def draw_engines(cv, t, ke):
    a_main = win(t, T_REALLY - 0.25, T_TOTAL + 1, 0.5, 0.2) * ke
    ox, oy, s = main_layout(t)
    # state of the main (left) engine: wrecked until the rehook, fresh compression demo, fresh running in the outro
    swap = lin(t, T_RE + 0.6, T_RE + 1.2)
    dim = 1 - 0.6 * win(t, T_RE - 0.1, T_REASON + 0.2, 0.3, 0.4)
    if t < T_RE + 0.9:
        st = main_state(t)
        opts = dict(band=win(t, T_SPACE - 0.2, T_FREE_L + 0.4, 0.3, 0.6),
                    ghost_valve=win(t, T_WIDE - 0.1, T_SHARE, 0.25, 0.4),
                    ghost_piston=win(t, T_NEEDS - 0.6, T_SHARE, 0.25, 0.4),
                    lobe_hl=win(t, T_LOBES - 0.1, T_VALVES_W + 0.2, 0.2, 0.3),
                    mark_hl=win(t, T_HALF - 0.4, T_VALV_L + 0.3, 0.25, 0.3))
    elif t < T_OUTRO - 0.1:
        st = fresh_state(t, compress_theta(t), DECK_INT)
        opts = dict(gas=win(t, T_REASON - 0.3, T_OUTRO, 0.4, 0.3), band=0.0)
    else:
        th = 0.0 + 160.0 * (t - T_OUTRO)
        st = fresh_state(t, th, DECK_INT)
        opts = dict(belt_glow=0.5 * win(t, T_BELT_W_O, T_SAME_O, 0.3, 0.3) + 0.6 * win(t, T_APART - 0.3, T_END, 0.2, 0.3),
                    band=win(t, T_APART - 0.3, T_END, 0.25, 0.3))
    sw = 1 - 0.85 * win(t, T_RE + 0.55, T_RE + 1.25, 0.3, 0.3)
    draw_engine(cv, ox, oy, s, st, t, a_main * dim * sw, opts)
    # free-running twin on the right
    a_f = win(t, T_FREE_L - 0.2, T_OUTRO - 0.05, 0.4, 0.35) * ke
    if a_f > 0:
        if t < T_RE + 0.9:
            stf = free_state(t)
            of = dict()
        else:
            stf = fresh_state(t, compress_theta(t), DECK_FREE)
            of = dict(gas=win(t, T_REASON - 0.3, T_OUTRO, 0.4, 0.3))
        draw_engine(cv, RIGHT[0], RIGHT[1], RIGHT[2], stf, t, a_f * dim * sw, of)
    return a_main, (ox, oy, s)


T_BELT_W_O = F("outro", "belt")
T_SAME_O = F("outro", "same")


# ================================================================== labels
def labels(cv, t, ke, lay):
    ox, oy, s = lay
    if s < 0.99:
        return
    P = lambda x, y: to_screen(ox, oy, s, x, y)
    t1b = T_VALV_L - 0.1
    brand.label(cv, t, "TIMING BELT", P(-118, -330), (78, 830), CYAN, T_BELT_W - 0.1, t1b)
    brand.label(cv, t, "CRANKSHAFT", P(-40, 30), (78, 1270), STEEL, T_CRANKSHAFT - 0.1, t1b)
    brand.label(cv, t, "CAMSHAFT", P(-60, Y_CAM - 40), (78, 470), STEEL, T_CAMSHAFT - 0.1, t1b)
    t1v = T_KEY - 0.1
    st = main_state(t)
    ret_y = Y_CAM + RB + st["lift"] + TAP_H
    brand.label(cv, t, "CAM LOBE", P(48, Y_CAM + 20), (920, 520), YEL, T_LOBES - 0.1, t1v, align="right")
    brand.label(cv, t, "SPRING", P(26, (ret_y + HEAD_TOP) / 2), (920, 690), STEEL, T_SPRINGS - 0.1, t1v,
                align="right")
    brand.label(cv, t, "VALVE", P(30, DECK_INT + st["lift"] - 6), (920, 860), CYAN, T_VALVES_W - 0.1, t1v,
                align="right")
    brand.label(cv, t, "PISTON", P(56, crown_y(st["th"]) + 30), (920, 1010), INK, T_PISTON_V - 0.15, t1v,
                align="right")


# ================================================================== right panel: turn counters (belt beat)
def turn_tiles(cv, t, a):
    if a <= 0:
        return
    th0 = theta_main(T_CRANKSHAFT - 0.1)
    th = theta_main(t)
    turns = max(0.0, (th - th0) / 360.0)
    rows = (("CRANK", turns, th * D2R, STEEL, 560), ("CAM", turns / 2, th / 2 * D2R, YEL, 720))
    f1, f2 = font("inter_xb", 26), font("inter_blk", 58)
    for i, (name, n, ang, c, y) in enumerate(rows):
        ka = a * appear(t, T_CRANKSHAFT if i == 0 else T_CAMSHAFT)
        if ka <= 0:
            continue
        rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(640, y - 70, 290, 130), 18, 18)
        cv.drawRRect(rr, paint(hx("#0b111c"), a=0.92 * ka))
        cv.drawRRect(rr, paint(c, a=ka, stroke=3))
        draw_text(cv, name, 666, y - 30, f1, MUTED, a=ka, tracking=3)
        draw_text(cv, f"{n:0.1f}", 666, y + 38, f2, INK, a=ka)
        draw_text(cv, "TURNS", 786, y + 38, f1, MUTED, a=ka, tracking=2)
        cxd, cyd = 880, y - 5
        cv.drawCircle(cxd, cyd, 30, paint(c, a=ka, stroke=3))
        cv.drawLine(cxd, cyd, cxd + 26 * math.cos(ang - math.pi / 2), cyd + 26 * math.sin(ang - math.pi / 2),
                    paint(c, a=ka, stroke=5, cap=skia.Paint.kRound_Cap))
    hk = a * appear(t, T_HALF)
    if hk > 0:
        s = 0.8 + 0.2 * eback(lin(t, T_HALF - 0.1, T_HALF + 0.3))
        cv.save()
        cv.translate(785, 860)
        cv.scale(s, s)
        rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-145, -46, 290, 92), 20, 20)
        cv.drawRRect(rr, paint(hx("#2a2405"), a=0.95 * hk))
        cv.drawRRect(rr, paint(YEL, a=hk, stroke=4))
        draw_text(cv, "HALF SPEED", 0, 16, font("inter_blk", 40), INK, a=hk, align="center", tracking=3)
        cv.restore()


# ================================================================== right panel: piston vs valve graph (key..snap)
GR = (628.0, 600.0, 300.0, 330.0)     # plot area x, y, w, h
WIN = 540.0                           # crank degrees shown


def graph(cv, t, a):
    if a <= 0:
        return
    gx, gy, gw, gh = GR
    cv.saveLayerAlpha(None, int(255 * a))
    brand.graph_box(cv, GR, "PISTON vs VALVE")
    th_now = theta_main(t)
    broke = t >= T_BREAK
    ytop, ybot = DECK_INT - 6, -150.0      # engine y range mapped to the plot (deck at the top)

    def Y(y):
        return gy + (y - ytop) / (ybot - ytop) * gh

    # shared band
    y0b, y1b = Y(TDC_CROWN), Y(DECK_INT + LMAX)
    cv.drawRect(skia.Rect.MakeLTRB(gx, y0b, gx + gw, y1b), paint(AMBER, a=0.22))
    cv.save()
    cv.clipRect(skia.Rect.MakeLTRB(gx, y0b, gx + gw, y1b))
    for j in range(-4, 40):
        xx = gx + j * 12
        cv.drawLine(xx, y1b, xx + (y1b - y0b), y0b, paint(AMBER, a=0.5, stroke=1.6))
    cv.restore()
    draw_text(cv, "SHARED SPACE", gx + gw - 6, y1b + 22, font("inter_xb", 18), AMBER, align="right", tracking=2)
    n = 160
    ths = np.linspace(th_now - WIN, th_now, n)
    xs = gx + (ths - (th_now - WIN)) / WIN * gw
    pc = np.array([Y(crown_y(x)) for x in ths])
    vc = np.array([Y(DECK_INT + (L_B if (broke and x >= TH_B) else lift_of(x))) for x in ths])
    brand.curve(cv, np.stack([xs, vc], 1), CYAN, width=4)
    brand.curve(cv, np.stack([xs, pc], 1), INK, width=4)
    brand.dot(cv, xs[-1], vc[-1], CYAN)
    brand.dot(cv, xs[-1], pc[-1], INK)
    f = font("inter_xb", 20)
    draw_text(cv, "VALVE", gx + 8, gy + 24, f, CYAN, tracking=2)
    draw_text(cv, "PISTON", gx + 8, gy + gh - 12, f, INK, tracking=2)
    if t >= T_SLAM:
        k = eback(lin(t, T_SLAM, T_SLAM + 0.3))
        cross_icon(cv, xs[-1] - 4, (vc[-1] + pc[-1]) / 2, 26 * k, RED)
    cv.restore()


# ================================================================== free / why / outro overlays
def pair_titles(cv, t, a):
    if a <= 0:
        return
    f = font("inter_xb", 28)
    k1 = a * appear(t, T_FREE_L - 0.1)
    pill(cv, LEFT[0], 600, "INTERFERENCE", f, INK, border=RED, a=k1, align="center", tracking=2, dot=RED)
    k2 = a * appear(t, T_FREE)
    pill(cv, RIGHT[0], 600, "FREE-RUNNING", f, INK, border=GREEN, a=k2, align="center", tracking=2, dot=GREEN)


def free_gap(cv, t, a):
    """Green clearance bracket on the free-running twin between the stuck valve and the passing crown."""
    k = a * win(t, T_ROOM - 0.2, T_RE + 0.1, 0.3, 0.3)
    if k <= 0:
        return
    st = free_state(t)
    ox, oy, s = RIGHT
    yv = oy + s * (DECK_FREE + L_B)
    yc = oy + s * crown_y(st["th"])
    x = ox + s * (BORE + WALL + 26)
    cv.drawLine(x, yv, x, yc, paint(GREEN, a=k, stroke=4))
    for yy in (yv, yc):
        cv.drawLine(x - 10, yy, x + 10, yy, paint(GREEN, a=k, stroke=4))
    check_icon(cv, x + 40, (yv + yc) / 2, 22, GREEN, a=k)


def comp_panel(cv, t, a):
    if a <= 0:
        return
    f = font("inter_xb", 24)
    ka = a * appear(t, T_CHAMBER - 0.2)
    pill(cv, LEFT[0], 1325, "SMALLER CHAMBER", f, INK, border=AMBER, a=ka, align="center", tracking=1.5)
    pill(cv, RIGHT[0], 1325, "BIGGER CHAMBER", f, INK, border=MUTED, a=ka, align="center", tracking=1.5)
    kc = a * appear(t, T_HIGHER - 0.1)
    if kc > 0:
        s = 0.8 + 0.2 * eback(lin(t, T_HIGHER - 0.1, T_HIGHER + 0.3))
        cv.save()
        cv.translate(540, 470)
        cv.scale(s, s)
        rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-330, -46, 660, 92), 20, 20)
        cv.drawRRect(rr, paint(AMBER, a=0.4 * kc, blur=18))
        cv.drawRRect(rr, paint(hx("#2a1d05"), a=0.95 * kc))
        cv.drawRRect(rr, paint(AMBER, a=kc, stroke=4))
        draw_text(cv, "HIGHER COMPRESSION", 0, 16, font("inter_blk", 44), INK, a=kc, align="center", tracking=3)
        cv.restore()
    kp = a * appear(t, T_POWER - 0.2)
    if kp > 0:
        brand.chips(cv, kp, 1385, [("MORE POWER", appear(t, T_POWER)), ("MORE EFFICIENCY", appear(t, T_EFF))],
                    center=True)


def service_tile(cv, t, a):
    if a <= 0:
        return
    x0, y0, w, h = 630.0, 560.0, 300.0, 270.0
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x0, y0, w, h), 20, 20)
    cv.drawRRect(rr, paint(hx("#0b111c"), a=0.94 * a))
    cv.drawRRect(rr, paint(YEL, a=a, stroke=3))
    draw_text(cv, "REPLACE THE BELT", x0 + 24, y0 + 44, font("inter_xb", 24), MUTED, a=a, tracking=2)
    k = ease(lin(t, T_SIXTY - 0.1, T_MILES + 0.1))
    n = int(round(100000 * k / 1000.0)) * 1000
    draw_text(cv, f"{n:,}", x0 + 24, y0 + 118, font("inter_blk", 62), INK, a=a)
    draw_text(cv, "MILES", x0 + 24, y0 + 154, font("inter_xb", 24), MUTED, a=a, tracking=3)
    # band 60k..100k on a 0..120k bar
    bx0, bx1, by = x0 + 24, x0 + w - 24, y0 + 196
    cv.drawLine(bx0, by, bx1, by, paint(hx("#263043"), a=a, stroke=12, cap=skia.Paint.kRound_Cap))
    ka = appear(t, T_SIXTY)
    cv.drawLine(bx0 + (bx1 - bx0) * 0.5, by, bx0 + (bx1 - bx0) * (0.5 + (0.833 - 0.5) * ease(lin(t, T_SIXTY, T_MILES))),
                by, paint(YEL, a=a * ka, stroke=12, cap=skia.Paint.kRound_Cap))
    cx = bx0 + (bx1 - bx0) * min(k * 0.833, 0.833)
    cv.drawCircle(cx, by, 9, paint(INK, a=a))
    draw_text(cv, "60K", bx0 + (bx1 - bx0) * 0.5, by + 34, font("inter_sb", 19), MUTED, a=a * ka, align="center")
    draw_text(cv, "100K", bx0 + (bx1 - bx0) * 0.833, by + 34, font("inter_sb", 19), MUTED, a=a * ka, align="center")
    draw_text(cv, "CHECK YOUR MANUAL", x0 + w / 2, y0 + h + 40, font("inter_xb", 22), YEL, a=a * appear(t, T_MILES),
              align="center", tracking=2)


def draw_header(cv, t):
    k = win(t, T_REALLY, T_END, 0.3, 0.3)
    sec = [(0, "", RED), (T_BELT_L, "THE TIMING BELT", CYAN), (T_HALF, "CAM TURNS AT HALF SPEED", YEL),
           (T_VALV_L, "VALVES IN STEP", CYAN), (T_KEY, "INTERFERENCE ENGINE", RED), (T_NEVER, "NEVER AT ONCE", GREEN),
           (T_BREAK, "BELT SNAPPED", RED), (T_CAMSTOPS, "CAM STOPPED · VALVE OPEN", RED),
           (T_SLAM, "PISTON HITS VALVE", RED), (T_FREE_L, "FREE-RUNNING ENGINE", GREEN), (T_RE, "WHY RISK IT?", YEL),
           (T_REASON, "COMPRESSION", AMBER), (T_OUTRO, "MAINTENANCE", YEL)]
    txt, c = "", RED
    for ts, s, cc in sec:
        if t >= ts - 0.1:
            txt, c = s, cc
    if txt:
        brand.status_pill(cv, k, txt, c)
    na = win(t, T_BELT_L, T_RE, 0.3, 0.3)
    if na > 0:
        brand.note(cv, "ANIMATION SLOWED", na, dy=-80)
    sa = win(t, T_REALLY, T_FREE_L, 0.3, 0.3)
    if sa > 0:
        draw_text(cv, "SIMPLIFIED · ONE VALVE SHOWN · NOT TO SCALE", 70, 312, font("inter_sb", 18), MUTED, a=0.85 * sa,
                  tracking=2)


# ================================================================== draw
def draw(cv, t):
    ke = 1 - current.ending_k(t)
    draw_hook(cv, t, win(t, -1, T_REALLY + 0.35, 0.0, 0.45))
    a_main, lay = draw_engines(cv, t, ke)
    labels(cv, t, ke, lay)
    turn_tiles(cv, t, win(t, T_CRANKSHAFT - 0.2, T_VALV_L + 0.1, 0.3, 0.3) * ke)
    graph(cv, t, win(t, T_INTERF - 0.2, T_FREE_L - 0.1, 0.35, 0.35) * ke)
    pair_titles(cv, t, win(t, T_FREE_L - 0.2, T_OUTRO - 0.1, 0.3, 0.3) * ke)
    free_gap(cv, t, ke)
    comp_panel(cv, t, win(t, T_REASON - 0.2, T_OUTRO - 0.05, 0.3, 0.3) * ke)
    service_tile(cv, t, win(t, T_REPLACE - 0.2, T_END, 0.3, 0.3) * ke)
    # rehook
    qk = win(t, T_WHY2 - 0.2, T_REASON + 0.1, 0.25, 0.3) * ke
    if qk > 0:
        draw_text(cv, "?", 540, 1000, font("inter_blk", 240), YEL, a=qk, align="center", glow=18)
    # stamps
    brand.stamp(cv, t, "NEVER TOGETHER", T_NEVER - 0.05, dur=T_SNAP_L - T_NEVER + 0.1, center=(540, 1330),
                color=GREEN, bg=hx("#06281a"))
    brand.stamp(cv, t, "SNAP!", T_BREAK, dur=T_CAMSTOPS - T_BREAK + 0.2, center=(540, 1330))
    brand.stamp(cv, t, "BENT VALVE", T_BEND - 0.1, dur=T_FREE_L - T_BEND, center=(540, 1330))
    brand.stamp(cv, t, "JUST STOPS", T_JSTOPS - 0.1, dur=T_RE - T_JSTOPS + 0.1, center=(540, 1330), color=CYAN,
                bg=hx("#06202a"))
    brand.stamp(cv, t, "WHY RISK IT?", T_WHY2 - 0.05, dur=T_REASON - T_WHY2, center=(540, 1330), color=YEL,
                bg=hx("#2a2405"))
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
    n = int(0.01 * SR)
    x[:n] *= np.linspace(0, 1, n)
    x[-n:] *= np.linspace(1, 0, n)
    return x.astype(np.float32)


def _cruise(dur):
    """Generic four-cylinder cruising note heard from outside; it loses drive at the snap and dies away."""
    rng = np.random.default_rng(11)
    n = int(dur * SR)
    tt = np.arange(n) / SR
    rpm = np.where(tt < T_SNAPS_H, 2600.0, 700 + 1900 * np.exp(-(tt - T_SNAPS_H) / 0.8))
    fire = rpm * 2 / 60.0
    ph = np.cumsum(fire) / SR
    pulse = np.exp(-((ph % 1.0) / 0.2)) * (1 + 0.2 * rng.standard_normal(n))
    x = _lp(pulse, 700) - _lp(pulse, 40) + 0.25 * _lp(rng.standard_normal(n), 500)
    lvl = np.where(tt < T_SNAPS_H, 1.0, np.exp(-(tt - T_SNAPS_H) / 0.9))
    env = np.minimum(1, tt / 0.05) * np.minimum(1, (dur - tt) / 0.3)
    return _norm(np.tanh(x * 2.2) * lvl * env, 0.8)


def _snap():
    """Belt letting go: a sharp crack, then the loose end slapping."""
    rng = np.random.default_rng(3)
    n = int(0.7 * SR)
    tt = np.arange(n) / SR
    crack = _hp(rng.standard_normal(n), 1500) * np.exp(-tt / 0.012)
    slap = np.zeros(n)
    for k, t0 in enumerate((0.09, 0.2, 0.33)):
        m = (tt >= t0)
        slap += m * _lp(rng.standard_normal(n), 2500) * np.exp(-np.maximum(0, tt - t0) / 0.02) * (0.6 - 0.15 * k)
    return _norm(crack * 1.4 + slap, 0.9)


def _strike():
    """Steel valve struck by the piston: inharmonic metallic partials over a dull thud."""
    rng = np.random.default_rng(8)
    n = int(1.4 * SR)
    tt = np.arange(n) / SR
    x = np.zeros(n)
    for f, d, g in ((523, 0.35, 0.7), (1187, 0.22, 0.5), (1934, 0.15, 0.4), (2861, 0.09, 0.3), (3720, 0.06, 0.2)):
        x += g * np.sin(TAU * f * tt + rng.uniform(0, TAU)) * np.exp(-tt / d)
    thud = _lp(rng.standard_normal(n), 220) * np.exp(-tt / 0.08) * 3.0
    hit = _hp(rng.standard_normal(n), 2500) * np.exp(-tt / 0.006)
    return _norm(x + thud + hit, 0.9)


def _valvetrain(t0, t1):
    """Soft tappet ticks each time the (slowed) valve seats, following the real crank history."""
    n = int((t1 - t0 + 0.5) * SR)
    x = np.zeros(n)
    rng = np.random.default_rng(4)
    ts = np.arange(t0, t1, 1 / 200)
    prev = None
    for tt_ in ts:
        if tt_ >= T_BREAK:
            break
        l = lift_of(theta_main(tt_))
        if prev is not None and prev > 0.5 and l <= 0.5:
            i = int((tt_ - t0) * SR)
            m = int(0.05 * SR)
            if i + m < n:
                x[i:i + m] += _hp(rng.standard_normal(m), 3000) * np.exp(-np.arange(m) / (0.004 * SR))
        prev = l
    return _norm(x + 1e-6 * rng.standard_normal(n), 0.6)


def _make_sfx():
    import soundfile as sf
    os.makedirs(SFX_DIR, exist_ok=True)
    clips = {"cruise": _cruise(T_WHAT + 0.6), "belt_snap": _snap(), "valve_strike": _strike(),
             "valvetrain": _valvetrain(T_BELT_L, T_BREAK)}
    for name, x in clips.items():
        sf.write(os.path.join(SFX_DIR, f"{name}.wav"), x, SR)


BEAT_ANCHOR = T_BREAKS
MUSIC_START = T_WHAT


def sound():
    _make_sfx()
    sfx = [(0.0, "cruise", 0.32), (T_SNAPS_H - 0.03, "belt_snap", 0.55), (T_SNAPS_H, "impact", 0.3),
           (T_WRECKS - 0.05, "clunk", 0.3), (T_ANOTHER - 0.05, "tick", 0.3), (T_WHY - 0.1, "impact", 0.3),
           (T_WHAT - 0.1, "whoosh_big", 0.3), (T_BELT_L, "valvetrain", 0.35),
           (T_BELT_W - 0.05, "tick", 0.3), (T_CRANKSHAFT - 0.05, "tick", 0.25), (T_CAMSHAFT - 0.05, "tick", 0.25),
           (T_HALF - 0.1, "clunk", 0.3), (T_LOBES - 0.05, "tick", 0.25), (T_SPRINGS - 0.05, "tick", 0.25),
           (T_INTERF - 0.1, "whoosh_down", 0.25), (T_SPACE - 0.05, "tick", 0.3), (T_NEVER - 0.1, "clunk", 0.3),
           (T_BREAK - 0.02, "belt_snap", 0.6), (T_BREAK, "impact", 0.35), (T_CAMSTOPS - 0.05, "clunk", 0.3),
           (T_SLAM - 0.02, "valve_strike", 0.6), (T_SLAM, "impact_long", 0.4), (T_PISTONS_B - 0.05, "clunk", 0.3),
           (T_FREE_L - 0.3, "whoosh_up", 0.25), (T_FB, "belt_snap", 0.3), (T_JSTOPS - 0.05, "tick", 0.3),
           (T_WHY2 - 0.15, "impact", 0.35), (T_REASON - 0.2, "whoosh_down", 0.25), (T_HIGHER - 0.1, "impact", 0.3),
           (T_POWER - 0.05, "tick", 0.3), (T_EFF - 0.05, "tick", 0.3), (T_OUTRO - 0.3, "whoosh_up", 0.25),
           (T_SIXTY - 0.05, "tick", 0.3), (T_MILES - 0.05, "tick", 0.3), (T_APART - 0.1, "clunk", 0.35)]
    return {"build": (T_KEY, T_BREAKS), "drop": (T_BREAKS, T_OUTRO - 0.05), "sfx": sfx, "music_gain": 0.5}
