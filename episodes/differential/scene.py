"""How a differential actually works: visuals + sound plan. Every cue is tied to a narration word via F(line, word).

Scenes
  HOOK  (hook, what, dist)  TOP-DOWN night street: a generic car (no badges) takes a 90-degree left turn. Its two rear
                    wheels leave glowing trails (inside cyan, outside red) and a panel counts each wheel's distance
                    (exact arc geometry: 1.6 m rear track, 6 m centre radius) until the outside is +2.5 m ahead.
                    On "fight?" the car x-rays to the rear axle and the diff glows. On "however tight" a tighter ghost
                    turn shows the same +2.5 m (difference = turn angle x track width).
  DIFF  (parts .. outro)    3/4 assembly built as it is named: driveshaft + pinion, ring gear, carrier (glass), two
                    spider gears on their pin, two side gears, axles out to two tyres. Real bevel kinematics:
                    pinion 11 T : ring 41 T, side gears 16 T, spiders 10 T on cones that share one apex.
                    Straight: all one block (spiders do not turn on the pin). Corner: inside wheel slows by D, outside
                    speeds up by D, spiders spin at 1.6 x D, carrier = average (LEFT / CARRIER / RIGHT bars).
                    Ice: right wheel on ice runs at 2 x carrier, left stands still, equal (tiny) torque bars.
Audio: tyre roll + engine hum, gear whine from the ring-gear tooth rate, and wheel-spin whirr, synthesized here.
"""
import math
import os

import numpy as np
import skia

from ev import brand, current, look
from ev.current import tl
from ev.gfx import *
from ev.parts import rev, rev3, rev3_point, ring_front, _axmap, cyl3, _radial_depth

F, L = tl.find, tl.line
T_TOTAL = tl.total
T_END, T_TOPIC = current.t_end, current.t_topic
T_HOOK_OUT = current.hook_out
TAU = 2 * math.pi

# ================================================================== cue times
T_CORNER = F("hook", "corner,")
T_OUTSIDE_H = F("hook", "outside")
T_FARTHER_H = F("hook", "farther")
T_INSIDE_H = F("hook", "inside")
T_SAME_H = F("hook", "same", 0)
T_AXLE_H = F("hook", "axle.")
T_WHY = F("hook", "why")
T_FIGHT = F("hook", "fight?")
T_WHAT = L("what")["start"]
T_DIFFW = F("what", "differential")
T_DIST = L("dist")["start"]
T_NINETY = F("dist", "ninety")
T_OUT_D = F("dist", "outside")
T_TWO = F("dist", "two")
T_FAR_D = F("dist", "farther,")
T_HOWEVER = F("dist", "however")
T_PARTS = L("parts")["start"]
T_DRIVE = F("parts", "driveshaft")
T_PINION = F("parts", "pinion,")
T_RING = F("parts", "ring")
T_BOLTED = F("parts", "bolted")
T_CARRIER = F("parts", "carrier.")
T_INSIDE_P = F("parts", "inside,")
T_SPIDER = F("parts", "spider")
T_PIN = F("parts", "pin,")
T_SIDE = F("parts", "side")
T_AXLE = F("parts", "axle.")
T_STRAIGHT = L("straight")["start"]
T_BLOCK = F("straight", "block.")
T_RIDE = F("straight", "ride")
T_RE = L("rehook")["start"]
T_CHANGES = F("rehook", "changes")
T_CORNER_R = F("rehook", "corner?")
T_KEY = L("key")["start"]
T_SLOWS = F("key", "slows")
T_HOLDS = F("key", "holds")
T_BACK = F("key", "back.")
T_SPIDER_K = F("key", "spider")
T_SPIN = F("key", "spin")
T_PUSH = F("key", "push")
T_AHEAD = F("key", "ahead")
T_SAME_K = F("key", "same")
T_CARRIER_K = F("key", "carrier")
T_AVERAGE = F("key", "average")
T_WEAK = L("weak")["start"]
T_CATCH = F("weak", "catch:")
T_SAME_W = F("weak", "same")
T_TORQUE = F("weak", "torque.")
T_ICE = F("weak", "ice,", 0)
T_SPINS = F("weak", "spins")
T_TWICE = F("weak", "twice")
T_SITS = F("weak", "sits")
T_TINY = F("weak", "tiny")
T_OUTRO = L("outro")["start"]
T_PEEL = F("outro", "peel,")
T_LIMITED = F("outro", "limited")
T_SAME_O = F("outro", "same")
T_ANY = F("outro", "any")

S_HOOK = (0.0, T_PARTS + 0.5)
S_DIFF = (T_PARTS - 0.3, T_TOTAL + 1.0)


def scene_k(t, s, fin=0.3, fout=0.3):
    return win(t, s[0], s[1], fin, fout)


def appear(t, t0):
    return eout(lin(t, t0 - 0.15, t0 + 0.35))


C_STEEL = hx("#aab4c3")
C_GEAR = hx("#b9c2cf")
C_DARK = hx("#5d6879")
C_TYRE = hx("#191c22")
C_ICE = hx("#bfe8ff")

# ================================================================== HOOK: top-down corner (world in metres)
PX = 48.0                   # px per metre
RC = 6.0                    # rear-axle centre radius
TRACK = 1.6                 # rear track (midsize sedan, research fact 2)
WB = 2.8                    # wheelbase
LA, LB = 4.0, 1.5           # straight before / after the arc
CX, CY = 420.0, 1150.0      # arc centre on screen
ARC = RC * math.pi / 2
PATH_L = LA + ARC + LB
T_MOVE_END = T_FIGHT + 1.2


def path_s(t):
    """Distance travelled by the rear-axle centre (m): moving from frame 1, easing to a stop."""
    u = clamp(t / T_MOVE_END)
    return PATH_L * (u * (2 - u) * 0.85 + 0.15 * u)


def path_at(s, r_off=0.0):
    """Screen point + heading at path distance s; r_off = lateral offset to the LEFT (m). Returns (pt, heading, phi)."""
    if s < LA:
        y = CY + (LA - s) * PX
        h = np.array([0.0, -1.0])
        p = np.array([CX + RC * PX, y])
        phi = 0.0
    elif s < LA + ARC:
        phi = (s - LA) / RC
        p = np.array([CX + RC * PX * math.cos(phi), CY - RC * PX * math.sin(phi)])
        h = np.array([-math.sin(phi), -math.cos(phi)])
    else:
        phi = math.pi / 2
        p = np.array([CX - (s - LA - ARC) * PX, CY - RC * PX])
        h = np.array([-1.0, 0.0])
    left = np.array([h[1], -h[0]])
    return p + left * r_off * PX, h, phi


