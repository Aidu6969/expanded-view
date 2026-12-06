"""Bugatti W16 visuals + sound plan. Every cue is tied to a narration word via F(line, word).

Scenes
  HOOK   (hook, what)   night street, a low generic hypercar at a red light; four turbo dials above it. The light
                        goes green, the car pulls away and only two of the dials spin. JUST TWO? stamp.
  FOLD   (fold)         top view: sixteen cylinders in one row overflow the engine bay (TOO LONG), then fold into
                        two banks of eight, each a two-row zigzag (VR8), and fit. End-view inset: one bank's two
                        rows 15 degrees apart.
  W      (w)            3/4 x-ray end view built from one crank model: the two banks swing apart to 90 degrees, four
                        rows of four bores, sixteen pistons on one crankshaft (slider-crank kinematics, a power
                        stroke every 45 degrees). The rows trace a W. 8.0 L readout.
  TURBOS (turbos..key)  schematic: two banks, four turbos (two per bank), exhaust (amber) and charge air (cyan)
                        flows, from a simple spool model: exhaust energy ~ rpm^2 split over the active turbos.
                        Low revs + four-way split = LAG; the valve shuts two turbos out, the other two spool fast;
                        at 3,800 rpm the valve opens and all four run.
  RESULT (result)       torque plateau: 1,600 Nm from 2,000 to 6,000 rpm.
Audio: W16 engine note synthesized from the 45-degree firing model + turbo whistle from the spool model.
"""
import math
import os

import numpy as np
import skia

from ev import brand, current, look
from ev.current import tl
from ev.gfx import *
from ev.parts import cyl3, pipe, flow, spline, arrow_head

F, L = tl.find, tl.line
T_TOTAL = tl.total
T_END, T_TOPIC = current.t_end, current.t_topic

# ================================================================== cue times
T_SIXTEEN0 = F("hook", "sixteen")
T_FOUR0 = F("hook", "four")
T_PULL = F("hook", "pull")
T_TWO0 = F("hook", "two")
T_WHAT = L("what")["start"]
T_W16 = F("what", "W16.")
T_FOLD = L("fold")["start"]
T_ROW = F("fold", "row")
T_LONG = F("fold", "long.")
T_FOLDS = F("fold", "folds")
T_BANKS = F("fold", "banks")
T_EIGHT = F("fold", "eight,")
T_ZIG = F("fold", "zigzagged")
T_FIFTEEN = F("fold", "fifteen")
T_W = L("w")["start"]
T_NINETY = F("w", "ninety")
T_CRANK = F("w", "crankshaft.")
T_FRONT = F("w", "front,")
T_ROWS = F("w", "rows")
T_WLET = F("w", "W.")
T_LITRES = F("w", "Eight")
T_BIGGER = F("w", "bigger")
T_TURBOS = L("turbos")["start"]
T_TCHARGERS = F("turbos", "turbochargers.")
T_FOURT = F("turbos", "Four")
T_AIR = F("turbos", "air")
T_RE = L("rehook")["start"]
T_EXH = F("rehook", "exhaust")
T_LOW = F("rehook", "low")
T_SPLIT = F("rehook", "Split")
T_LAG = F("rehook", "lag.")
T_WHATDO = F("rehook", "what")
T_KEY = L("key")["start"]
T_3800 = F("key", "three")
T_SHUTS = F("key", "shuts")
T_ALL = F("key", "All")
T_BOOST = F("key", "boost")
T_FAST = F("key", "fast.")
T_OPENS = F("key", "opens,")
T_ALL4 = F("key", "four")
T_RES = L("result")["start"]
T_NM = F("result", "Sixteen")
T_FLAT = F("result", "flat")
T_2000 = F("result", "two")
T_6000 = F("result", "six")
T_OUTRO = L("outro")["start"]
T_O_TWO = F("outro", "Two")
T_O_FOUR = F("outro", "four")

STEEL_C = hx("#9aa8bd")

# ================================================================== spool model (illustrative, slowed)
DT = 1 / 120
GRID = np.arange(-1.0, T_TOTAL + 2.0, DT)


def rpm_at(t):
    """Engine speed for the story: launch in the hook, cruise when the turbos are introduced, low revs for the lag
    beat, then a pull from low revs through 3,800 rpm in the key beat."""
    keys = [(-1, 900), (T_PULL - 0.1, 900), (T_PULL + 1.2, 3400), (T_WHAT + 0.5, 3000), (T_TURBOS - 0.3, 5200),
            (T_RE + 0.2, 5200), (T_LOW + 0.3, 1400), (T_SHUTS - 0.05, 1400), (T_OPENS, 3800), (T_ALL4 + 1.2, 5600),
            (T_RES, 5600), (T_OUTRO - 0.2, 1500), (T_O_TWO + 0.1, 1500), (T_O_FOUR, 3800), (T_TOTAL + 2, 6000)]
    ts, vs = zip(*keys)
    return float(np.interp(t, ts, vs))


def n_active(t):
    """How many turbos the exhaust is spread over (2 = sequential low-rpm mode)."""
    if t < T_TURBOS - 0.3:
        return 2
    if t < T_SHUTS:
        return 4
    if t < T_OPENS:
        return 2
    if t < T_OUTRO - 0.3:
        return 4
    if t < T_O_FOUR:
        return 2
    return 4


def _sim():
    w = np.zeros((len(GRID), 4))
    cur = np.zeros(4)
    for i, t in enumerate(GRID):
        r = rpm_at(t)
        E = (r / 6000.0) ** 2
        n = n_active(t)
        for j in range(4):
            on = (j < 2) or n == 4          # turbos 0,1 always run (one per bank); 2,3 are the switchable pair
            share = E / n if on else 0.0
            tgt = clamp(share / 0.09) ** 0.8
            tau = 0.45 if tgt > cur[j] else 0.9
            cur[j] += (tgt - cur[j]) * DT / tau
        w[i] = cur
    ang = np.cumsum(w * 26.0 * DT, axis=0)    # rotation (radians) for drawing, slowed
    return w, ang


W_SIM, A_SIM = _sim()


def turbo_w(t, j):
    return float(np.interp(t, GRID, W_SIM[:, j]))


def turbo_ang(t, j):
    return float(np.interp(t, GRID, A_SIM[:, j]))


def valve_open(t):
    """0 = shut (switchable pair cut off), 1 = open."""
    return 1.0 - clamp(lin(t, T_SHUTS - 0.1, T_SHUTS + 0.25)) + clamp(lin(t, T_OPENS - 0.05, T_OPENS + 0.3))


