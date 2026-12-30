"""How a turbo wastegate actually works: visuals + sound plan. Every cue is tied to a narration word via F(line, word).

Scenes
  HOOK    (hook)          DAYTIME driver's-eye view up a highway on-ramp: road dashes and guard-rail posts stream past,
                          A-pillar/dash interior, a big boost gauge. Floor it: the needle climbs and stops dead (model
                          below), amber marker on the number, PULL 1/2/3 chips all land on the same number,
                          WHAT'S HOLDING IT BACK? stamp. Zoom into the gauge = x-ray into the engine bay.
  LOOP    (what, problem) Flat cutaway of the turbo: compressor (top), shaft + bearing housing, turbine (bottom), the
                          exhaust duct from the engine and the boost pipe to it, the engine block at the right edge.
                          Feedback ring of chips MORE BOOST -> MORE EXHAUST -> FASTER TURBINE. "Left alone": the
                          same model with the gate disabled runs away, the turbine glows, OVERSPEED, crack, flash.
  GATE    (parts..key)    Engine slides off. The bypass port + flapper door in the duct floor (internal wastegate),
                          its arm, the rod, and the actuator can in section (spring above the diaphragm, pressure
                          chamber below, hose port in the bottom). The boost hose from the compressor housing to the
                          can. Force bars (boost push vs spring) and a live boost-vs-time trace with the spring line.
                          Key: boost beats the spring, the diaphragm lifts the rod, the arm turns the door open (real
                          linkage), exhaust particles split into the bypass, the turbine slows, boost settles.
  ECU     (ecu)           ECU box pulses a bleed solenoid on the hose; air vents; the can sees less than real boost;
                          the trace climbs to a new, higher level.
Model: boost p (psi) and gate opening g. dp/ds = (A u (1 - 0.75 g)(1 + p/B) - p), dg/ds = (clip((p_act - SPRING)/
STROKE) - g)/TG, p_act = p (1 - bleed). More boost -> more exhaust -> more turbine power (the +p/B term) is the
runaway loop; with the gate disabled it diverges. Each scene maps narration time onto model time so the events land on
their words (animation slowed in the gate scenes, noted on screen). Numbers are examples (spring = 15 psi).
Audio: engine pulls, turbo whistle (pitch from the model), exhaust bypass rush, solenoid ticks, bleed hiss and the
overspeed crash synthesized here (ElevenLabs paused).
"""
import math
import os

import numpy as np
import skia

from ev import brand, current, look
from ev.current import tl
from ev.gfx import *
from ev.parts import arrow_head, flow, path_len, pipe, point_at

F, L = tl.find, tl.line
T_TOTAL = tl.total
T_END, T_TOPIC = current.t_end, current.t_topic
T_HOOK_OUT = current.hook_out
TAU = 2 * math.pi

# ================================================================== cue times
T_FLOOR = F("hook", "Floor")
T_NEEDLE = F("hook", "needle")
T_CLIMBS = F("hook", "climbs,")
T_STOPS = F("hook", "stops")
T_DEAD = F("hook", "dead")
T_SAME = F("hook", "same")
T_EVERY = F("hook", "every")
T_TIME = F("hook", "time.")
T_HOLD = F("hook", "holding")
T_WHAT = L("what")["start"]
T_WG1 = F("what", "wastegate")
T_PROB = L("problem")["start"]
T_MBOOST = F("problem", "boost")
T_MEXH = F("problem", "exhaust,")
T_SPINS = F("problem", "spins")
T_TURB1 = F("problem", "turbine")
T_FASTER = F("problem", "faster.")
T_LEFT = F("problem", "Left")
T_LOOP = F("problem", "loop")
T_SPIN2 = F("problem", "spin")
T_BROKE = F("problem", "broke.")
T_PARTS = L("parts")["start"]
T_BESIDE = F("parts", "beside")
T_TURB2 = F("parts", "turbine")
T_DOOR = F("parts", "door,")
T_WG2 = F("parts", "wastegate.")
T_ROD = F("parts", "rod")
T_CAN = F("parts", "can")
T_DIA = F("parts", "diaphragm")
T_SPRING = F("parts", "spring")
T_HOW = L("how")["start"]
T_HOSE = F("how", "hose")
T_FEEDS = F("how", "feeds")
T_COMP = F("how", "compressor")
T_INTO = F("how", "into")
T_PUSHING = F("how", "pushing")
T_AGAINST = F("how", "against")
T_RE = L("rehook")["start"]
T_HOLDS = F("rehook", "holds")
T_SHUT = F("rehook", "shut.")
T_WHO = F("rehook", "who")
T_KEY = L("key")["start"]
T_ITSELF = F("key", "itself.")
T_BEATS = F("key", "beats")
T_SWINGS = F("key", "swings")
T_OPEN = F("key", "open,")
T_SKIPS = F("key", "skips")
T_SLOWS = F("key", "slows,")
T_DROPS = F("key", "drops,")
T_EASES = F("key", "eases")
T_SETTLES = F("key", "settles")
T_PRESS = F("key", "pressure.")
T_ECU = L("ecu")["start"]
T_MORE = F("ecu", "more")
T_COMPUTER = F("ecu", "computer")
T_PULSES = F("ecu", "pulses")
T_SOL = F("ecu", "solenoid")
T_BLEEDS = F("ecu", "bleeds")
T_STAYS = F("ecu", "stays")
T_LONGER = F("ecu", "longer.")
T_OUTRO = L("outro")["start"]
T_PUSH1 = F("outro", "pushes,")
T_PUSH2 = F("outro", "pushes", 1)

S_HOOK = (0.0, T_WHAT + 0.9)
S_CUT = (T_WHAT + 0.1, T_END + 0.8)


def appear(t, t0, d=0.35):
    return eout(lin(t, t0 - 0.12, t0 + d))


# ================================================================== model (see docstring)
A_GAIN, B_FB, SPRING, STROKE, TG = 12.0, 10.0, 15.0, 0.8, 0.3
P_CRUISE = 0.25 * A_GAIN / (1 - 0.25 * A_GAIN / B_FB)       # part-throttle equilibrium, gate shut


def sim(p0, g0, u, bleed, gate_on, smax, ds=0.002):
    n = int(smax / ds) + 1
    P, G = np.zeros(n), np.zeros(n)
    p, g = p0, g0
    for i in range(n):
        s = i * ds
        P[i], G[i] = p, g
        b = bleed(s) if callable(bleed) else bleed
        pa = p * (1 - b)
        gt = clamp((pa - SPRING) / STROKE) if gate_on else 0.0
        g += ds * (gt - g) / TG
        p += ds * (A_GAIN * u * (1 - 0.75 * g) * (1 + p / B_FB) - p)
    return np.arange(n) * ds, P, G


