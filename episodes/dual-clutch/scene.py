"""How a dual-clutch transmission actually works: visuals + sound plan. Cues tied to narration words via F(line, word).

Scenes
  HOOK    (hook, what)   NIGHT RACE TRACK, side-on tracking shot of a generic car (no badges): light poles and kerbs
                         stream past. Steering-wheel paddle inset: the + paddle clicks, the gear digit jumps 3 -> 4,
                         later 4 -> 5. A live PUSH trace: dual clutch (red, solid) steps down at each shift but never
                         touches zero; ghost MANUAL trace (dashed) drops to zero. Chips SHIFT 0.04-0.15 S / BLINK
                         0.1-0.4 S. On "how" the body x-rays (gearbox glows), SO HOW? stamp; "what" dives into it.
  GAP     (problem)      Big PUSH graph for a manual shift drawn as it is narrated: clutch open (push falls to zero),
                         change gear, clutch closed (push back): red gap, THE GAP stamp.
  BOX     (parts..outro) 3/4 oblique gear train (gear faces true shape, shafts recede up-right along z):
                           engine stub -> odd clutch disc | engine plate | even clutch disc (dry, side by side)
                           inner solid shaft (odd: 3rd, 1st), outer hollow shaft around it (even: 2nd, 4th)
                           one output shaft below with free gears + two sliding collars (A: 2/4, B: 3/1)
                         Module 6, centre distance 90 (research.md): 1st 10:20, 2nd 13:17, 3rd 15:15, 4th 17:13.
                         Shaft speeds from the model below (clutch slip at launch, collar locks, clutch swap with the
                         engine speed falling to the even shaft's speed). Red power path follows whichever clutch
                         carries torque; it cross-fades between halves at the shift with no gap.
Colours: odd half CYAN, even half VIOLET, power path RED, preselected / waiting YEL, downshift swap AMBER.
Audio: engine note whose pitch follows the model's engine speed (instant drops at shifts, never silent), synthesized
here (ElevenLabs paused).
"""
import math
import os

import numpy as np
import skia

from ev import brand, current, look
from ev.current import tl
from ev.gfx import *
from ev.parts import rev, resample

F, L = tl.find, tl.line
T_TOTAL = tl.total
T_END, T_TOPIC = current.t_end, current.t_topic
T_HOOK_OUT = current.hook_out
TAU = 2 * math.pi

# ================================================================== cue times
T_PULL = F("hook", "pull")
T_NEXTH = F("hook", "next")
T_LANDS = F("hook", "lands")
T_BLINK = F("hook", "blink.")
T_HOWH = F("hook", "how")
T_FAST = F("hook", "fast?")
T_WHAT = L("what")["start"]
T_DUALW = F("what", "dual")
T_PROB = L("problem")["start"]
T_MANUAL = F("problem", "manual,")
T_CUTS = F("problem", "cuts")
T_OPEN_P = F("problem", "open,")
T_CHANGE = F("problem", "change")
T_CLOSED_P = F("problem", "closed.")
T_MOMENT = F("problem", "moment,")
T_PUSHING = F("problem", "pushing.")
T_PARTS = L("parts")["start"]
T_TWO = F("parts", "two")
T_INPUT = F("parts", "input")
T_INSIDE = F("parts", "inside")
T_ODD = F("parts", "odd")
T_EVEN = F("parts", "even")
T_EACH = F("parts", "each")
T_OWN = F("parts", "own")
T_HOW = L("how")["start"]
T_FIRST = F("how", "first,")
T_CLOSED = F("how", "closed")
T_DRIVES = F("how", "drives")
T_EVENC = F("how", "even")
T_OPEN = F("how", "open,")
T_SPINS = F("how", "spins")
T_RE = L("rehook")["start"]
T_IDLE = F("rehook", "idle")
T_KEY = L("key")["start"]
T_READY = F("key", "ready.")
T_SECOND = F("key", "second")
T_LOCKED = F("key", "locked")
T_SHIFTW = F("key", "shift,")
T_LETS = F("key", "lets")
T_GRABS = F("key", "grabs,")
T_SAME = F("key", "same")
T_POWER = F("key", "power")
T_NEVER = F("key", "never")
T_NEXT = L("next")["start"]
T_LINES = F("next", "lines")
T_THIRD = F("next", "third.")
T_BRAKES = F("next", "brakes")
T_DOWN = F("next", "downshift,")
T_SWAP = F("next", "swap")
T_FIRSTN = F("next", "first.")
T_LONGER = F("next", "longer.")
T_OUTRO = L("outro")["start"]
T_HDRIVES = F("outro", "drives,")
T_GETS = F("outro", "gets")

S_HOOK = (0.0, T_PROB + 0.3)
S_GAP = (T_PROB - 0.4, T_PARTS + 0.5)
S_BOX = (T_PARTS - 0.2, T_END + 0.8)


def appear(t, t0, d=0.35):
    return eout(lin(t, t0 - 0.12, t0 + d))


VIOLET = hx("#b48cff")
C_GEAR = hx("#aeb9ca")
C_OUTG = hx("#c2cbd8")
C_TYRE = hx("#16191f")

# ================================================================== gear train (model units, module 6)
CD = 90.0
GW = 28.0
GEARS = {   # gear: (z, input teeth, output teeth, half)
    "2": (10.0, 13, 17, "even"),
    "4": (110.0, 17, 13, "even"),
    "3": (210.0, 15, 15, "odd"),
    "1": (320.0, 10, 20, "odd"),
}
for _g, (_z, _ni, _no, _h) in GEARS.items():
    assert _ni + _no == 30          # 6 * (ni + no) / 2 = 90 = centre distance
RATIO = {g: no / ni for g, (z, ni, no, h) in GEARS.items()}
R_IN = {g: 3.0 * ni for g, (z, ni, no, h) in GEARS.items()}
R_OUT = {g: 3.0 * no for g, (z, ni, no, h) in GEARS.items()}

Z_K1, Z_PLATE, Z_K2 = -128.0, -100.0, -72.0      # odd disc | engine plate | even disc
R_DISC, R_PLATE = 60.0, 66.0
GAP_OPEN = 9.0
Z_ENG0, Z_ENG1 = -200.0, -140.0
Z_ODD0, Z_ODD1 = -128.0, 372.0                   # inner solid shaft
Z_EVN0, Z_EVN1 = -72.0, 150.0                    # outer hollow shaft
R_ODD, R_EVN = 8.0, 16.0
Z_OUT0, Z_OUT1 = -20.0, 470.0
R_OUTSH = 10.0
# collars on the output shaft (z of the centre); width 24
ZA_HOME, ZA_2 = 60.0, 10.0 + 14.0 + 13.0
ZB_HOME, ZB_1, ZB_3 = 265.0, 320.0 - 14.0 - 13.0, 210.0 + 14.0 + 13.0

# ------------------------------------------------------------------ speeds (visual rev/s, slowed)
T_A_LOCK = T_OPEN + 0.25            # collar A quietly slides onto 2nd while the even clutch is open
T_SH0, T_SH1 = T_LETS - 0.05, T_GRABS + 0.35    # clutch swap window
T_B3 = T_THIRD - 0.2                # collar B moves 1st -> 3rd
T_B1 = T_SWAP                       # collar B swaps back 3rd -> 1st (downshift)
IDLE = 0.30

WO_KEYS = [(0.0, 0.0), (T_CLOSED, 0.0), (T_RE, 0.22), (T_SH1, 0.27), (T_BRAKES, 0.31), (T_LONGER, 0.20),
           (T_TOTAL + 1, 0.20)]


def w_out(t):
    if t < T_CLOSED:
        return 0.0
    return float(np.interp(t, [k[0] for k in WO_KEYS], [k[1] for k in WO_KEYS]))


