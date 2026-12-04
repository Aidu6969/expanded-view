"""Audi five-cylinder visuals + sound plan. Every cue is tied to a narration word via F(line, word).

Scenes
  HOOK    (hook)          dusk gravel rally stage, a boxy coupe sliding through dust; exhaust rings from the firing
                          model (uneven gaps); a row of five bang lamps; WARBLE? stamp.
  ENGINE  (what..key)     long 3/4 x-ray inline five: one crank (pins 0/216/144/72/288 degrees, so the firing order is
                          1-2-4-5-3 at 144-degree gaps), five rods + pistons from real slider-crank kinematics,
                          combustion flashes, numbered cylinder tags. End-view pin star + 720-degree bang dial.
  STRIPS  (compare)       bang strips over two crank turns: four (every 180), five (every 144), six (every 120).
  ORDER   (key)           crank keyed so each spoken number fires that cylinder; hop arcs (next door = green,
                          across = red); glass exhaust manifold with pulses racing to the collector and an arrival strip.
  OVERLAP (overlap)       power-stroke bars on a 720-degree axis: the five's strokes overlap, the four's only touch.
  HISTORY (history..)     engine-bay fit test (six too long, four too weak, five fits), rally coupe, 50-year counter.
Audio: engine notes synthesized from the same firing model in _engine5() (no recordings).
"""
import math
import os

import numpy as np
import skia

from ev import brand, current, look
from ev.current import tl
from ev.gfx import *
from ev.parts import rev, pipe, spline, path_len, point_at

F, L = tl.find, tl.line
T_TOTAL = tl.total
T_END, T_TOPIC = current.t_end, current.t_topic

# ================================================================== cue times
T_FIVE0 = F("hook", "five")
T_BANGS0 = F("hook", "bangs.")
T_WARBLE0 = F("hook", "warble")
T_WHAT = L("what")["start"]
T_INLINE = F("what", "inline")
T_CRANK = L("crank")["start"]
T_PISTONS = F("crank", "pistons")
T_CRANKSHAFT = F("crank", "crankshaft,")
T_FIRES = F("crank", "fires")
T_TWO_T = F("crank", "two")
T_BANG = F("crank", "bang")
T_144 = F("crank", "hundred")
T_DEG = F("crank", "degrees.")
T_CMP = L("compare")["start"]
T_FOUR = F("compare", "four")
T_TWICE = F("compare", "twice")
T_SIX = F("compare", "six,")
T_THREE_T = F("compare", "three")
T_FIVE = F("compare", "five")
T_BETWEEN = F("compare", "between.")
T_HALF = F("compare", "half.")
T_RE = L("rehook")["start"]
T_WHATIS = F("rehook", "what")
T_KEY = L("key")["start"]
T_ORDER = F("key", "order.")
ORDER_WORDS = [F("key", "One,"), F("key", "two,"), F("key", "four,"), F("key", "five,"), F("key", "three.")]
T_HOPS = F("key", "hops")
T_NEXT = F("key", "next")
T_JUMPS = F("key", "jumps")
T_ACROSS = F("key", "across")
T_EXHAUST = F("key", "exhaust")
T_NEAR = F("key", "near,")
T_FAR = F("key", "far.")
T_LOPSIDED = F("key", "lopsided")
T_WARBLE = F("key", "warble.")
T_OVL = L("overlap")["start"]
T_STARTS = F("overlap", "starts")
T_ENDS = F("overlap", "ends,")
T_SMOOTHER = F("overlap", "smoother")
T_FOURO = F("overlap", "four.")
T_HIST = L("history")["start"]
T_PICKED = F("history", "picked")
T_1976 = F("history", "nineteen")
T_SIXH = F("history", "six")
T_FIT = F("history", "fit,")
T_FOURH = F("history", "four")
T_ENOUGH = F("history", "enough.")
T_RALLY = F("history", "rally")
T_FAMOUS = F("history", "famous.")
T_FUT = L("future")["start"]
T_FIFTY = F("future", "Fifty")
T_OUT = F("future", "out.")
T_OUTRO = L("outro")["start"]

ORDER = [1, 2, 4, 5, 3]
FIRE_MARK = {1: 0.0, 2: 144.0, 4: 288.0, 5: 432.0, 3: 576.0}         # 720-degree firing angles
PIN = {c: (-FIRE_MARK[c]) % 360.0 for c in range(1, 6)}             # 0/216/144/72/288: all multiples of 72

# ================================================================== crank angle (keyed to the spoken order)
W0 = 150.0  # deg/s, slowed


def _build_crank():
    ts, angs = [-1.0], [0.0]

    def at_const(t):
        return angs[-1] + W0 * (t - ts[-1])
    # constant until the rehook, then land cylinder 1 on "One,"
    v = at_const(T_RE)
    ts.append(T_RE); angs.append(v)
    a1 = 720.0 * math.ceil((angs[-1] + 110.0 * (ORDER_WORDS[0] - T_RE)) / 720.0)
    ts.append(ORDER_WORDS[0]); angs.append(a1)
    for i in range(1, 5):
        ts.append(ORDER_WORDS[i]); angs.append(a1 + 144.0 * i)
    t_last = ORDER_WORDS[-1]
    ts.append(T_TOTAL + 3.0); angs.append(angs[-1] + W0 * (T_TOTAL + 3.0 - t_last))
    g = np.arange(-1.0, T_TOTAL + 3.0, 1 / 240)
    a = np.interp(g, ts, angs)
    # soften the speed changes a little (moving average of the angle keeps it monotone)
    k = 25
    a = np.convolve(np.pad(a, (k, k), mode="edge"), np.ones(2 * k + 1) / (2 * k + 1), mode="valid")
    # re-pin the spoken keyframes exactly
    for tk, ak in zip(ts[2:7], angs[2:7]):
        i = int(round((tk + 1.0) * 240))
        a[max(0, i - 6):i + 7] += ak - a[i]
    a = np.maximum.accumulate(a) + np.arange(len(a)) * 1e-5
    return g, a


_TS, _ANG = _build_crank()


def crank_deg(t):
    return float(np.interp(t, _TS, _ANG))


def t_at_deg(d):
    return float(np.interp(d, _ANG, _TS))


def _fires():
    out = []
    for c, m in FIRE_MARK.items():
        k0 = math.floor((_ANG[0] - m) / 720.0)
        k1 = math.ceil((_ANG[-1] - m) / 720.0)
        for k in range(k0, k1 + 1):
            d = m + 720.0 * k
            if _ANG[0] <= d <= _ANG[-1]:
                out.append((t_at_deg(d), c))
    return sorted(out)


FIRES = _fires()


def fire_age(t, cyl):
    """Seconds since this cylinder last fired (large if never)."""
    best = 99.0
    for tf, c in FIRES:
        if c == cyl and tf <= t:
            best = t - tf
    return best