HOOK_RATE = 1 / 3.6        # model seconds per real second in the hook (a real-time pull)
_s1, _P1, _G1 = sim(1.0, 0.0, 1.0, 0.0, True, (T_PROB + 1) * HOOK_RATE)
_p_hook_end = float(np.interp(T_PROB * HOOK_RATE, _s1, _P1))
_s2, _P2, _G2 = sim(_p_hook_end, 0.0, 1.0, 0.0, False, 3.0)
_s2_broke = float(np.interp(45.0, _P2, _s2))                   # runaway reaches 45 psi on "broke"
_s3, _P3, _G3 = sim(P_CRUISE, 0.0, 1.0, 0.0, True, 12.0)
_i_cross = int(np.argmax(_P3 > SPRING))
_i_gpk = int(np.argmax(_G3))
S3_KEYS_T = [T_FEEDS, T_BEATS, T_OPEN + 0.25, T_SETTLES + 0.2, T_SETTLES + 3.2]
S3_KEYS_S = [0.0, _s3[_i_cross], _s3[_i_gpk], _s3[_i_gpk] + 2.2, _s3[_i_gpk] + 6.0]
P_EQ = float(_P3[-1])
G_EQ = float(_G3[-1])
ECU_RATE = 0.55
_bleed_on = lambda s: 0.27 * clamp((s - 0.15) / 0.5)
_s4, _P4, _G4 = sim(P_EQ, G_EQ, 1.0, _bleed_on, True, 8.0)
P_ECU = float(_P4[-1])


def bleed_k(t):
    return 0.27 * clamp(((t - T_BLEEDS) * ECU_RATE - 0.15) / 0.5) if t >= T_BLEEDS else 0.0


def state(t):
    """boost p (psi), gate opening g (0..1), bleed b, mode."""
    if t < T_PROB:
        s = t * HOOK_RATE
        return float(np.interp(s, _s1, _P1)), float(np.interp(s, _s1, _G1)), 0.0, "hook"
    if t < T_PARTS:
        s = (t - T_PROB) / (T_BROKE - T_PROB) * _s2_broke
        s = min(s, _s2_broke)
        return float(np.interp(s, _s2, _P2)), 0.0, 0.0, "run"
    if t < T_ECU:
        if t < T_FEEDS:
            return P_CRUISE, 0.0, 0.0, "cruise"
        s = float(np.interp(t, S3_KEYS_T, S3_KEYS_S))
        return float(np.interp(s, _s3, _P3)), float(np.interp(s, _s3, _G3)), 0.0, "pull"
    if t < T_BLEEDS:
        return P_EQ, G_EQ, 0.0, "pull"
    s = (t - T_BLEEDS) * ECU_RATE
    return float(np.interp(s, _s4, _P4)), float(np.interp(s, _s4, _G4)), bleed_k(t), "ecu"


def omega_vis(p):
    return 1.6 + 0.42 * max(p, 0.0)            # rad/s on screen (slowed)


_TS = np.arange(0, T_TOTAL + 1, 1 / 60)
_ST = [state(x) for x in _TS]
_PS = np.array([s[0] for s in _ST])
_GS = np.array([s[1] for s in _ST])
_TH = np.concatenate([[0], np.cumsum([omega_vis(p) / 60 for p in _PS[:-1]])])


def theta(t):
    return float(np.interp(t, _TS, _TH))


def check_physics():
    assert _P1.max() < 19 and abs(float(np.interp(8 * HOOK_RATE, _s1, _P1)) - P_EQ) < 0.3, "hook pull must settle"
    assert _P2[-1] > 60, "without a gate the loop must run away"
    assert abs(P_EQ - SPRING) < 1.0, "boost settles near the spring pressure"
    assert P_ECU > P_EQ + 3, "bleeding the hose must raise boost"
    assert all(np.diff(S3_KEYS_S) > 0)


check_physics()

# ================================================================== palette
C_HOUS = hx("#5a6474")
C_HOUS_D = hx("#232a36")
C_CUT = hx("#0c1320")
C_WHEEL = hx("#c3cbd7")
C_CAN = hx("#6f7a8c")
EXH_HOT = hx("#ff7a2a")


def exh_col(u):
    return mix(hx("#ffd28a"), EXH_HOT, clamp(u))


# ================================================================== geometry (cutaway, screen px)
CX, CY, CR = 330, 640, 128                 # compressor housing
TX, TY, TR = 330, 1010, 150                # turbine housing
WR = 92                                    # wheel radius
DUCT_Y0, DUCT_Y1 = 960, 1060               # exhaust duct (from engine, right edge) into the turbine
OUT_Y0, OUT_Y1 = 500, 560                  # boost pipe (compressor -> engine)
DP_X0, DP_X1 = 290, 370                    # downpipe
HINGE = np.array([640.0, 1060.0])           # wastegate door hinge (upstream edge of the bypass port)
DOOR_L = 90.0
ARM0 = np.array([110.0, 45.0])             # arm from hinge to rod eye (closed)
ARM_L = float(np.hypot(*ARM0))
CAN_X0, CAN_X1, CAN_Y0, CAN_Y1 = 660, 840, 1150, 1360
DIA_Y_SHUT, DIA_TRAVEL = 1290.0, 70.0
ROD_L = DIA_Y_SHUT - (HINGE[1] + ARM0[1])
HOSE = np.array([[205, 640], [110, 640], [110, 1395], [750, 1395], [750, 1360]], float)
SOL = np.array([505.0, 1395.0])
ECU_R = (420, 1250, 170, 84)


def linkage(g):
    """Gate opening g -> diaphragm y, rod eye, arm angle, door tip. Real four-bar-ish solve: the rod is vertical-ish
    of fixed length, the eye moves on the arm circle around the hinge."""
    yd = DIA_Y_SHUT - DIA_TRAVEL * g
    ey = yd - ROD_L
    dy = ey - HINGE[1]
    ex = HINGE[0] + math.sqrt(max(1.0, ARM_L ** 2 - dy ** 2))
    phi = math.atan2(dy, ex - HINGE[0]) - math.atan2(ARM0[1], ARM0[0])
    door = HINGE + DOOR_L * np.array([-math.cos(phi), -math.sin(phi)])
    return yd, np.array([ex, ey]), phi, door


_, _, PHI_MAX, _ = linkage(1.0)
DOOR_DEG = math.degrees(-PHI_MAX)


# flow paths
def _arc(cx, cy, r, a0, a1, n=40):
    a = np.linspace(a0, a1, n)
    return np.stack([cx + r * np.cos(a), cy + r * np.sin(a)], 1)


EXH_MAIN = np.vstack([[[960, 1010], [520, 1010]],
                      _arc(TX, TY, 118, math.radians(10), math.radians(-250), 60),
                      _arc(TX, TY, 60, math.radians(-250), math.radians(-450), 30),
                      [[TX, TY], [TX, 1200], [TX, 1350]]])
EXH_BYP = np.array([[960, 1030], [600, 1040], [595, 1100], [595, 1180], [480, 1182], [380, 1182], [TX + 10, 1215],
                    [TX, 1350]], float)
AIR_PATH = np.vstack([[[CX, CY]], _arc(CX, CY, 55, math.radians(90), math.radians(-90), 20),
                      _arc(CX, CY, 108, math.radians(-90), math.radians(-60), 8), [[470, 530], [960, 530]]])


