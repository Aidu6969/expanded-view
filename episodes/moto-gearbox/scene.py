"""How a motorcycle (sequential) gearbox actually works: visuals + sound plan. Cues tied to narration via F(line, word).

Scenes
  HOOK  (hook, what)   RIDER'S-EYE view at a red light at night: handlebars, dash with the gear digit + green N
                       lamp, tank, left boot on the shift lever. A gear ladder on the right starts as the expected
                       N-1-2-3-4-5-6, the bottom N is struck, then N slides up between 1 and 2 as the boot lifts the
                       lever half a click (dash 1 -> N). WHY? stamp. On "what" an x-ray of the crankcase under the
                       tank shows the gearbox and the view dives into it.
  BOX   (parts..key)   FLAT FRONT SECTION (side-on): input shaft (top) with fixed gears, output shaft (below) with
                       free gears 1 / 3 | 2 / 4 and two sliding dog rings (A: 1st/3rd, B: 2nd/4th). Forks hang from the
                       rings onto a fork rod and drop their pins into the grooves of a horizontal SHIFT DRUM whose
                       grooves are drawn on the rotating cylinder (true projection: groove x = profile(drum angle)).
                       Bottom insets: SHIFT LEVER + ratchet pawl (one stroke = one step, half stroke = half step) and
                       END VIEW of the detent star (notches 1, N (shallow, half step), 2, 3, 4) with the spring roller.
                       Groove profiles: A leaves 1st during the first half-step, B reaches 2nd during the second, so at
                       the half step both rings are centred = NEUTRAL (research.md).
  STOMP (why, outro)   Top-down panic stop (bike braking toward stopped traffic, brake light), STOMP counter, two
                       gear ladders: "N AT THE BOTTOM" (5 stomps end in N, coasting, X) vs the real 1-N-2 (from 2nd a
                       full stomp passes N into 1st, the 5th stomp hits the end stop: still 1st, check).
Colours: CYAN baseline/free, RED power path/engaged/key, YEL highlights, GREEN neutral (matches the real N lamp).
Audio: synthesized twin-cylinder idle + lever ticks, ratchet, dog clunks (ElevenLabs paused).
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
T_ALMOST = F("hook", "almost")
T_NEUTRAL_H = F("hook", "neutral")
T_BOTTOM = F("hook", "bottom.")
T_HIDING = F("hook", "hiding")
T_BETWEEN_H = F("hook", "between")
T_WHY_H = F("hook", "why")
T_WAY = F("hook", "way?")
T_WHAT = L("what")["start"]
T_MOTO = F("what", "motorcycle")
T_PARTS = L("parts")["start"]
T_PAIR = F("parts", "pair")
T_MESH = F("parts", "mesh,")
T_FREELY = F("parts", "freely.")
T_DRIVES = F("parts", "drives")
T_RING = F("parts", "ring")
T_LOCKS = F("parts", "locks")
T_SHAFT = F("parts", "shaft.")
T_DRUM_L = L("drum")["start"]
T_FOOT = F("drum", "foot")
T_LEVER = F("drum", "lever")
T_RATCHET = F("drum", "ratchet")
T_DRUMW = F("drum", "drum.")
T_GROOVES = F("drum", "grooves")
T_FORKS = F("drum", "forks")
T_DOGS = F("drum", "dogs.")
T_HOW = L("how")["start"]
T_CLICK = F("how", "click")
T_STEP = F("how", "step,")
T_SKIP = F("how", "skip")
T_UP = F("how", "up")
T_HIGHER = F("how", "higher,")
T_DOWN = F("how", "down")
T_LOWER = F("how", "lower.")
T_RE = L("rehook")["start"]
T_NEU_R = F("rehook", "neutral")
T_KEY = L("key")["start"]
T_ISNT = F("key", "isn't")
T_GEARK = F("key", "gear")
T_STOP = F("key", "stop")
T_HALFWAY = F("key", "halfway")
T_EVERY = F("key", "every")
T_FREE = F("key", "free.")
T_LIFT = F("key", "lift")
T_HALFK = F("key", "half")
T_LAND = F("key", "land")
T_WHY = L("why")["start"]
T_PANIC = F("why", "panic")
T_STOMP1 = F("why", "stomp")
T_DOWNW = F("why", "down")
T_AGAIN1 = F("why", "again")
T_AND = F("why", "and")
T_AGAIN2 = F("why", "again.")
T_IFN = F("why", "if")
T_COAST = F("why", "coast")
T_BRAKING = F("why", "braking.")
T_THIS = F("why", "this")
T_FINDS = F("why", "finds")
T_FIRSTW = F("why", "first.")
T_OUTRO = L("outro")["start"]
T_STOMPO = F("outro", "stomp")
T_HALFO = F("outro", "half")

S_HOOK = (0.0, T_PARTS + 0.3)
S_BOX = (T_PARTS - 0.3, T_WHY + 0.4)
S_STOMP = (T_WHY - 0.3, T_END + 0.8)


def appear(t, t0, d=0.35):
    return eout(lin(t, t0 - 0.12, t0 + d))


C_GEAR = hx("#aeb9ca")
C_GEAR_D = hx("#5d6879")
C_RING = hx("#8fa0b8")
C_DRUM = hx("#7d8798")
GRN = GREEN

# ================================================================== mechanism model
# ---- gearbox geometry (screen px, flat section). Input shaft above, output shaft below, CD = pitch r_in + r_out.
Y_IN, Y_OUT = 590.0, 740.0
CD = Y_OUT - Y_IN
GEARS = {   # gear: (x, r_in, r_out)
    "1": (200.0, 38.0, 112.0),
    "3": (344.0, 64.0, 86.0),
    "2": (560.0, 52.0, 98.0),
    "4": (704.0, 72.0, 78.0),
}
for _g, (_x, _ri, _ro) in GEARS.items():
    assert abs(_ri + _ro - CD) < 1e-6
GW = 24.0                      # gear half width
RINGS = {"A": (272.0, "1", "3"), "B": (632.0, "2", "4")}   # ring centre x, gear on its left, gear on its right
RW, R_RING = 16.0, 30.0
TRAVEL = 30.0                  # ring travel to full engagement
DOG = 10.0                     # dog length beyond the ring face
for _r, (_x, _gl, _gr) in RINGS.items():
    assert abs((_x - GEARS[_gl][0]) - 72.0) < 1e-6 and abs((GEARS[_gr][0] - _x) - 72.0) < 1e-6
ENGAGE = TRAVEL - 4.0          # dogs overlap the gear's dog windows beyond this offset
X_SH0, X_SH1 = 110.0, 930.0

# ---- shift drum (horizontal, under the forks)
DY, DR = 1022.0, 56.0
DX0, DX1 = 150.0, 790.0
Y_ROD = 900.0
STEP = math.radians(60.0)      # drum rotation per full click


def _ramp(p, a, b):
    return ease(clamp((p - a) / (b - a)))


def groove(track, p):
    """Fork offset (px along the shaft) of each drum track at drum position p (0 = 1st, 0.5 = N, 1 = 2nd, 2 = 3rd,
    3 = 4th). A carries the 1st/3rd ring, B the 2nd/4th ring."""
    T = TRAVEL
    if track == "A":
        return -T * (1 - _ramp(p, 0.0, 0.5)) + T * _ramp(p, 1.5, 2.0) - T * _ramp(p, 2.0, 2.5)
    return -T * _ramp(p, 0.5, 1.0) + T * _ramp(p, 1.0, 1.5) + T * _ramp(p, 2.5, 3.0)


# ---- drum position timeline (steps). One click = 1 step, half click = 0.5.
CLICK_D = 0.42


def _clk(t0, frm, to, d=CLICK_D):
    return [(t0 - 0.02, frm), (t0 + d, to)]


P_KEYS = ([(0.0, 0.5), (T_LOCKS - 0.15, 0.5), (T_LOCKS + 0.45, 0.0)]
          + _clk(T_CLICK, 0.0, 1.0) + _clk(T_HIGHER - 0.25, 1.0, 2.0) + _clk(T_LOWER - 0.25, 2.0, 1.0)
          + _clk(T_NEU_R - 0.2, 1.0, 0.0) + _clk(T_HALFWAY, 0.0, 0.5, 0.9) + [(T_TOTAL + 1, 0.5)])
# lever strokes: (start, direction +1 up / -1 down, size 1 full / 0.5 half)
STROKES = [(T_CLICK, +1, 1.0), (T_HIGHER - 0.25, +1, 1.0), (T_LOWER - 0.25, -1, 1.0), (T_NEU_R - 0.2, -1, 1.0),
           (T_HALFWAY, +1, 0.5)]


def drum_p(t):
    ks = sorted(P_KEYS)
    return smooth(t, ks)


def offsets(t):
    p = drum_p(t)
    return {"A": groove("A", p), "B": groove("B", p)}


def engaged(t):
    o = offsets(t)
    if o["A"] < -ENGAGE:
        return "1"
    if o["A"] > ENGAGE:
        return "3"
    if o["B"] < -ENGAGE:
        return "2"
    if o["B"] > ENGAGE:
        return "4"
    return "N"


def gear_text(t):
    g = engaged(t)
    if g != "N":
        return g
    p = drum_p(t)
    return "N" if abs(p - 0.5) < 0.12 else "–"


def lever_angle(t):
    """Lever deflection: +1 = full up stroke, -1 = full down; returns to centre after each stroke (spring)."""
    a = 0.0
    for t0, d, s in STROKES:
        a += d * s * win(t, t0 - 0.05, t0 + 0.55, 0.16, 0.25)
    return a


# ---- speeds (visual rad/s): input shaft turns steadily; free output gears at w_in * r_in / r_out; the output
# shaft follows whichever gear is locked, and keeps turning (coasting) in neutral.
W_IN = 2.2


def w_gear_out(g):
    x, ri, ro = GEARS[g]
    return W_IN * ri / ro


def _series():
    dt = 1.0 / 240
    ts = np.arange(0, T_TOTAL + 1.0, dt)
    w_out = np.zeros_like(ts)
    w = 0.0
    for i, x in enumerate(ts):
        g = engaged(x)
        if g != "N":
            w = w_gear_out(g)
        else:
            w = w * (1 - 0.15 * dt)      # coasting
        w_out[i] = w
    th_out = np.concatenate([[0.0], np.cumsum(w_out[:-1]) * dt])
    return ts, w_out, th_out


_TS, _WOUT, _THOUT = _series()


def th_in(t):
    return W_IN * t


def th_out_shaft(t):
    return float(np.interp(t, _TS, _THOUT))


def th_gear_out(g, t):
    # meshing: free output gear turns the other way at the gear ratio; when its ring locks it, it turns with the
    # shaft (which then has the same speed, so the angle stays continuous enough to read)
    return -th_in(t) * GEARS[g][1] / GEARS[g][2]


def check_physics():
    bad = []
    for p in np.linspace(0, 3, 301):
        oa, ob = groove("A", p), groove("B", p)
        if abs(oa) > ENGAGE and abs(ob) > ENGAGE:
            bad.append(f"two gears engaged at p={p:.2f}")
            break
    if abs(groove("A", 0.5)) > 0.5 or abs(groove("B", 0.5)) > 0.5:
        bad.append("not neutral at the half step")
    want = {0.0: "1", 1.0: "2", 2.0: "3", 3.0: "4"}
    for p, g in want.items():
        oa, ob = groove("A", p), groove("B", p)
        got = "1" if oa < -ENGAGE else "3" if oa > ENGAGE else "2" if ob < -ENGAGE else "4" if ob > ENGAGE else "N"
        if got != g:
            bad.append(f"p={p}: {got} != {g}")
    # each lever stroke changes the drum by exactly its size
    for t0, d, s in STROKES:
        dp = drum_p(t0 + 1.0) - drum_p(t0 - 0.1)
        if abs(dp - d * s) > 1e-3:
            bad.append(f"stroke at {t0:.2f} moved the drum {dp:+.2f}, not {d * s:+.2f}")
    if engaged(T_FREE) != "N" or engaged(T_DRUM_L) != "1":
        bad.append("timeline gear states wrong")
    return bad


assert not check_physics(), check_physics()


# ================================================================== drawing helpers (flat section)
def rect(cv, x0, y0, x1, y1, c, a=1.0, r=4.0):
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x0, y0, x1, y1), r, r), paint(c, a=a))


def rect_s(cv, x0, y0, x1, y1, c, a=1.0, w=2.0, r=4.0, glow=0.0):
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x0, y0, x1, y1), r, r)
    if glow > 0:
        cv.drawRRect(rr, paint(c, a=0.6 * a * glow, stroke=w + 6, blur=8))
    cv.drawRRect(rr, paint(c, a=a, stroke=w))


def cyl_fill(cv, x0, x1, cy, r, base, a=1.0):
    """Horizontal cylinder seen side-on: shaded band."""
    g = skia.Paint(AntiAlias=True)
    g.setShader(lin_grad((0, cy - r), (0, cy + r), [shade(base, 1.25), base, shade(base, 0.45)], [0.0, 0.35, 1.0]))
    g.setAlphaf(a)
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x0, cy - r, x1, cy + r), min(6, r), min(6, r)), g)


def spin_marks(cv, x0, x1, cy, r, th, n, c, a=1.0, w=2.0):
    """Lines across a horizontal round part at angles th + k*2pi/n (near half only) so rotation reads."""
    for k in range(n):
        b = th + k * TAU / n
        vis = math.cos(b)
        if vis <= 0.05:
            continue
        y = cy + r * math.sin(b) * 0.96
        cv.drawLine(x0 + 2, y, x1 - 2, y, paint(c, a=a * vis, stroke=w))


def draw_gear_side(cv, x, cy, r, th, n, base, a=1.0, rim=None, glow=0.0):
    cyl_fill(cv, x - GW, x + GW, cy, r, base, a)
    spin_marks(cv, x - GW, x + GW, cy, r, th, n, shade(base, 0.45), a=0.8 * a, w=2.2)
    if rim is not None:
        rect_s(cv, x - GW, cy - r, x + GW, cy + r, rim, a=a, w=2.2, glow=glow)
    else:
        rect_s(cv, x - GW, cy - r, x + GW, cy + r, shade(base, 0.6), a=0.6 * a, w=1.5)


# ================================================================== BOX scene
def box_hl(t):
    return {
        "mesh": win(t, T_PAIR - 0.1, T_FREELY + 0.6, 0.25, 0.4),
        "ring": win(t, T_RING - 0.1, T_SHAFT + 0.6, 0.2, 0.4),
        "drum": win(t, T_DRUMW - 0.15, T_GROOVES + 0.4, 0.2, 0.3),
        "grooves": win(t, T_GROOVES - 0.1, T_FORKS + 0.4, 0.2, 0.3),
        "forks": win(t, T_FORKS - 0.1, T_DOGS + 0.4, 0.2, 0.3),
        "dogs": win(t, T_DOGS - 0.1, T_HOW + 0.3, 0.2, 0.3),
        "free": win(t, T_EVERY - 0.1, T_LIFT + 0.2, 0.2, 0.3),
        "nstop": win(t, T_STOP - 0.1, T_WHY, 0.2, 0.3),
    }


def k_drum(t):
    return appear(t, T_DRUMW - 0.25, 0.5)


def k_forks(t):
    return appear(t, T_GROOVES - 0.2, 0.5)


def k_lever(t):
    return appear(t, T_LEVER - 0.15, 0.4)


def draw_box(cv, t, a):
    if a <= 0:
        return
    h = box_hl(t)
    o = offsets(t)
    eng = engaged(t)
    p = drum_p(t)
    ti, to_ = th_in(t), th_out_shaft(t)
    cv.saveLayerAlpha(None, int(255 * clamp(a)))
    # ---- casing outline (section)
    cs = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(90, 470, 950, 1100), 34, 34)
    cv.drawRRect(cs, paint(hx("#0d1626"), a=0.75))
    cv.drawRRect(cs, paint(hx("#2c3a52"), stroke=2.5))
    draw_text(cv, "CRANKCASE · SECTION", 112, 500, font("inter_xb", 18), MUTED, a=0.9, tracking=3)

    # ---- shafts
    cyl_fill(cv, 70, X_SH1 - 70, Y_IN, 11, STEEL)
    spin_marks(cv, 70, X_SH1 - 70, Y_IN, 11, ti, 3, STEEL_D, a=0.8)
    cyl_fill(cv, X_SH0 + 30, X_SH1 + 10, Y_OUT, 13, STEEL)
    spin_marks(cv, X_SH0 + 30, X_SH1 + 10, Y_OUT, 13, to_, 3, STEEL_D, a=0.8)
    # clutch stub (left) and sprocket (right)
    cyl_fill(cv, 60, 96, Y_IN, 52, hx("#4b5566"))
    rect_s(cv, 60, Y_IN - 52, 96, Y_IN + 52, MUTED, a=0.8, w=1.6)
    cyl_fill(cv, X_SH1 - 16, X_SH1 + 6, Y_OUT, 46, hx("#3b4352"))
    spin_marks(cv, X_SH1 - 16, X_SH1 + 6, Y_OUT, 46, to_, 14, hx("#20262f"), a=0.9, w=3)
    rect_s(cv, X_SH1 - 16, Y_OUT - 46, X_SH1 + 6, Y_OUT + 46, MUTED, a=0.8, w=1.6)

    # ---- gear pairs
    hm = h["mesh"]
    for g, (x, ri, ro) in GEARS.items():
        locked = (eng == g)
        rim_i = mix(CYAN, YEL, hm) if hm > 0.02 else None
        rim_o = mix(CYAN, YEL, hm) if hm > 0.02 else None
        glow = 0.5 * hm
        if locked:
            rim_i, rim_o, glow = RED, RED, 0.7
        draw_gear_side(cv, x, Y_IN, ri, ti, 10, C_GEAR, rim=rim_i, glow=glow)
        draw_gear_side(cv, x, Y_OUT, ro, th_gear_out(g, t), 14, hx("#c2cbd8") if locked else hx("#9eaabb"),
                       rim=rim_o, glow=glow)
        # bore gap: free gears ride on a bush (dark ring around the shaft)
        if not locked:
            rect(cv, x - GW + 2, Y_OUT - 17, x + GW - 2, Y_OUT + 17, hx("#0b111c"), a=0.85, r=3)
            cyl_fill(cv, x - GW + 2, x + GW - 2, Y_OUT, 12, STEEL)
            spin_marks(cv, x - GW + 2, x + GW - 2, Y_OUT, 12, to_, 3, STEEL_D, a=0.8)
        # gear number tag
        draw_text(cv, {"1": "1ST", "2": "2ND", "3": "3RD", "4": "4TH"}[g], x, Y_OUT + ro + 30, font("inter_xb", 22),
                  RED if locked else INK, a=0.95, align="center", tracking=2)

    # ---- dog rings (splined to the output shaft: they turn with it)
    hr = max(h["ring"], h["dogs"])
    for nm, (xc, gl, gr) in RINGS.items():
        x = xc + o[nm]
        on = abs(o[nm]) > ENGAGE
        c = RED if on else (mix(CYAN, YEL, hr) if hr > 0.02 else hx("#55627a"))
        if h["free"] > 0.02:
            c = mix(c, GRN, h["free"])
        cyl_fill(cv, x - RW, x + RW, Y_OUT, R_RING, C_RING)
        spin_marks(cv, x - RW, x + RW, Y_OUT, R_RING, to_, 8, hx("#55627a"), a=0.9)
        # fork groove in the ring
        rect(cv, x - 5, Y_OUT - R_RING, x + 5, Y_OUT + R_RING, hx("#3a4456"), a=0.9, r=2)
        # dogs on both faces, at rotating angles (near half)
        for k in range(4):
            b = to_ + k * TAU / 4
            vis = math.cos(b)
            if vis <= 0.1:
                continue
            y = Y_OUT + (R_RING - 9) * math.sin(b)
            for sgn in (-1, 1):
                xa = x + sgn * RW
                xb = xa + sgn * DOG
                rect(cv, min(xa, xb), y - 5, max(xa, xb), y + 5, mix(C_RING, c, 0.6), a=vis)
        rect_s(cv, x - RW, Y_OUT - R_RING, x + RW, Y_OUT + R_RING, c, a=1.0, w=2.2 + 1.2 * hr,
               glow=max(hr, 0.6 if on else 0.0, h["free"]))

    # ---- power path (red): clutch -> input shaft -> engaged pair -> ring -> output shaft -> sprocket
    k_pw = appear(t, T_LOCKS + 0.35, 0.5) * (1 - h["free"])
    if eng != "N" and k_pw > 0.02:
        x = GEARS[eng][0]
        path = [(78, Y_IN), (x, Y_IN), (x, Y_OUT), (X_SH1 - 5, Y_OUT)]
        brand.curve(cv, np.array(path, float), RED, a=0.85 * k_pw, width=4.5)
    if eng == "N" and t > T_HALFWAY:
        # neutral: power reaches the input gears only; the output side coasts
        brand.curve(cv, np.array([(78, Y_IN), (X_SH1 - 80, Y_IN)], float), RED, a=0.6 * appear(t, T_FREE, 0.4),
                    width=4.5)

    # ---- forks, rod, drum
    kf = k_forks(t)
    kd = k_drum(t)
    if kd > 0:
        draw_drum(cv, t, kd, p, h)
    if kf > 0:
        cv.drawLine(DX0 - 20, Y_ROD, DX1 + 20, Y_ROD, paint(STEEL, a=kf, stroke=8))
        for nm, (xc, gl, gr) in RINGS.items():
            x = xc + o[nm]
            c = mix(STEEL, YEL, h["forks"]) if h["forks"] > 0.02 else STEEL
            pth = skia.Path()
            pth.moveTo(x - 12, Y_OUT + R_RING - 6)
            pth.lineTo(x - 12, Y_ROD - 22)
            pth.lineTo(x - 26, Y_ROD + 14)
            pth.lineTo(x - 10, DY - 6)
            pth.lineTo(x + 10, DY - 6)
            pth.lineTo(x + 26, Y_ROD + 14)
            pth.lineTo(x + 12, Y_ROD - 22)
            pth.lineTo(x + 12, Y_OUT + R_RING - 6)
            pth.close()
            cv.drawPath(pth, paint(mix(hx("#5d6879"), c, 0.35), a=kf))
            cv.drawPath(pth, paint(c, a=kf, stroke=2.2))
            # claw tips in the ring groove
            rect(cv, x - 5, Y_OUT + R_RING - 22, x + 5, Y_OUT + R_RING - 2, c, a=kf, r=2)
            # pin in the drum groove
            cv.drawCircle(x, DY, 9, paint(YEL if h["grooves"] > 0.05 else INK, a=kf))
            cv.drawCircle(x, DY, 9, paint(hx("#0b111c"), a=kf, stroke=2))
    cv.restore()


def draw_drum(cv, t, k, p, h):
    phi = p * STEP
    g = skia.Paint(AntiAlias=True)
    g.setShader(lin_grad((0, DY - DR), (0, DY + DR), [shade(C_DRUM, 1.35), C_DRUM, shade(C_DRUM, 0.4)],
                         [0.0, 0.4, 1.0]))
    g.setAlphaf(k)
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(DX0, DY - DR, DX1, DY + DR), 10, 10)
    cv.drawRRect(rr, g)
    hd = h["drum"]
    cv.drawRRect(rr, paint(mix(MUTED, YEL, hd), a=k, stroke=2 + 2 * hd))
    if hd > 0.02:
        cv.drawRRect(rr, paint(YEL, a=0.4 * hd * k, stroke=8, blur=10))
    # spindle ends
    cyl_fill(cv, DX0 - 26, DX0, DY, 14, STEEL, k)
    cyl_fill(cv, DX1, DX1 + 40, DY, 14, STEEL, k)
    # grooves: profile at drum angle psi, drawn where the surface faces us. psi in steps from -0.6 to 3.6
    hg = h["grooves"]
    for nm, (xc, gl, gr) in RINGS.items():
        pts, vis = [], []
        for ps in np.linspace(-0.8, 3.8, 260):
            alpha = (ps - p) * STEP          # 0 = facing us (pin)
            if math.cos(alpha) <= 0.02:
                pts.append(None)
                continue
            y = DY + DR * math.sin(alpha)
            x = xc + groove(nm, clamp(ps, 0.0, 3.0))
            pts.append((x, y, math.cos(alpha)))
        seg = []
        for q in pts + [None]:
            if q is None:
                if len(seg) > 1:
                    arr = np.array([(s[0], s[1]) for s in seg])
                    vmean = float(np.mean([s[2] for s in seg]))
                    pth = poly_path(arr, close=False)
                    cv.drawPath(pth, paint(hx("#1a1f29"), a=k * min(1, 0.4 + vmean), stroke=13, cap=skia.Paint.kRound_Cap))
                    cv.drawPath(pth, paint(mix(hx("#3b4352"), YEL, hg), a=k * vmean, stroke=3))
                    if hg > 0.02:
                        cv.drawPath(pth, paint(YEL, a=0.5 * hg * k, stroke=10, blur=8))
                seg = []
            else:
                seg.append(q)
    # step ticks on the drum's right end ring (rotate with it)
    for ps, lab in ((0.0, "1"), (0.5, "N"), (1.0, "2"), (2.0, "3"), (3.0, "4")):
        alpha = (ps - p) * STEP
        c_ = math.cos(alpha)
        if c_ <= 0.15:
            continue
        y = DY + DR * math.sin(alpha)
        draw_text(cv, lab, DX1 - 22, y + 8, font("inter_xb", 20), GRN if lab == "N" else INK, a=k * c_,
                  align="center")


# ---- insets: shift lever + ratchet, detent star end view
LV = (70.0, 1118.0, 470.0, 1390.0)
ST = (490.0, 1118.0, 940.0, 1390.0)


def inset_box(cv, r, title, k):
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(*r), 22, 22)
    cv.drawRRect(rr, paint(hx("#000000"), a=0.4 * k, blur=14))
    cv.drawRRect(rr, paint(hx("#0b111c"), a=0.95 * k))
    cv.drawRRect(rr, paint(hx("#2c3a52"), a=k, stroke=2))
    draw_text(cv, title, r[0] + 20, r[1] + 32, font("inter_xb", 18), MUTED, a=k, tracking=3)


def draw_lever_inset(cv, t, k):
    if k <= 0:
        return
    inset_box(cv, LV, "SHIFT LEVER + RATCHET", k)
    la = lever_angle(t)
    px, py = 330.0, 1262.0                   # lever pivot (shift shaft)
    ang = -math.radians(16) * la             # up stroke rotates the toe end up
    # lever arm toward the toe peg (left)
    ex, ey = px - 210 * math.cos(-ang), py - 210 * math.sin(-ang)
    cv.drawLine(px, py, ex, ey, paint(STEEL, a=k, stroke=14, cap=skia.Paint.kRound_Cap))
    cv.drawCircle(ex, ey, 16, paint(hx("#4b5566"), a=k))
    cv.drawCircle(ex, ey, 16, paint(MUTED, a=k, stroke=2))
    # pawl arm on the shift shaft, pushing a pin on the drum gear (schematic)
    cv.drawCircle(px, py, 16, paint(hx("#6d7687"), a=k))
    pa = -math.pi / 2 + ang * 1.6
    qx, qy = px + 62 * math.cos(pa) + 40, py + 62 * math.sin(pa)
    kr = max(win(t, T_RATCHET - 0.1, T_DRUMW + 0.4, 0.2, 0.3), 0.0)
    c_p = mix(STEEL, YEL, kr)
    cv.drawLine(px, py, qx, qy, paint(c_p, a=k, stroke=8, cap=skia.Paint.kRound_Cap))
    # ratchet wheel (pins) turned by the pawl, turns with the drum
    rx, ry, rr_ = 420.0, 1220.0, 34.0
    cv.drawCircle(rx, ry, rr_, paint(hx("#3b4352"), a=k))
    cv.drawCircle(rx, ry, rr_, paint(c_p, a=k, stroke=2))
    phi = drum_p(t) * STEP
    for j in range(6):
        b = phi + j * TAU / 6
        cv.drawCircle(rx + (rr_ - 8) * math.cos(b), ry + (rr_ - 8) * math.sin(b), 5, paint(INK, a=k))
    # up/down hint + stroke size
    up = max(0.0, la)
    dn = max(0.0, -la)
    draw_text(cv, "UP", 120, 1186, font("inter_xb", 20), mix(MUTED, RED, clamp(up * 2)), a=k, tracking=2)
    draw_text(cv, "DOWN", 120, 1366, font("inter_xb", 20), mix(MUTED, RED, clamp(dn * 2)), a=k, tracking=2)
    kh = win(t, T_HALFWAY - 0.1, T_WHY, 0.2, 0.3)
    if kh > 0:
        pill(cv, 330, 1352, "½ CLICK", font("inter_xb", 22), INK, border=GRN, a=k * kh, align="center", tracking=2)
    kc = win(t, T_CLICK - 0.1, T_RE, 0.2, 0.3)
    if kc > 0 and kh < 0.5:
        pill(cv, 330, 1352, "1 CLICK = 1 STEP", font("inter_xb", 20), INK, border=YEL, a=k * kc, align="center",
             tracking=2)


def draw_star_inset(cv, t, k):
    if k <= 0:
        return
    inset_box(cv, ST, "DRUM END · DETENT", k)
    cx, cy, R = 640.0, 1268.0, 92.0
    phi = drum_p(t) * STEP
    hn = box_hl(t)["nstop"]
    # star: notch at each position; the half-step (N) notch is shallow
    pos = [(0.0, "1", 1.0), (0.5, "N", 0.45), (1.0, "2", 1.0), (2.0, "3", 1.0), (3.0, "4", 1.0)]
    pts = []
    for th in np.linspace(0, TAU, 360, endpoint=False):
        r = R
        for ps, lab, dpth in pos:
            ang = -math.pi / 2 + (ps * STEP - phi)          # notch at the top when ps == p
            d = math.atan2(math.sin(th - ang), math.cos(th - ang))
            r -= 20 * dpth * max(0.0, 1 - (d / 0.16) ** 2)
        pts.append((cx + r * math.cos(th), cy + r * math.sin(th)))
    pth = poly_path(np.array(pts))
    cv.drawPath(pth, paint(hx("#5d6879"), a=k))
    cv.drawPath(pth, paint(MUTED, a=k, stroke=2))
    cv.drawCircle(cx, cy, 14, paint(STEEL, a=k))
    for ps, lab, dpth in pos:
        ang = -math.pi / 2 + (ps * STEP - phi)
        lx, ly = cx + (R - 44) * math.cos(ang), cy + (R - 44) * math.sin(ang)
        on = lab == "N"
        c = GRN if on else INK
        if on and hn > 0.02:
            cv.drawCircle(lx, ly - 8, 22, paint(GRN, a=0.35 * hn * k, blur=8))
        draw_text(cv, lab, lx, ly, font("inter_xb", 24), c, a=k, align="center")
    # spring-loaded roller pressing on the top
    top = cy - R
    p = drum_p(t)
    # roller sits deeper when in a notch
    near = min(abs(p - q) for q, _, _ in pos)
    dep = [d for q, _, d in pos if abs(p - q) == near][0]
    rd = 20 * dep * max(0.0, 1 - (near * STEP / 0.16) ** 2)
    ry = top - 14 + rd
    cv.drawLine(cx, ry - 14, cx, ST[1] + 50, paint(AMBER, a=k, stroke=3))
    for j in range(5):
        yy = ST[1] + 52 + j * (ry - 14 - ST[1] - 52) / 5
        cv.drawLine(cx - 12, yy, cx + 12, yy + (ry - 14 - ST[1] - 52) / 10, paint(AMBER, a=k, stroke=3))
    cv.drawCircle(cx, ry, 14, paint(INK, a=k))
    cv.drawCircle(cx, ry, 14, paint(hx("#0b111c"), a=k, stroke=2))
    # side text
    tx = 770
    draw_text(cv, "GEAR", tx, 1190, font("inter_xb", 18), MUTED, a=k, tracking=3)
    gt = gear_text(t)
    draw_text(cv, gt, tx, 1290, font("inter_blk", 96), GRN if gt == "N" else (RED if gt != "–" else MUTED), a=k,
              glow=12 if gt == "N" else None)
    if hn > 0.02:
        draw_text(cv, "HALF STEP", tx, 1340, font("inter_xb", 20), GRN, a=k * hn, tracking=2)
        draw_text(cv, "STOP", tx, 1366, font("inter_xb", 20), GRN, a=k * hn, tracking=2)


def draw_box_labels(cv, t, a):
    if a <= 0:
        return
    o = offsets(t)
    brand.label(cv, t, "ALWAYS IN MESH", (GEARS["2"][0] + GW, Y_IN + GEARS["2"][1] - 6), (930, 470), YEL,
                T_MESH - 0.15, T_DRIVES, align="right")
    brand.label(cv, t, "SPINNING FREE", (GEARS["4"][0] + GW, Y_OUT + 40), (930, 880), CYAN, T_FREELY - 0.1,
                T_RING + 0.2, align="right")
    xa = RINGS["A"][0] + o["A"]
    brand.label(cv, t, "DOG RING", (xa + RW, Y_OUT - R_RING + 4), (430, 470), YEL, T_RING - 0.05, T_SHAFT + 0.5)
    brand.label(cv, t, "SHIFT DRUM", (DX1 - 80, DY + DR - 10), (930, 1110), YEL, T_DRUMW - 0.1, T_FORKS,
                align="right")
    brand.label(cv, t, "GROOVES", (RINGS["B"][0] + o["B"], DY - 30), (930, 960), YEL, T_GROOVES - 0.05,
                T_DOGS + 0.2, align="right")
    xb = RINGS["B"][0] + o["B"]
    brand.label(cv, t, "FORK", (xb + 16, Y_ROD - 40), (930, 880), YEL, T_FORKS - 0.05, T_HOW + 0.3, align="right")
    brand.label(cv, t, "LOCKED", (xa - RW - 6, Y_OUT), (110, 880), RED, T_LOCKS + 0.2, T_DRUM_L + 0.3)
    # "can't skip" chip
    k = win(t, T_SKIP - 0.1, T_UP, 0.2, 0.3) * a
    if k > 0:
        pill(cv, 540, 1080, "2ND → 4TH?  NO: ONE STEP AT A TIME", font("inter_xb", 24), INK, border=RED, a=k,
             align="center", tracking=1.5)
    k = win(t, T_FREE - 0.1, T_WHY - 0.1, 0.2, 0.3) * a
    if k > 0:
        pill(cv, 540, 1080, "NO DOGS ENGAGED · OUTPUT COASTS", font("inter_xb", 24), INK, border=GRN, a=k,
             align="center", tracking=1.5, dot=GRN)


# ================================================================== HOOK: rider's-eye view at a red light
def ladder_pos(t):
    """Box index (0 = bottom) of each ladder entry over the hook. N slides from the bottom to between 1 and 2."""
    s = ease(lin(t, T_HIDING - 0.15, T_BETWEEN_H + 0.3))
    pos = {"N": 0 + s * 1, "1": 1 - s * 1}
    for i in range(2, 7):
        pos[str(i)] = float(i)
    return pos


def draw_ladder(cv, x, y_bot, entries, pos, cur, k, box_h=54, gap=62, w=120, hl=None, bad=None, cur_c=RED):
    """Vertical shift ladder: entries drawn at y_bot - pos*gap; `cur` = name highlighted as the current gear."""
    if k <= 0:
        return
    for nm in entries:
        y = y_bot - pos[nm] * gap
        on = nm == cur
        c = GRN if nm == "N" else INK
        bg = hx("#0b111c")
        border = hx("#3a4252")
        if on:
            border = cur_c
            bg = mix(bg, cur_c, 0.25)
        if hl and nm in hl:
            border = hl[nm]
        r = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - w / 2, y - box_h / 2, w, box_h), 14, 14)
        if on:
            cv.drawRRect(r, paint(cur_c, a=0.4 * k, blur=12))
        cv.drawRRect(r, paint(bg, a=0.95 * k))
        cv.drawRRect(r, paint(border, a=k, stroke=2.6))
        draw_text(cv, nm, x, y + 15, font("inter_blk", 40), c, a=k, align="center")
        if bad and nm in bad and bad[nm] > 0:
            cross_icon(cv, x + w / 2 + 26, y, 18, RED, a=k * bad[nm])


def draw_city(cv, t):
    look.night_sky(cv, horizon=760, glow=hx("#ff4a3d"), glow_a=0.22, seed=21, stars=60, t=t)
    rng = np.random.default_rng(4)
    x = -20
    while x < W + 40:
        w = rng.uniform(70, 150)
        hgt = rng.uniform(120, 330)
        cv.drawRect(skia.Rect.MakeLTRB(x, 760 - hgt, x + w, 760), paint(hx("#0c1424")))
        for j in range(int(hgt // 34)):
            for i in range(int(w // 30)):
                if rng.random() < 0.3:
                    cv.drawRect(skia.Rect.MakeXYWH(x + 8 + i * 30, 760 - hgt + 12 + j * 34, 12, 16),
                                paint(hx("#e8c67a"), a=0.35))
        x += w + rng.uniform(4, 18)
    g = skia.Paint()
    g.setShader(lin_grad((0, 760), (0, H), [hx("#202633"), hx("#0b0d12")]))
    cv.drawRect(skia.Rect.MakeLTRB(0, 760, W, H), g)
    # stop line + lane marks receding
    cv.drawRect(skia.Rect.MakeLTRB(280, 800, 800, 812), paint(hx("#d9dde4"), a=0.6))
    # traffic light (red)
    tx, ty = 900, 560
    cv.drawLine(tx, ty + 70, tx, 760, paint(hx("#1b2333"), stroke=10))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(tx - 30, ty - 78, 60, 150), 12, 12), paint(hx("#111722")))
    for j, c in enumerate((RED, hx("#3a2a10"), hx("#10301c"))):
        cv.drawCircle(tx, ty - 46 + j * 46, 17, paint(c))
    look.bloom(cv, tx, ty - 46, 44, RED, a=0.9)
    look.wet_reflection(cv, tx, 800, 1000, 60, RED, a=0.25)


def draw_bike_pov(cv, t, lever):
    # tank (from above, rider's eye)
    tank = skia.Path()
    tank.moveTo(330, 1500)
    tank.cubicTo(300, 1150, 360, 930, 450, 880)
    tank.lineTo(630, 880)
    tank.cubicTo(720, 930, 780, 1150, 750, 1500)
    tank.close()
    g = skia.Paint(AntiAlias=True)
    g.setShader(lin_grad((330, 0), (750, 0), [hx("#0e2a4a"), hx("#2f6fb0"), hx("#123459")], [0.0, 0.45, 1.0]))
    cv.drawPath(tank, g)
    cv.drawPath(tank, paint(hx("#8fc2ff"), a=0.5, stroke=2.5))
    cv.drawLine(540, 900, 540, 1480, paint(hx("#ffffff"), a=0.12, stroke=18))
    cv.drawCircle(540, 990, 44, paint(hx("#1b2333")))
    cv.drawCircle(540, 990, 44, paint(hx("#8d97ab"), a=0.7, stroke=3))
    cv.drawCircle(540, 990, 30, paint(hx("#5a6375"), a=0.8, stroke=2))
    # handlebars + grips
    bar = skia.Path()
    bar.moveTo(80, 820)
    bar.cubicTo(280, 760, 400, 790, 540, 800)
    bar.cubicTo(680, 790, 800, 760, 1000, 820)
    cv.drawPath(bar, paint(hx("#2b3240"), stroke=26, cap=skia.Paint.kRound_Cap))
    cv.drawPath(bar, paint(hx("#5a6375"), a=0.6, stroke=3))
    for gx_ in (60, 1020):
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(gx_ - 60, 790, 120, 60), 24, 24), paint(hx("#14171d")))
    # dash
    dx, dy_, dw, dh = 390, 560, 300, 200
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(dx, dy_, dw, dh), 30, 30)
    cv.drawRRect(rr, paint(hx("#000000"), a=0.6, blur=14))
    cv.drawRRect(rr, paint(hx("#05070b")))
    cv.drawRRect(rr, paint(hx("#3a4252"), stroke=3))
    nlit = ease(lin(t, T_HIDING + 0.15, T_HIDING + 0.3))
    gtxt = "N" if nlit > 0.5 else "1"
    draw_text(cv, gtxt, dx + 95, dy_ + 150, font("inter_blk", 120), GRN if gtxt == "N" else INK, align="center",
              glow=14 if gtxt == "N" else None)
    draw_text(cv, "GEAR", dx + 95, dy_ + 186, font("inter_xb", 18), MUTED, align="center", tracking=3)
    cv.drawCircle(dx + 225, dy_ + 70, 22, paint(mix(hx("#0d2a18"), GRN, nlit)))
    if nlit > 0.05:
        cv.drawCircle(dx + 225, dy_ + 70, 34, paint(GRN, a=0.5 * nlit, blur=12))
    draw_text(cv, "N", dx + 225, dy_ + 79, font("inter_blk", 26), mix(hx("#1d4a2d"), hx("#05150b"), nlit),
              align="center")
    draw_text(cv, "0", dx + 225, dy_ + 150, font("inter_blk", 54), INK, align="center")
    draw_text(cv, "KM/H", dx + 225, dy_ + 180, font("inter_xb", 16), MUTED, align="center", tracking=2)
    # left foot + shift lever (bottom left)
    px, py = 360, 1270
    ang = math.radians(14) * lever
    ex, ey = px - 200 * math.cos(ang), py - 200 * math.sin(ang)
    cv.drawLine(px, py, ex, ey, paint(STEEL, stroke=14, cap=skia.Paint.kRound_Cap))
    cv.drawCircle(ex, ey, 15, paint(hx("#4b5566")))
    cv.drawCircle(px, py, 15, paint(hx("#6d7687")))
    # boot: toe under the toe peg
    boot = skia.Path()
    bx, by = ex + 30, ey + 22
    boot.moveTo(bx - 120, by + 20)
    boot.cubicTo(bx - 120, by - 40, bx - 30, by - 28, bx + 20, by - 18)
    boot.cubicTo(bx + 70, by - 10, bx + 70, by + 30, bx + 20, by + 34)
    boot.lineTo(bx - 120, by + 50)
    boot.close()
    cv.drawLine(bx - 90, by + 30, bx - 230, by + 330, paint(hx("#2a303b"), stroke=86, cap=skia.Paint.kRound_Cap))
    cv.drawLine(bx - 90, by + 30, bx - 230, by + 330, paint(hx("#6b7486"), a=0.5, stroke=3))
    cv.drawPath(boot, paint(hx("#2f3542")))
    cv.drawPath(boot, paint(hx("#8d97ab"), a=0.8, stroke=2.5))
    draw_text(cv, "LEFT BOOT", bx - 60, by + 100, font("inter_xb", 18), MUTED, a=0.8, tracking=3)


def draw_xray(cv, t, k):
    """Crankcase outline under the tank with the gearbox glowing."""
    if k <= 0:
        return
    cv.saveLayerAlpha(None, int(255 * k))
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(360, 1060, 360, 240), 40, 40)
    cv.drawRRect(rr, paint(hx("#0b1a2c"), a=0.85))
    cv.drawRRect(rr, paint(CYAN, stroke=3))
    glow = 0.6 + 0.4 * math.sin(t * 7)
    for i, c in enumerate((CYAN, RED)):
        r = skia.Rect.MakeXYWH(400, 1120 + 70 * i, 280, 40)
        cv.drawRRect(skia.RRect.MakeRectXY(r, 10, 10), paint(c, a=0.35 * glow, blur=12))
        cv.drawRRect(skia.RRect.MakeRectXY(r, 10, 10), paint(shade(c, 0.35)))
        cv.drawRRect(skia.RRect.MakeRectXY(r, 10, 10), paint(c, stroke=3))
    cv.restore()


def draw_hook(cv, t, k):
    if k <= 0:
        return
    zoom = ease(lin(t, T_MOTO - 0.2, T_PARTS))
    xray = eout(lin(t, T_WHAT - 0.3, T_WHAT + 0.4))
    lever = 0.5 * win(t, T_HIDING - 0.05, T_HIDING + 0.6, 0.15, 0.25)
    cv.saveLayerAlpha(None, int(255 * k * (1 - ease(lin(t, T_PARTS - 0.5, T_PARTS + 0.2)))))
    cv.save()
    if zoom > 0:
        s = 1 + 3.0 * zoom
        c = (540, 1180)
        cv.translate(c[0], c[1] - 300 * zoom)
        cv.scale(s, s)
        cv.translate(-c[0], -c[1])
    draw_city(cv, t)
    draw_bike_pov(cv, t, lever)
    draw_xray(cv, t, xray)
    cv.restore()
    look.vignette(cv, 0.35)
    cv.restore()
    kk = k * (1 - ease(lin(t, T_WHAT - 0.3, T_WHAT + 0.2)))
    # ladder (right)
    kl = kk * appear(t, T_ALMOST, 0.35)
    if kl > 0:
        pos = ladder_pos(t)
        bad = {"N": win(t, T_BOTTOM - 0.15, T_HIDING, 0.1, 0.15)}
        cur = "N" if t > T_HIDING + 0.2 else "1"
        draw_ladder(cv, 880, 1350, ["1", "2", "3", "4", "5", "6", "N"], pos, cur, kl, box_h=50, gap=60, w=100,
                    bad=bad, cur_c=GRN if cur == "N" else RED)
        kh = win(t, T_HIDING + 0.3, T_WHAT, 0.2, 0.2) * kk
        if kh > 0:
            pill(cv, 820, 1290 - 60, "½", font("inter_blk", 28), INK, border=GRN, a=kh, align="right")
    brand.stamp(cv, t, "WHY?", T_WHY_H - 0.05, dur=T_WHAT - T_WHY_H + 0.3, center=(540, 1000))
    brand.label(cv, t, "GEARBOX", (540, 1140), (110, 1040), CYAN, T_WHAT - 0.1, T_PARTS - 0.4)


# ================================================================== STOMP scene: panic stop, two ladders
STOMPS = [T_STOMP1, T_DOWNW, T_AGAIN1, T_AND, T_AGAIN2]


def n_stomps(t):
    return sum(1 for s in STOMPS if t >= s + 0.05)


LADDER_BAD = ["N", "1", "2", "3", "4", "5"]      # N at the bottom
LADDER_REAL = ["1", "N", "2", "3", "4", "5"]


def ladder_gear(order, n):
    """Gear after n full down-clicks from 5th. Real layout: from 2nd a full click passes N into 1st; 1st is the end
    stop. Bad layout: N is just the next position down."""
    i = order.index("5")
    for _ in range(n):
        if order == LADDER_REAL:
            if order[i] == "2":
                i = 0
            elif i > 0:
                i -= 1
        else:
            i = max(0, i - 1)
    return order[i]


def draw_lane(cv, t, k):
    if k <= 0:
        return
    y0, y1 = 470, 800
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(70, y0, 1010, y1), 26, 26)
    cv.save()
    cv.clipRRect(rr, doAntiAlias=True)
    cv.drawRRect(rr, paint(hx("#161a22"), a=k))
    # bike decelerates: distance d(t)
    u = clamp((t - T_PANIC + 0.3) / (T_IFN - T_PANIC + 0.3))
    d = 900 * (u - 0.5 * u * u)           # constant deceleration to a stop at u = 1
    v = 1 - u
    for i in range(-1, 14):
        x = ((i * 120 - d * 1.6) % 1680) - 120
        cv.drawRect(skia.Rect.MakeXYWH(x, (y0 + y1) / 2 - 4, 60, 8), paint(hx("#d9dde4"), a=0.35 * k))
    cv.drawLine(70, y0 + 40, 1010, y0 + 40, paint(hx("#3a4252"), a=k, stroke=3))
    cv.drawLine(70, y1 - 40, 1010, y1 - 40, paint(hx("#3a4252"), a=k, stroke=3))
    # stopped car ahead with brake lights (approaches as the bike closes in)
    cx = 1020 - 260 * u
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(cx, (y0 + y1) / 2 - 70, 220, 140), 30, 30),
                 paint(hx("#3b4352"), a=k))
    for yy in ((y0 + y1) / 2 - 52, (y0 + y1) / 2 + 52):
        look.bloom(cv, cx + 6, yy, 14, RED, a=0.9 * k)
    # bike from above
    bx = 360 + 0 * d
    by = (y0 + y1) / 2
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(bx - 110, by - 20, 220, 40), 18, 18), paint(hx("#2f6fb0"),
                                                                                                   a=k))
    cv.drawLine(bx + 70, by - 62, bx + 70, by + 62, paint(hx("#2b3240"), a=k, stroke=12, cap=skia.Paint.kRound_Cap))
    cv.drawCircle(bx - 10, by, 30, paint(hx("#14171d"), a=k))
    look.bloom(cv, bx - 112, by, 12, RED, a=0.8 * k * (0.6 + 0.4 * math.sin(t * 20)))
    for j in range(5):
        yy = by - 50 + j * 25
        cv.drawLine(bx - 140 - 140 * v, yy, bx - 140, yy, paint(hx("#8fa0c0"), a=0.25 * v * k, stroke=3))
    cv.restore()
    cv.drawRRect(rr, paint(hx("#2c3a52"), a=k, stroke=2))
    ns = n_stomps(t)
    if t > T_STOMP1 - 0.1:
        pill(cv, 100, y0 + 40 + 0, f"STOMP ×{ns}", font("inter_xb", 26), INK, border=RED, a=k, tracking=2,
             dot=RED)
    draw_text(cv, "BRAKING HARD", 990, y1 - 14, font("inter_xb", 20), RED, a=k * appear(t, T_PANIC, 0.3),
              align="right", tracking=3)


def draw_stomp(cv, t, a):
    if a <= 0:
        return
    kE = 1 - current.ending_k(t)
    a *= kE
    if a <= 0:
        return
    draw_lane(cv, t, a)
    ns = n_stomps(t)
    # stomp flash per click
    flash = max([win(t, s, s + 0.25, 0.03, 0.2) for s in STOMPS] + [0.0])
    k_out = ease(lin(t, T_OUTRO - 0.2, T_OUTRO + 0.4))
    for side, order, title, xc in ((0, LADDER_BAD, "IF N WERE AT THE BOTTOM", 290),
                                   (1, LADDER_REAL, "THE REAL LAYOUT", 790)):
        k = a * (1 - 0.75 * k_out if side == 0 else 1)
        cur = ladder_gear(order, ns)
        pos = {nm: float(i) for i, nm in enumerate(order)}
        y_bot = 1290
        draw_text(cv, title, xc, 846, font("inter_xb", 24), INK if side else MUTED, a=k, align="center", tracking=2)
        cur_c = RED if cur != "N" else (RED if side == 0 else GRN)
        if side == 1 and cur == "1" and t > T_FINDS - 0.2:
            cur_c = GRN
        draw_ladder(cv, xc, y_bot, order, pos, cur, k, box_h=56, gap=70, w=130, cur_c=cur_c)
        # arrow showing each click
        if flash > 0.02 and t < T_IFN:
            draw_text(cv, "▼", xc + 110, 1290 - pos[cur] * 70 + 14, font("inter_blk", 34), RED, a=k * flash,
                      align="center")
    # verdicts
    kb = appear(t, T_COAST - 0.15, 0.3) * a * (1 - 0.75 * k_out)
    if kb > 0:
        pill(cv, 290, 1356, "COASTING · NO ENGINE BRAKING", font("inter_xb", 20), INK, border=RED, a=kb,
             align="center", tracking=1.5)
        cross_icon(cv, 290 + 105, 1290, 20, RED, a=kb)
    kg = appear(t, T_FINDS - 0.15, 0.3) * a
    if kg > 0:
        pill(cv, 790, 1356, "ALWAYS 1ST · ENGINE BRAKING", font("inter_xb", 20), INK, border=GRN, a=kg,
             align="center", tracking=1.5)
        check_icon(cv, 790 + 105, 1290, 22, GRN, a=kg, prog=eout(lin(t, T_FINDS, T_FINDS + 0.4)))
    # outro: the two moves, on the real ladder
    ko = win(t, T_STOMPO - 0.1, T_END + 0.5, 0.2, 0.3) * a
    if ko > 0:
        pill(cv, 700, 1290, "STOMP ▼", font("inter_xb", 22), INK, border=RED, a=ko, align="right", tracking=2)
    ko2 = win(t, T_HALFO - 0.1, T_END + 0.5, 0.2, 0.3) * a
    if ko2 > 0:
        pill(cv, 700, 1290 - 70, "½ CLICK ▲", font("inter_xb", 22), INK, border=GRN, a=ko2, align="right",
             tracking=2)


# ================================================================== header + stamps + draw
def draw_header(cv, t):
    k = win(t, T_HOOK_OUT + 0.2, T_END, 0.3, 0.3)
    if k <= 0:
        return
    sec = [(0, "RED LIGHT · IN 1ST", RED), (T_HIDING + 0.2, "HALF CLICK · NEUTRAL", GRN),
           (T_WHAT, "INSIDE THE GEARBOX", CYAN), (T_PARTS, "CONSTANT MESH", CYAN), (T_LOCKS, "IN 1ST", RED),
           (T_DRUM_L, "THE SHIFT DRUM", YEL), (T_CLICK, "ONE CLICK · ONE STEP", YEL), (T_RE, "AND NEUTRAL?", YEL),
           (T_HALFWAY, "HALF STEP · NEUTRAL", GRN), (T_WHY, "PANIC STOP", RED), (T_OUTRO, "1 · N · 2", GRN)]
    txt, c = sec[0][1], sec[0][2]
    for ts, s, cc in sec:
        if t >= ts - 0.1:
            txt, c = s, cc
    brand.status_pill(cv, k, txt, c)
    if t < T_PARTS:
        brand.note(cv, "ILLUSTRATION", 0.9 * k, dy=-90)
    elif t < T_WHY:
        brand.note(cv, "SIMPLIFIED · 4 OF 6 GEARS", 0.9 * k, dy=-90)
        brand.note(cv, "ANIMATION SLOWED", 0.9 * k, dy=-64)
    else:
        brand.note(cv, "ILLUSTRATION", 0.9 * k, dy=-90)


def draw_stamps(cv, t):
    brand.stamp(cv, t, "NOT A GEAR", T_ISNT - 0.1, dur=T_STOP - T_ISNT + 0.2, center=(540, 1080), color=GRN,
                bg=hx("#062a14"))
    brand.stamp(cv, t, "?", T_NEU_R - 0.1, dur=T_KEY - T_NEU_R + 0.2, center=(540, 1080), color=YEL,
                bg=hx("#2a2405"))
    brand.stamp(cv, t, "NO SKIPPING", T_SKIP - 0.6, dur=0.55, center=(540, 1080), color=RED)


def draw(cv, t):
    draw_hook(cv, t, win(t, S_HOOK[0], S_HOOK[1], 0.0, 0.4))
    kb = win(t, S_BOX[0], S_BOX[1], 0.5, 0.4)
    draw_box(cv, t, kb)
    draw_lever_inset(cv, t, kb * k_lever(t))
    draw_star_inset(cv, t, kb * k_drum(t))
    draw_box_labels(cv, t, kb)
    draw_stomp(cv, t, win(t, S_STOMP[0], S_STOMP[1], 0.4, 0.3))
    draw_stamps(cv, t)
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


def _twin(rpm_fn, dur, seed=3):
    """Generic 270-degree parallel-twin idle: two firing pulses per 720 deg, uneven (270 / 450)."""
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    tt = np.arange(n) / SR
    rpm = np.interp(tt, tt[::240], np.array([rpm_fn(x) for x in tt[::240]]))
    ph = np.cumsum(rpm / 120.0) / SR          # engine cycles (720 deg)
    c = ph % 1.0
    pulse = np.zeros(n)
    for c0 in (0.0, 0.375):
        d = (c - c0) % 1.0
        pulse += np.exp(-d / 0.05) * (d < 0.3)
    x = _lp(pulse, 900) - _lp(pulse, 35)
    x += 0.18 * _hp(_lp(rng.standard_normal(n), 1800), 200)
    return _norm(np.tanh(x * 2.0), 0.7)


def _idle(u):
    return 1250 + 40 * math.sin(u * 1.3)


def _decel(u):
    """Panic stop: engine braking down through the gears; rpm blips up at each downshift."""
    tt = u + T_WHY - 0.3
    base = 1300 + 4200 * clamp(1 - (tt - T_PANIC) / 6.0)
    blip = sum(1400 * math.exp(-max(0.0, tt - s) / 0.35) * (tt >= s) for s in STOMPS)
    return base + blip


def _make_sfx():
    import soundfile as sf
    os.makedirs(SFX_DIR, exist_ok=True)
    clips = {
        "idle_hook": _twin(_idle, T_PARTS + 0.5),
        "idle_box": _twin(_idle, T_WHY - T_PARTS + 0.6, seed=5),
        "decel": _twin(_decel, T_OUTRO - T_WHY + 1.0, seed=7),
    }
    for name, x in clips.items():
        sf.write(os.path.join(SFX_DIR, f"{name}.wav"), x, SR)


BEAT_ANCHOR = T_HALFWAY
MUSIC_START = T_WHAT


def sound():
    _make_sfx()
    sfx = [(0.0, "idle_hook", 0.32), (T_BOTTOM - 0.1, "impact", 0.25), (T_HIDING, "tick", 0.45),
           (T_HIDING + 0.15, "clunk", 0.2), (T_WHY_H - 0.1, "impact", 0.3), (T_WHAT - 0.1, "whoosh_big", 0.35),
           (T_PARTS, "idle_box", 0.14), (T_LOCKS + 0.35, "clunk", 0.4), (T_LEVER, "tick", 0.3),
           (T_RATCHET, "ratchet", 0.3), (T_DRUMW - 0.1, "whoosh_up", 0.2), (T_FORKS, "tick", 0.25)]
    for t0, d, s in STROKES:
        sfx += [(t0, "tick", 0.4), (t0 + 0.1, "ratchet", 0.22), (t0 + CLICK_D * (0.9 if s == 1 else 2.0), "clunk", 0.38)]
    sfx += [(T_SKIP - 0.6, "impact", 0.25), (T_NEU_R - 0.1, "impact", 0.25), (T_ISNT - 0.1, "impact", 0.35),
            (T_WHY - 0.2, "whoosh_down", 0.3), (T_WHY - 0.1, "decel", 0.3)]
    sfx += [(s, "clunk", 0.35) for s in STOMPS]
    sfx += [(T_COAST - 0.1, "impact", 0.25), (T_FINDS - 0.1, "impact", 0.3), (T_OUTRO - 0.1, "whoosh_down", 0.25)]
    return {"build": (T_RE, T_HALFWAY), "drop": (T_HALFWAY, T_OUTRO - 0.05), "sfx": sfx, "music_gain": 0.55}
