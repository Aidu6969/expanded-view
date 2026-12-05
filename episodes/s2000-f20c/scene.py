"""F20C visuals + sound plan. Every cue is tied to a narration word via F(line, word).

Scenes
  HOOK    (hook)            night mountain pass, a low open roadster with headlights; a tach sweeps to 9,000 (red line at
                            9,000), a VTEC pill lights near 6,000; BLOWING UP? flash; SO WHAT DOES? stamp.
  CYL     (what..square)    big single-cylinder x-ray: slider-crank model (84 mm stroke, 153 mm rod, to scale), a
                            velocity arrow on the piston that shrinks to zero and flips at each dead centre (STOP rings),
                            300 / SECOND counter; force-vs-rpm parabola with 7,000 and 9,000 dots (x1.65).
  VALVE   (valve)           cam + roller finger rocker + valve + spring + piston below, simulated: the valve follows the
                            cam until the cam speeds up, then the spring can't pull it back in time (valve float), the
                            roller leaves the lobe (red gap) and the late-closing valve meets the rising piston.
  BENCH   (rehook)          test-bench card: broken piston + bent valve, rpm counter; HOW? stamp.
  KEY     (key)             cylinder again with BORE 87 / STROKE 84 dimension arrows, forged parts glow, roller rocker
                            inset, check-chips.
  SPEED   (result)          mean piston speed bars: typical road car ~16 m/s vs F20C 25.2 m/s; HONDA: BEYOND F1.
  PROOF   (proof)           stroke stretches 84 -> 90.7 mm, a tach's redline arc slides from 9,000 to 8,000.
  OUTRO   (outro)           roadster again, tach to 9,000, then the end card.
Audio: engine notes synthesized from a 4-cylinder firing model (no recordings).
"""
import math
import os

import numpy as np
import skia

from ev import brand, current, look
from ev.current import tl
from ev.gfx import *
from ev.parts import rev, arrow_head

F, L = tl.find, tl.line
T_TOTAL = tl.total
T_END, T_TOPIC = current.t_end, current.t_topic

# ================================================================== cue times
T_S2000 = F("hook", "S2000")
T_NINE0 = F("hook", "nine")
T_VTEC0 = F("hook", "VTEC.")
T_VTEC1 = F("hook", "VTEC", nth=1)
T_BLOW = F("hook", "blowing")
T_WHATD = F("hook", "what")
T_WHAT = L("what")["start"]
T_FIGHT = F("what", "fighting")
T_PIST = L("piston")["start"]
T_STOPS = F("piston", "stops")
T_REVERSES = F("piston", "reverses")
T_TWICE = F("piston", "twice")
T_NINE1 = F("piston", "nine")
T_300 = F("piston", "three")
T_SQ = L("square")["start"]
T_FORCE = F("square", "force")
T_SQUARE = F("square", "square")
T_SEVEN = F("square", "Seven")
T_NINE2 = F("square", "nine")
T_THIRDS = F("square", "Two")
T_VAL = L("valve")["start"]
T_SPRING = F("valve", "spring")
T_SNAP = F("valve", "snap")
T_FAST = F("valve", "fast,")
T_FLOATS = F("valve", "floats")
T_RE = L("rehook")["start"]
T_TEST = F("rehook", "test")
T_PISTONS_R = F("rehook", "pistons")
T_VALVEG = F("rehook", "valve")
T_HOW = F("rehook", "how")
T_KEY = L("key")["start"]
T_SHORT = F("key", "short")
T_LIGHT = F("key", "light.")
T_STROKE = F("key", "stroke")
T_BORE = F("key", "bore,")
T_PISTONS_K = F("key", "pistons")
T_RODS = F("key", "rods")
T_FORGED = F("key", "forged,")
T_ROCKERS = F("key", "rockers")
T_ROLLERS = F("key", "rollers.")
T_RES = L("result")["start"]
T_TWENTY = F("result", "twenty")
T_HONDA = F("result", "Honda")
T_F1 = F("result", "Formula")
T_PROOF = L("proof")["start"]
T_TWOPT = F("proof", "two")
T_LONGER = F("proof", "longer")
T_REDLINE = F("proof", "redline")
T_EIGHT = F("proof", "eight")
T_OUTRO = L("outro")["start"]
T_BREATHE = F("outro", "breathe")
T_SHORT_O = F("outro", "Short")
T_LIVE = F("outro", "live")

# ================================================================== crank model (single cylinder, slider-crank)
# 1 px = 1 mm before projection scale: real F20C stroke 84 mm (crank radius 42), rod 153 mm, bore 87 mm.
R84, R907, L_ROD, BORE_R = 42.0, 45.35, 153.0, 43.5


def crank_r(t):
    """Crank radius: 84 mm stroke, stretched to 90.7 mm in the proof beat."""
    return R84 + (R907 - R84) * ease(lin(t, T_LONGER - 0.1, T_LONGER + 0.9))


def _build_crank():
    """Crank angle (deg) over time: slowed, a little faster in the square beat, slow for the key beat."""
    g = np.arange(-1.0, T_TOTAL + 3.0, 1 / 240)
    w = np.full_like(g, 150.0)                       # deg/s, slowed
    w += 120.0 * np.clip((g - T_SQ) / 0.8, 0, 1) * np.clip((T_VAL - g) / 0.5, 0, 1)
    a = np.cumsum(w) / 240
    return g, a


_TS, _ANG = _build_crank()


def crank_deg(t):
    return float(np.interp(t, _TS, _ANG))


def piston_y(theta, r=R84):
    th = math.radians(theta)
    return -(r * math.cos(th) + math.sqrt(L_ROD ** 2 - (r * math.sin(th)) ** 2))


def piston_v(t, r=R84):
    dt = 1 / 120
    return (piston_y(crank_deg(t + dt), r) - piston_y(crank_deg(t - dt), r)) / (2 * dt)