def boost(t):
    act = [turbo_w(t, j) for j in range(4) if j < 2 or n_active(t) == 4]
    return float(np.mean(np.array(act) ** 2)) if act else 0.0


# ================================================================== turbo wheel (2D compressor face)
def turbo_dial(cv, x, y, r, theta, w, on, a=1.0, label=None, hot=RED):
    """Compressor seen face-on: housing, spinning blades, speed ring. w: 0..1 speed, on: 0..1 active."""
    if a <= 0:
        return
    rim = mix(hx("#3a4456"), hot, 0.85 * on * clamp(0.3 + w))
    cv.drawCircle(x, y, r + 12, paint(hx("#0a0f18"), a=a))
    if on > 0 and w > 0.2:
        cv.drawCircle(x, y, r + 14, paint(hot, a=a * 0.45 * on * w, blur=14))
    cv.drawCircle(x, y, r + 10, paint(rim, a=a, stroke=5))
    cv.drawCircle(x, y, r * 0.98, paint(mix(hx("#121a28"), hx("#1d2433"), on), a=a))
    nb = 7
    for k in range(nb):
        b0 = theta + k * 2 * math.pi / nb
        pts = []
        for s in np.linspace(0, 1, 8):
            rr = r * (0.22 + 0.72 * s)
            bb = b0 + 0.75 * s
            pts.append((x + rr * math.cos(bb), y + rr * math.sin(bb)))
        c = mix(hx("#56627a"), hx("#d5deea"), on)
        cv.drawPath(poly_path(pts, close=False), paint(c, a=a, stroke=max(2.0, r * 0.07), cap=skia.Paint.kRound_Cap))
        if w > 0.45:   # motion blur copy
            pts2 = [(x + (px - x) * math.cos(-0.18) - (py - y) * math.sin(-0.18),
                     y + (px - x) * math.sin(-0.18) + (py - y) * math.cos(-0.18)) for px, py in pts]
            cv.drawPath(poly_path(pts2, close=False), paint(c, a=a * 0.35 * w, stroke=max(2.0, r * 0.06)))
    cv.drawCircle(x, y, r * 0.2, paint(mix(hx("#4b5566"), INK, on), a=a))
    # speed arc
    if w > 0.01:
        rect = skia.Rect.MakeLTRB(x - r - 22, y - r - 22, x + r + 22, y + r + 22)
        cv.drawArc(rect, -90, 360 * clamp(w), False, paint(mix(CYAN, hot, on), a=a * 0.9, stroke=5,
                                                           cap=skia.Paint.kRound_Cap))
    if label:
        draw_text(cv, label, x, y + r + 50, font("inter_xb", 22), mix(MUTED, INK, on), a=a, align="center",
                  tracking=2)


# ================================================================== world: night street launch
HYPER = np.array([[-1.0, 0.10], [-1.0, -0.30], [-0.9, -0.42], [-0.55, -0.50], [-0.28, -0.88], [0.08, -0.94],
                  [0.36, -0.70], [0.62, -0.46], [0.94, -0.30], [1.04, -0.12], [1.04, 0.10], [0.9, 0.22],
                  [-0.92, 0.22]])
HYPER_W = np.array([[-0.24, -0.82], [0.06, -0.87], [0.30, -0.66], [-0.14, -0.6]])


def draw_hyper(cv, x, y, s, a=1.0, wheel_rot=0.0, xray=0.0):
    W_, H_ = 700 * s, 150 * s
    body = np.stack([x + HYPER[:, 0] * W_ / 2, y - 60 * s + HYPER[:, 1] * H_], 1)
    pth = poly_path(spline(np.vstack([body, body[:1]]), 120))
    cv.drawPath(pth, paint(hx("#9fc6ff"), a=a * 0.3, stroke=14 * s, blur=14 * s))
    p = skia.Paint(AntiAlias=True)
    p.setShader(lin_grad((x, y - H_ - 60 * s), (x, y + 30), [hx("#2f3d5c"), hx("#161f31"), hx("#0b111c")]))
    p.setAlphaf(a)
    cv.drawPath(pth, p)
    cv.drawPath(pth, paint(hx("#9fc6ff"), a=a * 0.85, stroke=2.5 * s))
    w = np.stack([x + HYPER_W[:, 0] * W_ / 2, y - 60 * s + HYPER_W[:, 1] * H_], 1)
    cv.drawPath(poly_path(spline(np.vstack([w, w[:1]]), 60)), paint(hx("#0a1220"), a=a))
    # side intake scoop
    sc = [(x - 0.42 * W_ / 2, y - 60 * s - 0.4 * H_), (x - 0.12 * W_ / 2, y - 60 * s - 0.45 * H_),
          (x - 0.18 * W_ / 2, y - 60 * s - 0.05 * H_), (x - 0.4 * W_ / 2, y - 60 * s - 0.08 * H_)]
    cv.drawPath(poly_path(sc), paint(hx("#070b12"), a=a * 0.9))
    if xray > 0:   # engine glow behind the cabin (mid-engine)
        ex, ey = x - 0.55 * W_ / 2, y - 60 * s - 0.35 * H_
        cv.drawCircle(ex, ey, 90 * s, paint(AMBER, a=a * 0.5 * xray, blur=30 * s))
        cv.drawCircle(ex, ey, 60 * s, paint(CYAN, a=a * xray, stroke=3 * s))
    for wx in (-0.62, 0.66):
        cx, cy, r = x + wx * W_ / 2, y - 24 * s, 62 * s
        cv.drawCircle(cx, cy, r, paint(hx("#0a0f18"), a=a))
        cv.drawCircle(cx, cy, r, paint(hx("#3a4456"), a=a, stroke=5 * s))
        cv.drawCircle(cx, cy, r * 0.62, paint(hx("#4a5468"), a=a))
        for k in range(10):
            b = wheel_rot + k * 2 * math.pi / 10
            cv.drawLine(cx + r * 0.15 * math.cos(b), cy + r * 0.15 * math.sin(b), cx + r * 0.58 * math.cos(b),
                        cy + r * 0.58 * math.sin(b), paint(hx("#9aa6ba"), a=a, stroke=3 * s))
    head = (x + 0.98 * W_ / 2, y - 60 * s - 0.2 * H_)
    tail = (x - 1.0 * W_ / 2, y - 60 * s - 0.15 * H_)
    cv.drawCircle(tail[0] + 6, tail[1], 9 * s, paint(RED, a=a))
    cv.drawRect(skia.Rect.MakeLTRB(tail[0], tail[1] - 4 * s, tail[0] + 60 * s, tail[1] + 4 * s), paint(RED, a=a * 0.9))
    return head, tail