def k_odd(t):
    """Torque share of the odd clutch (1 = closed)."""
    return clamp(ease(lin(t, T_CLOSED - 0.15, T_CLOSED + 0.45))) * (1 - clamp(ease(lin(t, T_SH0, T_SH1))))


def k_even(t):
    return clamp(ease(lin(t, T_SH0, T_SH1)))


def gap_odd(t):
    return GAP_OPEN * (1 - k_odd(t))


def gap_even(t):
    return GAP_OPEN * (1 - k_even(t))


def za(t):
    return smooth(t, [(0, ZA_HOME), (T_A_LOCK - 0.3, ZA_HOME), (T_A_LOCK + 0.15, ZA_2), (T_TOTAL + 1, ZA_2)])


def zb(t):
    return smooth(t, [(0, ZB_HOME), (T_FIRST - 0.1, ZB_HOME), (T_FIRST + 0.45, ZB_1), (T_B3 - 0.05, ZB_1),
                      (T_B3 + 0.55, ZB_3), (T_B1 - 0.05, ZB_3), (T_B1 + 0.75, ZB_1), (T_TOTAL + 1, ZB_1)])


def odd_gear(t):
    """Which odd gear collar B holds (blend 0..1 toward 3rd)."""
    return clamp((ZB_1 - zb(t)) / (ZB_1 - ZB_3))


def w_odd_shaft(t):
    wo = w_out(t)
    locked = clamp((zb(t) - ZB_HOME) / (ZB_1 - ZB_HOME)) if t < T_B3 - 0.05 else 1.0
    g = odd_gear(t)
    r = RATIO["1"] * (1 - g) + RATIO["3"] * g
    return wo * r * locked


def w_even_shaft(t):
    lk = clamp((ZA_HOME - za(t)) / (ZA_HOME - ZA_2))
    return w_out(t) * RATIO["2"] * lk


def w_engine(t):
    """Engine: idle until the odd clutch has pulled the car up to speed (launch slip), then tied to the driving
    shaft; during the swap it is pulled down to the even shaft's speed (both clutches share the torque)."""
    s = clamp(ease(lin(t, T_SH0, T_SH1)))
    w1 = max(IDLE, w_odd_shaft(t)) if t < T_SH1 else 0.0
    w2 = max(IDLE, w_even_shaft(t))
    if t < T_SH0:
        return w1
    return w1 * (1 - s) + w2 * s


def _series():
    dt = 1.0 / 600
    ts = np.arange(0, T_TOTAL + 1.0, dt)
    out = {}
    for nm, fn in (("eng", w_engine), ("odd", w_odd_shaft), ("even", w_even_shaft), ("out", w_out)):
        w = np.array([fn(x) for x in ts])
        out[nm] = np.concatenate([[0.0], np.cumsum(w[:-1]) * dt]) * TAU
    return ts, out


_TS, _TH = _series()


def th(name, t):
    return float(np.interp(t, _TS, _TH[name]))


def mesh_out(phi_in, n_in, n_out):
    """Angle of the lower (output) gear meshing with an upper (input) gear: contact at the upper's +90°."""
    return -math.pi / 2 + math.pi / n_out - (phi_in - math.pi / 2) * n_in / n_out


def check_physics():
    bad = []
    if w_out(T_CLOSED - 0.2) != 0:
        bad.append("car moves before a clutch closes")
    if za(T_SH0) > ZA_2 + 0.5:
        bad.append("swap before 2nd is preselected")
    if zb(T_SH0) < ZB_1 - 0.5:
        bad.append("odd collar left 1st before the odd clutch let go")
    if k_odd(T_B3) > 0.01:
        bad.append("odd collar moves while the odd clutch carries torque")
    if abs(k_odd(T_SAME) + k_even(T_SAME) - 1) > 1e-6:
        bad.append("torque share does not add up during the swap")
    # after the swap the engine must turn with the even shaft (2nd gear), no slip
    tt = T_SH1 + 0.5
    if abs(w_engine(tt) - max(IDLE, w_even_shaft(tt))) > 1e-6:
        bad.append("engine not tied to 2nd after the swap")
    return bad


assert not check_physics(), check_physics()

# ================================================================== camera (ortho 3/4, auto-framed)
YAW, PITCH = 47.0, 33.0
BOX = (80.0, 545.0, 945.0, 1185.0)       # screen box the gear train is fitted into


def _frame():
    p1 = Proj(0.0, 0.0, 1.0, yaw=YAW, pitch=PITCH)
    pts = []
    for z in np.linspace(Z_ENG0, Z_OUT1, 30):
        for a_ in np.linspace(0, TAU, 16, endpoint=False):
            for Y, r in ((0.0, 66.0 if z < -60 else 52.0), (CD, 60.0)):
                pts.append(p1(r * math.cos(a_), Y + r * math.sin(a_), z))
    pts = np.array(pts)
    lo, hi = pts.min(0), pts.max(0)
    s = min((BOX[2] - BOX[0]) / (hi[0] - lo[0]), (BOX[3] - BOX[1]) / (hi[1] - lo[1]))
    cx, cy = (lo + hi) / 2
    return s, (BOX[0] + BOX[2]) / 2 - s * cx, (BOX[1] + BOX[3]) / 2 - s * cy


CAM_S, CAM_OX, CAM_OY = _frame()


def cam(t):
    k = ease(lin(t, T_PARTS - 0.3, T_PARTS + 0.9))
    f = 0.85 + 0.15 * k
    cx, cy = (BOX[0] + BOX[2]) / 2, (BOX[1] + BOX[3]) / 2
    ox, oy, sc = cx + (CAM_OX - cx) * f, cy + (CAM_OY - cy) * f, CAM_S * f
    Z, C, T = 1.25, (460.0, 810.0), (505.0, 850.0)     # measured from the stills: fill the frame
    return Proj(T[0] + Z * (ox - C[0]), T[1] + Z * (oy - C[1]), sc * Z, yaw=YAW, pitch=PITCH)


# ================================================================== drawing helpers
def gear_prof(cx, cy, R, N, ang, h=6.6):
    p = TAU / N
    pts = []
    for k in range(N):
        a = ang + k * p
        for da, r in ((-0.5, R - h * 0.55), (-0.3, R - h * 0.55), (-0.17, R + h * 0.45), (0.17, R + h * 0.45),
                      (0.3, R - h * 0.55)):
            pts.append((cx + r * math.cos(a + da * p), cy + r * math.sin(a + da * p)))
    return np.array(pts)


def draw_gear(cv, pj, cx, cy, z, R, N, ang, base, rim=None, glow=0.0, w=GW, alpha=1.0):
    extrude(cv, pj, gear_prof(cx, cy, R, N, ang), z - w / 2, z + w / 2, base, rim=rim, rim_w=2.2, rim_glow=glow,
            alpha=alpha)
    c = pj(cx, cy, z - w / 2)
    cv.drawCircle(c[0], c[1], (R - 10) * pj.s, paint(shade(base, 0.55), a=0.55 * alpha, stroke=2.0 * pj.s))
    for k in range(3):
        a = ang + k * TAU / 3
        p0 = pj(cx + 14 * math.cos(a), cy + 14 * math.sin(a), z - w / 2)
        p1 = pj(cx + (R - 13) * math.cos(a), cy + (R - 13) * math.sin(a), z - w / 2)
        cv.drawLine(*p0, *p1, paint(shade(base, 0.6), a=0.6 * alpha, stroke=3.0 * pj.s))


def disc_prof(R, n=48):
    return np.array([(R * math.cos(a), R * math.sin(a)) for a in np.linspace(0, TAU, n, endpoint=False)])