# ================================================================== drawing helpers
def housing(cv, cx, cy, r, a, hot=0.0):
    cv.drawCircle(cx, cy, r + 14, paint(mix(C_HOUS_D, hx("#5a1a0a"), hot), a=a))
    cv.drawCircle(cx, cy, r, paint(C_CUT, a=a))
    cv.drawCircle(cx, cy, r + 14, paint(mix(C_HOUS, hx("#ff6a2a"), hot), a=a, stroke=4))
    cv.drawCircle(cx, cy, r, paint(hx("#3a4456"), a=a, stroke=2))
    # volute hatch (cut face)
    for i in range(12):
        an = i * TAU / 12
        x0, y0 = cx + (r + 2) * math.cos(an), cy + (r + 2) * math.sin(an)
        x1, y1 = cx + (r + 12) * math.cos(an + 0.12), cy + (r + 12) * math.sin(an + 0.12)
        cv.drawLine(x0, y0, x1, y1, paint(C_HOUS, a=0.5 * a, stroke=2))


def blade_wheel(cv, cx, cy, r, th, nb, a, c=C_WHEEL, glow=0.0, sweep=0.55, blur=0.0):
    if glow > 0:
        cv.drawCircle(cx, cy, r + 10, paint(hx("#ff4a1a"), a=0.55 * glow * a, blur=26))
    cv.drawCircle(cx, cy, r, paint(hx("#141a24"), a=a))
    for i in range(nb):
        a0 = th + i * TAU / nb
        pts = []
        for k in range(9):
            u = k / 8
            rr = r * (0.28 + 0.72 * u)
            an = a0 + sweep * u ** 1.4
            pts.append((cx + rr * math.cos(an), cy + rr * math.sin(an)))
        cv.drawPath(poly_path(pts, close=False), paint(mix(c, hx("#ff8a4a"), glow), a=a, stroke=9))
        cv.drawPath(poly_path(pts, close=False), paint(hx("#ffffff"), a=0.25 * a, stroke=2.5))
    if blur > 0:
        cv.drawCircle(cx, cy, r * 0.75, paint(c, a=0.12 * blur * a, stroke=r * 0.45))
    cv.drawCircle(cx, cy, r * 0.3, paint(shade(c, 0.8), a=a))
    cv.drawCircle(cx, cy, r * 0.12, paint(hx("#2a3140"), a=a))
    cv.drawCircle(cx, cy, r, paint(hx("#4b5566"), a=0.6 * a, stroke=2))


def duct(cv, a, x_right=960):
    # exhaust duct + volute mouth
    r = skia.Rect.MakeLTRB(470, DUCT_Y0, x_right, DUCT_Y1)
    cv.drawRect(r.makeOutset(14, 14), paint(C_HOUS_D, a=a))
    cv.drawRect(r, paint(C_CUT, a=a))
    cv.drawLine(470, DUCT_Y0 - 14, x_right, DUCT_Y0 - 14, paint(C_HOUS, a=a, stroke=4))
    cv.drawLine(470, DUCT_Y1 + 14, x_right, DUCT_Y1 + 14, paint(C_HOUS, a=a, stroke=4))


def downpipe(cv, a):
    r = skia.Rect.MakeLTRB(DP_X0, TY + 60, DP_X1, 1345)
    cv.drawRect(r.makeOutset(14, 0), paint(C_HOUS_D, a=a))
    cv.drawRect(r, paint(C_CUT, a=a))
    cv.drawLine(DP_X0 - 14, TY + 100, DP_X0 - 14, 1345, paint(C_HOUS, a=a, stroke=4))
    cv.drawLine(DP_X1 + 14, TY + 140, DP_X1 + 14, 1345, paint(C_HOUS, a=a, stroke=4))


def bypass(cv, a):
    """Bypass channel from the port in the duct floor down and left into the downpipe."""
    if a <= 0:
        return
    outer = [(640, DUCT_Y1), (654, DUCT_Y1), (654, 1224), (DP_X1 + 14, 1224)]
    inner = [(550, DUCT_Y1), (536, DUCT_Y1 + 14), (536, 1140), (DP_X1 + 14, 1140)]
    body = poly_path([(550, DUCT_Y1), (640, DUCT_Y1), (640, 1210), (DP_X1, 1210), (DP_X1, 1154), (550, 1154)])
    cv.drawPath(poly_path([(536, DUCT_Y1), (654, DUCT_Y1), (654, 1224), (DP_X1, 1224), (DP_X1, 1140), (536, 1140)]),
                paint(C_HOUS_D, a=a))
    cv.drawPath(body, paint(C_CUT, a=a))
    cv.drawPath(poly_path(outer, close=False), paint(C_HOUS, a=a, stroke=4))
    cv.drawPath(poly_path(inner, close=False), paint(C_HOUS, a=a, stroke=4))


def boost_pipe(cv, a, x_right=960, p=0.0):
    r = skia.Rect.MakeLTRB(CX, OUT_Y0, x_right, OUT_Y1)
    cv.drawRect(r.makeOutset(12, 12), paint(C_HOUS_D, a=a))
    cv.drawRect(r, paint(C_CUT, a=a))
    cv.drawRect(r, paint(CYAN, a=a * 0.05 * clamp(p / 15)))
    cv.drawLine(CX + 60, OUT_Y0 - 12, x_right, OUT_Y0 - 12, paint(C_HOUS, a=a, stroke=4))
    cv.drawLine(CX + 120, OUT_Y1 + 12, x_right, OUT_Y1 + 12, paint(C_HOUS, a=a, stroke=4))


def p_col(p):
    return mix(CYAN, AMBER, clamp((p - 4) / 12)) if p < 22 else mix(AMBER, RED, clamp((p - 22) / 10))


# ================================================================== HOOK: driver's-eye view
HZ = 640          # horizon
VP = (540, HZ)


def road_speed(t):
    return 0.6 + 2.2 * ease(lin(t, T_FLOOR, T_TIME + 0.8))       # road units / s


_RS = np.array([road_speed(x) for x in _TS])
_RD = np.concatenate([[0], np.cumsum(_RS[:-1] / 60)])


def road_dist(t):
    return float(np.interp(t, _TS, _RD))