def _car_x(t):
    # creeps at the line, then launches on "pull" (the camera follows: the street scrolls instead)
    u = max(0.0, t - T_PULL + 0.05)
    return 470 + 6 * math.sin(t * 2.0) * (1 if t < T_PULL else 0) + 170 * ease(clamp(u / 1.6))


def _scroll(t):
    u = max(0.0, t - T_PULL + 0.05)
    return 260 * u * u if u < 1.5 else 260 * 2.25 + 780 * (u - 1.5)


def _blocks():
    rng = np.random.default_rng(4)
    out, x = [], 0.0
    while x < 1400:
        w_, h_ = rng.uniform(70, 150), rng.uniform(120, 360)
        wins = [(wx - x, wy) for wy in np.arange(1010 - h_ + 20, 1000, 34) for wx in np.arange(x + 12, x + w_ - 20, 26)
                if rng.uniform() < 0.25]
        out.append((x, w_, h_, wins))
        x += w_
    return out, x


BLOCKS, BLOCKS_W = _blocks()


DIAL_X = [210, 430, 650, 870]
DIAL_MAP = [0, 2, 1, 3]   # screen order: bank A runner, bank A switchable, bank B runner, bank B switchable


def draw_hook(cv, t):
    a = clamp(1 - lin(t, T_W16 - 0.1, T_FOLD + 0.1))
    if a <= 0:
        return
    zoom = 1 + 2.2 * ease(lin(t, T_WHAT - 0.1, T_FOLD + 0.1))
    cx = _car_x(t)
    zx, zy = cx - 190, 1140
    cv.saveLayerAlpha(None, int(255 * a))
    cv.save()
    cv.translate(zx, zy)
    cv.scale(zoom, zoom)
    cv.translate(-zx, -zy)
    look.night_sky(cv, horizon=1010, t=t, glow=hx("#ff8a4a"), glow_a=0.4)
    # city blocks
    off = (0.35 * _scroll(t)) % BLOCKS_W
    for rep_ in (0, 1):
        for x0, w_, h_, wins in BLOCKS:
            x = x0 - off + rep_ * BLOCKS_W - 20
            if x > 1100 or x + w_ < -20:
                continue
            cv.drawRect(skia.Rect.MakeLTRB(x, 1010 - h_, x + w_ - 6, 1010), paint(hx("#0c1426")))
            for wx, wy in wins:
                cv.drawRect(skia.Rect.MakeXYWH(x + wx, wy, 10, 14), paint(hx("#ffcf7a"), a=0.35))
    cv.drawRect(skia.Rect.MakeLTRB(0, 1010, 1080, 1920), paint(hx("#0d121c")))
    for k in range(-1, 9):    # lane dashes scroll once the car moves
        off = _scroll(t) % 160
        dx = k * 160 - off
        cv.drawRect(skia.Rect.MakeXYWH(dx, 1330, 90, 8), paint(hx("#c9b98a"), a=0.5))
    # traffic light (scrolls away behind the car)
    cv.save()
    cv.translate(-_scroll(t), 0)
    green = clamp(lin(t, T_PULL - 0.25, T_PULL - 0.1))
    cv.drawRect(skia.Rect.MakeXYWH(930, 900, 12, 380), paint(hx("#2a3242")))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(900, 820, 72, 170), 14, 14), paint(hx("#141a26")))
    look.bloom(cv, 936, 856, 22, RED, a=1 - green)
    cv.drawCircle(936, 856, 20, paint(mix(RED, hx("#3a1010"), green)))
    cv.drawCircle(936, 952, 20, paint(mix(hx("#0d3a22"), GREEN, green)))
    if green > 0:
        cv.drawCircle(936, 952, 46, paint(GREEN, a=0.5 * green, blur=20))
    cv.restore()
    look.soft_shadow(cv, cx, 1262, 720, 40, a=0.6)
    for k in range(10):   # idle exhaust shimmer from frame 1
        look.puff(cv, cx - 330, 1205, (t - k * 0.3) % 3.0, life=1.4, size=26, a=0.35, drift=(-90, -40))
    head, tail = draw_hyper(cv, cx, 1250, 1.0, wheel_rot=_scroll(t) / 62.0,
                            xray=clamp(lin(t, T_WHAT - 0.2, T_WHAT + 0.4)))
    look.beam(cv, head, (head[0] + 600, head[1] + 60), 10, 150, a=0.25)
    if t > T_PULL:
        for k in range(6):
            yy = 1100 + 28 * k
            ln = 120 + 260 * clamp(t - T_PULL)
            cv.drawLine(tail[0] - 20 - 40 * k, yy, tail[0] - 20 - 40 * k - ln, yy, paint(hx("#9fc6ff"), a=0.25, stroke=3))
    cv.restore()
    # four turbo dials over the scene
    kd = win(t, T_FOUR0 - 0.15, T_WHAT + 0.4, 0.25, 0.3)
    if kd > 0:
        for i, j in enumerate(DIAL_MAP):
            on = 1.0 if j < 2 else 0.0
            on *= clamp(lin(t, T_PULL - 0.1, T_PULL + 0.3))
            w = turbo_w(t, j) * on
            turbo_dial(cv, DIAL_X[i], 640, 62, turbo_ang(t, j), w, on, a=kd * eback(lin(t, T_FOUR0 + 0.08 * i - 0.15,
                                                                                         T_FOUR0 + 0.08 * i + 0.2)),
                       label="TURBO %d" % (i + 1))
            ko = kd * clamp(lin(t, T_PULL + 0.4, T_PULL + 0.7)) * (1 - on)
            if ko > 0:
                pill(cv, DIAL_X[i], 640, "OFF?", font("inter_blk", 26), INK, border=MUTED, a=ko, align="center",
                     tracking=2)
    ks = win(t, T_SIXTEEN0 - 0.1, T_WHAT + 0.3, 0.2, 0.3)
    if ks > 0:
        pill(cv, 540, 515, "16 CYLINDERS · 4 TURBOS", font("inter_xb", 30), INK, border=RED, a=ks, align="center",
             dot=RED, tracking=2.5)
    cv.restore()
    brand.stamp(cv, t, "JUST TWO?", T_TWO0 - 0.05, dur=1.7, center=(540, 830), color=YEL, bg=hx("#2a2405"))


# ================================================================== FOLD: sixteen in a row -> two zigzag banks
ROW_Y = 900
PITCH_ROW = 70
CR = 28


def row_pos(i):
    return 540 + (i - 7.5) * PITCH_ROW, ROW_Y


