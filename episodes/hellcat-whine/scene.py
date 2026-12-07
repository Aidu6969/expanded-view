"""Hellcat supercharger whine visuals + sound plan. Every cue is tied to a narration word via F(line, word).

Scenes
  HOOK    (hook)    night city street, a generic two-door muscle coupe (no badges, no lettering) pulling away; a live
                    SPECTRUM analyser above it: low rumble bars plus one sharp bar (the whine) sliding up the scale as
                    the revs climb. NOT A WHISTLE pill, WHAT'S SINGING? stamp, the hood x-rays to the supercharger.
  BELT    (what, belt)  face-on engine front: crank pulley, belt, small supercharger pulley (radii 2.36:1), turn
                    counter (crank 1.00 / blower 2.36) and a 2.36 : 1 stamp.
  SCREWS  (rotors)  3/4 slice stack of the helical 3-lobe male and 5-lobe female rotors in an x-ray case. The female
                    profile is generated as the male's conjugate (rotors.py), so they never touch; male turns 5/3 as
                    fast, opposite direction. 3 LOBES / 5 LOBES labels, NEVER TOUCH pill.
  TOP     (trap, rehook, key)  top view of the pair (simplified): helical lobe lines meet in chevrons at the mesh,
                    a trapped pocket slides toward the outlet and shrinks while its pressure bar fills. Re-hook "?".
                    Key: each pocket pops open at the outlet: one puff, then the next, counted into a pressure trace.
  PITCH   (pitch)   fast-rotor tach to 24,000 rpm, 3 x 400 = 1,200 per second, the pulse strip tightening into one
                    note (ONE NOTE stamp).
  RESULT  (result)  the car again: UP TO 11.6 PSI / 707 HP / 2015 HELLCAT chips.
  OUTRO   (outro)   the top view puffing quickly, fades into the end card.
Audio: whine + V8 rumble synthesized here from the pulse model (whine Hz = 3 x fast-rotor rpm / 60).
"""
import math
import os

import numpy as np
import skia
from scipy.interpolate import PchipInterpolator

import rotors as rt
from ev import brand, current, look
from ev.current import tl
from ev.gfx import *
from ev.parts import cyl3

F, L = tl.find, tl.line
T_TOTAL = tl.total
T_END, T_TOPIC = current.t_end, current.t_topic
T_HOOK_OUT = current.hook_out
TAU = 2 * math.pi

# ================================================================== cue times
T_KNOWS = F("hook", "knows")
T_WHINE_H = F("hook", "whine.")
T_NOTHING = F("hook", "nothing")
T_WHISTLE = F("hook", "whistle.")
T_SO_H = F("hook", "so")
T_SINGING = F("hook", "singing?")
T_WHAT = L("what")["start"]
T_BELT = L("belt")["start"]
T_BELTW = F("belt", "belt")
T_CRANK = F("belt", "crankshaft")
T_SPINS = F("belt", "spins")
T_SC = F("belt", "supercharger,")
T_TWO = F("belt", "two")
T_FASTER = F("belt", "faster")
T_ENGINE_B = F("belt", "engine.")
T_ROT = L("rotors")["start"]
T_TWISTED = F("rotors", "twisted")
T_TURN = F("rotors", "turn")
T_TOUCH = F("rotors", "touching.")
T_THREE = F("rotors", "three")
T_FIVE = F("rotors", "five.")
T_TRAP = L("trap")["start"]
T_TRAPPED = F("trap", "trapped")
T_POCKET = F("trap", "pocket")
T_SHRINKS = F("trap", "shrinks")
T_SLIDES = F("trap", "slides")
T_ENGINE_T = F("trap", "engine.")
T_RE = L("rehook")["start"]
T_WHINE_RE = F("rehook", "whine?")
T_KEY = L("key")["start"]
T_BURSTS = F("key", "bursts.")
T_OUTLET = F("key", "outlet,")
T_POPS = F("key", "pops")
T_PUFF = F("key", "puff,")
T_NEXT1 = F("key", "next,")
T_NEXT2 = F("key", "next.")
T_PITCH = L("pitch")["start"]
T_FAST = F("pitch", "fast")
T_RPM = F("pitch", "rpm.")
T_THREE_P = F("pitch", "three")
T_TWELVE = F("pitch", "twelve")
T_SECOND = F("pitch", "second.")
T_EAR = F("pitch", "ear")
T_NOTE = F("pitch", "note.")
T_RESULT = L("result")["start"]
T_PSI = F("result", "psi")
T_HP = F("result", "horsepower.")
T_FIRST = F("result", "first")
T_OUTRO = L("outro")["start"]
T_JUST = F("outro", "just")

S_HOOK = (0.0, T_WHAT + 0.35)
S_BELT = (T_WHAT - 0.15, T_ROT + 0.3)
S_SCREW = (T_ROT - 0.1, T_TRAP + 0.3)
S_TOP = (T_TRAP - 0.1, T_PITCH + 0.3)
S_PITCH = (T_PITCH - 0.1, T_RESULT + 0.3)
S_RESULT = (T_RESULT - 0.1, T_OUTRO + 0.3)
S_OUT = (T_OUTRO - 0.1, T_TOTAL + 1.0)


def scene_k(t, s, fin=0.3, fout=0.3):
    return win(t, s[0], s[1], fin, fout)


# ================================================================== the rotor clock
# s counts pockets delivered: one pocket per male lobe, so the male turns TAU/3 per unit of s.
# Pocket j reaches the outlet at s = j: pocket 0 "pops", 1 = "puff", 2 = "next", 3 = "next".
N_FLIGHT = 3.0


def _build_s():
    keys = [(T_TRAPPED, -3.0)]
    t_prev, s_prev = keys[0]
    back = [(T_ROT, s_prev - 0.55 * (T_TRAPPED - T_ROT))]
    back.insert(0, (0.0, back[0][1] - 0.5 * T_ROT))
    keys = back + keys
    keys += [(T_ENGINE_T + 0.1, -0.4), (T_POPS, 0.0), (T_PUFF, 1.0), (T_NEXT1, 2.0), (T_NEXT2, 3.0)]
    keys.append((T_PITCH, keys[-1][1] + 1.2 * (T_PITCH - T_NEXT2)))
    keys.append((T_RESULT, keys[-1][1] + 3.0 * (T_RESULT - T_PITCH)))
    keys.append((T_OUTRO, keys[-1][1] + 3.0 * (T_OUTRO - T_RESULT)))
    keys.append((T_TOTAL + 1.0, keys[-1][1] + 2.6 * (T_TOTAL + 1.0 - T_OUTRO)))
    ts = np.array([k[0] for k in keys])
    ss = np.array([k[1] for k in keys])
    keep = np.concatenate([[True], np.diff(ts) > 1e-3])
    ts, ss = ts[keep], ss[keep]
    assert np.all(np.diff(ss) > 0), "rotors only turn forwards"
    return PchipInterpolator(ts, ss)


_SF = _build_s()


def s_at(t):
    return float(_SF(t))


def th_male(t):
    return s_at(t) * TAU / rt.ZM


# engine (crank) rpm for the sound + spectrum
def rpm_hook(t):
    return 1300 + 4500 * ease(lin(t, 0.15, T_SINGING + 0.2))