def _dead_centres():
    out = []
    k0, k1 = int(_ANG[0] // 180), int(_ANG[-1] // 180) + 1
    for k in range(k0, k1 + 1):
        d = 180.0 * k
        if _ANG[0] <= d <= _ANG[-1]:
            out.append((float(np.interp(d, _ANG, _TS)), k % 2 == 0))   # (time, at top)
    return out


DEAD = _dead_centres()


def dead_age(t):
    best, top = 99.0, True
    for td, tp in DEAD:
        if td <= t:
            best, top = t - td, tp
    return best, top


# ================================================================== cylinder drawing
STEEL_C = hx("#9aa8bd")
FORGE_C = hx("#c9d4e3")


def draw_cylinder(cv, t, pj, a, forged=0.0, arrow=True, stops=True, dims=0.0, r=None):
    if a <= 0:
        return
    r = R84 if r is None else r
    cv.saveLayerAlpha(None, int(255 * clamp(a)))
    th = crank_deg(t)
    b = math.radians(th)
    yp = piston_y(th, r)
    DECK = -(L_ROD + R907) - 62.0
    # block x-ray (back edges)
    for z in (-60.0, 60.0):
        pts = [pj(-90, DECK - 40, z), pj(90, DECK - 40, z), pj(90, 70, z), pj(-90, 70, z)]
        cv.drawPath(poly_path(pts), paint(CYAN, a=0.25 if z > 0 else 0.5, stroke=2.2))
    for x in (-90, 90):
        for y in (DECK - 40, 70):
            p0, p1 = pj(x, y, -60), pj(x, y, 60)
            cv.drawLine(p0[0], p0[1], p1[0], p1[1], paint(CYAN, a=0.3, stroke=2))
    cv.drawPath(poly_path([pj(-90, DECK - 40, z) for z in (-60, 60)] + [pj(90, DECK - 40, z) for z in (60, -60)]),
                paint(hx("#38d3ff"), a=0.05))
    # bore (glass)
    cv.drawPath(poly_path(hcircle(pj, 0, DECK, 0, BORE_R + 3)), paint(hx("#5d7499"), a=0.55, stroke=1.6))
    cv.drawPath(poly_path(hcircle(pj, 0, -L_ROD + R907 + 10, 0, BORE_R + 3)), paint(hx("#5d7499"), a=0.3, stroke=1.2))
    # crank: main journal, web, counterweight, pin
    py, px = -r * math.cos(b), r * math.sin(b)
    rev(cv, pj, "z", (0.0, 0.0), [-48, 48], [17, 17], STEEL_C, edge=hx("#5b6b84"), edge_w=1.0)
    for zz in (-22.0, 22.0):
        p0, p1 = pj(0, 0, zz), pj(px, py, zz)
        cv.drawLine(p0[0], p0[1], p1[0], p1[1], paint(hx("#7d8ba1"), stroke=30 * pj.s, cap=skia.Paint.kRound_Cap))
        q = pj(-0.85 * px, -0.85 * py, zz)
        cv.drawCircle(q[0], q[1], 24 * pj.s, paint(hx("#6c7a90")))
    rev(cv, pj, "z", (px, py), [-16, 16], [13, 13], mix(STEEL_C, FORGE_C, forged), edge=mix(hx("#5b6b84"), GREEN, forged),
        edge_w=1.4)
    # rod
    pp, pc = pj(0, yp, 0), pj(px, py, 0)
    rc = mix(hx("#8592a8"), hx("#b9e8cf"), 0.5 * forged)
    if forged > 0:
        cv.drawLine(pc[0], pc[1], pp[0], pp[1], paint(GREEN, a=0.45 * forged, stroke=24 * pj.s, blur=8))
    cv.drawLine(pc[0], pc[1], pp[0], pp[1], paint(rc, stroke=14 * pj.s, cap=skia.Paint.kRound_Cap))
    cv.drawLine(pc[0], pc[1], pp[0], pp[1], paint(hx("#dfe7f2"), a=0.55, stroke=2.5))
    # piston
    if forged > 0:
        c = pj(0, yp - 20, 0)
        cv.drawCircle(c[0], c[1], 70 * pj.s, paint(GREEN, a=0.3 * forged, blur=18))
    vcyl(cv, pj, 0, 0.0, BORE_R, yp - 42, yp + 8, mix(hx("#b9c3d2"), hx("#d6f5e4"), 0.6 * forged))
    for k in range(3):
        cv.drawPath(poly_path(hcircle(pj, 0, yp - 36 + 8 * k, 0, BORE_R + 0.5), close=False),
                    paint(hx("#55627a"), a=0.6, stroke=1.4))
    # bore walls (front)
    for s in (-1, 1):
        p0, p1 = pj(s * (BORE_R + 3), DECK, 0), pj(s * (BORE_R + 3), -L_ROD + R907 + 10, 0)
        cv.drawLine(p0[0], p0[1], p1[0], p1[1], paint(hx("#5d7499"), a=0.5, stroke=1.6))
    # head
    hp = [pj(-90, DECK - 40, -60), pj(90, DECK - 40, -60), pj(90, DECK, -60), pj(-90, DECK, -60)]
    cv.drawPath(poly_path(hp), paint(CYAN, a=0.7, stroke=2.2))
    # velocity arrow beside the piston
    if arrow:
        v = piston_v(t, r)
        top = pj(BORE_R + 70, yp - 20, 0)
        ln = clamp(abs(v) / 900.0, 0, 1) * 150
        age, at_top = dead_age(t)
        cc = mix(RED, CYAN, clamp(ln / 60))
        if ln > 6:
            d = 1 if v > 0 else -1
            pts = np.array([[top[0], top[1] - d * ln / 2 + d * k * ln / 10] for k in range(11)])
            cv.drawLine(pts[0][0], pts[0][1], pts[-1][0], pts[-1][1], paint(cc, stroke=9, cap=skia.Paint.kRound_Cap))
            arrow_head(cv, pts[-3:], cc, size=22)
        else:
            cv.drawCircle(top[0], top[1], 9, paint(RED))
        if stops and age < 0.6:
            k = age / 0.6
            c = pj(0, yp - 20, 0)
            cv.drawCircle(c[0], c[1], (60 + 70 * k) * pj.s, paint(RED, a=0.85 * (1 - k), stroke=5))
            pill(cv, top[0] + 30, top[1], "STOP" if age < 0.3 else "REVERSE", font("inter_xb", 24), INK, border=RED,
                 a=1 - k, tracking=2)
    # dimensions
    if dims > 0:
        kb = dims * win(t, T_BORE - 0.15, 99, 0.25, 0.3)
        ks = dims * win(t, T_STROKE - 0.1, 99, 0.25, 0.3)
        if kb > 0:
            y = DECK + 18
            p0, p1 = pj(0, y, -BORE_R), pj(0, y, BORE_R)
            cv.drawLine(p0[0], p0[1], p1[0], p1[1], paint(CYAN, a=kb, stroke=4))
            arrow_head(cv, [p1 * 0.6 + p0 * 0.4, p0], CYAN, size=16, a=kb)
            arrow_head(cv, [p0 * 0.6 + p1 * 0.4, p1], CYAN, size=16, a=kb)
            m = (p0 + p1) / 2
            pill(cv, m[0], m[1] - 70, "BORE 87 MM", font("inter_xb", 28), INK, border=CYAN, a=kb, align="center",
                 tracking=1.5)
        if ks > 0:
            ytdc, ybdc = piston_y(0, r) - 42, piston_y(180, r) - 42
            x = -BORE_R - 34
            p0, p1 = pj(x, ytdc, 0), pj(x, ybdc, 0)
            cv.drawLine(p0[0], p0[1], p1[0], p1[1], paint(RED, a=ks, stroke=5))
            arrow_head(cv, [p1 * 0.6 + p0 * 0.4, p0], RED, size=16, a=ks)
            arrow_head(cv, [p0 * 0.6 + p1 * 0.4, p1], RED, size=16, a=ks)
            for p in (p0, p1):
                cv.drawLine(p[0] - 16, p[1], p[0] + 40, p[1], paint(RED, a=ks * 0.6, stroke=2))
            m = (p0 + p1) / 2
            mm = 2 * r
            txt = "STROKE 84 MM" if mm < 84.5 else ("STROKE 90.7 MM" if mm > 90.2 else f"STROKE {mm:.1f} MM")
            q = pj(BORE_R + 60, (ytdc + ybdc) / 2, 0)
            leader(cv, m[0], m[1], q[0], q[1], RED, a=ks)
            pill(cv, q[0] + 6, q[1], txt, font("inter_xb", 28), INK, border=RED, a=ks, tracking=1.5)
    cv.restore()


# ================================================================== force vs rpm graph
G_RECT = (190, 1030, 700, 250)


def draw_force_graph(cv, t, a):
    if a <= 0:
        return
    cv.saveLayerAlpha(None, int(255 * a))
    gx, gy, gw, gh = G_RECT
    brand.graph_box(cv, G_RECT, "FORCE TO STOP THE PISTON  vs  RPM")
    xs = np.linspace(0, 10000, 120)
    f = (xs / 9000.0) ** 2
    pts = np.stack([gx + gw * xs / 10000, gy + gh - gh * f], 1)
    brand.curve(cv, pts, AMBER, prog=ease(lin(t, T_SQUARE - 0.3, T_SQUARE + 1.0)))
    for v, lab in ((0, "0"), (5000, "5,000"), (10000, "10,000")):
        draw_text(cv, lab, gx + gw * v / 10000, gy + gh + 34, font("inter_sb", 20), MUTED, align="center")
    k7 = win(t, T_SEVEN - 0.1, 99, 0.2, 0.3)
    k9 = win(t, T_NINE2 - 0.1, 99, 0.2, 0.3)
    p7 = (gx + gw * 0.7, gy + gh - gh * (7 / 9) ** 2)
    p9 = (gx + gw * 0.9, gy + gh - gh)
    if k7 > 0:
        cv.drawLine(p7[0], p7[1], p7[0], gy + gh, paint(CYAN, a=0.5 * k7, stroke=2))
        brand.dot(cv, *p7, CYAN)
        pill(cv, p7[0] - 20, p7[1] - 10, "7,000", font("inter_xb", 24), INK, border=CYAN, a=k7, align="right")
    if k9 > 0:
        cv.drawLine(p9[0], p9[1], p9[0], gy + gh, paint(RED, a=0.5 * k9, stroke=2))
        brand.dot(cv, *p9, RED)
        pill(cv, p9[0] - 20, p9[1] + 4, "9,000", font("inter_xb", 24), INK, border=RED, a=k9, align="right")
    cv.restore()


# ================================================================== valvetrain model (cam, roller finger, valve)
VPJ = Proj(0, 0, 1.0, dx=0.36, dy=-0.26)       # oblique: profile true shape, depth up-right
CAM_C = np.array([0.0, 0.0])
R0C = 62.0                                       # base circle
A_LOBE = 30.0                                    # lobe lift at the roller
HALF_W = math.radians(62.0)                      # lobe half-width (cam degrees)
ROLL_R = 22.0
PIV = np.array([-170.0, R0C + ROLL_R + 6])       # rocker pivot (hydraulic post)
ROLL = np.array([0.0, R0C + ROLL_R])             # roller centre at rest
TIPX = 150.0                                     # valve stem x
RATIO = (TIPX - PIV[0]) / (ROLL[0] - PIV[0])     # valve lift / roller lift
SEAT_Y = 330.0                                   # valve face at rest
PIST_TDC = SEAT_Y + 30.0                         # piston crown at TDC (30 px clearance to the closed valve)
W_SLOW, W_FAST = 2 * math.pi * 0.42, 2 * math.pi * 1.15   # cam rad/s (slowed)
CRANK_AT_PEAK = -110.0                           # crank deg (TDC = 0) at max lift: exhaust valve closes just after TDC


def lobe_lift(psi):
    p = (psi + math.pi) % (2 * math.pi) - math.pi
    if abs(p) >= HALF_W:
        return 0.0
    return A_LOBE * 0.5 * (1 + math.cos(math.pi * p / HALF_W))


def lobe_prof(n=220):
    ph = np.linspace(-math.pi, math.pi, n, endpoint=False)
    r = np.array([R0C + lobe_lift(p) for p in ph])
    return np.stack([r * np.cos(ph), r * np.sin(ph)], 1)


LOBE = lobe_prof()


def _cam_speed(t):
    return W_SLOW + (W_FAST - W_SLOW) * ease(lin(t, T_FAST - 0.35, T_FAST + 0.25))


def _simulate():
    dt = 1 / 480
    g = np.arange(T_VAL - 3.0, T_KEY + 6.0, dt)
    w = np.array([_cam_speed(x) for x in g])
    psi = np.cumsum(w) * dt
    psi -= psi[np.searchsorted(g, T_SPRING)] - math.pi * 0.0   # nose down near "spring"
    cam = np.array([RATIO * lobe_lift(p) for p in psi])
    # spring: constant pull + rate, tuned so the slow cam is followed and the fast one isn't
    lift_dd = np.gradient(np.gradient(cam, dt), dt)
    slow = (g > T_VAL - 2.5) & (g < T_FAST - 0.6)
    a_req_slow = max(1.0, float(-lift_dd[slow].min()))
    a_spring = 1.9 * a_req_slow
    crank = 2 * np.degrees(psi) + CRANK_AT_PEAK
    v = np.zeros_like(g)
    piston_gap = np.zeros_like(g)
    hit = np.zeros_like(g)
    x, vel = cam[0], 0.0
    for i in range(len(g)):
        c = cam[i]
        # piston crown relative to the seated valve face: clearance (px)
        th = math.radians(crank[i])
        rel = (R84 * math.cos(th) + math.sqrt(L_ROD ** 2 - (R84 * math.sin(th)) ** 2)) - (R84 + L_ROD)
        gap = 30.0 - rel * 1.0      # 30 at TDC, grows as the piston goes down
        piston_gap[i] = gap
        acc = -(a_spring + 0.0 * x)
        xn = x + vel * dt + 0.5 * acc * dt * dt
        vn = vel + acc * dt
        if xn <= c:
            vn = (c - x) / dt if i else 0.0
            xn = c
        if xn < 0:
            xn, vn = 0.0, 0.0
        if xn > gap - 2:
            xn, vn = gap - 2, min(vn, 0.0)
            hit[i] = 1.0
        x, vel = xn, vn
        v[i] = x
    return g, psi, cam, v, piston_gap, hit, crank


_VG, _PSI, _CAM, _VLIFT, _PGAP, _HIT, _VCRANK = _simulate()


def vstate(t):
    i = int(np.clip(np.searchsorted(_VG, t), 0, len(_VG) - 1))
    return dict(psi=_PSI[i], cam=_CAM[i], lift=_VLIFT[i], gap=_PGAP[i], hit=float(_HIT[max(0, i - 40):i + 1].max()),
                crank=_VCRANK[i])


def float_age(t):
    """Seconds since the valve last left the cam (large if it hasn't)."""
    i = int(np.clip(np.searchsorted(_VG, t), 0, len(_VG) - 1))
    sep = (_VLIFT[:i + 1] - _CAM[:i + 1]) > 1.5
    idx = np.nonzero(sep)[0]
    return 99.0 if len(idx) == 0 else (i - idx[-1]) / 480.0


def rocker_prof(ang):
    """Finger follower: pad at the pivot, body over the roller, nose on the valve tip."""
    pts = np.array([[-182, 78], [-150, 70], [-30, 78], [30, 78], [140, 92], [170, 100], [172, 120], [140, 124],
                    [30, 116], [-30, 116], [-150, 108], [-182, 100]], float)
    c, s = math.cos(ang), math.sin(ang)
    d = pts - PIV
    return np.stack([PIV[0] + d[:, 0] * c - d[:, 1] * s, PIV[1] + d[:, 0] * s + d[:, 1] * c], 1)


def draw_valvetrain(cv, t, ox, oy, s, a, hl_roller=0.0, show_piston=True):
    if a <= 0:
        return
    st = vstate(t)
    pj = Proj(ox, oy, s, dx=0.36, dy=-0.26)
    cv.saveLayerAlpha(None, int(255 * clamp(a)))
    lift = st["lift"]
    roll_lift = lift / RATIO
    ang = math.atan2(roll_lift, ROLL[0] - PIV[0])
    # head casting outline + port
    port = [(60, 250), (110, 250), (110, SEAT_Y - 10), (60, SEAT_Y + 4), (230, SEAT_Y + 4), (190, SEAT_Y - 10),
            (190, 250), (240, 250)]
    hd = [pj(x, y, 0) for x, y in [(-230, 170), (260, 170), (260, SEAT_Y + 6), (-230, SEAT_Y + 6)]]
    cv.drawPath(poly_path(hd), paint(hx("#38d3ff"), a=0.05))
    cv.drawPath(poly_path(hd), paint(CYAN, a=0.35, stroke=2))
    # cylinder + piston below
    if show_piston:
        ytop = SEAT_Y + st["gap"]
        cyl = [pj(x, y, 0) for x, y in [(30, SEAT_Y + 6), (30, SEAT_Y + 220), (270, SEAT_Y + 220), (270, SEAT_Y + 6)]]
        cv.drawPath(poly_path(cyl, close=False), paint(CYAN, a=0.45, stroke=2))
        hit = st["hit"]
        pc = mix(hx("#b9c3d2"), RED, hit)
        extrude(cv, pj, [(40, ytop), (260, ytop), (260, ytop + 90), (40, ytop + 90)], 0, 40, pc)
        if hit > 0:
            p = pj(TIPX, ytop, 20)
            cv.drawCircle(p[0], p[1], 50 * s, paint(RED, a=0.7 * hit, blur=14))
    # valve: stem + head (moves down by lift)
    vy = lift
    stem = [(TIPX - 6, 128 + vy), (TIPX + 6, 128 + vy), (TIPX + 6, SEAT_Y - 14 + vy), (TIPX - 6, SEAT_Y - 14 + vy)]
    head = [(TIPX - 8, SEAT_Y - 16 + vy), (TIPX + 8, SEAT_Y - 16 + vy), (TIPX + 46, SEAT_Y - 2 + vy),
            (TIPX + 46, SEAT_Y + 4 + vy), (TIPX - 46, SEAT_Y + 4 + vy), (TIPX - 46, SEAT_Y - 2 + vy)]
    extrude(cv, pj, head, -14, 14, hx("#c3cede"))
    extrude(cv, pj, stem, -6, 6, hx("#c3cede"))
    # spring (retainer moves with the valve)
    spring_top = 150 + vy
    draw_spring(cv, pj, TIPX, 0.0, 30, spring_top, 250, 6.5, hx("#7fb6ff"), width=5.0)
    extrude(cv, pj, [(TIPX - 38, spring_top - 10), (TIPX + 38, spring_top - 10), (TIPX + 38, spring_top),
                     (TIPX - 38, spring_top)], -38, 38, hx("#9aa8bd"))
    # rocker (finger) with roller
    rp = rocker_prof(ang)
    extrude(cv, pj, rp, -16, 16, hx("#8f9aab"))
    rc = PIV + np.array([[math.cos(ang), -math.sin(ang)], [math.sin(ang), math.cos(ang)]]) @ (ROLL - PIV)
    rcol = mix(hx("#c9d4e3"), GREEN, hl_roller)
    extrude(cv, pj, circle_prof(rc[0], rc[1], ROLL_R, 36), -18, 18, rcol, rim=GREEN if hl_roller > 0.05 else None,
            rim_w=2.5, rim_glow=hl_roller)
    # pivot post
    extrude(cv, pj, circle_prof(PIV[0], PIV[1], 14, 24), -20, 20, hx("#6f7d93"))
    extrude(cv, pj, [(PIV[0] - 14, PIV[1]), (PIV[0] + 14, PIV[1]), (PIV[0] + 14, 250), (PIV[0] - 14, 250)], -14, 14,
            hx("#6f7d93"))
    # cam lobe (rotates; nose meets the roller at the bottom)
    rot = math.pi / 2 - st["psi"]
    c, sn = math.cos(rot), math.sin(rot)
    lob = np.stack([LOBE[:, 0] * c - LOBE[:, 1] * sn, LOBE[:, 0] * sn + LOBE[:, 1] * c], 1)
    extrude(cv, pj, lob, -22, 22, hx("#aab6c8"))
    p = pj(0, 0, -22)
    cv.drawCircle(p[0], p[1], 14 * s, paint(hx("#5b6b84")))
    # separation gap between roller and lobe (float)
    sep = lift - st["cam"]
    if sep > 1.5:
        g0 = pj(rc[0], rc[1] - ROLL_R, -20)
        g1 = pj(rc[0], R0C + st["cam"] / RATIO, -20)
        cv.drawLine(g0[0], g0[1], g1[0], g1[1], paint(RED, stroke=6, cap=skia.Paint.kRound_Cap))
        cv.drawCircle(g0[0], g0[1], 26 * s, paint(RED, a=0.5, blur=8))
    cv.restore()
    return pj


def draw_valve_scene(cv, t, a):
    if a <= 0:
        return
    pj = draw_valvetrain(cv, t, 360, 600, 1.45, a)
    k = a
    brand.label(cv, t, "CAM", tuple(pj(-40, -60, -22)), (90, 520), INK, T_VAL - 0.05, T_SNAP)
    brand.label(cv, t, "VALVE SPRING", tuple(pj(TIPX + 30, 200, 0)), (650, 760), CYAN, T_SPRING - 0.15, T_FAST)
    brand.label(cv, t, "VALVE", tuple(pj(TIPX - 40, SEAT_Y + vstate(t)["lift"], 0)), (90, 1180), INK, T_VAL + 0.2,
                T_SNAP + 0.5)
    brand.label(cv, t, "PISTON", tuple(pj(40, SEAT_Y + vstate(t)["gap"] + 40, 0)), (90, 1290), INK, T_VAL + 0.4,
                T_SNAP + 0.5)
    fa = float_age(t)
    if t > T_FAST - 0.2:
        kf = win(t, T_FAST - 0.2, T_RE + 0.2, 0.2, 0.3)
        pill(cv, 650, 560, "CAM SPEEDING UP", font("inter_xb", 26), INK, border=AMBER, a=k * kf, dot=AMBER, tracking=1.5)
    if fa < 0.5 and t > T_FAST:
        pill(cv, 650, 650, "VALVE OFF THE CAM", font("inter_xb", 26), INK, border=RED, a=k * (1 - fa / 0.5), dot=RED,
             tracking=1.5)


# ================================================================== test bench card (rehook)
def _icon_piston(cv, x, y, s, c, a, crack):
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - 70 * s, y - 60 * s, 140 * s, 100 * s), 14 * s, 14 * s)
    cv.drawRRect(rr, paint(shade(STEEL, 1.0), a=a))
    for k in range(3):
        cv.drawLine(x - 70 * s, y - 44 * s + 12 * k * s, x + 70 * s, y - 44 * s + 12 * k * s,
                    paint(hx("#55627a"), a=a, stroke=2))
    cv.drawCircle(x, y + 6 * s, 16 * s, paint(hx("#55627a"), a=a))
    cv.drawLine(x - 18 * s, y + 40 * s, x - 30 * s, y + 120 * s, paint(STEEL, a=a, stroke=18 * s))
    if crack > 0:
        pts = [(x - 10 * s, y - 60 * s), (x + 8 * s, y - 30 * s), (x - 6 * s, y - 8 * s), (x + 14 * s, y + 20 * s),
               (x + 4 * s, y + 40 * s)]
        n = max(2, int(len(pts) * crack + 0.999))
        cv.drawPath(poly_path(pts[:n], close=False), paint(RED, a=a, stroke=5, cap=skia.Paint.kRound_Cap))
        cv.drawPath(poly_path(pts[:n], close=False), paint(RED, a=0.6 * a, stroke=12, blur=6))