def bank_pos(i):
    b = 0 if i < 8 else 1
    j = i if b == 0 else 15 - i      # right half folds back from the far end
    col, r = j // 2, j % 2
    x = 395 + col * 82 + r * 41
    y = (790 if b == 0 else 970) + r * 48
    return x, y


def draw_fold(cv, t, a):
    if a <= 0:
        return
    kf = ease(lin(t, T_FOLDS - 0.1, T_BANKS + 0.4))
    # engine bay outline (top view)
    bx0, bx1, by0, by1 = 300, 780, 700, 1110
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(bx0, by0, bx1, by1), 26, 26)
    kb = win(t, T_ROW - 0.2, 999, 0.3, 0.3)
    cv.drawRRect(rr, paint(hx("#0a1220"), a=0.7 * a * kb))
    p = paint(mix(MUTED, GREEN, kf), a=a * kb, stroke=3)
    p.setPathEffect(skia.DashPathEffect.Make([14, 10], 0))
    cv.drawRRect(rr, p)
    draw_text(cv, "ENGINE BAY, TOP VIEW", 540, by0 - 22, font("inter_xb", 22), MUTED, a=a * kb, align="center",
              tracking=2)
    # crankshaft line after the fold
    kc = a * clamp(lin(t, T_BANKS, T_BANKS + 0.5))
    if kc > 0:
        cv.drawLine(340, 905, 740, 905, paint(STEEL_C, a=kc, stroke=10, cap=skia.Paint.kRound_Cap))
        draw_text(cv, "CRANK", 760, 914, font("inter_xb", 20), MUTED, a=kc)
    # cylinders
    zig = win(t, T_ZIG - 0.1, T_W + 0.2, 0.2, 0.3)
    for i in range(16):
        x0, y0 = row_pos(i)
        x1, y1 = bank_pos(i)
        d = abs(i - 7.5) / 7.5
        k = ease(clamp((kf - 0.15 * (1 - d)) / 0.85))
        x = x0 + (x1 - x0) * k
        y = y0 + (y1 - y0) * k - 90 * math.sin(math.pi * k) * (1 if i < 8 else -1)
        kin = eback(lin(t, T_FOLD + 0.04 * i - 0.2, T_FOLD + 0.04 * i + 0.15))
        if kin <= 0:
            continue
        b = 0 if i < 8 else 1
        c = mix(CYAN, RED if b == 0 else AMBER, k)
        cv.drawCircle(x, y, CR * kin, paint(hx("#0b111c"), a=a))
        cv.drawCircle(x, y, CR * kin, paint(c, a=a, stroke=3.5))
        cv.drawCircle(x, y, CR * 0.6 * kin, paint(shade(STEEL, 0.8), a=a))
    # zigzag path through each bank
    if zig > 0:
        for b in (0, 1):
            ids = list(range(8)) if b == 0 else list(range(15, 7, -1))
            pts = [bank_pos(i) for i in ids]
            cv.drawPath(poly_path(pts, close=False), paint(YEL, a=a * zig, stroke=3))
        pill(cv, 860, 815, "BANK 1", font("inter_xb", 24), INK, border=RED, a=a * kf, align="center", tracking=2)
        pill(cv, 860, 1000, "BANK 2", font("inter_xb", 24), INK, border=AMBER, a=a * kf, align="center", tracking=2)
    # too long
    kl = a * win(t, T_LONG - 0.15, T_FOLDS + 0.1, 0.2, 0.3)
    if kl > 0:
        cv.drawLine(40, 980, 1040, 980, paint(RED, a=kl, stroke=4))
        arrow_head(cv, [(900, 980), (1040, 980)], RED, 20, a=kl)
        arrow_head(cv, [(180, 980), (40, 980)], RED, 20, a=kl)
        brand.stamp(cv, t, "TOO LONG", T_LONG - 0.05, dur=1.2, center=(540, 1110), color=RED)
    k8 = a * win(t, T_EIGHT - 0.1, 999, 0.2, 0.3)
    if k8 > 0:
        pill(cv, 540, 1170, "2 BANKS × 8", font("inter_xb", 30), INK, border=GREEN, a=k8, align="center", dot=GREEN,
             tracking=2)
    # 15-degree end-view inset of one bank
    ki = a * win(t, T_FIFTEEN - 0.25, 999, 0.25, 0.3)
    if ki > 0:
        cx, cy = 540, 1335
        for sgn in (-1, 1):
            ang = math.radians(7.5 * sgn)
            ux, uy = math.sin(ang), -math.cos(ang)
            x0, y0 = cx + ux * 20, cy + uy * 20
            x1, y1 = cx + ux * 120, cy + uy * 120
            cv.drawLine(x0, y0, x1, y1, paint(RED, a=ki, stroke=28, cap=skia.Paint.kRound_Cap))
            cv.drawLine(x0, y0, x1, y1, paint(hx("#0b111c"), a=ki, stroke=20, cap=skia.Paint.kRound_Cap))
        rect = skia.Rect.MakeLTRB(cx - 70, cy - 70, cx + 70, cy + 70)
        cv.drawArc(rect, -90 - 7.5, 15, False, paint(YEL, a=ki, stroke=4))
        draw_text(cv, "15°", cx + 52, cy - 82, font("inter_blk", 30), YEL, a=ki)
        draw_text(cv, "ONE BANK, END VIEW", cx - 210, cy - 40, font("inter_xb", 20), MUTED, a=ki, align="center",
                  tracking=1.5)


# ================================================================== W: 3/4 x-ray end view from one crank model
PJW = Proj(515, 1140, 1.85, yaw=80, pitch=16)
R_CR, L_ROD = 34.0, 118.0
BORE_R = 26.0
B_IN, B_OUT, HEAD_OUT = 92.0, 232.0, 252.0
PZ = 70.0
W_DEG = 140.0   # crank speed, deg/s (slowed)
CYLS = []        # (bank, row, j, z)
for b in (0, 1):
    for r in (0, 1):
        for j in range(4):
            CYLS.append((b, r, j, j * PZ + r * PZ / 2 + b * 6.0))
FIRE_SLOT = [0, 9, 4, 13, 2, 11, 6, 15, 1, 8, 5, 12, 3, 10, 7, 14]   # illustrative: one power stroke every 45 degrees


def bank_center(t, b):
    k = ease(lin(t, T_W + 0.1, T_NINETY + 0.5))
    c = 7.5 + 37.5 * k
    return -c if b == 0 else c


def row_angle(t, b, r):
    return bank_center(t, b) + (-7.5 if r == 0 else 7.5)


def crank_deg(t):
    return W_DEG * t