def whine_hz(rpm):
    """Pocket rate: crank rpm x 2.36 (belt) x 5/3 (fast rotor) x 3 lobes / 60."""
    return rpm * 2.36 * (5 / 3) * 3 / 60


# ================================================================== the car (generic two-door muscle coupe)
CAR_PROF = np.array([[-8, -22], [-14, -60], [-12, -92], [40, -98], [118, -100], [176, -136], [282, -138],
                     [338, -104], [470, -98], [500, -88], [508, -60], [504, -22], [440, -14], [60, -14]], float)
WHEEL_X = (88.0, 410.0)
WHEEL_R = 36.0
C_TIRE = hx("#15171b")
C_BODY = hx("#3a414d")


def car_proj(cx, cy, s):
    return Proj(cx, cy, s, yaw=78, pitch=8)


def draw_car(cv, pj, t, xray=0.0, spin=0.0, glow=0.0):
    """Facing +X, wheels on Y = 0 (cm). Dark grey body, no lettering, no badges."""
    zf, zb = -95.0, 95.0
    for x in WHEEL_X:
        cyl3(cv, pj, (x, -WHEEL_R, zb - 30), (x, -WHEEL_R, zb), WHEEL_R, C_TIRE, n=32, edge=hx("#000000"))
    extrude(cv, pj, CAR_PROF, zf, zb, C_BODY, alpha=1 - 0.6 * xray)
    # hood scoop bump + body line
    sc = np.array([[372, -98], [384, -110], [440, -110], [452, -98]], float)
    extrude(cv, pj, sc, zf + 50, zb - 50, shade(C_BODY, 1.1), alpha=1 - 0.6 * xray)
    bl = pj(np.array([20, 500]), np.array([-66, -66]), np.full(2, zf - 1))
    cv.drawLine(*bl[0], *bl[1], paint(hx("#8a93a3"), a=0.6 * (1 - 0.5 * xray), stroke=2.5))
    # windows
    sw = pj(np.array([128, 180, 276, 326, 300, 140]), np.array([-98, -130, -132, -104, -100, -98]),
            np.full(6, zf - 1))
    g = skia.Paint(AntiAlias=True)
    g.setShader(lin_grad(tuple(sw[1]), tuple(sw[4]), [hx("#8fb3df"), hx("#0f1a2b")]))
    cv.drawPath(poly_path(sw), g)
    # x-ray: engine under the hood, supercharger on top of it
    if xray > 0:
        eng = pj(np.array([356, 476, 476, 356]), np.array([-94, -94, -62, -62]), np.zeros(4))
        cv.drawPath(poly_path(eng), paint(hx("#06202c"), a=0.9 * xray))
        cv.drawPath(poly_path(eng), paint(CYAN, a=0.8 * xray, stroke=2))
        scb = pj(np.array([364, 458, 458, 364]), np.array([-104, -104, -84, -84]), np.zeros(4))
        cv.drawPath(poly_path(scb), paint(mix(STEEL_D, RED, glow), a=xray))
        if glow > 0:
            cv.drawPath(poly_path(scb), paint(RED, a=0.7 * glow * xray, blur=10))
        cv.drawPath(poly_path(scb), paint(RED, a=xray, stroke=2.5))
    rot = -spin
    for x in WHEEL_X:
        cyl3(cv, pj, (x, -WHEEL_R, zf - 4), (x, -WHEEL_R, zf + 26), WHEEL_R, C_TIRE, n=40, edge=hx("#000000"))
        hub = pj(x, -WHEEL_R, zf - 5)
        r = 24 * pj.s
        cv.drawCircle(*hub, r, paint(hx("#9aa3b2")))
        for k in range(5):
            an = rot + k * TAU / 5
            cv.drawLine(hub[0], hub[1], hub[0] + r * math.cos(an), hub[1] + r * math.sin(an),
                        paint(hx("#2b3240"), stroke=5.0 * pj.s / 1.5))
        cv.drawCircle(*hub, 6 * pj.s, paint(hx("#2b3240")))
    hl = pj(504, -66, zf + 22)
    look.bloom(cv, hl[0], hl[1], 7 * pj.s, hx("#fff4d6"), a=0.95)
    tlp = pj(-12, -74, zf + 20)
    look.bloom(cv, tlp[0], tlp[1], 5 * pj.s, RED, a=0.85)
    return hl


ROAD_Y = 1250.0


def draw_city(cv, t, x_off, a=1.0):
    look.night_sky(cv, 1000, glow=hx("#5a7bd0"), glow_a=0.22, t=t, stars=60)
    rng = np.random.default_rng(21)
    for layer, (par, top0, c) in enumerate(((0.25, 640, hx("#0d1626")), (0.55, 760, hx("#111b2d")))):
        ws = rng.uniform(120, 220, 30)
        hs = rng.uniform(0, 260, 30)
        span = ws.sum()
        off = (x_off * par) % span
        x = -off
        for i in range(60):
            w_, h_ = ws[i % 30], hs[i % 30]
            if x > W:
                break
            if x + w_ > 0:
                y0 = top0 + h_ - 40 * layer
                cv.drawRect(skia.Rect.MakeLTRB(x, y0, x + w_ - 8, ROAD_Y - 80), paint(c))
                wr = np.random.default_rng(i % 30 + 100 * layer)
                for yy in np.arange(y0 + 24, ROAD_Y - 120, 38):
                    for xx in np.arange(x + 16, x + w_ - 24, 30):
                        if wr.random() < 0.28:
                            cv.drawRect(skia.Rect.MakeXYWH(xx, yy, 12, 16),
                                        paint(hx("#ffd99a"), a=0.35 + 0.3 * layer))
            x += w_
    look.haze(cv, 900, 1180, a=0.10)
    top = ROAD_Y - 80
    rp = skia.Paint()
    rp.setShader(lin_grad((0, top), (0, H), [hx("#1b1f27"), hx("#0b0d11")]))
    cv.drawRect(skia.Rect.MakeLTRB(0, top, W, H), rp)
    cv.drawLine(0, top, W, top, paint(hx("#5d6676"), stroke=4))
    off = x_off % 220
    for i in range(-1, 7):
        x = i * 220 - off
        cv.drawRect(skia.Rect.MakeXYWH(x, ROAD_Y + 90, 110, 10), paint(hx("#d9d2b8"), a=0.55))
    # street lights
    off2 = (x_off * 0.8) % 520
    for i in range(-1, 4):
        x = i * 520 - off2
        cv.drawLine(x, top, x, top - 330, paint(hx("#2b313d"), stroke=6))
        cv.drawLine(x, top - 330, x + 60, top - 340, paint(hx("#2b313d"), stroke=6))
        look.bloom(cv, x + 60, top - 334, 9, hx("#ffe2b0"), a=0.8)
        look.wet_reflection(cv, x + 60, top + 10, top + 220, 40, hx("#ffe2b0"), a=0.18)


# ================================================================== spectrum analyser (hook)
SPEC_X0, SPEC_X1 = 110, 970
NB = 36
F_LO, F_HI = 40.0, 5000.0