def draw_disc(cv, pj, z, R, ang, base, rim, glow, w=8.0, alpha=1.0, friction=False):
    extrude(cv, pj, disc_prof(R), z - w / 2, z + w / 2, base, rim=rim, rim_w=2.4, rim_glow=glow, alpha=alpha)
    c = pj(0, 0, z - w / 2)
    if friction:     # friction ring + rivets so rotation reads
        cv.drawCircle(c[0], c[1], (R - 9) * pj.s, paint(shade(base, 0.5), a=0.8 * alpha, stroke=9 * pj.s))
        for k in range(8):
            a = ang + k * TAU / 8
            p = pj((R - 28) * math.cos(a), (R - 28) * math.sin(a), z - w / 2)
            cv.drawCircle(p[0], p[1], 3.2 * pj.s, paint(shade(base, 0.35), a=alpha))
    else:
        for k in range(6):
            a = ang + k * TAU / 6
            p0 = pj(20 * math.cos(a), 20 * math.sin(a), z - w / 2)
            p1 = pj((R - 8) * math.cos(a), (R - 8) * math.sin(a), z - w / 2)
            cv.drawLine(*p0, *p1, paint(shade(base, 0.55), a=0.7 * alpha, stroke=3 * pj.s))


def shaft(cv, pj, Y, z0, z1, r, base, alpha=1.0, edge=None, glow=0.0):
    rev(cv, pj, "z", (0.0, Y), [z0, z1], [r, r], base, alpha=alpha, n=28, edge=edge, glow=glow)


def stripe(cv, pj, Y, z0, z1, r, ang, c, a=0.8):
    vis = -math.sin(ang)          # visible half faces the viewer (up on screen)
    if vis < 0.05:
        return
    x = r * math.cos(ang)
    y = Y + r * math.sin(ang)
    P = pj(np.array([x, x]), np.array([y, y]), np.array([z0, z1]))
    cv.drawLine(*P[0], *P[1], paint(c, a=a * vis, stroke=2.6 * pj.s))


HALF_C = {"odd": CYAN, "even": VIOLET}


# ================================================================== the gearbox
def box_hl(t):
    """Highlight strengths used by the gearbox and labels."""
    return {
        "halves": win(t, T_TWO - 0.1, T_INPUT + 0.3, 0.25, 0.4) + appear(t, T_ODD, 0.4) * 0.0,
        "shafts": win(t, T_INPUT - 0.1, T_ODD - 0.1, 0.25, 0.3),
        "xray": win(t, T_INSIDE - 0.15, T_ODD + 0.2, 0.3, 0.4),
        "odd": clamp(appear(t, T_ODD - 0.05, 0.4)),
        "even": clamp(appear(t, T_EVEN - 0.05, 0.4)),
        "clutch": win(t, T_OWN - 0.3, T_HOW + 0.4, 0.25, 0.4),
        "pre": win(t, T_SECOND - 0.1, T_SHIFTW + 0.2, 0.25, 0.4),
        "wait3": win(t, T_THIRD - 0.1, T_BRAKES + 0.2, 0.25, 0.3),
        "swap": win(t, T_SWAP - 0.15, T_LONGER + 0.4, 0.25, 0.4),
        "o_drive": win(t, T_HDRIVES - 0.4, T_END + 0.6, 0.3, 0.3),
        "o_ready": win(t, T_GETS - 0.2, T_END + 0.6, 0.3, 0.3),
    }