def piston_s(alpha):
    al = math.radians(alpha)
    return R_CR * math.cos(al) + math.sqrt(L_ROD ** 2 - (R_CR * math.sin(al)) ** 2)


def cyl_state(t, k):
    b, r, j, z = CYLS[k]
    phi = row_angle(t, b, r)
    cyc = (crank_deg(t) - 45.0 * FIRE_SLOT[k]) % 720.0      # 0 = this cylinder's firing TDC
    psi = phi + cyc                                         # crank pin direction (deg from vertical)
    s = piston_s(cyc)
    u = np.array([math.sin(math.radians(phi)), -math.cos(math.radians(phi)), 0.0])
    pin = np.array([R_CR * math.sin(math.radians(psi)), -R_CR * math.cos(math.radians(psi)), z])
    fire = math.exp(-cyc / 50.0) if cyc < 160 else 0.0
    return phi, u, s, pin, z, fire


def row_color(b):
    return RED if b == 0 else AMBER


def draw_w(cv, t, a, hl_rows=0.0, wglow=0.0):
    if a <= 0:
        return
    cv.saveLayerAlpha(None, int(255 * clamp(a)))
    # crankshaft (behind): z from -30 to 290
    zs = (-40.0, 4 * PZ + 20)
    cyl3(cv, PJW, (0, 0, zs[1]), (0, 0, zs[0]), 20, STEEL_C, edge=hx("#5b6b84"), edge_w=1.2)
    kcr = win(t, T_CRANK - 0.1, T_FRONT + 0.4, 0.2, 0.4)
    if kcr > 0:
        p0, p1 = PJW(0, 0, zs[0]), PJW(0, 0, zs[1])
        cv.drawLine(p0[0], p0[1], p1[0], p1[1], paint(YEL, a=0.6 * kcr, stroke=16, blur=8))
    # pulley at the front
    cyl3(cv, PJW, (0, 0, -40), (0, 0, -58), 52, hx("#6f7d93"), edge=hx("#9fb6d8"), edge_w=1.2)
    order = sorted(range(16), key=lambda k: -PJW.depth(*(np.array([0, -150, 0]) + np.array([0, 0, CYLS[k][3]]))) -
                   0.001 * k)
    order = sorted(range(16), key=lambda k: -(CYLS[k][3] * PJW.dZ))
    for k in order:
        b, r, j, z = CYLS[k]
        phi, u, s, pin, z, fire = cyl_state(t, k)
        base = np.array([0, 0, z])
        c = row_color(b)
        # bore (glass) + head cap
        cyl3(cv, PJW, base + u * B_IN, base + u * B_OUT, BORE_R + 5, hx("#5d7499"), alpha=0.85, edge=mix(hx("#5d7499"), c, 0.5 + 0.5 * hl_rows),
             edge_w=1.4, fill_a=0.18)
        cyl3(cv, PJW, base + u * B_OUT, base + u * HEAD_OUT, BORE_R + 9, mix(hx("#2a3446"), c, 0.35), alpha=0.95,
             edge=c, edge_w=1.2)
        # rod
        pp = base + u * s
        q0, q1 = PJW(*pin), PJW(*pp)
        cv.drawLine(q0[0], q0[1], q1[0], q1[1], paint(hx("#8592a8"), stroke=9 * PJW.s, cap=skia.Paint.kRound_Cap))
        # combustion glow
        if fire > 0.03:
            g = PJW(*(base + u * (s + 50)))
            cv.drawCircle(g[0], g[1], (18 + 16 * fire) * PJW.s, paint(mix(AMBER, RED, 0.3), a=0.85 * fire, blur=12))
        # piston
        cyl3(cv, PJW, base + u * (s - 8), base + u * (s + 30), BORE_R, mix(hx("#b9c3d2"), AMBER, 0.6 * fire),
             edge=hx("#3a4456"), edge_w=1.0)
    # crank pins over the crank (front ones visible)
    cv.restore()
    # the W
    if wglow > 0:
        pts = []
        for b, r in ((0, 0), (0, 1), (1, 0), (1, 1)):
            phi = math.radians(row_angle(t, b, r))
            tip = PJW(HEAD_OUT * math.sin(phi), -HEAD_OUT * math.cos(phi), -10)
            pts.append(tip)
        o = PJW(0, -40, -10)
        mid1 = PJW(0, -40, -10)
        wpts = [pts[0], o, pts[1], PJW(0, -150, -10), pts[2], o, pts[3]]
        wpts = [pts[0], o + np.array([-30, 0]), pts[1], (pts[1] + pts[2]) / 2 + np.array([0, 60]), pts[2],
                o + np.array([30, 0]), pts[3]]
        cv.drawPath(poly_path(wpts, close=False), paint(YEL, a=0.5 * wglow, stroke=18, blur=10))
        cv.drawPath(poly_path(wpts, close=False), paint(YEL, a=wglow, stroke=7, join=skia.Paint.kRound_Join,
                                                         cap=skia.Paint.kRound_Cap))


def draw_w_overlays(cv, t, a):
    if a <= 0:
        return
    # 90 degree arc between bank centrelines (front)
    k9 = a * win(t, T_NINETY - 0.1, T_FRONT + 0.2, 0.2, 0.3)
    if k9 > 0:
        o = PJW(0, 0, -60)
        for b in (0, 1):
            ph = math.radians(bank_center(t, b))
            e = PJW(300 * math.sin(ph), -300 * math.cos(ph), -60)
            p = paint(YEL, a=k9, stroke=3)
            p.setPathEffect(skia.DashPathEffect.Make([12, 8], 0))
            cv.drawLine(o[0], o[1], e[0], e[1], p)
        draw_text(cv, "90°", o[0], o[1] - 300, font("inter_blk", 44), YEL, a=k9, align="center", glow=8)
    # row tags
    kr = a * win(t, T_ROWS - 0.15, T_LITRES, 0.2, 0.3)
    if kr > 0:
        for i, (b, r) in enumerate(((0, 0), (0, 1), (1, 0), (1, 1))):
            phi = math.radians(row_angle(t, b, r))
            p = PJW((HEAD_OUT + 55) * math.sin(phi), -(HEAD_OUT + 55) * math.cos(phi), 1.5 * PZ)
            cv.drawCircle(p[0], p[1], 24, paint(hx("#0b111c"), a=kr))
            cv.drawCircle(p[0], p[1], 24, paint(row_color(b), a=kr, stroke=3))
            draw_text(cv, str(i + 1), p[0], p[1] + 10, font("inter_blk", 28), INK, a=kr, align="center")
        pill(cv, 540, 1345, "4 ROWS OF 4 = 16", font("inter_xb", 30), INK, border=YEL, a=kr, align="center",
             tracking=2)
    kw = a * win(t, T_WLET - 0.15, T_LITRES + 0.1, 0.15, 0.3)
    if kw > 0:
        draw_text(cv, "W", 540, 640, font("inter_blk", 150), YEL, a=kw, align="center", glow=18)
    brand.label(cv, t, "ONE CRANKSHAFT", tuple(PJW(0, 0, 3 * PZ)), (640, 1290), INK, T_CRANK - 0.15, T_FRONT + 0.4)
    kv = a * win(t, T_BIGGER - 0.15, 999, 0.2, 0.3)
    if kv > 0:
        pill(cv, 540, 1345, "NO BIGGER THAN A V12", font("inter_xb", 30), INK, border=GREEN, a=kv, align="center",
             dot=GREEN, tracking=2)