def draw_world(cv, t, a):
    if a <= 0:
        return
    cv.saveLayerAlpha(None, int(255 * clamp(a)))
    # sky (overcast afternoon)
    sp = skia.Paint()
    sp.setShader(lin_grad((0, 440), (0, HZ), [hx("#2e4a66"), hx("#7f9db3")]))
    cv.drawRect(skia.Rect.MakeLTRB(0, 440, W, HZ + 2), sp)
    look.bloom(cv, 760, 520, 60, hx("#fff1d0"), a=0.35)
    # distant hills (parallax)
    off = road_dist(t) * 30
    xs = np.linspace(-20, W + 20, 70)
    y = HZ - 34 - 26 * np.sin((xs + off * 0.2) * 0.009) - 14 * np.sin((xs + off * 0.2) * 0.023 + 1.3)
    cv.drawPath(poly_path(np.vstack([np.stack([xs, y], 1), [[W + 20, HZ + 2], [-20, HZ + 2]]])),
                paint(hx("#4d6680")))
    # ground + road
    cv.drawRect(skia.Rect.MakeLTRB(0, HZ, W, 1000), paint(hx("#3b4a3c")))
    rp = skia.Paint()
    rp.setShader(lin_grad((0, HZ), (0, 1000), [hx("#5d6470"), hx("#2b3038")]))
    road = [(VP[0] - 14, HZ), (VP[0] + 14, HZ), (1500, 1000), (-420, 1000)]
    cv.drawPath(poly_path(road), rp)
    # edge lines
    for xe in (-420, 1500):
        cv.drawLine(VP[0] + (xe - VP[0]) * 0.012, HZ, xe * 0.92 + VP[0] * 0.08, 1000, paint(hx("#e8e4d6"), a=0.8,
                                                                                         stroke=5))
    # lane dashes streaming toward the camera (perspective z)
    d = road_dist(t)
    for k in range(12):
        z = ((k - d * 1.0) % 12) + 0.6          # distance units
        z2 = z + 0.45
        def proj(zz, x_off):
            s = 1.0 / zz
            return VP[0] + x_off * s * 300, HZ + 360 * s
        p1, p2 = proj(z, 0.0), proj(z2, 0.0)
        if p1[1] > 1000:
            continue
        w1 = 26 / z
        cv.drawPath(poly_path([(p1[0] - w1, p1[1]), (p1[0] + w1, p1[1]), (p2[0] + w1 * z / z2, p2[1]),
                               (p2[0] - w1 * z / z2, p2[1])]), paint(hx("#f2efe2"), a=0.85))
        # guard-rail posts on the right
        q1 = proj(z, 3.4)
        hpost = 140 / z
        cv.drawLine(q1[0], q1[1], q1[0], q1[1] - hpost, paint(hx("#9aa3ad"), stroke=max(2, 16 / z)))
    # rail
    cv.drawLine(VP[0] + 20, HZ - 2, 1200, 860, paint(hx("#b9c1ca"), a=0.9, stroke=6))
    # car ahead, small, drawn generic
    z = 5.5 - 1.2 * ease(lin(t, T_FLOOR, T_TIME))
    s = 1.0 / z
    cx, cy = VP[0] - 60 * s * 3, HZ + 360 * s
    w, h = 300 * s, 140 * s
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(cx - w / 2, cy - h, w, h), 14 * s, 14 * s),
                 paint(hx("#38414f")))
    cv.drawRect(skia.Rect.MakeXYWH(cx - w * 0.36, cy - h * 0.92, w * 0.72, h * 0.32), paint(hx("#1a222e")))
    for sx in (-1, 1):
        cv.drawRect(skia.Rect.MakeXYWH(cx + sx * w * 0.42 - 12 * s * 3, cy - h * 0.45, 24 * s * 3, 10 * s * 3),
                    paint(RED, a=0.8))
    # interior: headliner, A-pillars, dash
    cv.drawRect(skia.Rect.MakeLTRB(0, 0, W, 470), paint(hx("#0b0f16")))
    cv.drawPath(poly_path([(0, 440), (W, 440), (W, 480), (0, 500)]), paint(hx("#121822")))
    cv.drawPath(poly_path([(0, 450), (130, 470), (40, 1000), (0, 1000)]), paint(hx("#0d121a")))
    cv.drawPath(poly_path([(W, 450), (950, 470), (1040, 1000), (W, 1000)]), paint(hx("#0d121a")))
    dp = skia.Paint()
    dp.setShader(lin_grad((0, 850), (0, H), [hx("#1b222d"), hx("#0a0d13")]))
    cv.drawPath(poly_path([(0, 900), (300, 860), (780, 860), (W, 900), (W, H), (0, H)]), dp)
    cv.drawPath(poly_path([(0, 900), (300, 860), (780, 860), (W, 900)], close=False),
                paint(hx("#3a4556"), a=0.8, stroke=3))
    cv.restore()


def draw_hook(cv, t):
    if t > S_HOOK[1]:
        return
    k_out = ease(lin(t, T_WHAT - 0.1, T_WHAT + 0.6))
    zoom = 1 + 3.2 * k_out
    a = 1 - clamp(lin(t, T_WHAT + 0.15, T_WHAT + 0.7))
    if a <= 0:
        return
    p, g, _, _ = state(t)
    shake = 2.5 * ease(lin(t, T_FLOOR, T_FLOOR + 0.5)) * math.sin(t * 47) * math.sin(t * 13) * (1 - k_out)
    cv.save()
    cv.translate(540, 1090)
    cv.scale(zoom, zoom)
    cv.translate(-540, -1090 + shake)
    draw_world(cv, t, a)
    # gauge pod
    cv.drawCircle(540, 1090, 262, paint(hx("#06090e"), a=a))
    cv.drawCircle(540, 1090, 262, paint(hx("#2c3442"), a=a, stroke=4))
    brand.gauge(cv, 540, 1090, 214, p, vmax=30, redline=22, step_minor=1, step_major=5, label=None, unit="PSI BOOST",
                marker=SPRING if t > T_STOPS else None, digits_div=1, readout=f"{p:.0f}", alpha=a)
    cv.restore()
    ka = a * (1 - k_out)
    # floor it: pedal pill
    if ka > 0:
        pill(cv, 70, 540, "FULL THROTTLE", font("inter_xb", 30), INK, border=RED, a=ka * appear(t, T_FLOOR + 0.1),
             dot=RED, tracking=2)
        # "stops dead"
        kd = win(t, T_STOPS, T_WHAT, 0.2, 0.25) * ka
        if kd > 0:
            pill(cv, 930, 540, "STOPS DEAD", font("inter_xb", 30), INK, border=AMBER, a=kd, align="right", dot=AMBER,
                 tracking=2)
        # same number, every pull
        kc = win(t, T_SAME - 0.1, T_WHAT + 0.1, 0.2, 0.25) * ka
        items = [("PULL 1", appear(t, T_SAME, 0.2)), ("PULL 2", appear(t, T_EVERY, 0.2)),
                 ("PULL 3", appear(t, T_TIME, 0.2))]
        brand.chips(cv, kc, 1372, [(f"{n}: {P_EQ:.0f} PSI", ok) for n, ok in items], center=True)
    brand.stamp(cv, t, "WHAT STOPS IT?", T_HOLD - 0.1, dur=1.4, center=(540, 760), color=YEL,
                bg=hx("#2a2405"))