def _fx(f):
    return (math.log(f) - math.log(F_LO)) / (math.log(F_HI) - math.log(F_LO))


def draw_spectrum(cv, t, a, rpm, y=640, h=150, show_tag=0.0):
    if a <= 0:
        return
    cv.saveLayerAlpha(None, int(255 * clamp(a)))
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(SPEC_X0 - 30, y - h - 60, SPEC_X1 + 30, y + 54), 20, 20)
    cv.drawRRect(rr, paint(hx("#07101a"), a=0.9))
    cv.drawRRect(rr, paint(hx("#1f3a4a"), stroke=2))
    draw_text(cv, "SOUND SPECTRUM · LIVE", SPEC_X0, y - h - 24, font("inter_xb", 20), CYAN, tracking=3)
    f_wh = whine_hz(rpm)
    f_ru = rpm * 4 / 60
    rng = np.random.default_rng(int(t * 24))
    bw = (SPEC_X1 - SPEC_X0) / NB
    peak_i = int(round(_fx(f_wh) * (NB - 1)))
    for i in range(NB):
        fc = math.exp(math.log(F_LO) + (math.log(F_HI) - math.log(F_LO)) * i / (NB - 1))
        x = SPEC_X0 + i * bw
        oc = math.log2(fc)
        v = 0.12 + 0.08 * rng.random()
        v += 0.55 * math.exp(-((oc - math.log2(f_ru)) / 0.9) ** 2)
        v += 0.95 * math.exp(-((oc - math.log2(f_wh)) / 0.13) ** 2)
        v += 0.35 * math.exp(-((oc - math.log2(2 * f_wh)) / 0.13) ** 2)
        v = clamp(v)
        hh = h * v
        c = RED if i == peak_i else mix(CYAN, GREEN, i / NB)
        cv.drawRoundRect(skia.Rect.MakeLTRB(x + 3, y - hh, x + bw - 3, y), 4, 4, paint(c, a=0.9))
        if i == peak_i:
            cv.drawRoundRect(skia.Rect.MakeLTRB(x - 2, y - hh - 4, x + bw + 2, y), 6, 6, paint(RED, a=0.6, blur=10))
    cv.drawLine(SPEC_X0, y, SPEC_X1, y, paint(hx("#3a4559"), stroke=2))
    for f_, lab in ((100, "100"), (1000, "1K"), (4000, "4K HZ")):
        xx = SPEC_X0 + _fx(f_) * (SPEC_X1 - SPEC_X0)
        draw_text(cv, lab, xx, y + 34, font("inter_sb", 20), MUTED, align="center", tracking=1)
    if show_tag > 0:
        xx = SPEC_X0 + (peak_i + 0.5) * bw
        pill(cv, xx, y - h - 4 - 10, "WHINE", font("inter_xb", 22), INK, border=RED, a=show_tag, align="center",
             tracking=2)
    cv.restore()


# ================================================================== HOOK
def car_speed(t):
    return 250 + 1700 * ease(lin(t, 0.2, T_WHAT + 0.3))


def car_xoff(t):
    # integral of car_speed (numeric, cheap)
    ts = np.linspace(0, t, 40)
    return float(np.trapezoid([car_speed(x) for x in ts], ts)) if t > 0 else 0.0


def draw_hook(cv, t, k):
    if k <= 0:
        return
    cv.saveLayerAlpha(None, int(255 * k))
    xo = car_xoff(t)
    draw_city(cv, t, xo)
    push = ease(lin(t, T_SO_H - 0.1, T_WHAT + 0.3))
    s = 1.55 + 0.9 * push
    focus = 250 + (410 - 250) * push
    x0 = 540 - focus * s * 0.98
    y0 = ROAD_Y + 60 + 120 * push
    sq = 3 * ease(lin(t, 0.0, 0.6)) * (1 - ease(lin(t, 0.6, 1.6)))   # squat on launch
    pj = car_proj(x0, y0 + sq, s)
    look.soft_shadow(cv, x0 + 250 * s, y0 + 4, 560 * s, 40 * s / 0.66, a=0.6)
    xray = eout(lin(t, T_SINGING - 0.3, T_SINGING + 0.3))
    glow = 0.5 + 0.5 * math.sin(t * 30) if t > T_SINGING - 0.2 else 0.0
    hl = draw_car(cv, pj, t, xray=xray, spin=xo / (WHEEL_R * s) * 0.05, glow=glow)
    look.beam(cv, hl, (hl[0] + 560, hl[1] + 40), 8, 110, a=0.2)
    look.vignette(cv, 0.45)
    cv.restore()
    sk = k * (1 - eout(lin(t, T_SINGING + 0.3, T_WHAT + 0.3)))
    draw_spectrum(cv, t, sk, rpm_hook(t), y=700, show_tag=eout(lin(t, T_WHINE_H - 0.2, T_WHINE_H + 0.2)))
    kn = win(t, T_NOTHING - 0.1, T_SO_H, 0.2, 0.2) * k
    if kn > 0:
        pill(cv, 540, 820, "NOT A WHISTLE", font("inter_xb", 34), INK, border=YEL, a=kn, align="center",
             tracking=2, dot=YEL)
    brand.stamp(cv, t, "WHAT'S SINGING?", T_SINGING - 0.25, dur=T_WHAT - T_SINGING + 0.5, center=(540, 760))
    if t > T_SINGING - 0.3:
        q = pj(410, -104, 0)
        brand.label(cv, t, "SUPERCHARGER", tuple(q), (560, 930), RED, T_SINGING, T_WHAT + 0.3)


# ================================================================== BELT (face-on engine front)
R_CRANK = 150.0
R_BLOW = R_CRANK / 2.36
C_CRANK = (540.0, 1150.0)
C_BLOW = (540.0, 640.0)


def crank_angle(t):
    """Crank turns: slow, then exactly one turn from 'two' to 'engine.' (blower makes 2.36)."""
    a0 = 0.9 * (t - T_WHAT)
    if t <= T_TWO:
        return a0
    base = 0.9 * (T_TWO - T_WHAT)
    if t <= T_ENGINE_B + 0.1:
        return base + TAU * ease(lin(t, T_TWO, T_ENGINE_B + 0.1))
    return base + TAU + 0.9 * (t - T_ENGINE_B - 0.1)


def _tangents(c1, r1, c2, r2):
    """External tangent points (two belt runs) for circles c1, c2."""
    c1, c2 = np.array(c1), np.array(c2)
    d = c2 - c1
    L_ = np.linalg.norm(d)
    u = d / L_
    n = np.array([-u[1], u[0]])
    ca = (r1 - r2) / L_
    sa = math.sqrt(max(0.0, 1 - ca * ca))
    runs = []
    for sg in (1, -1):
        nv = u * ca + n * sa * sg
        runs.append((c1 + nv * r1, c2 + nv * r2))
    return runs