# ================================================================== TURBOS: schematic top view
BANK_X = (430, 650)
TURBO_POS = {0: (215, 800), 2: (215, 1090), 1: (865, 800), 3: (865, 1090)}   # j: 0,2 bank A; 1,3 bank B
PLENUM = (540, 660)


def _exh_path(j):
    tx, ty = TURBO_POS[j]
    left = j in (0, 2)
    bx = BANK_X[0] - 60 if left else BANK_X[1] + 60
    sx = tx + (62 if left else -62)
    pts = [(bx, 945), (bx + (-40 if left else 40), 945), (sx + (40 if left else -40), ty), (sx, ty)]
    return spline(np.array(pts, float), 60)


def _air_path(j):
    tx, ty = TURBO_POS[j]
    left = j in (0, 2)
    pts = [(tx, ty - 64), (tx, ty - 120 if ty < 900 else ty - 150), (tx + (60 if left else -60), PLENUM[1] + 10),
           (PLENUM[0] + (-50 if left else 50), PLENUM[1])]
    if ty > 900:
        x2 = tx + (95 if left else -95)
        pts = [(tx + (60 if left else -60), ty - 20), (x2, ty - 20), (x2, 900), (x2, PLENUM[1] + 40),
               (PLENUM[0] + (-60 if left else 60), PLENUM[1] + 10)]
    return spline(np.array(pts, float), 60)


EXH = {j: _exh_path(j) for j in range(4)}
AIRP = {j: _air_path(j) for j in range(4)}


def _valve_pos(j):
    return EXH[j][len(EXH[j]) // 2]


def draw_banks_top(cv, t, a):
    for b, x in enumerate(BANK_X):
        rr = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x - 60, 760, x + 60, 1130), 22, 22)
        cv.drawRRect(rr, paint(hx("#101a2b"), a=a))
        cv.drawRRect(rr, paint(row_color(b), a=a, stroke=3))
        for k in range(8):
            cx = x + (-22 if k % 2 == 0 else 22)
            cy = 800 + k * 42
            fk = 0.0
            ph = (crank_deg(t) / 45.0 + k * 2 + b) % 16
            if ph < 1.0:
                fk = 1 - ph
            cv.drawCircle(cx, cy, 17, paint(mix(shade(STEEL, 0.7), AMBER, fk), a=a))
        draw_text(cv, "BANK %d" % (b + 1), x, 1170, font("inter_xb", 22), MUTED, a=a, align="center", tracking=2)
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(PLENUM[0] - 110, PLENUM[1] - 34, PLENUM[0] + 110, PLENUM[1] + 34),
                               30, 30)
    cv.drawRRect(rr, paint(hx("#0e1a2c"), a=a))
    cv.drawRRect(rr, paint(CYAN, a=a, stroke=2.5))
    draw_text(cv, "AIR IN", PLENUM[0], PLENUM[1] + 9, font("inter_xb", 22), CYAN, a=a, align="center", tracking=2)


def draw_turbos(cv, t, a):
    if a <= 0:
        return
    cv.saveLayerAlpha(None, int(255 * clamp(a)))
    draw_banks_top(cv, t, 1.0)
    rpm = rpm_at(t)
    E = (rpm / 6000.0) ** 2
    vo = clamp(valve_open(t))
    for j in range(4):
        on = 1.0 if (j < 2 or n_active(t) == 4) else 0.0
        on_s = 1.0 if j < 2 else vo
        share = E / n_active(t) if on else 0.0
        pipe(cv, EXH[j], 20, hx("#a0623a"), a=0.9)
        pipe(cv, AIRP[j], 18, hx("#2a6f8a"), a=0.85)
        if on_s > 0.05:
            spacing = 62 - 34 * clamp(share / 0.3)
            flow(cv, EXH[j], t, 120 + 520 * clamp(share / 0.3) ** 0.5, spacing, AMBER, r=4 + 4 * clamp(share / 0.2),
                 a=on_s, seed=j)
            w = turbo_w(t, j)
            if w > 0.05:
                flow(cv, AIRP[j], t, 80 + 420 * w, 40, CYAN, r=3 + 3 * w, a=on_s * clamp(w * 2), seed=10 + j)
    # valves on the switchable pair
    kv = win(t, T_TURBOS - 0.2, 999, 0.3, 0.3)
    for j in (2, 3):
        vx, vy = _valve_pos(j)
        c = mix(RED, GREEN, vo)
        cv.drawCircle(vx, vy, 22, paint(hx("#0b111c"), a=kv))
        cv.drawCircle(vx, vy, 22, paint(c, a=kv, stroke=4))
        ang = math.radians(90 * (1 - vo))
        cv.drawLine(vx - 17 * math.cos(ang), vy - 17 * math.sin(ang), vx + 17 * math.cos(ang), vy + 17 * math.sin(ang),
                    paint(c, a=kv, stroke=6, cap=skia.Paint.kRound_Cap))
    for j in range(4):
        x, y = TURBO_POS[j]
        on = 1.0 if j < 2 else clamp(vo)
        turbo_dial(cv, x, y, 58, turbo_ang(t, j), turbo_w(t, j), on)
    cv.restore()