def draw_gearbox(cv, t, a):
    if a <= 0:
        return None
    pj = cam(t)
    h = box_hl(t)
    kE = 1 - current.ending_k(t)
    a *= kE
    if a <= 0:
        return pj
    th_e, th_o, th_v, th_out = th("eng", t), th("odd", t), th("even", t), th("out", t)
    ko, kv = k_odd(t), k_even(t)
    col_in = clamp(h["odd"])
    col_ev = clamp(h["even"])
    tint_half = clamp(h["halves"])

    def half_rim(half):
        on = col_in if half == "odd" else col_ev
        on = max(on, tint_half)
        c = HALF_C[half]
        if half == "odd" and h["wait3"] > 0.02:
            c = mix(c, YEL, h["wait3"])
        if half == "odd" and h["swap"] > 0.02:
            c = mix(c, AMBER, h["swap"])
        if half == "odd" and h["o_ready"] > 0.02:
            c = mix(c, YEL, h["o_ready"])
        if half == "even" and h["o_drive"] > 0.02:
            c = mix(c, RED, h["o_drive"])
        return (c if on > 0.02 else None), 0.35 * on

    items = []
    # ---- shafts
    items.append((Z_ENG1 + 40, lambda cv: shaft(cv, pj, 0.0, Z_ENG0, Z_PLATE, 12.0, STEEL)))
    hs = h["shafts"]
    xr = h["xray"]

    def inner(cv):
        e = mix(CYAN, YEL, hs) if (col_in > 0.02 or hs > 0.02) else None
        shaft(cv, pj, 0.0, Z_ODD0, Z_ODD1, R_ODD, mix(STEEL, CYAN, 0.25 * col_in), edge=e, glow=0.6 * hs)
        stripe(cv, pj, 0.0, Z_EVN1 + 6, Z_ODD1 - 4, R_ODD, th_o, YEL)
    items.append((Z_ODD1 - 1, inner))

    def outer(cv):
        al = 1.0 - 0.72 * xr
        e = mix(VIOLET, YEL, hs) if (col_ev > 0.02 or hs > 0.02) else None
        shaft(cv, pj, 0.0, Z_EVN0, Z_EVN1, R_EVN, mix(STEEL_D, VIOLET, 0.3 * col_ev), alpha=al, edge=e, glow=0.6 * hs)
        stripe(cv, pj, 0.0, Z_EVN0 + 6, Z_EVN1 - 4, R_EVN, th_v, YEL, a=0.8 * al)
    items.append((Z_EVN1 - 40, outer))     # drawn after the inner (nearer in z), so it covers it

    def outsh(cv):
        shaft(cv, pj, CD, Z_OUT0, Z_OUT1, R_OUTSH, STEEL)
        stripe(cv, pj, CD, 380, Z_OUT1 - 4, R_OUTSH, th_out, YEL)
    items.append((Z_OUT1 + 5, outsh))

    # ---- clutches: odd disc | engine plate | even disc
    g_o, g_v = gap_odd(t), gap_even(t)
    hc = h["clutch"]

    def plate(cv):
        draw_disc(cv, pj, Z_PLATE, R_PLATE, th_e, hx("#6d7687"), rim=hx("#9aa4b5"), glow=0.0, w=14.0)
    items.append((Z_PLATE, plate))

    def disc_o(cv):
        rim = CYAN if col_in > 0.02 or hc > 0.02 else None
        if ko > 0.05:
            rim = mix(CYAN, RED, ko)
        th_disc = th_o if ko < 0.98 else th_e
        draw_disc(cv, pj, Z_K1 - g_o, R_DISC, th_disc, mix(hx("#2b5d78"), hx("#7a3030"), 0.6 * ko), rim=rim,
                  glow=max(0.5 * hc, 0.5 * ko), friction=True)
    items.append((Z_K1 - g_o, disc_o))

    def disc_v(cv):
        rim = VIOLET if col_ev > 0.02 or hc > 0.02 else None
        if kv > 0.05:
            rim = mix(VIOLET, RED, kv)
        draw_disc(cv, pj, Z_K2 + g_v, R_DISC, th_v, mix(hx("#4f3b78"), hx("#7a3030"), 0.6 * kv), rim=rim,
                  glow=max(0.5 * hc, 0.5 * kv), friction=True)
    items.append((Z_K2 + g_v, disc_v))

    # ---- gear pairs
    for g, (z, ni, no, half) in GEARS.items():
        ang_in = th_o if half == "odd" else th_v
        ang_in = ang_in + 0.2 * (int(g) % 2)
        ang_out = mesh_out(ang_in, ni, no)
        rim, glow = half_rim(half)
        rim_o, glow_o = rim, glow
        if g == "2" and h["pre"] > 0.02:
            rim_o, glow_o = YEL, h["pre"]
        if g == "3" and h["wait3"] > 0.02:
            rim_o, glow_o = YEL, h["wait3"]
        if g == "1" and h["swap"] > 0.02:
            rim_o, glow_o = AMBER, h["swap"]
        drive = (ko if half == "odd" else kv)
        sel = (g == "1" and odd_gear(t) < 0.5) or (g == "3" and odd_gear(t) >= 0.5) or g == "2"
        if drive > 0.05 and sel and h["pre"] < 0.5:
            rim_o, glow_o = mix(rim_o or C_OUTG, RED, drive), max(glow_o, 0.5 * drive)
            rim = mix(rim or C_GEAR, RED, drive)
        base_in = mix(C_GEAR, HALF_C[half], 0.18 * (col_in if half == "odd" else col_ev))
        items.append((z + 0.3, lambda cv, z=z, ni=ni, ang_in=ang_in, base_in=base_in, rim=rim, glow=glow:
                      draw_gear(cv, pj, 0.0, 0.0, z, 3.0 * ni, ni, ang_in, base_in, rim=rim, glow=glow)))
        items.append((z, lambda cv, z=z, no=no, ang_out=ang_out, rim_o=rim_o, glow_o=glow_o:
                      draw_gear(cv, pj, 0.0, CD, z, 3.0 * no, no, ang_out, C_OUTG, rim=rim_o, glow=glow_o)))
        # dog teeth on the face toward the collar
        zf = z + GW / 2 if g in ("2", "3") else z - GW / 2
        zd0, zd1 = (zf, zf + 7) if g in ("2", "3") else (zf - 7, zf)
        items.append(((zd0 + zd1) / 2, lambda cv, zd0=zd0, zd1=zd1, no=no, ang_out=ang_out:
                      extrude(cv, pj, gear_prof(0.0, CD, 22.0, 12, ang_out, h=4.0), zd0, zd1, shade(C_OUTG, 0.85),
                              rim=None)))

    # ---- collars (splined to the output shaft)
    def collar(cv, zc, c, hl):
        rev(cv, pj, "z", (0.0, CD), [zc - 12, zc - 5, zc - 5, zc + 5, zc + 5, zc + 12], [26, 26, 21, 21, 26, 26],
            hx("#8fa0b8"), n=48, edge=c, edge_w=1.6 + 1.4 * hl, glow=hl * 0.8)
        for k in range(10):
            a_ = th_out + TAU * k / 10
            p0 = pj(22 * math.cos(a_), CD + 22 * math.sin(a_), zc - 12)
            p1 = pj(26 * math.cos(a_), CD + 26 * math.sin(a_), zc - 12)
            cv.drawLine(*p0, *p1, paint(hx("#55627a"), stroke=2 * pj.s))

    zA, zB = za(t), zb(t)
    hA = clamp(h["pre"] + win(t, T_A_LOCK - 0.4, T_A_LOCK + 0.6, 0.15, 0.3) * 0.6)
    hB = clamp(win(t, T_FIRST - 0.2, T_CLOSED + 0.3, 0.2, 0.3) + h["wait3"] + h["swap"])
    cA = mix(mix(hx("#55627a"), VIOLET, col_ev), YEL, h["pre"])
    cB = mix(mix(mix(hx("#55627a"), CYAN, col_in), YEL, h["wait3"]), AMBER, h["swap"])
    items.append((zA, lambda cv: collar(cv, zA, cA, hA)))
    items.append((zB, lambda cv: collar(cv, zB, cB, hB)))

    # ---- engine stub block
    def engine(cv):
        rev(cv, pj, "z", (0.0, 0.0), [Z_ENG0 - 24, Z_ENG0], [30, 30], hx("#3b4352"), n=40, edge=MUTED, edge_w=1.6)
    items.append((Z_ENG0 - 15, engine))

    cv.saveLayerAlpha(None, int(255 * clamp(a)))
    for _, fn in sorted(items, key=lambda x: -x[0]):
        fn(cv)
    # ---- power paths (red), one per half, weighted by each clutch's torque share
    for half, k in (("odd", ko), ("even", kv)):
        if k <= 0.02:
            continue
        if half == "odd":
            g = "1" if odd_gear(t) < 0.5 else "3"
            zc = Z_K1
        else:
            g = "2"
            zc = Z_K2
        zg = GEARS[g][0]
        path = np.array([pj(0, 0, Z_ENG0), pj(0, 0, Z_PLATE), pj(0, -R_DISC * 0.6, Z_PLATE), pj(0, -R_DISC * 0.6, zc),
                         pj(0, 0, zc), pj(0, 0, zg), pj(0, CD, zg), pj(0, CD, Z_OUT1)])
        prog = eout(lin(t, T_DRIVES - 0.3, T_DRIVES + 0.8)) if half == "odd" and t < T_SH0 else 1.0
        brand.curve(cv, resample(path, 220), RED, a=0.9 * k, prog=prog, width=4.5)
    # heat at a slipping clutch (launch and swap)
    slip = 0.0
    if t < T_SH0:
        slip = ko * clamp(1 - w_odd_shaft(t) / IDLE) if ko > 0.05 else 0.0
    else:
        slip = 4 * k_odd(t) * k_even(t)
    if slip > 0.02:
        for zz in (Z_K1, Z_K2):
            c = pj(0, -R_DISC + 6, zz)
            cv.drawCircle(c[0], c[1], 26 * pj.s, paint(AMBER, a=0.35 * slip, blur=14 * pj.s))
    cv.restore()
    return pj


