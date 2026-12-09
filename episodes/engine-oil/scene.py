"""How your engine's oil system actually works: visuals + sound plan. Every cue is tied to a narration word.

Scenes
  HOOK     (hook)   dusk highway, a generic sedan (no badges) cruising; panel with a live tach (~3,000 rpm). On
                    "never touches" the car x-rays to the bottom end and a magnifier opens on one main bearing: the
                    journal spinning inside an amber ring of oil, a "0 CONTACT" readout. Stamp on "up?".
  CIRCUIT  (what .. crank)  side cutaway of a generic inline-four (pistons + rods driven by a real crank model, firing
                    order phases 0/180/180/0). The oil circuit lights up as it is named: pan, pickup + strainer, pump
                    (gears turning), filter, main gallery, drops to the five main bearings, diagonal drillings in the
                    crank to the rod journals, riser to the cam gallery in the head, drains back to the pan.
  BEARING  (rehook .. outro)  big cross-section of one main bearing, clearance exaggerated. The film is computed with
                    the half-Sommerfeld long-bearing solution: p(phi) ~ e sin(phi)(2 + e cos phi)/(1 + e cos phi)^2 on
                    the converging half, zero (cavitated) on the diverging half. The frame is rotated so the film
                    force points up against the downward load. Journal at rest sits on the shell; once it spins the
                    pressure hill grows and eccentricity drops (it lifts). Result: feed stops, film collapses, contact.
Audio: engine hum + oil flow synthesized here; everything else from the house library stand-ins.
"""
import math
import os

import numpy as np
import skia

from ev import brand, current, look
from ev.current import tl
from ev.gfx import *
from ev.parts import pipe, flow, arrow_head

F, L = tl.find, tl.line
T_TOTAL = tl.total
T_END, T_TOPIC = current.t_end, current.t_topic
T_HOOK_OUT = current.hook_out
TAU = 2 * math.pi

# ================================================================== cue times
T_SPINS = F("hook", "spins")
T_THOUS = F("hook", "thousands")
T_WHILE = F("hook", "while")
T_NEVER = F("hook", "never")
T_TOUCH = F("hook", "touches")
T_SO_H = F("hook", "so")
T_UP_H = F("hook", "up?")
T_WHAT = L("what")["start"]
T_PUMPL = L("pump")["start"]
T_OILW = F("pump", "oil")
T_PAN = F("pump", "pan")
T_PUMP = F("pump", "pump,")
T_DRIVEN = F("pump", "driven")
T_SUCKS = F("pump", "sucks")
T_PICKUP = F("pump", "pickup")
T_PUSHES = F("pump", "pushes")
T_FILTER = F("pump", "filter.")
T_GAL = L("gallery")["start"]
T_PASSAGE = F("gallery", "passage")
T_BLOCK = F("gallery", "block,")
T_BRANCH = F("gallery", "branches")
T_MAIN = F("gallery", "main")
T_CRANKL = L("crank")["start"]
T_HOLES = F("crank", "holes")
T_CRANKW = F("crank", "crankshaft")
T_ROD = F("crank", "rod")
T_ANOTHER = F("crank", "another")
T_CAMS = F("crank", "cams")
T_DRAINS = F("crank", "drains")
T_PAN2 = F("crank", "pan.")
T_RE = L("rehook")["start"]
T_LIQUID = F("rehook", "liquid.")
T_HOLD = F("rehook", "hold")
T_HAMMER = F("rehook", "hammered")
T_STROKE = F("rehook", "stroke?")
T_KEY = L("key")["start"]
T_GAP = F("key", "gap")
T_HUND = F("key", "hundredths")
T_SPIN_K = F("key", "spins,")
T_DRAGS = F("key", "drags")
T_NARROW = F("key", "narrow")
T_SQUEEZE = F("key", "squeezed,")
T_PRESS = F("key", "pressure")
T_BUILDS = F("key", "builds,")
T_LIFTS = F("key", "lifts.")
T_FLOATS = F("key", "floats.")
T_RES = L("result")["start"]
T_FRESH = F("result", "fresh")
T_LIGHT = F("result", "light")
T_STOP = F("result", "stop")
T_WITHOUT = F("result", "without")
T_COLLAPSE = F("result", "collapses,")
T_METAL = F("result", "metal")
T_DAMAGE = F("result", "damage")
T_OUTRO = L("outro")["start"]
T_DOESNT = F("outro", "doesn't")
T_RIDES = F("outro", "rides")

S_HOOK = (0.0, T_WHAT + 0.35)
S_CIRC = (T_WHAT - 0.15, T_RE + 0.35)
S_BRG = (T_RE - 0.1, T_TOTAL + 1.0)


def scene_k(t, s, fin=0.3, fout=0.3):
    return win(t, s[0], s[1], fin, fout)


def appear(t, t0, d=0.35):
    return eout(lin(t, t0 - 0.12, t0 + d))


# ================================================================== colours
C_OIL = hx("#e0a43a")
C_OIL_D = hx("#7a5012")
C_STEEL = hx("#aab4c3")
C_DARK = hx("#5d6879")
C_BLOCK = hx("#16233a")
C_SHELL = hx("#c9a56a")     # bearing shell lining (bronze/babbitt look)


# ================================================================== HOOK (dusk highway)
ROAD_Y = 1300.0
CAR_PROF = np.array([[0, -22], [-4, -60], [14, -84], [110, -92], [175, -140], [318, -144], [372, -100],
                     [414, -88], [420, -56], [416, -22], [350, -14], [60, -14]], float)
WHEEL_X = (78.0, 336.0)
WHEEL_R = 34.0
C_TIRE = hx("#15171b")
C_BODY = hx("#7a2b2b")
V_SCROLL = 900.0    # px/s road scroll (car cruising)


def hook_rpm(t):
    return 3000 + 60 * math.sin(t * 1.7) + 40 * math.sin(t * 4.3)