def draw_turbo_overlays(cv, t, a):
    if a <= 0:
        return
    kt = a * win(t, T_TCHARGERS - 0.15, T_RE + 0.2, 0.2, 0.3)
    if kt > 0:
        for j in range(4):
            x, y = TURBO_POS[j]
            k = eback(lin(t, T_TCHARGERS - 0.15 + 0.12 * j, T_TCHARGERS + 0.25 + 0.12 * j))
            pill(cv, x, y - 100, "TURBO", font("inter_xb", 22), INK, border=RED, a=kt * clamp(k), align="center",
                 tracking=2)
    ka = a * win(t, T_AIR - 0.15, T_RE + 0.1, 0.2, 0.3)
    if ka > 0:
        pill(cv, 540, 1250, "~380 PS OF AIR EACH", font("inter_xb", 30), INK, border=CYAN, a=ka, align="center",
             dot=CYAN, tracking=2)
    kx = a * win(t, T_EXH - 0.15, T_SPLIT, 0.2, 0.3)
    if kx > 0:
        pill(cv, 540, 1250, "EXHAUST SPINS THE TURBINE", font("inter_xb", 28), INK, border=AMBER, a=kx, align="center",
             dot=AMBER, tracking=1.5)
    ks = a * win(t, T_SPLIT - 0.15, T_KEY, 0.2, 0.3)
    if ks > 0:
        pill(cv, 540, 1250, "LOW REVS ÷ 4 = A TRICKLE EACH", font("inter_xb", 28), INK, border=MUTED, a=ks,
             align="center", tracking=1.5)
    kk = a * win(t, T_SHUTS - 0.15, T_OPENS, 0.2, 0.3)
    if kk > 0:
        pill(cv, 540, 1250, "ALL THE EXHAUST → 2 TURBOS", font("inter_xb", 28), INK, border=RED, a=kk, align="center",
             dot=RED, tracking=1.5)
    ko = a * win(t, T_OPENS - 0.1, T_RES, 0.2, 0.3)
    if ko > 0:
        pill(cv, 540, 1250, "VALVE OPEN: ALL FOUR", font("inter_xb", 28), INK, border=GREEN, a=ko, align="center",
             dot=GREEN, tracking=1.5)
    # boost bar
    kb = a * win(t, T_RE - 0.1, T_RES, 0.3, 0.3)
    if kb > 0:
        x0, x1, y = 180, 900, 1330
        draw_text(cv, "BOOST", 70, y + 10, font("inter_xb", 24), MUTED, a=kb, tracking=2)
        cv.drawLine(x0, y, x1, y, paint(hx("#263043"), a=kb, stroke=18, cap=skia.Paint.kRound_Cap))
        bv = boost(t)
        cv.drawLine(x0, y, x0 + (x1 - x0) * clamp(bv), y, paint(mix(CYAN, RED, clamp(bv)), a=kb, stroke=18,
                                                              cap=skia.Paint.kRound_Cap))


# ================================================================== RESULT: torque plateau
GR = (170, 760, 740, 420)


def _gx(rpm):
    return GR[0] + GR[2] * rpm / 7000.0


def _gy(nm):
    return GR[1] + GR[3] * (1 - nm / 1800.0)


def draw_torque(cv, t, a):
    if a <= 0:
        return
    cv.saveLayerAlpha(None, int(255 * clamp(a)))
    brand.graph_box(cv, GR, "TORQUE (Nm) VS ENGINE RPM")
    for r in (2000, 4000, 6000):
        draw_text(cv, f"{r:,}", _gx(r), GR[1] + GR[3] + 34, font("inter_sb", 20), MUTED, align="center")
    prog = ease(lin(t, T_RES + 0.1, T_6000 + 0.4))
    lead = np.array([(_gx(r), _gy(1600 * clamp((r - 900) / 1100) ** 0.6)) for r in np.linspace(900, 2000, 30)])
    brand.curve(cv, lead, MUTED, prog=clamp(prog * 3), dashed=True)
    pl = np.array([(_gx(r), _gy(1600)) for r in np.linspace(2000, 6000, 60)])
    kp = clamp((prog - 0.25) / 0.75)
    if kp > 0:
        brand.curve(cv, pl, RED, prog=kp, width=7)
    for r, tw in ((2000, T_2000), (6000, T_6000)):
        k = win(t, tw - 0.1, 999, 0.2, 0.3)
        if k > 0:
            cv.drawLine(_gx(r), GR[1], _gx(r), GR[1] + GR[3], paint(YEL, a=0.8 * k, stroke=3))
            brand.dot(cv, _gx(r), _gy(1600), YEL)
    kf = win(t, T_FLAT - 0.1, 999, 0.2, 0.3)
    if kf > 0:
        pill(cv, _gx(4000), _gy(1600) + 70, "FLAT: 2,000 – 6,000 RPM", font("inter_xb", 26), INK, border=RED, a=kf,
             align="center", tracking=1.5)
    cv.restore()


# ================================================================== overlays
def draw_top(cv, t):
    k = win(t, T_FOLD - 0.1, T_OUTRO + 0.6, 0.3, 0.3)
    if k <= 0:
        return
    if T_TURBOS - 0.2 <= t < T_RES:
        two = n_active(t) == 2 and t >= T_SHUTS - 0.1
        brand.status_pill(cv, k, "2 TURBOS ONLY" if two else "4 TURBOS", RED if two else CYAN)
        r = rpm_at(t)
        brand.readout(cv, k, f"{int(round(r / 50) * 50):,}", "ENGINE RPM", frac=r / 7000, marker_frac=3800 / 7000,
                      bar_color=RED if r >= 3800 else CYAN)
    elif t < T_TURBOS:
        brand.status_pill(cv, k, "BUGATTI W16", CYAN)
        kl = k * win(t, T_LITRES - 0.1, T_TURBOS, 0.2, 0.3)
        if kl > 0:
            brand.readout(cv, kl, "8.0 L", "16 CYLINDERS")
    elif t >= T_RES:
        kr = k * win(t, T_NM - 0.1, T_OUTRO + 0.4, 0.2, 0.3)
        brand.status_pill(cv, k, "TORQUE", RED)
        if kr > 0:
            brand.readout(cv, kr, "1,600", "NEWTON METRES")
    kn = k * (win(t, T_W, T_TURBOS - 0.2, 0.3, 0.3) + win(t, T_TURBOS + 0.3, T_RES, 0.3, 0.3))
    brand.note(cv, "ANIMATION SLOWED · SIMPLIFIED · SOUNDS SYNTHESIZED", kn, dy=50 if T_TURBOS <= t < T_RES else 0)
    k38 = k * win(t, T_3800 - 0.1, T_ALL, 0.2, 0.3)
    if k38 > 0:
        pill(cv, 870, 452, "SWITCH AT ~3,800", font("inter_xb", 24), INK, border=AMBER, a=k38, align="right",
             tracking=1.5)


def draw_outro(cv, t, a):
    if a <= 0:
        return
    for i, j in enumerate(DIAL_MAP):
        on = 1.0 if j < 2 else clamp(lin(t, T_O_FOUR - 0.1, T_O_FOUR + 0.2))
        turbo_dial(cv, DIAL_X[i], 900, 70, turbo_ang(t, j), turbo_w(t, j) * on, on, a=a, label="TURBO %d" % (i + 1))