# ================================================================== labels / overlays on the gearbox
def draw_box_labels(cv, t):
    pj = cam(t)
    kE = 1 - current.ending_k(t)
    if kE <= 0:
        return
    t_po = T_HOW + 0.2
    brand.label(cv, t, "INNER SHAFT", tuple(pj(0, -R_ODD, 330)), (930, 470), CYAN, T_INSIDE - 0.05, T_ODD + 0.6,
                align="right")
    brand.label(cv, t, "HOLLOW OUTER SHAFT", tuple(pj(0, -R_EVN, 60)), (70, 560), VIOLET, T_INSIDE + 0.15,
                T_ODD + 0.6)
    brand.label(cv, t, "ODD CLUTCH", tuple(pj(-R_DISC * 0.55, R_DISC * 0.55, Z_K1 - GAP_OPEN)), (70, 1240), CYAN, T_OWN - 0.3, T_OPEN + 0.4)
    brand.label(cv, t, "EVEN CLUTCH", tuple(pj(0, -R_DISC, Z_K2 + GAP_OPEN)), (70, 760), VIOLET,
                T_OWN - 0.1, T_OPEN + 0.4)
    brand.label(cv, t, "FROM ENGINE", tuple(pj(0, 30, Z_ENG0 - 15)), (70, 1330), STEEL, T_PARTS + 0.6, T_INPUT + 0.2)
    brand.label(cv, t, "TO WHEELS", tuple(pj(0, CD, Z_OUT1 - 6)), (940, 1250), RED, T_DRIVES, T_RE, align="right")
    # gear numbers on the output gears
    k_num_o = appear(t, T_ODD - 0.05, 0.3)
    k_num_e = appear(t, T_EVEN - 0.05, 0.3)
    for g, (z, ni, no, half) in GEARS.items():
        k = (k_num_o if half == "odd" else k_num_e) * kE
        if k <= 0:
            continue
        p = pj(0, CD + 3.0 * no + 16, z)
        c = HALF_C[half]
        nm = {"1": "1ST", "2": "2ND", "3": "3RD", "4": "4TH"}[g]
        pill(cv, p[0], p[1] + 24, nm, font("inter_xb", 24), INK, border=c, a=k, align="center", tracking=2)
    # clutch states
    k = win(t, T_CLOSED - 0.1, T_RE + 0.2, 0.25, 0.3) * kE
    if k > 0:
        p = pj(0, -R_DISC - 18, Z_K1)
        pill(cv, p[0] - 70, p[1] - 18, "CLOSED", font("inter_xb", 22), INK, border=RED, a=k, align="center",
             tracking=2)
    k = win(t, T_OPEN - 0.1, T_RE + 0.2, 0.25, 0.3) * kE
    if k > 0:
        p = pj(0, -R_DISC - 18, Z_K2)
        pill(cv, p[0] + 40, p[1] - 70, "OPEN", font("inter_xb", 22), INK, border=VIOLET, a=k, align="center",
             tracking=2)
    brand.label(cv, t, "2ND ALREADY LOCKED", tuple(pj(0, CD - 26, za(t))), (70, 1150), YEL, T_SECOND - 0.05,
                T_SHIFTW + 0.3)
    brand.label(cv, t, "3RD WAITING", tuple(pj(0, CD - 26, zb(t))), (940, 1290), YEL, T_THIRD - 0.05, T_BRAKES + 0.3,
                align="right")
    brand.label(cv, t, "SWAP TO 1ST", tuple(pj(0, CD - 26, zb(t))), (940, 1210), AMBER, T_SWAP - 0.1,
                T_LONGER + 0.5, align="right")
    k = win(t, T_HDRIVES - 0.3, T_END + 0.4, 0.25, 0.3) * kE
    if k > 0:
        pill(cv, 70, 1170, "EVEN HALF · DRIVING", font("inter_xb", 28), INK, border=RED, a=k, tracking=2, dot=RED)
    k = win(t, T_GETS - 0.2, T_END + 0.4, 0.25, 0.3) * kE
    if k > 0:
        pill(cv, 70, 1250, "ODD HALF · READY", font("inter_xb", 28), INK, border=YEL, a=k, tracking=2, dot=YEL)


def draw_speed_bars(cv, t):
    """Shaft speeds (from the model) as three bars under the header."""
    k = win(t, T_HOW - 0.1, T_END, 0.3, 0.3) * (1 - current.ending_k(t))
    if k <= 0:
        return
    rows = [("ENGINE", w_engine(t), STEEL), ("ODD SHAFT", w_odd_shaft(t), CYAN), ("EVEN SHAFT", w_even_shaft(t), VIOLET)]
    x0, x1, y0 = 250, 870, 440
    f = font("inter_xb", 20)
    draw_text(cv, "SHAFT SPEEDS", 70, y0 - 30, f, MUTED, a=k, tracking=3)
    for i, (nm, w, c) in enumerate(rows):
        y = y0 + 34 * i - 8
        draw_text(cv, nm, x0 - 14, y + 7, font("inter_sb", 19), mix(MUTED, INK, 0.6), a=k, align="right", tracking=2)
        cv.drawLine(x0, y, x1, y, paint(hx("#263043"), a=k, stroke=12))
        cv.drawLine(x0, y, x0 + (x1 - x0) * clamp(w / 0.75), y, paint(c, a=k, stroke=12))
    # bracket showing the engine meeting the even shaft during the swap
    ks = win(t, T_SH0 - 0.2, T_SH1 + 0.8, 0.2, 0.4) * k
    if ks > 0:
        pill(cv, x1, y0 + 104, "ENGINE MATCHES 2ND", font("inter_xb", 18), INK, border=AMBER, a=ks, align="right", tracking=2)


# ================================================================== push graphs
def push_dct(u):
    """Drive force for the hook trace vs hook time u (s): steps down at each upshift, never to zero."""
    lv = [1.0, 0.8, 0.64]
    s1 = T_PULL + 0.35
    s2 = T_NEXTH + 0.15
    f = lv[0]
    f = mix_f(f, lv[1], clamp((u - s1) / 0.12))
    f = mix_f(f, lv[2], clamp((u - s2) / 0.12))
    return f + 0.02 * math.sin(u * 9)


def push_manual(u):
    s1 = T_PULL + 0.35
    s2 = T_NEXTH + 0.15
    f = push_dct(u)
    for s in (s1, s2):
        d = 0.0
        if s - 0.05 < u < s + 0.75:
            d = clamp((u - (s - 0.05)) / 0.12) * clamp((s + 0.75 - u) / 0.15)
        f *= 1 - d
    return f


def mix_f(a, b, k):
    return a + (b - a) * k


def draw_hook_trace(cv, t, k):
    if k <= 0:
        return
    gx, gy, gw, gh = 130, 1222, 780, 112
    cv.saveLayerAlpha(None, int(255 * k))
    brand.graph_box(cv, (gx, gy, gw, gh), "PUSH AT THE WHEELS", "TIME")
    T0, T1 = 0.0, T_FAST + 0.3
    us = np.linspace(T0, min(t, T1), 220)
    if len(us) > 2 and t > 0.05:
        xs = gx + gw * (us - T0) / (T1 - T0)
        ym = gy + gh - gh * 0.92 * np.array([push_manual(u) for u in us])
        yd = gy + gh - gh * 0.92 * np.array([push_dct(u) for u in us])
        brand.curve(cv, np.stack([xs, ym], 1), MUTED, dashed=True)
        brand.curve(cv, np.stack([xs, yd], 1), RED, width=4)
        brand.dot(cv, xs[-1], yd[-1], RED)
    ka = appear(t, T_PULL + 0.9, 0.3)
    draw_text(cv, "MANUAL", gx + gw * (T_PULL + 0.4) / (T1 - T0) + 6, gy + gh - 8, font("inter_xb", 18), MUTED,
              a=ka, tracking=2)
    draw_text(cv, "DUAL CLUTCH · NO GAP", gx + gw, gy - 12, font("inter_xb", 22), RED, a=appear(t, T_LANDS, 0.3),
              align="right", tracking=2)
    cv.restore()


def draw_gap(cv, t, a):
    """Manual shift: push falls to zero while the clutch is open."""
    if a <= 0:
        return
    gx, gy, gw, gh = 150, 640, 780, 380
    cv.saveLayerAlpha(None, int(255 * a))
    brand.graph_box(cv, (gx, gy, gw, gh), "PUSH AT THE WHEELS · MANUAL SHIFT", "TIME")
    keys = [(T_MANUAL, 0.0), (T_OPEN_P - 0.2, 0.30), (T_CHANGE + 0.2, 0.45), (T_CLOSED_P - 0.2, 0.60),
            (T_CLOSED_P + 0.4, 0.72), (T_MOMENT, 1.0)]
    xp = float(np.interp(t, [k_[0] for k_ in keys], [k_[1] for k_ in keys]))

    def f(x):
        if x < 0.30:
            return 1.0
        if x < 0.36:
            return 1 - (x - 0.30) / 0.06
        if x < 0.62:
            return 0.0
        if x < 0.70:
            return 0.78 * (x - 0.62) / 0.08
        return 0.78
    xs = np.linspace(0, max(0.002, xp), 240)
    pts = np.stack([gx + gw * xs, gy + gh - gh * 0.85 * np.array([f(x) for x in xs])], 1)
    kg = appear(t, T_MOMENT - 0.2, 0.4)
    if kg > 0:
        r = skia.Rect.MakeLTRB(gx + gw * 0.34, gy + 10, gx + gw * 0.64, gy + gh)
        cv.drawRect(r, paint(RED, a=0.18 * kg))
        cv.drawRect(r, paint(RED, a=0.6 * kg, stroke=2))
    brand.curve(cv, pts, CYAN, width=5)
    brand.dot(cv, pts[-1][0], pts[-1][1], CYAN)
    cv.restore()
    items = [("CLUTCH OPEN", appear(t, T_OPEN_P - 0.1, 0.25)), ("CHANGE GEAR", appear(t, T_CHANGE - 0.05, 0.25)),
             ("CLUTCH CLOSED", appear(t, T_CLOSED_P - 0.1, 0.25))]
    brand.chips(cv, a * appear(t, T_OPEN_P - 0.2, 0.3), 1140, items, center=True)
    k = win(t, T_CUTS - 0.1, T_PARTS, 0.25, 0.3) * a
    if k > 0:
        pill(cv, 540, 520, "EVERY SHIFT CUTS THE POWER", font("inter_xb", 32), INK, border=RED, a=k, align="center",
             tracking=2, dot=RED)