def any_fire_age(t):
    best = 99.0
    for tf, c in FIRES:
        if tf <= t:
            best = t - tf
    return best


# ================================================================== engine geometry
PJ = Proj(505, 800, 1.12, yaw=58, pitch=24)
XC = {c: -220.0 + 110.0 * (c - 1) for c in range(1, 6)}
R_CR, L_ROD = 40.0, 132.0
BORE = 42.0
DECK = -210.0     # top of the bores
HEAD = -262.0     # top of the head
STEEL_C = hx("#9aa8bd")
PIN_C = hx("#c9d4e3")


def piston_y(theta):
    th = math.radians(theta)
    return -(R_CR * math.cos(th) + math.sqrt(L_ROD ** 2 - (R_CR * math.sin(th)) ** 2))


def cyl_theta(t, c):
    return crank_deg(t) + PIN[c]


def tag_pos(c, pj=PJ):
    return tuple(pj(XC[c], HEAD - 62, 0.0))


def port_pos(c, pj=PJ):
    return tuple(pj(XC[c], HEAD + 26, -58.0))


def _box_edges(pj, x0, x1, y0, y1, z0, z1):
    P = {}
    for i, x in enumerate((x0, x1)):
        for j, y in enumerate((y0, y1)):
            for k, z in enumerate((z0, z1)):
                P[i, j, k] = pj(x, y, z)
    E = []
    for i in (0, 1):
        for j in (0, 1):
            E.append((P[i, j, 0], P[i, j, 1], (i, j, None)))
    for i in (0, 1):
        for k in (0, 1):
            E.append((P[i, 0, k], P[i, 1, k], (i, None, k)))
    for j in (0, 1):
        for k in (0, 1):
            E.append((P[0, j, k], P[1, j, k], (None, j, k)))
    return E, P


def draw_block(cv, a, front):
    """X-ray block + head wireframe. front=False draws the hidden (far) edges dim, True the near ones."""
    for (x0, x1, y0, y1, z0, z1) in ((-290, 290, DECK, 40, -62, 62), (-290, 290, HEAD, DECK, -66, 66)):
        E, P = _box_edges(PJ, x0, x1, y0, y1, z0, z1)
        for p0, p1, idx in E:
            # far edges: the ones on x0 side (far) or z1 side (far) or y top hidden? keep it simple: by depth
            mid = ((x0 if idx[0] == 0 else x1) if idx[0] is not None else 0.5 * (x0 + x1),
                   (y0 if idx[1] == 0 else y1) if idx[1] is not None else 0.5 * (y0 + y1),
                   (z0 if idx[2] == 0 else z1) if idx[2] is not None else 0.5 * (z0 + z1))
            d = PJ.depth(*mid)
            far = d > PJ.depth(0, (y0 + y1) / 2, 0)
            if far == (not front):
                cv.drawLine(p0[0], p0[1], p1[0], p1[1], paint(CYAN, a=a * (0.22 if far else 0.55), stroke=2.2))
    if not front:
        # translucent faces for some body
        top = [PJ(x, HEAD, z) for x, z in ((-290, -66), (290, -66), (290, 66), (-290, 66))]
        cv.drawPath(poly_path(top), paint(hx("#38d3ff"), a=0.05 * a))
        side = [PJ(x, y, -62) for x, y in ((-290, DECK), (290, DECK), (290, 40), (-290, 40))]
        cv.drawPath(poly_path(side), paint(hx("#38d3ff"), a=0.035 * a))


def draw_engine(cv, t, a, glow_num=None):
    if a <= 0:
        return
    cv.saveLayerAlpha(None, int(255 * clamp(a)))
    draw_block(cv, 1.0, front=False)
    # main journals
    for c in range(1, 6):
        x = XC[c]
        rev(cv, PJ, "x", (0.0, 0.0), [x - 55, x - 30], [20, 20], STEEL_C, alpha=1.0, edge=hx("#5b6b84"), edge_w=1.0)
    rev(cv, PJ, "x", (0.0, 0.0), [XC[5] + 30, 320], [20, 20], STEEL_C, alpha=1.0, edge=hx("#5b6b84"), edge_w=1.0)
    rev(cv, PJ, "x", (0.0, 0.0), [320, 340], [64, 64], hx("#6f7d93"), alpha=1.0, edge=hx("#9fb6d8"), edge_w=1.2)
    for c in range(1, 6):                       # far (cyl 1) to near (cyl 5)
        x = XC[c]
        th = cyl_theta(t, c)
        b = math.radians(th)
        py, pz = -R_CR * math.cos(b), R_CR * math.sin(b)
        age = fire_age(t, c)
        fk = math.exp(-age / 0.22) if age < 1.5 else 0.0
        # webs (both sides of the pin)
        for sx in (-22, 22):
            p0 = PJ(x + sx, 0.0, 0.0)
            p1 = PJ(x + sx, py, pz)
            cv.drawLine(p0[0], p0[1], p1[0], p1[1], paint(hx("#7d8ba1"), stroke=34 * PJ.s, cap=skia.Paint.kRound_Cap))
            cv.drawLine(p0[0], p0[1], p1[0], p1[1], paint(hx("#b7c4d6"), a=0.6, stroke=2))
            # counterweight lobe opposite the pin
            q = PJ(x + sx, -0.9 * py, -0.9 * pz)
            cv.drawCircle(q[0], q[1], 24 * PJ.s, paint(hx("#6c7a90")))
        rev(cv, PJ, "x", (py, pz), [x - 18, x + 18], [15, 15], PIN_C, alpha=1.0, edge=YEL if glow_num == c else hx("#5b6b84"),
            edge_w=1.4)
        # bore (glass)
        top = hcircle(PJ, x, DECK, 0.0, BORE + 4)
        bot = hcircle(PJ, x, -95.0, 0.0, BORE + 4)
        cv.drawPath(poly_path(top), paint(hx("#5d7499"), a=0.5, stroke=1.6))
        cv.drawPath(poly_path(bot), paint(hx("#5d7499"), a=0.3, stroke=1.2))
        for s in (-1, 1):
            p0 = PJ(x + s * (BORE + 4) * 0.98, DECK, 0.0)
            p1 = PJ(x + s * (BORE + 4) * 0.98, -95.0, 0.0)
        # rod
        yp = piston_y(th)
        pp = PJ(x, yp, 0.0)
        pc = PJ(x, py, pz)
        cv.drawLine(pc[0], pc[1], pp[0], pp[1], paint(hx("#8592a8"), stroke=15 * PJ.s, cap=skia.Paint.kRound_Cap))
        cv.drawLine(pc[0], pc[1], pp[0], pp[1], paint(hx("#c3cede"), a=0.55, stroke=2.5))
        # combustion glow above the piston
        if fk > 0.02:
            g = PJ(x, yp - 44, 0.0)
            cv.drawCircle(g[0], g[1], (30 + 26 * fk) * PJ.s, paint(mix(AMBER, RED, 0.3), a=0.85 * fk, blur=16))
            cv.drawCircle(g[0], g[1], 16 * PJ.s, paint(hx("#fff1c9"), a=fk, blur=5))
        # piston
        vcyl(cv, PJ, x, 0.0, BORE, yp - 30, yp + 18, mix(hx("#b9c3d2"), AMBER, 0.6 * fk))
        # bore walls (front)
        for s in (-1, 1):
            p0 = PJ(x + s * (BORE + 4), DECK, 0.0)
            p1 = PJ(x + s * (BORE + 4), -95.0, 0.0)
            cv.drawLine(p0[0], p0[1], p1[0], p1[1], paint(hx("#5d7499"), a=0.45, stroke=1.6))
        # spark plug
        sp = PJ(x, HEAD - 8, 0.0)
        cv.drawCircle(sp[0], sp[1], 6, paint(mix(hx("#6b7890"), YEL, fk)))
        if fk > 0.1:
            cv.drawCircle(sp[0], sp[1], 16, paint(YEL, a=0.6 * fk, blur=6))
    draw_block(cv, 1.0, front=True)
    # numbered tags
    for c in range(1, 6):
        x, y = tag_pos(c)
        age = fire_age(t, c)
        fk = math.exp(-age / 0.25) if age < 1.5 else 0.0
        hl = 1.0 if glow_num == c else 0.0
        col_b = mix(mix(hx("#3a4a66"), AMBER, fk), RED, hl)
        cv.drawCircle(x, y, 27 + 5 * fk, paint(hx("#0b111c"), a=0.95))
        cv.drawCircle(x, y, 27 + 5 * fk, paint(col_b, stroke=3))
        if fk > 0.05:
            cv.drawCircle(x, y, 34 + 18 * (1 - fk), paint(AMBER, a=0.6 * fk, stroke=3))
        draw_text(cv, str(c), x, y + 12, font("inter_blk", 34), mix(INK, YEL, fk), align="center")
    cv.restore()