def _icon_valve(cv, x, y, s, c, a, bend):
    ang = math.radians(18 * bend)
    top = (x + 140 * s * math.sin(ang), y - 140 * s * math.cos(ang))
    cv.drawLine(x, y, top[0], top[1], paint(shade(STEEL, 1.1), a=a, stroke=12 * s, cap=skia.Paint.kRound_Cap))
    hp = [(x - 60 * s, y + 18 * s), (x + 60 * s, y + 18 * s), (x + 14 * s, y - 4 * s), (x - 14 * s, y - 4 * s)]
    cv.drawPath(poly_path(hp), paint(shade(STEEL, 1.1), a=a))
    if bend > 0:
        cv.drawCircle(x, y - 10 * s, 50 * s, paint(RED, a=0.4 * a * bend, blur=12))


def draw_bench(cv, t, a):
    if a <= 0:
        return
    cv.saveLayerAlpha(None, int(255 * a))
    brand.panel(cv, 90, 560, 900, 560, "HONDA TEST BENCH", MUTED)
    rpm = 9000 * ease(lin(t, T_RE - 0.2, T_TEST + 0.6))
    draw_text(cv, f"{int(round(rpm / 100) * 100):,} RPM", 540, 720, font("inter_blk", 64), INK, align="center")
    kp = win(t, T_PISTONS_R - 0.1, 99, 0.2, 0.3)
    kv = win(t, T_VALVEG - 0.1, 99, 0.2, 0.3)
    _icon_piston(cv, 330, 880, 1.2, STEEL, kp, ease(lin(t, T_PISTONS_R, T_PISTONS_R + 0.4)))
    _icon_valve(cv, 750, 960, 1.2, STEEL, kv, ease(lin(t, T_VALVEG, T_VALVEG + 0.4)))
    if kp > 0:
        pill(cv, 330, 1060, "PISTONS", font("inter_xb", 28), INK, border=RED, a=kp, align="center", dot=RED, tracking=2)
    if kv > 0:
        pill(cv, 750, 1060, "VALVE GEAR", font("inter_xb", 28), INK, border=RED, a=kv, align="center", dot=RED,
             tracking=2)
    cv.restore()