def draw(cv, t):
    kE = 1 - current.ending_k(t)
    cv.saveLayerAlpha(None, int(255 * clamp(kE)))
    draw_hook(cv, t)
    kf = win(t, T_FOLD - 0.15, T_W + 0.25, 0.35, 0.35)
    draw_fold(cv, t, kf)
    kw = win(t, T_W - 0.05, T_TURBOS + 0.1, 0.35, 0.35)
    draw_w(cv, t, kw, hl_rows=win(t, T_ROWS - 0.15, T_LITRES, 0.2, 0.3), wglow=win(t, T_WLET - 0.15, T_LITRES + 0.1,
                                                                                    0.15, 0.3))
    draw_w_overlays(cv, t, kw)
    kt = win(t, T_TURBOS - 0.1, T_RES + 0.15, 0.35, 0.35)
    draw_turbos(cv, t, kt)
    draw_turbo_overlays(cv, t, kt)
    draw_torque(cv, t, win(t, T_RES - 0.05, T_OUTRO + 0.15, 0.35, 0.35))
    draw_outro(cv, t, win(t, T_OUTRO - 0.05, 999, 0.35, 0.3))
    draw_top(cv, t)
    brand.stamp(cv, t, "LAG", T_LAG - 0.05, dur=1.2, center=(540, 1160), color=RED)
    brand.stamp(cv, t, "SO WHAT NOW?", T_WHATDO - 0.05, dur=1.4, center=(540, 1160), color=YEL, bg=hx("#2a2405"))
    brand.stamp(cv, t, "2 TURBOS ONLY", T_SHUTS - 0.05, dur=1.3, center=(540, 1160), color=RED)
    brand.stamp(cv, t, "FAST BOOST", T_BOOST - 0.05, dur=1.2, center=(540, 1160), color=AMBER, bg=hx("#2a1a05"))
    brand.stamp(cv, t, "ALL FOUR", T_ALL4 - 0.05, dur=1.4, center=(540, 1160), color=GREEN, bg=hx("#06251a"))
    cv.restore()


# ================================================================== sound
SR = 48000
SFX_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sfx")


def _engine16(t0, dur, seed=3, bright=0.3, whine=0.0):
    """W16 note from the firing model: a pulse every 45 crank degrees (16 per two turns), with a little per-cylinder
    level variation (asymmetric order), plus a turbo whistle that follows the spool model."""
    from scipy import signal
    N = int(dur * SR)
    tt = t0 + np.arange(N) / SR
    rpm = np.interp(tt, tt[::64], [rpm_at(x) for x in tt[::64]])
    ang = np.cumsum(rpm * 6.0 / SR)
    x = np.zeros(N)
    rng = np.random.default_rng(seed)
    gains = rng.uniform(0.75, 1.0, 16)
    k = np.floor(ang / 45.0)
    idx = np.where(np.diff(k) > 0)[0] + 1
    for j in idx:
        gap = 60.0 / rpm[j] * 45.0 / 360.0
        tau = min(0.012, 0.6 * gap)
        n = min(N - j, int(6 * tau * SR))
        e = np.exp(-np.arange(n) / (tau * SR))
        x[j:j + n] += gains[int(k[j]) % 16] * e * (0.6 + 0.4 * rng.standard_normal(n))
    b, a = signal.butter(2, [30 / (SR / 2), (600 + 2200 * bright) / (SR / 2)], "band")
    y = signal.lfilter(b, a, x)
    y = np.tanh(1.6 * y / (np.abs(y).max() + 1e-9))
    if whine > 0:
        wv = np.zeros(N)
        sub = tt[::32]
        for j in range(4):
            ww = np.interp(tt, sub, [turbo_w(s, j) for s in sub])
            on = np.interp(tt, sub, [1.0 if (j < 2 or n_active(s) == 4) else 0.0 for s in sub])
            f = 1800 + 5200 * ww + 90 * j
            ph = np.cumsum(2 * np.pi * f / SR)
            wv += on * ww ** 2 * np.sin(ph)
        y = y + whine * 0.25 * wv
    n = int(0.06 * SR)
    y[:n] *= np.linspace(0, 1, n)
    y[-n:] *= np.linspace(1, 0, n)
    return (y / (np.abs(y).max() + 1e-9) * 0.85).astype(np.float32)


CUES = {
    "w16_launch": (0.0, T_FOLD + 0.2, 0.4, 0.6),
    "w16_idle": (T_W + 0.2, T_TURBOS - 0.1, 0.1, 0.0),
    "w16_turbos": (T_TURBOS - 0.2, T_RES + 0.3, 0.35, 1.0),
    "w16_outro": (T_OUTRO - 0.2, T_END + 0.2, 0.4, 1.0),
}


def _make_sfx():
    import soundfile as sf
    os.makedirs(SFX_DIR, exist_ok=True)
    for i, (name, (t0, t1, br, wh)) in enumerate(CUES.items()):
        sf.write(os.path.join(SFX_DIR, f"{name}.wav"), _engine16(t0, max(t1 - t0, 0.5), seed=31 + i, bright=br,
                                                                 whine=wh), SR)


BEAT_ANCHOR = T_SHUTS
MUSIC_START = T_WHAT


def sound():
    _make_sfx()
    gains = {"w16_launch": 0.7, "w16_idle": 0.35, "w16_turbos": 0.55, "w16_outro": 0.5}
    sfx = [(CUES[n][0], n, gains[n]) for n in CUES]
    sfx += [(T_FOUR0, "tick", 0.3), (T_TWO0, "impact", 0.3), (T_WHAT + 0.05, "whoosh_big", 0.35),
            (T_LONG, "impact", 0.28), (T_FOLDS, "whoosh_up", 0.3), (T_BANKS + 0.3, "clunk", 0.3),
            (T_FIFTEEN, "tick", 0.3), (T_NINETY, "whoosh_down", 0.25), (T_NINETY + 0.5, "clunk", 0.3),
            (T_WLET, "impact", 0.3), (T_TCHARGERS, "tick", 0.3), (T_LAG, "impact", 0.28),
            (T_WHATDO, "whoosh_up", 0.3), (T_SHUTS, "clunk", 0.35), (T_OPENS, "clunk", 0.35),
            (T_ALL4, "impact_long", 0.38), (T_FLAT, "whoosh_down", 0.25)]
    return {"build": (T_RE, T_KEY), "drop": (T_KEY, T_OUTRO - 0.05), "sfx": sfx, "music_gain": 0.6}