# ================================================================== LOOP + GATE cutaway
def engine_block(cv, t, a, x_off=0.0):
    if a <= 0:
        return
    x0 = 760 + x_off
    cv.saveLayerAlpha(None, int(255 * clamp(a)))
    r = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x0, 470, x0 + 260, 1100), 26, 26)
    cv.drawRRect(r, paint(hx("#2a3240")))
    cv.drawRRect(r, paint(hx("#6b778a"), stroke=4))
    p = state(t)[0]
    rpm_ph = theta(t) * 1.4
    for i, yc in enumerate((640, 880)):
        cv.drawRect(skia.Rect.MakeLTRB(x0 + 40, yc - 90, x0 + 200, yc + 90), paint(C_CUT))
        cv.drawRect(skia.Rect.MakeLTRB(x0 + 40, yc - 90, x0 + 200, yc + 90), paint(hx("#4b5566"), stroke=3))
        px = x0 + 120 + 45 * math.sin(rpm_ph + i * math.pi)
        cv.drawRect(skia.Rect.MakeLTRB(px - 10, yc - 70, px + 60, yc + 70), paint(hx("#b3bccb")))
        fire = clamp(math.sin(rpm_ph + i * math.pi + 1.2)) * clamp(p / 12)
        cv.drawRect(skia.Rect.MakeLTRB(x0 + 42, yc - 88, px - 12, yc + 88), paint(AMBER, a=0.5 * fire))
    draw_text(cv, "ENGINE", x0 + 130, 1070, font("inter_xb", 28), MUTED, align="center", tracking=4)
    cv.restore()


def draw_actuator(cv, t, a, g, p_act):
    if a <= 0:
        return
    yd, eye, phi, door = linkage(g)
    cv.saveLayerAlpha(None, int(255 * clamp(a)))
    # can body (section)
    r = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(CAN_X0, CAN_Y0, CAN_X1, CAN_Y1), 22, 22)
    cv.drawRRect(r, paint(hx("#1a2130")))
    cv.drawRRect(r, paint(C_CAN, stroke=8))
    # pressure chamber under the diaphragm
    chamber = skia.Rect.MakeLTRB(CAN_X0 + 6, yd, CAN_X1 - 6, CAN_Y1 - 6)
    cv.drawRect(chamber, paint(AMBER, a=0.12 + 0.55 * clamp(p_act / 20)))
    # spring between top wall and diaphragm cup
    top, bot = CAN_Y0 + 8, yd - 12
    n = 7
    pts = []
    for i in range(n * 2 + 1):
        u = i / (n * 2)
        x = 750 + (52 if i % 2 else -52) * (0 < i < n * 2)
        pts.append((x, top + (bot - top) * u))
    cv.drawPath(poly_path(pts, close=False), paint(CYAN, stroke=7))
    cv.drawPath(poly_path(pts, close=False), paint(hx("#ffffff"), a=0.3, stroke=2))
    # diaphragm (flexible, bowed upward under pressure) + cup
    bow = 10 * clamp(p_act / 16)
    dpath = skia.Path()
    dpath.moveTo(CAN_X0 + 6, yd + 4)
    dpath.quadTo(750, yd - bow * 2 + 4, CAN_X1 - 6, yd + 4)
    cv.drawPath(dpath, paint(hx("#20242c"), stroke=12))
    cv.drawPath(dpath, paint(hx("#9aa3b0"), stroke=4))
    cv.drawRect(skia.Rect.MakeLTRB(700, yd - 14, 800, yd), paint(hx("#b3bccb")))
    # rod (through the top wall) to the arm eye
    cv.drawLine(750, yd - 10, eye[0], eye[1], paint(hx("#d6dce6"), stroke=10))
    cv.drawLine(750, yd - 10, eye[0], eye[1], paint(hx("#ffffff"), a=0.35, stroke=3))
    # arm (outside the housing) on the hinge spindle
    cv.drawLine(HINGE[0], HINGE[1], eye[0], eye[1], paint(hx("#aab4c3"), stroke=14))
    cv.drawCircle(eye[0], eye[1], 10, paint(hx("#e0e5ec")))
    cv.drawCircle(HINGE[0], HINGE[1], 13, paint(hx("#e0e5ec")))
    cv.drawCircle(HINGE[0], HINGE[1], 5, paint(hx("#2a3140")))
    # hose port
    cv.drawRect(skia.Rect.MakeLTRB(736, CAN_Y1, 764, CAN_Y1 + 14), paint(C_CAN))
    cv.restore()


def draw_door(cv, t, a, g):
    if a <= 0:
        return
    _, _, phi, door = linkage(g)
    cv.drawLine(HINGE[0], HINGE[1], door[0], door[1], paint(hx("#000000"), a=0.4 * a, stroke=20, blur=4))
    cv.drawLine(HINGE[0], HINGE[1], door[0], door[1], paint(mix(hx("#c3cbd7"), RED, clamp(g * 1.5)), a=a, stroke=14))


def draw_hose(cv, t, a, p_act, b):
    if a <= 0:
        return
    pipe(cv, HOSE, 18, hx("#3a3f48"), a=a)
    cv.drawPath(poly_path(HOSE, close=False), paint(AMBER, a=a * (0.15 + 0.55 * clamp(p_act / 20)), stroke=6))
    # pressure pulses travelling down the hose while it fills
    kf = win(t, T_FEEDS, T_AGAINST + 0.6, 0.2, 0.4)
    if kf > 0:
        flow(cv, HOSE, t, 260, 70, AMBER, r=6, a=a * kf, seed=4)


def draw_ecu(cv, t, a, b):
    if a <= 0:
        return
    x, y, w, h = ECU_R
    ka = a * appear(t, T_COMPUTER - 0.1, 0.4)
    if ka <= 0:
        return
    r = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), 14, 14)
    cv.drawRRect(r, paint(hx("#0e1625"), a=ka))
    cv.drawRRect(r, paint(GREEN, a=ka, stroke=3))
    draw_text(cv, "ECU", x + w / 2, y + 54, font("inter_blk", 40), INK, a=ka, align="center", tracking=6)
    # wire to the solenoid
    pulse = 0.5 + 0.5 * math.sin((t - T_PULSES) * TAU * 3.0)
    on = clamp(lin(t, T_PULSES - 0.1, T_PULSES + 0.2))
    cv.drawLine(x + w / 2, y + h, SOL[0], SOL[1] - 26, paint(mix(STEEL_D, GREEN, on * pulse), a=ka, stroke=4))
    # solenoid body on the hose
    ks = a * appear(t, T_SOL - 0.1, 0.3)
    sr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(SOL[0] - 34, SOL[1] - 26, 68, 52), 10, 10)
    cv.drawRRect(sr, paint(hx("#2c3443"), a=ks))
    cv.drawRRect(sr, paint(mix(STEEL, GREEN, on * pulse), a=ks, stroke=3))
    # bleed vent: air escaping up-right
    if b > 0.01:
        vent = np.array([[SOL[0] + 34, SOL[1] - 8], [SOL[0] + 80, SOL[1] - 40], [SOL[0] + 120, SOL[1] - 60]])
        flow(cv, vent, t, 140 + 300 * pulse, 22, hx("#cfe8ff"), r=5, a=ks * clamp(b / 0.2), seed=9)