def wheel_dist(s, side):
    """Distance rolled by the inside (side=+1, left) or outside (side=-1) rear wheel (m)."""
    r = RC - side * TRACK / 2
    a = clamp((s - LA) / ARC) * (math.pi / 2)
    return min(s, LA) + r * a + max(0.0, s - LA - ARC)


def trail(s_end, side, n=160):
    ss = np.linspace(0, max(1e-3, s_end), n)
    return np.array([path_at(s, side * TRACK / 2)[0] for s in ss])


def steer(s):
    """Front-wheel steer angle (rad): ramps in/out around the arc (Ackermann-ish, atan(WB/R))."""
    full = math.atan(WB / RC)
    k = clamp(lin(s, LA - 1.0, LA + 0.4)) * (1 - clamp(lin(s, LA + ARC - 0.6, LA + ARC + 0.8)))
    return full * ease(k)


CAR_BODY = np.array([[-1.0, -0.92], [3.6, -0.92], [3.85, -0.75], [3.95, 0.0], [3.85, 0.75], [3.6, 0.92],
                     [-1.0, 0.92], [-1.12, 0.6], [-1.12, -0.6]])


def to_screen(p, h, uv):
    left = np.array([h[1], -h[0]])
    uv = np.asarray(uv, float)
    return p[None, :] + PX * (uv[:, :1] * h[None, :] + uv[:, 1:2] * left[None, :])


def draw_car_top(cv, s, xray=0.0, glow=0.0):
    p, h, _ = path_at(s)
    left = np.array([h[1], -h[0]])
    # shadow
    sh = to_screen(p + np.array([6, 8]), h, CAR_BODY)
    cv.drawPath(poly_path(sh), paint(hx("#000000"), a=0.5, blur=10))
    # wheels (under the body edge)
    for (u, v, st) in ((0.0, 0.8, 0.0), (0.0, -0.8, 0.0), (WB, 0.8, steer(s)), (WB, -0.8, steer(s))):
        c = math.cos(st), math.sin(st)
        hw = np.array([h[0] * c[0] + left[0] * c[1], h[1] * c[0] + left[1] * c[1]])
        q = to_screen(p, h, [[u, v]])[0]
        lw = np.array([hw[1], -hw[0]])
        pts = np.array([q + PX * (a * hw + b * lw) for a, b in ((-0.33, -0.12), (0.33, -0.12), (0.33, 0.12),
                                                                    (-0.33, 0.12))])
        cv.drawPath(poly_path(pts), paint(C_TYRE))
        cv.drawPath(poly_path(pts), paint(hx("#3a4252"), stroke=1.5))
    body = to_screen(p, h, CAR_BODY)
    cv.drawPath(poly_path(body), paint(hx("#2f5b7a"), a=1 - 0.7 * xray))
    cv.drawPath(poly_path(body), paint(hx("#7fb0d6"), a=0.6 * (1 - xray) + 0.4, stroke=2))
    glass = to_screen(p, h, [[0.1, -0.72], [0.55, -0.78], [2.05, -0.78], [2.45, -0.7], [2.45, 0.7], [2.05, 0.78],
                             [0.55, 0.78], [0.1, 0.72]])
    gp = skia.Paint(AntiAlias=True)
    gp.setShader(lin_grad(tuple(glass[0]), tuple(glass[3]), [hx("#0f1a2b"), hx("#6f95c4")]))
    gp.setAlphaf(1 - 0.75 * xray)
    cv.drawPath(poly_path(glass), gp)
    roof = to_screen(p, h, [[0.6, -0.66], [1.95, -0.66], [1.95, 0.66], [0.6, 0.66]])
    cv.drawPath(poly_path(roof), paint(hx("#264b66"), a=1 - 0.75 * xray))
    # lights
    for v in (-0.62, 0.62):
        hl = to_screen(p, h, [[3.86, v]])[0]
        look.bloom(cv, hl[0], hl[1], 9, hx("#fff4d6"), a=0.95)
        tlp = to_screen(p, h, [[-1.08, v]])[0]
        look.bloom(cv, tlp[0], tlp[1], 7, RED, a=0.8)
    if xray > 0:
        # drivetrain: engine up front, driveshaft back to the diff on the rear axle
        eng = to_screen(p, h, [[2.7, -0.45], [3.5, -0.45], [3.5, 0.45], [2.7, 0.45]])
        cv.drawPath(poly_path(eng), paint(hx("#06202c"), a=0.9 * xray))
        cv.drawPath(poly_path(eng), paint(CYAN, a=0.8 * xray, stroke=2))
        a0, a1 = to_screen(p, h, [[0.0, 0.8], [0.0, -0.8]])
        cv.drawLine(*a0, *a1, paint(C_STEEL, a=xray, stroke=6, cap=skia.Paint.kRound_Cap))
        d0, d1 = to_screen(p, h, [[0.15, 0.0], [2.7, 0.0]])
        cv.drawLine(*d0, *d1, paint(C_STEEL, a=xray, stroke=5))
        dc = to_screen(p, h, [[0.0, 0.0]])[0]
        if glow > 0:
            cv.drawCircle(*dc, 26, paint(RED, a=0.7 * glow * xray, blur=12))
        cv.drawCircle(*dc, 15, paint(mix(STEEL_D, RED, 0.6), a=xray))
        cv.drawCircle(*dc, 15, paint(RED, a=xray, stroke=3))
        return dc
    return to_screen(p, h, [[0.0, 0.0]])[0]