def draw_key_trace(cv, t):
    k = win(t, T_LETS - 0.4, T_NEXT + 0.2, 0.3, 0.3) * (1 - current.ending_k(t))
    if k <= 0:
        return
    gx, gy, gw, gh = 130, 1232, 780, 100
    cv.saveLayerAlpha(None, int(255 * k))
    brand.graph_box(cv, (gx, gy, gw, gh), "PUSH AT THE WHEELS", "TIME")
    T0, T1 = T_LETS - 0.6, T_NEXT
    us = np.linspace(T0, min(max(t, T0 + 0.01), T1), 200)
    xs = gx + gw * (us - T0) / (T1 - T0)
    sw = lambda u: clamp(ease(lin(u, T_SH0, T_SH1)))
    yd = gy + gh - gh * 0.9 * np.array([1.0 - 0.22 * sw(u) for u in us])
    ym = gy + gh - gh * 0.9 * np.array([(1.0 - 0.22 * sw(u)) * (1 - win(u, T_SH0, T_SH1 + 0.9, 0.12, 0.15))
                                        for u in us])
    brand.curve(cv, np.stack([xs, ym], 1), MUTED, dashed=True)
    brand.curve(cv, np.stack([xs, yd], 1), RED, width=4)
    brand.dot(cv, xs[-1], yd[-1], RED)
    draw_text(cv, "DUAL CLUTCH", gx + gw, gy - 12, font("inter_xb", 22), RED, align="right", tracking=2)
    cv.restore()


# ================================================================== HOOK: night race track, side-on tracking shot
ROAD_Y = 1120.0
CS = 1.22
WR = 64 * CS
CAR = np.array([[-300, -18], [-302, -60], [-280, -88], [-170, -100], [-100, -150], [-30, -164], [70, -162],
                [140, -110], [270, -92], [306, -60], [308, -18], [272, 0], [-272, 0]], float) * CS
GLASS = np.array([[-150, -104], [-95, -146], [-30, -156], [62, -154], [122, -108]], float) * CS
W_REAR, W_FRONT = -188.0 * CS, 186.0 * CS
CAR_X = 520.0
GB_U = (-20.0 * CS, -44.0 * CS)         # gearbox centre in car coords (behind the engine, front-engine car)


def track_speed(t):
    return 1500.0 + 260.0 * clamp(t / 6.0)


def track_dist(t):
    return 1500.0 * t + 130.0 * t * clamp(t / 6.0)


def draw_track(cv, t):
    look.night_sky(cv, horizon=ROAD_Y - 220, glow=hx("#3d7aff"), glow_a=0.25, seed=11, stars=90, t=t)
    d = track_dist(t)
    # far grandstand + floodlight towers (slow parallax)
    cv.drawRect(skia.Rect.MakeLTRB(0, ROAD_Y - 300, W, ROAD_Y - 40), paint(hx("#0b1324")))
    for i in range(-1, 5):
        x = ((i * 330 - d * 0.12) % 1320) - 120
        cv.drawRect(skia.Rect.MakeLTRB(x, ROAD_Y - 520, x + 10, ROAD_Y - 280), paint(hx("#141d30")))
        look.bloom(cv, x + 5, ROAD_Y - 530, 16, hx("#e8f0ff"), a=0.85)
        look.beam(cv, (x + 5, ROAD_Y - 525), (x + 5, ROAD_Y - 60), 10, 220, a=0.06)
    for i in range(40):     # crowd dots
        x = ((i * 31 - d * 0.12) % 1240) - 80
        cv.drawCircle(x, ROAD_Y - 250 + (i * 37) % 120, 4, paint(hx("#25314a")))
    # near barrier with streaking posts
    cv.drawRect(skia.Rect.MakeLTRB(0, ROAD_Y - 90, W, ROAD_Y - 40), paint(hx("#1a2336")))
    for i in range(-1, 10):
        x = ((i * 140 - d * 0.55) % 1400) - 160
        cv.drawRect(skia.Rect.MakeLTRB(x, ROAD_Y - 90, x + 70, ROAD_Y - 40), paint(hx("#243049")))
        cv.drawLine(x, ROAD_Y - 66, x + 90, ROAD_Y - 66, paint(hx("#5a6a8a"), a=0.25, stroke=3, blur=2))
    g = skia.Paint()
    g.setShader(lin_grad((0, ROAD_Y - 40), (0, 1500), [hx("#2b303b"), hx("#15181f"), hx("#0b0d12")]))
    cv.drawRect(skia.Rect.MakeLTRB(0, ROAD_Y - 40, W, 1600), g)
    # kerb stripes at the near edge (fast)
    for i in range(-1, 16):
        x = ((i * 90 - d) % 1440) - 180
        cv.drawRect(skia.Rect.MakeLTRB(x, ROAD_Y + 40, x + 45, ROAD_Y + 62), paint(hx("#b83a3a")))
        cv.drawRect(skia.Rect.MakeLTRB(x + 45, ROAD_Y + 40, x + 90, ROAD_Y + 62), paint(hx("#d9dde4")))
    # motion streaks
    rng = np.random.default_rng(5)
    for i in range(18):
        y = rng.uniform(ROAD_Y - 30, ROAD_Y + 200)
        x = (rng.uniform(0, 1400) - d * 1.4) % 1400 - 160
        cv.drawLine(x, y, x + 220, y, paint(hx("#8fa0c0"), a=0.12, stroke=2))


def draw_wheel(cv, cx, cy, ang, xray):
    cv.drawCircle(cx, cy, WR, paint(C_TYRE))
    cv.drawCircle(cx, cy, WR, paint(hx("#3a4252"), stroke=2))
    cv.drawCircle(cx, cy, WR * 0.68, paint(hx("#7d8796"), a=1 - 0.7 * xray))
    for j in range(5):
        a_ = ang + j * TAU / 5
        cv.drawLine(cx + 8 * math.cos(a_), cy + 8 * math.sin(a_), cx + WR * 0.64 * math.cos(a_),
                    cy + WR * 0.64 * math.sin(a_), paint(hx("#2b3240"), a=1 - 0.7 * xray, stroke=7))
    # motion blur ring
    cv.drawCircle(cx, cy, WR * 0.5, paint(hx("#9aa3b2"), a=0.18 * (1 - xray), stroke=WR * 0.3))