def draw_cutaway(cv, t):
    k_in = ease(lin(t, T_WHAT + 0.15, T_WHAT + 0.75))
    k_out = 1 - current.ending_k(t)
    a = k_in * k_out
    if a <= 0:
        return
    p, g, b, mode = state(t)
    p_act = p * (1 - b)
    th = theta(t)
    run = mode == "run"
    hot = clamp((p - 20) / 22) if run else 0.0
    broke = clamp(lin(t, T_BROKE, T_BROKE + 0.15)) * (1 - clamp(lin(t, T_PARTS - 0.4, T_PARTS + 0.1)))
    k_gate = appear(t, T_DOOR - 0.15, 0.4) if t > T_PARTS - 0.5 else 0.0
    k_act = appear(t, T_ROD - 0.15, 0.4) if t > T_PARTS - 0.5 else 0.0
    k_hose = appear(t, T_HOSE - 0.15, 0.4) if t > T_HOW - 0.5 else 0.0
    eng_out = ease(lin(t, T_PARTS - 0.2, T_PARTS + 0.7))
    shake = (6 * hot + 10 * broke * (1 - lin(t, T_BROKE, T_BROKE + 0.8))) * math.sin(t * 53)
    cv.save()
    cv.translate(shake, 0)
    cv.saveLayerAlpha(None, int(255 * clamp(a)))
    # pipes
    boost_pipe(cv, 1, p=p)
    duct(cv, 1)
    downpipe(cv, 1)
    bypass(cv, k_gate)
    # housings + wheels + shaft
    cv.drawRect(skia.Rect.MakeLTRB(CX - 22, CY + CR, CX + 22, TY - TR), paint(hx("#9aa3b0")))
    cv.drawRect(skia.Rect.MakeLTRB(CX - 70, CY + CR + 26, CX + 70, TY - TR - 26), paint(hx("#2c3443")))
    cv.drawRect(skia.Rect.MakeLTRB(CX - 70, CY + CR + 26, CX + 70, TY - TR - 26), paint(STEEL, stroke=3))
    housing(cv, CX, CY, CR, 1)
    housing(cv, TX, TY, TR, 1, hot=hot)
    blade_wheel(cv, CX, CY, WR - 10, th, 7, 1, blur=clamp(p / 25))
    blade_wheel(cv, TX, TY, WR, -th * 1.0, 9, 1, glow=hot, sweep=-0.5, blur=clamp(p / 25))
    # flows: air (cyan) and exhaust (amber)
    sp = 120 + 22 * p
    air_c = lambda u: mix(CYAN, mix(CYAN, AMBER, clamp((p - 6) / 14)), clamp(u * 1.6))
    flow(cv, AIR_PATH, t, sp, 40, CYAN, r=6, color_at=air_c, seed=1)
    f_byp = 0.75 * g if k_gate > 0 else 0.0
    spacing_main = 36 / max(0.25, 1 - f_byp)
    flow(cv, EXH_MAIN, t, sp * 1.1, spacing_main, EXH_HOT, r=7, color_at=lambda u: exh_col(1 - u * 0.6), seed=2)
    if f_byp > 0.02:
        flow(cv, EXH_BYP, t, sp * 1.25, 34 / f_byp, EXH_HOT, r=7, color_at=lambda u: exh_col(1 - u * 0.5),
             a=clamp(f_byp * 4), seed=3)
    # engine (what/problem) sits on the pipe ends, slides out to the right at "parts"
    engine_block(cv, t, 1 - eng_out, x_off=300 * eng_out)
    if broke > 0:
        for i in range(6):
            an = 0.6 + i * 1.07
            pts = [(TX + 15 * math.cos(an), TY + 15 * math.sin(an)),
                   (TX + 60 * math.cos(an + 0.25), TY + 60 * math.sin(an + 0.25)),
                   (TX + 140 * math.cos(an - 0.1), TY + 140 * math.sin(an - 0.1))]
            cv.drawPath(poly_path(pts, close=False), paint(hx("#fff2d0"), a=broke, stroke=4))
        cv.drawCircle(TX, TY, 260, paint(hx("#ffd8a0"), a=0.6 * broke * (1 - lin(t, T_BROKE, T_BROKE + 0.5)),
                                         blur=60))
    # wastegate parts
    draw_door(cv, t, k_gate, g)
    draw_hose(cv, t, k_hose, p_act, b)
    draw_actuator(cv, t, k_act, g, p_act if t > T_FEEDS else 0.0)
    draw_ecu(cv, t, 1, b)
    # pipe-end tags
    kt = eng_out
    if kt > 0:
        draw_text(cv, "TO ENGINE", 930, OUT_Y0 - 26, font("inter_sb", 22), MUTED, a=kt, align="right", tracking=2)
        draw_text(cv, "FROM ENGINE", 930, DUCT_Y0 - 26, font("inter_sb", 22), MUTED, a=kt, align="right", tracking=2)
    draw_text(cv, "TO TAILPIPE", DP_X1 + 26, 1340, font("inter_sb", 22), MUTED, a=1 - clamp(lin(t, T_DOOR - 0.4,
                                                                                               T_DOOR)),
              tracking=2)
    cv.restore()
    cv.restore()


# ================================================================== overlays
def draw_loop_ring(cv, t):
    """MORE BOOST -> MORE EXHAUST -> FASTER TURBINE, feeding back."""
    k = win(t, T_MBOOST - 0.1, T_PARTS - 0.1, 0.25, 0.35) * (1 - current.ending_k(t))
    if k <= 0:
        return
    names = [("MORE BOOST", T_MBOOST), ("MORE EXHAUST", T_MEXH), ("FASTER TURBINE", T_TURB1)]
    f = font("inter_xb", 26)
    ws = [text_w(n, f, 1.5) + 40 for n, _ in names]
    gap = 46
    x = 540 - (sum(ws) + gap * 2) / 2
    y = 362
    run = clamp(lin(t, T_LEFT, T_BROKE))
    spin = (t - T_MBOOST) * (1.2 + 5 * run ** 2)
    centers = []
    for i, ((n, tn), w) in enumerate(zip(names, ws)):
        ki = appear(t, tn, 0.3) * k
        lit = 0.5 + 0.5 * math.cos(spin * TAU / 3 - i * TAU / 3) if t > T_FASTER else 1.0
        c = mix(AMBER, RED, run)
        pill(cv, x, y, n, f, INK, border=mix(STEEL_D, c, lit), a=ki, tracking=1.5)
        centers.append((x, w))
        if i < 2:
            ka = appear(t, names[i + 1][1], 0.3) * k
            ax = x + w + 8
            cv.drawLine(ax, y, ax + gap - 18, y, paint(c, a=ka, stroke=4))
            arrow_head(cv, [(ax, y), (ax + gap - 14, y)], c, size=16, a=ka)
        x += w + gap
    # return arrow under the row
    kr = appear(t, T_FASTER, 0.4) * k
    if kr > 0:
        x0 = centers[0][0] + centers[0][1] / 2
        x1 = centers[2][0] + centers[2][1] / 2
        c = mix(AMBER, RED, run)
        pts = [(x1, y + 30), (x1, y + 64), (x0, y + 64), (x0, y + 34)]
        cv.drawPath(poly_path(pts, close=False), paint(c, a=kr, stroke=4))
        arrow_head(cv, [(x0, y + 64), (x0, y + 32)], c, size=16, a=kr)