def draw_hook_car(cv, pj, t, xray):
    zf, zb = -80.0, 80.0
    for x in WHEEL_X:
        c_ = pj(x, -WHEEL_R, zb)
        cv.drawCircle(*c_, WHEEL_R * pj.s, paint(C_TIRE))
    extrude(cv, pj, CAR_PROF, zf, zb, C_BODY, alpha=1 - 0.7 * xray)
    sw = pj(np.array([122, 182, 308, 352, 330, 130]), np.array([-92, -136, -138, -102, -94, -92]),
            np.full(6, zf - 1))
    g = skia.Paint(AntiAlias=True)
    g.setShader(lin_grad(tuple(sw[1]), tuple(sw[4]), [hx("#ffc59a"), hx("#1a1d2e")]))
    g.setAlphaf(1 - 0.65 * xray)
    cv.drawPath(poly_path(sw), g)
    if xray > 0:
        # engine bay at the front: block + crank glowing
        eng = pj(np.array([316, 408, 408, 316]), np.array([-88, -88, -30, -30]), np.zeros(4))
        cv.drawPath(poly_path(eng), paint(hx("#06202c"), a=0.9 * xray))
        cv.drawPath(poly_path(eng), paint(CYAN, a=0.8 * xray, stroke=2))
        c0, c1 = pj(322, -42, 0), pj(402, -42, 0)
        cv.drawLine(*c0, *c1, paint(RED, a=0.6 * xray, stroke=12, blur=8))
        cv.drawLine(*c0, *c1, paint(hx("#ffd0c8"), a=xray, stroke=5))
        oil = pj(np.array([326, 398, 392, 332]), np.array([-30, -30, -20, -20]), np.zeros(4))
        cv.drawPath(poly_path(oil), paint(C_OIL, a=0.85 * xray))
    for x in WHEEL_X:
        hub = pj(x, -WHEEL_R, zf - 4)
        r = WHEEL_R * pj.s
        cv.drawCircle(*hub, r, paint(C_TIRE))
        cv.drawCircle(*hub, r * 0.64, paint(hx("#9aa3b2")))
        spin = V_SCROLL * t / (WHEEL_R * pj.s)
        for k in range(5):
            an = -spin + k * TAU / 5
            cv.drawLine(hub[0], hub[1], hub[0] + r * 0.6 * math.cos(an), hub[1] + r * 0.6 * math.sin(an),
                        paint(hx("#2b3240"), stroke=4.0 * pj.s / 1.5))
        cv.drawCircle(*hub, 5 * pj.s, paint(hx("#2b3240")))
    hl = pj(418, -68, zf + 20)
    look.bloom(cv, hl[0], hl[1], 7 * pj.s, hx("#fff4d6"), a=0.95)
    tlp = pj(-2, -70, zf + 18)
    look.bloom(cv, tlp[0], tlp[1], 5 * pj.s, RED, a=0.6)
    return hl


def draw_highway(cv, t):
    look.night_sky(cv, 1150, glow=hx("#ff8a4d"), glow_a=0.45, t=t, stars=40)
    look.mountains(cv, 1180, layers=3, offset=t * 25, seed=7)
    top = ROAD_Y - 80
    rp = skia.Paint()
    rp.setShader(lin_grad((0, top), (0, H), [hx("#22252d"), hx("#0b0d11")]))
    cv.drawRect(skia.Rect.MakeLTRB(0, top, W, H), rp)
    cv.drawLine(0, top, W, top, paint(hx("#6d7686"), stroke=4))
    off = -(t * V_SCROLL) % 260
    for i in range(-1, 6):
        xx = i * 260 + off
        cv.drawRect(skia.Rect.MakeXYWH(xx, ROAD_Y + 110, 140, 10), paint(hx("#d9d2b8"), a=0.55))
    # guardrail posts streaming past
    off2 = -(t * V_SCROLL * 1.3) % 180
    for i in range(-1, 8):
        xx = i * 180 + off2
        cv.drawRect(skia.Rect.MakeXYWH(xx, top - 46, 8, 46), paint(hx("#4b5566")))
    cv.drawLine(0, top - 40, W, top - 40, paint(hx("#7d8798"), stroke=6))


def draw_magnifier(cv, t, cx, cy, R, a, ang):
    """Little main-bearing view: journal turning inside an amber ring of oil, never touching."""
    if a <= 0:
        return
    cv.saveLayerAlpha(None, int(255 * clamp(a)))
    cv.drawCircle(cx, cy, R + 8, paint(hx("#07101a")))
    cv.drawCircle(cx, cy, R + 8, paint(YEL, stroke=4))
    cv.drawCircle(cx, cy, R * 0.92, paint(C_SHELL))
    cv.drawCircle(cx, cy, R * 0.84, paint(C_OIL))
    cv.drawCircle(cx, cy, R * 0.84, paint(hx("#ffd27a"), a=0.4 + 0.3 * math.sin(t * 8), blur=6))
    jx, jy = cx + R * 0.03, cy + R * 0.05
    cv.drawCircle(jx, jy, R * 0.64, paint(hx("#cfd6e2")))
    cv.drawCircle(jx, jy, R * 0.64, paint(hx("#4b5566"), stroke=2.5))
    for j in range(3):
        an = ang + j * TAU / 3
        cv.drawLine(jx, jy, jx + R * 0.55 * math.cos(an), jy + R * 0.55 * math.sin(an),
                    paint(hx("#7d8798"), stroke=5))
    cv.drawCircle(jx + R * 0.5 * math.cos(ang), jy + R * 0.5 * math.sin(ang), 7, paint(YEL))
    cv.restore()


def draw_tach(cv, cx, cy, R, rpm, a):
    cv.saveLayerAlpha(None, int(255 * clamp(a)))
    cv.drawCircle(cx, cy, R + 14, paint(hx("#0a0f18")))
    cv.drawCircle(cx, cy, R + 14, paint(hx("#3a4456"), stroke=6))
    vmax = 8000.0

    def ang(v):
        return math.radians(135 + 270 * v / vmax)
    rect = skia.Rect.MakeLTRB(cx - R + 10, cy - R + 10, cx + R - 10, cy + R - 10)
    p_ = paint(hx("#263043"), stroke=12)
    cv.drawArc(rect, 135, 270, False, p_)
    cv.drawArc(rect, 135 + 270 * 6500 / vmax, 270 * 1500 / vmax, False, paint(RED, stroke=12))
    cv.drawArc(rect, 135, 270 * rpm / vmax, False, paint(CYAN, stroke=12))
    for v in range(0, 8001, 1000):
        an = ang(v)
        cv.drawLine(cx + (R - 26) * math.cos(an), cy + (R - 26) * math.sin(an), cx + (R - 40) * math.cos(an),
                    cy + (R - 40) * math.sin(an), paint(INK, stroke=3))
    an = ang(rpm)
    cv.drawLine(cx, cy, cx + (R - 30) * math.cos(an), cy + (R - 30) * math.sin(an), paint(hx("#ff6a3a"), stroke=7,
                                                                                         cap=skia.Paint.kRound_Cap))
    cv.drawCircle(cx, cy, 16, paint(hx("#5a6577")))
    draw_text(cv, f"{int(round(rpm / 10) * 10):,}", cx, cy + 70, font("inter_blk", 46), INK, align="center")
    draw_text(cv, "RPM", cx, cy + 98, font("inter_sb", 20), MUTED, align="center", tracking=3)
    cv.restore()