# ================================================================== key beat chips + speed bars
def draw_key_chips(cv, t, a):
    if a <= 0:
        return
    items = [("FORGED PISTONS", eout(lin(t, T_PISTONS_K, T_PISTONS_K + 0.3))),
             ("FORGED RODS", eout(lin(t, T_FORGED - 0.2, T_FORGED + 0.1))),
             ("ROLLER ROCKERS", eout(lin(t, T_ROLLERS - 0.1, T_ROLLERS + 0.2)))]
    brand.chips(cv, a, 1300, items, center=True)


def draw_speed(cv, t, a):
    if a <= 0:
        return
    cv.saveLayerAlpha(None, int(255 * a))
    x0, x1 = 110, 930
    draw_text(cv, "AVERAGE PISTON SPEED", 110, 960, font("inter_xb", 24), MUTED, tracking=3)
    rows = [("TYPICAL ROAD CAR", 16.0, "~16 M/S", CYAN, T_RES - 0.1), ("F20C AT 9,000 RPM", 25.2, "25.2 M/S", RED,
                                                                         T_TWENTY - 0.1)]
    for i, (name, v, lab, c, t0) in enumerate(rows):
        y = 1040 + 130 * i
        k = win(t, t0, 99, 0.2, 0.3)
        if k <= 0:
            continue
        draw_text(cv, name, x0, y - 18, font("inter_xb", 26), INK, a=k, tracking=1.5)
        prog = ease(lin(t, t0, t0 + 0.9))
        w = (x1 - x0 - 170) * v / 26.0 * prog
        rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x0, y, w, 40), 12, 12)
        cv.drawRRect(rr, paint(c, a=0.45 * k, blur=8))
        cv.drawRRect(rr, paint(c, a=0.9 * k))
        draw_text(cv, lab, x0 + w + 16, y + 32, font("inter_blk", 32), c, a=k * clamp(prog * 3))
    kf = win(t, T_F1 - 0.15, 99, 0.25, 0.3)
    if kf > 0:
        pill(cv, 540, 1330, "HONDA: BEYOND F1 ENGINES OF THE TIME", font("inter_xb", 26), INK, border=AMBER, a=kf,
             align="center", dot=AMBER, tracking=1.2)
    cv.restore()


