"""How a motorcycle quickshifter actually works: visuals + sound plan. Every cue is tied to a narration word.

Scenes
  HOOK   (hook, what)      SIDE-ON chase shot of a generic sport bike flat out on a sunny coastal straight (sea, far
                           headland, kerb stripes streaming, wheels spinning). Rider tucked, left boot on the shift
                           lever. Tach sweeps to the shift light; THROTTLE 100 % and CLUTCH: UNTOUCHED chips; on
                           "shift" the boot flicks the lever up and the gear goes 3 -> 4 with a tiny rpm drop.
                           QUICKSHIFTER label on the shift rod, NO CLUTCH? stamp. On "what" an x-ray window opens on
                           the crankcase and the camera dives in.
  DOGS   (problem, normal) Top: 3/4 view of the output shaft with the IN-GEAR gear, the sliding dog ring (dog pegs on
                           both faces) and the NEXT gear, a magnifier on the dogs. Bottom: the dogs UNROLLED into a map
                           (axial position across, circumference up; everything scrolls up = spinning). Under torque the
                           gear's dogs press on the ring's dogs (red contact flanks, torque arrows); the fork pushes
                           (yellow), friction pushes back (red): STUCK. "Normal": torque trace in ms, throttle off +
                           clutch in, the load goes to zero, the ring slides across, ~600 ms bracket.
  SENSOR (sensor, rehook)  Shift-linkage diagram: lever on its pivot, boot, shift rod with an in-line sensor (spring
                           switch / strain gauge), the gearbox shift arm. Force meter climbs to its threshold as the
                           boot presses; a signal runs to the ECU. THEN WHAT? stamp.
  KEY    (key)             ECU -> SPARK / FUEL crossed out, torque trace with a ~50 ms notch (600 ms ghost), the
                           unrolled dogs go slack, the ring slides across, the next gear's dogs catch up and drive.
  RESULT (result)          THROTTLE 100 % check, shift-time bars 600 vs 50 ms, then a downshift: tach needle blip with
                           the gear 5 -> 4 (AUTO BLIPPER).
  OUTRO                    Recap chips, then the end card.
Model: unrolled dogs, pitch P, dog height DH; a driving contact means ring phase = driver phase + DH (+ slack gap).
The next gear's dogs run faster than the ring before an upshift (they're driven through a taller ratio), the ring dogs
enter a gap, then the next gear's dogs catch up and drive (check_physics asserts no dog ever passes through another).
Sounds synthesized here (ElevenLabs paused).
"""
import math
import os

import numpy as np
import skia

from ev import brand, current, look
from ev.current import tl
from ev.gfx import *
from ev.parts import cyl3, rev, ring_front

F, L = tl.find, tl.line
T_TOTAL = tl.total
T_END, T_TOPIC = current.t_end, current.t_topic
T_HOOK_OUT = current.hook_out
TAU = 2 * math.pi

# ================================================================== cue times
T_QS_H = F("hook", "quickshifter")
T_CHANGES = F("hook", "changes")
T_NEVER = F("hook", "never")
T_HOWH = F("hook", "how")
T_SHIFTH = F("hook", "shift")
T_FLAT = F("hook", "flat")
T_NOCL = F("hook", "clutch?")
T_WHAT = L("what")["start"]
T_PROB = L("problem")["start"]
T_UNDER = F("problem", "under")
T_SHOVES = F("problem", "shoves")
T_DOGS = F("problem", "dogs")
T_HARD = F("problem", "hard")
T_LOADED = F("problem", "loaded")
T_FORK = F("problem", "fork")
T_CANT = F("problem", "can't")
T_APART = F("problem", "apart.")
T_NORM = L("normal")["start"]
T_UNLOAD = F("normal", "unload")
T_ROLL = F("normal", "roll")
T_PULL = F("normal", "pull")
T_SHIFTN = F("normal", "shift.")
T_TYPICAL = F("normal", "typical")
T_SIX = F("normal", "six")
T_SEN = L("sensor")["start"]
T_SENSOR = F("sensor", "sensor")
T_ROD = F("sensor", "rod,")
T_SPRING = F("sensor", "spring")
T_STRAIN = F("sensor", "strain")
T_PRESS = F("sensor", "press")
T_LEVER = F("sensor", "lever,")
T_FEELS = F("sensor", "feels")
T_FORCE = F("sensor", "force.")
T_RE = L("rehook")["start"]
T_DO = F("rehook", "do")
T_KEY = L("key")["start"]
T_COMPUTER = F("key", "computer")
T_CUT = F("key", "cut")
T_SPARK = F("key", "spark")
T_FUEL = F("key", "fuel")
T_FIFTY = F("key", "fifty")
T_SLACK = F("key", "slack,")
T_SLIDES = F("key", "slides")
T_NEXT = F("key", "next")
T_DROP = F("key", "drop")
T_BACK = F("key", "back.")
T_RES = L("result")["start"]
T_LIFT = F("result", "lift")
T_FRACTION = F("result", "fraction")
T_GOING = F("result", "going")
T_BLIPPER = F("result", "blipper")
T_BLIPS = F("result", "blips")
T_MATCH = F("result", "match")
T_OUTRO = L("outro")["start"]
T_FOOT_O = F("outro", "foot")
T_ENGINE_O = F("outro", "engine")

S_HOOK = (0.0, T_PROB + 0.2)
S_DOGS = (T_PROB - 0.35, T_SEN + 0.35)
S_SENS = (T_SEN - 0.35, T_KEY + 0.4)
S_KEY = (T_KEY - 0.35, T_RES + 0.35)
S_RES = (T_RES - 0.35, T_END + 0.6)


def appear(t, t0, d=0.35):
    return eout(lin(t, t0 - 0.12, t0 + d))


def scene_k(t, s, fin=0.35, fout=0.35):
    return win(t, s[0], s[1], fin, fout)


# ================================================================== unrolled dog model
P = 150.0          # dog pitch around the circumference (px)
DH = 50.0          # dog height (circumferential width)
V = 210.0          # scroll speed of the spinning parts (px/s, animation slowed)
SLACK = 14.0       # circumferential gap that opens when the load goes away
# axial layout (screen x): IN-GEAR gear on the left, NEXT gear on the right
XL_BODY = (150.0, 280.0)
XL_DOG = (280.0, 335.0)
XR_DOG = (620.0, 675.0)
XR_BODY = (675.0, 805.0)
RING_W, RING_DOG = 140.0, 55.0
RING_L = XL_DOG[0]                                  # ring's left-dog start when engaged left (dogs overlap fully)
RING_R = XR_DOG[1] - RING_DOG - RING_W - RING_DOG   # ... when engaged right
ENGAGE_MIN = 8.0   # axial overlap that counts as "dogs in"


def ring_dogs_x(x0):
    """x0 = left edge of the ring's left dogs -> (left dogs, body, right dogs) x-ranges."""
    return (x0, x0 + RING_DOG), (x0 + RING_DOG, x0 + RING_DOG + RING_W), \
        (x0 + RING_DOG + RING_W, x0 + 2 * RING_DOG + RING_W)


def overlap(a, b):
    return max(0.0, min(a[1], b[1]) - max(a[0], b[0]))