def draw_hook(cv, t, k):
    if k <= 0:
        return
    cv.saveLayerAlpha(None, int(255 * k))
    draw_highway(cv, t)
    push = ease(lin(t, T_NEVER - 0.3, T_WHAT + 0.3))
    s = 1.5 + 0.9 * push
    focus = 210 + (362 - 210) * push
    x0 = 540 - focus * s * 0.98
    y0 = ROAD_Y + 40 + 120 * push
    bob = 1.5 * math.sin(t * 7)
    pj = Proj(x0, y0, s, yaw=80, pitch=8)
    look.soft_shadow(cv, x0 + 210 * s, y0 + 4, 470 * s, 36 * s / 0.66, a=0.6)
    xray = eout(lin(t, T_NEVER - 0.3, T_NEVER + 0.3))
    hl = draw_hook_car(cv, pj.shifted(dy=bob), t, xray)
    look.beam(cv, hl, (hl[0] + 520, hl[1] + 40), 8, 100, a=0.18)
    look.vignette(cv, 0.45)
    cv.restore()
    # panel: tach + magnifier
    pk = k * eout(lin(t, 0.0, 0.35))
    if pk > 0:
        cv.saveLayerAlpha(None, int(255 * pk))
        rr = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(60, 500, 1020, 850), 24, 24)
        cv.drawRRect(rr, paint(hx("#07101a"), a=0.88))
        cv.drawRRect(rr, paint(hx("#1f3a4a"), stroke=2))
        cv.restore()
        draw_tach(cv, 250, 690, 125, hook_rpm(t), pk)
        mk = pk * eout(lin(t, T_NEVER - 0.2, T_NEVER + 0.4))
        tk_ = pk * (1 - mk)
        if tk_ > 0:
            draw_text(cv, "50", 720, 700, font("inter_blk", 130), INK, a=tk_ * appear(t, T_SPINS), align="center")
            draw_text(cv, "TURNS EVERY SECOND", 720, 750, font("inter_xb", 24), CYAN, a=tk_ * appear(t, T_THOUS),
                      align="center", tracking=3)
        draw_magnifier(cv, t, 720, 680, 120, mk, TAU * 50 * t * 0.02)
        if mk > 0:
            draw_text(cv, "MAIN BEARING", 720, 548, font("inter_xb", 22), YEL, a=mk, align="center", tracking=3)
            pill(cv, 870, 790, "0 CONTACT", font("inter_xb", 24), INK, border=GREEN, a=mk * appear(t, T_TOUCH),
                 align="center", tracking=2, dot=GREEN)
    brand.stamp(cv, t, "WHAT'S HOLDING IT UP?", T_SO_H - 0.1, dur=T_WHAT - T_SO_H + 0.45, center=(540, 960),
                color=YEL, bg=hx("#2a2405"))


# ================================================================== CIRCUIT (side cutaway, inline-four)
CY_AX = 1010.0                      # crank axis y
MAINS_X = [210.0, 355.0, 500.0, 645.0, 790.0]
CYL_X = [282.5, 427.5, 572.5, 717.5]
PHASE = [0.0, math.pi, math.pi, 0.0]
R_THROW = 38.0
ROD_L = 150.0
DECK_Y = 640.0
HEAD_Y0, HEAD_Y1 = 520.0, 640.0
PAN_Y0, PAN_Y1 = 1090.0, 1270.0
OIL_Y = 1200.0                      # oil level in the pan
PUMP_C = (150.0, 1060.0)
FILT_C = (96.0, 870.0)
GAL_Y = 930.0
CAM_Y = 565.0


def crank_ang(t):
    return TAU * 0.9 * t            # slowed (labelled)


def piston_y(theta):
    """Slider-crank: pin height above the crank axis (screen y)."""
    s = R_THROW * math.cos(theta) + math.sqrt(ROD_L ** 2 - (R_THROW * math.sin(theta)) ** 2)
    return CY_AX - s


# oil circuit polylines (screen space)
P_PICK = np.array([[300, 1238], [300, 1150], [270, 1120], [200, 1085], [PUMP_C[0] + 26, PUMP_C[1]]])
P_TOFILT = np.array([[PUMP_C[0] - 20, PUMP_C[1] - 26], [118, 1000], [FILT_C[0] + 6, FILT_C[1] + 64]])
P_GAL = np.array([[FILT_C[0] + 30, GAL_Y], [170, GAL_Y], [830, GAL_Y]])
P_DROPS = [np.array([[x, GAL_Y], [x, CY_AX - 30]]) for x in MAINS_X]
P_RISER = np.array([[830, GAL_Y], [858, GAL_Y], [858, CAM_Y], [830, CAM_Y], [190, CAM_Y]])
P_DRAIN_F = np.array([[160, 610], [160, 760], [150, 900], [150, 1140], [170, OIL_Y - 4]])
P_DRAIN_R = np.array([[846, 640], [846, 900], [846, 1140], [820, OIL_Y - 4]])


def seg_k(t, t0, d=0.7):
    return eout(lin(t, t0 - 0.1, t0 + d))


def draw_block(cv, a):
    # head
    head = np.array([[170, HEAD_Y0], [830, HEAD_Y0], [830, HEAD_Y1], [170, HEAD_Y1]])
    cv.drawPath(poly_path(head), paint(hx("#14203a"), a=0.9 * a))
    cv.drawPath(poly_path(head), paint(CYAN, a=0.5 * a, stroke=2.5))
    # block with cylinder bores
    blk = np.array([[170, HEAD_Y1], [830, HEAD_Y1], [830, PAN_Y0], [170, PAN_Y0]])
    cv.drawPath(poly_path(blk), paint(C_BLOCK, a=0.92 * a))
    cv.drawPath(poly_path(blk), paint(CYAN, a=0.5 * a, stroke=2.5))
    for x in CYL_X:
        bore = skia.Rect.MakeLTRB(x - 58, HEAD_Y1, x + 58, 880)
        cv.drawRect(bore, paint(hx("#0a1220"), a=a))
        cv.drawLine(x - 58, HEAD_Y1, x - 58, 880, paint(hx("#3a4a66"), a=a, stroke=3))
        cv.drawLine(x + 58, HEAD_Y1, x + 58, 880, paint(hx("#3a4a66"), a=a, stroke=3))
    # crankcase cavity
    cc = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(186, 880, 814, PAN_Y0), 30, 30)
    cv.drawRRect(cc, paint(hx("#0a1220"), a=a))
    # pan
    pan = np.array([[170, PAN_Y0], [830, PAN_Y0], [810, PAN_Y1], [250, PAN_Y1], [230, 1150], [170, 1150]])
    cv.drawPath(poly_path(pan), paint(hx("#101a2c"), a=0.92 * a))
    cv.drawPath(poly_path(pan), paint(CYAN, a=0.5 * a, stroke=2.5))


def draw_oil_pool(cv, t, a, level=1.0):
    if a <= 0:
        return
    y = OIL_Y - 4 * math.sin(t * 2.0) * 0.5
    pool = np.array([[236, y], [822, y], [810, PAN_Y1 - 4], [254, PAN_Y1 - 4]])
    cv.drawPath(poly_path(pool), paint(C_OIL, a=0.85 * a))
    cv.drawPath(poly_path(pool), paint(hx("#ffd27a"), a=0.35 * a, blur=10))
    xs = np.linspace(236, 822, 40)
    ys = y + 3 * np.sin(xs / 40 + t * 3)
    cv.drawPath(poly_path(np.stack([xs, ys], 1), close=False), paint(hx("#ffe0a0"), a=0.8 * a, stroke=2.5))