def draw_proof_tach(cv, t, a):
    if a <= 0:
        return
    red = 9000 - 1000 * ease(lin(t, T_REDLINE - 0.1, T_EIGHT + 0.4))
    val = 2000 + (red - 2000) * ease(lin(t, T_PROOF, T_LONGER + 0.5))
    brand.gauge(cv, 720, 1090, 170, val, vmax=10000, redline=red, step_minor=500, label=None, unit="REDLINE",
                readout=f"{int(round(red / 100) * 100):,}", alpha=a)


# ================================================================== world: night pass + roadster
ROADSTER = np.array([[-1.0, 0.10], [-1.0, -0.28], [-0.9, -0.42], [-0.45, -0.46], [-0.30, -0.50], [-0.18, -0.50],
                     [0.02, -0.46], [0.36, -0.42], [0.86, -0.32], [1.02, -0.16], [1.03, 0.10], [0.92, 0.2],
                     [-0.94, 0.2]])


def draw_roadster(cv, x, y, s, a=1.0, wheel_rot=0.0):
    W_, H_ = 720 * s, 170 * s
    body = np.stack([x + ROADSTER[:, 0] * W_ / 2, y - 62 * s + ROADSTER[:, 1] * H_], 1)
    from ev.parts import spline
    pth = poly_path(spline(np.vstack([body, body[:1]]), 120))
    cv.drawPath(pth, paint(hx("#9fc6ff"), a=a * 0.3, stroke=14 * s, blur=14 * s))
    p = skia.Paint(AntiAlias=True)
    p.setShader(lin_grad((x, y - H_), (x, y + 30), [hx("#55607a"), hx("#1c2639"), hx("#0d1320")]))
    p.setAlphaf(a)
    cv.drawPath(pth, p)
    cv.drawPath(pth, paint(hx("#9fc6ff"), a=a * 0.85, stroke=2.5 * s))
    # windscreen + roll hoops (open top)
    ws0 = (x + 0.02 * W_ / 2, y - 62 * s - 0.46 * H_)
    ws1 = (x - 0.14 * W_ / 2, y - 62 * s - 0.95 * H_)
    cv.drawLine(*ws0, *ws1, paint(hx("#9fc6ff"), a=a * 0.8, stroke=5 * s, cap=skia.Paint.kRound_Cap))
    cv.drawPath(poly_path([ws0, ws1, (ws1[0] - 30 * s, ws1[1] + 6 * s), (ws0[0] - 50 * s, ws0[1])]),
                paint(hx("#9fc6ff"), a=a * 0.15))
    for hxp in (-0.42, -0.32):
        hb = x + hxp * W_ / 2
        cv.drawPath(poly_path([(hb - 14 * s, y - 62 * s - 0.48 * H_), (hb - 4 * s, y - 62 * s - 0.8 * H_),
                               (hb + 10 * s, y - 62 * s - 0.8 * H_), (hb + 16 * s, y - 62 * s - 0.48 * H_)], close=False),
                    paint(hx("#9fc6ff"), a=a * 0.7, stroke=5 * s))
    for wx in (-0.62, 0.64):
        cx, cy, r = x + wx * W_ / 2, y - 24 * s, 58 * s
        cv.drawCircle(cx, cy, r, paint(hx("#0a0f18"), a=a))
        cv.drawCircle(cx, cy, r, paint(hx("#3a4456"), a=a, stroke=5 * s))
        cv.drawCircle(cx, cy, r * 0.6, paint(hx("#5a6577"), a=a))
        for k in range(5):
            b = wheel_rot + k * 2 * math.pi / 5
            cv.drawLine(cx, cy, cx + r * 0.55 * math.cos(b), cy + r * 0.55 * math.sin(b), paint(hx("#8792a6"), a=a,
                                                                                                stroke=5 * s))
    head = (x + 0.98 * W_ / 2, y - 62 * s - 0.2 * H_)
    cv.drawCircle(head[0], head[1], 12 * s, paint(hx("#ffe9a8"), a=a))
    tail = (x - 1.0 * W_ / 2, y - 62 * s - 0.18 * H_)
    cv.drawCircle(tail[0], tail[1], 9 * s, paint(RED, a=a))
    cv.drawCircle(tail[0], tail[1], 22 * s, paint(RED, a=0.4 * a, blur=8))
    return head, tail