def draw_pulley(cv, c, r, ang, base, a, spokes=5):
    cx, cy = c
    cv.drawCircle(cx + 8, cy - 8, r, paint(shade(base, 0.45), a=a))
    p = skia.Paint(AntiAlias=True)
    p.setShader(lin_grad((cx - r, cy - r), (cx + r, cy + r), [shade(base, 1.25), shade(base, 0.7)]))
    p.setAlphaf(a)
    cv.drawCircle(cx, cy, r, p)
    for j in range(int(r / 9)):
        cv.drawCircle(cx, cy, r - 4 - j * 0.0, paint(shade(base, 0.5), a=0.5 * a, stroke=1.5))
        break
    cv.drawCircle(cx, cy, r * 0.62, paint(shade(base, 0.55), a=a))
    for j in range(spokes):
        an = ang + j * TAU / spokes
        cv.drawLine(cx, cy, cx + r * 0.6 * math.cos(an), cy + r * 0.6 * math.sin(an),
                    paint(shade(base, 1.2), a=a, stroke=max(4, r * 0.1)))
    cv.drawCircle(cx, cy, r * 0.18, paint(shade(base, 1.3), a=a))
    mk = (cx + r * 0.82 * math.cos(ang), cy + r * 0.82 * math.sin(ang))
    cv.drawCircle(*mk, max(7, r * 0.08), paint(YEL, a=a))


def draw_belt_scene(cv, t, k):
    if k <= 0:
        return
    ka = eout(lin(t, T_WHAT - 0.1, T_WHAT + 0.6)) * k
    ke = 1 - eout(lin(t, T_ROT - 0.1, T_ROT + 0.35))
    cv.saveLayerAlpha(None, int(255 * clamp(ka)))
    # engine silhouette: V block, heads, supercharger on top
    blk = np.array([[300, 760], [780, 760], [840, 700], [720, 1250], [360, 1250], [240, 700]], float)
    cv.drawPath(poly_path(blk), paint(hx("#1a2333")))
    cv.drawPath(poly_path(blk), paint(STEEL_D, stroke=3))
    for sx in (-1, 1):
        hd = np.array([[540 + sx * 160, 760], [540 + sx * 330, 690], [540 + sx * 360, 760], [540 + sx * 190, 840]],
                      float)
        cv.drawPath(poly_path(hd), paint(hx("#232e42")))
        cv.drawPath(poly_path(hd), paint(STEEL_D, stroke=3))
    # supercharger case (glows red when named)
    sc_k = win(t, T_SC - 0.15, T_ROT + 0.3, 0.2, 0.2)
    case = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(330, 560, 750, 760), 40, 40)
    cv.drawRRect(case, paint(mix(hx("#3a4456"), hx("#4a2228"), sc_k)))
    cv.drawRRect(case, paint(mix(STEEL, RED, sc_k), stroke=3))
    if sc_k > 0:
        cv.drawRRect(case, paint(RED, a=0.5 * sc_k, stroke=10, blur=12))
    # belt
    ac = crank_angle(t)
    ab = ac * 2.36
    runs = _tangents(C_BLOW, R_BLOW + 6, C_CRANK, R_CRANK + 6)
    bk = win(t, T_BELTW - 0.2, T_ROT + 0.3, 0.2, 0.2)
    for p0, p1 in runs:
        cv.drawLine(*p0, *p1, paint(hx("#0c0f14"), stroke=14))
        cv.drawLine(*p0, *p1, paint(mix(hx("#2c3240"), AMBER, bk), stroke=4))
    for c_, r_ in ((C_BLOW, R_BLOW), (C_CRANK, R_CRANK)):
        cv.drawCircle(*c_, r_ + 6, paint(hx("#0c0f14"), stroke=14))
        cv.drawCircle(*c_, r_ + 6, paint(mix(hx("#2c3240"), AMBER, bk), stroke=4))
    # moving belt ribs (speed = crank surface speed)
    dist = ac * (R_CRANK + 6)
    for p0, p1 in runs:
        d = np.array(p1) - np.array(p0)
        Ln = np.linalg.norm(d)
        for j in range(int(Ln / 40) + 2):
            u = ((j * 40 + dist) % Ln) / Ln
            q = np.array(p0) + d * u
            cv.drawCircle(*q, 3.5, paint(INK, a=0.5 + 0.4 * bk))
    draw_pulley(cv, C_CRANK, R_CRANK, ac, STEEL, 1.0, spokes=6)
    draw_pulley(cv, C_BLOW, R_BLOW, ab, hx("#b9c2d0"), 1.0, spokes=5)
    cv.restore()
    brand.label(cv, t, "BELT", tuple(np.mean(runs[1], 0)), (90, 980), AMBER, T_BELTW - 0.1, T_TWO - 0.2)
    brand.label(cv, t, "CRANKSHAFT", (C_CRANK[0] + 60, C_CRANK[1] + 60), (760, 1020), CYAN, T_CRANK - 0.1, T_TWO - 0.2)
    brand.label(cv, t, "SUPERCHARGER", (720, 600), (700, 500), RED, T_SC - 0.1, T_TWO - 0.2)
    # turn counter
    ck = win(t, T_TWO - 0.2, T_ROT + 0.2, 0.25, 0.3) * k * ke
    if ck > 0:
        turns = clamp((ac - crank_angle(T_TWO)) / TAU, 0, 1.0)
        for nm, v, c_, x in (("CRANK TURNS", turns, CYAN, 230), ("BLOWER TURNS", turns * 2.36, RED, 850)):
            draw_text(cv, f"{v:.2f}", x, 1340, font("inter_blk", 70), INK, a=ck, align="center")
            draw_text(cv, nm, x, 1378, font("inter_sb", 22), c_, a=ck, align="center", tracking=2)
    brand.stamp(cv, t, "2.36 : 1", T_FASTER - 0.05, dur=T_ROT - T_FASTER + 0.2, center=(540, 490))


# ================================================================== SCREWS (3/4 slice stack)
ROT_L = 360.0
N_SL = 44
TWIST = math.radians(230) / ROT_L       # male wrap over the rotor length


def screw_pj(t):
    kz = ease(lin(t, T_ROT - 0.2, T_ROT + 1.4))
    s = 1.2 + 0.2 * kz
    return Proj(300, 860, s, yaw=52, pitch=24)