def draw_crank_train(cv, t, a, hl_crank=0.0, hl_holes=0.0, oil_k=0.0):
    th = crank_ang(t)
    # pistons + rods (draw first, crank on top)
    for x, ph in zip(CYL_X, PHASE):
        tt = th + ph
        pin_y = piston_y(tt)
        jx, jy = x + R_THROW * math.sin(tt), CY_AX - R_THROW * math.cos(tt)
        # rod
        cv.drawLine(x, pin_y, jx, jy, paint(hx("#2a3140"), a=a, stroke=26, cap=skia.Paint.kRound_Cap))
        cv.drawLine(x, pin_y, jx, jy, paint(hx("#9aa4b3"), a=a, stroke=16, cap=skia.Paint.kRound_Cap))
        # piston
        pr = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x - 54, pin_y - 62, x + 54, pin_y + 22), 8, 8)
        cv.drawRRect(pr, paint(hx("#b9c2cf"), a=a))
        cv.drawRRect(pr, paint(hx("#4b5566"), a=a, stroke=2))
        for j in range(3):
            cv.drawLine(x - 54, pin_y - 50 + 10 * j, x + 54, pin_y - 50 + 10 * j, paint(hx("#5d6879"), a=a, stroke=2))
        cv.drawCircle(x, pin_y, 9, paint(hx("#4b5566"), a=a))
    # crank: main journals + webs + rod journals
    c_main = mix(C_STEEL, CYAN, hl_crank)
    cv.drawLine(MAINS_X[0] - 40, CY_AX, MAINS_X[-1] + 40, CY_AX, paint(hx("#5d6879"), a=a, stroke=30))
    for i, (x, ph) in enumerate(zip(CYL_X, PHASE)):
        tt = th + ph
        jx, jy = x + R_THROW * math.sin(tt), CY_AX - R_THROW * math.cos(tt)
        for sx in (x - 46, x + 46):
            cv.drawLine(sx, CY_AX, sx + (jx - x) * 0.9, jy, paint(hx("#6b7688"), a=a, stroke=30,
                                                                cap=skia.Paint.kRound_Cap))
        cv.drawLine(x - 46, jy, x + 46, jy, paint(mix(C_STEEL, CYAN, hl_crank), a=a, stroke=26))
        # rod bearing glow (oil arriving)
        if oil_k > 0:
            cv.drawCircle(jx, jy, 22, paint(C_OIL, a=0.6 * oil_k * a, blur=8))
            cv.drawCircle(jx, jy, 15, paint(C_OIL, a=oil_k * a, stroke=4))
        # diagonal drilling: from the next main journal to this rod journal
        if hl_holes > 0:
            mx = MAINS_X[i + (1 if i % 2 == 0 else 0)]
            p0 = np.array([mx, CY_AX]); p1 = np.array([jx, jy])
            cv.drawLine(*p0, *p1, paint(hx("#06101c"), a=a * hl_holes, stroke=9))
            cv.drawLine(*p0, *p1, paint(C_OIL, a=a * hl_holes, stroke=4))
    for x in MAINS_X:
        cv.drawCircle(x, CY_AX, 26, paint(c_main, a=a))
        cv.drawCircle(x, CY_AX, 26, paint(hx("#3a4456"), a=a, stroke=2))
        cv.drawCircle(x + 14 * math.cos(th), CY_AX + 14 * math.sin(th), 4, paint(YEL, a=a))


def draw_main_caps(cv, a, oil_k):
    for x in MAINS_X:
        rr = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x - 34, CY_AX - 34, x + 34, CY_AX + 44), 10, 10)
        cv.drawRRect(rr, paint(hx("#5d6879"), a=0.0))
        cv.drawCircle(x, CY_AX, 34, paint(mix(hx("#3a4456"), C_OIL, oil_k), a=a, stroke=6))
        if oil_k > 0:
            cv.drawCircle(x, CY_AX, 34, paint(C_OIL, a=0.5 * oil_k * a, stroke=10, blur=8))


def draw_pump(cv, t, a, hl):
    if a <= 0:
        return
    cx, cy = PUMP_C
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(cx - 44, cy - 40, cx + 44, cy + 40), 14, 14)
    cv.drawRRect(rr, paint(hx("#1c2636"), a=a))
    cv.drawRRect(rr, paint(mix(hx("#6b7688"), YEL, hl), a=a, stroke=3))
    ang = crank_ang(t)
    for (gx, sgn) in ((cx - 16, 1), (cx + 16, -1)):
        cv.save()
        cv.translate(gx, cy)
        cv.rotate(math.degrees(sgn * ang))
        for j in range(8):
            an = j * TAU / 8
            cv.drawLine(0, 0, 18 * math.cos(an), 18 * math.sin(an), paint(hx("#aab4c3"), a=a, stroke=7))
        cv.drawCircle(0, 0, 12, paint(hx("#c3cad6"), a=a))
        cv.restore()


def draw_filter(cv, a, hl):
    if a <= 0:
        return
    cx, cy = FILT_C
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(cx - 34, cy - 70, cx + 34, cy + 70), 16, 16)
    cv.drawRRect(rr, paint(mix(hx("#1f4a6b"), YEL, 0.25 * hl), a=a))
    cv.drawRRect(rr, paint(mix(hx("#6b7688"), YEL, hl), a=a, stroke=3))
    for j in range(7):
        y = cy - 48 + 16 * j
        cv.drawLine(cx - 26, y, cx + 26, y, paint(hx("#0f2a40"), a=a, stroke=3))


def draw_strainer(cv, a):
    if a <= 0:
        return
    x, y = 300, 1238
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x - 40, y - 8, x + 40, y + 12), 8, 8)
    cv.drawRRect(rr, paint(hx("#3a4456"), a=a))
    for j in range(9):
        xx = x - 32 + 8 * j
        cv.drawLine(xx, y - 6, xx, y + 10, paint(hx("#9aa4b3"), a=a, stroke=1.5))


def oil_flow(cv, t, pts, t0, a, speed=260, spacing=34, r=6.0):
    if a <= 0 or t < t0 - 0.1:
        return
    pipe(cv, pts, 16, C_OIL, a=a * 0.95, prog=clamp(lin(t, t0 - 0.1, t0 + 0.5)), glass=True)
    flow(cv, pts, t, speed, spacing, C_OIL, r=r, a=a, t_start=t0)


