"""How a bike derailleur actually works: visuals + sound plan. Cues tied to narration words via F(line, word).

Scenes
  HOOK   (hook)          SUNRISE HILL CLIMB, side profile of a generic bike (no badges) with a silhouette rider (no
                         face). Thumb-shifter inset CLICKs on "Click"; "CHAIN CLIMBS A GEAR" pill; on "never" the rear
                         derailleur is picked out with a NEVER TOUCHES THE GEAR pill; WHAT LIFTS IT? stamp.
  SIDE   (what, problem) Dive into the rear hub: side view of the cassette (8 cogs 11-28 T, pitch radius from 1/2-in
                         chain pitch), the chain running through the S of the two pulleys. The chain loop is SOLVED
                         (tangents + wraps) and the cage angle found so the loop length stays constant. "A bigger cog
                         needs more chain": dashed loop on the 28 T cog.
  REAR   (parts..rehook) Rear view blueprint: cassette stack (spacing exaggerated), the parallelogram (two equal links,
                         real angle -> lateral position), cable on the shortening diagonal (amber), spring on the other.
                         One click: the pulley steps one cog inward; the chain is left LEANING onto the old cog.
  KEY    (key)           Side close-up of 17 T and 19 T: the ramp on the 19 T turns with the cog; links between the
                         chain's entry and the ramp ride on the bigger cog, so the wrap climbs only while the cog turns.
                         Rear-view inset shows the lean straightening. KEEP PEDALING.
  SIDE2  (slack)         Back to the side view: spring pulls the derailleur out, the chain drops 19 -> 13 T and the
                         sprung cage swings back (solved), CAGE SWINGS BACK arrow; rear-view inset shows the move.
  OUTRO  (outro)         Two cards: CABLE picks the cog / COG grabs the chain -> end card.
Audio: chain whir, shift clacks, freewheel ticks synthesized here (ElevenLabs paused).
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
T_CLICK = F("hook", "Click")
T_CLIMBS = F("hook", "climbs")
T_STROKE = F("hook", "stroke.")
T_NEVER = F("hook", "never")
T_TOUCH = F("hook", "touches")
T_LIFTS = F("hook", "lifts")
T_WHAT = L("what")["start"]
T_DER = F("what", "derailleur")
T_PROB = L("problem")["start"]
T_HOP = F("problem", "hop")
T_DIFF = F("problem", "different")
T_MOVING = F("problem", "moving,")
T_BIGP = F("problem", "bigger")
T_MORE = F("problem", "more")
T_PARTS = L("parts")["start"]
T_COGS = F("parts", "cogs")
T_HANGS = F("parts", "hangs")
T_DERP = F("parts", "derailleur.")
T_PARA = F("parts", "parallelogram")
T_CABLE = F("parts", "cable")
T_PULLS1 = F("parts", "pulls")
T_SIDE = F("parts", "sideways")
T_SPRING = F("parts", "spring")
T_BACKP = F("parts", "back,")
T_CAGE = F("parts", "cage")
T_PULLEYS = F("parts", "pulleys.")
T_HOW = L("how")["start"]
T_EACH = F("how", "Each")
T_CLICK2 = F("how", "click")
T_SET = F("how", "set")
T_TOP = F("how", "top")
T_SLIDES = F("how", "slides")
T_OVER = F("how", "over,")
T_BIGH = F("how", "bigger")
T_RE = L("rehook")["start"]
T_PUSHES = F("rehook", "pushes")
T_SIDEW = F("rehook", "sideways.")
T_CLIMB = F("rehook", "climb?")
T_KEY = L("key")["start"]
T_LIFTING = F("key", "lifting.")
T_RAMPS = F("key", "Ramps")
T_SHAPED = F("key", "shaped")
T_SNAG = F("key", "snag")
T_LEANING = F("key", "leaning")
T_CARRY = F("key", "carry")
T_TURNS = F("key", "turns.")
T_THATS = F("key", "That's")
T_KEEP = F("key", "keep")
T_PEDAL = F("key", "pedaling.")
T_SLACK = L("slack")["start"]
T_OTHER = F("slack", "other")
T_SPRING2 = F("slack", "spring")
T_PULLS2 = F("slack", "pulls")
T_DROPS = F("slack", "drops")
T_SMALLER = F("slack", "smaller")
T_SPRUNG = F("slack", "sprung")
T_SWINGS = F("slack", "swings")
T_SLACKW = F("slack", "slack.")
T_OUTRO = L("outro")["start"]
T_PICKS = F("outro", "picks")
T_GRABS = F("outro", "grabs")

S_HOOK = (0.0, T_DER + 0.7)
S_SIDE = (T_DER - 0.2, T_PARTS + 0.5)
S_REAR = (T_PARTS - 0.1, T_KEY + 0.5)
S_KEYV = (T_KEY - 0.2, T_SLACK + 0.5)
S_SIDE2 = (T_SLACK - 0.2, T_END + 0.8)


def appear(t, t0, d=0.35):
    return eout(lin(t, t0 - 0.12, t0 + d))


C_STEEL = hx("#b3bccb")
C_COG = hx("#c3cbd7")
C_DARK = hx("#141922")
C_CHAIN = hx("#3b4250")
C_PLATE = hx("#78839a")
C_ROLL = hx("#a9b3c3")
C_BODY = hx("#2c3443")

COGS = [11, 13, 15, 17, 19, 22, 25, 28]


def teeth_at(idx):
    return float(np.interp(idx, range(len(COGS)), COGS))


# ================================================================== drivetrain state (shared by every view)
def g_pos(t):
    """Derailleur target (float cog index, 0 = 11 T outermost)."""
    g = 3.0
    g += 0.28 * math.sin(math.pi * clamp(lin(t, T_PULLS1, T_BACKP + 0.3)))      # demo: cable pulls, spring returns
    g += ease(lin(t, T_SLIDES - 0.15, T_SLIDES + 0.55))                         # one click: 3 -> 4
    g -= 3.0 * ease(lin(t, T_PULLS2 - 0.1, T_PULLS2 + 0.9))                      # spring pulls it out: 4 -> 1
    return g


def chain_idx(t):
    """Cog the chain is actually on (follows the derailleur only when the cog catches it)."""
    c = 3.0 + ease(lin(t, T_SNAG, T_TURNS + 0.4))
    for i in range(3):
        c -= ease(lin(t, T_DROPS - 0.1 + 0.45 * i, T_DROPS + 0.2 + 0.45 * i))
    return c


# ================================================================== belt geometry (chain loop)
def R90(v):
    return np.array([-v[1], v[0]])


def tangent(a, ra, sa, b, rb, sb):
    """Tangent from circle A to circle B for a belt moving A -> B; s = +1 clockwise on screen, -1 counter."""
    D = b - a
    D2 = float(D @ D)
    k = rb * sb - ra * sa
    Lr = math.sqrt(max(D2 - k * k, 1e-6))
    d = (Lr * D - k * R90(D)) / D2
    pa, pb = a + ra * (-sa * R90(d)), b + rb * (-sb * R90(d))
    return pa, pb


# sanity: the segment is along d for a crossing belt (ccw -> cw)
_pa, _pb = tangent(np.array([0.0, 0.0]), 1.0, -1, np.array([10.0, 0.0]), 1.0, 1)
assert _pa[1] > 0 > _pb[1] and abs(float((_pb - _pa) @ _pa)) < 1e-6


def loop(circles, n_arc=40):
    """circles: [(centre, r, s)] in travel order (closed). -> (dense points, total length)."""
    m = len(circles)
    dep, arr = [None] * m, [None] * m
    for i in range(m):
        j = (i + 1) % m
        a, ra, sa = circles[i]
        b, rb, sb = circles[j]
        dep[i], arr[j] = tangent(a, ra, sa, b, rb, sb)
    pts, total = [], 0.0
    for i in range(m):
        c, r, s = circles[i]
        ta = math.atan2(arr[i][1] - c[1], arr[i][0] - c[0])
        td = math.atan2(dep[i][1] - c[1], dep[i][0] - c[0])
        dl = ((td - ta) * s) % TAU
        nn = max(3, int(n_arc * dl / TAU) + 3)
        th = ta + s * np.linspace(0, dl, nn)
        pts.extend(np.stack([c[0] + r * np.cos(th), c[1] + r * np.sin(th)], 1))
        total += r * dl + float(np.linalg.norm(arr[(i + 1) % m] - dep[i]))
    return np.array(pts), total


# side view world (px). 30 px per 1/2-inch pitch -> pitch radius = N * 30 / 2pi
P_S = 30.0
SC0 = np.array([330.0, 700.0])          # cassette centre
CR_C = np.array([330.0 + 1000.0, 720.0])
CR_R = 50 * P_S / TAU                   # 50 T chainring (mostly off screen right)
PUL_R = 11 * P_S / TAU                  # 11 T pulleys
GAP = 16.0
CAGE_L = 75 / 12.7 * P_S                # 75 mm cage


def r_side(teeth):
    return teeth * P_S / TAU


def guide_c(r):
    """Slant parallelogram keeps the guide pulley a constant gap under whichever cog it is under."""
    return SC0 + np.array([20.0, r + GAP + PUL_R])


def side_circles(r, phi):
    G = guide_c(r)
    T = G + CAGE_L * np.array([-math.sin(phi), math.cos(phi)])
    return [(SC0, r, 1), (CR_C, CR_R, 1), (T, PUL_R, 1), (G, PUL_R, -1)], G, T


def chain_len(r, phi):
    return loop(side_circles(r, phi)[0], n_arc=24)[1]


L_CHAIN = chain_len(r_side(19), math.radians(8))


def solve_phi(r):
    """Cage angle (0 = straight down, + = swung back) that keeps the loop length = L_CHAIN."""
    lo, hi = math.radians(-60), math.radians(85)
    flo = chain_len(r, lo) - L_CHAIN
    for _ in range(36):
        mid = 0.5 * (lo + hi)
        fm = chain_len(r, mid) - L_CHAIN
        if (fm > 0) == (flo > 0):
            lo, flo = mid, fm
        else:
            hi = mid
    return 0.5 * (lo + hi)


PHI_TAB_T = np.linspace(11, 28, 69)
PHI_TAB = np.array([solve_phi(r_side(n)) for n in PHI_TAB_T])
# sanity: smaller cog -> cage swings back (bigger phi)
assert PHI_TAB[0] > PHI_TAB[-1]
for _n, _p in ((13, None), (19, None), (28, None)):
    _ph = float(np.interp(_n, PHI_TAB_T, PHI_TAB))
    assert abs(chain_len(r_side(_n), _ph) - L_CHAIN) < 0.5


def phi_of(teeth):
    return float(np.interp(teeth, PHI_TAB_T, PHI_TAB))


# ================================================================== chain travel (integrated)
def chain_v(t):
    """Chain speed px/s in the side views (slowed animation); 0 before the side views."""
    return 150.0


def _sim():
    ts = np.arange(0, T_TOTAL + 1.0, 1 / 120)
    v = np.array([chain_v(x) for x in ts])
    r = np.array([r_side(teeth_at(chain_idx(x))) for x in ts])
    s = np.concatenate([[0], np.cumsum((v[1:] + v[:-1]) / 2 * np.diff(ts))])
    w = v / r
    ang = np.concatenate([[0], np.cumsum((w[1:] + w[:-1]) / 2 * np.diff(ts))])
    return ts, s, ang


_TS, _S, _ANG = _sim()


def chain_s(t):
    return float(np.interp(t, _TS, _S))


def cas_ang(t):
    return float(np.interp(t, _TS, _ANG))


# ================================================================== drawing helpers
def gear_ext(cx, cy, r, n, rot, h=None):
    h = h if h is not None else max(3.0, 0.11 * TAU * r / n * 1.6)
    pts = []
    da = TAU / n
    for j in range(n):
        a = rot + TAU * j / n
        for f, rr in ((-0.5, r - h), (-0.32, r - h), (-0.16, r + h), (0.16, r + h), (0.32, r - h)):
            pts.append((cx + rr * math.cos(a + f * da), cy + rr * math.sin(a + f * da)))
    return np.array(pts)


def cum(pts, closed):
    P = np.vstack([pts, pts[:1]]) if closed else pts
    seg = np.linalg.norm(np.diff(P, axis=0), axis=1)
    return P, np.concatenate([[0], np.cumsum(seg)])


def draw_chain(cv, pts, pitch, s, a=1.0, closed=True, tint=None, tint_a=0.0, width=1.0):
    """Roller chain along a polyline: plates + rollers spaced one pitch apart, moved by s (px)."""
    if a <= 0:
        return
    P, cl = cum(pts, closed)
    Ltot = cl[-1]
    path = poly_path(P, close=False)
    cv.drawPath(path, paint(hx("#000000"), a=0.35 * a, stroke=pitch * 0.85 * width, blur=4))
    cv.drawPath(path, paint(C_CHAIN, a=a, stroke=pitch * 0.62 * width, join=skia.Paint.kRound_Join))
    if tint is not None and tint_a > 0:
        cv.drawPath(path, paint(tint, a=0.5 * tint_a * a, stroke=pitch * 0.9 * width, blur=6))
    n = int(Ltot // pitch) + 1
    d0 = s % pitch
    ds = d0 + pitch * np.arange(n + 1)
    if not closed:
        ds = ds[ds <= Ltot]
    else:
        ds = ds % Ltot
    xs = np.interp(ds, cl, P[:, 0])
    ys = np.interp(ds, cl, P[:, 1])
    k0 = int((s // pitch)) % 2
    for i in range(len(ds) - 1):
        if (i + k0) % 2 == 0 and abs(ds[i + 1] - ds[i]) < pitch * 1.5:
            cv.drawLine(xs[i], ys[i], xs[i + 1], ys[i + 1],
                        paint(C_PLATE, a=a, stroke=pitch * 0.66 * width, cap=skia.Paint.kRound_Cap))
    rr = pitch * 0.2 * width
    for x, y in zip(xs, ys):
        cv.drawCircle(x, y, rr, paint(C_ROLL, a=a))
        cv.drawCircle(x, y, rr * 0.45, paint(hx("#2a303b"), a=a))


def dashed(cv, pts, c, a, closed=True, w=3, phase=0.0):
    if a <= 0:
        return
    p = paint(c, a=a, stroke=w)
    p.setPathEffect(skia.DashPathEffect.Make([14, 10], phase))
    cv.drawPath(poly_path(pts, close=closed), p)


def arc_arrow(cv, cx, cy, r, a0, a1, c, a, w=7, head=20):
    if a <= 0 or abs(a1 - a0) < 1e-3:
        return
    th = np.linspace(a0, a1, 40)
    P = np.stack([cx + r * np.cos(th), cy + r * np.sin(th)], 1)
    cv.drawPath(poly_path(P, close=False), paint(c, a=a, stroke=w, cap=skia.Paint.kRound_Cap))
    d = P[-1] - P[-3]
    d = d / (np.linalg.norm(d) + 1e-9)
    nv = np.array([-d[1], d[0]])
    tip = P[-1] + d * head * 0.6
    cv.drawPath(poly_path(np.array([tip, P[-1] - d * head * 0.4 + nv * head * 0.55,
                                    P[-1] - d * head * 0.4 - nv * head * 0.55])), paint(c, a=a))


def line_arrow(cv, p0, p1, c, a, w=6, head=22):
    if a <= 0:
        return
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    cv.drawLine(*p0, *p1, paint(c, a=a, stroke=w, cap=skia.Paint.kRound_Cap))
    d = (p1 - p0) / (np.linalg.norm(p1 - p0) + 1e-9)
    nv = np.array([-d[1], d[0]])
    tip = p1 + d * head * 0.6
    cv.drawPath(poly_path(np.array([tip, p1 - d * head * 0.4 + nv * head * 0.55, p1 - d * head * 0.4 - nv * head * 0.55])),
                paint(c, a=a))


def pulley(cv, c, r, rot, a, rim=None, rim_a=0.0):
    prof = gear_ext(c[0], c[1], r - 3, 11, rot)
    cv.drawPath(poly_path(prof), paint(hx("#1d232e"), a=a))
    cv.drawPath(poly_path(prof), paint(hx("#59657a"), a=a, stroke=2))
    cv.drawCircle(c[0], c[1], r * 0.55, paint(hx("#262d3a"), a=a))
    cv.drawCircle(c[0], c[1], r * 0.18, paint(C_STEEL, a=a))
    if rim is not None and rim_a > 0:
        cv.drawCircle(c[0], c[1], r + 4, paint(rim, a=rim_a * a, stroke=4))
        cv.drawCircle(c[0], c[1], r + 4, paint(rim, a=0.4 * rim_a * a, stroke=12, blur=8))


def cassette_side(cv, c, rot, a, hl=None, hl_a=0.0, scale=P_S, only=None, ramp=None):
    """All cogs seen from the drive side, biggest (innermost) first. hl: {teeth: (color, k)} rim highlights."""
    if a <= 0:
        return
    teeth_list = only or COGS
    for i, n in enumerate(sorted(teeth_list, reverse=True)):
        r = n * scale / TAU
        sh = 0.55 + 0.45 * (1 - (n - 11) / 17)
        base = shade(C_COG, sh)
        prof = gear_ext(c[0], c[1], r, n, rot + 0.07 * n)
        cv.drawPath(poly_path(prof), paint(base, a=a))
        cv.drawPath(poly_path(prof), paint(shade(base, 0.45), a=a, stroke=1.6))
        if hl and n in hl:
            hc, hk = hl[n]
            if hk > 0:
                cv.drawPath(poly_path(prof), paint(hc, a=0.45 * hk * a, stroke=10, blur=6))
                cv.drawPath(poly_path(prof), paint(hc, a=hk * a, stroke=3))
    # hub / lockring
    r0 = min(teeth_list) * scale / TAU
    cv.drawCircle(c[0], c[1], r0 * 0.62, paint(hx("#232a36"), a=a))
    for j in range(8):
        th = rot + j * TAU / 8
        cv.drawCircle(c[0] + r0 * 0.45 * math.cos(th), c[1] + r0 * 0.45 * math.sin(th), 3.5, paint(MUTED, a=a))
    cv.drawCircle(c[0], c[1], r0 * 0.22, paint(C_STEEL, a=a))


# ================================================================== SIDE view (what / problem / slack)
def spokes(cv, c, a, rot, R=900):
    if a <= 0:
        return
    for j in range(16):
        th = rot * 0.0 + j * TAU / 16 + 0.1
        cv.drawLine(c[0] + 40 * math.cos(th), c[1] + 40 * math.sin(th), c[0] + R * math.cos(th + 0.2),
                    c[1] + R * math.sin(th + 0.2), paint(hx("#55617a"), a=0.35 * a, stroke=2.5))


def draw_side_frame(cv, a):
    """Chainstay, seatstay, dropout and the derailleur hanger (behind everything else)."""
    if a <= 0:
        return
    c = SC0
    cs = np.array([[c[0] + 10, c[1] - 30], [1150, c[1] - 70], [1150, c[1] - 10], [c[0] + 10, c[1] + 14]])
    cv.drawPath(poly_path(cs), paint(hx("#1b2a44"), a=a))
    cv.drawPath(poly_path(cs), paint(CYAN, a=0.45 * a, stroke=2))
    ss = np.array([[c[0] - 10, c[1] - 20], [c[0] + 380, -40], [c[0] + 430, -40], [c[0] + 20, c[1] - 6]])
    cv.drawPath(poly_path(ss), paint(hx("#1b2a44"), a=a))
    cv.drawPath(poly_path(ss), paint(CYAN, a=0.45 * a, stroke=2))
    cv.drawCircle(c[0], c[1], 40, paint(hx("#233452"), a=a))


def draw_derailleur_side(cv, G, T, a, rot, t, rim_g=0.0, rim_cage=0.0):
    if a <= 0:
        return
    # body: from the hanger behind the cassette down to the cage pivot (at the guide pulley)
    hb = SC0 + np.array([34.0, 40.0])
    body = np.array([hb + [-16, -6], hb + [26, -10], G + [40, -20], G + [16, 20], G + [-14, 0]])
    cv.drawPath(poly_path(body), paint(C_BODY, a=a))
    cv.drawPath(poly_path(body), paint(hx("#4a5568"), a=a, stroke=2))
    pulley(cv, T, PUL_R, -rot * 1.1, a)
    pulley(cv, G, PUL_R, rot * 1.1, a, rim=YEL, rim_a=rim_g)


def draw_cage_plate(cv, G, T, a, rim=0.0):
    if a <= 0:
        return
    d = T - G
    Lc = np.linalg.norm(d)
    u = d / Lc
    nv = np.array([-u[1], u[0]])
    w = PUL_R * 0.78
    pts = [G + w * (nv * math.cos(th) - u * math.sin(th)) for th in np.linspace(0, math.pi, 14)]
    pts += [T + w * (-nv * math.cos(th) + u * math.sin(th)) for th in np.linspace(0, math.pi, 14)]
    pts = np.array(pts)
    cv.drawPath(poly_path(pts), paint(hx("#3a4456"), a=0.62 * a))
    cv.drawPath(poly_path(pts), paint(hx("#8d97ab"), a=0.8 * a, stroke=2))
    if rim > 0:
        cv.drawPath(poly_path(pts), paint(CYAN, a=rim * a, stroke=3.5))
        cv.drawPath(poly_path(pts), paint(CYAN, a=0.4 * rim * a, stroke=12, blur=8))
    for p in (G, T):
        cv.drawCircle(p[0], p[1], 9, paint(C_STEEL, a=a))
        cv.drawCircle(p[0], p[1], 9, paint(hx("#2a303b"), a=a, stroke=2))


def side_scene(cv, t, a, teeth, mode):
    """mode: 'one' (what/problem) or 'two' (slack/outro)."""
    if a <= 0:
        return
    r = r_side(teeth)
    phi = phi_of(teeth)
    circles, G, T = side_circles(r, phi)
    pts, Ltot = loop(circles, n_arc=60)
    rot = cas_ang(t)
    s = chain_s(t)
    cv.saveLayerAlpha(None, int(255 * clamp(a)))
    spokes(cv, SC0, 1.0, rot)
    draw_side_frame(cv, 1.0)
    hl = {}
    if mode == "one":
        for i, n in enumerate(COGS):
            hl[n] = (YEL, win(t, T_DIFF - 0.15 + 0.09 * i, T_MOVING, 0.12, 0.3))
        hl[28] = (RED, max(hl[28][1], win(t, T_BIGP - 0.1, T_PARTS, 0.3, 0.3)))
    else:
        hl[int(round(teeth))] = (CYAN, 0.0)
    cassette_side(cv, SC0, rot, 1.0, hl=hl)
    draw_derailleur_side(cv, G, T, 1.0, rot * r / PUL_R * 0.3, t,
                         rim_g=(win(t, T_DER - 0.1, T_PROB + 0.3, 0.3, 0.3) if mode == "one" else 0.0))
    # ghost loop on the biggest cog (problem: bigger cog needs more chain)
    if mode == "one":
        gk = win(t, T_BIGP - 0.1, T_PARTS + 0.2, 0.35, 0.3)
        if gk > 0:
            gc, gG, gT = side_circles(r_side(28), phi_of(28))
            gpts, _ = loop(gc, n_arc=60)
            dashed(cv, gpts, RED, 0.9 * gk, phase=-t * 40)
    mv = win(t, T_MOVING - 0.15, T_BIGP, 0.25, 0.3) if mode == "one" else 0.0
    draw_chain(cv, pts, P_S, s, a=1.0, tint=AMBER, tint_a=mv)
    swing_k = win(t, T_SWINGS - 0.2, T_OUTRO + 0.2, 0.3, 0.3) if mode == "two" else 0.0
    sprung_k = win(t, T_SPRUNG - 0.2, T_OUTRO + 0.2, 0.3, 0.3) if mode == "two" else 0.0
    draw_cage_plate(cv, G, T, 1.0, rim=max(swing_k, win(t, T_CAGE, T_HOW, 0.3, 0.3) * 0))
    if sprung_k > 0:   # torsion spring at the cage pivot
        th = np.linspace(0, TAU * 2.6, 120)
        rr = 22 + 6 * th / TAU
        P = np.stack([G[0] + rr * np.cos(th), G[1] + rr * np.sin(th)], 1)
        cv.drawPath(poly_path(P, close=False), paint(AMBER, a=sprung_k, stroke=3.5))
    if swing_k > 0:
        a0 = math.pi / 2 + phi
        arc_arrow(cv, G[0], G[1], CAGE_L + 70, a0 - 0.35, a0 + 0.45, CYAN, swing_k, w=7, head=24)
    cv.restore()
    return G, T, phi


SV = 1.55                               # side views drawn at this scale
SCR = np.array([380.0, 660.0])          # where the cassette centre lands on screen


def sv(p):
    return SCR + SV * (np.asarray(p, float) - SC0)


def draw_side(cv, t, a):
    if a <= 0:
        return
    intro = ease(lin(t, T_DER - 0.3, T_DER + 0.9))
    outk = ease(lin(t, T_PARTS - 0.25, T_PARTS + 0.45))
    cv.save()
    s = (0.45 + 0.55 * intro) * SV
    cv.translate(SCR[0], SCR[1])
    cv.scale(s, s)
    cv.translate(-SC0[0] - 700 * outk, -SC0[1])
    res = side_scene(cv, t, a * (1 - outk), teeth_at(chain_idx(t)), "one")
    cv.restore()
    k = a * (1 - outk)
    if k <= 0 or res is None:
        return
    G, T, _ = res
    brand.label(cv, t, "CASSETTE", tuple(sv(SC0 + [60, -110])), (640, 520), CYAN, T_DER - 0.1, T_DIFF - 0.1)
    brand.label(cv, t, "REAR DERAILLEUR", tuple(sv(G + [30, 40])), (600, 1250), YEL, T_DER, T_PROB + 0.4)
    # cog size chips
    if k > 0:
        items = [(f"{n}T", win(t, T_DIFF - 0.15 + 0.09 * i, T_PARTS, 0.12, 0.3)) for i, n in enumerate(COGS)]
        f = font("inter_xb", 26)
        ck = k * win(t, T_DIFF - 0.2, T_BIGP + 0.1, 0.3, 0.3)
        if ck > 0:
            x = 80
            for i, (s_, ok) in enumerate(items):
                w = text_w(s_, f, 1) + 30
                c = RED if s_ == "28T" else YEL
                rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, 1330, w, 54), 27, 27)
                cv.drawRRect(rr, paint(hx("#0b111c"), a=0.92 * ck))
                cv.drawRRect(rr, paint(mix(hx("#3a4252"), c, ok), a=ck, stroke=2.5))
                draw_text(cv, s_, x + w / 2, 1366, f, mix(MUTED, INK, ok), a=ck, align="center", tracking=1)
                x += w + 10
    pk = k * win(t, T_MOVING - 0.15, T_BIGP, 0.25, 0.3)
    if pk > 0:
        pill(cv, 70, 470, "WHILE IT'S MOVING", font("inter_xb", 32), INK, border=AMBER, a=pk, dot=AMBER, tracking=2)
    mk = k * win(t, T_MORE - 0.15, T_PARTS, 0.25, 0.25)
    if mk > 0:
        pill(cv, 70, 470, "BIGGER COG = MORE CHAIN", font("inter_xb", 32), INK, border=RED, a=mk, dot=RED,
             tracking=2)


def draw_side2(cv, t, a):
    if a <= 0:
        return
    endk = current.ending_k(t)
    out_k = ease(lin(t, T_OUTRO - 0.1, T_OUTRO + 0.6))
    cv.save()
    s = (1.0 - 0.15 * out_k) * SV
    cv.translate(SCR[0], SCR[1])
    cv.scale(s, s)
    cv.translate(-SC0[0], -SC0[1] + 60 * out_k)
    res = side_scene(cv, t, a * (1 - endk) * (1 - 0.65 * out_k), teeth_at(chain_idx(t)), "two")
    cv.restore()
    k = a * (1 - endk) * (1 - out_k)
    if k <= 0 or res is None:
        return
    G, T, phi = res
    brand.label(cv, t, "SPRING-LOADED CAGE", tuple(sv(T + [-30, 30])), (70, 1350), CYAN, T_SPRUNG - 0.1, T_OUTRO)
    tk = k * win(t, T_DROPS - 0.2, T_OUTRO, 0.3, 0.3)
    n = teeth_at(chain_idx(t))
    brand.readout(cv, tk, f"{int(round(n))}T", "COG THE CHAIN IS ON")
    sk = k * appear(t, T_SLACKW - 0.1, 0.3)
    if sk > 0:
        brand.chips(cv, sk, 1250, [("SLACK TAKEN UP", appear(t, T_SLACKW + 0.15, 0.3))], center=True)


# ================================================================== REAR view (parts / how / rehook)
P_R = 34.0
CY_R = 560.0
X_R0, DX_R = 640.0, 40.0        # 11 T outermost at x = 600; bigger cogs step inward (left)
B1 = np.array([740.0, 680.0])
B2 = np.array([740.0, 750.0])
LINK = 400.0
RG_R = 11 * P_R / TAU


def x_cog(idx):
    return X_R0 - DX_R * idx


def r_rear(teeth):
    return teeth * P_R / TAU


def rear_geom(g):
    x = x_cog(g)
    th = math.acos(clamp((B1[0] - x) / LINK, -1, 1))
    M1 = B1 + LINK * np.array([-math.cos(th), math.sin(th)])
    M2 = B2 + LINK * np.array([-math.cos(th), math.sin(th)])
    G = M2 + np.array([0.0, 32.0 + RG_R])
    T = G + np.array([0.0, 120.0])
    return th, M1, M2, G, T


def cable_len(g):
    _, M1, M2, _, _ = rear_geom(g)
    return float(np.linalg.norm(M2 + [8, 0] - (B1 + [-6, -34])))


assert cable_len(4) < cable_len(3) < cable_len(0)    # pulling (shortening) the cable moves it inward


def zigzag(p0, p1, n=12, amp=12):
    d = p1 - p0
    Lz = np.linalg.norm(d)
    u = d / Lz
    nv = np.array([-u[1], u[0]])
    pts = [p0, p0 + u * Lz * 0.1]
    for i in range(n):
        f = 0.1 + 0.8 * (i + 0.5) / n
        pts.append(p0 + u * Lz * f + nv * amp * (1 if i % 2 else -1))
    pts += [p0 + u * Lz * 0.9, p1]
    return np.array(pts)


def rear_scene(cv, t, a, g, ci, lab=True, inset=False):
    """Rear view of the cassette + derailleur. g = derailleur position (cog index), ci = cog the chain is on."""
    if a <= 0:
        return
    cv.saveLayerAlpha(None, int(255 * clamp(a)))
    kd = 1.0 if inset else appear(t, T_HANGS - 0.1, 0.4)
    kpar = 1.0 if inset else win(t, T_PARA - 0.1, T_CABLE + 0.2, 0.3, 0.3)
    kcab = 1.0 if inset else appear(t, T_CABLE - 0.1, 0.4)
    kspr = 1.0 if inset else appear(t, T_SPRING - 0.1, 0.4)
    kcage = 1.0 if inset else appear(t, T_CAGE - 0.1, 0.4)
    # hub, spokes, frame
    cv.drawRect(skia.Rect.MakeLTRB(150, CY_R - 10, 690, CY_R + 10), paint(STEEL))
    cv.drawRect(skia.Rect.MakeLTRB(150, CY_R - 34, 330, CY_R + 34), paint(hx("#3a4456")))
    for fx in (170, 315):
        cv.drawRect(skia.Rect.MakeLTRB(fx - 6, CY_R - 70, fx + 6, CY_R + 70), paint(hx("#4b5566")))
    for j in range(7):
        for fx, tx in ((170, 236), (315, 236)):
            yy = 70 + j * 6
            cv.drawLine(fx, CY_R - yy, tx, CY_R - 600, paint(hx("#55617a"), a=0.35, stroke=2))
            cv.drawLine(fx, CY_R + yy, tx, CY_R + 600, paint(hx("#55617a"), a=0.35, stroke=2))
    drop = np.array([[672, CY_R - 120], [712, CY_R - 120], [730, CY_R + 40], [750, B1[1] - 30], [704, B1[1] - 30],
                     [680, CY_R + 40]])
    cv.drawPath(poly_path(drop), paint(hx("#1b2a44")))
    cv.drawPath(poly_path(drop), paint(CYAN, a=0.5, stroke=2))
    # cogs (edge-on bars)
    kc = 1.0 if inset else win(t, T_COGS - 0.1, T_HANGS + 0.4, 0.25, 0.4)
    for i, n in enumerate(COGS):
        x, r = x_cog(i), r_rear(n)
        rr = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x - 8, CY_R - r, x + 8, CY_R + r), 6, 6)
        p = skia.Paint(AntiAlias=True)
        p.setShader(lin_grad((x - 8, 0), (x + 8, 0), [shade(C_COG, 0.55), shade(C_COG, 1.1), shade(C_COG, 0.6)]))
        cv.drawRRect(rr, p)
        on = clamp(1 - abs(ci - i))
        if on > 0:
            cv.drawRRect(rr, paint(CYAN, a=0.8 * on, stroke=3))
        if kc > 0 and not inset:
            cv.drawRRect(rr, paint(YEL, a=kc, stroke=2.5))
        if lab and not inset:
            draw_text(cv, f"{n}", x, CY_R - r - 14, font("inter_xb", 20), MUTED, a=0.9 * appear(t, T_COGS, 0.3),
                      align="center")
    th, M1, M2, G, T = rear_geom(g)
    # fixed body (B-knuckle) on the hanger
    body = np.array([[700, B1[1] - 40], [774, B1[1] - 40], [780, B2[1] + 26], [706, B2[1] + 26]])
    cv.drawPath(poly_path(body), paint(C_BODY, a=kd))
    cv.drawPath(poly_path(body), paint(hx("#5a6577"), a=kd, stroke=2))
    # cable housing + inner cable
    H = B1 + np.array([-6.0, -34.0])
    if kcab > 0:
        hp_ = parts_spline([[1080, 470], [900, 520], [760, 600], H + [6, -26], H])
        cv.drawPath(poly_path(hp_, close=False), paint(hx("#0a0d13"), a=kcab, stroke=16, cap=skia.Paint.kRound_Cap))
        cv.drawPath(poly_path(hp_, close=False), paint(hx("#3a4252"), a=kcab, stroke=10, cap=skia.Paint.kRound_Cap))
    # links (parallelogram)
    pc = mix(hx("#7d8796"), YEL, kpar if not inset else 0)
    for A, Bp in ((B1, M1), (B2, M2)):
        cv.drawLine(*A, *Bp, paint(hx("#000000"), a=0.4 * kd, stroke=26, blur=4))
        cv.drawLine(*A, *Bp, paint(pc, a=kd, stroke=18, cap=skia.Paint.kRound_Cap))
        cv.drawLine(*A, *Bp, paint(shade(pc, 0.5), a=kd, stroke=2))
    if kpar > 0 and not inset:
        quad = np.array([B1, M1, M2, B2])
        cv.drawPath(poly_path(quad), paint(YEL, a=0.5 * kpar, stroke=3))
    # moving body
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(M1[0] - 18, M1[1] - 18, M1[0] + 18, M2[1] + 30), 10, 10),
                 paint(C_BODY, a=kd))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(M1[0] - 18, M1[1] - 18, M1[0] + 18, M2[1] + 30), 10, 10),
                 paint(hx("#5a6577"), a=kd, stroke=2))
    for p in (B1, B2, M1, M2):
        cv.drawCircle(p[0], p[1], 9, paint(C_STEEL, a=kd))
        cv.drawCircle(p[0], p[1], 9, paint(hx("#20262f"), a=kd, stroke=2))
    # spring on the diagonal that stretches
    if kspr > 0:
        zz = zigzag(B2 + [0, 0], M1 + [0, 0], n=14, amp=11)
        cv.drawPath(poly_path(zz, close=False), paint(AMBER if not inset else hx("#c08a30"), a=kspr, stroke=4))
    # inner cable on the diagonal that shortens
    if kcab > 0:
        C = M2 + np.array([8.0, 0.0])
        pull = win(t, T_CLICK2 - 0.1, T_OVER + 0.2, 0.15, 0.4) if not inset else 0.0
        pull = max(pull, win(t, T_PULLS1 - 0.1, T_SIDE + 0.3, 0.15, 0.3) if not inset else 0.0)
        cc = mix(hx("#c9ced8"), AMBER, pull)
        cv.drawLine(*H, *C, paint(cc, a=kcab, stroke=4))
        if pull > 0:
            cv.drawLine(*H, *C, paint(AMBER, a=0.5 * pull * kcab, stroke=12, blur=6))
            d = (H - C) / np.linalg.norm(H - C)
            for j in range(4):
                f = ((t * 1.6 + j / 4) % 1.0)
                q = C + (H - C) * f
                line_arrow(cv, q - d * 10, q + d * 10, AMBER, pull * kcab * 0.9, w=4, head=14)
        cv.drawCircle(C[0], C[1], 7, paint(AMBER if pull > 0.3 else C_STEEL, a=kcab))
    # chain: from the cog the chain is on (bottom) down to the guide pulley top
    xc = x_cog(ci)
    rc = r_rear(teeth_at(ci))
    top = np.array([xc, CY_R + rc])
    bot = np.array([G[0], G[1] - RG_R])
    lean = abs(xc - G[0]) / DX_R
    lc = mix(hx("#56607a"), RED, clamp(lean * 1.5) * (1.0 if not inset else 1.0))
    for (p, q) in ((top, bot), (np.array([G[0], G[1] + RG_R]), T - [0, RG_R])):
        cv.drawLine(*p, *q, paint(hx("#000000"), a=0.4, stroke=18, blur=4))
        cv.drawLine(*p, *q, paint(lc if p is top else hx("#56607a"), stroke=12, cap=skia.Paint.kRound_Cap))
        cv.drawLine(*p, *q, paint(hx("#9aa4b4"), a=0.8, stroke=3))
    cv.drawLine(xc, CY_R - rc, xc - 6, CY_R - rc - 40, paint(hx("#56607a"), stroke=12, cap=skia.Paint.kRound_Cap))
    # cage + pulleys (edge-on)
    if kcage > 0:
        cage = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(G[0] + 10, G[1] - RG_R - 6, G[0] + 22, T[1] + RG_R + 6), 6, 6)
        cv.drawRRect(cage, paint(hx("#3a4456"), a=kcage))
        cv.drawRRect(cage, paint(hx("#8d97ab"), a=kcage, stroke=2))
        for p in (G, T):
            pr = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(p[0] - 7, p[1] - RG_R, p[0] + 7, p[1] + RG_R), 5, 5)
            cv.drawRRect(pr, paint(hx("#262d3a"), a=kcage))
            cv.drawRRect(pr, paint(CYAN if not inset else hx("#59657a"), a=kcage * (0.9 if p is G else 0.6),
                                   stroke=2.5))
        cage2 = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(G[0] - 22, G[1] - RG_R - 6, G[0] - 10, T[1] + RG_R + 6), 6, 6)
        cv.drawRRect(cage2, paint(hx("#3a4456"), a=kcage))
        cv.drawRRect(cage2, paint(hx("#8d97ab"), a=kcage, stroke=2))
    cv.restore()
    return {"G": G, "T": T, "M1": M1, "M2": M2, "H": H, "top": top, "bot": bot}


def parts_spline(pts, n=60):
    pts = np.asarray(pts, float)
    from ev.parts import spline
    return spline(pts, n)


def draw_rear(cv, t, a):
    if a <= 0:
        return
    intro = ease(lin(t, T_PARTS - 0.2, T_PARTS + 0.5))
    outk = ease(lin(t, T_KEY - 0.25, T_KEY + 0.45))
    cv.save()
    cv.translate(700 * (1 - intro) - 700 * outk, 0)
    g = g_pos(t)
    res = rear_scene(cv, t, a, g, chain_idx(t))
    cv.restore()
    k = a * intro * (1 - outk)
    if k <= 0 or res is None:
        return
    G, T, M1, M2, H = res["G"], res["T"], res["M1"], res["M2"], res["H"]
    brand.label(cv, t, "COGS", (x_cog(5), CY_R - r_rear(22) - 30), (120, 470), YEL, T_COGS - 0.1, T_DERP)
    brand.label(cv, t, "DERAILLEUR", (M1[0] + 30, M1[1] + 30), (560, 1000), CYAN, T_DERP - 0.2, T_PARA)
    mid = (B1 + M2) / 2
    brand.label(cv, t, "PARALLELOGRAM", tuple((B1 + M1 + B2 + M2) / 4), (520, 1000), YEL, T_PARA - 0.05,
                T_CABLE + 0.2)
    brand.label(cv, t, "CABLE", tuple(mid), (720, 950), AMBER, T_CABLE - 0.05, T_SPRING)
    brand.label(cv, t, "SPRING", tuple((B2 + M1) / 2), (720, 1040), AMBER, T_SPRING - 0.05, T_CAGE)
    brand.label(cv, t, "CAGE + 2 PULLEYS", (G[0] + 22, (G[1] + T[1]) / 2), (560, 1350), CYAN, T_CAGE - 0.05,
                T_HOW + 0.2)
    # direction arrows during the demo
    dk = k * win(t, T_PULLS1 - 0.1, T_SIDE + 0.5, 0.2, 0.3)
    line_arrow(cv, (G[0] + 50, G[1] - 120), (G[0] - 60, G[1] - 120), AMBER, dk, w=7, head=24)
    bk = k * win(t, T_BACKP - 0.4, T_CAGE, 0.2, 0.3)
    line_arrow(cv, (G[0] - 60, G[1] - 120), (G[0] + 50, G[1] - 120), AMBER, bk, w=7, head=24)
    # how: one click -> one cog
    ik = k * win(t, T_SLIDES - 0.1, T_RE + 0.2, 0.3, 0.3)
    if ik > 0:
        x3, x4 = x_cog(3), x_cog(4)
        yy = CY_R + r_rear(28) + 40
        line_arrow(cv, (x3, yy), (x4 - 4, yy), YEL, ik, w=6, head=20)
    bgk = k * win(t, T_BIGH - 0.1, T_RE + 0.1, 0.25, 0.3)
    if bgk > 0:
        pill(cv, 70, 1340, "TOWARD THE BIGGER COGS", font("inter_xb", 32), INK, border=YEL, a=bgk, dot=YEL, tracking=2)
    sk = k * win(t, T_SET - 0.1, T_BIGH - 0.1, 0.25, 0.25)
    if sk > 0:
        pill(cv, 70, 1340, "1 CLICK = 1 COG", font("inter_xb", 32), INK, border=AMBER, a=sk, dot=AMBER, tracking=2)
    # rehook: leaning chain
    lk = k * win(t, T_PUSHES - 0.2, T_KEY + 0.2, 0.3, 0.3)
    if lk > 0:
        top, bot = res["top"], res["bot"]
        brand.label(cv, t, "CHAIN LEANS", tuple((top + bot) / 2), (70, 1000), RED, T_PUSHES - 0.15, T_KEY)
        pill(cv, 70, 1340, "ONLY PUSHES SIDEWAYS", font("inter_xb", 32), INK, border=RED, a=lk, dot=RED, tracking=2)
    na = k * win(t, T_COGS, T_KEY, 0.3, 0.3)
    draw_text(cv, "REAR VIEW · SPACING EXAGGERATED", 70, 318, font("inter_sb", 19), MUTED, a=0.8 * na, tracking=2)


def shifter_inset(cv, t, a, x0, y0, t_click, w=270, h=190, label="CLICK"):
    if a <= 0:
        return
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x0, y0, w, h), 24, 24)
    cv.drawRRect(rr, paint(hx("#000000"), a=0.5 * a, blur=16))
    cv.drawRRect(rr, paint(hx("#0b111c"), a=0.95 * a))
    cv.drawRRect(rr, paint(hx("#3a4252"), a=a, stroke=2.5))
    # handlebar + grip
    cy = y0 + 80
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x0 + 20, cy - 16, x0 + w - 20, cy + 16), 14, 14),
                 paint(hx("#2a303b"), a=a))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x0 + 120, cy - 22, x0 + w - 16, cy + 22), 18, 18),
                 paint(hx("#161a22"), a=a))
    # shifter pod + thumb lever
    pod = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x0 + 40, cy - 30, x0 + 112, cy + 40), 14, 14)
    cv.drawRRect(pod, paint(hx("#3a4456"), a=a))
    press = smooth(t, [(0, 0.0), (t_click - 0.12, 0.0), (t_click + 0.02, 1.0), (t_click + 0.35, 0.0)])
    ang = math.radians(25 - 35 * press)
    px, py = x0 + 76, cy + 34
    L_ = 76
    ex, ey = px - L_ * math.sin(ang), py + L_ * math.cos(ang)
    cv.drawLine(px, py, ex, ey, paint(mix(C_STEEL, AMBER, press), a=a, stroke=16, cap=skia.Paint.kRound_Cap))
    k = win(t, t_click - 0.05, t_click + 1.2, 0.1, 0.4)
    if k > 0:
        rp = eout(lin(t, t_click, t_click + 0.6))
        cv.drawCircle(ex, ey, 20 + 50 * rp, paint(AMBER, a=a * (1 - rp) * 0.9, stroke=4))
        draw_text(cv, label, x0 + w / 2 + 40, y0 + h - 28, font("inter_blk", 40), AMBER, a=a * k, align="center",
                  tracking=4, glow=10)


# ================================================================== KEY: the shift, side close-up
P_K = 64.0
KC = np.array([430.0, 800.0])
R17 = 17 * P_K / TAU
R19 = 19 * P_K / TAU
RG_K = 11 * P_K / TAU
GK = KC + np.array([30.0, R19 + 16 + RG_K])


def key_entry():
    """Tangent from the guide pulley (ccw) to the cog (cw): entry angle on the cog."""
    _, pb = tangent(GK, RG_K, -1, KC, R19, 1)
    return math.atan2(pb[1] - KC[1], pb[0] - KC[0])


TH_IN = key_entry()
TH_OUT = 1.5 * math.pi            # top of the cog (chain leaves toward the chainring)
W_RAMP = 0.32
OM_K = (TH_OUT + W_RAMP - TH_IN) / max(1.0, (T_TURNS + 0.5) - T_SNAG)


def theta_c(t):
    """Catch point on the 19 T (it turns with the cog). Before the snag the whole wrap is on the 17 T."""
    if t < T_SNAG:
        return TH_IN - W_RAMP - 0.05
    return min(TH_OUT + W_RAMP + 0.05, TH_IN + OM_K * (t - T_SNAG))


def rho(th, tc):
    """Chain radius along the wrap: big cog behind the catch point, small cog ahead of it."""
    f = clamp((tc - th) / W_RAMP)
    f = f * f * (3 - 2 * f)
    return R17 + (R19 - R17) * f


def key_path(t):
    tc = theta_c(t)
    # entry radius
    r_in = rho(TH_IN, tc)
    pa, pb = tangent(GK, RG_K, -1, KC, r_in, 1)
    ga = math.atan2(pa[1] - GK[1], pa[0] - GK[0])
    pts = []
    # rising run from the tension pulley (below, off screen) up the right of the guide pulley
    pts.append(GK + np.array([RG_K, 270.0]))
    for th in np.linspace(0.0, ((ga - 0.0) * -1) % TAU, 30) * -1:
        pts.append(GK + RG_K * np.array([math.cos(th), math.sin(th)]))
    for th in np.linspace(TH_IN, TH_OUT, 110):
        r = rho(th, tc)
        pts.append(KC + r * np.array([math.cos(th), math.sin(th)]))
    r_out = rho(TH_OUT, tc)
    pts.append(KC + np.array([900.0, -r_out]))
    return np.array(pts), tc


def draw_key(cv, t, a):
    if a <= 0:
        return
    intro = ease(lin(t, T_KEY - 0.25, T_KEY + 0.5))
    outk = ease(lin(t, T_SLACK - 0.25, T_SLACK + 0.45))
    k = a * (1 - outk)
    cv.saveLayerAlpha(None, int(255 * clamp(a)))
    cv.save()
    s = 0.7 + 0.3 * intro - 0.3 * outk
    cv.translate(KC[0], KC[1])
    cv.scale(s, s)
    cv.translate(-KC[0], -KC[1])
    rot = OM_K * (t - T_SNAG)
    tc = theta_c(t)
    # cogs: 22 behind, 19, 17, 15 in front
    hl = {19: (YEL, win(t, T_SHAPED - 0.1, T_TURNS + 0.6, 0.3, 0.4)), 17: (CYAN, 0.0)}
    cassette_side(cv, KC, rot, 1.0, hl=hl, scale=P_K, only=[15, 17, 19, 22])
    # ramp on the 19 T: rotates with the cog
    th_r = TH_IN + OM_K * (t - T_SNAG)
    rk = appear(t, T_RAMPS - 0.1, 0.35) * (1 - ease(lin(t, T_PEDAL + 0.3, T_SLACK)))
    if rk > 0:
        th = np.linspace(th_r - W_RAMP, th_r + 0.02, 20)
        rr = R17 + 8 + (R19 - R17 + 4) * np.linspace(1, 0, 20)
        P = np.stack([KC[0] + rr * np.cos(th), KC[1] + rr * np.sin(th)], 1)
        cv.drawPath(poly_path(P, close=False), paint(YEL, a=0.5 * rk, stroke=22, blur=8))
        cv.drawPath(poly_path(P, close=False), paint(YEL, a=rk, stroke=9, cap=skia.Paint.kRound_Cap))
    # guide pulley
    pulley(cv, GK, RG_K, -chain_s(t) / RG_K, 1.0)
    pts, _ = key_path(t)
    snag = win(t, T_SNAG - 0.1, T_TURNS + 0.6, 0.2, 0.4)
    draw_chain(cv, pts, P_K, OM_K * R19 * (t - T_KEY) + 40, a=1.0, closed=False, tint=GREEN, tint_a=snag)
    # catch point marker
    if T_SNAG - 0.1 < t < T_TURNS + 0.8:
        ck = win(t, T_SNAG - 0.1, T_TURNS + 0.7, 0.2, 0.3)
        thc = min(tc, TH_OUT)
        p = KC + (R19 + 46) * np.array([math.cos(thc), math.sin(thc)])
        cv.drawCircle(p[0], p[1], 14, paint(GREEN, a=0.5 * ck, blur=8))
        cv.drawCircle(p[0], p[1], 9, paint(GREEN, a=ck))
        arc_arrow(cv, KC[0], KC[1], R19 + 70, thc - 0.5, thc - 0.05, GREEN, ck, w=6, head=20)
    cv.restore()
    cv.restore()
    if k <= 0:
        return
    # rotation arrow for the cassette
    th_l = brand.label
    th_l(cv, t, "BIGGER COG", tuple(KC + (R19 + 6) * np.array([math.cos(-2.4), math.sin(-2.4)])), (70, 470), YEL,
         T_KEY + 0.2, T_RAMPS)
    th_l(cv, t, "RAMP + SHAPED TEETH", tuple(KC + (R19 - 6) * np.array([math.cos(th_r), math.sin(th_r)])),
         (70, 470), YEL, T_RAMPS - 0.05, T_SNAG + 0.2)
    brand.stamp(cv, t, "THE COG LIFTS IT", T_LIFTING - 0.15, dur=T_RAMPS - T_LIFTING + 0.15, center=(540, 1330),
                color=GREEN, bg=hx("#06281a"))
    th_l(cv, t, "CAUGHT", tuple(KC + (R19 + 46) * np.array([math.cos(min(tc, TH_OUT)), math.sin(min(tc, TH_OUT))])),
         (70, 470), GREEN, T_SNAG, T_CARRY + 0.2)
    ck = k * win(t, T_CARRY - 0.1, T_THATS, 0.25, 0.3)
    if ck > 0:
        pill(cv, 70, 1340, "CARRIED UP AS THE COG TURNS", font("inter_xb", 32), INK, border=GREEN, a=ck, dot=GREEN,
             tracking=2)
    brand.stamp(cv, t, "KEEP PEDALING", T_KEEP - 0.1, dur=T_SLACK - T_KEEP + 0.1, center=(540, 1330))
    # rear-view inset: the lean straightens once the cog catches the chain
    ik = k * win(t, T_KEY + 0.1, T_SLACK, 0.3, 0.3)
    inset(cv, t, ik, 4.0, chain_idx(t))


def inset(cv, t, k, g, ci, title="FROM BEHIND"):
    if k <= 0:
        return
    x0, y0, w, h = 650, 440, 290, 400
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x0, y0, w, h), 22, 22)
    cv.drawRRect(rr, paint(hx("#000000"), a=0.5 * k, blur=14))
    cv.drawRRect(rr, paint(hx("#0b111c"), a=0.96 * k))
    cv.drawRRect(rr, paint(hx("#3a4252"), a=k, stroke=2.5))
    cv.save()
    cv.clipRRect(rr, doAntiAlias=True)
    s = 0.40
    cv.translate(x0 + w / 2 - 520 * s, y0 + 50 - 380 * s)
    cv.scale(s, s)
    rear_scene(cv, t, k, g, ci, lab=False, inset=True)
    cv.restore()
    draw_text(cv, title, x0 + w / 2, y0 + 36, font("inter_xb", 22), MUTED, a=k, align="center", tracking=3)


# ================================================================== HOOK: sunrise hill climb
GROUND = 1170.0
RW = np.array([255.0, 975.0])
FW = np.array([835.0, 975.0])
WR_H = 192.0
BB = np.array([505.0, 1005.0])
CRANK = 88.0
SEAT = np.array([445.0, 680.0])
HEAD = np.array([790.0, 735.0])
BAR = np.array([805.0, 690.0])
HIP = np.array([440.0, 640.0])
SHOULDER = np.array([655.0, 515.0])
SLOPE = -6.0
HOOK_DY = 60.0


def ride_dist(t):
    return 260.0 * t


def crank_ang(t):
    return 2.0 * t * 1.0 + 0.4


def ik(hip, foot, l1, l2, bend=1):
    d = foot - hip
    D = min(np.linalg.norm(d), l1 + l2 - 1e-3)
    u = d / (np.linalg.norm(d) + 1e-9)
    a = clamp((l1 * l1 + D * D - l2 * l2) / (2 * l1 * D), -1, 1)
    h = l1 * math.sqrt(max(0.0, 1 - a * a))
    return hip + u * a * l1 + np.array([-u[1], u[0]]) * bend * h


def draw_scenery(cv, t):
    p = skia.Paint()
    p.setShader(lin_grad((0, 0), (0, 1150), [hx("#14223f"), hx("#5a4a7a"), hx("#f08a5a")], [0, 0.55, 1]))
    cv.drawRect(skia.Rect.MakeLTRB(-300, -300, W + 300, 1250), p)
    look.bloom(cv, 210, 930, 120, hx("#ffcf8a"), a=0.55)
    cv.drawCircle(210, 930, 62, paint(hx("#ffe2b0"), a=0.95))
    look.mountains(cv, 1060, layers=3, offset=ride_dist(t) * 0.3, seed=11)
    g = skia.Paint()
    g.setShader(lin_grad((0, GROUND - 10), (0, 1700), [hx("#2c3040"), hx("#161a24"), hx("#0b0e14")]))
    cv.drawRect(skia.Rect.MakeLTRB(-300, GROUND - 6, W + 300, 1900), g)
    off = ride_dist(t) % 160
    for i in range(-2, 10):
        x = i * 160 - off
        cv.drawLine(x, GROUND + 60, x + 80, GROUND + 60, paint(hx("#c9c2a0"), a=0.5, stroke=6))
    cv.drawLine(-300, GROUND - 4, W + 300, GROUND - 4, paint(hx("#ffb07a"), a=0.35, stroke=3))


def bike_wheel(cv, c, ang, a=1.0):
    cv.drawCircle(c[0], c[1], WR_H, paint(hx("#0c0f15"), a=a, stroke=22))
    cv.drawCircle(c[0], c[1], WR_H - 14, paint(hx("#3a4252"), a=a, stroke=5))
    for j in range(16):
        th = ang + j * TAU / 16
        cv.drawLine(c[0], c[1], c[0] + (WR_H - 16) * math.cos(th), c[1] + (WR_H - 16) * math.sin(th),
                    paint(hx("#5a6377"), a=0.7 * a, stroke=2))
    cv.drawCircle(c[0], c[1], 14, paint(hx("#5a6377"), a=a))
    cv.drawCircle(c[0], c[1], WR_H + 11, paint(hx("#ff9a5a"), a=0.25 * a, stroke=2))


def draw_bike(cv, t, hl_der):
    ang = ride_dist(t) / WR_H
    look.soft_shadow(cv, 545, GROUND + 4, 820, 26, a=0.6)
    bike_wheel(cv, RW, ang)
    bike_wheel(cv, FW, ang)
    fc = hx("#1f4c74")
    for p, q in ((RW, BB), (RW, SEAT + [10, 40]), (BB, SEAT + [10, 40]), (SEAT + [10, 40], HEAD),
                 (BB, HEAD + [-10, 50]), (HEAD + [-10, 50], FW), (HEAD, BAR + [-20, 10])):
        cv.drawLine(*p, *q, paint(fc, stroke=17, cap=skia.Paint.kRound_Cap))
        cv.drawLine(*p, *q, paint(hx("#ffb07a"), a=0.35, stroke=3))
    cv.drawLine(SEAT[0] - 40, SEAT[1] + 2, SEAT[0] + 40, SEAT[1] - 2, paint(hx("#0b0e14"), stroke=14,
                                                                               cap=skia.Paint.kRound_Cap))
    cv.drawLine(BAR[0] - 30, BAR[1], BAR[0] + 30, BAR[1] + 20, paint(hx("#0b0e14"), stroke=12,
                                                                     cap=skia.Paint.kRound_Cap))
    # drivetrain: cassette, chainring, chain, derailleur
    ca = crank_ang(t)
    cv.drawCircle(BB[0], BB[1], 58, paint(hx("#8d97ab"), stroke=8))
    cv.drawCircle(RW[0], RW[1], 30, paint(hx("#8d97ab"), stroke=7))
    der = RW + np.array([12.0, 58.0])
    cv.drawLine(RW[0], RW[1] - 30, BB[0], BB[1] - 58, paint(hx("#4b5566"), stroke=5))
    cv.drawLine(der[0], der[1] + 30, BB[0], BB[1] + 58, paint(hx("#4b5566"), stroke=5))
    cv.drawLine(RW[0] + 20, RW[1] + 10, der[0], der[1] - 10, paint(C_BODY, stroke=10))
    cv.drawCircle(der[0], der[1], 9, paint(hx("#9aa4b4")))
    cv.drawCircle(der[0] - 6, der[1] + 30, 9, paint(hx("#9aa4b4")))
    if hl_der > 0:
        cv.drawCircle(der[0], der[1] + 10, 46, paint(YEL, a=hl_der, stroke=4))
        cv.drawCircle(der[0], der[1] + 10, 46, paint(YEL, a=0.4 * hl_der, stroke=14, blur=8))
    # rider silhouette (no face)
    sil = hx("#0a0d14")
    rim = hx("#ff9a5a")
    for side, aa in ((-1, 0.75), (1, 1.0)):
        pa = ca + (0 if side > 0 else math.pi)
        pedal = BB + CRANK * np.array([math.cos(pa), math.sin(pa)])
        knee = ik(HIP, pedal, 255, 250, bend=-1)
        c = mix(sil, hx("#1a2030"), 0.0 if side > 0 else 0.4)
        for p, q, w in ((HIP, knee, 46), (knee, pedal, 36)):
            cv.drawLine(*p, *q, paint(c, a=aa, stroke=w, cap=skia.Paint.kRound_Cap))
            cv.drawLine(*p, *q, paint(rim, a=0.25 * aa, stroke=3))
        cv.drawLine(BB[0], BB[1], pedal[0], pedal[1], paint(hx("#5a6377"), stroke=9, cap=skia.Paint.kRound_Cap))
        cv.drawLine(pedal[0] - 22, pedal[1] + 6, pedal[0] + 26, pedal[1] + 6, paint(sil, stroke=16,
                                                                               cap=skia.Paint.kRound_Cap))
    torso = np.array([HIP + [-30, 10], HIP + [20, -30], SHOULDER + [10, -30], SHOULDER + [30, 20], HIP + [40, 30]])
    cv.drawPath(poly_path(torso), paint(sil))
    cv.drawPath(poly_path(torso), paint(rim, a=0.3, stroke=3))
    elbow = SHOULDER + np.array([90.0, 110.0])
    for p, q, w in ((SHOULDER + [10, 0], elbow, 30), (elbow, BAR + [0, -6], 26)):
        cv.drawLine(*p, *q, paint(sil, stroke=w, cap=skia.Paint.kRound_Cap))
    hd = SHOULDER + np.array([58.0, -62.0])
    cv.drawCircle(hd[0], hd[1], 44, paint(sil))
    helmet = np.array([hd + [-56, 6], hd + [-36, -40], hd + [10, -52], hd + [52, -24], hd + [50, -4]])
    cv.drawPath(poly_path(helmet), paint(hx("#c0392b")))
    cv.drawPath(poly_path(helmet), paint(rim, a=0.5, stroke=3))
    return der


def draw_hook(cv, t, k):
    if k <= 0:
        return
    zoom = ease(lin(t, T_WHAT - 0.15, T_DER + 0.6))
    cv.saveLayerAlpha(None, int(255 * k))
    cv.save()
    if zoom > 0:
        s = 1 + 5.0 * zoom
        tgt = RW + np.array([20.0, 30.0])
        cv.translate(SCR[0] * zoom + tgt[0] * (1 - zoom), SCR[1] * zoom + (tgt[1] + HOOK_DY) * (1 - zoom))
        cv.scale(s, s)
        cv.translate(-tgt[0], -tgt[1] - HOOK_DY)
    cv.save()
    cv.translate(0, HOOK_DY)
    cv.rotate(SLOPE, 540, 1000)
    draw_scenery(cv, t)
    hl = win(t, T_NEVER - 0.15, T_WHAT + 0.3, 0.3, 0.3)
    der = draw_bike(cv, t, hl)
    cv.restore()
    cv.restore()
    look.vignette(cv, 0.35)
    cv.restore()
    kk = k * (1 - zoom)
    shifter_inset(cv, t, kk * appear(t, 0.0, 0.3), 70, 1262, T_CLICK, h=150)
    pk = kk * win(t, T_CLIMBS - 0.15, T_NEVER - 0.1, 0.3, 0.3)
    if pk > 0:
        pill(cv, 380, 1337, "CHAIN CLIMBS A GEAR", font("inter_xb", 32), INK, border=CYAN, a=pk, dot=CYAN, tracking=2)
    nk = kk * win(t, T_TOUCH - 0.2, T_WHAT, 0.3, 0.3)
    if nk > 0:
        pill(cv, 380, 1337, "NEVER TOUCHES THE GEAR", font("inter_xb", 32), INK, border=RED, a=nk, dot=RED,
             tracking=2)
    # derailleur position on screen (after the slope rotation)
    th = math.radians(SLOPE)
    dx, dy = der[0] - 540, der[1] + 10 - 1000
    ds = (540 + dx * math.cos(th) - dy * math.sin(th), 1000 + HOOK_DY + dx * math.sin(th) + dy * math.cos(th))
    brand.label(cv, t, "DERAILLEUR", ds, (470, 1215), YEL, T_NEVER - 0.1, T_WHAT - 0.1)
    brand.stamp(cv, t, "WHAT LIFTS IT?", T_LIFTS - 0.15, dur=T_WHAT - T_LIFTS + 0.25, center=(540, 560))


# ================================================================== OUTRO cards
def draw_cards(cv, t):
    k = win(t, T_OUTRO - 0.1, T_END + 0.1, 0.35, 0.3) * (1 - current.ending_k(t))
    if k <= 0:
        return
    rows = [("CABLE", "PICKS THE COG", AMBER, T_OUTRO), ("COG", "GRABS THE CHAIN", GREEN, T_GRABS - 0.35)]
    f1, f2 = font("inter_blk", 46), font("inter_xb", 36)
    for i, (a_, b_, c, t0) in enumerate(rows):
        kk = k * eback(lin(t, t0 - 0.1, t0 + 0.35))
        if kk <= 0:
            continue
        y = 560 + 150 * i
        rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(110, y, 860, 116), 22, 22)
        cv.drawRRect(rr, paint(hx("#0b111c"), a=0.95 * clamp(kk)))
        cv.drawRRect(rr, paint(c, a=clamp(kk), stroke=3.5))
        draw_text(cv, a_, 150, y + 76, f1, c, a=clamp(kk), tracking=3)
        draw_text(cv, b_, 930, y + 74, f2, INK, a=clamp(kk), align="right", tracking=1.5)


# ================================================================== header + draw
def draw_header(cv, t):
    k = win(t, T_HOOK_OUT + 0.2, T_END, 0.3, 0.3)
    if k <= 0:
        return
    sec = [(0, "MID CLIMB", RED), (T_WHAT, "THE REAR DERAILLEUR", CYAN), (T_PROB, "THE PROBLEM", YEL),
           (T_PARTS, "FROM BEHIND", CYAN), (T_HOW, "ONE CLICK", AMBER), (T_RE, "WHAT IF...", YEL),
           (T_KEY, "THE SHIFT", RED), (T_SLACK, "SHIFTING DOWN", CYAN), (T_OUTRO, "WHO DOES WHAT", YEL)]
    txt, c = sec[0][1], sec[0][2]
    for ts, s, cc in sec:
        if t >= ts - 0.1:
            txt, c = s, cc
    brand.status_pill(cv, k, txt, c)


def draw(cv, t):
    draw_hook(cv, t, win(t, S_HOOK[0], S_HOOK[1], 0.0, 0.5))
    draw_side(cv, t, win(t, S_SIDE[0], S_SIDE[1], 0.5, 0.4))
    draw_rear(cv, t, win(t, S_REAR[0], S_REAR[1], 0.3, 0.4))
    draw_key(cv, t, win(t, S_KEYV[0], S_KEYV[1], 0.3, 0.4))
    draw_side2(cv, t, win(t, S_SIDE2[0], S_SIDE2[1], 0.4, 0.3))
    # rear-view inset while the spring pulls it back out
    ik = win(t, T_SLACK + 0.2, T_SMALLER + 0.8, 0.3, 0.4) * (1 - current.ending_k(t))
    inset(cv, t, ik, g_pos(t), chain_idx(t))
    # shifter click in the how and slack beats
    shifter_inset(cv, t, win(t, T_HOW - 0.2, T_RE - 0.1, 0.3, 0.3), 70, 1000, T_CLICK2, h=160)
    shifter_inset(cv, t, win(t, T_SLACK - 0.1, T_SPRING2 + 0.2, 0.3, 0.3), 70, 470, T_SLACK + 0.15)
    draw_cards(cv, t)
    draw_header(cv, t)
    na = win(t, T_HOW, T_OUTRO, 0.3, 0.3) * (1 - win(t, T_SLACK + 0.2, T_SMALLER + 0.8, 0.3, 0.4))
    brand.note(cv, "ANIMATION SLOWED", 0.9 * na * (0 if T_HOW - 0.2 < t < T_RE else 1))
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


def _chain(dur, rate=26.0, seed=2):
    """Chain running over cogs: soft whir + a roller tick train."""
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    tt = np.arange(n) / SR
    x = 0.35 * _hp(_lp(rng.standard_normal(n), 2500), 300)
    ph = (tt * rate) % 1.0
    clicks = np.exp(-ph * 60) * (0.6 + 0.4 * rng.random(n))
    x += 0.8 * _hp(clicks * rng.standard_normal(n), 1500)
    env = np.minimum(1, tt / 0.3) * np.minimum(1, (dur - tt) / 0.6)
    return _norm(x * env, 0.5)


def _clack(seed=4):
    """Chain landing on a cog: two metallic clicks with a short ring."""
    rng = np.random.default_rng(seed)
    n = int(0.45 * SR)
    tt = np.arange(n) / SR
    x = np.zeros(n)
    for t0, g in ((0.0, 1.0), (0.055, 0.7)):
        m = tt >= t0
        u = tt[m] - t0
        x[m] += g * (_hp(rng.standard_normal(m.sum()), 2000) * np.exp(-u * 90)
                     + 0.4 * np.sin(TAU * 3100 * u) * np.exp(-u * 30) + 0.25 * np.sin(TAU * 4700 * u) * np.exp(-u * 40))
    return _norm(x, 0.8)


def _freewheel(dur, rate=9.0, seed=9):
    """Freewheel ticking (hook ambience)."""
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    tt = np.arange(n) / SR
    ph = (tt * rate) % 1.0
    x = _hp(np.exp(-ph * 120) * rng.standard_normal(n), 2500)
    x += 0.15 * _lp(rng.standard_normal(n), 400)     # tyre on road
    env = np.minimum(1, tt / 0.1) * np.minimum(1, (dur - tt) / 0.8)
    return _norm(x * env, 0.5)


def _make_sfx():
    import soundfile as sf
    os.makedirs(SFX_DIR, exist_ok=True)
    clips = {
        "roll": _freewheel(T_DER + 0.8),
        "chain": _chain(T_END + 1.0 - T_DER),
        "clack": _clack(),
    }
    for name, x in clips.items():
        sf.write(os.path.join(SFX_DIR, f"{name}.wav"), x, SR)


BEAT_ANCHOR = T_SNAG
MUSIC_START = T_WHAT


def sound():
    _make_sfx()
    sfx = [(0.0, "roll", 0.35), (T_CLICK - 0.05, "tick", 0.45), (T_CLIMBS + 0.1, "clack", 0.35),
           (T_NEVER - 0.1, "tick", 0.25), (T_LIFTS - 0.15, "whoosh_big", 0.35), (T_LIFTS + 0.1, "impact", 0.3),
           (T_WHAT - 0.1, "whoosh_down", 0.3), (T_DER, "chain", 0.22),
           (T_DIFF - 0.05, "tick", 0.2), (T_MORE - 0.1, "impact", 0.25),
           (T_PARTS - 0.15, "whoosh_up", 0.3), (T_DERP - 0.1, "clunk", 0.25), (T_CABLE - 0.05, "tick", 0.25),
           (T_SPRING - 0.05, "tick", 0.25), (T_CAGE - 0.05, "clunk", 0.25),
           (T_CLICK2 - 0.05, "tick", 0.45), (T_SLIDES + 0.3, "clunk", 0.3),
           (T_CLIMB - 0.1, "impact", 0.25), (T_KEY - 0.15, "whoosh_down", 0.3),
           (T_SNAG - 0.05, "clack", 0.45), (T_TURNS + 0.3, "clack", 0.35), (T_KEEP - 0.1, "impact", 0.35),
           (T_SLACK - 0.1, "whoosh_up", 0.25), (T_SLACK + 0.1, "tick", 0.45)]
    for i in range(3):
        sfx.append((T_DROPS - 0.05 + 0.45 * i, "clack", 0.3))
    sfx.append((T_SWINGS - 0.05, "clunk", 0.25))
    return {"build": (T_RE, T_SNAG), "drop": (T_SNAG, T_OUTRO - 0.05), "sfx": sfx, "music_gain": 0.55}