class Shift:
    """One slowed upshift on the map. t_off: load starts to go; t_zero: load gone; t_s0..t_s1: ring slides;
    t_lock: next gear's dogs reach the ring dogs (contact); t_on: load back."""

    def __init__(self, t_off, t_zero, t_s0, t_s1, t_lock, t_on, push=None):
        self.t_off, self.t_zero, self.t_s0, self.t_s1, self.t_lock, self.t_on = t_off, t_zero, t_s0, t_s1, t_lock, t_on
        self.push = push   # (t0, t1) of a failed push while loaded (jitter only)
        # time the ring's right dogs start to overlap the next gear's dogs axially
        xs = np.linspace(0, 1, 2001)
        for u in xs:
            x0 = RING_L + (RING_R - RING_L) * ease(u)
            if overlap(ring_dogs_x(x0)[2], XR_DOG) > 0:
                break
        self.t_enter = t_s0 + (t_s1 - t_s0) * u
        assert self.t_enter < self.t_lock

    def torque(self, t):
        return 1.0 - ease(lin(t, self.t_off, self.t_zero)) + ease(lin(t, self.t_lock, self.t_on))

    def ring_x(self, t):
        x = RING_L + (RING_R - RING_L) * ease(lin(t, self.t_s0, self.t_s1))
        if self.push:
            j = win(t, self.push[0], self.push[1], 0.15, 0.2)
            x += j * (3.0 + 2.0 * math.sin(t * 61.0))
        return x

    def phases(self, t):
        """Phases (px, upward) of the IN-GEAR gear dogs, the ring dogs and the NEXT gear dogs."""
        ring = V * t
        left_gap = SLACK * (1 - self.torque(t)) if t < self.t_s1 else SLACK
        g_left = ring - DH - left_gap
        if t < self.t_enter:
            d = 45.0 + 380.0 * (self.t_enter - t)
        elif t < self.t_lock:
            d = 45.0 * (self.t_lock - t) / (self.t_lock - self.t_enter)
        else:
            d = 0.0
        g_next = ring - DH - d
        if t > self.t_lock:
            g_left = ring - DH - SLACK - 60.0 * (t - self.t_lock)   # freed gear drifts (different speed now)
        return g_left, ring, g_next

    def engaged(self, t):
        x0 = self.ring_x(t)
        l, _, r = ring_dogs_x(x0)
        if overlap(l, XL_DOG) >= ENGAGE_MIN:
            return "in"
        if overlap(r, XR_DOG) >= ENGAGE_MIN and t >= self.t_lock - 1e-6:
            return "next"
        return "free"


SH_NORM = Shift(T_ROLL - 0.05, T_PULL + 0.25, T_SHIFTN - 0.15, T_SHIFTN + 0.75, T_SHIFTN + 0.95,
                T_SHIFTN + 1.6, push=(T_FORK - 0.05, T_APART + 0.5))
SH_KEY = Shift(T_CUT, T_CUT + 0.45, T_SLIDES - 0.1, T_NEXT + 0.2, T_DROP + 0.05, T_BACK + 0.1)


def active_shift(t):
    return SH_NORM if t < T_SEN else SH_KEY


def _dogs(phase):
    phase = phase % P
    return [(phase + k * P, phase + k * P + DH) for k in range(-12, 12)]


def check_physics():
    bad = []
    for sh in (SH_NORM, SH_KEY):
        for t in np.linspace(sh.t_off - 1.0, sh.t_on + 1.0, 1500):
            gl, gr, gn = sh.phases(t)
            l, _, r = ring_dogs_x(sh.ring_x(t))
            ring = _dogs(gr)
            for side, dx, gph in (("left", overlap(l, XL_DOG), gl), ("next", overlap(r, XR_DOG), gn)):
                if dx <= 0.5:
                    continue
                for a in ring:
                    for b in _dogs(gph):
                        if min(a[1], b[1]) - max(a[0], b[0]) > 0.5:
                            bad.append(f"{side} dogs intersect at t={t:.2f}")
                            break
                    else:
                        continue
                    break
            # the ring may only move axially while unloaded (or inside the failed push jitter)
            if sh.torque(t) > 0.05 and abs(sh.ring_x(t) - RING_L) > 6 and sh.ring_x(t) < RING_R - 1:
                bad.append(f"ring moves under load at t={t:.2f}")
        if sh.engaged(sh.t_on + 0.5) != "next" or sh.engaged(sh.t_off - 0.5) != "in":
            bad.append("shift end states wrong")
    return bad[:3]


assert not check_physics(), check_physics()


# ================================================================== torque trace (milliseconds)
def trace_manual(ms):
    """Rider shift: roll off (~100 -> 200 ms), clutch in, shift, clutch out + back on the gas (~600 -> 700 ms)."""
    return 1 - ease(clamp((ms - 100) / 100)) + ease(clamp((ms - 600) / 100))


def trace_qs(ms):
    """Quickshifter: ~50 ms cut starting at 100 ms."""
    return 1 - ease(clamp((ms - 100) / 8)) + ease(clamp((ms - 146) / 10))


G_RECT = (170, 580, 660, 210)      # graph plot area (gx, gy, gw, gh)
MS_MAX = 800.0


def g_pt(ms, v):
    gx, gy, gw, gh = G_RECT
    return gx + gw * ms / MS_MAX, gy + gh - gh * 0.82 * v


def draw_graph(cv, t, a, mode):
    """mode 'manual' (normal beat) or 'qs' (key beat)."""
    if a <= 0:
        return
    cv.saveLayerAlpha(None, int(255 * clamp(a)))
    brand.graph_box(cv, G_RECT, "ENGINE TORQUE TO THE GEARBOX")
    gx, gy, gw, gh = G_RECT
    fs = font("inter_sb", 20)
    for ms in (0, 200, 400, 600, 800):
        x, _ = g_pt(ms, 0)
        cv.drawLine(x, gy + gh, x, gy + gh + 8, paint(MUTED, stroke=2))
        draw_text(cv, f"{ms} ms" if ms == 800 else str(ms), x, gy + gh + 30, fs, MUTED, align="center")
    if mode == "manual":
        prog = lin(t, T_ROLL - 0.2, T_TYPICAL + 0.2)
        pts = [g_pt(m, trace_manual(m)) for m in np.linspace(0, MS_MAX, 160)]
        brand.curve(cv, pts, CYAN, prog=prog)
        kb = appear(t, T_SIX, 0.35)
        if kb > 0:
            x0, _ = g_pt(100, 0)
            x1, _ = g_pt(700, 0)
            yb = gy + 28
            cv.drawLine(x0, yb, x1, yb, paint(YEL, a=kb, stroke=3))
            for x in (x0, x1):
                cv.drawLine(x, yb - 12, x, yb + 12, paint(YEL, a=kb, stroke=3))
            pill(cv, (x0 + x1) / 2, yb + 4, "≈ 600 ms", font("inter_blk", 30), INK, border=YEL, a=kb, align="center",
                 tracking=2)
        # event tags on the trace
        for tt, ms, txt, dyy in ((T_ROLL, 170, "THROTTLE OFF", -95), (T_PULL, 420, "CLUTCH IN", -40)):
            kt = appear(t, tt, 0.3) * (1 - appear(t, T_SIX - 0.2, 0.3))
            if kt > 0:
                x, y = g_pt(ms, 0.05)
                pill(cv, x, y + dyy, txt, font("inter_xb", 22), INK, border=CYAN, a=kt, align="center", tracking=1.5)
    else:
        ghost = [g_pt(m, trace_manual(m)) for m in np.linspace(0, MS_MAX, 160)]
        brand.curve(cv, ghost, MUTED, a=0.6, dashed=True)
        draw_text(cv, "CLUTCH SHIFT", g_pt(640, 0.5)[0], g_pt(640, 0.5)[1], font("inter_sb", 19), MUTED,
                  align="center", tracking=2)
        # the live cursor runs 0 -> 800 ms across the key beat; the notch sits where the cut happens
        cur = 100 + 46 * lin(t, T_CUT, T_BACK + 0.1) + 654 * lin(t, T_BACK + 0.1, T_BACK + 0.9) \
            - 100 * (1 - lin(t, T_KEY - 0.2, T_CUT))
        ms = np.linspace(0, max(1.0, cur), 200)
        pts = [g_pt(m, trace_qs(m)) for m in ms]
        brand.curve(cv, pts, RED if T_CUT < t < T_BACK + 0.1 else GREEN)
        x, y = pts[-1]
        brand.dot(cv, x, y, RED if T_CUT < t < T_BACK + 0.1 else GREEN)
        kb = appear(t, T_FIFTY, 0.35)
        if kb > 0:
            x0, _ = g_pt(100, 0)
            x1, _ = g_pt(150, 0)
            yb = gy + 28
            cv.drawLine(x0, yb, x1, yb, paint(RED, a=kb, stroke=3))
            for xx in (x0, x1):
                cv.drawLine(xx, yb - 12, xx, yb + 12, paint(RED, a=kb, stroke=3))
            pill(cv, x1 + 18, yb + 4, "~50 ms CUT · TYPICAL", font("inter_blk", 26), INK, border=RED, a=kb, tracking=2)
    cv.restore()