def draw_circuit(cv, t, k):
    if k <= 0:
        return
    ke = 1.0
    a = k * ke
    cv.saveLayerAlpha(None, int(255 * clamp(a)))
    draw_block(cv, 1.0)
    # cam in the head (shaft + lobes turning at half crank speed)
    ca = crank_ang(t) / 2
    cam_k = appear(t, T_CAMS)
    cv.drawLine(190, CAM_Y + 18, 810, CAM_Y + 18, paint(mix(hx("#5d6879"), CYAN, 0.5 * cam_k), stroke=14))
    for i, x in enumerate(np.linspace(230, 770, 8)):
        an = ca + i * math.pi / 2
        lob = np.array([[x + 18 * math.cos(an + q) * (1.0 + 0.6 * max(0, math.cos(q))),
                         CAM_Y + 18 + 18 * math.sin(an + q) * (1.0 + 0.6 * max(0, math.cos(q)))]
                        for q in np.linspace(0, TAU, 28)])
        cv.drawPath(poly_path(lob), paint(hx("#9aa4b3")))
    # oil pool
    pool_k = appear(t, T_OILW)
    draw_oil_pool(cv, t, pool_k)
    hl_cr = win(t, T_HOLES - 0.1, T_ROD, 0.2, 0.3)
    holes_k = seg_k(t, T_HOLES)
    rod_k = seg_k(t, T_ROD - 0.2)
    draw_crank_train(cv, t, 1.0, hl_crank=hl_cr, hl_holes=holes_k, oil_k=rod_k)
    mains_k = seg_k(t, T_MAIN - 0.1)
    draw_main_caps(cv, 1.0, mains_k)
    # circuit
    draw_strainer(cv, appear(t, T_PICKUP))
    oil_flow(cv, t, P_PICK, T_SUCKS, seg_k(t, T_SUCKS))
    draw_pump(cv, t, max(appear(t, T_PUMP), 0.0), win(t, T_PUMP - 0.1, T_SUCKS, 0.2, 0.3))
    oil_flow(cv, t, P_TOFILT, T_PUSHES, seg_k(t, T_PUSHES))
    draw_filter(cv, appear(t, T_FILTER - 0.15), win(t, T_FILTER - 0.2, T_GAL + 0.4, 0.2, 0.3))
    oil_flow(cv, t, P_GAL, T_PASSAGE - 0.2, seg_k(t, T_PASSAGE - 0.2), speed=420)
    for i, p in enumerate(P_DROPS):
        oil_flow(cv, t, p, T_BRANCH + 0.12 * i, seg_k(t, T_BRANCH + 0.12 * i), speed=160, spacing=22, r=5)
    oil_flow(cv, t, P_RISER, T_ANOTHER, seg_k(t, T_ANOTHER), speed=520)
    dk = seg_k(t, T_DRAINS - 0.1)
    if dk > 0:
        for p, sd in ((P_DRAIN_F, 1), (P_DRAIN_R, 2)):
            flow(cv, p, t, 340, 70, C_OIL, r=5, a=dk * 0.9, t_start=T_DRAINS - 0.1, seed=sd)
        # drips off the crank
        for j, x in enumerate(CYL_X):
            ph = (t * 1.6 + j * 0.37) % 1.0
            if t > T_DRAINS:
                cv.drawCircle(x + 20, CY_AX + 40 + ph * (OIL_Y - CY_AX - 40), 5, paint(C_OIL, a=dk * (1 - ph)))
    cv.restore()

    # labels
    brand.label(cv, t, "OIL PAN", (700, 1235), (620, 1340), AMBER, T_PAN - 0.1, T_PUMP + 0.2)
    brand.label(cv, t, "PUMP", (PUMP_C[0], PUMP_C[1] + 30), (90, 1340), YEL, T_PUMP - 0.1, T_PICKUP)
    brand.label(cv, t, "PICKUP", (300, 1150), (360, 1340), AMBER, T_PICKUP - 0.1, T_FILTER)
    brand.label(cv, t, "FILTER", (FILT_C[0], FILT_C[1] - 70), (120, 470), YEL, T_FILTER - 0.15, T_BLOCK)
    brand.label(cv, t, "MAIN GALLERY", (600, GAL_Y), (560, 470), AMBER, T_PASSAGE - 0.1, T_BRANCH)
    brand.label(cv, t, "MAIN BEARINGS", (MAINS_X[3], CY_AX + 34), (520, 1340), AMBER, T_MAIN - 0.1, T_HOLES + 0.3)
    brand.label(cv, t, "CRANKSHAFT", (MAINS_X[1] + 50, CY_AX + 10), (90, 1340), CYAN, T_CRANKW - 0.1, T_ROD)
    brand.label(cv, t, "ROD BEARINGS", (CYL_X[2] + 30, CY_AX - 40), (560, 1340), AMBER, T_ROD - 0.1, T_ANOTHER)
    brand.label(cv, t, "CAMSHAFT", (500, CAM_Y + 18), (560, 470), CYAN, T_CAMS - 0.1, T_DRAINS + 0.2)
    pk = win(t, T_DRIVEN - 0.1, T_SUCKS + 0.2, 0.2, 0.3) * k
    if pk > 0:
        pill(cv, 540, 1410 - 60, "DRIVEN BY THE CRANK", font("inter_xb", 28), INK, border=YEL, a=pk, align="center",
             tracking=2, dot=YEL)
    dk2 = win(t, T_DRAINS - 0.1, T_RE + 0.2, 0.2, 0.3) * k
    if dk2 > 0:
        pill(cv, 540, 1350, "GRAVITY BRINGS IT HOME", font("inter_xb", 28), INK, border=AMBER, a=dk2, align="center",
             tracking=2, dot=AMBER)
    # gauge-ish readout: segments lit
    lit = sum(1 for tt in (T_PAN, T_SUCKS, T_PUSHES, T_PASSAGE, T_MAIN, T_ROD, T_CAMS) if t > tt)
    rk = k * win(t, T_PAN, T_RE + 0.2, 0.3, 0.3)
    if rk > 0:
        brand.readout(cv, rk, f"{lit}/7", "CIRCUIT FILLED", frac=lit / 7, bar_color=AMBER)


# ================================================================== BEARING (big cross-section)
BX, BY = 540.0, 880.0
R_OUT = 285.0         # shell outer
R_IN = 235.0          # shell bore
CLR = 50.0            # drawn radial clearance (hugely exaggerated)
R_J = R_IN - CLR


def p_film(phi, e):
    """Half-Sommerfeld long-bearing pressure (dimensionless), phi from the widest gap in the rotation direction."""
    s = np.sin(phi)
    p = e * s * (2 + e * np.cos(phi)) / ((2 + e * e) * (1 + e * np.cos(phi)) ** 2)
    return np.where((phi % TAU) < math.pi, np.maximum(p, 0), 0.0)


_PH = np.linspace(0, TAU, 721)


def _force_dir(e):
    p = p_film(_PH, e)
    # pressure acts on the journal surface pointing inward (toward journal centre): -radial
    fx = -np.trapezoid(p * np.cos(_PH), _PH)
    fy = -np.trapezoid(p * np.sin(_PH), _PH)
    return math.atan2(fy, fx)


def frame_rot(e):
    """Angle (math coords, y up) of the widest-gap direction so that the film force points straight up."""
    fd = _force_dir(e)                    # force direction in the 'phi frame'
    return math.pi / 2 - fd


E_FLOAT = 0.62


def ecc(t):
    """Eccentricity ratio over the bearing scenes (1 = touching)."""
    if t < T_SPIN_K:
        return 0.97
    if t < T_RES:
        return 0.97 - (0.97 - E_FLOAT) * ease(lin(t, T_BUILDS - 0.2, T_LIFTS + 0.3))
    if t < T_OUTRO:
        return E_FLOAT + (0.995 - E_FLOAT) * ease(lin(t, T_WITHOUT + 0.2, T_METAL))
    return 0.995 - (0.995 - E_FLOAT) * ease(lin(t, T_OUTRO, T_DOESNT + 0.3))