def draw_car(cv, t, xray):
    x, y = CAR_X, ROAD_Y + 4
    bob = 1.5 * math.sin(t * 23)
    look.soft_shadow(cv, x, y + 8, 760, 30, a=0.7)
    by = y - WR + 8 + bob
    body = CAR + np.array([x, by])
    p = skia.Paint(AntiAlias=True)
    p.setShader(lin_grad((x, by - 200), (x, by), [hx("#2f6fb0"), hx("#123459")]))
    p.setAlphaf(1 - 0.7 * xray)
    cv.drawPath(poly_path(body), p)
    cv.drawPath(poly_path(body), paint(hx("#8fc2ff") if xray < 0.5 else CYAN, a=0.7, stroke=2.5))
    gl = GLASS + np.array([x, by])
    gp = skia.Paint(AntiAlias=True)
    gp.setShader(lin_grad((x, by - 200), (x, by - 120), [hx("#9fb9dc"), hx("#0f1a2b")]))
    gp.setAlphaf(1 - 0.6 * xray)
    cv.drawPath(poly_path(gl), gp)
    cv.drawLine(x - 36 * CS, by - 98 * CS, x - 36 * CS, by - 8 * CS, paint(hx("#0b1a2c"), stroke=2, a=1 - xray))
    cv.drawLine(x + 128 * CS, by - 96 * CS, x + 128 * CS, by - 8 * CS, paint(hx("#0b1a2c"), stroke=2, a=1 - xray))
    # side stripe + lamps
    cv.drawLine(x - 290 * CS, by - 52 * CS, x + 300 * CS, by - 46 * CS, paint(hx("#ffffff"), a=0.25 * (1 - xray),
                                                                             stroke=4))
    look.bloom(cv, x + 302 * CS, by - 58 * CS, 9, hx("#fff4d6"), a=0.95)
    look.beam(cv, (x + 306 * CS, by - 56 * CS), (x + 900, by + 40), 8, 90, a=0.22)
    look.bloom(cv, x - 298 * CS, by - 62 * CS, 8, RED, a=0.7)
    ang = track_dist(t) / WR
    gb = (x + GB_U[0], by + GB_U[1])
    if xray > 0:
        cv.saveLayerAlpha(None, int(255 * xray))
        ex, ey = x + 200 * CS, by - 50 * CS
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(ex - 70 * CS, ey - 32 * CS, 130 * CS, 66 * CS), 10, 10),
                     paint(hx("#4b5566")))
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(ex - 70 * CS, ey - 32 * CS, 130 * CS, 66 * CS), 10, 10),
                     paint(MUTED, stroke=2))
        glow = 0.6 + 0.4 * math.sin(t * 7)
        for i, (c, dy) in enumerate(((CYAN, -12), (VIOLET, 12))):
            r = skia.Rect.MakeXYWH(gb[0] - 85 * CS, gb[1] + dy * CS - 11 * CS, 150 * CS, 22 * CS)
            cv.drawRRect(skia.RRect.MakeRectXY(r, 8, 8), paint(c, a=0.35 * glow, blur=12))
            cv.drawRRect(skia.RRect.MakeRectXY(r, 8, 8), paint(shade(c, 0.35)))
            cv.drawRRect(skia.RRect.MakeRectXY(r, 8, 8), paint(c, stroke=3))
        cv.drawLine(gb[0] - 85 * CS, gb[1], x + W_REAR, y - WR + 4, paint(STEEL, stroke=6))
        cv.restore()
    draw_wheel(cv, x + W_REAR, y - WR + 4, ang, xray)
    draw_wheel(cv, x + W_FRONT, y - WR + 4, ang, xray)
    return gb


def gear_digit(t):
    if t < T_PULL + 0.3:
        return 3
    if t < T_NEXTH + 0.1:
        return 4
    return 5


def draw_paddle(cv, t, a):
    if a <= 0:
        return
    x0, y0, w, h = 590, 486, 350, 280
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x0, y0, w, h), 26, 26)
    cv.drawRRect(rr, paint(hx("#000000"), a=0.5 * a, blur=16))
    cv.drawRRect(rr, paint(hx("#0b111c"), a=0.95 * a))
    cv.drawRRect(rr, paint(hx("#3a4252"), a=a, stroke=2.5))
    cv.save()
    cv.clipRRect(rr, doAntiAlias=True)
    # steering wheel rim (arc) + spoke
    cx, cy = x0 + 120, y0 + 330
    cv.drawCircle(cx, cy, 230, paint(hx("#1c222d"), a=a, stroke=44))
    cv.drawCircle(cx, cy, 230, paint(hx("#2f3747"), a=a, stroke=3))
    # paddle behind the rim (right side); pulled = rotates toward the rim
    pull = max(win(t, T_PULL, T_PULL + 0.45, 0.08, 0.2), win(t, T_NEXTH - 0.1, T_NEXTH + 0.35, 0.08, 0.2))
    px, py = x0 + 250, y0 + 120
    cv.save()
    cv.translate(px, py)
    cv.rotate(-8 * pull)
    pr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-30, -60, 120, 150), 30, 30)
    cv.drawRRect(pr, paint(mix(hx("#6b7486"), RED, 0.6 * pull), a=a))
    cv.drawRRect(pr, paint(INK, a=0.5 * a, stroke=2))
    draw_text(cv, "+", 30, 34, font("inter_blk", 70), INK, a=a, align="center")
    cv.restore()
    # digital gear indicator on the hub
    dg = gear_digit(t)
    flash = max(win(t, T_PULL + 0.3, T_PULL + 0.75, 0.03, 0.3), win(t, T_NEXTH + 0.1, T_NEXTH + 0.55, 0.03, 0.3))
    br = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x0 + 40, y0 + 50, 130, 150), 18, 18)
    cv.drawRRect(br, paint(hx("#05070b"), a=a))
    cv.drawRRect(br, paint(mix(hx("#3a4252"), RED, flash), a=a, stroke=3))
    draw_text(cv, str(dg), x0 + 105, y0 + 170, font("inter_blk", 110), mix(INK, RED, flash), a=a, align="center",
              glow=16 if flash > 0.3 else None)
    draw_text(cv, "GEAR", x0 + 105, y0 + 232, font("inter_xb", 22), MUTED, a=a, align="center", tracking=3)
    cv.restore()


def draw_hook(cv, t, k):
    if k <= 0:
        return
    zoom = ease(lin(t, T_WHAT - 0.1, T_PROB - 0.1))
    xray = eout(lin(t, T_HOWH - 0.2, T_FAST + 0.2))
    gb = (CAR_X + GB_U[0], ROAD_Y + 4 - WR + 8 + GB_U[1])
    cv.saveLayerAlpha(None, int(255 * k * (1 - ease(lin(t, T_PROB - 0.5, T_PROB + 0.2)))))
    cv.save()
    if zoom > 0:
        s = 1 + 5.0 * zoom
        cv.translate(540 * zoom + gb[0] * (1 - zoom), 830 * zoom + gb[1] * (1 - zoom))
        cv.scale(s, s)
        cv.translate(-gb[0], -gb[1])
    draw_track(cv, t)
    draw_car(cv, t, xray)
    cv.restore()
    look.vignette(cv, 0.35)
    cv.restore()
    kk = k * (1 - zoom)
    draw_paddle(cv, t, kk * appear(t, 0.0, 0.25) * (1 - ease(lin(t, T_WHAT - 0.3, T_WHAT + 0.2))))
    draw_hook_trace(cv, t, kk * appear(t, 0.0, 0.3) * (1 - ease(lin(t, T_WHAT - 0.2, T_WHAT + 0.3))))
    for i, (s, t0) in enumerate((("SHIFT  0.04-0.15 S", T_BLINK - 0.3), ("BLINK  0.1-0.4 S", T_BLINK + 0.1))):
        pk = kk * appear(t, t0, 0.3) * (1 - ease(lin(t, T_HOWH - 0.2, T_HOWH + 0.3)))
        if pk > 0:
            pill(cv, 70, 560 + 80 * i, s, font("inter_xb", 30), INK, border=RED if i == 0 else CYAN, a=pk,
                 tracking=2, dot=RED if i == 0 else CYAN)
    brand.stamp(cv, t, "SO HOW?", T_FAST - 0.1, dur=T_WHAT - T_FAST + 0.5, center=(330, 640))
    brand.label(cv, t, "DUAL CLUTCH GEARBOX", gb, (70, 860), CYAN, T_FAST - 0.05, T_WHAT + 0.5)