# ================================================================== the unrolled dog map
MAP = (90.0, 990.0, 860.0, 1365.0)     # x0, y0, x1, y1
Y_BASE = MAP[3] + 40.0


def s_to_y(s):
    return Y_BASE - s


C_GEAR = hx("#aeb9ca")
C_RINGC = hx("#93a4bd")


def dog_rect(cv, x0, x1, s0, s1, base, rim=None, a=1.0, glow=0.0):
    y0, y1 = s_to_y(s1), s_to_y(s0)
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x0, y0, x1, y1), 6, 6)
    g = skia.Paint(AntiAlias=True)
    g.setShader(lin_grad((x0, y0), (x1, y1), [shade(base, 1.2), base, shade(base, 0.55)], [0, 0.4, 1]))
    g.setAlphaf(a)
    cv.drawRRect(rr, g)
    cv.drawRRect(rr, paint(rim if rim is not None else shade(base, 0.45), a=a, stroke=2.2))
    if glow > 0 and rim is not None:
        cv.drawRRect(rr, paint(rim, a=0.5 * glow * a, stroke=8, blur=6))


def body_band(cv, x0, x1, phase, base, a=1.0, n_lines=True):
    y0, y1 = MAP[1], MAP[3]
    g = skia.Paint(AntiAlias=True)
    g.setShader(lin_grad((x0, 0), (x1, 0), [shade(base, 0.6), shade(base, 1.15), shade(base, 0.7)], [0, 0.45, 1]))
    g.setAlphaf(a)
    cv.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), g)
    if n_lines:
        # rotation marks (so the spinning reads)
        for k in range(-10, 10):
            y = s_to_y(phase % 50.0 + k * 50.0)
            if y0 < y < y1:
                cv.drawLine(x0 + 6, y, x1 - 6, y, paint(shade(base, 0.5), a=0.55 * a, stroke=2))
    cv.drawLine(x0, y0, x0, y1, paint(shade(base, 0.4), a=a, stroke=2))
    cv.drawLine(x1, y0, x1, y1, paint(shade(base, 0.4), a=a, stroke=2))


def arrow(cv, p0, p1, c, a=1.0, w=7.0, head=22.0):
    p0, p1 = np.array(p0, float), np.array(p1, float)
    d = p1 - p0
    L_ = np.linalg.norm(d)
    if L_ < 4 or a <= 0:
        return
    u = d / L_
    n = np.array([-u[1], u[0]])
    tip = p1
    base = p1 - u * head
    cv.drawLine(*p0, *(base + u * 2), paint(c, a=0.45 * a, stroke=w * 2.2, blur=6))
    cv.drawLine(*p0, *(base + u * 2), paint(c, a=a, stroke=w, cap=skia.Paint.kRound_Cap))
    cv.drawPath(poly_path([tip, base + n * head * 0.62, base - n * head * 0.62]), paint(c, a=a))


def draw_map(cv, t, a):
    if a <= 0:
        return
    sh = active_shift(t)
    gl, gr, gn = sh.phases(t)
    tq = sh.torque(t)
    x0 = sh.ring_x(t)
    l_r, b_r, r_r = ring_dogs_x(x0)
    eng = sh.engaged(t)
    cv.saveLayerAlpha(None, int(255 * clamp(a)))
    mx0, my0, mx1, my1 = MAP
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(mx0 - 20, my0 - 56, mx1 + 20, my1 + 14), 24, 24)
    cv.drawRRect(rr, paint(hx("#0b111c"), a=0.9))
    cv.drawRRect(rr, paint(hx("#2a3446"), stroke=2))
    draw_text(cv, "DOGS, UNROLLED", mx0, my0 - 20, font("inter_xb", 22), MUTED, tracking=3)
    draw_text(cv, "SPIN", mx1 - 8, my0 - 20, font("inter_xb", 20), MUTED, align="right", tracking=3)
    arrow(cv, (mx1 - 80, my0 - 14), (mx1 - 80, my0 - 44), MUTED, a=0.9, w=3, head=10)
    cv.save()
    cv.clipRect(skia.Rect.MakeLTRB(mx0, my0, mx1, my1))
    in_c = RED if eng == "in" else STEEL
    nx_c = GREEN if eng == "next" else STEEL
    # gear bodies (the dog faces of the two free gears)
    body_band(cv, *XL_BODY, gl, C_GEAR)
    body_band(cv, *XR_BODY, gn, C_GEAR)
    # ring body with the fork groove
    body_band(cv, *b_r, gr, C_RINGC)
    gx0 = (b_r[0] + b_r[1]) / 2
    cv.drawRect(skia.Rect.MakeLTRB(gx0 - 14, my0, gx0 + 14, my1), paint(hx("#2a3242"), a=0.95))
    # dogs
    for s0, s1 in _dogs(gl):
        if s_to_y(s1) > my1 + 10 or s_to_y(s0) < my0 - 10:
            continue
        loaded = eng == "in" and tq > 0.05
        dog_rect(cv, *XL_DOG, s0, s1, C_GEAR, rim=RED if loaded else None, glow=tq if loaded else 0)
    for s0, s1 in _dogs(gn):
        if s_to_y(s1) > my1 + 10 or s_to_y(s0) < my0 - 10:
            continue
        drv = eng == "next" and tq > 0.05
        dog_rect(cv, *XR_DOG, s0, s1, C_GEAR, rim=GREEN if drv else None, glow=tq if drv else 0)
    for s0, s1 in _dogs(gr):
        if s_to_y(s1) > my1 + 10 or s_to_y(s0) < my0 - 10:
            continue
        for xr in (l_r, r_r):
            dog_rect(cv, *xr, s0, s1, C_RINGC, rim=hx("#d7e0ee"))
    # contact flanks + torque arrows (gear dog pushes the ring dog up)
    if tq > 0.05 and eng in ("in", "next"):
        xr = XL_DOG if eng == "in" else XR_DOG
        ph = gl if eng == "in" else gn
        c = RED if eng == "in" else GREEN
        for s0, s1 in _dogs(ph):
            y = s_to_y(s1)
            if my0 + 20 < y < my1 - 20:
                cv.drawLine(xr[0] + 4, y, xr[1] - 4, y, paint(c, a=tq, stroke=6))
                cv.drawLine(xr[0] + 4, y, xr[1] - 4, y, paint(c, a=0.6 * tq, stroke=14, blur=8))
                xm = xr[0] - 26 if eng == "in" else xr[1] + 26
                arrow(cv, (xm, y + 62), (xm, y + 8), c, a=tq, w=5, head=16)
    cv.restore()
    # fork: yellow push arrow, red friction arrow (problem beat) / plain fork finger in the groove
    fx = gx0
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(fx - 10, my0 - 4, fx + 10, my0 + 120), 5, 5),
                 paint(hx("#d9b25a"), a=0.95))
    draw_text(cv, "FORK", fx, my0 + 150, font("inter_xb", 20), hx("#d9b25a"), align="center", tracking=2)
    pk = max(win(t, T_FORK - 0.1, T_APART + 0.6, 0.2, 0.3), win(t, T_SLIDES - 0.3, T_DROP + 0.3, 0.2, 0.3))
    if pk > 0:
        arrow(cv, (fx + 20, my0 + 60), (fx + 130, my0 + 60), YEL, a=pk, w=7)
        if t < T_SEN:
            fr = pk * tq
            arrow(cv, (fx - 20, my0 + 100), (fx - 20 - 110 * fr, my0 + 100), RED, a=fr, w=7)
            if fr > 0.1:
                draw_text(cv, "FRICTION", fx - 140, my0 + 140, font("inter_xb", 20), RED, a=fr, align="center",
                          tracking=2)
    # column tags
    fl = font("inter_xb", 21)
    draw_text(cv, "IN GEAR", (XL_BODY[0] + XL_DOG[1]) / 2, my1 + 46, fl, in_c if eng == "in" else MUTED,
              align="center", tracking=2)
    draw_text(cv, "NEXT GEAR", (XR_DOG[0] + XR_BODY[1]) / 2, my1 + 46, fl, nx_c if eng == "next" else MUTED,
              align="center", tracking=2)
    draw_text(cv, "DOG RING", (b_r[0] + b_r[1]) / 2, my1 + 46, fl, INK, align="center", tracking=2)
    cv.restore()