# ================================================================== end view + bang dial (crank beat)
def draw_star(cv, t, a):
    if a <= 0:
        return
    cx, cy, R = 300, 1130, 96
    cv.drawCircle(cx, cy, R + 14, paint(hx("#0a1220"), a=0.9 * a))
    cv.drawCircle(cx, cy, R + 14, paint(hx("#3a4a66"), a=a, stroke=2.5))
    draw_text(cv, "CRANK, END VIEW", cx, cy - R - 32, font("inter_xb", 22), MUTED, a=a, align="center", tracking=2)
    d = crank_deg(t)
    for c in range(1, 6):
        b = math.radians(d + PIN[c])
        x, y = cx + 66 * math.sin(b), cy - 66 * math.cos(b)
        cv.drawLine(cx, cy, x, y, paint(CYAN, a=a * 0.8, stroke=8, cap=skia.Paint.kRound_Cap))
    for c in range(1, 6):
        b = math.radians(d + PIN[c])
        x, y = cx + 66 * math.sin(b), cy - 66 * math.cos(b)
        fk = math.exp(-fire_age(t, c) / 0.25)
        cv.drawCircle(x, y, 17, paint(mix(PIN_C, AMBER, fk), a=a))
        draw_text(cv, str(c), x, y + 7, font("inter_blk", 20), hx("#0b111c"), a=a, align="center")
    cv.drawCircle(cx, cy, 8, paint(INK, a=a))
    kl = win(t, T_CRANKSHAFT, T_CMP, 0.3, 0.3)
    draw_text(cv, "PINS 72° APART", cx, cy + R + 48, font("inter_xb", 24), CYAN, a=a * kl, align="center", tracking=1.5)


def draw_bang_dial(cv, t, a):
    if a <= 0:
        return
    cx, cy, R = 760, 1130, 96
    cv.drawCircle(cx, cy, R + 14, paint(hx("#0a1220"), a=0.9 * a))
    cv.drawCircle(cx, cy, R, paint(hx("#3a4a66"), a=a, stroke=3))
    draw_text(cv, "ONE FULL CYCLE = 2 TURNS", cx, cy - R - 32, font("inter_xb", 22), MUTED, a=a, align="center", tracking=1.5)
    k144 = win(t, T_144 - 0.1, T_CMP + 0.3, 0.25, 0.3)
    for c in ORDER:
        m = FIRE_MARK[c]
        b = math.radians(m / 2)
        x, y = cx + R * math.sin(b), cy - R * math.cos(b)
        fk = math.exp(-fire_age(t, c) / 0.2)
        cv.drawCircle(x, y, 11 + 8 * fk, paint(mix(hx("#7a5a20"), YEL, fk), a=a))
        if fk > 0.04:
            cv.drawCircle(x, y, 24 + 26 * (1 - fk), paint(AMBER, a=a * fk, stroke=4))
        draw_text(cv, str(c), cx + (R + 34) * math.sin(b), cy - (R + 34) * math.cos(b) + 8, font("inter_xb", 20), MUTED,
                  a=a, align="center")
    if k144 > 0:
        rr = skia.Rect.MakeLTRB(cx - R + 16, cy - R + 16, cx + R - 16, cy + R - 16)
        cv.drawArc(rr, -90 + 3, 72 - 6, False, paint(RED, a=a * k144, stroke=8))
        draw_text(cv, "144°", cx + 40, cy - 30, font("inter_blk", 26), RED, a=a * k144, align="center")
    b = math.radians((crank_deg(t) % 720) / 2)
    cv.drawLine(cx, cy, cx + (R - 22) * math.sin(b), cy - (R - 22) * math.cos(b), paint(INK, a=a, stroke=6,
                                                                                        cap=skia.Paint.kRound_Cap))
    cv.drawCircle(cx, cy, 9, paint(INK, a=a))


# ================================================================== bang strips (compare)
STRIP_X0, STRIP_X1 = 290, 900
ROWS = [("FOUR", 180.0, 1040, T_FOUR, "2 PER TURN", CYAN),
        ("FIVE", 144.0, 1170, T_FIVE, "2.5 PER TURN", RED),
        ("SIX", 120.0, 1300, T_SIX, "3 PER TURN", CYAN)]