def draw_ground(cv):
    # city blocks + the road along the car's path
    for (x0, y0, x1, y1) in ((-10, 520, 120, 600), (700, 520, 1090, 900), (-10, 1380, 330, 1500),
                             (860, 1000, 1090, 1500)):
        pass
    road = skia.Path()
    pts = np.array([path_at(s)[0] for s in np.linspace(-6, PATH_L + 6, 200)])
    # extend the straights past the ends
    road.moveTo(CX + RC * PX, 2000)
    for q in pts:
        road.lineTo(*q)
    road.lineTo(-200, CY - RC * PX)
    cv.drawPath(road, paint(hx("#5d6676"), stroke=PX * 9.4, join=skia.Paint.kRound_Join))
    cv.drawPath(road, paint(hx("#1b1f27"), stroke=PX * 9.0, join=skia.Paint.kRound_Join))
    # lane line (dashed, offset to the right side of travel)
    lane = []
    for s in np.linspace(-6, PATH_L + 6, 400):
        lane.append(path_at(s, -3.0)[0])
    lane = np.array(lane)
    pe = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=5,
                    PathEffect=skia.DashPathEffect.Make([34, 30], 0))
    pe.setColor(col(hx("#d9d2b8"), 0.45))
    cv.drawPath(poly_path(lane, close=False), pe)
    # inside-corner block (kerb) with a few street lamps
    blk = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-40, CY - RC * PX + 4.6 * PX, CX + RC * PX - 4.6 * PX, 1500), 40, 40)
    cv.drawRRect(blk, paint(hx("#0c1420")))
    cv.drawRRect(blk, paint(hx("#2a3446"), stroke=3))
    for (x, y) in ((160, 1250), (300, 1360), (60, 1130)):
        cv.drawRect(skia.Rect.MakeXYWH(x - 40, y - 40, 80, 80), paint(hx("#121c2c")))
        cv.drawRect(skia.Rect.MakeXYWH(x - 40, y - 40, 80, 80), paint(hx("#22304a"), stroke=2))
    for (x, y) in ((430, 950), (180, 1000)):
        look.bloom(cv, x, y, 10, hx("#ffd99a"), a=0.7)
        cv.drawCircle(x, y, 70, paint(hx("#ffd99a"), a=0.06, blur=30))


def draw_trail(cv, pts, c, a, glow=0.0):
    if len(pts) < 2 or a <= 0:
        return
    pth = poly_path(pts, close=False)
    cv.drawPath(pth, paint(c, a=0.35 * a, stroke=14, blur=8))
    cv.drawPath(pth, paint(c, a=a, stroke=5, cap=skia.Paint.kRound_Cap))
    if glow > 0:
        cv.drawPath(pth, paint(c, a=0.6 * glow * a, stroke=22, blur=14))


def ghost_arc(cv, r_c, side, c, a):
    r = (r_c - side * TRACK / 2) * PX
    th = np.linspace(0, math.pi / 2, 80)
    pts = np.stack([CX + r * np.cos(th), CY - r * np.sin(th)], 1)
    pe = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=4,
                    PathEffect=skia.DashPathEffect.Make([14, 10], 0))
    pe.setColor(col(c, a))
    cv.drawPath(poly_path(pts, close=False), pe)


def dist_row(cv, y, name, val, c, a, x0=90, x1=560):
    if a <= 0:
        return
    draw_text(cv, name, x0, y - 16, font("inter_xb", 21), c, a=a, tracking=3)
    cv.drawLine(x0, y + 8, x1, y + 8, paint(hx("#263043"), a=a, stroke=14, cap=skia.Paint.kRound_Cap))
    fr = clamp(val / 17.0)
    if fr > 0.003:
        cv.drawLine(x0, y + 8, x0 + (x1 - x0) * fr, y + 8, paint(c, a=a, stroke=14, cap=skia.Paint.kRound_Cap))
    draw_text(cv, f"{val:4.1f} M", 935, y + 16, font("inter_blk", 44), INK, a=a, align="right")


def draw_hook(cv, t, k):
    if k <= 0:
        return
    s = path_s(t)
    zoom = ease(lin(t, T_HOWEVER + 1.2, T_PARTS + 0.4))
    cv.saveLayerAlpha(None, int(255 * k))
    cv.save()
    if zoom > 0:
        p0, _, _ = path_at(PATH_L)
        cv.translate(*p0)
        cv.scale(1 + 2.2 * zoom, 1 + 2.2 * zoom)
        cv.translate(-p0[0], -p0[1])
    draw_ground(cv)
    look.vignette(cv, 0.3)
    # trails of the two rear wheels
    ain = eout(lin(t, 0.0, 0.4))
    hl_out = win(t, T_OUTSIDE_H - 0.1, T_INSIDE_H, 0.2, 0.3) + win(t, T_OUT_D - 0.1, T_HOWEVER, 0.2, 0.3)
    hl_in = win(t, T_INSIDE_H - 0.1, T_SAME_H, 0.2, 0.3)
    draw_trail(cv, trail(s, +1), CYAN, ain, hl_in)
    draw_trail(cv, trail(s, -1), RED, ain, hl_out)
    gk = win(t, T_HOWEVER - 0.15, T_PARTS + 0.2, 0.3, 0.3)
    if gk > 0:
        ghost_arc(cv, 3.0, +1, CYAN, 0.9 * gk)
        ghost_arc(cv, 3.0, -1, RED, 0.9 * gk)
    xray = eout(lin(t, T_FIGHT - 0.35, T_FIGHT + 0.2))
    glow = (0.5 + 0.5 * math.sin(t * 9)) if t > T_FIGHT - 0.3 else 0.0
    dc = draw_car_top(cv, s, xray=xray, glow=glow)
    cv.restore()
    cv.restore()
    # labels on the trails
    if zoom < 0.05:
        pin_, _, _ = path_at(LA + ARC * 0.55, TRACK / 2)
        pout, _, _ = path_at(LA + ARC * 0.55, -TRACK / 2)
        brand.label(cv, t, "INSIDE WHEEL", tuple(pin_), (60, 760), CYAN, T_INSIDE_H - 0.1, T_WHAT)
        brand.label(cv, t, "OUTSIDE WHEEL", tuple(pout), (640, 760), RED, T_OUTSIDE_H - 0.1, T_WHAT)
        brand.label(cv, t, "DIFFERENTIAL", tuple(dc), (420, 1300), RED, T_FIGHT - 0.1, T_DIST + 0.2)
    # distance panel
    pk = k * eout(lin(t, 0.0, 0.3)) * (1 - zoom)
    if pk > 0:
        rr = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(60, 478, 1020, 650), 24, 24)
        cv.saveLayerAlpha(None, int(255 * pk))
        cv.drawRRect(rr, paint(hx("#07101a"), a=0.9))
        cv.drawRRect(rr, paint(hx("#1f3a4a"), stroke=2))
        cv.restore()
        dist_row(cv, 528, "INSIDE REAR WHEEL", wheel_dist(s, +1), CYAN, pk)
        dist_row(cv, 608, "OUTSIDE REAR WHEEL", wheel_dist(s, -1), RED, pk)
        d = wheel_dist(s, -1) - wheel_dist(s, +1)
        if d > 0.05:
            pill(cv, 655, 568, f"+{d:.1f} M", font("inter_blk", 30), INK, border=RED, a=pk * clamp(d / 0.4),
                 align="center", tracking=2, dot=RED)
    brand.stamp(cv, t, "WHY NO FIGHT?", T_FIGHT - 0.2, dur=T_WHAT - T_FIGHT + 0.35, center=(540, 1300))
    brand.stamp(cv, t, "+2.5 M FARTHER", T_TWO - 0.1, dur=T_HOWEVER - T_TWO + 0.1, center=(600, 1330))
    nk = win(t, T_NINETY - 0.2, T_PARTS, 0.3, 0.3) * (1 - zoom) * k
    if nk > 0:
        pill(cv, 600, 700, "90° TURN · 1.6 M REAR TRACK", font("inter_xb", 24), INK, border=YEL, a=nk,
             align="center", tracking=2)
    hk = win(t, T_HOWEVER - 0.1, T_PARTS, 0.25, 0.3) * k * (1 - zoom)
    if hk > 0:
        pill(cv, 560, 1330, "TIGHTER TURN: STILL +2.5 M", font("inter_xb", 28), INK, border=RED, a=hk,
             align="center", tracking=2, dot=RED)
        draw_text(cv, "EXTRA = TRACK × ANGLE = 1.6 × π/2", 560, 1395, font("inter_sb", 22), MUTED, a=hk,
                  align="center", tracking=2)