def press_k(t):
    """How much of the hydrodynamic pressure hill is shown (grows with spin, dies without supply)."""
    up = ease(lin(t, T_SQUEEZE - 0.3, T_BUILDS + 0.4))
    down = ease(lin(t, T_WITHOUT, T_COLLAPSE + 0.4)) * (1 - ease(lin(t, T_OUTRO, T_DOESNT + 0.3)))
    return up * (1 - down)


def spin_w(t):
    w = ease(lin(t, T_SPIN_K - 0.3, T_SPIN_K + 0.6))
    return w


_SPIN = None


def spin_ang(t):
    global _SPIN
    if _SPIN is None:
        ts = np.arange(T_RE - 1, T_TOTAL + 1, 1 / 60)
        w = np.array([spin_w(x) for x in ts]) * 2.2
        _SPIN = (ts, np.concatenate([[0], np.cumsum(w[1:]) / 60]))
    return float(np.interp(t, *_SPIN))


def geom(t):
    """Journal centre (screen) and frame rotation for the current state."""
    e = ecc(t)
    rot_float = frame_rot(E_FLOAT)
    # at rest the journal sits straight down (widest gap straight up)
    w = clamp((0.97 - e) / (0.97 - E_FLOAT)) if e < 0.97 else 0.0
    rot = math.pi / 2 + (rot_float - math.pi / 2) * w
    # journal centre is displaced toward the narrowest gap (= rot + pi), by e * CLR
    dx = e * CLR * math.cos(rot + math.pi)
    dy = e * CLR * math.sin(rot + math.pi)
    return e, rot, (BX + dx, BY - dy)


def m2s(ang, r, c=(BX, BY)):
    return (c[0] + r * math.cos(ang), c[1] - r * math.sin(ang))


def draw_bearing(cv, t, k, ke):
    if k <= 0:
        return
    a = k * ke
    e, rot, jc = geom(t)
    pk = press_k(t)
    contact = clamp((e - 0.95) / 0.04) * (1 if t > T_RE + 0.5 else 0)
    supply = 1 - ease(lin(t, T_WITHOUT - 0.2, T_WITHOUT + 0.4)) * (1 - ease(lin(t, T_OUTRO, T_DOESNT)))
    cv.saveLayerAlpha(None, int(255 * clamp(a)))
    # housing block around the shell
    hb = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(BX - 360, BY - 340, BX + 360, BY + 340), 40, 40)
    cv.drawRRect(hb, paint(hx("#14203a")))
    cv.drawRRect(hb, paint(CYAN, a=0.4, stroke=2.5))
    # pressure hill (polar plot outside the shell)
    if pk > 0.01:
        ph = np.linspace(0, math.pi, 120)
        pp = p_film(ph + 1e-4, e)
        pmax = pp.max() + 1e-9
        rr = R_OUT + 8 + 95 * pk * pp / pmax
        angs = rot + ph
        outer = np.array([m2s(an, r) for an, r in zip(angs, rr)])
        inner = np.array([m2s(an, R_OUT + 8) for an in angs[::-1]])
        poly = np.concatenate([outer, inner])
        cv.drawPath(poly_path(poly), paint(RED, a=0.35 * pk, blur=8))
        cv.drawPath(poly_path(poly), paint(mix(AMBER, RED, 0.6), a=0.55 * pk))
        cv.drawPath(poly_path(outer, close=False), paint(RED, a=pk, stroke=5))
        imax = int(np.argmax(pp))
        tip = outer[imax]
        cv.drawCircle(*tip, 9, paint(INK, a=pk))
    # shell
    cv.drawCircle(BX, BY, R_OUT, paint(hx("#5d6879")))
    cv.drawCircle(BX, BY, R_IN + 10, paint(C_SHELL))
    cv.drawCircle(BX, BY, R_OUT, paint(hx("#aab4c3"), stroke=3))
    # split line of the two shell halves
    cv.drawLine(BX - R_OUT, BY, BX - R_IN - 10, BY, paint(hx("#2a3140"), stroke=3))
    cv.drawLine(BX + R_IN + 10, BY, BX + R_OUT, BY, paint(hx("#2a3140"), stroke=3))
    # oil film: draw the bore filled with oil, coloured by local pressure in thin wedges
    cv.drawCircle(BX, BY, R_IN, paint(hx("#1a1206")))
    n = 180
    film_a = 0.25 + 0.75 * supply if t > T_RE else 1.0
    film_a *= (1 - 0.7 * contact)
    pos = np.linspace(0, 1, n + 1)
    a0s = -TAU * pos
    phis = (a0s - rot) % TAU
    pls = p_film(phis + 1e-4, max(e, 0.05))
    pls = pls / (pls.max() + 1e-9)
    cols = []
    for pl in pls:
        hot = clamp(pk * pl)
        c = mix(C_OIL_D, mix(C_OIL, RED, clamp(hot * 1.2 - 0.2)), 0.45 + 0.55 * clamp(hot + 0.3))
        cols.append(col(c, a=film_a))
    sp = skia.Paint(AntiAlias=True)
    sp.setShader(skia.GradientShader.MakeSweep(BX, BY, cols, list(pos)))
    cv.drawCircle(BX, BY, R_IN, sp)
    # oil feed hole at the top of the upper shell (fresh oil from the gallery)
    fx0, fy0 = BX, BY - R_OUT - 60
    pipe(cv, np.array([[fx0, fy0 - 40], [fx0, BY - R_IN + 4]]), 22, C_OIL, glass=True)
    flow(cv, np.array([[fx0, fy0 - 40], [fx0, BY - R_IN + 4]]), t, 240 * supply, 26, C_OIL, r=7, a=supply)
    # oil particles dragged around the film by the spinning journal
    ang = spin_ang(t)
    sw = spin_w(t)
    if sw > 0 and supply > 0.05:
        for j in range(36):
            th = (j * TAU / 36 + ang * 0.5) % TAU
            # mid-film radius around the eccentric journal
            phi = (th - rot) % TAU
            h = CLR * (1 + e * math.cos(phi))
            rr_ = R_IN - h / 2
            px, py = m2s(th, rr_)
            cv.drawCircle(px, py, 4.5, paint(hx("#ffe9b8"), a=0.85 * sw * supply))
    # journal (steel), rotating marks + oil hole
    jx, jy = jc
    cv.drawCircle(jx, jy, R_J, paint(hx("#b9c2cf")))
    jg = skia.Paint(AntiAlias=True)
    jg.setShader(skia.GradientShader.MakeRadial(skia.Point(jx - 60, jy - 70), R_J * 1.3,
                                                [col(hx("#e3e8f0")), col(hx("#7d8798"))]))
    cv.drawCircle(jx, jy, R_J, jg)
    cv.drawCircle(jx, jy, R_J, paint(hx("#4b5566"), stroke=3))
    for j in range(6):
        an = -ang + j * TAU / 6
        cv.drawLine(jx + 40 * math.cos(an), jy + 40 * math.sin(an), jx + (R_J - 24) * math.cos(an),
                    jy + (R_J - 24) * math.sin(an), paint(hx("#8f9aab"), stroke=4))
    cv.drawCircle(jx, jy, 40, paint(hx("#5d6879")))
    an = -ang
    cv.drawCircle(jx + (R_J - 40) * math.cos(an), jy + (R_J - 40) * math.sin(an), 13, paint(hx("#1a1206")))
    cv.drawCircle(jx + (R_J - 40) * math.cos(an), jy + (R_J - 40) * math.sin(an), 13, paint(C_OIL, stroke=3))
    # rotation arrow
    if sw > 0:
        arc = np.array([(jx + 120 * math.cos(-x), jy + 120 * math.sin(-x)) for x in
                        np.linspace(ang * 0.3 + 0.4, ang * 0.3 + 1.9, 30)])
        cv.drawPath(poly_path(arc, close=False), paint(YEL, a=sw, stroke=6, cap=skia.Paint.kRound_Cap))
        arrow_head(cv, arc, YEL, size=24, a=sw)
    # contact sparks + heat
    if contact > 0 and t > T_COLLAPSE:
        ca = rot + math.pi
        cx_, cy_ = m2s(ca, R_IN)
        hk = clamp(lin(t, T_METAL - 0.2, T_METAL + 0.4)) * (1 - ease(lin(t, T_OUTRO, T_DOESNT)))
        cv.drawCircle(cx_, cy_, 70, paint(RED, a=0.6 * hk, blur=26))
        rng = np.random.default_rng(int(t * 30))
        for _ in range(14):
            d = rng.uniform(-1.2, 1.2) + (ca + math.pi / 2)
            l_ = rng.uniform(20, 70)
            cv.drawLine(cx_, cy_, cx_ + l_ * math.cos(d), cy_ - l_ * math.sin(d), paint(YEL, a=hk, stroke=3))
    # load arrow (down, onto the journal)
    lk = win(t, T_HOLD - 0.2, T_RES, 0.3, 0.3)
    if lk > 0:
        hm = 1 + 0.35 * max(0.0, math.sin(TAU * 2.5 * (t - T_HAMMER))) * (1 if T_HAMMER < t < T_KEY + 0.5 else 0)
        y0 = jy - 60
        cv.drawLine(jx, y0 - 90 * hm, jx, y0, paint(RED, a=lk, stroke=14 * hm, cap=skia.Paint.kRound_Cap))
        arrow_head(cv, np.array([[jx, y0 - 90], [jx, y0 + 10]]), RED, size=34 * hm, a=lk)
        draw_text(cv, "LOAD", jx + 26, y0 - 60, font("inter_blk", 28), hx("#b01c1c"), a=lk, tracking=3)
    cv.restore()
    return e, rot, jc