def draw_strips(cv, t, a):
    if a <= 0:
        return
    xs = lambda d: STRIP_X0 + (STRIP_X1 - STRIP_X0) * d / 720.0
    # turn divider
    xm = xs(360)
    cv.drawLine(xm, 985, xm, 1345, paint(MUTED, a=0.5 * a, stroke=2))
    draw_text(cv, "TURN 1", xs(180), 985, font("inter_xb", 22), MUTED, a=a, align="center", tracking=2)
    draw_text(cv, "TURN 2", xs(540), 985, font("inter_xb", 22), MUTED, a=a, align="center", tracking=2)
    for name, step, y, tw, rate, c in ROWS:
        k = a * win(t, tw - 0.15, 99, 0.3, 0.3)
        if k <= 0:
            continue
        hot = (name == "FIVE")
        draw_text(cv, name, 80, y + 4, font("inter_blk", 36 if hot else 30), RED if hot else INK, a=k)
        draw_text(cv, rate, 80, y + 36, font("inter_xb", 22), RED if hot else MUTED, a=k, tracking=1)
        cv.drawLine(STRIP_X0, y, STRIP_X1, y, paint(hx("#263043"), a=k, stroke=10, cap=skia.Paint.kRound_Cap))
        prog = 720.0 * ease(lin(t, tw, tw + 1.3))
        cv.drawLine(STRIP_X0, y, xs(prog), y, paint(c, a=k * 0.55, stroke=10, cap=skia.Paint.kRound_Cap))
        d = 0.0
        while d < 720.0 - 1e-6:
            if d <= prog + 1e-6:
                age = (t - (tw + 1.3 * (d / 720.0))) if prog < 720 else 1.0
                pop = math.exp(-max(age, 0) / 0.2)
                x = xs(d)
                cv.drawCircle(x, y, 14 + 8 * pop, paint(mix(c, YEL, pop), a=k))
                cv.drawCircle(x, y, 22 + 10 * pop, paint(c, a=k * 0.35, blur=6))
            d += step
        if hot:
            kb = a * win(t, T_HALF - 0.1, 99, 0.2, 0.3)
            if kb > 0:   # 3 bangs in turn 1, 2 in turn 2
                draw_text(cv, "3", xs(180), y - 30, font("inter_blk", 28), YEL, a=kb, align="center")
                draw_text(cv, "2", xs(540), y - 30, font("inter_blk", 28), YEL, a=kb, align="center")


# ================================================================== firing order: chips + hop arcs
def draw_order_chips(cv, t, a):
    if a <= 0:
        return
    xs0 = 540 - 2 * 110
    for i, c in enumerate(ORDER):
        x = xs0 + 110 * i
        k = win(t, ORDER_WORDS[i] - 0.12, 99, 0.15, 0.3)
        on = math.exp(-max(0.0, t - ORDER_WORDS[i]) / 0.35) if t >= ORDER_WORDS[i] else 0.0
        rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - 40, 1010 - 44, 80, 88), 18, 18)
        cv.drawRRect(rr, paint(hx("#0b111c"), a=0.92 * a))
        cv.drawRRect(rr, paint(mix(hx("#3a4a66"), RED, max(on, 0.35 * k)), a=a, stroke=3))
        draw_text(cv, str(c), x, 1010 + 20, font("inter_blk", 56), mix(MUTED, INK, k), a=a, align="center",
                  glow=10 * on if on > 0.05 else None, glow_c=RED)
        if i < 4:
            draw_text(cv, "›", x + 55, 1010 + 18, font("inter_blk", 44), MUTED, a=a * k, align="center")
    draw_text(cv, "FIRING ORDER", 540, 930, font("inter_xb", 24), MUTED, a=a, align="center", tracking=3)


def hop_arcs(cv, t, a):
    if a <= 0:
        return
    k_next = win(t, T_NEXT - 0.1, T_EXHAUST + 0.2, 0.2, 0.3)
    k_far = win(t, T_JUMPS - 0.1, T_EXHAUST + 0.2, 0.2, 0.3)
    seq = ORDER + [ORDER[0]]
    for i in range(5):
        c0, c1 = seq[i], seq[i + 1]
        t0 = ORDER_WORDS[i] if i < 4 else ORDER_WORDS[4] + 0.4
        prog = ease(lin(t, t0, t0 + 0.4))
        if prog <= 0:
            continue
        p0, p1 = np.array(tag_pos(c0)), np.array(tag_pos(c1))
        p0[1] -= 32
        p1[1] -= 32
        dist = abs(c1 - c0)
        near = dist == 1
        h = 40 + 34 * dist
        mid = (p0 + p1) / 2 + np.array([0, -h])
        pts = [p0 + (mid - p0) * 0 for _ in range(0)]
        ss = np.linspace(0, 1, 40)
        P = np.array([(1 - s) ** 2 * p0 + 2 * (1 - s) * s * mid + s ** 2 * p1 for s in ss])
        m = max(2, int(len(P) * prog))
        c = GREEN if near else RED
        emph = (k_next if near else k_far)
        cv.drawPath(poly_path(P[:m], close=False), paint(c, a=a * (0.55 + 0.45 * emph), stroke=4 + 4 * emph,
                                                         cap=skia.Paint.kRound_Cap))
        if prog >= 1:
            from ev.parts import arrow_head
            arrow_head(cv, P[-6:], c, size=16, a=a * (0.55 + 0.45 * emph))
    # NEXT DOOR / ACROSS pills
    if k_next > 0:
        pill(cv, 120, 1135, "NEXT DOOR", font("inter_xb", 28), INK, border=GREEN, a=a * k_next, dot=GREEN, tracking=2)
    if k_far > 0:
        pill(cv, 960 - 20, 1135, "ACROSS", font("inter_xb", 28), INK, border=RED, a=a * k_far, dot=RED, tracking=2,
             align="right")


# ================================================================== exhaust manifold + pulses
YCOL = 985.0
OUTLET_X = 110.0
PULSE_V = 1100.0  # px/s along the runner (slowed, simplified)


def runner(c):
    px, py = port_pos(c)
    xv = px - 22
    pts = [(px, py), (xv, py + 16), (xv, YCOL - 34), (xv - 34, YCOL), (OUTLET_X + 30, YCOL), (OUTLET_X, YCOL + 30),
           (OUTLET_X, YCOL + 80)]
    return spline(np.array(pts, float), 120)


RUNNERS = {c: runner(c) for c in range(1, 6)}
RUN_LEN = {c: path_len(RUNNERS[c]) for c in range(1, 6)}
EVO = 150.0   # exhaust valve opens ~150 degrees after firing (illustrative)


def pulse_events():
    out = []
    for tf, c in FIRES:
        t_open = t_at_deg(crank_deg(tf) + EVO)
        out.append((t_open, c, t_open + RUN_LEN[c] / PULSE_V))
    return out


PULSES = pulse_events()