def hook_rpm(t):
    if t < T_NINE0:
        return 1500 + 4500 * ease(lin(t, 0.0, T_VTEC0 - 0.6)) + 2500 * ease(lin(t, T_VTEC0 - 0.8, T_NINE0))
    return 9000 - 3000 * ease(lin(t, T_BLOW + 0.4, T_WHAT + 0.5)) - 60 * (0.5 + 0.5 * math.sin(t * 40)) * win(t, T_NINE0, T_BLOW, 0.1, 0.2)


def draw_world(cv, t, a, rpm, x0=None, zoom_t=None):
    """Night mountain road with the roadster; rpm drives the tach."""
    if a <= 0:
        return
    cv.saveLayerAlpha(None, int(255 * a))
    look.night_sky(cv, horizon=840, t=t, glow=hx("#5a7cff"), glow_a=0.35)
    look.mountains(cv, 840, layers=3, offset=t * 60)
    road = [(0, 900), (1080, 860), (1080, 1000), (0, 1060)]
    cv.drawPath(poly_path(road), paint(hx("#1c2130")))
    for k in range(8):
        u = ((k * 160 - t * 420) % 1280) - 100
        cv.drawLine(u, 960 - 0.037 * u, u + 70, 960 - 0.037 * (u + 70), paint(hx("#c9b26a"), a=0.6, stroke=5))
    cv.save()
    cx = 520 if x0 is None else x0
    cy = 980
    if zoom_t is not None:
        z = 1 + 2.2 * ease(zoom_t)
        cv.translate(cx + 200, cy - 80)
        cv.scale(z, z)
        cv.translate(-(cx + 200), -(cy - 80))
    head, tail = draw_roadster(cv, cx, cy, 0.72, wheel_rot=t * 10)
    look.beam(cv, head, (head[0] + 520, head[1] + 50), 10, 140, a=0.25)
    cv.restore()
    cv.restore()
    gk = a * win(t, -1, 999, 0.0, 0.0)
    brand.gauge(cv, 540, 1210, 190, rpm, vmax=10000, redline=9000, step_minor=500, label=None,
                alpha=gk * (1 - (zoom_t or 0)))