# ================================================================== 3/4 gear cluster (problem beat)
PJ = Proj(470, 760, 1.0, yaw=62, pitch=18)
X_SCALE = 1.35


def map_to_X(x):
    """Map-axis x (px) -> shaft X in the 3D view."""
    return (x - 470.0) * X_SCALE * 0.55


def draw_cluster(cv, t, a):
    if a <= 0:
        return
    sh = SH_NORM
    gl, gr, gn = sh.phases(t)
    x0 = sh.ring_x(t)
    l_r, b_r, r_r = ring_dogs_x(x0)
    eng = sh.engaged(t)
    cv.saveLayerAlpha(None, int(255 * clamp(a)))
    # output shaft
    rev(cv, PJ, "x", (0.0, 0.0), [-330, 330], [16, 16], STEEL, edge=STEEL_D)
    R_G, R_RG = 150.0, 88.0
    th_r = gr / 60.0
    parts = []
    # gears (X ranges from the map bodies) + ring
    XLb = (map_to_X(XL_BODY[0]), map_to_X(XL_DOG[0]))
    XRb = (map_to_X(XR_DOG[1]), map_to_X(XR_BODY[1]))
    XRg = (map_to_X(b_r[0]), map_to_X(b_r[1]))
    parts.append(("gear", XLb, R_G, RED if eng == "in" else CYAN, gl / 60.0))
    parts.append(("gear", XRb, R_G * 0.86, GREEN if eng == "next" else CYAN, gn / 60.0))
    parts.append(("ring", XRg, R_RG, hx("#d7e0ee"), th_r))
    # painter: far (larger depth) first; depth grows with -X for this yaw
    parts.sort(key=lambda p: -PJ.depth((p[1][0] + p[1][1]) / 2, 0, 0))
    for kind, (xa, xb), R, rim, th in parts:
        if kind == "gear":
            rev(cv, PJ, "x", (0.0, 0.0), [xa, xb], [R, R], C_GEAR, edge=rim, edge_w=2.5, glow=0.6)
            # teeth marks on the visible rim
            for k in range(28):
                b = th + k * TAU / 28
                p0 = PJ(xa, R * math.cos(b), R * math.sin(b))
                p1 = PJ(xb, R * math.cos(b), R * math.sin(b))
                dep = PJ.depth(0, math.cos(b), math.sin(b)) - PJ.depth(0, 0, 0)
                if dep < 0:
                    cv.drawLine(*p0, *p1, paint(shade(C_GEAR, 0.5), a=0.8, stroke=2))
        else:
            # dogs on both faces (pegs), far ones first
            dl, dr = map_to_X(l_r[0]), map_to_X(r_r[1])
            pegs = []
            for k in range(4):
                b = th + k * TAU / 4
                Y, Z = 62 * math.cos(b), 62 * math.sin(b)
                dep = PJ.depth(0, Y, Z) - PJ.depth(0, 0, 0)
                pegs.append((dep, Y, Z))
            pegs.sort(key=lambda p: -p[0])
            for dep, Y, Z in pegs:
                if dep > 0:
                    cyl3(cv, PJ, (dl, Y, Z), (dr, Y, Z), 13, C_RINGC, edge=shade(C_RINGC, 0.4))
            rev(cv, PJ, "x", (0.0, 0.0), [xa, xb], [R, R], C_RINGC, edge=rim, edge_w=2.5)
            gm = (xa + xb) / 2
            rev(cv, PJ, "x", (0.0, 0.0), [gm - 10, gm + 10], [R - 14, R - 14], hx("#2a3242"))
            for dep, Y, Z in pegs:
                if dep <= 0:
                    cyl3(cv, PJ, (dl, Y, Z), (dr, Y, Z), 13, C_RINGC, edge=shade(C_RINGC, 0.4))
    # fork straddling the ring groove
    gm = (XRg[0] + XRg[1]) / 2
    top = PJ(gm, -R_RG - 8, 0)
    cv.drawLine(*top, *(top + np.array([0, -120])), paint(hx("#d9b25a"), stroke=14, cap=skia.Paint.kRound_Cap))
    cv.drawLine(*top, *(top + np.array([0, -120])), paint(shade(hx("#d9b25a"), 0.5), stroke=2))
    # labels
    brand.label(cv, t, "DOGS", PJ(map_to_X(l_r[0]) - 4, -50, -30), (120, 560), RED, T_DOGS - 0.05, T_NORM - 0.3)
    brand.label(cv, t, "SHIFT FORK", top + np.array([0, -110]), (640, 560), hx("#d9b25a"), T_FORK - 0.1, T_NORM - 0.3)
    cv.restore()
    # magnifier from the dogs down into the map
    km = appear(t, T_DOGS + 0.1, 0.4) * a
    if km > 0:
        c = PJ(map_to_X(l_r[0]), 40, -60)
        cv.drawCircle(*c, 54, paint(YEL, a=km, stroke=3))
        cv.drawLine(c[0] - 38, c[1] + 38, MAP[0] + 40, MAP[1] - 60, paint(YEL, a=0.5 * km, stroke=2))
        cv.drawLine(c[0] + 38, c[1] + 38, MAP[2] - 40, MAP[1] - 60, paint(YEL, a=0.5 * km, stroke=2))


# ================================================================== HOOK: the bike on the coast road
HZ = 860
GROUND = 1232
WR_ = 100.0
A_W, B_W = (330.0, GROUND - WR_), (770.0, GROUND - WR_)
BIKE_BODY = hx("#e9eef6")
BIKE_DARK = hx("#1d2638")


def rpm_hook(t):
    """Revving in 3rd to the shift light, the upshift to 4th drops ~1,600 rpm, then it pulls again."""
    if t < T_SHIFTH:
        return 9200 + 3300 * ease(clamp(t / T_SHIFTH))
    k = ease(lin(t, T_SHIFTH, T_SHIFTH + 0.18))
    r = 12500 - 1600 * k
    return r + 900 * ease(lin(t, T_SHIFTH + 0.3, T_WHAT + 1.0))


def gear_hook(t):
    return "3" if t < T_SHIFTH + 0.08 else "4"


def lever_up(t):
    return win(t, T_SHIFTH - 0.12, T_SHIFTH + 0.25, 0.1, 0.22)


def bike_bob(t):
    return 1.8 * math.sin(t * 11.0) + 1.0 * math.sin(t * 23.0)