def draw_manifold(cv, t, a):
    if a <= 0:
        return
    for c in range(1, 6):
        pipe(cv, RUNNERS[c], 16, hx("#a0623a"), a=a * 0.9)
    pipe(cv, RUNNERS[5][-60:], 24, hx("#a0623a"), a=a)
    for t_open, c, t_arr in PULSES:
        if t_open <= t <= t_arr + 0.35:
            d = (t - t_open) * PULSE_V
            if d <= RUN_LEN[c]:
                x, y = point_at(RUNNERS[c], d)[0]
                cv.drawCircle(x, y, 15, paint(AMBER, a=a * 0.6, blur=8))
                cv.drawCircle(x, y, 9, paint(hx("#fff1c9"), a=a))
                draw_text(cv, str(c), x, y - 18, font("inter_blk", 20), AMBER, a=a * 0.9, align="center")
            else:
                k = 1 - (t - t_arr) / 0.35
                ex, ey = RUNNERS[c][-1]
                cv.drawCircle(ex, ey, 18 + 30 * (1 - k), paint(AMBER, a=a * k, stroke=4))
    kn = a * win(t, T_NEAR - 0.1, T_LOPSIDED, 0.2, 0.3)
    if kn > 0:
        pill(cv, 150, 1080, "TO THE EXHAUST", font("inter_xb", 24), INK, border=AMBER, a=kn, tracking=2)


def draw_arrivals(cv, t, a):
    """Scrolling strip of pulse arrivals at the collector (last ~4 s)."""
    if a <= 0:
        return
    x0, x1, y = 300, 900, 1210
    span = 4.0
    draw_text(cv, "PULSES REACHING THE EXHAUST", 600, y - 42, font("inter_xb", 22), MUTED, a=a, align="center", tracking=2)
    cv.drawLine(x0, y, x1, y, paint(hx("#263043"), a=a, stroke=8, cap=skia.Paint.kRound_Cap))
    arr = sorted([(t_arr, c) for _, c, t_arr in PULSES if t - span <= t_arr <= t])
    prev = None
    for t_arr, c in arr:
        x = x1 - (t - t_arr) / span * (x1 - x0)
        fk = math.exp(-(t - t_arr) / 0.25)
        cv.drawLine(x, y - 26, x, y + 26, paint(mix(AMBER, YEL, fk), a=a, stroke=6, cap=skia.Paint.kRound_Cap))
        draw_text(cv, str(c), x, y + 54, font("inter_xb", 20), MUTED, a=a, align="center")
        if prev is not None:
            gap = t_arr - prev
            draw_text(cv, "", (x + x1) / 2, y, font("inter_xb", 18), MUTED, a=0)
        prev = t_arr


# ================================================================== power-stroke overlap
def draw_overlap(cv, t, a):
    if a <= 0:
        return
    x0, x1 = 250, 900
    xs = lambda d: x0 + (x1 - x0) * d / 720.0
    prog = 720.0 * ease(lin(t, T_OVL + 0.1, T_ENDS + 0.4))
    draw_text(cv, "POWER STROKES OVER TWO TURNS", 575, 960, font("inter_xb", 22), MUTED, a=a, align="center", tracking=2)
    draw_text(cv, "FIVE", 80, 1080, font("inter_blk", 36), RED, a=a)
    for i, c in enumerate(ORDER):
        s0 = FIRE_MARK[c]
        y = 1000 + 34 * i
        seg = [(s0, min(s0 + 180, 720)), (0, s0 + 180 - 720)] if s0 + 180 > 720 else [(s0, s0 + 180)]
        for u0, u1 in seg:
            if u1 <= u0:
                continue
            e = min(u1, prog)
            if e > u0 and (u0 >= 0 and prog > u0):
                cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(xs(u0), y - 12, xs(e), y + 12), 8, 8),
                             paint(mix(RED, AMBER, 0.3), a=a * 0.85))
        draw_text(cv, str(c), x0 - 22, y + 8, font("inter_xb", 20), MUTED, a=a, align="center")
    ko = a * win(t, T_ENDS - 0.2, 99, 0.25, 0.3)
    if ko > 0:
        for c in ORDER:
            o0 = FIRE_MARK[c] + 144
            if o0 >= 720:
                o0 -= 720
            cv.drawRect(skia.Rect.MakeLTRB(xs(o0), 985, xs(o0 + 36), 1150), paint(GREEN, a=ko * 0.28))
        pill(cv, 575, 1188, "FIVE: ~36° OVERLAP = SMOOTHER", font("inter_xb", 26), INK, border=GREEN, a=ko, align="center",
             dot=GREEN, tracking=1.5)
    # four for comparison
    kf = a * win(t, T_SMOOTHER - 0.2, 99, 0.25, 0.3)
    if kf > 0:
        draw_text(cv, "FOUR", 80, 1280, font("inter_blk", 30), INK, a=kf)
        for i in range(4):
            u0 = 180.0 * i
            cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(xs(u0) + 2, 1258, xs(u0 + 180) - 2, 1282), 8, 8),
                         paint(CYAN if i % 2 == 0 else hx("#2a8fb0"), a=kf * 0.85))
        pill(cv, 575, 1330, "FOUR: STROKES ONLY TOUCH", font("inter_xb", 24), INK, border=CYAN, a=kf, align="center",
             tracking=1.5)


# ================================================================== history: bay fit test
def _block_top(cv, cx, cy, n, c, a, pitch=100):
    w = n * pitch + 30
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(cx - w / 2, cy - 55, w, 110), 18, 18)
    cv.drawRRect(rr, paint(hx("#121b2b"), a=a))
    cv.drawRRect(rr, paint(c, a=a, stroke=3.5))
    for i in range(n):
        x = cx - (n - 1) * pitch / 2 + i * pitch
        cv.drawCircle(x, cy, 36, paint(shade(STEEL, 0.9), a=a))
        cv.drawCircle(x, cy, 36, paint(c, a=a * 0.8, stroke=2.5))
    return w


def draw_bay(cv, t, a):
    if a <= 0:
        return
    cx, cy = 540, 760
    bw, bh = 600, 330
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(cx - bw / 2, cy - bh / 2, bw, bh), 30, 30)
    cv.drawRRect(rr, paint(hx("#0a1220"), a=0.85 * a))
    cv.drawRRect(rr, paint(MUTED, a=a, stroke=3))
    # dashed inner guide
    draw_text(cv, "ENGINE BAY, TOP VIEW", cx, cy - bh / 2 - 26, font("inter_xb", 24), MUTED, a=a, align="center",
              tracking=2)
    k6 = win(t, T_SIXH - 0.15, T_FOURH - 0.1, 0.25, 0.25)
    k4 = win(t, T_FOURH - 0.1, T_ENOUGH + 0.5, 0.25, 0.25)
    k5 = clamp(1 - k6 - k4) * win(t, T_HIST - 0.1, 99, 0.3, 0.3)
    if k6 > 0.01:
        w = _block_top(cv, cx + 40, cy, 6, RED, a * k6)
        cross_icon(cv, cx + bw / 2 + 10, cy - 115, 30, RED, a=a * k6)
        pill(cv, cx, cy + bh / 2 + 60, "INLINE SIX: DIDN'T FIT", font("inter_xb", 30), INK, border=RED, a=a * k6,
             align="center", dot=RED, tracking=1.5)
    if k4 > 0.01:
        _block_top(cv, cx, cy, 4, AMBER, a * k4)
        pill(cv, cx, cy + bh / 2 + 60, "INLINE FOUR: NOT ENOUGH", font("inter_xb", 30), INK, border=AMBER,
             a=a * k4, align="center", dot=AMBER, tracking=1.5)
    if k5 > 0.01:
        _block_top(cv, cx, cy, 5, GREEN, a * k5)
        kc = win(t, T_ENOUGH + 0.2, 99, 0.25, 0.3)
        if kc > 0:
            check_icon(cv, cx + 250, cy - 115, 34, GREEN, a=a * k5 * kc, prog=eout(lin(t, T_ENOUGH + 0.2, T_ENOUGH + 0.6)))
            pill(cv, cx, cy + bh / 2 + 60, "INLINE FIVE: JUST RIGHT", font("inter_xb", 30), INK, border=GREEN,
                 a=a * k5 * kc, align="center", dot=GREEN, tracking=1.5)