def draw_force_bars(cv, t):
    k = win(t, T_PUSHING - 0.2, T_END, 0.3, 0.3) * (1 - current.ending_k(t))
    if k <= 0:
        return
    p, g, b, _ = state(t)
    pa = p * (1 - b)
    spring = SPRING + STROKE * g
    x0, x1 = 250, 900
    f = font("inter_xb", 24)
    for i, (name, v, c, tp) in enumerate([("BOOST", pa, AMBER, T_PUSH1), ("SPRING", spring, CYAN, T_PUSH2)]):
        y = 396 + 42 * i
        fl = win(t, tp - 0.1, tp + 0.8, 0.1, 0.4)
        draw_text(cv, name, x0 - 16, y + 9, f, INK, a=k, align="right", tracking=1)
        cv.drawLine(x0, y, x1, y, paint(hx("#263043"), a=k, stroke=20))
        xe = x0 + (x1 - x0) * clamp(v / 25)
        if fl > 0:
            cv.drawLine(x0, y, xe, y, paint(c, a=0.8 * k * fl, stroke=34, blur=10))
        cv.drawLine(x0, y, xe, y, paint(c, a=k, stroke=20))


GR = (560, 640, 330, 220)          # boost trace graph plot rect
G_T0, G_T1 = T_FEEDS - 0.8, T_LONGER + 0.9


def draw_trace(cv, t):
    k = win(t, T_HOSE, T_END, 0.3, 0.3) * (1 - current.ending_k(t))
    if k <= 0:
        return
    gx, gy, gw, gh = GR
    cv.saveLayerAlpha(None, int(255 * k))
    brand.graph_box(cv, GR, "BOOST, PSI", xlabel="TIME")

    def X(tt):
        return gx + gw * (tt - G_T0) / (G_T1 - G_T0)

    def Y(pp):
        return gy + gh * (1 - pp / 26)
    for v in (10, 20):
        cv.drawLine(gx, Y(v), gx + gw, Y(v), paint(hx("#233044"), stroke=1.5))
        draw_text(cv, str(v), gx - 8, Y(v) + 7, font("inter_sb", 18), MUTED, align="right")
    # spring line
    ys = Y(SPRING)
    p_ = paint(CYAN, a=0.9, stroke=3)
    p_.setPathEffect(skia.DashPathEffect.Make([12, 8], 0))
    cv.drawLine(gx, ys, gx + gw, ys, p_)
    draw_text(cv, "SPRING", gx + 6, ys - 10, font("inter_xb", 18), CYAN, tracking=2)
    # ghost: no wastegate (runs away)
    kg = appear(t, T_BEATS + 0.3, 0.5)
    if kg > 0 and t > T_BEATS:
        tt = np.linspace(T_BEATS, min(t, T_BEATS + 3.0), 40)
        s0 = float(np.interp(T_BEATS, S3_KEYS_T, S3_KEYS_S))
        _s, _P, _ = sim(SPRING, 0.0, 1.0, 0.0, False, 0.5, ds=0.005)
        pts = [(X(x), Y(min(26.5, float(np.interp((x - T_BEATS) * 0.3, _s, _P))))) for x in tt]
        gp = paint(RED, a=0.9 * kg, stroke=4)
        gp.setPathEffect(skia.DashPathEffect.Make([10, 8], 0))
        cv.drawPath(poly_path(pts, close=False), gp)
        if t > T_BEATS + 0.6:
            draw_text(cv, "NO GATE", X(T_BEATS + 1.2), gy - 14 + 30, font("inter_xb", 18), RED, a=kg, tracking=2)
    # live trace
    t_now = min(t, G_T1)
    if t_now > G_T0:
        tt = np.linspace(G_T0, t_now, max(2, int((t_now - G_T0) * 12)))
        pts = [(X(x), Y(state(x)[0])) for x in tt]
        brand.curve(cv, pts, AMBER, width=5)
        brand.dot(cv, pts[-1][0], pts[-1][1], AMBER)
    cv.restore()


def draw_labels(cv, t):
    ke = 1 - current.ending_k(t)
    lab = lambda txt, anc, pos, c, t0, t1, al="left": brand.label(cv, t, txt, anc, pos, c, t0, min(t1, T_END)) \
        if ke > 0 else None
    lab("COMPRESSOR", (CX - 80, CY - 70), (75, 450), CYAN, T_WG1, T_PARTS)
    lab("TURBINE", (TX - 60, TY + 70), (75, 1230), AMBER, T_TURB1 - 0.1, T_DOOR)
    lab("WASTEGATE", (600, 1062), (420, 1300), RED, T_DOOR - 0.05, T_HOSE)
    brand.label(cv, t, "ROD", (765, 1160), (930, 1110), STEEL, T_ROD - 0.05, T_HOSE, align="right")
    lab("ACTUATOR CAN", (668, 1170), (560, 880), STEEL, T_CAN - 0.05, T_HOSE)
    lab("DIAPHRAGM", (690, linkage(0)[0] + 2), (420, 1360), INK, T_DIA - 0.05, T_HOSE)
    lab("SPRING", (720, 1200), (420, 1240), CYAN, T_SPRING - 0.05, T_HOSE)
    lab("BOOST HOSE", (110, 1100), (75, 1300), AMBER, T_HOSE - 0.05, T_RE)
    if T_PARTS < t < T_KEY + 0.6:
        pass


def draw_status(cv, t):
    ke = (1 - current.ending_k(t))
    if t < T_WHAT + 0.5 or ke <= 0:
        return
    p, g, b, mode = state(t)
    k = appear(t, T_WHAT + 0.5, 0.4) * ke
    if mode == "run" and t > T_LEFT:
        brand.status_pill(cv, k, "NOTHING HOLDING IT BACK", RED)
    elif t > T_PARTS + 0.3:
        if b > 0.02:
            brand.status_pill(cv, k, "ECU BLEEDING THE HOSE", GREEN)
        elif g > 0.06:
            brand.status_pill(cv, k, "WASTEGATE OPEN", RED)
        else:
            brand.status_pill(cv, k, "WASTEGATE SHUT", CYAN)
    else:
        brand.status_pill(cv, k, "TURBO SPOOLING", AMBER)
    pv = min(p, 99)
    brand.readout(cv, k, f"{pv:.1f}", "PSI BOOST", frac=pv / 30, bar_color=p_col(p), marker_frac=SPRING / 30)
    if t > T_FEEDS - 0.3:
        brand.note(cv, "ANIMATION SLOWED", k * 0.9)
    elif t > T_PARTS:
        brand.note(cv, "EXAMPLE: 15 PSI SPRING", k * 0.9)