def draw_world(cv, t):
    sp = skia.Paint()
    sp.setShader(lin_grad((0, 0), (0, HZ), [hx("#1f5d9c"), hx("#5d9bd1"), hx("#f1d9a8")], [0, 0.6, 1]))
    cv.drawRect(skia.Rect.MakeLTRB(0, 0, W, HZ + 2), sp)
    look.bloom(cv, 210, 560, 120, hx("#fff4d8"), a=0.5)
    cv.drawCircle(210, 560, 42, paint(hx("#fffbea")))
    # far headland (slow parallax)
    off = t * 18
    xs = np.linspace(-20, W + 20, 80)
    y = HZ - 70 - 60 * np.exp(-((((xs + off) % 1600) - 900) / 260) ** 2) - 12 * np.sin((xs + off) * 0.01)
    cv.drawPath(poly_path(np.vstack([np.stack([xs, y], 1), [[W + 20, HZ + 2], [-20, HZ + 2]]])), paint(hx("#6b88a6")))
    # sea with glints
    cv.drawRect(skia.Rect.MakeLTRB(0, HZ - 30, W, HZ + 60), paint(hx("#2f6f9f")))
    rng = np.random.default_rng(4)
    for i in range(40):
        gx = (rng.uniform(0, W) - t * 60 * rng.uniform(0.5, 1.0)) % W
        gy = rng.uniform(HZ - 26, HZ + 55)
        cv.drawLine(gx, gy, gx + 18, gy, paint(hx("#e8f4ff"), a=0.35 + 0.3 * math.sin(t * 4 + i), stroke=2))
    # road
    rp = skia.Paint()
    rp.setShader(lin_grad((0, HZ + 60), (0, H), [hx("#5c6068"), hx("#2b2e34")]))
    cv.drawRect(skia.Rect.MakeLTRB(0, HZ + 60, W, H), rp)
    # far edge line + dashed centre line + near kerb, all streaming left
    cv.drawLine(0, HZ + 80, W, HZ + 80, paint(hx("#e9e4d4"), a=0.8, stroke=5))
    d = (t * 1900) % 260
    for k in range(-1, 6):
        x = k * 260 - d
        cv.drawRect(skia.Rect.MakeLTRB(x, 1040, x + 140, 1050), paint(hx("#f0ebd9"), a=0.85))
    d2 = (t * 2600) % 140
    for k in range(-1, 10):
        x = k * 140 - d2
        cv.drawRect(skia.Rect.MakeLTRB(x, 1290, x + 70, 1318), paint(hx("#d83a34")))
        cv.drawRect(skia.Rect.MakeLTRB(x + 70, 1290, x + 140, 1318), paint(hx("#f2f0ea")))
    # speed streaks
    for i in range(14):
        yy = 940 + (i * 97) % 420
        xx = W - ((t * 2400 + i * 311) % (W + 600))
        cv.drawLine(xx, yy, xx + 160, yy, paint(hx("#ffffff"), a=0.07, stroke=3))


def wheel(cv, c, th, t):
    x, y = c
    cv.drawCircle(x, y, WR_, paint(hx("#0e1116")))
    cv.drawCircle(x, y, WR_ - 22, paint(hx("#1b212b")))
    cv.drawCircle(x, y, WR_ - 24, paint(hx("#c9d1dc"), a=0.9, stroke=4))
    for k in range(5):
        b = th + k * TAU / 5
        for dd in (-0.09, 0.09):
            cv.drawLine(x + 14 * math.cos(b), y + 14 * math.sin(b), x + (WR_ - 26) * math.cos(b + dd),
                        y + (WR_ - 26) * math.sin(b + dd), paint(hx("#c9d1dc"), stroke=5))
    cv.drawCircle(x, y, 16, paint(hx("#c9d1dc")))
    # motion blur ring
    cv.drawCircle(x, y, WR_ - 48, paint(hx("#c9d1dc"), a=0.15, stroke=30, blur=6))


def draw_bike(cv, t, xray):
    dy = bike_bob(t)
    th = -t * 24.0
    look.soft_shadow(cv, 550, GROUND + 6, 640, 26, a=0.6)
    wheel(cv, A_W, th, t)
    cv.save()
    cv.translate(0, dy)
    # front fork + front wheel disc
    cv.drawLine(700, 880, B_W[0], B_W[1] - dy, paint(hx("#c0a05a"), stroke=22, cap=skia.Paint.kRound_Cap))
    # swingarm
    cv.drawLine(480, 1085, A_W[0], A_W[1] - dy, paint(hx("#8d97a8"), stroke=26, cap=skia.Paint.kRound_Cap))
    # engine block (crankcase) + exhaust
    eng = poly_path([(420, 975), (610, 965), (640, 1040), (600, 1130), (450, 1135), (415, 1060)])
    cv.drawPath(eng, paint(hx("#394254")))
    cv.drawPath(eng, paint(hx("#5b6678"), stroke=3))
    for i in range(5):
        cv.drawLine(445 + 30 * i, 985, 440 + 30 * i, 1030, paint(hx("#2a313f"), stroke=4))
    cv.drawPath(poly_path([(600, 1120), (520, 1160), (300, 1150), (290, 1120), (470, 1118)]), paint(hx("#6f7786")))
    if xray > 0:
        c = (525, 1065)
        cv.drawCircle(*c, 78, paint(hx("#0b1422"), a=xray))
        cv.save()
        cv.clipPath(poly_path([(c[0] + 76 * math.cos(b), c[1] + 76 * math.sin(b)) for b in np.linspace(0, TAU, 40)]),
                    doAntiAlias=True)
        for i, (gx, r) in enumerate(((490, 56), (530, 44), (565, 50))):
            cv.drawRect(skia.Rect.MakeLTRB(gx - 12, c[1] - r, gx + 12, c[1] + r), paint(C_GEAR, a=xray))
            for k in range(6):
                yy = c[1] - r + ((t * 240 + k * 20 + i * 7) % (2 * r))
                cv.drawLine(gx - 12, yy, gx + 12, yy, paint(shade(C_GEAR, 0.5), a=xray, stroke=2))
        cv.drawLine(c[0] - 80, c[1], c[0] + 80, c[1], paint(STEEL, a=xray, stroke=8))
        cv.restore()
        cv.drawCircle(*c, 78, paint(CYAN, a=xray, stroke=3))
        cv.drawCircle(*c, 78, paint(CYAN, a=0.4 * xray, stroke=9, blur=6))
    # tail + seat
    cv.drawPath(poly_path([(300, 905), (470, 880), (490, 935), (360, 955), (285, 930)]), paint(BIKE_BODY))
    cv.drawPath(poly_path([(300, 905), (470, 880), (474, 893), (318, 915)]), paint(BIKE_DARK))
    # tank
    cv.drawPath(poly_path([(470, 875), (610, 850), (632, 930), (490, 950)]), paint(shade(BIKE_BODY, 0.92)))
    # fairing with a navy stripe + windscreen
    fr = poly_path([(590, 860), (720, 835), (815, 925), (795, 1010), (660, 1040), (600, 980)])
    fp = skia.Paint(AntiAlias=True)
    fp.setShader(lin_grad((600, 840), (800, 1040), [hx("#ffffff"), BIKE_BODY, shade(BIKE_BODY, 0.7)]))
    cv.drawPath(fr, fp)
    cv.drawPath(poly_path([(640, 940), (800, 960), (795, 985), (650, 975)]), paint(BIKE_DARK))
    cv.drawPath(poly_path([(700, 838), (770, 800), (800, 880), (745, 880)]), paint(hx("#7fa6c9"), a=0.75))
    cv.drawCircle(800, 955, 12, paint(hx("#fff6dc")))
    # rider (tucked): leg, torso, arm, helmet
    suit = hx("#151b27")
    boot_toe = (512, 1052 - 14 * lever_up(t))
    cv.drawLine(455, 905, 560, 985, paint(suit, stroke=48, cap=skia.Paint.kRound_Cap))        # thigh
    cv.drawLine(560, 985, 478, 1040, paint(suit, stroke=40, cap=skia.Paint.kRound_Cap))       # shin
    cv.drawPath(poly_path([(450, 1020), (boot_toe[0] + 8, boot_toe[1] - 14), (boot_toe[0] + 12, boot_toe[1] + 8),
                           (452, 1062)]), paint(hx("#0b0e14")))                                  # boot
    cv.drawPath(poly_path([(430, 890), (600, 800), (640, 840), (470, 925)]), paint(suit))       # torso
    cv.drawPath(poly_path([(430, 890), (600, 800), (606, 812), (440, 900)]), paint(hx("#3a6db0")))
    cv.drawLine(610, 830, 700, 880, paint(suit, stroke=30, cap=skia.Paint.kRound_Cap))        # arm
    cv.drawCircle(640, 790, 46, paint(hx("#f2f4f8")))                                           # helmet
    cv.drawPath(poly_path([(650, 770), (688, 782), (684, 806), (650, 800)]), paint(hx("#1a2a40")))
    # foot peg + shift lever (pivot at the peg, toe arm under the boot tip)
    peg = (460, 1062)
    cv.drawCircle(*peg, 9, paint(hx("#c9d1dc")))
    ang = -0.28 * lever_up(t)
    tip = (peg[0] + 62 * math.cos(ang), peg[1] + 62 * math.sin(ang) - 4)
    cv.drawLine(*peg, *tip, paint(hx("#c9d1dc"), stroke=8, cap=skia.Paint.kRound_Cap))
    # shift rod from the lever up to the gearbox shaft
    rod_a = (peg[0] - 22, peg[1] - 18 + 6 * lever_up(t))
    cv.drawLine(*rod_a, 470, 1000, paint(hx("#aab4c4"), stroke=6))
    cv.restore()
    wheel(cv, B_W, th, t)
    cv.drawCircle(B_W[0], B_W[1], 46, paint(hx("#9aa3b2"), a=0.6, stroke=6))
    return dy