# ================================================================== world: rally scene
COUPE = np.array([[-1.0, 0.12], [-1.0, -0.36], [-0.93, -0.5], [-0.58, -0.54], [-0.4, -0.95], [0.16, -0.97],
                  [0.36, -0.56], [0.96, -0.5], [1.02, -0.26], [1.02, 0.12], [0.92, 0.24], [-0.94, 0.24]])
COUPE_W = np.array([[-0.52, -0.56], [-0.37, -0.89], [0.13, -0.9], [0.29, -0.56]])


def draw_car(cv, x, y, s, a=1.0, ang=0.0, body_c=hx("#3c4a66"), rim_c=hx("#9fc6ff"), wheel_rot=0.0):
    W_, H_ = 690 * s, 175 * s
    cv.save()
    cv.translate(x, y)
    cv.rotate(ang)
    cv.translate(-x, -y)
    body = np.stack([x + COUPE[:, 0] * W_ / 2, y - 62 * s + COUPE[:, 1] * H_], 1)
    pth = poly_path(spline(np.vstack([body, body[:1]]), 110))
    cv.drawPath(pth, paint(rim_c, a=a * 0.35, stroke=14 * s, blur=14 * s))
    p = skia.Paint(AntiAlias=True)
    p.setShader(lin_grad((x, y - H_ - 62 * s), (x, y + 30), [body_c, hx("#1a2436"), hx("#0d1320")]))
    p.setAlphaf(a)
    cv.drawPath(pth, p)
    cv.drawPath(pth, paint(rim_c, a=a * 0.85, stroke=2.5 * s))
    w = np.stack([x + COUPE_W[:, 0] * W_ / 2, y - 62 * s + COUPE_W[:, 1] * H_], 1)
    cv.drawPath(poly_path(spline(np.vstack([w, w[:1]]), 60)), paint(hx("#0a1220"), a=a))
    # boxy flares + rally lamp pod
    for fx in (-0.6, 0.62):
        r = skia.Rect.MakeLTRB(x + fx * W_ / 2 - 78 * s, y - 120 * s, x + fx * W_ / 2 + 78 * s, y - 40 * s)
        cv.drawRect(r, paint(rim_c, a=a * 0.25, stroke=2 * s))
    for wx in (-0.60, 0.62):
        cx, cy, r = x + wx * W_ / 2, y - 26 * s, 60 * s
        cv.drawCircle(cx, cy, r, paint(hx("#0a0f18"), a=a))
        cv.drawCircle(cx, cy, r, paint(hx("#3a4456"), a=a, stroke=5 * s))
        cv.drawCircle(cx, cy, r * 0.56, paint(hx("#5a6577"), a=a))
        for k in range(5):
            b = wheel_rot + k * 2 * math.pi / 5
            cv.drawLine(cx, cy, cx + r * 0.5 * math.cos(b), cy + r * 0.5 * math.sin(b), paint(hx("#8792a6"), a=a, stroke=4 * s))
    for lx in (0.88, 0.97):
        hp = (x + lx * W_ / 2, y - 62 * s - 0.12 * H_)
        cv.drawCircle(hp[0], hp[1], 14 * s, paint(hx("#ffe9a8"), a=a))
    cv.restore()
    head = (x + 1.0 * W_ / 2, y - 62 * s - 0.12 * H_)
    tail = (x - 1.0 * W_ / 2, y - 40 * s)
    return head, tail


def trees(cv, horizon, seed=7, a=1.0):
    rng = np.random.default_rng(seed)
    for layer, (dark, hmin, hmax, n) in enumerate([(hx("#0e1628"), 90, 180, 26), (hx("#0a1120"), 160, 300, 16)]):
        for i in range(n):
            x = rng.uniform(-40, 1120)
            h = rng.uniform(hmin, hmax)
            w = h * 0.36
            yb = horizon + 10 + layer * 30
            cv.drawPath(poly_path([(x - w / 2, yb), (x, yb - h), (x + w / 2, yb)]), paint(dark, a=a))


RING_T = [tf + 0.0 for tf, c in FIRES]