def draw_bearing_scene(cv, t, k):
    if k <= 0:
        return
    ke = 1 - current.ending_k(t)
    out = draw_bearing(cv, t, k, ke)
    e, rot, jc = out
    kk = k * ke
    fresh_hide = win(t, T_FRESH - 0.2, T_WITHOUT, 0.2, 0.3)
    draw_text(cv, "ONE MAIN BEARING · GAP EXAGGERATED", 540, 470, font("inter_sb", 21), MUTED, a=kk * 0.9 * (1 - fresh_hide),
              align="center", tracking=3)
    # labels
    brand.label(cv, t, "BEARING SHELL", m2s(math.radians(150), R_OUT - 20), (70, 560), CYAN, T_RE - 0.05, T_LIQUID + 0.4)
    brand.label(cv, t, "JOURNAL", (jc[0] + 60, jc[1] + 60), (620, 1290), CYAN, T_RE - 0.05, T_HOLD)
    brand.label(cv, t, "OIL FILM", m2s(math.radians(20), R_IN - 6), (700, 560), AMBER, T_LIQUID - 0.3, T_HAMMER)
    gk = win(t, T_GAP - 0.1, T_SPIN_K, 0.2, 0.3)
    brand.label(cv, t, "THE GAP", m2s(math.radians(70), R_IN - CLR * 0.6), (640, 560), YEL, T_GAP - 0.1, T_SPIN_K)
    # gap readout
    if gk * kk > 0:
        brand.readout(cv, gk * kk, "0.03–0.06", "MM CLEARANCE (TYPICAL)")
    # narrow side highlight
    nk = win(t, T_NARROW - 0.2, T_SQUEEZE + 0.2, 0.2, 0.3) * kk
    if nk > 0:
        ang_n = rot + math.pi * 0.72
        for j in range(3):
            aa = ang_n - 0.22 * j
            p0 = m2s(aa + 0.18, R_IN - CLR * 0.5)
            p1 = m2s(aa, R_IN - CLR * 0.35)
            cv.drawLine(*p0, *p1, paint(YEL, a=nk, stroke=6, cap=skia.Paint.kRound_Cap))
        tag = m2s(rot + math.pi * 0.8, R_OUT + 70)
        pill(cv, min(860, max(220, tag[0])), min(1320, tag[1] + 30), "NARROW SIDE", font("inter_xb", 26), INK,
             border=YEL, a=nk, align="center", tracking=2, dot=YEL)
    # pressure label
    brand.stamp(cv, t, "PRESSURE BUILDS", T_PRESS - 0.1, dur=T_LIFTS - T_PRESS + 0.1, center=(540, 1330), color=RED)
    brand.stamp(cv, t, "IT FLOATS", T_FLOATS - 0.25, dur=T_RES - T_FLOATS + 0.6, center=(540, 1330), color=GREEN,
                bg=hx("#06281a"))
    # lift / film readout (top right)
    fk = win(t, T_SPIN_K, T_OUTRO + 0.3, 0.3, 0.3) * kk
    if fk > 0:
        film = 1 - e
        brand.readout(cv, fk, f"{int(round(film * 100))}%", "THINNEST FILM · OF GAP", frac=film / (1 - E_FLOAT + 0.05),
                      bar_color=GREEN if film > 0.2 else RED)
    # rehook question
    qk = win(t, T_RE + 0.05, T_KEY + 0.1, 0.25, 0.2) * k
    if qk > 0:
        draw_text(cv, "?", 880, 1330, font("inter_blk", 180), YEL, a=qk, align="center", glow=14)
    brand.stamp(cv, t, "HOLDING THE LOAD?", T_HAMMER - 0.2, dur=T_KEY - T_HAMMER + 0.3, center=(540, 1330),
                color=YEL, bg=hx("#2a2405"))
    # result: oil light, fresh oil
    rk = win(t, T_FRESH - 0.2, T_OUTRO + 0.2, 0.3, 0.3) * kk
    if rk > 0:
        on = clamp(lin(t, T_LIGHT - 0.1, T_LIGHT + 0.2))
        on *= 0.75 + 0.25 * math.sin(t * 14) if t > T_LIGHT else 1
        cv.saveLayerAlpha(None, int(255 * rk))
        brand.lamp(cv, 160, 330, "OIL", on, w=170, h=64)
        cv.restore()
        fresh = win(t, T_FRESH - 0.2, T_WITHOUT, 0.2, 0.3)
        if fresh > 0:
            pill(cv, 540, 470 + 0, "FRESH OIL IN", font("inter_xb", 26), INK, border=AMBER, a=fresh * kk,
                 align="center", tracking=2, dot=AMBER)
    brand.stamp(cv, t, "STOP NOW", T_STOP - 0.1, dur=T_WITHOUT - T_STOP + 0.2, center=(540, 1330))
    brand.stamp(cv, t, "METAL ON METAL", T_METAL - 0.1, dur=T_OUTRO - T_METAL + 0.1, center=(540, 1330))
    ok = win(t, T_DOESNT, T_END + 0.3, 0.3, 0.3) * kk
    if ok > 0:
        pill(cv, 540, 1330, "FLOATING ON OIL", font("inter_xb", 28), INK, border=GREEN, a=ok, align="center",
             tracking=2, dot=GREEN)