def draw_hook(cv, t):
    if t > S_HOOK[1]:
        return
    k_dive = ease(lin(t, T_WHAT - 0.05, T_WHAT + 0.9))
    a = 1 - clamp(lin(t, T_WHAT + 0.55, T_PROB + 0.1))
    if a <= 0:
        return
    zoom = 1 + 3.2 * k_dive
    fx, fy = 525, 1065
    cv.save()
    cv.translate(fx, fy)
    cv.scale(zoom, zoom)
    cv.translate(-fx, -fy)
    cv.saveLayerAlpha(None, int(255 * a))
    draw_world(cv, t)
    dy = draw_bike(cv, t, appear(t, T_WHAT - 0.35, 0.4))
    cv.restore()
    cv.restore()
    ka = a * (1 - k_dive)
    if ka <= 0:
        return
    # dash overlays: tach with the gear, chips
    kg = appear(t, 0.0, 0.3) * ka
    if kg > 0:
        r = rpm_hook(t)
        brand.gauge(cv, 800, 650, 112, r, vmax=14000, redline=12500, step_minor=1000, step_major=2000,
                    label=None, unit="GEAR", readout=gear_hook(t), alpha=kg)
        brand.lamp(cv, 800, 812, "SHIFT", clamp((r - 12100) / 250) * (1 if int(t * 12) % 2 == 0 else 0.6), w=170,
                   h=50)
    f = font("inter_xb", 28)
    k1 = appear(t, T_CHANGES, 0.3) * ka
    if k1 > 0:
        pill(cv, 70, 560, "THROTTLE 100 %", f, INK, border=GREEN, a=k1, dot=GREEN, tracking=2)
    k2 = appear(t, T_FLAT, 0.3) * ka
    if k2 > 0:
        pill(cv, 70, 640, "CLUTCH: UNTOUCHED", f, INK, border=CYAN, a=k2, dot=CYAN, tracking=2)
    brand.label(cv, t, "QUICKSHIFTER", (450, 1030 + dy), (100, 1285), AMBER, T_QS_H - 0.05, T_WHAT - 0.2)
    if T_SHIFTH - 0.1 < t < T_SHIFTH + 1.2:
        kk = win(t, T_SHIFTH - 0.1, T_SHIFTH + 1.2, 0.1, 0.3) * ka
        pill(cv, 560, 1130 + dy, "3 → 4", font("inter_blk", 36), INK, bg=hx("#06281a"), border=GREEN, a=kk,
             align="center", tracking=2)
    brand.stamp(cv, t, "NO CLUTCH?", T_NOCL - 0.1, dur=1.2, center=(600, 1360), color=YEL, bg=hx("#2a2405"))


# ================================================================== SENSOR: the shift linkage
PIV = (420.0, 1180.0)        # lever pivot (foot peg)
ARM = (640.0, 700.0)         # gearbox shift-shaft centre


def sensor_press(t):
    """0..1 foot force on the lever (builds on 'press', peaks past the threshold on 'feels')."""
    return ease(lin(t, T_PRESS - 0.05, T_FEELS + 0.1)) * (1 - 0.15 * ease(lin(t, T_FORCE + 0.4, T_RE + 0.6)))


THRESH = 0.7


def draw_sensor(cv, t, a):
    if a <= 0:
        return
    cv.saveLayerAlpha(None, int(255 * clamp(a)))
    fp = sensor_press(t)
    ang = -0.09 * fp
    # crankcase edge + shift shaft
    cs = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(460, 540, 900, 900), 40, 40)
    cv.drawRRect(cs, paint(hx("#0d1626"), a=0.85))
    cv.drawRRect(cs, paint(hx("#2c3a52"), stroke=2.5))
    draw_text(cv, "GEARBOX", 490, 580, font("inter_xb", 20), MUTED, tracking=3)
    cv.drawCircle(*ARM, 34, paint(STEEL))
    cv.drawCircle(*ARM, 34, paint(STEEL_D, stroke=3))
    arm_ang = math.radians(125) - 0.12 * fp
    arm_end = (ARM[0] + 170 * math.cos(arm_ang), ARM[1] + 170 * math.sin(arm_ang))
    cv.drawLine(*ARM, *arm_end, paint(STEEL, stroke=22, cap=skia.Paint.kRound_Cap))
    # lever: pivot, toe arm to the left, rod arm up-right
    toe = (PIV[0] - 230 * math.cos(ang), PIV[1] + 230 * math.sin(ang))
    rod_arm = (PIV[0] + 90 * math.cos(-1.35 + ang), PIV[1] + 90 * math.sin(-1.35 + ang))
    cv.drawLine(*PIV, *toe, paint(hx("#c9d1dc"), stroke=18, cap=skia.Paint.kRound_Cap))
    cv.drawLine(*PIV, *rod_arm, paint(hx("#c9d1dc"), stroke=18, cap=skia.Paint.kRound_Cap))
    cv.drawCircle(*PIV, 20, paint(STEEL_D))
    cv.drawCircle(*PIV, 20, paint(INK, stroke=3))
    cv.drawCircle(*toe, 18, paint(hx("#c9d1dc")))
    # boot under the toe (pressing up)
    bt = (toe[0] + 10, toe[1] + 24)
    cv.drawPath(poly_path([(bt[0] - 90, bt[1] + 10), (bt[0] + 40, bt[1] - 6), (bt[0] + 52, bt[1] + 40),
                           (bt[0] - 120, bt[1] + 70)]), paint(hx("#0b0e14")))
    cv.drawPath(poly_path([(bt[0] - 90, bt[1] + 10), (bt[0] + 40, bt[1] - 6), (bt[0] + 52, bt[1] + 40),
                           (bt[0] - 120, bt[1] + 70)]), paint(hx("#3a4456"), stroke=2))
    if fp > 0.02:
        arrow(cv, (bt[0] - 10, bt[1] + 120), (bt[0] - 10, bt[1] + 40), YEL, a=clamp(fp * 2), w=7)
    # shift rod with the in-line sensor
    p0, p1 = np.array(rod_arm), np.array(arm_end)
    cv.drawLine(*p0, *p1, paint(hx("#aab4c4"), stroke=12, cap=skia.Paint.kRound_Cap))
    mid = (p0 + p1) / 2
    u = (p1 - p0) / np.linalg.norm(p1 - p0)
    n = np.array([-u[1], u[0]])
    lit = clamp((fp - THRESH) / 0.08)
    box = [mid - u * 60 - n * 26, mid + u * 60 - n * 26, mid + u * 60 + n * 26, mid - u * 60 + n * 26]
    ks = appear(t, T_SENSOR - 0.1, 0.35)
    if ks > 0:
        if lit > 0:
            cv.drawPath(poly_path(box), paint(AMBER, a=0.5 * lit * ks, blur=18))
        cv.drawPath(poly_path(box), paint(mix(hx("#1a2130"), hx("#3a2a05"), lit), a=ks))
        cv.drawPath(poly_path(box), paint(mix(STEEL, AMBER, max(lit, 0.4)), a=ks, stroke=3))
        # strain-gauge zig-zag (stretches a hair with the force)
        zz = [mid - u * 44 + n * (10 if i % 2 else -10) + u * (88 / 10) * i * (1 + 0.03 * fp) for i in range(11)]
        cv.drawPath(poly_path(zz, close=False), paint(mix(MUTED, AMBER, lit), a=ks, stroke=3))
    brand.label(cv, t, "SENSOR", tuple(mid - n * 30), (600, 1010), AMBER, T_SENSOR - 0.05, T_RE + 0.3)
    brand.label(cv, t, "SHIFT ROD", tuple(p0 + (p1 - p0) * 0.15), (110, 930), STEEL, T_ROD - 0.05, T_RE + 0.3)
    brand.label(cv, t, "LEVER", toe, (150, 1330), STEEL, T_LEVER - 0.1, T_RE + 0.3)
    # sensor types
    f = font("inter_xb", 24)
    for tt, txt, y in ((T_SPRING, "SPRING SWITCH", 1130), (T_STRAIN, "STRAIN GAUGE", 1195)):
        k = appear(t, tt, 0.3)
        if k > 0:
            pill(cv, 470, y, txt, f, INK, border=AMBER, a=k, tracking=2)
    # force meter
    kf = appear(t, T_PRESS - 0.2, 0.35)
    if kf > 0:
        x, y0, y1 = 880, 1340, 1130
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x - 20, y1, x + 20, y0), 10, 10),
                     paint(hx("#263043"), a=kf))
        yv = y0 - (y0 - y1) * fp
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x - 20, yv, x + 20, y0), 10, 10),
                     paint(mix(CYAN, AMBER, lit), a=kf))
        yt = y0 - (y0 - y1) * THRESH
        cv.drawLine(x - 34, yt, x + 34, yt, paint(YEL, a=kf, stroke=3))
        draw_text(cv, "FOOT FORCE", x, y1 - 18, font("inter_xb", 18), MUTED, a=kf, align="center", tracking=2)
        draw_text(cv, "TRIGGER", x - 42, yt + 7, font("inter_xb", 17), YEL, a=kf, align="right", tracking=1)
    # signal to the ECU
    ke = appear(t, T_FEELS - 0.1, 0.35)
    ecu = (760, 470)
    if ke > 0:
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(ecu[0] - 95, ecu[1] - 50, ecu[0] + 95, ecu[1] + 50), 14, 14),
                     paint(hx("#121a28"), a=ke))
        on = clamp(lin(t, T_FEELS + 0.25, T_FEELS + 0.45))
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(ecu[0] - 95, ecu[1] - 50, ecu[0] + 95, ecu[1] + 50), 14, 14),
                     paint(mix(STEEL, AMBER, on), a=ke, stroke=3))
        draw_text(cv, "ECU", ecu[0], ecu[1] + 14, font("inter_blk", 40), INK, a=ke, align="center", tracking=4)
        path = [tuple(mid + n * 26), (mid[0] + n[0] * 26, 620), (ecu[0] - 60, 620), (ecu[0] - 60, ecu[1] + 50)]
        pth = poly_path(path, close=False)
        cv.drawPath(pth, paint(AMBER, a=0.6 * ke, stroke=3))
        prog = lin(t, T_FEELS, T_FEELS + 0.4)
        if 0 < prog < 1:
            seg = np.array(path)
            lens = np.linalg.norm(np.diff(seg, axis=0), axis=1)
            dd = prog * lens.sum()
            for i, ln in enumerate(lens):
                if dd <= ln:
                    q = seg[i] + (seg[i + 1] - seg[i]) * dd / ln
                    break
                dd -= ln
            look.bloom(cv, q[0], q[1], 10, AMBER, a=0.9)
    cv.restore()