# ================================================================== DIFF: 3D model
# Axle along X (+X = car's right side, nearer the camera), Y down, z toward the rear (-z = forward, the driveshaft).
N_PIN, N_RING, N_SIDE, N_SPI = 11, 41, 16, 10
RATIO = N_RING / N_PIN
SPI_K = N_SIDE / N_SPI          # spider turns per unit side-gear motion relative to the carrier
APEX_A = -34.0                  # pinion axis crosses the axle line at X = APEX_A (shared pitch apex); ring on the far (left) side
W_C = 1.15                      # carrier speed (rad/s on screen, slowed)


def delta_rate(t):
    """d(delta)/dt where right wheel = carrier + delta, left = carrier - delta (rad/s)."""
    if t < T_SLOWS - 0.1:
        return 0.0
    if t < T_WEAK:
        # corner: inside (left) slows, outside (right) speeds up by the same amount
        k = ease(lin(t, T_SLOWS - 0.1, T_HOLDS + 0.3)) * (1 - ease(lin(t, T_WEAK - 0.6, T_WEAK)))
        return 0.38 * W_C * k
    if t < T_OUTRO + 0.4:
        # ice: right wheel spins at twice the carrier, left stands still
        return W_C * ease(lin(t, T_ICE - 0.2, T_SPINS + 0.2))
    return W_C * (1 - ease(lin(t, T_OUTRO + 0.4, T_OUTRO + 1.6)))


def _sim():
    ts = np.arange(0, T_TOTAL + 1.0, 1 / 240)
    rates = np.array([delta_rate(x) for x in ts])
    dl = np.concatenate([[0], np.cumsum((rates[1:] + rates[:-1]) / 2 * np.diff(ts))])
    return ts, rates, dl


_TS, _DR, _DL = _sim()


def kin(t):
    """Angles: carrier, left wheel, right wheel, spider (relative spin), pinion; and rates."""
    th_c = W_C * t
    dl = float(np.interp(t, _TS, _DL))
    dr = float(np.interp(t, _TS, _DR))
    return {"c": th_c, "L": th_c - dl, "R": th_c + dl, "spi": -SPI_K * dl, "pin": 0.4 - RATIO * th_c,
            "wL": W_C - dr, "wR": W_C + dr, "wS": SPI_K * dr}


def diff_pj(t):
    zo = ease(lin(t, T_WEAK - 0.4, T_ICE + 0.2))
    s = 1.95 - 0.12 * zo
    return Proj(515, 850 - 50 * zo, s, yaw=62, pitch=22)


def draw_teeth_cone(cv, pj, o, u, d0, r0, d1, r1, n, psi0, c, a, w=1.6, ref=(1, 0, 0)):
    """Tooth lines on a bevel cone about axis u through o: from (d0, r0) to (d1, r1), front-facing ones only."""
    psi = psi0 + np.arange(n) * TAU / n
    P0 = rev3_point(o, u, np.full(n, d0), np.full(n, r0), psi, ref)
    P1 = rev3_point(o, u, np.full(n, d1), np.full(n, r1), psi, ref)
    cen = rev3_point(o, u, (d0 + d1) / 2, 0.0, 0.0, ref).reshape(-1, 3)[0]
    for i in range(n):
        mid = (P0[i] + P1[i]) / 2
        dep = pj.depth(*(mid - cen))
        aa = a * (1.0 if dep < 0 else 0.0)
        if aa > 0:
            q0, q1 = pj(*P0[i]), pj(*P1[i])
            cv.drawLine(*q0, *q1, paint(c, a=aa, stroke=w * pj.s))


def side_gear(cv, pj, side, ang, a, hl):
    """Bevel side gear on the axle (side = -1 left, +1 right). Pitch cone r = 1.6 X (apex at the centre)."""
    if a <= 0:
        return
    sg = float(side)
    u = (sg, 0.0, 0.0)
    rev3(cv, pj, (0, 0, 0), u, [21, 30, 36, 36, 60], [33.6, 48, 46, 15, 15], C_GEAR, alpha=a,
         edge=mix(hx("#3a4456"), CYAN, hl), glow=hl)
    draw_teeth_cone(cv, pj, (0, 0, 0), u, 21, 33.6, 30, 48, N_SIDE, sg * ang, hx("#4b5566"), a * 0.9)
    # yellow index mark so its rotation reads
    P = rev3_point((0, 0, 0), u, 33, 47, sg * ang)
    q = pj(*P)
    cv.drawCircle(*q, 4.2 * pj.s, paint(YEL, a=a))


def spider(cv, pj, th_c, sgn, spin, a, hl):
    """Spider gear on the pin, outward axis u at carrier angle th_c (+ pi for the second one)."""
    if a <= 0:
        return
    ang = th_c + (0 if sgn > 0 else math.pi)
    u = (0.0, math.cos(ang), math.sin(ang))
    rev3(cv, pj, (0, 0, 0), u, [33.6, 48, 54, 54], [21, 30, 28, 9], hx("#c9d1dc"), alpha=a,
         edge=mix(hx("#3a4456"), RED, hl), glow=hl)
    draw_teeth_cone(cv, pj, (0, 0, 0), u, 33.6, 21, 48, 30, N_SPI, spin, hx("#4b5566"), a * 0.9)
    P = rev3_point((0, 0, 0), u, 47, 29, spin)
    cv.drawCircle(*pj(*P), 4.0 * pj.s, paint(YEL, a=a))