def draw_hook(cv, t):
    if t > T_PIST + 0.3:
        return
    zt = lin(t, T_WHAT - 0.1, T_WHAT + 0.7)
    a = clamp(1 - lin(t, T_WHAT + 0.3, T_WHAT + 0.8))
    draw_world(cv, t, a, hook_rpm(t), zoom_t=zt)
    kv = win(t, T_VTEC0 - 0.3, T_BLOW, 0.15, 0.3)
    if kv > 0:
        on = eout(lin(t, T_VTEC0 - 0.3, T_VTEC0))
        brand.lamp(cv, 840, 1050, "VTEC", on * kv, w=170, h=54)
    if T_BLOW - 0.1 < t < T_BLOW + 0.7:
        k = lin(t, T_BLOW - 0.1, T_BLOW + 0.7)
        cv.drawCircle(540, 1210, 120 + 260 * eout(k), paint(RED, a=0.6 * (1 - k) ** 1.4, stroke=10 * (1 - k) + 2))
    brand.stamp(cv, t, "SO WHAT DOES?", T_WHATD - 0.05, dur=1.3, center=(540, 560), color=YEL, bg=hx("#2a2405"))


# ================================================================== overlays
CYL_PJ = Proj(470, 760, 1.95, yaw=22, pitch=16)
CYL_PJ_KEY = Proj(380, 990, 1.8, yaw=22, pitch=16)


def draw_top(cv, t):
    k = win(t, T_PIST - 0.2, T_OUTRO - 0.05, 0.3, 0.3)
    if k <= 0:
        return
    if t < T_RE:
        brand.status_pill(cv, k, "F20C · 2.0 L INLINE FOUR", CYAN)
    elif t < T_RES:
        brand.status_pill(cv, k, "SHORT + LIGHT", RED)
    elif t < T_PROOF:
        brand.status_pill(cv, k, "AT 9,000 RPM", RED)
    else:
        brand.status_pill(cv, k, "2.2 L, LONGER STROKE", AMBER)
    kr = k * win(t, T_300 - 0.1, T_SQ + 0.2, 0.25, 0.3)
    if kr > 0:
        n = int(round(300 * ease(lin(t, T_300 - 0.1, T_300 + 0.5))))
        brand.readout(cv, kr, str(n), "STOPS PER SECOND")
    kr2 = k * win(t, T_THIRDS - 0.1, T_VAL, 0.25, 0.3)
    if kr2 > 0:
        brand.readout(cv, kr2, "×1.65", "7,000 → 9,000 RPM")
    kr3 = k * win(t, T_TWENTY - 0.1, T_PROOF, 0.25, 0.3)
    if kr3 > 0:
        brand.readout(cv, kr3, "25.2", "M/S AVERAGE")
    kn = k * win(t, T_PIST + 0.3, T_RES, 0.3, 0.3)
    txt = "ANIMATION SLOWED · SIMPLIFIED · SOUNDS SYNTHESIZED"
    brand.note(cv, txt, kn)