def draw_stamps(cv, t):
    brand.stamp(cv, t, "OVERSPEED", T_BROKE, dur=1.0, center=(540, 400), color=RED)
    brand.stamp(cv, t, "WHO OPENS IT?", T_WHO - 0.1, dur=1.4, center=(540, 400), color=YEL, bg=hx("#2a2405"))
    brand.stamp(cv, t, "THE BOOST ITSELF", T_KEY + 0.05, dur=1.6, center=(540, 400), color=RED)
    brand.stamp(cv, t, "EXHAUST SKIPS THE TURBINE", T_SKIPS - 0.05, dur=1.5, center=(540, 880), color=AMBER,
                bg=hx("#2a1c05"))
    brand.stamp(cv, t, "MORE BOOST", T_LONGER - 0.2, dur=1.4, center=(540, 410), color=GREEN, bg=hx("#06281a"))


def draw(cv, t):
    draw_hook(cv, t)
    draw_cutaway(cv, t)
    draw_loop_ring(cv, t)
    draw_trace(cv, t)
    draw_force_bars(cv, t)
    draw_labels(cv, t)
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


def _engine(t0, t1, rpm0, rpm1, seed=1):
    """Generic 4-cylinder engine pulling through the rev range (firing order 2 per rev)."""
    rng = np.random.default_rng(seed)
    N = int((t1 - t0) * SR)
    tt = np.arange(N) / SR
    u = tt / max(1e-6, tt[-1])
    rpm = rpm0 + (rpm1 - rpm0) * (1 - (1 - u) ** 1.6)
    ph = TAU * np.cumsum(rpm / 60.0) / SR
    x = np.zeros(N)
    for o, aa in {1.0: 0.25, 2.0: 1.0, 4.0: 0.45, 6.0: 0.22, 8.0: 0.12}.items():
        x += aa * np.sin(o * ph + o)
    x += _bp(rng.standard_normal(N), 300, 2500) * (0.5 + 0.5 * np.cos(2 * ph)) ** 3 * 0.8
    x = np.tanh(1.2 * x)
    env = np.minimum(1, tt / 0.15) * np.minimum(1, (tt[-1] - tt) / 0.4)
    return _norm(x * env, 0.85)


def _whistle():
    """Turbo whistle over the whole video: pitch from the model's boost, level by scene."""
    N = int(T_TOTAL * SR)
    tt = np.arange(N) / SR
    ps = np.interp(tt, _TS, _PS)
    f = 1800 + 160 * np.clip(ps, 0, 40)
    ph = TAU * np.cumsum(f) / SR
    lvl = np.interp(tt, [0, T_FLOOR, T_STOPS, T_WHAT, T_PROB, T_BROKE, T_BROKE + 0.05, T_FEEDS, T_FEEDS + 2,
                         T_END, T_END + 0.5],
                    [0.05, 0.1, 0.5, 0.4, 0.3, 0.9, 0.0, 0.0, 0.25, 0.25, 0.0])
    x = (np.sin(ph) + 0.3 * np.sin(2.01 * ph)) * lvl * np.clip(ps / 15, 0, 1.5)
    return _norm(x, 0.6)


def _rush(dur=1.4, seed=5):
    """Exhaust rushing through the opened bypass."""
    rng = np.random.default_rng(seed)
    N = int(dur * SR)
    tt = np.arange(N) / SR
    e = (1 - np.exp(-tt / 0.08)) * np.exp(-tt / 0.6)
    return _norm(_bp(rng.standard_normal(N), 150, 1800) * e, 0.8)


def _crash():
    rng = np.random.default_rng(11)
    N = int(1.4 * SR)
    tt = np.arange(N) / SR
    x = _bp(rng.standard_normal(N), 800, 9000) * np.exp(-tt / 0.18)
    for f0 in (1730, 2610, 3890, 5170):
        x += 0.4 * np.sin(TAU * f0 * tt) * np.exp(-tt / 0.35)
    return _norm(x, 0.9)


def _sol_tick():
    N = int(0.05 * SR)
    tt = np.arange(N) / SR
    x = np.sin(TAU * 2200 * tt) * np.exp(-tt / 0.006) + 0.5 * np.sin(TAU * 900 * tt) * np.exp(-tt / 0.01)
    return _norm(x, 0.8)


def _make_sfx():
    import soundfile as sf
    os.makedirs(SFX_DIR, exist_ok=True)
    clips = {
        "pull1": _engine(0, T_WHAT + 0.6, 2400, 5600, 1),
        "pull2": _engine(T_PROB, T_BROKE + 0.05, 3800, 7200, 2),
        "pull3": _engine(T_FEEDS, T_END + 0.3, 2600, 5200, 3),
        "whistle": _whistle(),
        "rush": _rush(),
        "crash": _crash(),
        "soltick": _sol_tick(),
    }
    for name, x in clips.items():
        sf.write(os.path.join(SFX_DIR, f"{name}.wav"), x, SR)


BEAT_ANCHOR = T_BEATS
MUSIC_START = T_WHAT


def sound():
    _make_sfx()
    sfx = [(0.0, "pull1", 0.3), (0.0, "whistle", 0.5), (T_STOPS, "clunk", 0.3), (T_SAME, "tick", 0.3),
           (T_EVERY, "tick", 0.3), (T_TIME, "tick", 0.3), (T_HOLD - 0.15, "impact", 0.35),
           (T_WHAT - 0.1, "whoosh_big", 0.35), (T_PROB, "pull2", 0.22), (T_MEXH, "tick", 0.25),
           (T_TURB1, "tick", 0.25), (T_BROKE, "crash", 0.55), (T_BROKE, "impact_long", 0.4),
           (T_PARTS - 0.1, "whoosh_down", 0.3), (T_DOOR - 0.05, "clunk", 0.3), (T_ROD - 0.05, "tick", 0.25),
           (T_CAN - 0.05, "clunk", 0.25), (T_SPRING - 0.05, "tick", 0.25), (T_HOSE - 0.1, "whoosh_up", 0.25),
           (T_FEEDS, "pull3", 0.14), (T_FEEDS, "hiss", 0.2), (T_WHO - 0.1, "impact", 0.3),
           (T_KEY - 0.1, "whoosh_down", 0.3), (T_BEATS, "clunk", 0.4), (T_SWINGS, "rush", 0.45),
           (T_SKIPS, "rush", 0.35), (T_EASES, "clunk", 0.2), (T_SETTLES, "tick", 0.25),
           (T_ECU - 0.1, "whoosh_up", 0.25), (T_COMPUTER - 0.1, "tick", 0.25), (T_BLEEDS, "hiss", 0.35),
           (T_LONGER - 0.2, "impact", 0.3)]
    tk = T_PULSES
    while tk < T_OUTRO - 0.2:
        sfx.append((tk, "soltick", 0.2))
        tk += 1 / 3.0
    return {"build": (T_RE, T_BEATS), "drop": (T_BEATS, T_OUTRO - 0.05), "sfx": sfx, "music_gain": 0.6}