def ring_gear(cv, pj, ang, a, hl):
    if a <= 0:
        return
    # teeth face: cone r from 80..105, X = APEX_A + r / tan(75 deg)  (pitch cone shared with the pinion)
    k = math.tan(math.atan(RATIO))
    xs = [APEX_A - 80 / k, APEX_A - 105 / k]
    rev(cv, pj, "x", (0, 0), [-76, -76, xs[1], xs[0]], [64, 104, 105, 80], hx("#9aa4b3"), alpha=a,
        edge=mix(STEEL_D, CYAN, hl), glow=hl)
    th = ang + np.arange(N_RING) * TAU / N_RING
    for x in th:
        p0 = np.array(_axmap("x", xs[0], 80, x, (0, 0)), float)
        p1 = np.array(_axmap("x", xs[1], 105, x, (0, 0)), float)
        dep = _radial_depth(pj, "x", x)
        if dep < 0.15:
            cv.drawLine(*pj(*p0), *pj(*p1), paint(hx("#4b5566"), a=a * 0.85, stroke=1.5 * pj.s))
    cv.drawCircle(*pj(*_axmap("x", xs[1] + 1, 103, ang, (0, 0))), 4.4 * pj.s, paint(YEL, a=a))


def pinion(cv, pj, ang, a, hl, a_shaft):
    """Pinion on the driveshaft axis (X = APEX_A, Y = 0, along -z); pitch cone apex on the axle line."""
    o = (APEX_A, 0.0, 0.0)
    u = (0.0, 0.0, -1.0)
    rp0, rp1 = 80 / RATIO, 105 / RATIO
    if a_shaft > 0:
        cyl3(cv, pj, (APEX_A, 0, -112), (APEX_A, 0, -330), 11, hx("#8f9aab"), alpha=a_shaft,
             edge=mix(hx("#3a4456"), CYAN, hl), glow=hl)
        rev3(cv, pj, o, u, [150, 150, 160, 160], [12, 30, 30, 12], hx("#7d8798"), alpha=a_shaft)
        # flange bolts turn with the shaft
        for j in range(4):
            P = rev3_point(o, u, 160.5, 22, ang + j * TAU / 4, ref=(1, 0, 0))
            cv.drawCircle(*pj(*P), 2.6 * pj.s, paint(YEL if j == 0 else hx("#3a4456"), a=a_shaft))
    if a > 0:
        rev3(cv, pj, o, u, [80, 105, 112, 112], [rp0, rp1, rp1 - 2, 10], C_GEAR, alpha=a,
             edge=mix(hx("#3a4456"), CYAN, hl), glow=hl)
        draw_teeth_cone(cv, pj, o, u, 80, rp0, 105, rp1, N_PIN, ang, hx("#4b5566"), a * 0.9)


def axle(cv, pj, side, ang, a):
    if a <= 0:
        return
    x0, x1 = (60.0, 180.0)
    if side < 0:
        x0, x1 = -x1, -x0
    rev(cv, pj, "x", (0, 0), [x0, x1], [9, 9], hx("#b5bfcd"), alpha=a)


R_TYRE = 92.0


def tyre(cv, pj, side, ang, a, ice=0.0, spin_glow=0.0):
    if a <= 0:
        return
    xa, xb = (180.0, 214.0) if side > 0 else (-214.0, -180.0)
    rev(cv, pj, "x", (0, 0), [xa, xa, xb, xb], [40, R_TYRE, R_TYRE, 40], C_TYRE, alpha=a,
        edge=hx("#3a4252"))
    face = xb if side > 0 else xa
    # rim face toward the camera only on the near (right) tyre; the left shows its inner face
    rev(cv, pj, "x", (0, 0), [face - 0.5 * side, face + 0.5 * side] if side > 0 else [face - 0.5, face + 0.5],
        [58, 58], hx("#9aa3b2"), alpha=a)
    for j in range(5):
        th = ang + j * TAU / 5
        p0 = pj(*_axmap("x", face, 14, th, (0, 0)))
        p1 = pj(*_axmap("x", face, 54, th, (0, 0)))
        cv.drawLine(*p0, *p1, paint(hx("#2b3240"), a=a, stroke=4.5 * pj.s / 1.5))
    for j in range(16):
        th = ang + j * TAU / 16
        p0 = pj(*_axmap("x", face, R_TYRE - 14, th, (0, 0)))
        p1 = pj(*_axmap("x", face, R_TYRE - 2, th, (0, 0)))
        cv.drawLine(*p0, *p1, paint(hx("#3b414d"), a=a, stroke=3))
    cv.drawCircle(*pj(*_axmap("x", face, 74, ang, (0, 0))), 6 * pj.s / 1.5, paint(YEL, a=a))
    if spin_glow > 0:
        c = pj(*_axmap("x", face, 0, 0, (0, 0)))
        cv.drawCircle(*c, R_TYRE * pj.s, paint(C_ICE, a=0.35 * spin_glow, stroke=8, blur=10))


def ground_patch(cv, pj, side, c, a, label=None):
    if a <= 0:
        return
    x0, x1 = (150, 245) if side > 0 else (-245, -150)
    pts = pj(np.array([x0, x1, x1, x0]), np.full(4, R_TYRE), np.array([-75, -75, 110, 110]))
    cv.drawPath(poly_path(pts), paint(c, a=0.55 * a))
    cv.drawPath(poly_path(pts), paint(c, a=a, stroke=2.5))
    if label:
        q = pj((x0 + x1) / 2, R_TYRE, 110)
        draw_text(cv, label, q[0], q[1] - 14, font("inter_xb", 24), c, a=a, align="center", tracking=4)


def carrier_shell(cv, pj, ang, a, hl):
    if a <= 0:
        return
    rev(cv, pj, "x", (0, 0), [-64, -50, -40, 40, 50, 64], [20, 56, 66, 66, 56, 20], hx("#2a4a66"), alpha=a,
        fill_a=0.2, edge=mix(hx("#4f6f8f"), CYAN, hl), glow=hl, edge_w=2.2)
    for x in (-40.0, 40.0):
        ring_front(cv, pj, "x", (0, 0), x, 66, mix(hx("#4f6f8f"), CYAN, hl), width=1.5, alpha=a * 0.8)
    # carrier index mark (turns with the ring gear)
    cv.drawCircle(*pj(*_axmap("x", 0, 66, ang, (0, 0))), 4.0 * pj.s, paint(YEL, a=a))