def draw_hook(cv, t):
    if t > T_CRANK + 0.5:
        return
    a = clamp(1 - lin(t, T_WHAT + 0.15, T_WHAT + 0.65))
    if a <= 0:
        return
    zoom = 1 + 1.4 * ease(lin(t, T_WHAT - 0.2, T_WHAT + 0.65))
    cv.saveLayerAlpha(None, int(255 * a))
    look.night_sky(cv, horizon=800, t=t, glow=hx("#ff8a4a"), glow_a=0.5)
    trees(cv, 800)
    # gravel stage (curving band)
    road = [(0, 1180), (300, 1080), (700, 1040), (1080, 980), (1080, 1400), (700, 1440), (300, 1480), (0, 1560)]
    cv.drawPath(poly_path(road), paint(hx("#2a2620")))
    cv.drawRect(skia.Rect.MakeLTRB(0, 800, 1080, 1920), paint(hx("#0b0f17"), a=0.0))
    cv.save()
    # car slides across, nose pointed into the corner
    u = t / max(T_WHAT, 1)
    cx = 430 + 200 * ease(clamp(u))
    cy = 1240 - 60 * ease(clamp(u))
    ang = -8 + 4 * math.sin(t * 1.3)
    cv.translate(cx + 120, cy - 60)
    cv.scale(zoom, zoom)
    cv.translate(-(cx + 120), -(cy - 60))
    # dust thrown from the rear wheel
    for k in range(18):
        t0 = k * 0.42
        age = (t - t0) % (18 * 0.42)
        look.puff(cv, cx - 330, cy - 20, age, life=2.2, size=95, c=hx("#a89778"), a=0.55, drift=(-300, -110))
    head, tail = draw_car(cv, cx, cy, 0.9, ang=ang, wheel_rot=t * 9)
    look.beam(cv, head, (head[0] + 500, head[1] + 40), 10, 160, a=0.22)
    # exhaust rings from the firing model (real firing times, slowed)
    for tr in RING_T:
        age = t - tr
        if 0 < age < 1.1:
            r = 20 + 260 * age
            cv.drawArc(skia.Rect.MakeLTRB(tail[0] - r, tail[1] - r * 0.8, tail[0] + r, tail[1] + r * 0.8), 120, 120, False,
                       paint(AMBER, a=0.75 * (1 - age / 1.1), stroke=6))
    cv.restore()
    # five bang lamps
    kl = win(t, T_FIVE0 - 0.1, T_WHAT + 0.3, 0.2, 0.3)
    if kl > 0:
        pill(cv, 540, 560, "5 CYLINDERS", font("inter_xb", 34), INK, border=RED, a=kl, align="center", dot=RED, tracking=3)
    kb = win(t, T_BANGS0 - 0.1, T_WHAT + 0.3, 0.2, 0.3)
    if kb > 0:
        for i, c in enumerate(ORDER):
            x = 540 - 2 * 100 + 100 * i
            fk = math.exp(-fire_age(t, c) / 0.2)
            cv.drawCircle(x, 680, 26 + 10 * fk, paint(mix(hx("#3a2a10"), YEL, fk), a=kb))
            if fk > 0.05:
                cv.drawCircle(x, 680, 40 + 30 * (1 - fk), paint(AMBER, a=kb * fk, stroke=4))
        draw_text(cv, "BANG  BANG  BANG", 540, 760, font("inter_xb", 26), MUTED, a=kb, align="center", tracking=4)
    cv.restore()
    brand.stamp(cv, t, "WARBLE?", T_WARBLE0 - 0.05, dur=1.6, center=(540, 1330), color=YEL, bg=hx("#2a2405"))


def draw_rally(cv, t, a):
    if a <= 0:
        return
    u = lin(t, T_RALLY - 0.4, T_FUT + 0.5)
    cx = -300 + 1500 * u
    cy = 1010
    cv.saveLayerAlpha(None, int(255 * a))
    trees(cv, cy - 120, seed=11)
    cv.drawRect(skia.Rect.MakeLTRB(0, cy - 110, 1080, cy + 60), paint(hx("#2a2620")))
    cv.restore()
    for k in range(14):
        t0 = T_RALLY - 0.4 + k * 0.22
        age = t - t0
        look.puff(cv, -300 + 1500 * lin(t0, T_RALLY - 0.4, T_FUT + 0.5) - 210, cy - 10, age, life=1.6, size=60,
                  c=hx("#a89778"), a=0.4 * a, drift=(-120, -70))
    cv.drawLine(0, cy + 22, 1080, cy + 22, paint(hx("#3a3328"), a=a, stroke=6))
    draw_car(cv, cx, cy, 0.62, a=a, ang=-5, wheel_rot=t * 12)
    kp = a * win(t, T_RALLY + 0.1, T_FUT + 0.4, 0.3, 0.3)
    if kp > 0:
        pill(cv, 540, 1150, "TURBO FIVE · WORLD RALLY TITLE 1982", font("inter_xb", 28), INK, border=AMBER, a=kp,
             align="center", dot=AMBER, tracking=1.5)


# ================================================================== overlays
def draw_top(cv, t):
    k = win(t, T_CRANK - 0.1, T_OUTRO - 0.05, 0.3, 0.3)
    if k <= 0:
        return
    in_key = win(t, T_ORDER - 0.2, T_OVL, 0.2, 0.2)
    if t < T_HIST:
        brand.status_pill(cv, k, "FIRING ORDER 1-2-4-5-3" if in_key > 0.5 else "INLINE FIVE", RED if in_key > 0.5 else CYAN)
    kr = k * win(t, T_144 - 0.1, T_RE, 0.3, 0.3)
    if kr > 0:
        brand.readout(cv, kr, "144°", "BETWEEN BANGS")
    kr2 = k * win(t, T_PICKED - 0.1, T_RALLY, 0.3, 0.3)
    if kr2 > 0:
        brand.readout(cv, kr2, "1976", "AUDI'S FIRST FIVE")
    kr3 = k * win(t, T_FIFTY - 0.1, T_OUTRO + 0.4, 0.3, 0.3)
    if kr3 > 0:
        yr = int(round(1976 + 50 * ease(lin(t, T_FIFTY - 0.1, T_FIFTY + 0.9))))
        brand.readout(cv, kr3, str(yr), "50 YEARS")
    kn = k * win(t, T_CRANK + 0.3, T_HIST, 0.3, 0.3)
    brand.note(cv, "ANIMATION SLOWED · SIMPLIFIED · SOUNDS SYNTHESIZED", kn)


def draw_labels(cv, t):
    p3 = PJ(XC[1] - 40, 0, 0)
    brand.label(cv, t, "CRANKSHAFT", tuple(p3), (80, 1000 - 60), INK, T_CRANKSHAFT - 0.15, T_FIRES + 0.3)
    yp = piston_y(cyl_theta(t, 2))
    brand.label(cv, t, "5 PISTONS", tuple(PJ(XC[2], yp - 30, -BORE)), (80, 480), CYAN, T_PISTONS - 0.1, T_CRANKSHAFT + 0.2)


