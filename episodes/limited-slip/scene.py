"""How a limited slip differential actually works: visuals + sound plan. Cues tied to narration words via F(line, word).

Scenes
  HOOK   (hook)          REAR VIEW of a generic car (no badges) stuck on a snowy street at night. Right rear tyre on an
                         ice patch spins (tread lines scroll, snow spray), left tyre stands still, exhaust puffs.
                         Myth pill "IT SENDS POWER TO THE WHEEL WITH GRIP" -> crossed out on "can't".
                         On "can't even tell" the body x-rays: axle housing, axles and an OPEN diff in section.
  SECTION(what..ramps)   Flat rear section of the axle (oblique depth): case (cut in half, turned by the ring gear),
                         cross pin, two spider gears, two side gears, axles out to the tyres. Problem: equal TORQUE
                         bars, both limited by what the ice holds. Parts: camera zooms in, two clutch packs built plate
                         by plate behind the side gears (CYAN plates splined to the axle hub, STEEL plates tabbed to
                         the case), preload springs between the side gears push them out into the packs.
                         Kinematics: case speed = average of the two axles (open-diff rule, still true with plates).
                         Plate marks scroll at their own part's speed: equal speed = they move together, slip = they
                         slide past each other and glow (heat). Torque: slipping ice wheel = what the ice holds;
                         slower wheel = that + the clutch friction torque (research facts 6-8).
                         Result: zoom out, both axles converge, ground streaks scroll: the car pulls away.
                         Ramps: inset of a cross-pin end sitting in the V ramps of the two pressure rings; input
                         torque pushes the pin up the ramp faces and spreads the rings into the packs (more clamp).
  CATCH  (catch)         Top-down corner: intended line (dashed) vs the car running wide; the slower inside rear
                         wheel gets the long torque arrow -> UNDERSTEER.
Audio: 4-cylinder rev note, ice-spin whirr, plate friction hiss, rolling, synthesized here (ElevenLabs paused).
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
T_ICE_H = F("hook", "ice,")
T_NOWHERE = F("hook", "nowhere.")
T_EVERY = F("hook", "Everyone")
T_POWER = F("hook", "power")
T_GRIP1 = F("hook", "grip.", 0)
T_CANT = F("hook", "can't")
T_TELL = F("hook", "tell")
T_GRIP2 = F("hook", "grip.", 1)
T_WHAT = L("what")["start"]
T_PROB = L("problem")["start"]
T_OPEN = F("problem", "open")
T_SAME = F("problem", "same")
T_GOOD = F("problem", "good")
T_ICE_P = F("problem", "ice")
T_HOLD = F("problem", "hold.")
T_PARTS = L("parts")["start"]
T_CLUTCH = F("parts", "clutch")
T_STACK = F("parts", "stack")
T_PLATES = F("parts", "plates")
T_SIDE = F("parts", "side")
T_HALF = F("parts", "Half")
T_AXLE = F("parts", "axle,")
T_CASE = F("parts", "case,")
T_SPRINGS = F("parts", "springs")
T_SQUEEZE = F("parts", "squeeze")
T_RE = L("rehook")["start"]
T_SEE = F("rehook", "see")
T_PICK = F("rehook", "pick")
T_KEY = L("key")["start"]
T_DOESNT = F("key", "doesn't.")
T_FEELS = F("key", "feels")
T_SPINS = F("key", "spins")
T_FASTER = F("key", "faster")
T_CASE_K = F("key", "case,")
T_RUB = F("key", "rub")
T_FRICTION = F("key", "friction")
T_HANDS = F("key", "hands")
T_SLOWER_K = F("key", "slower")
T_RES = L("result")["start"]
T_GRIP_R = F("result", "grip.")
T_SO = F("result", "So")
T_PULLS = F("result", "pulls")
T_RAMPS_L = L("ramps")["start"]
T_RAMPS = F("ramps", "ramps")
T_SQZ_R = F("ramps", "squeeze")
T_STEP = F("ramps", "step")
T_GAS = F("ramps", "gas.")
T_MORE = F("ramps", "More", 0)
T_THROTTLE = F("ramps", "throttle,")
T_LOCK = L("ramps")["end"] - 0.35
T_CATCH = L("catch")["start"]
T_CORNER = F("catch", "corner,")
T_SLOWER_C = F("catch", "slower")
T_INSIDE = F("catch", "inside")
T_EXTRA = F("catch", "extra")
T_NOSE = F("catch", "nose")
T_PUSH = F("catch", "push")
T_OUTRO = L("outro")["start"]

S_HOOK = (0.0, T_WHAT + 0.9)
S_SEC = (T_CANT - 0.2, T_CATCH + 0.45)
S_CATCH = (T_CATCH - 0.1, T_END + 0.8)


def appear(t, t0, d=0.35):
    return eout(lin(t, t0 - 0.12, t0 + d))


C_STEEL = hx("#b3bccb")
C_CASE = hx("#7f8ea4")
C_GEAR = hx("#c3cbd7")
C_TYRE = hx("#16191f")
C_ICE = hx("#bfe8ff")
C_SNOW = hx("#c9d6e6")
C_FRIC = hx("#2f8fb8")          # friction plates (splined to the axle): cyan family
C_HEAT = hx("#ff8a2a")

# ================================================================== camera (world = rear section, px at scale 1)
TYRE_U, TYRE_HW, TYRE_R = 330.0, 44.0, 125.0


def cam(t):
    s = smooth(t, [(0, 1.0), (T_PARTS - 0.1, 1.0), (T_STACK + 0.3, 3.0), (T_FRICTION - 0.3, 3.0), (T_FRICTION + 0.5, 2.5),
                   (T_RES + 0.15, 2.5), (T_SO + 0.2, 1.05),
                   (T_RAMPS_L - 0.1, 1.05), (T_RAMPS + 0.2, 2.35)])
    cy = smooth(t, [(0, 880.0), (T_PARTS - 0.1, 880.0), (T_STACK + 0.3, 820.0), (T_FRICTION - 0.3, 820.0),
                    (T_FRICTION + 0.5, 790.0), (T_RES + 0.15, 790.0),
                    (T_SO + 0.2, 880.0), (T_RAMPS_L - 0.1, 880.0), (T_RAMPS + 0.2, 770.0)])
    return s, cy


def make_pj(t):
    s, cy = cam(t)
    return Proj(540.0, cy, s, dx=0.30, dy=-0.26)


def w2s(t, u, v):
    s, cy = cam(t)
    return (540.0 + s * u, cy + s * v)


# ================================================================== kinematics (rad/s on screen, slowed)
W0 = 2.4        # case speed while stuck (ice wheel at 2 x W0, other wheel stopped)
W1 = 1.7        # all three once the car is rolling


def speeds(t):
    """(left, right) axle speeds. Case = average (bevel-gear rule)."""
    k = ease(lin(t, T_SO - 0.1, T_PULLS + 0.5))
    wl = 0.0 + (W1 - 0.0) * k
    wr = 2 * W0 + (W1 - 2 * W0) * k
    end = ease(lin(t, T_CATCH - 0.2, T_CATCH + 0.4))
    wl *= 1 - end
    wr *= 1 - end
    if t < 0.25:
        wr *= eout(lin(t, 0.0, 0.25))
    return wl, wr


def _sim():
    ts = np.arange(0, T_TOTAL + 1.0, 1 / 120)
    wl = np.array([speeds(x)[0] for x in ts])
    wr = np.array([speeds(x)[1] for x in ts])
    def cum(w):
        return np.concatenate([[0], np.cumsum((w[1:] + w[:-1]) / 2 * np.diff(ts))])
    return ts, cum(wl), cum(wr)


_TS, _AL, _AR = _sim()


def kin(t):
    wl, wr = speeds(t)
    al = float(np.interp(t, _TS, _AL))
    ar = float(np.interp(t, _TS, _AR))
    return {"wL": wl, "wR": wr, "wC": (wl + wr) / 2, "aL": al, "aR": ar, "aC": (al + ar) / 2 + 0.3}


def plates_k(t):
    return appear(t, T_STACK, 0.9)


def preload_k(t):
    return appear(t, T_SQUEEZE, 0.5)


def throttle(t):
    return smooth(t, [(0, 0.2), (T_STEP - 0.1, 0.2), (T_GAS + 0.2, 0.6), (T_MORE, 0.6), (T_THROTTLE + 0.4, 1.0),
                      (T_CATCH - 0.3, 1.0), (T_CATCH, 0.3)])


def torques(t):
    """Illustrative torque units. ICE = what the ice can hold (1.0). Clutch torque goes to the slower wheel."""
    T_ice = 1.0
    clutch = 3.2 * appear(t, T_HANDS, 0.9)
    return T_ice + clutch, T_ice, clutch


# ================================================================== HOOK: rear view on a snowy street
_rng = np.random.default_rng(21)
SNOW = _rng.random((140, 4))
SPRAY = _rng.random((60, 4))


def draw_street(cv, t, a):
    if a <= 0:
        return
    cv.saveLayerAlpha(None, int(255 * a))
    p = skia.Paint()
    p.setShader(lin_grad((0, 150), (0, 1005), [hx("#060a14"), hx("#101a2e"), hx("#1c2840")], [0, 0.6, 1]))
    cv.drawRect(skia.Rect.MakeLTRB(0, 0, W, 1005), p)
    # buildings far away with a few warm windows
    rng = np.random.default_rng(4)
    x = -20
    while x < W:
        w = 90 + rng.random() * 110
        h = 180 + rng.random() * 230
        cv.drawRect(skia.Rect.MakeLTRB(x, 760 - h, x + w, 1005), paint(hx("#0a101c")))
        for _ in range(int(w * h / 5000)):
            wx = x + 10 + rng.random() * (w - 26)
            wy = 760 - h + 14 + rng.random() * (h - 40)
            if rng.random() < 0.45:
                cv.drawRect(skia.Rect.MakeXYWH(wx, wy, 12, 16), paint(hx("#ffcf8a"), a=0.35 + 0.3 * rng.random()))
        x += w + 8
    for lx in (120, 960):
        cv.drawRect(skia.Rect.MakeXYWH(lx - 4, 560, 8, 445), paint(hx("#2b3446")))
        look.bloom(cv, lx, 560, 12, hx("#ffd99a"), a=0.85)
        cv.drawCircle(lx, 900, 180, paint(hx("#ffd99a"), a=0.05, blur=60))
    # snowy ground
    g = skia.Paint()
    g.setShader(lin_grad((0, 1005), (0, 1500), [hx("#5d6b80"), hx("#2a3446"), hx("#121924")]))
    cv.drawRect(skia.Rect.MakeLTRB(0, 1005, W, 1600), g)
    cv.restore()


def draw_ground(cv, t, a, roll=0.0):
    """Ground plane under the tyres (also used in the section view): dry left, ice right, streaks scroll when moving."""
    if a <= 0:
        return
    s, cy = cam(t)
    yg = cy + s * TYRE_R
    if yg > 1500:
        return
    cv.saveLayerAlpha(None, int(255 * a))
    cv.drawLine(0, yg, W, yg, paint(hx("#6d7c92"), a=0.8, stroke=3))
    # ice patch under the right tyre
    ix0, _ = w2s(t, TYRE_U - 120, 0)
    ix1, _ = w2s(t, TYRE_U + 130, 0)
    cv.drawOval(skia.Rect.MakeLTRB(ix0, yg - 10 * s, ix1, yg + 46 * s), paint(C_ICE, a=0.45))
    cv.drawOval(skia.Rect.MakeLTRB(ix0, yg - 10 * s, ix1, yg + 46 * s), paint(hx("#ffffff"), a=0.7, stroke=2))
    cv.drawOval(skia.Rect.MakeLTRB(ix0 + 40 * s, yg + 2 * s, ix0 + 110 * s, yg + 14 * s), paint(hx("#ffffff"), a=0.5,
                                                                                              blur=4))
    # streaks (ground moving toward us when the car rolls away)
    for i in range(10):
        ph = (i / 10 + roll * 0.18) % 1.0
        yy = yg + 12 + ph ** 1.6 * 380
        ww = 30 + 200 * ph
        for xx in (w2s(t, -TYRE_U, 0)[0], w2s(t, TYRE_U, 0)[0]):
            cv.drawLine(xx - ww / 2, yy, xx + ww / 2, yy, paint(hx("#9fb0c8"), a=0.18 * (1 - ph) * clamp(roll * 3),
                                                               stroke=2 + 3 * ph))
    cv.restore()


def tyre_rear(cv, t, side, ang, a, glow=0.0):
    """Tyre seen from behind: tread lines across the width at v = R cos(theta), front half only."""
    if a <= 0:
        return
    cx, cy0 = w2s(t, side * TYRE_U, 0)
    s, _ = cam(t)
    hw, r = TYRE_HW * s, TYRE_R * s
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(cx - hw, cy0 - r, cx + hw, cy0 + r), 18 * s, 18 * s)
    cv.saveLayerAlpha(None, int(255 * a))
    cv.drawRRect(rr, paint(C_TYRE))
    for i in range(18):
        th = ang + i * TAU / 18
        sn = math.sin(th)
        if sn <= 0:
            continue
        y = cy0 + r * 0.97 * math.cos(th)
        cv.drawLine(cx - hw + 5 * s, y, cx + hw - 5 * s, y, paint(hx("#4a5262"), a=0.35 + 0.65 * sn, stroke=2.6 * s))
    cv.drawRRect(rr, paint(hx("#3a4252"), stroke=2.0 * s))
    # rim edge on the inner side
    if glow > 0:
        cv.drawRRect(rr, paint(C_ICE, a=0.5 * glow, stroke=6 * s, blur=6 * s))
    cv.restore()


def spray(cv, t, a):
    """Snow + ice spray thrown back toward the camera by the spinning tyre."""
    if a <= 0:
        return
    cx, cy0 = w2s(t, TYRE_U, 0)
    s, _ = cam(t)
    yb = cy0 + TYRE_R * s
    for i, (p0, p1, p2, p3) in enumerate(SPRAY):
        life = 0.55 + 0.4 * p0
        age = (t * 1.0 + p1 * life) % life
        k = age / life
        dx = (p2 - 0.5) * 520 * k
        dy = -40 * k + 520 * k * k * (0.4 + p3)
        r = (3 + 7 * p3) * (0.6 + 1.6 * k)
        cv.drawCircle(cx + dx, yb - 18 + dy, r, paint(C_SNOW, a=a * 0.8 * (1 - k)))


def snowfall(cv, t, a):
    if a <= 0:
        return
    for (p0, p1, p2, p3) in SNOW:
        y = (p1 * 1500 + t * (40 + 50 * p2)) % 1500
        x = p0 * W + 18 * math.sin(t * 0.8 + p3 * 6)
        cv.drawCircle(x, y, 1.5 + 2.5 * p2, paint(hx("#e8f0ff"), a=a * (0.3 + 0.5 * p3)))


def car_body(cv, t, xray, a):
    """Generic rear of a hatchback/sedan (no badges). xray 0 = solid, 1 = outline only."""
    if a <= 0:
        return
    jit = 2.0 * math.sin(t * 37) * (1 - ease(lin(t, T_SO, T_PULLS)))   # shudders while stuck
    pj = lambda u, v: w2s(t, u + jit, v)
    def poly(pts):
        return np.array([pj(u, v) for u, v in pts])
    body = poly([(-402, 22), (-408, -60), (-398, -150), (-362, -192), (362, -192), (398, -150), (408, -60), (402, 22),
                 (TYRE_U + TYRE_HW + 6, 22), (TYRE_U + TYRE_HW + 2, -20), (TYRE_U - TYRE_HW - 2, -20),
                 (TYRE_U - TYRE_HW - 6, 22), (-TYRE_U + TYRE_HW + 6, 22), (-TYRE_U + TYRE_HW + 2, -20),
                 (-TYRE_U - TYRE_HW - 2, -20), (-TYRE_U - TYRE_HW - 6, 22)])
    cabin = poly([(-302, -190), (-252, -322), (252, -322), (302, -190)])
    win_ = poly([(-266, -206), (-228, -306), (228, -306), (266, -206)])
    solid = 1 - xray
    cv.saveLayerAlpha(None, int(255 * a))
    if solid > 0:
        p = skia.Paint(AntiAlias=True)
        p.setShader(lin_grad(tuple(body[2]), tuple(body[0]), [hx("#35506b"), hx("#1c2d40")]))
        p.setAlphaf(solid)
        cv.drawPath(poly_path(cabin), paint(hx("#2a4058"), a=solid))
        cv.drawPath(poly_path(body), p)
        gp = skia.Paint(AntiAlias=True)
        gp.setShader(lin_grad(tuple(win_[1]), tuple(win_[0]), [hx("#6f95c4"), hx("#101a2b")]))
        gp.setAlphaf(solid)
        cv.drawPath(poly_path(win_), gp)
        bump = poly([(-404, -42), (404, -42), (402, 22), (-402, 22)])
        cv.drawPath(poly_path(bump), paint(hx("#121a26"), a=solid))
        plate = poly([(-72, -100), (72, -100), (72, -58), (-72, -58)])
        cv.drawPath(poly_path(plate), paint(hx("#d9dde4"), a=solid))
        cv.drawPath(poly_path(plate), paint(hx("#5a6474"), a=solid, stroke=2))
        # exhaust
        ex, ey = pj(-250, 30)
        cv.drawCircle(ex, ey, 13 * cam(t)[0], paint(hx("#3a4252"), a=solid))
        cv.drawCircle(ex, ey, 8 * cam(t)[0], paint(hx("#07090d"), a=solid))
    # tail lights (glow stays a little in x-ray)
    for sg in (-1, 1):
        tl_ = poly([(sg * 252, -152), (sg * 388, -150), (sg * 384, -120), (sg * 256, -122)])
        cv.drawPath(poly_path(tl_), paint(RED, a=0.35 + 0.65 * solid))
        c = tl_.mean(0)
        cv.drawCircle(*c, 70, paint(RED, a=0.25 * solid, blur=30))
    edge = mix(hx("#7fb0d6"), CYAN, xray)
    cv.drawPath(poly_path(body), paint(edge, a=0.5 + 0.2 * xray, stroke=2))
    cv.drawPath(poly_path(cabin), paint(edge, a=0.45 + 0.2 * xray, stroke=2))
    cv.restore()


def draw_hook(cv, t, k):
    if k <= 0:
        return
    xray = ease(lin(t, T_CANT - 0.2, T_GRIP2))
    street = 1 - ease(lin(t, T_CANT, T_WHAT + 0.6))
    draw_street(cv, t, k * street)
    snowfall(cv, t, k * street)
    kn = kin(t)
    # exhaust puffs while revving
    s, _ = cam(t)
    ex, ey = w2s(t, -250, 30)
    for j in range(6):
        age = (t * 1.6 + j / 6) % 1.0
        look.puff(cv, ex - 10, ey + 10, age * 0.9, life=0.9, size=26, a=0.45 * k * street, drift=(-90, 60))
    # tyres are drawn by the section too; in the hook the body sits over them
    if t < S_SEC[0] + 0.3:
        tyre_rear(cv, t, -1, kn["aL"], k)
        tyre_rear(cv, t, +1, kn["aR"], k, glow=0.4)
    spray(cv, t, k * (1 - ease(lin(t, T_SO, T_PULLS))))
    car_body(cv, t, xray, k * (1 - ease(lin(t, T_WHAT + 0.2, T_WHAT + 0.9))))
    # myth
    mk = win(t, T_EVERY - 0.1, T_WHAT + 0.3, 0.3, 0.3) * k
    if mk > 0:
        y = 1150
        pill(cv, 540, y, "“IT SENDS POWER TO THE WHEEL WITH GRIP”", font("inter_xb", 29), INK, border=YEL, a=mk,
             align="center", tracking=1)
        xk = eout(lin(t, T_CANT - 0.1, T_CANT + 0.3))
        if xk > 0:
            w = 860
            cv.drawLine(540 - w / 2, y, 540 - w / 2 + w * xk, y, paint(RED, a=mk, stroke=6, cap=skia.Paint.kRound_Cap))
    brand.stamp(cv, t, "STUCK", T_NOWHERE - 0.1, dur=T_EVERY - T_NOWHERE, center=(540, 1150), color=CYAN,
                bg=hx("#06202a"))
    brand.stamp(cv, t, "IT CAN'T TELL", T_TELL - 0.1, dur=T_WHAT - T_TELL + 0.4, center=(540, 1290))
    # wheel tags
    lk = win(t, T_ICE_H, T_CANT, 0.3, 0.3) * k
    if lk > 0:
        x, y = w2s(t, TYRE_U, TYRE_R + 60)
        pill(cv, x - 40, y + 20, "ICE · SPINNING", font("inter_xb", 25), INK, border=C_ICE, a=lk, align="center",
             tracking=2, dot=C_ICE)
        x, y = w2s(t, -TYRE_U, TYRE_R + 60)
        pill(cv, x + 40, y + 20, "DRY · STOPPED", font("inter_xb", 25), INK, border=MUTED, a=lk, align="center",
             tracking=2, dot=MUTED)


# ================================================================== SECTION (rear view, oblique depth)
D = 26.0   # slab depth (world units) for the oblique look


def slab(cv, pj, prof, base, a, rim=None, glow=0.0, z0=0.0, z1=D):
    if a <= 0:
        return
    extrude(cv, pj, np.array(prof, float), z0, z1, base, alpha=a, rim=rim, rim_w=1.6, rim_glow=glow)


def mirror_v(prof):
    return [(u, -v) for (u, v) in reversed(prof)]


CASE_TOP = [(-92, -7), (-92, -18), (-78, -18), (-78, -66), (78, -66), (78, -18), (92, -18), (92, -7), (66, -7),
            (66, -52), (-66, -52), (-66, -7)]
RING_TOP = [(-100, -60), (-80, -60), (-80, -104), (-90, -112), (-106, -108), (-108, -96)]
SIDE_L = [(-44, -30), (-30, -30), (-18, -15), (-18, 15), (-30, 30), (-44, 30)]
HUB_L = [(-66, -12), (-44, -12), (-44, 12), (-66, 12)]
SPI_TOP = [(-16, -50), (16, -50), (11, -27), (-11, -27)]
PACK_U0, PACK_U1 = 45.0, 65.0
N_PL = 7          # plates per pack: even index = splined to the axle (cyan), odd = tabbed to the case (steel)


def plate_u(i, side, gap=0.0):
    """Centre u of plate i in a pack (side -1 left, +1 right). gap 0..1 = preload/clamp closing the clearances."""
    pitch = (PACK_U1 - PACK_U0) / N_PL
    span = pitch * (1 - 0.18 * gap)
    u = PACK_U0 + 0.5 * pitch + i * span + (PACK_U1 - PACK_U0 - N_PL * span) * 1.0
    return side * u


def draw_pack(cv, t, pj, side, a, kn, hl_ax, hl_case, heat, clamp_k):
    if a <= 0:
        return
    th = 1.9
    for i in range(N_PL):
        ai = a * eout(lin(t, T_STACK - 0.1 + 0.09 * i, T_STACK + 0.25 + 0.09 * i))
        if ai <= 0:
            continue
        u = plate_u(i, side, clamp_k)
        if i % 2 == 0:
            prof_t = [(u - th, -40), (u + th, -40), (u + th, -12), (u - th, -12)]
            base = mix(C_FRIC, CYAN, 0.25 + 0.6 * hl_ax)
            rim = CYAN if hl_ax > 0.05 else None
        else:
            prof_t = [(u - th, -51.5), (u + th, -51.5), (u + th, -17), (u - th, -17)]
            base = mix(C_STEEL, hx("#ffffff"), 0.5 * hl_case)
            rim = YEL if hl_case > 0.05 else None
        for pr in (prof_t, mirror_v(prof_t)):
            slab(cv, pj, pr, base, ai, rim=rim, glow=max(hl_ax if i % 2 == 0 else hl_case, 0))
        # moving marks: dots scroll along the plate at the speed of what it is locked to
        w = kn["aL"] if side < 0 else kn["aR"]
        if i % 2 == 1:
            w = kn["aC"]
        vr = (-40, -12) if i % 2 == 0 else (-50, -17)
        for j in range(3):
            ph = (w * 0.16 + j / 3) % 1.0
            for sg in (1, -1):
                v = sg * (vr[0] + (vr[1] - vr[0]) * ph)
                q = pj(u, v, 0)
                cv.drawCircle(*q, 1.3 * pj.s, paint(YEL if i % 2 == 0 else hx("#2a3140"), a=ai * 0.95))
    # heat between the plates when they slip
    if heat > 0.01:
        for sg in (1, -1):
            c0 = pj(side * (PACK_U0 + PACK_U1) / 2, sg * 30, D / 2)
            cv.drawCircle(*c0, 26 * pj.s, paint(C_HEAT, a=0.45 * heat * a, blur=12 * pj.s))
            fl = 0.5 + 0.5 * math.sin(t * 23 + sg)
            cv.drawCircle(*c0, 12 * pj.s, paint(hx("#ffd28a"), a=0.35 * heat * a * fl, blur=6 * pj.s))


def draw_springs(cv, t, pj, a, comp):
    if a <= 0:
        return
    for sg in (-1, 1):
        v = sg * 20.0
        u0, u1 = -17.5, 17.5
        n = 9
        pts = [pj(u0, v, D * 0.5)]
        for i in range(1, 2 * n):
            u = u0 + (u1 - u0) * i / (2 * n)
            pts.append(pj(u, v + (4.5 if i % 2 else -4.5), D * 0.5))
        pts.append(pj(u1, v, D * 0.5))
        cv.drawPath(poly_path(np.array(pts), close=False), paint(mix(GREEN, YEL, 0.3), a=a, stroke=1.6 * pj.s,
                                                                join=skia.Paint.kRound_Join))


def arrow(cv, p0, p1, c, a, w=6, head=18):
    if a <= 0:
        return
    p0, p1 = np.array(p0, float), np.array(p1, float)
    d = p1 - p0
    ln = np.linalg.norm(d) + 1e-9
    u = d / ln
    n = np.array([-u[1], u[0]])
    cv.drawLine(*p0, *(p1 - u * head * 0.6), paint(c, a=a, stroke=w, cap=skia.Paint.kRound_Cap))
    tri = np.array([p1, p1 - u * head + n * head * 0.6, p1 - u * head - n * head * 0.6])
    cv.drawPath(poly_path(tri), paint(c, a=a))


def speed_tiles(cv, t, k, kn):
    if k <= 0:
        return
    items = [("LEFT WHEEL", kn["wL"], kn["aL"], CYAN, 110), ("CASE", kn["wC"], kn["aC"], YEL, 410),
             ("RIGHT WHEEL", kn["wR"], kn["aR"], RED, 680)]
    draw_text(cv, "SPEED, % OF CASE", 70, 318, font("inter_sb", 19), MUTED, a=k, tracking=3)
    for name, w, ang, c, x in items:
        y = 395
        cv.drawCircle(x, y, 38, paint(hx("#0b111c"), a=0.9 * k))
        cv.drawCircle(x, y, 38, paint(c, a=k, stroke=3))
        for j in range(4):
            th = ang + j * TAU / 4
            cv.drawLine(x, y, x + 31 * math.cos(th), y + 31 * math.sin(th), paint(c, a=0.8 * k, stroke=4))
        cv.drawCircle(x + 31 * math.cos(ang), y + 31 * math.sin(ang), 6, paint(YEL, a=k))
        pct = 100.0 * w / max(1e-6, kn["wC"]) if kn["wC"] > 1e-3 else 0.0
        tx = x + 52
        draw_text(cv, name, tx, y - 8, font("inter_xb", 19), c, a=k, tracking=2)
        draw_text(cv, f"{int(round(pct))}%", tx, y + 32, font("inter_blk", 38), INK, a=k)


def torque_bars(cv, t, k):
    if k <= 0:
        return
    TL, TR, cl = torques(t)
    vmax = 4.8
    y0 = 1245
    draw_text(cv, "TORQUE AT EACH WHEEL", 70, y0 - 50, font("inter_sb", 20), MUTED, a=k, tracking=3)
    x0, x1 = 230, 800
    for i, (name, val, c) in enumerate((("LEFT", TL, CYAN), ("RIGHT", TR, RED))):
        y = y0 + i * 72
        draw_text(cv, name, 70, y + 9, font("inter_xb", 23), c, a=k, tracking=2)
        cv.drawLine(x0, y, x1, y, paint(hx("#263043"), a=k, stroke=18, cap=skia.Paint.kRound_Cap))
        ice_x = x0 + (x1 - x0) * clamp(1.0 / vmax)
        cv.drawLine(x0, y, ice_x, y, paint(c, a=k, stroke=18, cap=skia.Paint.kRound_Cap))
        if name == "LEFT" and val > 1.02:
            xe = x0 + (x1 - x0) * clamp(val / vmax)
            cv.drawLine(ice_x, y, xe, y, paint(AMBER, a=k, stroke=18, cap=skia.Paint.kRound_Cap))
            cv.drawLine(ice_x, y, xe, y, paint(AMBER, a=0.5 * k, stroke=28, blur=8))
        draw_text(cv, f"{val:.1f}", 935, y + 15, font("inter_blk", 40), INK, a=k, align="right")
    # ice limit marker
    ice_x = x0 + (x1 - x0) * (1.0 / vmax)
    cv.drawLine(ice_x, y0 - 26, ice_x, y0 + 98, paint(C_ICE, a=k, stroke=3))
    draw_text(cv, "ICE LIMIT", ice_x + 10, y0 - 22, font("inter_xb", 18), C_ICE, a=k, tracking=2)
    ck = clamp(cl / 3.0) * k
    if ck > 0:
        draw_text(cv, "+ CLUTCH FRICTION", 520, y0 - 22, font("inter_xb", 18), AMBER, a=ck, tracking=2)


def ramp_inset(cv, t, k):
    """Unrolled ramp: axial direction across, circumferential up. Torque pushes the cross-pin end up the V ramps of the
    two pressure rings and spreads them apart into the clutch packs (45-degree ramps: spread = 2 x lift)."""
    if k <= 0:
        return
    rect = skia.Rect.MakeLTRB(80, 1040, 940, 1392)
    rr = skia.RRect.MakeRectXY(rect, 26, 26)
    cv.saveLayerAlpha(None, int(255 * k))
    cv.drawRRect(rr, paint(hx("#07101a"), a=0.94))
    cv.drawRRect(rr, paint(hx("#2a4a5f"), stroke=2.5))
    draw_text(cv, "INSIDE THE CASE · UNROLLED", 110, 1080, font("inter_sb", 19), MUTED, tracking=3)
    th = throttle(t)
    lift = 26 * clamp((th - 0.2) / 0.8)
    spread = 2 * lift
    cx, cy = 510, 1250 + 0
    py = cy - lift
    gap0 = 8
    # rings: left ring right edge has a V notch centred on cy; right ring mirrored
    def ring(side):
        e = side * (gap0 + spread / 2)          # ring edge u offset from cx
        ux = cx + e
        far = cx + side * 190
        dep = 46                                  # notch depth (45 deg flanks)
        pts = [(ux, cy - 92), (ux, cy - dep), (ux + side * dep, cy), (ux, cy + dep), (ux, cy + 92),
               (far, cy + 92), (far, cy - 92)]
        return np.array(pts)
    for side in (-1, 1):
        r = ring(side)
        cv.drawPath(poly_path(r), paint(hx("#6f7f96")))
        cv.drawPath(poly_path(r), paint(hx("#c9d4e2"), stroke=2.5))
        # clutch pack beyond the ring
        e = cx + side * (gap0 + spread / 2 + 190)
        for j in range(5):
            ux = e + side * (8 + j * (15 - 4 * th))
            c = C_FRIC if j % 2 == 0 else C_STEEL
            cv.drawRect(skia.Rect.MakeLTRB(ux - 4, cy - 80, ux + 4, cy + 80), paint(c))
        wall = cx + side * 330
        cv.drawRect(skia.Rect.MakeLTRB(min(wall, wall + side * 30), cy - 100, max(wall, wall + side * 30), cy + 100),
                    paint(hx("#3c4a5e")))
        # clamp arrows
        ca = clamp((th - 0.25) / 0.5)
        arrow(cv, (cx + side * (gap0 + spread / 2 + 60), cy + 112), (cx + side * (gap0 + spread / 2 + 150), cy + 112),
              RED, ca, w=7, head=20)
    # pin end (r = 46 / sqrt2 touches the 45-degree flanks)
    pr = 46 / math.sqrt(2) + gap0 / math.sqrt(2)
    cv.drawCircle(cx, py, pr, paint(hx("#d7dde6")))
    cv.drawCircle(cx, py, pr, paint(YEL, stroke=3))
    arrow(cv, (cx, py + pr + 70), (cx, py + pr + 8), AMBER, clamp(th * 1.3), w=8, head=22)
    draw_text(cv, "TORQUE", cx + 18, py + pr + 66, font("inter_xb", 20), AMBER, tracking=2)
    draw_text(cv, "CROSS PIN", cx, cy - 106, font("inter_xb", 21), YEL, align="center", tracking=2)
    draw_text(cv, "RAMP", cx - 120, cy - 106, font("inter_xb", 21), INK, align="center", tracking=2)
    draw_text(cv, "RAMP", cx + 120, cy - 106, font("inter_xb", 21), INK, align="center", tracking=2)
    draw_text(cv, "PLATES", cx - 262, cy - 106, font("inter_xb", 20), C_FRIC, align="center", tracking=2)
    draw_text(cv, "PLATES", cx + 262, cy - 106, font("inter_xb", 20), C_FRIC, align="center", tracking=2)
    cv.restore()


def draw_section(cv, t, k):
    if k <= 0:
        return
    pj = make_pj(t)
    kn = kin(t)
    s, cy = cam(t)
    pk = plates_k(t)
    pre = preload_k(t)
    th = throttle(t)
    ramp_on = win(t, T_RAMPS_L - 0.2, T_CATCH + 0.2, 0.3, 0.3)
    clamp_k = clamp(0.35 * pre + 0.65 * ramp_on * clamp((th - 0.2) / 0.8))
    # open diff only in the hook -> section look
    sk = k
    cv.saveLayerAlpha(None, int(255 * sk))
    draw_ground(cv, t, 1.0, roll=float(np.interp(t, _TS, _AL)) if t > T_SO else 0.0)
    car_body(cv, t, 1.0, 0.55 * win(t, T_RES - 0.1, T_RAMPS_L + 0.3, 0.4, 0.4))
    # tyres
    tyre_rear(cv, t, -1, kn["aL"], 1.0)
    tyre_rear(cv, t, +1, kn["aR"], 1.0, glow=0.4 * (1 - ease(lin(t, T_SO, T_PULLS))))
    # axle housing tubes (ghost) and axles
    for sg in (-1, 1):
        a0, a1 = sg * 92, sg * (TYRE_U - TYRE_HW)
        tube = [(min(a0, a1), -14), (max(a0, a1), -14), (max(a0, a1), 14), (min(a0, a1), 14)]
        cv.drawPath(poly_path(np.array([pj(u, v, 0) for u, v in tube])), paint(hx("#4f6f8f"), a=0.25))
        cv.drawPath(poly_path(np.array([pj(u, v, 0) for u, v in tube])), paint(hx("#6f8fb0"), a=0.5, stroke=1.2 * s))
        ax = [(min(sg * 20, sg * (TYRE_U - 10)), -6), (max(sg * 20, sg * (TYRE_U - 10)), -6),
              (max(sg * 20, sg * (TYRE_U - 10)), 6), (min(sg * 20, sg * (TYRE_U - 10)), 6)]
        hl = win(t, T_AXLE - 0.1, T_CASE, 0.2, 0.3)
        slab(cv, pj, ax, mix(C_STEEL, CYAN, 0.6 * hl), 1.0, z0=D * 0.3, z1=D * 0.7)
        # axle marks scroll with the axle
        w = kn["aL"] if sg < 0 else kn["aR"]
        for j in range(4):
            ph = (w * 0.16 + j / 4) % 1.0
            v = -6 + 12 * ph
            q0, q1 = pj(sg * 100, v, D * 0.3), pj(sg * (TYRE_U - 60), v, D * 0.3)
            if abs(v) < 5.5:
                cv.drawLine(*q0, *q1, paint(hx("#5a6474"), a=0.5, stroke=0.8 * s))
    # ring gear (bolted to the case flange) + case
    hl_case = win(t, T_CASE - 0.1, T_SPRINGS, 0.2, 0.3)
    case_c = mix(C_CASE, hx("#d6dde8"), 0.5 * hl_case)
    for pr in (RING_TOP, mirror_v(RING_TOP)):
        slab(cv, pj, pr, hx("#9aa4b3"), 1.0)
    # ring teeth marks (scroll with the case)
    for j in range(6):
        ph = (kn["aC"] * 0.16 + j / 6) % 1.0
        for sg in (1, -1):
            v = sg * (62 + 44 * ph)
            q0, q1 = pj(-108, v, 0), pj(-100, v - sg * 3, 0)
            cv.drawLine(*q0, *q1, paint(hx("#3a4456"), a=0.9, stroke=1.4 * s))
    for pr in (CASE_TOP, mirror_v(CASE_TOP)):
        slab(cv, pj, pr, case_c, 1.0, rim=YEL if hl_case > 0.05 else None, glow=hl_case)
    # case marks on the outer walls
    for j in range(5):
        ph = (kn["aC"] * 0.16 + j / 5) % 1.0
        for sg in (1, -1):
            v = sg * (54 + 12 * ph)
            q0, q1 = pj(-60, v, 0), pj(60, v, 0)
            cv.drawLine(*q0, *q1, paint(hx("#4a5568"), a=0.5 * math.sin(math.pi * ph), stroke=1.1 * s))
    # side gears + hubs
    hl_side = win(t, T_SIDE - 0.1, T_HALF, 0.2, 0.3)
    for sg in (-1, 1):
        side = [(sg * u, v) for (u, v) in SIDE_L]
        hub = [(sg * u, v) for (u, v) in HUB_L]
        if sg > 0:
            side = side[::-1]
            hub = hub[::-1]
        slab(cv, pj, hub, mix(C_GEAR, CYAN, 0.4 * hl_side), pk)
        slab(cv, pj, side, mix(C_GEAR, CYAN, 0.4 * hl_side), 1.0, rim=CYAN if hl_side > 0.05 else None, glow=hl_side)
        # side gear outward push under preload
        pa = win(t, T_SQUEEZE - 0.1, T_RE + 0.2, 0.2, 0.3)
        if pa > 0:
            p0 = pj(sg * 24, -38, 0)
            p1 = pj(sg * 44, -38, 0)
            arrow(cv, p0, p1, GREEN, pa, w=2.2 * s, head=7 * s)
            p0 = pj(sg * 24, 38, 0)
            p1 = pj(sg * 44, 38, 0)
            arrow(cv, p0, p1, GREEN, pa, w=2.2 * s, head=7 * s)
    # clutch packs
    slip_on = appear(t, T_RUB, 0.6) * (1 - ease(lin(t, T_SO, T_PULLS + 0.3)))
    hl_ax = win(t, T_AXLE - 0.15, T_CASE, 0.2, 0.3)
    hl_cs = win(t, T_CASE - 0.15, T_SPRINGS, 0.2, 0.3)
    for sg in (-1, 1):
        w_side = kn["wL"] if sg < 0 else kn["wR"]
        heat = slip_on * clamp(abs(w_side - kn["wC"]) / W0)
        heat = max(heat, 0.8 * ramp_on * clamp((th - 0.4) / 0.6) * 0.5)
        draw_pack(cv, t, pj, sg, pk, kn, hl_ax, hl_cs, heat, clamp_k)
    # springs between the side gears
    draw_springs(cv, t, pj, appear(t, T_SPRINGS, 0.4), pre)
    # spider gears + cross pin
    for pr in (SPI_TOP, mirror_v(SPI_TOP)):
        slab(cv, pj, pr, hx("#d0d7e1"), 1.0)
    spin = kn["aR"] - kn["aC"]
    for j in range(4):
        ph = (spin * 0.25 + j / 4) % 1.0
        for sg in (1, -1):
            u = -12 + 24 * ph
            q0, q1 = pj(u, sg * 30, 0), pj(u, sg * 47, 0)
            cv.drawLine(*q0, *q1, paint(hx("#4b5566"), a=0.8 * math.sin(math.pi * ph), stroke=1.2 * s))
    pin = [(-3.2, -52), (3.2, -52), (3.2, 52), (-3.2, 52)]
    slab(cv, pj, pin, hx("#e3e8ef"), 1.0, rim=None, z0=D * 0.2, z1=D * 0.8)
    cv.restore()

    # ------------------------------------------------ overlays (screen space)
    ke = k * (1 - current.ending_k(t))
    # labels as named
    brand.label(cv, t, "OPEN DIFF", w2s(t, 0, -70), (600, 740), YEL, T_OPEN - 0.1, T_PARTS + 0.2)
    brand.label(cv, t, "CLUTCH PACK", tuple(pj(-55, 52, 0)), (70, 1250), CYAN, T_PLATES - 0.1, T_SIDE + 0.3)
    brand.label(cv, t, "CLUTCH PACK", tuple(pj(55, 52, 0)), (690, 1250), CYAN, T_PLATES - 0.1, T_SIDE + 0.3)
    brand.label(cv, t, "SIDE GEAR", tuple(pj(-32, 30, 0)), (70, 1250), CYAN, T_SIDE - 0.1, T_HALF + 0.2)
    brand.label(cv, t, "SPLINED TO AXLE", tuple(pj(plate_u(2, -1), 30, 0)), (70, 1250), CYAN, T_AXLE - 0.15,
                T_CASE + 0.2)
    brand.label(cv, t, "TABBED TO CASE", tuple(pj(plate_u(3, 1), 51, 0)), (610, 1250), YEL, T_CASE - 0.15,
                T_SPRINGS + 0.2)
    brand.label(cv, t, "PRELOAD SPRINGS", tuple(pj(8, 20, D * 0.5)), (480, 1330), GREEN, T_SPRINGS - 0.1, T_RE)
    # speed tiles + torque bars
    tk = win(t, T_PROB - 0.1, T_RAMPS_L + 0.1, 0.3, 0.3) * ke
    kn2 = kin(t)
    speed_tiles(cv, t, tk, kn2)
    qk = (win(t, T_SAME - 0.2, T_PARTS + 0.1, 0.3, 0.3) + win(t, T_FRICTION - 0.4, T_RAMPS_L + 0.1, 0.3, 0.3)) * ke
    torque_bars(cv, t, clamp(qk))
    brand.stamp(cv, t, "SAME TORQUE", T_SAME - 0.1, dur=T_GOOD - T_SAME, center=(540, 620), color=AMBER,
                bg=hx("#2a1d05"))
    gk = win(t, T_GOOD - 0.1, T_PARTS + 0.1, 0.3, 0.3) * ke
    if gk > 0:
        pill(cv, 540, 620, "GOOD WHEEL: ONLY WHAT THE ICE HOLDS", font("inter_xb", 27), INK, border=C_ICE, a=gk,
             align="center", tracking=1.5, dot=C_ICE)
    # rehook
    rq = win(t, T_RE - 0.05, T_KEY + 0.15, 0.25, 0.2) * ke
    if rq > 0:
        draw_text(cv, "?", 890, 700, font("inter_blk", 190), YEL, a=rq, align="center", glow=14)
    brand.stamp(cv, t, "WHICH WHEEL?", T_PICK - 0.2, dur=T_KEY - T_PICK + 0.3, center=(540, 1270), color=YEL,
                bg=hx("#2a2405"))
    # key
    brand.stamp(cv, t, "IT DOESN'T", T_DOESNT - 0.1, dur=T_FEELS - T_DOESNT, center=(540, 1270))
    brand.stamp(cv, t, "IT FEELS SLIP", T_FEELS - 0.05, dur=T_SPINS - T_FEELS, center=(540, 1270), color=AMBER,
                bg=hx("#2a1d05"))
    fk = win(t, T_SPINS - 0.15, T_FRICTION - 0.3, 0.25, 0.3) * ke
    if fk > 0:
        pill(cv, 540, 1270, "RIGHT 200%  >  CASE 100%", font("inter_xb", 30), INK, border=RED, a=fk, align="center",
             tracking=2, dot=RED)
    rk = win(t, T_RUB - 0.1, T_RES + 0.2, 0.25, 0.3) * ke
    if rk > 0:
        for sg in (-1, 1):
            x, y = pj(sg * 55, 58, 0)
            pill(cv, x, y + 40, "SLIP = HEAT", font("inter_xb", 22), INK, border=C_HEAT, a=rk, align="center",
                 tracking=2, dot=C_HEAT)
    brand.stamp(cv, t, "TORQUE → SLOWER", T_HANDS - 0.05, dur=T_RES - T_HANDS + 0.1, center=(540, 1128),
                color=AMBER, bg=hx("#2a1d05"))
    # result
    brand.stamp(cv, t, "SLOWER = GRIP", T_GRIP_R - 0.4, dur=T_SO - T_GRIP_R + 0.4, center=(540, 620), color=CYAN,
                bg=hx("#06202a"))
    brand.stamp(cv, t, "PULLS AWAY", T_PULLS - 0.1, dur=T_RAMPS_L - T_PULLS + 0.1, center=(540, 620), color=GREEN,
                bg=hx("#06281a"))
    # ramps
    ik = win(t, T_RAMPS - 0.2, T_CATCH + 0.1, 0.3, 0.3) * ke
    ramp_inset(cv, t, ik)
    if ik > 0:
        th = throttle(t)
        brand.readout(cv, ik, f"{int(round(th * 100))}%", "THROTTLE", frac=th, bar_color=AMBER)
        lk = clamp(0.35 + 0.65 * clamp((th - 0.2) / 0.8))
        pill(cv, 540, 470, f"CLAMP ON THE PLATES  {int(round(lk * 100))}%", font("inter_xb", 26), INK, border=RED,
             a=ik, align="center", tracking=2, dot=RED)
    brand.stamp(cv, t, "MORE LOCK", T_LOCK - 0.25, dur=T_CATCH - T_LOCK + 0.15, center=(540, 960))
    if T_PARTS + 0.4 < t < T_CATCH:
        brand.note(cv, "SIMPLIFIED · ANIMATION SLOWED", 0.9 * ke * (1 - ik), dy=-40)


# ================================================================== CATCH: top-down corner, understeer
RC_T = 330.0
CC = np.array([330.0, 1010.0])    # corner centre on screen
X_START = CC[0] + RC_T


def corner_path(sd, wide):
    """Point + heading at distance sd along the path; `wide` 0..1 makes the radius grow (understeer)."""
    straight = 300.0
    if sd < straight:
        return np.array([X_START, CC[1] + straight - sd]), np.array([0.0, -1.0])
    arc = RC_T * math.pi / 2
    a = min(sd - straight, arc) / RC_T
    r = RC_T + 150 * wide * clamp(a / 1.4) ** 1.5
    p = np.array([CC[0] + r * math.cos(a), CC[1] - r * math.sin(a)])
    h = np.array([-math.sin(a), -math.cos(a)])
    if sd > straight + arc:
        p = p + h * (sd - straight - arc)
    return p, h


def wide_k(t):
    return ease(lin(t, T_NOSE - 0.6, T_PUSH + 0.6))


def car_s(t):
    u = clamp((t - T_CATCH + 0.1) / (T_END - T_CATCH + 0.4))
    return 40 + 760 * (0.75 * u + 0.25 * u * u)


def draw_catch(cv, t, k):
    if k <= 0:
        return
    ke = k * (1 - current.ending_k(t))
    if ke <= 0:
        return
    cv.saveLayerAlpha(None, int(255 * ke))
    # road band along the intended line
    road = []
    for sd in np.linspace(-200, 1000, 140):
        p, _ = corner_path(max(sd, 0) if sd >= 0 else 0, 0.0)
        if sd < 0:
            p = p + np.array([0, -sd])
        road.append(p)
    road = np.array(road)
    cv.drawPath(poly_path(road, close=False), paint(hx("#5d6676"), stroke=250, join=skia.Paint.kRound_Join))
    cv.drawPath(poly_path(road, close=False), paint(hx("#1b1f27"), stroke=242, join=skia.Paint.kRound_Join))
    pe = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=5,
                    PathEffect=skia.DashPathEffect.Make([22, 16], 0))
    pe.setColor(col(CYAN, 0.9))
    cv.drawPath(poly_path(road, close=False), pe)
    draw_text(cv, "LINE YOU STEER", 300, 1100, font("inter_xb", 22), CYAN, tracking=2)
    # actual path so far (red)
    wk = wide_k(t)
    sd_now = car_s(t)
    act = np.array([corner_path(x, wk)[0] for x in np.linspace(0, sd_now, 80)])
    cv.drawPath(poly_path(act, close=False), paint(RED, a=0.8, stroke=6, cap=skia.Paint.kRound_Cap))
    # car (top-down), rear-wheel drive
    p, h = corner_path(sd_now, wk)
    left = np.array([h[1], -h[0]])
    def to(uv):
        uv = np.asarray(uv, float)
        return p[None, :] + uv[:, :1] * h[None, :] + uv[:, 1:2] * left[None, :]
    body = to([[-40, -44], [130, -44], [146, -30], [150, 0], [146, 30], [130, 44], [-40, 44], [-46, 28], [-46, -28]])
    st = 0.45
    for (u, v, steer) in ((0, 40, 0), (0, -40, 0), (105, 40, st), (105, -40, st)):
        hw = np.array([math.cos(steer), math.sin(steer)])
        q = to([[u, v]])[0]
        dirv = hw[0] * h + hw[1] * left
        lv = np.array([dirv[1], -dirv[0]])
        pts = np.array([q + a * dirv + b * lv for a, b in ((-17, -7), (17, -7), (17, 7), (-17, 7))])
        cv.drawPath(poly_path(pts), paint(C_TYRE))
        cv.drawPath(poly_path(pts), paint(hx("#3a4252"), stroke=1.5))
    cv.drawPath(poly_path(body), paint(hx("#2f5b7a")))
    cv.drawPath(poly_path(body), paint(hx("#7fb0d6"), stroke=2))
    roof = to([[15, -32], [90, -32], [90, 32], [15, 32]])
    cv.drawPath(poly_path(roof), paint(hx("#264b66")))
    # torque arrows at the rear wheels: inside (left) long, outside short
    tk = appear(t, T_INSIDE - 0.1, 0.5)
    ex = appear(t, T_EXTRA - 0.1, 0.5)
    qi = to([[0, 40]])[0]
    qo = to([[0, -40]])[0]
    arrow(cv, qi + left * 26, qi + left * 26 + h * (60 + 70 * ex), AMBER, tk, w=9, head=22)
    arrow(cv, qo - left * 26, qo - left * 26 + h * 40, AMBER, tk * 0.8, w=7, head=18)
    # nose pushes wide
    nk = appear(t, T_PUSH - 0.1, 0.4)
    nose = to([[150, 0]])[0]
    arrow(cv, nose, nose - left * 110 + h * 30, RED, nk, w=9, head=24)
    cv.restore()
    brand.label(cv, t, "INSIDE WHEEL: SLOWER", tuple(qi), (70, 1220), CYAN, T_SLOWER_C - 0.1, T_EXTRA + 0.2)
    brand.label(cv, t, "EXTRA TORQUE", tuple(qi + h * 120), (70, 1220), AMBER, T_EXTRA - 0.05, T_END)
    brand.stamp(cv, t, "UNDERSTEER", T_PUSH - 0.15, dur=T_END - T_PUSH + 0.3, center=(560, 1330))


# ================================================================== header
def draw_header(cv, t):
    k = win(t, T_HOOK_OUT + 0.2, T_END, 0.3, 0.3)
    if k <= 0:
        return
    sec = [(0, "STUCK ON ICE", CYAN), (T_PROB, "OPEN DIFF", YEL), (T_PARTS, "CLUTCH PACKS", CYAN),
           (T_RE, "HOW DOES IT PICK?", YEL), (T_KEY, "IT FEELS SLIP", AMBER), (T_RES, "PULLING AWAY", GREEN),
           (T_RAMPS, "RAMPS", RED), (T_CATCH, "THE CATCH", RED)]
    txt, c = sec[0][1], sec[0][2]
    for ts, s, cc in sec:
        if t >= ts - 0.1:
            txt, c = s, cc
    brand.status_pill(cv, k, txt, c)


def draw(cv, t):
    draw_hook(cv, t, win(t, S_HOOK[0], S_HOOK[1], 0.0, 0.5))
    draw_section(cv, t, win(t, S_SEC[0], S_SEC[1], 0.6, 0.5))
    draw_catch(cv, t, win(t, S_CATCH[0], S_CATCH[1], 0.5, 0.3))
    draw_header(cv, t)
    if t < T_PROB:
        brand.note(cv, "ILLUSTRATION", 0.9 * win(t, T_HOOK_OUT + 0.2, T_PROB, 0.3, 0.3), dy=-40)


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


def _engine(dur, rpm_fn):
    """Four-cylinder note: firing pulses at 2 per crank turn, rpm from rpm_fn(t)."""
    rng = np.random.default_rng(3)
    n = int(dur * SR)
    tt = np.arange(n) / SR
    rpm = np.array([rpm_fn(x) for x in tt[::240]])
    rpm = np.interp(tt, tt[::240], rpm)
    ph = np.cumsum(rpm * 2 / 60.0) / SR
    pulse = np.sin(np.pi * np.clip((ph % 1.0) / 0.5, 0, 1)) ** 3
    x = _lp(pulse, 900) - _lp(pulse, 50)
    x += 0.3 * _hp(_lp(rng.standard_normal(n), 2500), 300) * (0.5 + 0.5 * pulse)
    env = np.minimum(1, tt / 0.05) * np.minimum(1, (dur - tt) / 0.6)
    return _norm(np.tanh(x * 1.4) * env, 0.8)


def _spin(dur):
    rng = np.random.default_rng(5)
    n = int(dur * SR)
    tt = np.arange(n) / SR
    f = 120 + 160 * np.clip(tt / 0.8, 0, 1) + 15 * np.sin(TAU * 3 * tt)
    ph = TAU * np.cumsum(f) / SR
    x = 0.5 * np.sin(ph) + 0.3 * np.sin(2 * ph)
    hiss = _hp(_lp(rng.standard_normal(n), 7000), 1800) * (0.4 + 0.6 * np.clip(tt / 0.8, 0, 1))
    env = np.minimum(1, tt / 0.1) * np.minimum(1, (dur - tt) / 0.5)
    return _norm((x + 0.8 * hiss) * env, 0.75)


def _friction(dur):
    """Plates rubbing: band-limited grind with a slow chatter."""
    rng = np.random.default_rng(9)
    n = int(dur * SR)
    tt = np.arange(n) / SR
    x = _hp(_lp(rng.standard_normal(n), 3200), 600) * (0.6 + 0.4 * np.sin(TAU * 11 * tt) ** 2)
    env = np.minimum(1, tt / 0.3) * np.minimum(1, (dur - tt) / 0.5)
    return _norm(x * env, 0.6)


def _make_sfx():
    import soundfile as sf
    os.makedirs(SFX_DIR, exist_ok=True)
    t0 = 0.0
    def rev(x):
        tt = x + t0
        r = 2600 + 900 * math.sin(tt * 1.7) ** 2
        return r * (1 - 0.5 * ease(lin(tt, T_CANT, T_WHAT + 0.5)))
    clips = {
        "engine_rev": _engine(T_WHAT + 1.0, rev),
        "ice_spin": _spin(T_WHAT + 1.0),
        "plate_grind": _friction(T_SO - T_RUB + 0.6),
        "engine_pull": _engine(T_CATCH - T_SO + 0.8, lambda x: 1500 + 1400 * ease(clamp(x / 2.0))
                                + 900 * ease(lin(x + T_SO, T_STEP, T_LOCK))),
    }
    for name, x in clips.items():
        sf.write(os.path.join(SFX_DIR, f"{name}.wav"), x, SR)


BEAT_ANCHOR = T_FEELS
MUSIC_START = T_WHAT


def sound():
    _make_sfx()
    sfx = [(0.0, "engine_rev", 0.4), (0.0, "ice_spin", 0.3), (T_NOWHERE - 0.1, "impact", 0.3),
           (T_CANT - 0.15, "whoosh_big", 0.35), (T_TELL - 0.1, "impact", 0.35),
           (T_SAME - 0.1, "clunk", 0.3), (T_PARTS - 0.1, "whoosh_down", 0.3),
           (T_STACK, "ratchet", 0.25), (T_SIDE - 0.05, "tick", 0.3), (T_AXLE - 0.05, "tick", 0.3),
           (T_CASE - 0.05, "tick", 0.3), (T_SPRINGS - 0.05, "clunk", 0.3), (T_PICK - 0.2, "impact", 0.3),
           (T_DOESNT - 0.1, "impact", 0.3), (T_FEELS - 0.05, "impact", 0.35), (T_RUB - 0.1, "plate_grind", 0.25),
           (T_HANDS - 0.05, "whoosh_up", 0.3), (T_PULLS - 0.4, "engine_pull", 0.35),
           (T_RAMPS - 0.1, "clunk", 0.3), (T_LOCK - 0.25, "impact", 0.35),
           (T_CATCH - 0.2, "whoosh_down", 0.3), (T_PUSH - 0.15, "impact", 0.35)]
    return {"build": (T_RE, T_FEELS), "drop": (T_FEELS, T_OUTRO - 0.05), "sfx": sfx, "music_gain": 0.55}