def draw_screw(cv, pj, kind, th, a, glow=0.0, tip_c=None):
    """One helical rotor drawn as stacked slices (back to front) + lobe-tip helix lines."""
    if kind == "m":
        X0, prof_fn, base, sgn = 0.0, (lambda an: rt.male_prof(an, 150)), hx("#b8c1cf"), 1.0
        zl = rt.ZM
    else:
        X0, prof_fn, base, sgn = rt.A, (lambda an: rt.female_prof(an)[::2]), hx("#8792a5"), -rt.RATIO
        zl = rt.ZF
    zs = np.linspace(ROT_L, 0, N_SL)
    cv.saveLayerAlpha(None, int(255 * clamp(a)))
    for i, z in enumerate(zs):
        an = th + sgn * TWIST * z if kind == "m" else rt.female_angle(th) + sgn * TWIST * z
        pr = prof_fn(an) + np.array([X0, 0.0])
        P = pj(pr[:, 0], pr[:, 1], np.full(len(pr), z))
        f = 0.55 + 0.4 * (1 - z / ROT_L)
        last = i == len(zs) - 1
        cv.drawPath(poly_path(P), paint(shade(base, f * (1.15 if last else 0.9))))
        cv.drawPath(poly_path(P), paint(shade(base, 0.35), stroke=1.4 if not last else 2.4))
        if last and glow > 0:
            cv.drawPath(poly_path(P), paint(RED, a=glow, stroke=4))
    # lobe tips as helix lines
    if tip_c is not None:
        zz = np.linspace(0, ROT_L, 60)
        for j in range(zl):
            if kind == "m":
                angs = th + j * TAU / zl + TWIST * zz
                r = rt.M_TIP
            else:
                ff = rt.FEMALE0
                rr_ = np.linalg.norm(ff, axis=1)
                i0 = int(np.argmax(rr_))
                a0 = math.atan2(ff[i0, 1], ff[i0, 0])
                angs = rt.female_angle(th) + a0 + j * TAU / zl - rt.RATIO * TWIST * zz
                r = rr_.max()
            X = X0 + r * np.cos(angs)
            Y = r * np.sin(angs)
            vis = pj.depth(X, Y, zz) < pj.depth(X0, 0, zz)
            P = pj(X, Y, zz)
            for q in range(len(zz) - 1):
                if vis[q] and vis[q + 1]:
                    cv.drawLine(*P[q], *P[q + 1], paint(tip_c, a=0.75, stroke=2.5))
    cv.restore()


def draw_case(cv, pj, a):
    if a <= 0:
        return
    al = np.linspace(0, TAU, 80)
    rm, rf = rt.M_TIP + 6, rt.F_OUT + 6
    for z in (ROT_L + 10, -10):
        for (cx, r) in ((0.0, rm), (rt.A, rf)):
            X, Y = cx + r * np.cos(al), r * np.sin(al)
            P = pj(X, Y, np.full(len(al), z))
            cv.drawPath(poly_path(P), paint(CYAN, a=0.35 * a, stroke=2.5))
    for (cx, r, ang) in ((0.0, rm, -math.pi / 2), (rt.A, rf, -math.pi / 2), (0.0, rm, math.pi / 2),
                         (rt.A, rf, math.pi / 2)):
        p0 = pj(cx + r * math.cos(ang), r * math.sin(ang), -10)
        p1 = pj(cx + r * math.cos(ang), r * math.sin(ang), ROT_L + 10)
        cv.drawLine(*p0, *p1, paint(CYAN, a=0.3 * a, stroke=2))


def rot_arrow(cv, c, r, cw, col_, a):
    if a <= 0:
        return
    a0, a1 = (-2.3, -0.7) if cw else (-0.7, -2.3)
    n = 30
    angs = np.linspace(a0, a1, n)
    pts = np.stack([c[0] + r * np.cos(angs), c[1] + r * np.sin(angs)], 1)
    cv.drawPath(poly_path(pts, close=False), paint(col_, a=a, stroke=6, cap=skia.Paint.kRound_Cap))
    d = pts[-1] - pts[-2]
    d /= np.linalg.norm(d)
    nrm = np.array([-d[1], d[0]])
    tip = pts[-1] + d * 18
    tri = np.array([tip, pts[-1] + nrm * 14, pts[-1] - nrm * 14])
    cv.drawPath(poly_path(tri), paint(col_, a=a))


def draw_screws(cv, t, k):
    if k <= 0:
        return
    pj = screw_pj(t)
    th = th_male(t)
    ka = eout(lin(t, T_ROT - 0.1, T_ROT + 0.6)) * k
    gm = win(t, T_THREE - 0.1, T_FIVE - 0.1, 0.15, 0.2)
    gf = win(t, T_FIVE - 0.15, T_TRAP + 0.3, 0.15, 0.2)
    draw_case(cv, pj, ka * 0.6)
    draw_screw(cv, pj, "m", th, ka, glow=gm, tip_c=YEL)
    draw_screw(cv, pj, "f", th, ka, glow=gf, tip_c=CYAN)
    draw_case(cv, pj, ka * 0.5)
    cm = pj(0, 0, 0)
    cf = pj(rt.A, 0, 0)
    ak = win(t, T_TURN - 0.15, T_THREE, 0.2, 0.3) * k
    rot_arrow(cv, (cm[0], cm[1] + 20), 150, True, YEL, ak)
    rot_arrow(cv, (cf[0], cf[1] + 20), 165, False, CYAN, ak)
    brand.label(cv, t, "TWISTED SCREWS", tuple(pj(0, -rt.M_TIP, ROT_L * 0.6)), (520, 520), YEL,
                T_TWISTED - 0.1, T_TOUCH - 0.1)
    tk = win(t, T_TOUCH - 0.2, T_THREE - 0.1, 0.2, 0.2) * k
    if tk > 0:
        pill(cv, 540, 1330, "THEY NEVER TOUCH", font("inter_xb", 32), INK, border=GREEN, a=tk, align="center",
             tracking=2, dot=GREEN)
    mk = win(t, T_THREE - 0.15, T_TRAP + 0.3, 0.2, 0.3) * k
    if mk > 0:
        pill(cv, 290, 1330, "3 LOBES · FAST", font("inter_xb", 30), INK, border=YEL, a=mk, align="center",
             tracking=2, dot=YEL)
    fk = win(t, T_FIVE - 0.15, T_TRAP + 0.3, 0.2, 0.3) * k
    if fk > 0:
        pill(cv, 790, 1330, "5 LOBES · SLOW", font("inter_xb", 30), INK, border=CYAN, a=fk, align="center",
             tracking=2, dot=CYAN)


# ================================================================== TOP VIEW (trap, rehook, key)
TX_SEAM = 540.0
TX_M0, TX_F1 = 300.0, 800.0        # male left edge, female right edge
TY_IN, TY_OUT = 600.0, 1090.0
SPAN = TY_OUT - TY_IN
CHEV = 0.42                        # chevron slope


def chev_y(apex_y, x):
    return apex_y - CHEV * abs(x - TX_SEAM)


def pocket_u(s, j):
    return (s - j) / N_FLIGHT + 1.0


def puff_times():
    return [T_POPS, T_PUFF, T_NEXT1, T_NEXT2]