def pin_shaft(cv, pj, th_c, a, hl):
    if a <= 0:
        return
    u = np.array([0.0, math.cos(th_c), math.sin(th_c)])
    cyl3(cv, pj, -58 * u, 58 * u, 6.5, hx("#d7dde6"), alpha=a, edge=mix(hx("#3a4456"), YEL, hl), glow=hl)


def speed_bar(cv, y, name, val, c, a, sub=None, x0=200, x1=700, vmax=210.0):
    if a <= 0:
        return
    draw_text(cv, name, 70, y + 10, font("inter_xb", 23), c, a=a, tracking=2)
    cv.drawLine(x0 + 60, y + 2, x1, y + 2, paint(hx("#263043"), a=a, stroke=16, cap=skia.Paint.kRound_Cap))
    fr = clamp(val / vmax)
    if fr > 0.003:
        cv.drawLine(x0 + 60, y + 2, x0 + 60 + (x1 - x0 - 60) * fr, y + 2,
                    paint(c, a=a, stroke=16, cap=skia.Paint.kRound_Cap))
    draw_text(cv, f"{int(round(val))}%", 900, y + 18, font("inter_blk", 46), INK, a=a, align="right")


def draw_diff(cv, t, k):
    if k <= 0:
        return
    ke = 1 - current.ending_k(t)
    pj = diff_pj(t)
    kn = kin(t)
    # appearance as the parts are named
    a_dr = max(appear(t, T_DRIVE), 0.0)
    a_pin = appear(t, T_PINION)
    a_ring = appear(t, T_RING)
    a_car = appear(t, T_CARRIER)
    a_spi = appear(t, T_SPIDER)
    a_pinsh = appear(t, T_PIN)
    a_side = appear(t, T_SIDE)
    a_ax = appear(t, T_AXLE)
    hl_dr = win(t, T_DRIVE - 0.1, T_PINION, 0.2, 0.3)
    hl_pin = win(t, T_PINION - 0.1, T_RING, 0.2, 0.3)
    hl_ring = win(t, T_RING - 0.1, T_CARRIER, 0.2, 0.3)
    hl_car = win(t, T_BOLTED - 0.1, T_INSIDE_P, 0.2, 0.3) + win(t, T_CARRIER_K - 0.1, T_WEAK, 0.2, 0.3)
    hl_spi = win(t, T_SPIDER - 0.1, T_SIDE, 0.2, 0.3) + win(t, T_SPIDER_K - 0.1, T_CARRIER_K, 0.2, 0.3)
    hl_pinsh = win(t, T_PIN - 0.1, T_SIDE, 0.2, 0.3)
    hl_side = win(t, T_SIDE - 0.1, T_STRAIGHT, 0.2, 0.3)
    hl_L = win(t, T_HOLDS - 0.1, T_SPIDER_K, 0.2, 0.3)
    hl_R = win(t, T_PUSH - 0.1, T_CARRIER_K, 0.2, 0.3)
    block = win(t, T_BLOCK - 0.2, T_RE, 0.2, 0.3)
    hl_car += block
    ice = appear(t, T_ICE) * (1 - eout(lin(t, T_OUTRO + 1.0, T_OUTRO + 1.8)))
    cv.saveLayerAlpha(None, int(255 * clamp(k * ke)))
    # ground patches (weak beat)
    ground_patch(cv, pj, -1, hx("#5d6676"), ice * 0.9)
    ground_patch(cv, pj, +1, C_ICE, ice)
    # far side first
    tyre(cv, pj, -1, kn["L"], a_ax, spin_glow=0.0)
    axle(cv, pj, -1, kn["L"], a_ax)
    ring_gear(cv, pj, kn["c"], a_ring, clamp(hl_ring + block))
    # inner parts sorted by depth
    items = []
    for sgn in (1, -1):
        ang = kn["c"] + (0 if sgn > 0 else math.pi)
        dep = pj.depth(0.0, 48 * math.cos(ang), 48 * math.sin(ang))
        items.append((dep, lambda s_=sgn: spider(cv, pj, kn["c"], s_, kn["spi"], a_spi, clamp(hl_spi + block))))
    items.append((pj.depth(-30, 0, 0) + 0.0, lambda: side_gear(cv, pj, -1, kn["L"], a_side,
                                                               clamp(hl_side + hl_L + block))))
    items.append((pj.depth(30, 0, 0), lambda: side_gear(cv, pj, +1, kn["R"], a_side, clamp(hl_side + hl_R + block))))
    items.append((pj.depth(0, 0, 0) + 0.01, lambda: pin_shaft(cv, pj, kn["c"], a_pinsh, hl_pinsh)))
    items.sort(key=lambda x: -x[0])
    for _, fn in items:
        fn()
    carrier_shell(cv, pj, kn["c"], a_car, clamp(hl_car))
    axle(cv, pj, +1, kn["R"], a_ax)
    pinion(cv, pj, kn["pin"], a_pin, clamp(hl_pin + hl_dr + block), a_dr)
    tyre(cv, pj, +1, kn["R"], a_ax, spin_glow=ice * win(t, T_SPINS - 0.2, T_OUTRO + 0.6, 0.2, 0.4))
    cv.restore()

    kk = k * ke
    # ---- ice / asphalt tags
    brand.label(cv, t, "ICE", tuple(pj(197, R_TYRE, 100)), (760, 1040), C_ICE, T_ICE - 0.1, T_OUTRO + 0.8)
    brand.label(cv, t, "ASPHALT", tuple(pj(-197, R_TYRE, 100)), (60, 1040), MUTED, T_ICE - 0.1, T_OUTRO + 0.8)
    # ---- labels (as named)
    brand.label(cv, t, "DRIVESHAFT", tuple(pj(APEX_A, 0, -300)), (60, 1240), CYAN, T_DRIVE - 0.1, T_RING)
    brand.label(cv, t, "PINION", tuple(pj(APEX_A, -24, -95)), (60, 1120), CYAN, T_PINION - 0.1, T_CARRIER)
    brand.label(cv, t, "RING GEAR", tuple(pj(-62, -104, 0)), (640, 520), CYAN, T_RING - 0.1, T_INSIDE_P)
    brand.label(cv, t, "CARRIER", tuple(pj(0, -66, 0)), (330, 520), CYAN, T_CARRIER - 0.1, T_SPIDER)
    sp_ang = kin(t)["c"]
    spp = (0.0, 54 * math.cos(sp_ang), 54 * math.sin(sp_ang))
    if pj.depth(*spp) > 0:
        spp = tuple(-np.array(spp))
    brand.label(cv, t, "SPIDER GEARS", tuple(pj(*spp)), (360, 520), RED, T_SPIDER - 0.1, T_SIDE)
    brand.label(cv, t, "PIN", tuple(pj(0, 0, 0)), (90, 640), YEL, T_PIN - 0.1, T_SIDE + 0.2)
    brand.label(cv, t, "SIDE GEAR", tuple(pj(-30, -46, 0)), (60, 520), CYAN, T_SIDE - 0.1, T_STRAIGHT)
    brand.label(cv, t, "SIDE GEAR", tuple(pj(30, 46, 0)), (640, 1120), CYAN, T_SIDE - 0.1, T_STRAIGHT)
    brand.label(cv, t, "AXLE", tuple(pj(-120, -9, 0)), (60, 700), CYAN, T_AXLE - 0.1, T_STRAIGHT + 0.3)
    brand.label(cv, t, "INSIDE WHEEL", tuple(pj(-197, -R_TYRE, 0)), (60, 520), CYAN, T_SLOWS - 0.2, T_SPIDER_K)
    brand.label(cv, t, "OUTSIDE WHEEL", tuple(pj(197, -R_TYRE, 0)), (640, 600), RED, T_PUSH - 0.1, T_CARRIER_K)
    # ---- straight: one block
    brand.stamp(cv, t, "ONE SOLID BLOCK", T_BLOCK - 0.25, dur=T_RIDE - T_BLOCK + 0.2, center=(540, 1290),
                color=GREEN, bg=hx("#06281a"))
    rk = win(t, T_RIDE - 0.1, T_RE + 0.1, 0.2, 0.3) * kk
    if rk > 0:
        pill(cv, 540, 1290, "SPIDERS: NOT SPINNING ON THE PIN", font("inter_xb", 27), INK, border=GREEN, a=rk,
             align="center", tracking=2, dot=GREEN)
    # ---- rehook
    qk = win(t, T_RE - 0.05, T_KEY + 0.1, 0.25, 0.2) * kk
    if qk > 0:
        draw_text(cv, "?", 860, 700, font("inter_blk", 200), YEL, a=qk, align="center", glow=14)
    brand.stamp(cv, t, "IN A CORNER?", T_CORNER_R - 0.3, dur=T_KEY - T_CORNER_R + 0.4, center=(540, 1290),
                color=YEL, bg=hx("#2a2405"))
    # ---- speed bars (key)
    sk = win(t, T_SLOWS - 0.3, T_WEAK + 0.2, 0.3, 0.3) * kk
    if sk > 0:
        speed_bar(cv, 1150, "LEFT", 100 * kn["wL"] / W_C, CYAN, sk)
        speed_bar(cv, 1220, "CARRIER", 100.0, YEL, sk)
        speed_bar(cv, 1290, "RIGHT", 100 * kn["wR"] / W_C, RED, sk)
        draw_text(cv, "WHEEL SPEED · % OF CARRIER", 70, 1100, font("inter_sb", 20), MUTED, a=sk, tracking=3)
    spk = win(t, T_SPIN - 0.2, T_AVERAGE - 0.2, 0.2, 0.3) * kk
    if spk > 0:
        pill(cv, 540, 1360, "SPIDERS SPIN ON THE PIN", font("inter_xb", 27), INK, border=RED, a=spk,
             align="center", tracking=2, dot=RED)
    brand.stamp(cv, t, "CARRIER = AVERAGE", T_AVERAGE - 0.2, dur=T_WEAK - T_AVERAGE + 0.25, center=(540, 590),
                color=YEL, bg=hx("#2a2405"))
    # ---- weak: ice, twice, equal torque
    wk = win(t, T_ICE - 0.3, T_OUTRO + 0.5, 0.3, 0.3) * kk
    if wk > 0:
        speed_bar(cv, 1150, "LEFT", 100 * kn["wL"] / W_C, CYAN, wk)
        speed_bar(cv, 1220, "RIGHT", 100 * kn["wR"] / W_C, RED, wk)
        draw_text(cv, "WHEEL SPEED · % OF CARRIER", 70, 1100, font("inter_sb", 20), MUTED, a=wk, tracking=3)
    tq = win(t, T_SAME_W - 0.2, T_OUTRO + 0.5, 0.3, 0.3) * kk
    if tq > 0:
        tsz = 1.0 - 0.8 * ease(lin(t, T_ICE, T_SPINS + 0.3))
        y = 1310
        draw_text(cv, "TORQUE", 70, y + 10, font("inter_xb", 23), AMBER, a=tq, tracking=2)
        for i, c in enumerate((CYAN, RED)):
            x0 = 260 + i * 310
            cv.drawLine(x0, y + 2, x0 + 250, y + 2, paint(hx("#263043"), a=tq, stroke=16, cap=skia.Paint.kRound_Cap))
            cv.drawLine(x0, y + 2, x0 + 250 * tsz, y + 2, paint(c, a=tq, stroke=16, cap=skia.Paint.kRound_Cap))
        draw_text(cv, "L", 240, y + 12, font("inter_xb", 22), CYAN, a=tq, align="right")
        draw_text(cv, "R", 550, y + 12, font("inter_xb", 22), RED, a=tq, align="right")
        draw_text(cv, "EQUAL", 935, y + 14, font("inter_xb", 28), AMBER, a=tq, align="right", tracking=2)
    brand.stamp(cv, t, "SAME TORQUE", T_SAME_W - 0.1, dur=T_ICE - T_SAME_W + 0.1, center=(540, 560))
    brand.stamp(cv, t, "2× SPEED", T_TWICE - 0.1, dur=T_SITS - T_TWICE + 0.1, center=(640, 560), color=RED)
    brand.stamp(cv, t, "STUCK", T_SITS - 0.05, dur=T_TINY - T_SITS + 0.1, center=(320, 560), color=CYAN,
                bg=hx("#06202a"))
    brand.stamp(cv, t, "TINY TORQUE", T_TINY - 0.1, dur=T_OUTRO - T_TINY + 0.3, center=(540, 560), color=AMBER,
                bg=hx("#2a1d05"))
    ok_ = win(t, T_PEEL - 0.3, T_END, 0.3, 0.2) * kk
    if ok_ > 0:
        pill(cv, 540, 560, "ONE WHEEL PEEL → LIMITED SLIP", font("inter_xb", 28), INK, border=RED, a=ok_,
             align="center", tracking=2, dot=RED)
    brand.note(cv, "SIMPLIFIED · ANIMATION SLOWED", 0.9 * kk * (1 - win(t, T_ICE - 0.3, T_END, 0.2, 0.2)), dy=-40)