def draw(cv, t):
    kE = 1 - current.ending_k(t)
    cv.saveLayerAlpha(None, int(255 * clamp(kE)))
    draw_hook(cv, t)
    # cylinder: what..square, then key, faint during result, proof
    kc = win(t, T_WHAT + 0.4, T_VAL + 0.1, 0.4, 0.35)
    if kc > 0:
        sq = win(t, T_SQ - 0.1, T_VAL + 0.1, 0.35, 0.35)
        pj = Proj(470, 960 - 160 * sq, 1.85 - 0.4 * sq, yaw=22, pitch=16)
        draw_cylinder(cv, t, pj, kc, arrow=True, stops=t < T_SQ + 0.4)
        draw_force_graph(cv, t, sq)
        if t < T_SQ:
            kt = win(t, T_TWICE - 0.1, T_SQ, 0.2, 0.3)
            if kt > 0:
                pill(cv, 540, 1320, "2 STOPS EVERY TURN", font("inter_xb", 30), INK, border=RED, a=kt, align="center",
                     dot=RED, tracking=2)
    draw_valve_scene(cv, t, win(t, T_VAL - 0.1, T_RE + 0.1, 0.35, 0.35))
    draw_bench(cv, t, win(t, T_RE - 0.05, T_KEY + 0.05, 0.3, 0.35))
    kk = win(t, T_KEY - 0.05, T_RES + 0.1, 0.35, 0.35)
    if kk > 0:
        forged = max(eout(lin(t, T_PISTONS_K - 0.1, T_PISTONS_K + 0.3)) * win(t, T_PISTONS_K - 0.1, T_ROCKERS, 0.1, 0.3),
                     0.0)
        draw_cylinder(cv, t, CYL_PJ_KEY, kk, forged=forged, arrow=False, stops=False, dims=1.0)
        kv = win(t, T_ROCKERS - 0.3, T_RES + 0.1, 0.3, 0.3)
        if kv > 0:
            draw_valvetrain(cv, t, 720, 960, 0.7, kk * kv, hl_roller=eout(lin(t, T_ROLLERS - 0.1, T_ROLLERS + 0.3)),
                            show_piston=False)
            pill(cv, 760, 840, "ROLLER ON THE CAM", font("inter_xb", 24), INK, border=GREEN, a=kk * kv, align="center",
                 tracking=1.5)
        draw_key_chips(cv, t, kk * win(t, T_PISTONS_K - 0.2, 99, 0.25, 0.3))
    ks = win(t, T_RES - 0.05, T_PROOF + 0.05, 0.3, 0.35)
    if ks > 0:
        draw_cylinder(cv, t, Proj(540, 640, 1.25, yaw=22, pitch=16), ks * 0.9, arrow=False, stops=False)
        draw_speed(cv, t, ks)
    kp = win(t, T_PROOF - 0.05, T_OUTRO + 0.1, 0.35, 0.35)
    if kp > 0:
        draw_cylinder(cv, t, Proj(330, 1010, 1.7, yaw=22, pitch=16), kp, arrow=False, stops=False, dims=1.0,
                      r=crank_r(t))
        draw_proof_tach(cv, t, kp * win(t, T_TWOPT - 0.2, 99, 0.3, 0.3))
        kl = win(t, T_PROOF + 0.1, 99, 0.3, 0.3)
        pill(cv, 720, 1330, "2.0 L: 84 MM → 2.2 L: 90.7 MM", font("inter_xb", 26), INK, border=AMBER, a=kp * kl,
             align="center", tracking=1.2)
    ko = win(t, T_OUTRO - 0.1, 999, 0.4, 0.3)
    if ko > 0:
        rpm = 3000 + 6000 * ease(lin(t, T_OUTRO, T_SHORT_O))
        draw_world(cv, t, ko, rpm, x0=480 + 80 * lin(t, T_OUTRO, T_END))
        kb = win(t, T_BREATHE - 0.1, T_SHORT_O, 0.2, 0.3)
        if kb > 0:
            pill(cv, 540, 560, "VTEC: BREATHES UP THERE", font("inter_xb", 30), INK, border=CYAN, a=kb, align="center",
                 dot=CYAN, tracking=1.5)
        kl = win(t, T_SHORT_O - 0.1, 999, 0.2, 0.3)
        if kl > 0:
            pill(cv, 540, 560, "SHORT + LIGHT: LIVES UP THERE", font("inter_xb", 30), INK, border=RED, a=kl,
                 align="center", dot=RED, tracking=1.5)
    draw_top(cv, t)
    brand.stamp(cv, t, "×300 / SEC", T_300 + 0.3, dur=1.3, center=(540, 1330), color=RED)
    brand.stamp(cv, t, "VALVE FLOAT", T_FLOATS - 0.05, dur=1.6, center=(540, 1330), color=RED)
    brand.stamp(cv, t, "HOW?", T_HOW - 0.05, dur=1.5, center=(540, 1260), color=YEL, bg=hx("#2a2405"))
    brand.stamp(cv, t, "SHORT + LIGHT", T_SHORT - 0.05, dur=1.3, center=(540, 1330), color=RED)
    cv.restore()


# ================================================================== sound
SR = 48000
SFX_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sfx")


def _engine4(dur, rpm_fn, seed=3, bright=0.0):
    """Inline-four note from a firing model: a pulse every 180 crank degrees, plus a valvetrain/intake hiss that
    rises with rpm. Synthesized, no recordings."""
    from scipy import signal
    N = int(dur * SR)
    tt = np.arange(N) / SR
    rpm = np.interp(tt, tt[::64], np.array([rpm_fn(x) for x in tt[::64]]))
    ang = np.cumsum(rpm * 6.0 / SR)
    k = np.floor(ang / 180.0)
    idx = np.where(np.diff(k) > 0)[0] + 1
    x = np.zeros(N)
    rng = np.random.default_rng(seed)
    for j in idx:
        gap = 60.0 / rpm[j] / 2
        tau = min(0.012, 0.45 * gap)
        n = min(N - j, int(6 * tau * SR))
        e = np.exp(-np.arange(n) / (tau * SR))
        x[j:j + n] += rng.uniform(0.9, 1.08) * e * (0.6 + 0.4 * rng.standard_normal(n))
    b, a = signal.butter(2, [45 / (SR / 2), (1200 + 3500 * bright) / (SR / 2)], "band")
    y = signal.lfilter(b, a, x)
    hiss = signal.lfilter(*signal.butter(2, [2500 / (SR / 2), 7000 / (SR / 2)], "band"), rng.standard_normal(N))
    y = y / (np.abs(y).max() + 1e-9) + 0.06 * hiss * (rpm / 9000.0) ** 2
    y = np.tanh(1.6 * y)
    n = int(0.06 * SR)
    y[:n] *= np.linspace(0, 1, n)
    y[-n:] *= np.linspace(1, 0, n)
    return (y / (np.abs(y).max() + 1e-9) * 0.85).astype(np.float32)


CUES = {
    "hook_pull": (0.0, T_WHAT + 0.6, lambda x: max(1500.0, hook_rpm(x)), 0.7),
    "outro_pull": (T_OUTRO - 0.1, T_END + 0.3, lambda x: 3000 + 6000 * min(x / max(T_SHORT_O - T_OUTRO, 0.5), 1), 0.7),
}


def _make_sfx():
    import soundfile as sf
    os.makedirs(SFX_DIR, exist_ok=True)
    for i, (name, (t0, t1, fn, br)) in enumerate(CUES.items()):
        sf.write(os.path.join(SFX_DIR, f"{name}.wav"), _engine4(max(t1 - t0, 0.5), fn, seed=31 + i, bright=br), SR)


BEAT_ANCHOR = T_SHORT
MUSIC_START = T_WHAT


def sound():
    _make_sfx()
    sfx = [(CUES["hook_pull"][0], "hook_pull", 0.7), (CUES["outro_pull"][0], "outro_pull", 0.5)]
    sfx += [(T_BLOW, "impact", 0.3), (T_WHAT + 0.05, "whoosh_big", 0.35), (T_STOPS, "tick", 0.3),
            (T_REVERSES, "tick", 0.3), (T_300 + 0.3, "impact", 0.28), (T_SQUARE, "whoosh_up", 0.25),
            (T_THIRDS, "tick", 0.3), (T_VAL, "whoosh_down", 0.25), (T_SNAP, "clunk", 0.25),
            (T_FLOATS, "impact", 0.3), (T_PISTONS_R, "clunk", 0.3), (T_VALVEG, "clunk", 0.3),
            (T_HOW, "whoosh_up", 0.3), (T_SHORT, "impact_long", 0.36), (T_PISTONS_K, "tick", 0.28),
            (T_FORGED, "tick", 0.28), (T_ROLLERS, "tick", 0.28), (T_TWENTY, "whoosh_down", 0.25),
            (T_F1, "impact", 0.28), (T_LONGER, "ratchet", 0.3), (T_EIGHT, "clunk", 0.3)]
    return {"build": (T_RE, T_KEY), "drop": (T_KEY, T_OUTRO - 0.05), "sfx": sfx, "music_gain": 0.6}