def draw_topview(cv, t, k, focus=True, ke=1.0):
    if k <= 0:
        return
    s = s_at(t)
    a = k * ke
    cv.saveLayerAlpha(None, int(255 * clamp(a)))
    # case
    case = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(TX_M0 - 30, TY_IN - 40, TX_F1 + 30, TY_OUT + 30), 30, 30)
    cv.drawRRect(case, paint(hx("#0b1422"), a=0.95))
    cv.drawRRect(case, paint(CYAN, a=0.6, stroke=2.5))
    # rotor bodies
    for x0, x1, c in ((TX_M0, TX_SEAM, hx("#5f6a7d")), (TX_SEAM, TX_F1, hx("#4b5566"))):
        p = skia.Paint(AntiAlias=True)
        p.setShader(lin_grad((x0, 0), (x1, 0), [shade(c, 0.6), shade(c, 1.25), shade(c, 0.6)]))
        cv.drawRect(skia.Rect.MakeLTRB(x0 + 4, TY_IN, x1 - 4, TY_OUT), p)
    # pockets (behind the lobe lines)
    cv.save()
    cv.clipRect(skia.Rect.MakeLTRB(TX_M0 + 4, TY_IN, TX_F1 - 4, TY_OUT))
    for j in range(int(math.floor(s)) - 1, int(math.floor(s)) + 5):
        u = pocket_u(s, j)
        if u < -0.1 or u > 1.0:
            continue
        uc = clamp(u)
        apex = TY_IN + uc * SPAN + 40
        hgt = (SPAN / N_FLIGHT) * (1 - 0.7 * uc)
        halfw = 210 * (1 - 0.45 * uc)
        xs = np.linspace(TX_SEAM - halfw, TX_SEAM + halfw, 30)
        low = np.array([chev_y(apex, x) for x in xs])
        up = low - hgt
        pts = np.vstack([np.stack([xs, low], 1), np.stack([xs[::-1], up[::-1]], 1)])
        hot = clamp(uc)
        is_focus = focus and j == 0 and t < T_POPS + 0.2
        c = mix(CYAN, AMBER, hot) if hot < 0.9 else mix(AMBER, RED, (hot - 0.9) * 10)
        al = 0.85 if (is_focus or not focus or t > T_POPS) else 0.35
        cv.drawPath(poly_path(pts), paint(c, a=al * 0.65))
        cv.drawPath(poly_path(pts), paint(c, a=al, stroke=3))
    # lobe lines (chevrons), travelling with s
    D = SPAN / N_FLIGHT
    for kk in range(-2, 8):
        apex = TY_IN + ((s % 1.0) + kk - 1) * D + 40
        for side, x0, x1 in ((-1, TX_M0, TX_SEAM), (1, TX_SEAM, TX_F1)):
            xs = np.array([x0, x1])
            ys = np.array([chev_y(apex, x) for x in xs])
            cv.drawLine(xs[0], ys[0], xs[1], ys[1], paint(hx("#0c1018"), stroke=10))
            cv.drawLine(xs[0], ys[0], xs[1], ys[1], paint(YEL if side < 0 else CYAN, a=0.75, stroke=3))
    cv.restore()
    cv.drawLine(TX_SEAM, TY_IN, TX_SEAM, TY_OUT, paint(hx("#0c1018"), stroke=3))
    # inlet arrows
    for x in (380, 540, 700):
        ph = (t * 1.5) % 1.0
        y = TY_IN - 110 + 60 * ph
        cv.drawLine(x, y - 30, x, y + 10, paint(CYAN, a=0.8 * math.sin(math.pi * ph), stroke=5))
        cv.drawPath(poly_path(np.array([[x - 12, y + 6], [x + 12, y + 6], [x, y + 24]])),
                    paint(CYAN, a=0.8 * math.sin(math.pi * ph)))
    draw_text(cv, "AIR IN", 160, TY_IN - 60, font("inter_xb", 26), CYAN, tracking=3)
    # outlet port + manifold
    port = np.array([[TX_SEAM - 70, TY_OUT + 30], [TX_SEAM + 70, TY_OUT + 30], [TX_SEAM, TY_OUT - 10]])
    cv.drawPath(poly_path(port), paint(hx("#020407")))
    man = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(TX_M0 - 30, TY_OUT + 44, TX_F1 + 30, TY_OUT + 130), 18, 18)
    cv.drawRRect(man, paint(hx("#101a29")))
    cv.drawRRect(man, paint(STEEL_D, stroke=2))
    draw_text(cv, "TO THE ENGINE", TX_F1 + 10, TY_OUT + 98, font("inter_xb", 22), MUTED, align="right", tracking=3)
    # bursts at the outlet: one per pocket opening (s crossing an integer)
    for j in range(int(math.floor(s)) - 2, int(math.floor(s)) + 1):
        age_s = s - j
        if age_s < 0:
            continue
        # time since this pocket opened
        tj = _t_of_s(j)
        age = t - tj
        if 0 <= age < 0.8:
            kk = 1 - age / 0.8
            r = 40 + 260 * (age / 0.8) ** 0.5
            cv.save()
            cv.clipRect(skia.Rect.MakeLTRB(TX_M0 - 30, TY_OUT + 44, TX_F1 + 30, TY_OUT + 130))
            cv.drawCircle(TX_SEAM, TY_OUT + 80, r, paint(AMBER, a=0.75 * kk, blur=r * 0.3))
            cv.restore()
            cv.drawCircle(TX_SEAM, TY_OUT + 20, r * 0.6, paint(AMBER, a=0.9 * kk, stroke=5))
            look.bloom(cv, TX_SEAM, TY_OUT + 22, 16 * kk + 4, hx("#fff0c0"), a=kk)
    cv.restore()


_TS = np.linspace(0, T_TOTAL + 1.0, 6000)
_SS = _SF(_TS)


def _t_of_s(sv):
    return float(np.interp(sv, _SS, _TS))


G_RECT = (170, 1268, 740, 90)


def draw_trace(cv, t, a):
    """Pressure at the outlet: one spike per pocket opening (illustrative)."""
    if a <= 0:
        return
    cv.saveLayerAlpha(None, int(255 * clamp(a)))
    brand.graph_box(cv, G_RECT, "OUTLET PRESSURE · ILLUSTRATIVE", xlabel="TIME")
    gx, gy, gw, gh = G_RECT
    t0, t1 = T_OUTLET - 0.3, T_PITCH + 0.2
    pts = []
    tn = min(t, t1)
    for tt in np.linspace(t0, tn, max(2, int(260 * (tn - t0) / (t1 - t0)))):
        v = 0.0
        for tp in puff_times():
            d = tt - tp
            if d >= 0:
                v += (d / 0.03 if d < 0.03 else math.exp(-(d - 0.03) / 0.12))
        pts.append((gx + gw * (tt - t0) / (t1 - t0), gy + gh - gh * clamp(v)))
    if len(pts) > 1:
        brand.curve(cv, np.array(pts), AMBER)
    cv.restore()