# ================================================================== header
def draw_header(cv, t):
    k = win(t, T_HOOK_OUT + 0.2, T_END, 0.3, 0.3)
    if k <= 0:
        return
    sec = [(0, "THE CORNER", RED), (T_PARTS, "THE PARTS", CYAN), (T_STRAIGHT, "STRAIGHT", GREEN),
           (T_RE, "THE CORNER", YEL), (T_KEY, "SPIDERS SPIN", RED), (T_WEAK, "THE CATCH", AMBER),
           (T_OUTRO, "THE DIFFERENTIAL", RED)]
    txt, c = sec[0][1], sec[0][2]
    for ts, s, cc in sec:
        if t >= ts - 0.1:
            txt, c = s, cc
    brand.status_pill(cv, k, txt, c)
    if t < T_PARTS - 0.2:
        brand.note(cv, "ILLUSTRATION", 0.9 * k, dy=-40)


# ================================================================== draw
def draw(cv, t):
    draw_hook(cv, t, scene_k(t, S_HOOK, 0.0, 0.4))
    draw_diff(cv, t, scene_k(t, S_DIFF, 0.4, 0.3))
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


def _roll(dur):
    """Tyres rolling on asphalt + a soft four-cylinder hum, fading as the car stops."""
    rng = np.random.default_rng(11)
    n = int(dur * SR)
    tt = np.arange(n) / SR
    v = np.clip(1 - tt / max(0.1, T_MOVE_END), 0.05, 1)
    road = _lp(rng.standard_normal(n), 900) - _lp(rng.standard_normal(n), 120) * 0.5
    rpm = 900 + 900 * v
    ph = np.cumsum(rpm * 2 / 60.0) / SR
    hum = np.sin(np.pi * np.clip((ph % 1.0) / 0.6, 0, 1)) ** 2
    hum = _lp(hum, 400) - _lp(hum, 40)
    x = road * (0.4 + 0.6 * v) + hum * 1.4
    env = np.minimum(1, tt / 0.05) * np.minimum(1, (dur - tt) / 0.6)
    return _norm(np.tanh(x * 1.2) * env, 0.8)