# ================================================================== KEY: spark / fuel + status
def draw_key_icons(cv, t, a):
    if a <= 0:
        return
    f = font("inter_xb", 28)
    items = [("SPARK", T_SPARK), ("FUEL", T_FUEL)]
    x = 170
    for txt, tt in items:
        k = appear(t, tt, 0.3) * a
        off = clamp(lin(t, tt, tt + 0.2)) * (1 - clamp(lin(t, T_BACK, T_BACK + 0.3)))
        if k <= 0:
            x += 250
            continue
        box = pill(cv, x, 885, txt, f, INK, border=mix(GREEN, RED, off), a=k, tracking=3)
        if off > 0.05:
            cross_icon(cv, box[0] + box[1] + 24, 885, 28, RED, a=k * off)
        x += 250
    draw_text(cv, "OR", 390, 895, font("inter_xb", 22), MUTED, a=appear(t, T_FUEL - 0.1, 0.3) * a, align="center")


# ================================================================== RESULT: shift-time bars + blipper
def draw_result(cv, t, a):
    if a <= 0:
        return
    kb = appear(t, T_FRACTION - 0.1, 0.4) * a * (1 - appear(t, T_GOING - 0.2, 0.4))
    if kb > 0:
        rr = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(80, 640, 900, 1040), 26, 26)
        cv.drawRRect(rr, paint(hx("#0b111c"), a=0.9 * kb))
        cv.drawRRect(rr, paint(hx("#2a3446"), a=kb, stroke=2))
        draw_text(cv, "POWER INTERRUPTED PER UPSHIFT", 120, 690, font("inter_xb", 22), MUTED, a=kb, tracking=3)
        rows = [("CLUTCH SHIFT", 600, CYAN, "≈ 600 ms"), ("QUICKSHIFTER", 50, GREEN, "~ 50 ms")]
        for i, (name, ms, c, txt) in enumerate(rows):
            y = 790 + 150 * i
            draw_text(cv, name, 120, y - 22, font("inter_xb", 28), INK, a=kb, tracking=2)
            grow = ease(lin(t, T_FRACTION + 0.15 * i, T_FRACTION + 0.6 + 0.15 * i))
            w = 600 * ms / 600 * grow
            cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(120, y, 120 + max(w, 8), y + 46), 12, 12),
                         paint(c, a=kb))
            draw_text(cv, txt, 140 + max(w, 8), y + 36, font("inter_blk", 34), c, a=kb * grow)
    kt = appear(t, T_LIFT - 0.1, 0.3) * a * (1 - appear(t, T_GOING - 0.2, 0.4))
    if kt > 0:
        box = pill(cv, 540, 1180, "THROTTLE: STILL 100 %", font("inter_blk", 34), INK, border=GREEN, a=kt,
                   align="center", tracking=2)
    # downshift blip
    kd = appear(t, T_GOING - 0.1, 0.45) * a * (1 - appear(t, T_OUTRO - 0.1, 0.4))
    if kd > 0:
        blip = win(t, T_BLIPS - 0.05, T_BLIPS + 0.9, 0.12, 0.5)
        r = 7000 + 3200 * ease(lin(t, T_BLIPS - 0.05, T_BLIPS + 0.2)) - 1200 * ease(lin(t, T_BLIPS + 0.5, T_MATCH + 0.6))
        r = 7000 if t < T_BLIPS - 0.05 else r
        g = "5" if t < T_BLIPS + 0.25 else "4"
        brand.gauge(cv, 540, 880, 190, r, vmax=14000, redline=12500, step_minor=1000, step_major=2000,
                    label=None, unit="GEAR", readout=g, alpha=kd)
        thr = 0.0 if t < T_BLIPS - 0.05 else blip
        # throttle bar
        x0, x1, y = 250, 830, 1200
        draw_text(cv, "THROTTLE (RIDE-BY-WIRE)", x0, y - 24, font("inter_xb", 22), MUTED, a=kd, tracking=2)
        cv.drawLine(x0, y, x1, y, paint(hx("#263043"), a=kd, stroke=16))
        cv.drawLine(x0, y, x0 + (x1 - x0) * max(0.02, 0.45 * thr), y, paint(AMBER, a=kd, stroke=16))
        if blip > 0.1:
            pill(cv, 540, 1290, "AUTO BLIP", font("inter_blk", 34), INK, bg=hx("#3a2a05"), border=AMBER,
                 a=kd * clamp(blip * 2), align="center", tracking=3)