def draw_top(cv, t, k):
    if k <= 0:
        return
    dim = 1 - 0.55 * win(t, T_RE - 0.05, T_KEY + 0.2, 0.25, 0.25)
    draw_topview(cv, t, k * dim)
    draw_text(cv, "TOP VIEW · SIMPLIFIED", 90, 476, font("inter_sb", 22), MUTED, a=k * 0.9,
              tracking=3)
    # focal pocket: label + pressure bar
    u = clamp(pocket_u(s_at(t), 0))
    apex = TY_IN + u * SPAN + 40
    brand.label(cv, t, "TRAPPED AIR", (TX_SEAM + 60, apex - 40), (830, 560), AMBER, T_TRAPPED - 0.05, T_RE)
    pk = win(t, T_POCKET - 0.2, T_RE + 0.1, 0.25, 0.25) * k
    if pk > 0:
        x0, x1, y = 160, 920, 1352
        draw_text(cv, "POCKET SIZE", x0, y - 22, font("inter_xb", 22), MUTED, a=pk, tracking=3)
        draw_text(cv, "PRESSURE", x1, y - 22, font("inter_xb", 22), AMBER, a=pk, align="right", tracking=3)
        cv.drawLine(x0, y + 10, 500, y + 10, paint(hx("#263043"), a=pk, stroke=14))
        cv.drawLine(x0, y + 10, x0 + (500 - x0) * (1 - 0.75 * u), y + 10, paint(CYAN, a=pk, stroke=14))
        cv.drawLine(580, y + 10, x1, y + 10, paint(hx("#263043"), a=pk, stroke=14))
        cv.drawLine(580, y + 10, 580 + (x1 - 580) * (0.15 + 0.85 * u), y + 10, paint(AMBER, a=pk, stroke=14))
    brand.stamp(cv, t, "SQUEEZED INSIDE", T_SHRINKS - 0.05, dur=T_ENGINE_T - T_SHRINKS + 0.3, center=(540, 1236),
                color=AMBER, bg=hx("#2a1d05"))
    # rehook
    qk = win(t, T_RE + 0.05, T_KEY + 0.15, 0.25, 0.2) * k
    if qk > 0:
        draw_text(cv, "?", 540, 930, font("inter_blk", 220), YEL, a=qk, align="center", glow=14)
    brand.stamp(cv, t, "WHY A WHINE?", T_WHINE_RE - 0.4, dur=T_KEY - T_WHINE_RE + 0.5, center=(540, 1240),
                color=YEL, bg=hx("#2a2405"))
    # key: bursts
    brand.stamp(cv, t, "BURSTS", T_BURSTS - 0.05, dur=T_OUTLET - T_BURSTS + 0.1, center=(540, 1240))
    brand.label(cv, t, "OUTLET", (TX_SEAM - 30, TY_OUT + 10), (90, 1170), RED, T_OUTLET - 0.1, T_PUFF)
    draw_trace(cv, t, win(t, T_POPS - 0.25, T_PITCH + 0.2, 0.25, 0.3) * k)
    for i, (tp, lab) in enumerate(zip(puff_times(), ("POP", "1", "2", "3"))):
        kk = win(t, tp - 0.05, T_PITCH + 0.2, 0.1, 0.3) * k
        if kk > 0 and i > 0 and False:
            gx, gy, gw, gh = G_RECT
            x = gx + gw * (tp - (T_OUTLET - 0.3)) / (T_PITCH + 0.5 - T_OUTLET)
            draw_text(cv, lab, x + 6, gy - 14 + 0, font("inter_blk", 30), AMBER, a=kk, align="center")
    ck = win(t, T_PUFF - 0.1, T_PITCH + 0.2, 0.15, 0.3) * k
    if ck > 0:
        n = sum(1 for tp in puff_times()[1:] if t >= tp - 0.02)
        pill(cv, 930, 412, f"PUFFS: {n}", font("inter_blk", 40), INK, border=AMBER, a=ck, align="right",
             tracking=3, dot=AMBER)


# ================================================================== PITCH
def blower_rpm(t):
    return 24000 * ease(lin(t, T_PITCH, T_RPM + 0.1))


def draw_pitch(cv, t, k):
    if k <= 0:
        return
    v = blower_rpm(t)
    cv.saveLayerAlpha(None, int(255 * clamp(k)))
    brand.gauge(cv, 540, 720, 220, v, vmax=25000, redline=24000, step_minor=1000, step_major=5000,
                label=None, unit=None, readout="")
    draw_text(cv, "x1000", 540, 640, font("inter_sb", 22), MUTED, align="center", tracking=1)
    draw_text(cv, f"{int(round(v / 10) * 10):,}", 540, 1030, font("inter_blk", 64), INK, align="center")
    draw_text(cv, "RPM · FAST SCREW", 540, 1068, font("inter_sb", 24), MUTED, align="center", tracking=3)
    cv.restore()
    ek = win(t, T_THREE_P - 0.2, T_RESULT + 0.3, 0.2, 0.3) * k
    if ek > 0:
        pill(cv, 540, 1136, "3 PUFFS × 400 TURNS / S", font("inter_xb", 32), INK, border=AMBER, a=ek,
             align="center", tracking=2)
    nk = win(t, T_TWELVE - 0.15, T_RESULT + 0.3, 0.2, 0.3) * k
    if nk > 0:
        n = int(round(1200 * clamp(lin(t, T_TWELVE - 0.15, T_TWELVE + 0.4)) / 10) * 10)
        draw_text(cv, f"~{n:,}", 540, 1262, font("inter_blk", 96), RED, a=nk, align="center", glow=10)
        draw_text(cv, "BURSTS PER SECOND", 540, 1298, font("inter_sb", 26), MUTED, a=nk, align="center", tracking=3)
    # pulse strip: spacing tightens with speed until it reads as one tone
    sk = win(t, T_PITCH + 0.3, T_RESULT + 0.3, 0.3, 0.3) * k
    if sk > 0:
        x0, x1, y, h = 110, 970, 1372, 52
        cv.saveLayerAlpha(None, int(255 * sk))
        rr = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x0 - 20, y - h / 2 - 16, x1 + 20, y + h / 2 + 16), 16, 16)
        cv.drawRRect(rr, paint(hx("#07101a"), a=0.9))
        dens = 3 + 60 * clamp(v / 24000) ** 1.5
        xs = np.linspace(x0, x1, 700)
        ph = (xs - x0) / (x1 - x0) * dens + t * dens * 0.8
        fr = ph % 1.0
        val = np.where(fr < 0.05, fr / 0.05, np.exp(-(fr - 0.05) / 0.15))
        pts = np.stack([xs, y + h / 2 - val * h], 1)
        cv.drawPath(poly_path(pts, close=False), paint(AMBER, a=0.5, stroke=5, blur=4))
        cv.drawPath(poly_path(pts, close=False), paint(hx("#ffe0a0"), stroke=2))
        cv.restore()
    brand.stamp(cv, t, "ONE NOTE", T_NOTE - 0.1, dur=T_RESULT - T_NOTE + 0.2, center=(540, 470))


# ================================================================== RESULT
def draw_result(cv, t, k):
    if k <= 0:
        return
    cv.saveLayerAlpha(None, int(255 * k))
    xo = 30000 + 1900 * (t - T_RESULT)
    draw_city(cv, t, xo)
    s = 1.5
    x0 = 540 - 250 * s * 0.98
    pj = car_proj(x0, ROAD_Y + 60, s)
    look.soft_shadow(cv, x0 + 250 * s, ROAD_Y + 64, 560 * s, 40 * s / 0.66, a=0.6)
    hl = draw_car(cv, pj, t, spin=xo / (WHEEL_R * s) * 0.05)
    look.beam(cv, hl, (hl[0] + 560, hl[1] + 40), 8, 110, a=0.2)
    look.vignette(cv, 0.4)
    cv.restore()
    items = [("2015 HELLCAT · 2.4 L TWIN-SCREW", T_FIRST - 0.1, CYAN, 520), ("UP TO 11.6 PSI", T_PSI - 0.4, AMBER, 620),
             ("707 HP", T_HP - 0.3, RED, 720)]
    for txt, tt, c, y in items:
        kk = eback(lin(t, tt - 0.15, tt + 0.25)) * k
        if kk > 0:
            pill(cv, 540, y, txt, font("inter_blk", 40 if len(txt) < 20 else 32), INK, border=c, a=clamp(kk),
                 align="center", tracking=3, dot=c)