def _whine(dur, seed=2):
    """Gear whine: ring-gear tooth-mesh tone (illustrative pitch) with sidebands and a little noise."""
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    tt = np.arange(n) / SR
    f = 620 + 25 * np.sin(TAU * 0.3 * tt)
    ph = TAU * np.cumsum(f) / SR
    x = np.sin(ph) + 0.35 * np.sin(2 * ph + 0.4) + 0.15 * np.sin(ph * 1.5)
    x *= 1 + 0.25 * np.sin(TAU * 7.5 * tt)
    x += 0.25 * _hp(_lp(rng.standard_normal(n), 3000), 300)
    env = np.minimum(1, tt / 0.6) * np.minimum(1, (dur - tt) / 0.8)
    return _norm(x * env, 0.6)


def _spin(dur):
    """Wheel spinning on ice: rising whirr + hiss of rubber on ice."""
    rng = np.random.default_rng(5)
    n = int(dur * SR)
    tt = np.arange(n) / SR
    f = 90 + 260 * np.clip(tt / 1.2, 0, 1)
    ph = TAU * np.cumsum(f) / SR
    x = 0.6 * np.sin(ph) + 0.3 * np.sin(2 * ph)
    hiss = _hp(_lp(rng.standard_normal(n), 6000), 1500) * (0.3 + 0.7 * np.clip(tt / 1.2, 0, 1))
    env = np.minimum(1, tt / 0.15) * np.minimum(1, (dur - tt) / 0.5)
    return _norm((x + 0.6 * hiss) * env, 0.75)


def _make_sfx():
    import soundfile as sf
    os.makedirs(SFX_DIR, exist_ok=True)
    clips = {
        "car_roll": _roll(T_MOVE_END + 1.2),
        "gear_whine": _whine(T_OUTRO - T_PARTS + 1.0),
        "ice_spin": _spin(T_OUTRO - T_ICE + 0.6),
    }
    for name, x in clips.items():
        sf.write(os.path.join(SFX_DIR, f"{name}.wav"), x, SR)


BEAT_ANCHOR = T_SPIN
MUSIC_START = T_WHAT


def sound():
    _make_sfx()
    sfx = [(0.0, "car_roll", 0.45), (T_FIGHT - 0.25, "impact", 0.4), (T_HOOK_OUT - 0.1, "whoosh_big", 0.35),
           (T_TWO - 0.1, "impact", 0.35), (T_HOWEVER - 0.1, "whoosh_up", 0.25),
           (T_PARTS - 0.3, "whoosh_down", 0.35), (T_PARTS + 0.2, "gear_whine", 0.1),
           (T_DRIVE, "tick", 0.3), (T_PINION - 0.05, "tick", 0.3), (T_RING - 0.05, "clunk", 0.3),
           (T_CARRIER - 0.05, "tick", 0.3), (T_SPIDER - 0.05, "tick", 0.3), (T_PIN, "tick", 0.3),
           (T_SIDE - 0.05, "tick", 0.3), (T_AXLE - 0.05, "clunk", 0.3), (T_BLOCK - 0.25, "impact", 0.3),
           (T_CORNER_R - 0.3, "impact", 0.3), (T_SLOWS - 0.1, "ratchet", 0.2), (T_SPIN - 0.1, "whoosh_up", 0.3),
           (T_AVERAGE - 0.2, "impact", 0.35), (T_SAME_W - 0.1, "clunk", 0.35), (T_ICE - 0.1, "ice_spin", 0.35),
           (T_TWICE - 0.1, "impact", 0.3), (T_TINY - 0.1, "tick", 0.3)]
    return {"build": (T_RE, T_SPIN), "drop": (T_SPIN, T_OUTRO - 0.05), "sfx": sfx, "music_gain": 0.55}