# ================================================================== header
def draw_header(cv, t):
    k = win(t, T_WHAT + 0.2, T_END, 0.3, 0.3)
    if k <= 0:
        return
    sec = [(T_WHAT, "OIL SYSTEM", AMBER), (T_PAN, "SUPPLY", AMBER), (T_PASSAGE, "MAIN GALLERY", AMBER),
           (T_HOLES, "CRANK + HEAD", CYAN), (T_DRAINS, "RETURN", AMBER), (T_RE, "THE BEARING", YEL),
           (T_SPIN_K, "OIL WEDGE", RED), (T_FLOATS, "FLOATING", GREEN), (T_WITHOUT, "NO OIL", RED),
           (T_OUTRO, "FLOATING", GREEN)]
    txt, c = "OIL SYSTEM", AMBER
    for ts, s, cc in sec:
        if t >= ts - 0.1:
            txt, c = s, cc
    brand.status_pill(cv, k, txt, c)
    if t < T_RE - 0.2:
        brand.note(cv, "ILLUSTRATION · ANIMATION SLOWED", 0.9 * k, dy=40)


# ================================================================== draw
def draw(cv, t):
    draw_hook(cv, t, scene_k(t, S_HOOK, 0.0, 0.35))
    draw_circuit(cv, t, scene_k(t, S_CIRC))
    draw_bearing_scene(cv, t, scene_k(t, S_BRG))
    draw_header(cv, t)


# ================================================================== sound (synthesized here; ElevenLabs paused)
SR = 48000
SFX_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sfx")


def _lp(x, fc):
    from scipy import signal
    b, a = signal.butter(2, fc / (SR / 2))
    return signal.lfilter(b, a, x)


def _bp(x, lo, hi):
    from scipy import signal
    b, a = signal.butter(2, [lo / (SR / 2), hi / (SR / 2)], btype="band")
    return signal.lfilter(b, a, x)


def _norm(x, pk=0.9):
    x = np.asarray(x, np.float64)
    x = x / (np.abs(x).max() + 1e-9) * pk
    n = int(0.03 * SR)
    x[:n] *= np.linspace(0, 1, n)
    x[-n:] *= np.linspace(1, 0, n)
    return x.astype(np.float32)


def _engine(dur, rpm, seed=7):
    """Inline-four cruise hum: two firing pulses per crank turn + road noise, low-passed."""
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    tt = np.arange(n) / SR
    fr = rpm * 2 / 60.0 * (1 + 0.01 * np.sin(tt * 1.7))
    ph = np.cumsum(np.full(n, 1.0) * fr) / SR
    frr = ph % 1.0
    idx = np.floor(ph).astype(int)
    amp = 0.85 + 0.15 * rng.standard_normal(idx.max() + 2)[idx]
    x = np.sin(np.pi * np.clip(frr / 0.6, 0, 1)) ** 2 * amp
    x = _lp(x, 600) * 1.2 + _lp(rng.standard_normal(n), 250) * 0.5
    x = x - _lp(x, 35)
    env = np.minimum(1, tt / 0.1) * np.minimum(1, (dur - tt) / 0.4)
    return _norm(np.tanh(1.3 * x) * env, 0.8)


def _flow(dur, seed=3):
    """Oil gurgle/flow: band-passed noise with slow bubbling modulation."""
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    tt = np.arange(n) / SR
    x = _bp(rng.standard_normal(n), 180, 1400)
    mod = 0.6 + 0.4 * np.abs(np.sin(TAU * 3.1 * tt + 2 * np.sin(TAU * 0.7 * tt)))
    env = np.minimum(1, tt / 0.3) * np.minimum(1, (dur - tt) / 0.6)
    return _norm(x * mod * env, 0.6)


def _grind(dur, seed=5):
    """Metal-on-metal: harsh band noise + inharmonic partials."""
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    tt = np.arange(n) / SR
    x = _bp(rng.standard_normal(n), 1500, 6000) * 0.8
    for f in (1870, 2930, 4410):
        x += 0.18 * np.sin(TAU * f * tt + 3 * np.sin(TAU * 13 * tt))
    env = np.minimum(1, tt / 0.05) * np.exp(-tt / (dur * 0.6))
    return _norm(x * env, 0.7)


def _make_sfx():
    import soundfile as sf
    os.makedirs(SFX_DIR, exist_ok=True)
    clips = {
        "cruise_hum": _engine(T_WHAT + 0.5, 3000, seed=3),
        "oil_flow": _flow(T_RE - T_PUMP + 0.3),
        "metal_grind": _grind(1.6),
    }
    for name, x in clips.items():
        sf.write(os.path.join(SFX_DIR, f"{name}.wav"), x, SR)


BEAT_ANCHOR = T_LIFTS
MUSIC_START = T_WHAT


def sound():
    _make_sfx()
    sfx = [(0.0, "cruise_hum", 0.5), (T_NEVER - 0.3, "whoosh_up", 0.35), (T_SO_H - 0.1, "impact", 0.4),
           (T_HOOK_OUT - 0.1, "whoosh_big", 0.4), (T_PUMP - 0.1, "oil_flow", 0.22), (T_PUMP, "clunk", 0.3),
           (T_PICKUP, "tick", 0.3), (T_FILTER - 0.1, "tick", 0.3), (T_PASSAGE - 0.1, "whoosh_up", 0.25),
           (T_MAIN, "tick", 0.3), (T_HOLES, "tick", 0.3), (T_ROD, "tick", 0.3), (T_CAMS, "tick", 0.3),
           (T_RE - 0.15, "whoosh_down", 0.3), (T_HAMMER - 0.05, "impact", 0.35), (T_GAP, "tick", 0.3),
           (T_SPIN_K - 0.2, "whoosh_up", 0.3), (T_PRESS - 0.1, "impact", 0.35), (T_FLOATS - 0.25, "impact", 0.4),
           (T_LIGHT - 0.1, "tick", 0.4), (T_STOP - 0.1, "impact", 0.35), (T_METAL - 0.1, "metal_grind", 0.4),
           (T_DOESNT, "whoosh_up", 0.3)]
    return {"build": (T_RE, T_LIFTS), "drop": (T_LIFTS, T_OUTRO - 0.05), "sfx": sfx, "music_gain": 0.55}