def draw_recap(cv, t):
    k = win(t, T_FOOT_O - 0.2, T_END + 0.3, 0.3, 0.3) * (1 - current.ending_k(t))
    if k <= 0:
        return
    f = font("inter_blk", 46)
    items = [("YOUR FOOT: MOVES THE GEARS", CYAN, T_FOOT_O), ("ENGINE: LETS GO ~50 ms", RED, T_ENGINE_O)]
    for i, (txt, c, tt) in enumerate(items):
        ki = appear(t, tt, 0.35) * k
        pill(cv, 540, 820 + 150 * i, txt, f, INK, border=c, a=ki, align="center", pad=(32, 22), tracking=2)


# ================================================================== status + stamps
def draw_status(cv, t):
    k = (1 - current.ending_k(t))
    if T_PROB - 0.1 < t < T_NORM:
        kk = k * appear(t, T_UNDER, 0.3)
        brand.status_pill(cv, kk, "UNDER POWER: LOADED", RED)
        brand.readout(cv, kk, "100 %", "TORQUE ON THE DOGS", frac=active_shift(t).torque(t), bar_color=RED)
        return
    if T_NORM <= t < T_SEN:
        tq = SH_NORM.torque(t)
        brand.status_pill(cv, k, "NORMAL SHIFT", CYAN)
        brand.readout(cv, k, f"{tq * 100:.0f} %", "TORQUE ON THE DOGS", frac=tq, bar_color=CYAN)
        brand.note(cv, "ANIMATION SLOWED", k * 0.9)
        return
    if T_SEN <= t < T_KEY:
        brand.status_pill(cv, k * appear(t, T_SEN, 0.3), "QUICKSHIFTER SENSOR", AMBER)
        return
    if T_KEY <= t < T_RES:
        tq = SH_KEY.torque(t)
        if t < T_DROP:
            brand.status_pill(cv, k, "POWER CUT" if t > T_CUT else "SENSOR TRIGGERED", RED if t > T_CUT else AMBER)
        else:
            brand.status_pill(cv, k, "NEXT GEAR: POWER BACK", GREEN)
        brand.readout(cv, k, f"{tq * 100:.0f} %", "ENGINE POWER", frac=tq, bar_color=GREEN if t > T_DROP else RED)
        brand.note(cv, "ANIMATION SLOWED · ~50 ms REAL", k * 0.9)
        return
    if T_RES <= t < T_OUTRO:
        if t < T_GOING - 0.2:
            brand.status_pill(cv, k, "UPSHIFT, FLAT OUT", GREEN)
        else:
            brand.status_pill(cv, k, "DOWNSHIFT: AUTO BLIPPER", AMBER)


def draw_stamps(cv, t):
    brand.stamp(cv, t, "STUCK", T_CANT - 0.05, dur=1.3, center=(540, 920), color=RED)
    brand.stamp(cv, t, "THEN WHAT?", T_DO - 0.15, dur=1.4, center=(300, 470), color=YEL, bg=hx("#2a2405"))
    brand.stamp(cv, t, "DOGS IN", T_DROP - 0.02, dur=1.1, center=(540, 455), color=GREEN, bg=hx("#06281a"))


def draw(cv, t):
    draw_hook(cv, t)
    kd = scene_k(t, S_DOGS)
    draw_cluster(cv, t, kd * (1 - appear(t, T_NORM - 0.1, 0.4)))
    draw_graph(cv, t, kd * appear(t, T_NORM - 0.1, 0.4), "manual")
    draw_map(cv, t, max(kd, scene_k(t, (T_KEY - 0.35, T_RES + 0.2))))
    draw_sensor(cv, t, scene_k(t, S_SENS))
    kk = scene_k(t, S_KEY)
    draw_graph(cv, t, kk, "qs")
    draw_key_icons(cv, t, kk)
    draw_result(cv, t, scene_k(t, S_RES, fout=0.01))
    draw_recap(cv, t)
    draw_status(cv, t)
    draw_stamps(cv, t)


# ================================================================== sound (synthesized here)
SR = 48000
SFX_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sfx")


def _norm(x, pk=0.9):
    x = np.asarray(x, np.float64)
    x = x / (np.abs(x).max() + 1e-9) * pk
    n = int(0.005 * SR)
    x[:n] *= np.linspace(0, 1, n)
    x[-n:] *= np.linspace(1, 0, n)
    return x.astype(np.float32)


def _bp(x, lo, hi):
    from scipy import signal
    b, a = signal.butter(2, [lo / (SR / 2), hi / (SR / 2)], "band")
    return signal.lfilter(b, a, x)


def _engine(rpm_fn, dur, cut=None, t0=0.0):
    """Generic high-revving inline-four (firing = 2 x crank frequency) + wind; cut=(ta, tb) drops the combustion."""
    rng = np.random.default_rng(2)
    N = int(dur * SR)
    tt = np.arange(N) / SR
    rpm = np.array([rpm_fn(t0 + x) for x in tt[::240]])
    rpm = np.interp(tt, tt[::240], rpm)
    ph = TAU * np.cumsum(rpm / 60.0) / SR
    x = np.zeros(N)
    for o, aa in {2.0: 1.0, 4.0: 0.45, 1.0: 0.15, 6.0: 0.2, 8.0: 0.08}.items():
        x += aa * np.sin(o * ph + 0.3 * o)
    x = np.tanh(1.4 * x)
    g = np.ones(N)
    if cut:
        m = (tt + t0 > cut[0]) & (tt + t0 < cut[1])
        g[m] = 0.15
        from scipy.ndimage import uniform_filter1d
        g = uniform_filter1d(g, int(0.006 * SR))
    x = x * g + 0.35 * _bp(rng.standard_normal(N), 300, 5000)
    env = np.minimum(1, tt / 0.15) * np.minimum(1, (tt[-1] - tt) / 0.5)
    return _norm(x * env, 0.85)


def _blip(dur=1.6):
    def r(x):
        return 7000 + 3200 * ease(clamp((x - 0.2) / 0.25)) - 1400 * ease(clamp((x - 0.7) / 0.6))
    return _engine(r, dur)


def _make_sfx():
    import soundfile as sf
    os.makedirs(SFX_DIR, exist_ok=True)
    # the hook cut: ~50 ms around the upshift (real time, not slowed)
    clips = {
        "bike": _engine(rpm_hook, T_WHAT + 0.9, cut=(T_SHIFTH, T_SHIFTH + 0.05)),
        "blip": _blip(),
    }
    for name, x in clips.items():
        sf.write(os.path.join(SFX_DIR, f"{name}.wav"), x, SR)


BEAT_ANCHOR = T_CUT
MUSIC_START = T_WHAT


def sound():
    _make_sfx()
    sfx = [(0.0, "bike", 0.4), (T_SHIFTH - 0.02, "tick", 0.35), (T_NOCL - 0.1, "impact", 0.3),
           (T_WHAT - 0.05, "whoosh_big", 0.35), (T_SHOVES, "clunk", 0.3), (T_FORK, "ratchet", 0.2),
           (T_CANT - 0.05, "impact", 0.3), (T_PULL, "tick", 0.25), (T_SHIFTN + 0.6, "clunk", 0.3),
           (T_SEN - 0.1, "whoosh_down", 0.25), (T_SENSOR, "tick", 0.25), (T_FEELS + 0.25, "spark", 0.25),
           (T_DO - 0.15, "impact", 0.3), (T_KEY - 0.1, "whoosh_down", 0.25), (T_CUT, "spark", 0.3),
           (T_SPARK + 0.1, "tick", 0.25), (T_FUEL + 0.1, "tick", 0.25), (T_DROP, "clunk", 0.35),
           (T_BACK, "impact", 0.3), (T_FRACTION, "whoosh_up", 0.2), (T_BLIPS - 0.25, "blip", 0.35),
           (T_FOOT_O, "tick", 0.3), (T_ENGINE_O, "tick", 0.3)]
    return {"build": (T_RE, T_CUT), "drop": (T_BACK, T_OUTRO - 0.05), "sfx": sfx, "music_gain": 0.6}