# ================================================================== OUTRO
def draw_outro(cv, t, k):
    if k <= 0:
        return
    ke = 1 - current.ending_k(t)
    draw_topview(cv, t, k, focus=False, ke=ke)
    rk = eback(lin(t, T_JUST - 0.2, T_JUST + 0.15)) * ke * k
    if rk > 0:
        pill(cv, 540, 1310, "NO WHISTLE · JUST BURSTS", font("inter_xb", 32), INK, border=RED, a=clamp(rk),
             align="center", tracking=2, dot=RED)


# ================================================================== header
def draw_header(cv, t):
    k = win(t, T_WHAT + 0.2, T_END, 0.3, 0.3)
    if k <= 0:
        return
    sec = [(T_WHAT, "SUPERCHARGED HEMI", RED), (T_BELT, "THE DRIVE", AMBER), (T_ROT, "TWIN SCREWS", CYAN),
           (T_TRAP, "INTERNAL SQUEEZE", AMBER), (T_KEY, "THE OUTLET", RED), (T_PITCH, "THE PITCH", RED),
           (T_RESULT, "THE RESULT", YEL), (T_OUTRO, "SUPERCHARGER WHINE", RED)]
    txt, c = "HELLCAT", RED
    for ts, s, cc in sec:
        if t >= ts - 0.1:
            txt, c = s, cc
    brand.status_pill(cv, k, txt, c)
    brand.note(cv, "ILLUSTRATION · ANIMATION SLOWED", 0.9 * k, dy=-40)


# ================================================================== draw
def draw(cv, t):
    draw_hook(cv, t, scene_k(t, S_HOOK, 0.0, 0.35))
    draw_belt_scene(cv, t, scene_k(t, S_BELT))
    draw_screws(cv, t, scene_k(t, S_SCREW))
    draw_top(cv, t, scene_k(t, S_TOP))
    draw_pitch(cv, t, scene_k(t, S_PITCH))
    draw_result(cv, t, scene_k(t, S_RESULT))
    draw_outro(cv, t, scene_k(t, S_OUT))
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
    n = int(0.02 * SR)
    x[:n] *= np.linspace(0, 1, n)
    x[-n:] *= np.linspace(1, 0, n)
    return x.astype(np.float32)


def _engine(dur, rpm_fn, whine=1.0, seed=7):
    """V8 rumble (4 soft pulses per crank turn) + supercharger whine from the pocket model:
    sharp air pulses at whine_hz(rpm), rendered as a harmonic series + pulse-gated noise."""
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    tt = np.arange(n) / SR
    rpm = rpm_fn(tt)
    # rumble
    fr = rpm * 4 / 60.0
    phr = np.cumsum(fr) / SR
    frr = phr % 1.0
    idx = np.floor(phr).astype(int)
    amp = 0.8 + 0.2 * rng.standard_normal(idx.max() + 2)[idx]
    rum = np.sin(np.pi * np.clip(frr / 0.7, 0, 1)) ** 2 * amp
    noise = rng.standard_normal(n)
    rum = _lp(rum, 600) * 1.3 + _lp(noise * rum, 400) * 0.4
    rum = rum - _lp(rum, 40)
    # whine
    fw = whine_hz(rpm)
    phw = np.cumsum(fw) / SR
    wh = np.zeros(n)
    for h_, g in ((1, 1.0), (2, 0.45), (3, 0.22), (5, 0.08)):
        wh += g * np.sin(TAU * h_ * phw)
    gate = np.exp(-((phw % 1.0) / 0.25))
    wh = wh * 0.8 + _hp(noise * gate, 1500) * 0.12
    load = np.clip((rpm - 900) / 4000, 0.25, 1.0)
    body = np.tanh(1.2 * rum) * 0.8 + whine * 0.5 * wh * load
    env = np.minimum(1, tt / 0.08) * np.minimum(1, (dur - tt) / 0.3)
    return _norm(body * env, 0.85)


def _puff():
    rng = np.random.default_rng(11)
    n = int(0.35 * SR)
    tt = np.arange(n) / SR
    x = rng.standard_normal(n) * np.exp(-tt / 0.045)
    x = _hp(_lp(x, 4000), 300) + 0.5 * np.sin(2 * np.pi * 140 * tt) * np.exp(-tt / 0.05)
    return _norm(x, 0.9)


def _make_sfx():
    import soundfile as sf
    os.makedirs(SFX_DIR, exist_ok=True)
    d_hook = T_WHAT + 0.4
    clips = {
        "hellcat_pull": _engine(d_hook, lambda tt: 1300 + 4500 * np.clip((tt - 0.15) / max(T_SINGING + 0.05, 1), 0, 1)
                                ** 1.2, seed=3),
        "hemi_idle": _engine(T_TRAP - T_WHAT + 0.3, lambda tt: 1500 + 0 * tt, whine=0.7, seed=5),
        "whine_rev": _engine(T_RESULT - T_PITCH + 0.3,
                             lambda tt: 1500 + 4600 * np.clip(tt / max(T_RPM + 0.1 - T_PITCH, 0.5), 0, 1) ** 1.2,
                             seed=13),
        "hellcat_result": _engine(T_OUTRO - T_RESULT + 0.3, lambda tt: 4800 + 900 * np.clip(tt / 3, 0, 1), seed=17),
        "outro_whine": _engine(T_END - T_OUTRO + 0.4, lambda tt: 3200 + 0 * tt, seed=19),
        "air_puff": _puff(),
    }
    for name, x in clips.items():
        sf.write(os.path.join(SFX_DIR, f"{name}.wav"), x, SR)


BEAT_ANCHOR = T_POPS
MUSIC_START = T_WHAT


def sound():
    _make_sfx()
    sfx = [(0.0, "hellcat_pull", 0.55), (T_WHAT - 0.1, "hemi_idle", 0.2), (T_PITCH, "whine_rev", 0.45),
           (T_RESULT, "hellcat_result", 0.4), (T_OUTRO, "outro_whine", 0.18),
           (T_WHINE_H - 0.05, "tick", 0.3), (T_SINGING - 0.25, "impact", 0.4), (T_HOOK_OUT - 0.1, "whoosh_big", 0.4),
           (T_BELTW, "clunk", 0.25), (T_FASTER - 0.05, "impact", 0.35), (T_ROT - 0.15, "whoosh_down", 0.3),
           (T_THREE, "tick", 0.3), (T_FIVE, "tick", 0.3), (T_TRAP - 0.15, "whoosh_down", 0.3),
           (T_SHRINKS - 0.05, "hiss", 0.3), (T_WHINE_RE - 0.4, "impact", 0.35), (T_BURSTS - 0.05, "impact", 0.4),
           (T_NOTE - 0.1, "impact", 0.4), (T_FIRST - 0.1, "whoosh_up", 0.3), (T_HP - 0.3, "impact", 0.4)]
    for tp in puff_times():
        sfx.append((tp - 0.01, "air_puff", 0.6))
    return {"build": (T_RE, T_POPS), "drop": (T_POPS, T_OUTRO - 0.05), "sfx": sfx, "music_gain": 0.55}