# ================================================================== header + stamps + draw
def draw_header(cv, t):
    k = win(t, T_HOOK_OUT + 0.2, T_END, 0.3, 0.3)
    if k <= 0:
        return
    sec = [(0, "FLAT OUT · PADDLE SHIFT", RED), (T_PROB, "A MANUAL SHIFT", CYAN), (T_PARTS, "TWO GEARBOXES IN ONE", CYAN),
           (T_HOW, "IN 1ST · ODD HALF DRIVES", CYAN), (T_RE, "WHAT IF...", YEL), (T_SECOND, "2ND PRESELECTED", YEL),
           (T_SH0, "SHIFTING · CLUTCH SWAP", RED), (T_SH1 + 0.3, "IN 2ND · NO GAP", RED),
           (T_LINES, "3RD LINED UP", YEL), (T_BRAKES, "BRAKING · DOWNSHIFT", AMBER),
           (T_OUTRO, "ONE DRIVES · ONE WAITS", YEL)]
    txt, c = sec[0][1], sec[0][2]
    for ts, s, cc in sec:
        if t >= ts - 0.1:
            txt, c = s, cc
    brand.status_pill(cv, k, txt, c)
    if t < T_PROB:
        brand.note(cv, "ILLUSTRATION", 0.9 * k)
    elif t > T_PARTS:
        brand.note(cv, "SIMPLIFIED · ANIMATION SLOWED", 0.9 * k)


def draw_stamps(cv, t):
    brand.stamp(cv, t, "THE GAP", T_PUSHING - 0.3, dur=T_PARTS - T_PUSHING + 0.4, center=(540, 1290))
    brand.stamp(cv, t, "2 IN 1", T_TWO, dur=T_INPUT - T_TWO + 0.1, center=(540, 1290), color=CYAN, bg=hx("#06202a"))
    brand.stamp(cv, t, "?", T_IDLE - 0.1, dur=T_KEY - T_IDLE + 0.3, center=(540, 1290), color=YEL, bg=hx("#2a2405"))
    brand.stamp(cv, t, "ALREADY IN", T_LOCKED - 0.1, dur=T_SHIFTW - T_LOCKED + 0.3, center=(540, 1290), color=YEL,
                bg=hx("#2a2405"))
    brand.stamp(cv, t, "NO GAP", T_NEVER - 0.1, dur=T_NEXT - T_NEVER + 0.1, center=(540, 1140))
    brand.stamp(cv, t, "SLOWER", T_LONGER - 0.15, dur=T_OUTRO - T_LONGER + 0.2, center=(540, 1290), color=AMBER,
                bg=hx("#2a1c05"))


def draw(cv, t):
    draw_hook(cv, t, win(t, S_HOOK[0], S_HOOK[1], 0.0, 0.4))
    draw_gap(cv, t, win(t, S_GAP[0], S_GAP[1], 0.4, 0.5))
    draw_gearbox(cv, t, win(t, S_BOX[0], S_BOX[1], 0.6, 0.3))
    draw_box_labels(cv, t)
    draw_speed_bars(cv, t)
    draw_key_trace(cv, t)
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


def _engine(rpm_fn, dur, cyl=4, seed=3):
    """Generic four-cylinder engine note: firing pulses at rpm*cyl/120 Hz plus intake roar."""
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    tt = np.arange(n) / SR
    rpm = np.interp(tt, tt[::240], np.array([rpm_fn(x) for x in tt[::240]]))
    f = rpm * cyl / 120.0
    ph = np.cumsum(f) / SR
    pulse = np.sin(np.pi * np.clip((ph % 1.0) / 0.45, 0, 1)) ** 3
    x = _lp(pulse, 1800) - _lp(pulse, 50)
    x += 0.35 * np.sin(TAU * ph * 0.5) + 0.25 * _hp(_lp(rng.standard_normal(n), 2500), 300) * (rpm / 7000)
    return _norm(np.tanh(x * 1.6), 0.7)


def _hook_rpm(u):
    """Hook engine: pulling hard, rpm drops instantly at each upshift (no silence)."""
    s1, s2 = T_PULL + 0.35, T_NEXTH + 0.15
    if u < s1:
        return 6200 + 900 * u / s1
    if u < s2:
        return 5300 + 1700 * clamp((u - s1) / (s2 - s1)) ** 0.8 if u > s1 + 0.08 else 7100 - 1800 * (u - s1) / 0.08
    if u < s2 + 0.08:
        return 7000 - 1500 * (u - s2) / 0.08
    return 5500 + 300 * (u - s2)


def _box_rpm(u):
    return 900 + 6500 * w_engine(T_PARTS + u) / 0.75


def _make_sfx():
    import soundfile as sf
    os.makedirs(SFX_DIR, exist_ok=True)
    clips = {
        "engine_hook": _engine(_hook_rpm, T_PROB + 0.4),
        "engine_box": _engine(_box_rpm, T_END + 1.0 - T_PARTS, seed=5),
    }
    for name, x in clips.items():
        sf.write(os.path.join(SFX_DIR, f"{name}.wav"), x, SR)


BEAT_ANCHOR = T_SAME
MUSIC_START = T_WHAT


def sound():
    _make_sfx()
    sfx = [(0.0, "engine_hook", 0.34), (T_PULL + 0.05, "tick", 0.4), (T_PULL + 0.33, "clunk", 0.3),
           (T_NEXTH - 0.05, "tick", 0.4), (T_NEXTH + 0.13, "clunk", 0.3), (T_BLINK - 0.3, "tick", 0.25),
           (T_BLINK + 0.1, "tick", 0.25), (T_HOWH - 0.15, "whoosh_big", 0.35), (T_FAST, "impact", 0.3),
           (T_WHAT + 0.1, "whoosh_down", 0.35), (T_OPEN_P - 0.1, "clunk", 0.3), (T_CHANGE - 0.05, "clunk", 0.3),
           (T_CLOSED_P - 0.1, "clunk", 0.3), (T_PUSHING - 0.3, "impact", 0.35),
           (T_PARTS - 0.1, "whoosh_up", 0.3), (T_TWO, "impact", 0.3), (T_INPUT - 0.05, "tick", 0.25),
           (T_INSIDE - 0.05, "whoosh_up", 0.2), (T_ODD - 0.05, "tick", 0.25), (T_EVEN - 0.05, "tick", 0.25),
           (T_OWN - 0.1, "clunk", 0.3), (T_HOW, "engine_box", 0.16), (T_FIRST + 0.3, "clunk", 0.35),
           (T_CLOSED - 0.05, "clunk", 0.3), (T_A_LOCK + 0.1, "clunk", 0.2), (T_IDLE - 0.1, "impact", 0.3),
           (T_LOCKED - 0.1, "clunk", 0.35), (T_LETS - 0.1, "whoosh_down", 0.3), (T_SH1, "clunk", 0.4),
           (T_NEVER - 0.1, "impact", 0.4), (T_B3 + 0.5, "clunk", 0.3), (T_BRAKES - 0.1, "hiss", 0.3),
           (T_B1 + 0.7, "clunk", 0.35), (T_LONGER - 0.15, "impact", 0.3), (T_OUTRO - 0.1, "whoosh_down", 0.3)]
    return {"build": (T_RE, T_SAME), "drop": (T_SAME, T_OUTRO - 0.05), "sfx": sfx, "music_gain": 0.55}