def draw(cv, t):
    kE = 1 - current.ending_k(t)
    cv.saveLayerAlpha(None, int(255 * clamp(kE)))
    draw_hook(cv, t)
    # engine visible from the zoom-in until history, again for future/outro
    ka = win(t, T_WHAT + 0.35, T_PICKED, 0.5, 0.4) + win(t, T_FUT - 0.2, 999, 0.5, 0.3)
    in_key = (ORDER_WORDS[0] - 0.1 <= t <= ORDER_WORDS[-1] + 0.6)
    glow_num = None
    if in_key:
        for i, tw in enumerate(ORDER_WORDS):
            if t >= tw - 0.05:
                glow_num = ORDER[i]
    km = win(t, T_EXHAUST - 0.15, T_OVL + 0.1, 0.3, 0.35)
    draw_engine(cv, t, clamp(ka) * (1 - 0.6 * km), glow_num=glow_num)
    hop_arcs(cv, t, clamp(ka) * win(t, ORDER_WORDS[0] - 0.1, T_LOPSIDED, 0.2, 0.4))
    kc = win(t, T_CRANKSHAFT - 0.2, T_CMP + 0.1, 0.3, 0.35)
    draw_star(cv, t, kc)
    draw_bang_dial(cv, t, kc * win(t, T_FIRES - 0.2, 99, 0.3, 0.3))
    draw_strips(cv, t, win(t, T_FOUR - 0.3, T_WHATIS + 0.3, 0.3, 0.35))
    draw_order_chips(cv, t, win(t, T_ORDER - 0.2, T_EXHAUST, 0.25, 0.35))
    km = win(t, T_EXHAUST - 0.15, T_OVL + 0.1, 0.3, 0.35)
    draw_manifold(cv, t, km)
    draw_arrivals(cv, t, win(t, T_NEAR - 0.3, T_OVL + 0.1, 0.3, 0.35))
    draw_overlap(cv, t, win(t, T_OVL - 0.05, T_HIST + 0.1, 0.3, 0.35))
    draw_bay(cv, t, win(t, T_HIST - 0.05, T_RALLY + 0.1, 0.35, 0.35))
    draw_rally(cv, t, win(t, T_RALLY - 0.05, T_FUT + 0.6, 0.3, 0.4))
    kfu = win(t, T_FIFTY, T_OUTRO + 0.6, 0.3, 0.3)
    if kfu > 0:
        pill(cv, 540, 1150, "REPORTEDLY LEAVING EUROPE", font("inter_xb", 30), INK, border=AMBER, a=kfu, align="center",
             dot=AMBER, tracking=1.5)
    draw_labels(cv, t)
    draw_top(cv, t)
    brand.stamp(cv, t, "2.5 PER TURN", T_HALF - 0.05, dur=1.6, center=(540, 1330 - 0), color=RED)
    brand.stamp(cv, t, "SO WHAT IS?", T_WHATIS - 0.05, dur=1.5, center=(540, 1170), color=YEL, bg=hx("#2a2405"))
    brand.stamp(cv, t, "LOPSIDED", T_LOPSIDED - 0.05, dur=1.0, center=(540, 1330), color=AMBER, bg=hx("#2a1a05"))
    brand.stamp(cv, t, "THAT'S THE WARBLE", T_WARBLE - 0.05, dur=1.8, center=(540, 1330), color=RED)
    cv.restore()


# ================================================================== sound
SR = 48000
SFX_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sfx")
# per-cylinder exhaust path delay (fraction of the 144-degree gap) and level: the manifold's near/far pipes (illustrative)
CYL_DELAY = {1: 0.00, 2: 0.05, 3: 0.10, 4: 0.16, 5: 0.21}
CYL_GAIN = {1: 1.0, 2: 0.92, 3: 0.86, 4: 0.8, 5: 0.76}


def _engine5(dur, rpm_fn, seed=3, bright=0.0):
    """Inline-five exhaust note from the firing model: a pulse every 144 crank degrees in the order 1-2-4-5-3, each
    cylinder's pulse arriving with its own small delay and level (the manifold), so the pattern repeats every two
    turns -> the warble."""
    from scipy import signal
    N = int(dur * SR)
    tt = np.arange(N) / SR
    rpm = np.array([rpm_fn(x) for x in tt[::64]])
    rpm = np.interp(tt, tt[::64], rpm)
    ang = np.cumsum(rpm * 6.0 / SR)
    x = np.zeros(N)
    rng = np.random.default_rng(seed)
    for c, m in FIRE_MARK.items():
        k = np.floor((ang - m) / 720.0)
        idx = np.where(np.diff(k) > 0)[0] + 1
        for j in idx:
            gap = 60.0 / rpm[j] * 144.0 / 360.0
            j2 = j + int(CYL_DELAY[c] * gap * SR)
            if j2 >= N:
                continue
            tau = min(0.02, 0.5 * gap)
            n = min(N - j2, int(6 * tau * SR))
            e = np.exp(-np.arange(n) / (tau * SR))
            x[j2:j2 + n] += CYL_GAIN[c] * rng.uniform(0.9, 1.08) * e * (0.65 + 0.35 * rng.standard_normal(n))
    b, a = signal.butter(2, [35 / (SR / 2), (700 + 2500 * bright) / (SR / 2)], "band")
    y = signal.lfilter(b, a, x)
    y = np.tanh(1.8 * y / (np.abs(y).max() + 1e-9))
    n = int(0.06 * SR)
    y[:n] *= np.linspace(0, 1, n)
    y[-n:] *= np.linspace(1, 0, n)
    return (y / (np.abs(y).max() + 1e-9) * 0.85).astype(np.float32)


def _rally_rpm(x):
    # stage driving: rev up, lift, flat again
    base = 4200 + 2600 * (0.5 + 0.5 * math.sin(2 * math.pi * x / 2.6 - 1.2))
    return base


CUES = {
    "rally_hook": (0.0, T_WHAT + 0.6, _rally_rpm, 0.5),
    "warble_crank": (T_FIRES - 0.2, T_CMP + 0.2, lambda x: 1300.0, 0.0),
    "warble_key": (T_LOPSIDED - 0.6, T_OVL + 0.4, lambda x: 1500.0 + 300 * min(x / 2, 1), 0.1),
    "rally_hist": (T_RALLY - 0.3, T_FUT + 0.4, lambda x: 5200 + 1800 * min(x / 1.2, 1), 0.6),
    "rev_outro": (T_OUTRO - 0.2, T_END + 0.2, lambda x: 1400 + 4800 * min(x / 2.2, 1) ** 1.6, 0.4),
}


def _make_sfx():
    import soundfile as sf
    os.makedirs(SFX_DIR, exist_ok=True)
    for i, (name, (t0, t1, fn, br)) in enumerate(CUES.items()):
        sf.write(os.path.join(SFX_DIR, f"{name}.wav"), _engine5(max(t1 - t0, 0.5), fn, seed=21 + i, bright=br), SR)


BEAT_ANCHOR = T_WARBLE
MUSIC_START = T_WHAT


def sound():
    _make_sfx()
    gains = {"rally_hook": 0.7, "warble_crank": 0.45, "warble_key": 0.6, "rally_hist": 0.55, "rev_outro": 0.5}
    sfx = [(CUES[n][0], n, gains[n]) for n in CUES]
    sfx += [(T_WHAT + 0.05, "whoosh_big", 0.35), (T_PISTONS, "tick", 0.3), (T_144, "impact", 0.28),
            (T_FOUR, "tick", 0.25), (T_SIX, "tick", 0.25), (T_FIVE, "tick", 0.3), (T_HALF, "impact", 0.3),
            (T_WHATIS, "whoosh_up", 0.3)]
    sfx += [(tw, "tick", 0.32) for tw in ORDER_WORDS]
    sfx += [(T_EXHAUST, "whoosh_down", 0.25), (T_WARBLE, "impact_long", 0.38), (T_SMOOTHER, "clunk", 0.25),
            (T_SIXH, "clunk", 0.28), (T_FOURH, "clunk", 0.22), (T_ENOUGH + 0.2, "tick", 0.3),
            (T_FIFTY, "whoosh_down", 0.25)]
    return {"build": (T_RE, T_KEY), "drop": (T_KEY, T_OUTRO - 0.05), "sfx": sfx, "music_gain": 0.6}
