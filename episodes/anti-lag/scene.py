"""Anti-lag visuals + sound plan. Every cue is tied to a narration word via F(line, word).

Scenes
  HOOK    (hook)          night forest stage, a rally car lifts for a corner: BANG, flames out of the exhaust; ON PURPOSE?
  SYSTEM  (what..road)    x-ray of a four-cylinder engine + turbo. Cylinders run a real 1-3-4-2 four-stroke cycle;
                          every exhaust stroke sends a gas packet down its runner to the turbine.
          problem/lag     full throttle -> lift (throttle shuts, packets thin, turbo spins down) -> back on (slow spool);
                          a graph prints turbo speed and brackets TURBO LAG.
          how             anti-lag staged: throttle cracks open, extra fuel, spark fires late (after top dead centre).
          key             packets leave still burning and explode in the manifold right in front of the turbine (BANG).
          result          graph: red anti-lag trace never drops. NO LAG.
          cost            manifold and turbine glow; heat bar climbs; system switches itself off.
          road            Ford's road version: throttle open, no fuel, just air pumped through (cyan packets).
  OUTRO   (outro)         back on the stage, one last bang, into the end card (loops to frame 0).

Model: turbo speed w(t) is a first-order spool model, dw/dt = (E - w) / tau, where E is the exhaust energy of the
current mode (full throttle 1, coasting ~0.08, anti-lag ~0.9, air only ~0.55); spooling up is slower than slowing
down. Relative units, no numbers on screen. Engine slowed to 0.75 rev/s (noted on screen).
"""
import math
import os

import numpy as np
import skia

from ev import brand, current, look
from ev.current import tl
from ev.gfx import *
from ev.parts import arrow_head, flow, path_len, pipe, point_at, rev, spline, wheel

F, L = tl.find, tl.line
T_TOTAL = tl.total
T_END, T_TOPIC = current.t_end, current.t_topic
T_HOOK_OUT = current.hook_out

# ================================================================== cue times
T_BANG = F("hook", "bang")
T_SPIT = F("hook", "spit")
T_FIRE0 = F("hook", "fire")
T_LIFTS = F("hook", "lifts")
T_PURPOSE = F("hook", "purpose.")
T_WHY = F("hook", "why?")
T_WHAT = L("what")["start"]
T_EXHAUST0 = F("what", "exhaust.")
T_PROB = L("problem")["start"]
T_TURBO1 = F("problem", "turbo")
T_GAS1 = F("problem", "gas")
T_LIFT1 = F("problem", "lift")
T_CORNER = F("problem", "corner,")
T_DIES = F("problem", "dies")
T_SLOWS = F("problem", "slows.")
T_LAG = L("lag")["start"]
T_BACK1 = F("lag", "back")
T_WAIT = F("lag", "wait")
T_LAGW = F("lag", "lag.")
T_RE = L("rehook")["start"]
T_FOOT = F("rehook", "foot")
T_OFF = F("rehook", "off")
T_HOW = L("how")["start"]
T_CHEATS = F("how", "cheats.")
T_THROT = F("how", "throttle")
T_CRACK = F("how", "cracked")
T_FUEL = F("how", "fuel,")
T_LATE = F("how", "late.")
T_KEY = L("key")["start"]
T_BURN = F("key", "burning")
T_LEAVES = F("key", "leaves")
T_EXPL = F("key", "explodes")
T_MANI = F("key", "manifold,")
T_FRONT = F("key", "front")
T_TURBINE = F("key", "turbine.")
T_BANGW = F("key", "bang.")
T_BLAST = F("key", "blast")
T_SPIN2 = F("key", "spinning.")
T_RES = L("result")["start"]
T_BACK2 = F("result", "back")
T_BOOST = F("result", "boost")
T_NOLAG = F("result", "no")
T_COST = L("cost")["start"]
T_HEAT = F("cost", "heat.")
T_BRUTAL = F("cost", "brutal")
T_TURBO3 = F("cost", "turbo")
T_MANI3 = F("cost", "manifold,")
T_SWOFF = F("cost", "switch")
T_HOT = F("cost", "hot.")
T_ROAD = L("road")["start"]
T_FORD = F("road", "Ford's")
T_GENTLE = F("road", "gentler.")
T_OPEN3 = F("road", "open,")
T_NOFUEL = F("road", "no")
T_AIR = F("road", "air")
T_OUTRO = L("outro")["start"]

# ================================================================== engine model
RPS = 0.75                       # crank revolutions per second (animation slowed)
FIRE_OFF = [0, 540, 180, 360]    # cylinders 1..4 (left to right); firing order 1-3-4-2, every 180 degrees
CYL_X = [300, 390, 480, 570]
BORE_W = 74
HEAD_T, HEAD_B = 905, 955
PIST_TDC, STROKE = 972, 84
SPARK_NORMAL, SPARK_LATE = -12.0, 70.0      # degrees of the cycle (0 = top dead centre, firing)


def crank_deg(t):
    return 360.0 * RPS * t


def cyc(i, t):
    """Cycle angle 0..720 of cylinder i: 0-180 power, 180-360 exhaust, 360-540 intake, 540-720 compression."""
    return (crank_deg(t) - FIRE_OFF[i]) % 720.0


def piston_y(c):
    th = math.radians(c)
    r, l = STROKE / 2, STROKE * 1.7
    x = r * (1 - math.cos(th)) + (l - math.sqrt(l * l - (r * math.sin(th)) ** 2))
    return PIST_TDC + x


# ================================================================== modes
# (t0, mode): full | coast | stage (anti-lag being set up in the "how" beat) | als | air | off
MODES = [(0.0, "full"), (T_LIFT1, "coast"), (T_BACK1, "full"), (T_OFF, "coast"), (T_CHEATS, "stage"),
         (T_KEY, "als"), (T_BACK2, "full"), (T_COST + 0.1, "als"), (T_SWOFF + 0.2, "coast"), (T_ROAD, "air"),
         (T_OUTRO, "full")]


def mode(t):
    m = MODES[0][1]
    for t0, mm in MODES:
        if t >= t0:
            m = mm
    return m


def throttle_open(t):
    """0 shut .. 1 wide open (plate angle), eased between modes."""
    tgt = {"full": 1.0, "coast": 0.0, "stage": 0.0, "als": 0.24, "air": 0.24, "off": 0.0}
    v = tgt["full"]
    for t0, m in MODES:
        if t < t0:
            break
        g = tgt[m]
        if m == "stage":
            g = 0.24 * ease(lin(t, T_CRACK - 0.1, T_CRACK + 0.3))
        dur = 0.18 if g < v else 0.35
        v = v + (g - v) * ease(lin(t, t0, t0 + dur))
    return v


def energy(t):
    m = mode(t)
    if m == "full":
        return 1.0
    if m == "coast" or m == "off":
        return 0.08
    if m == "stage":
        return 0.08 + 0.12 * lin(t, T_CRACK, T_FUEL) + 0.25 * lin(t, T_LATE, T_KEY)
    if m == "als":
        return 0.92
    return 0.86                    # air only (Ford road-car version)


DT = 1 / 120
_TG = np.arange(0, T_TOTAL + 1, DT)


def _spool(E_fn, tg, w0=1.0, resets=()):
    w = np.zeros(len(tg))
    x = w0
    for i, tt in enumerate(tg):
        for tr, xr in resets:
            if abs(tt - tr) < DT / 2:
                x = xr
        e = E_fn(float(tt))
        tau = 1.25 if e > x else 0.75
        x += DT * (e - x) / tau
        w[i] = x
    return w


_W = _spool(energy, _TG, resets=[(round(T_ROAD / DT) * DT, 0.86)])   # road beat: a different car, already spinning


def omega(t):
    return float(np.interp(t, _TG, _W))


_TH = np.cumsum(_W) * DT * 13.0


def turbo_th(t):
    return float(np.interp(t, _TG, _TH))


# ------------------------------------------------------------------ exhaust packets
def _events():
    """(cylinder, t exhaust valve opens, kind) for every exhaust stroke in the video."""
    ev = []
    for i in range(4):
        k = 0
        while True:
            deg = FIRE_OFF[i] + 180 + 720 * k
            te = deg / (360.0 * RPS)
            if te > T_TOTAL:
                break
            k += 1
            m = mode(te)
            if m == "full":
                kind = "hot"
            elif m == "stage":
                kind = "flame" if te >= T_LATE - 0.15 else ("rich" if te >= T_FUEL - 0.1 else ("air" if te >= T_CRACK else "cold"))
            elif m == "als":
                kind = "flame"
            elif m == "air":
                kind = "air"
            else:
                kind = "cold"
            ev.append((i, te, kind))
    return ev


EVENTS = _events()
V_GAS = 330.0          # px/s along a runner (slowed)

# ------------------------------------------------------------------ layout
PJ = Proj(470, 610, 1.0, yaw=70, pitch=22)
AX = (0.0, 0.0)
TURB = dict(nose=-178.0, back=-112.0, hub=lambda s: 12 + 46 * s ** 2.0,
            tip=lambda s: 44 + 18 * clamp((s - 0.35) / 0.5) ** 2 * (3 - 2 * clamp((s - 0.35) / 0.5)), nb=11, bp=62.0)
COMP = dict(nose=192.0, back=112.0, hub=lambda s: 13 + 58 * s ** 2.2,
            tip=lambda s: 50 + 26 * clamp((s - 0.3) / 0.6) ** 2 * (3 - 2 * clamp((s - 0.3) / 0.6)), nb=7, bp=76.0)
T_HOUSE = ([-232, -185, -172, -160, -142, -122, -108, -100], [34, 34, 52, 84, 98, 96, 78, 50])
C_HOUSE = ([100, 108, 122, 142, 160, 176, 195, 290], [50, 82, 110, 112, 88, 66, 58, 58])
CTR_HOUSE = ([-100, -88, 88, 100], [44, 50, 50, 44])
TURB_C = hx("#6c6866")
COMP_C = hx("#a9b6c8")

TURB_CEN = np.array(PJ(-145, 0, 0))
COMP_CEN = np.array(PJ(150, 0, 0))
TURB_IN = TURB_CEN + np.array([0, 112])          # exhaust enters the turbine housing from below
COLL = np.array([TURB_IN[0] + 10, 790.0])        # collector, right in front of the turbine
RUNNERS = []
for _cx in CYL_X:
    px = _cx - 18
    RUNNERS.append(spline([(px, HEAD_T + 6), (px, 858), (px - 0.25 * (px - COLL[0]), 822),
                           (COLL[0] + 0.25 * (px - COLL[0]), 800), tuple(COLL), tuple(TURB_IN)], 120))
RUN_TO_COLL = [path_len(r[:int(len(r) * 0.8)]) for r in RUNNERS]
EXH_OUT = spline([tuple(PJ(-232, 0, 0)), (180, 572), (120, 600), (80, 680)], 60)
AIR_IN = np.array([(930, 676), tuple(PJ(330, 0, 0)), tuple(PJ(205, 0, 0))])
CHARGE = spline([tuple(COMP_CEN + np.array([0, 100])), (COMP_CEN[0] + 20, 760), (735, 820), (735, 862),
                 (700, 905), (640, 912)], 100)
THR_PT, _ = point_at(CHARGE, path_len(CHARGE) * 0.56)
PLENUM = np.array([[640, 912], [250, 912]])


SYS_S, SYS_PIV = 1.1, (520.0, 1120.0)       # the system view is drawn scaled up about this pivot


def S(p):
    """Screen point of a system-layout point (after the system scale)."""
    p = np.asarray(p, float)
    return tuple(np.array(SYS_PIV) + (p - np.array(SYS_PIV)) * SYS_S)


# ================================================================== drawing helpers
def flame_col(u):
    """0 = white-hot core .. 1 = deep red edge."""
    if u < 0.35:
        return mix(hx("#fff3c4"), YEL, u / 0.35)
    if u < 0.7:
        return mix(YEL, hx("#ff8a1f"), (u - 0.35) / 0.35)
    return mix(hx("#ff8a1f"), RED, (u - 0.7) / 0.3)


def draw_flame(cv, x, y, dx, dy, size, age, seed=0, a=1.0):
    """Burst of flame pointing (dx, dy). age 0..1 over the burst's life."""
    if a <= 0 or age >= 1 or age < 0:
        return
    rng = np.random.default_rng(seed)
    grow = eout(clamp(age * 3.5))
    fade = 1 - clamp((age - 0.35) / 0.65)
    d = np.array([dx, dy], float)
    d /= np.linalg.norm(d) + 1e-9
    nrm = np.array([-d[1], d[0]])
    n = 16
    for k in range(n):
        u = k / (n - 1)
        r = size * (0.55 - 0.32 * u) * (0.75 + 0.5 * grow)
        dist = size * 1.7 * u * grow
        wob = math.sin(age * 40 + k * 1.7 + seed) * size * 0.12 * u
        jit = rng.uniform(-0.1, 0.1) * size
        p = np.array([x, y]) + d * dist + nrm * (wob + jit)
        c = flame_col(0.15 + 0.85 * u)
        cv.drawCircle(p[0], p[1], r * 1.8, paint(c, a=0.28 * a * fade, blur=r * 0.8))
        cv.drawCircle(p[0], p[1], r, paint(c, a=0.85 * a * fade))
    cv.drawCircle(x, y, size * 0.5 * (0.7 + 0.5 * grow), paint(hx("#fff6dc"), a=a * fade))
    cv.drawCircle(x, y, size * 1.9, paint(hx("#ff8a1f"), a=0.25 * a * fade, blur=size * 0.9))


def draw_turbo(cv, t, a=1.0, hot=0.0, hl_t=0.0, hl_c=0.0):
    if a <= 0:
        return
    cv.saveLayerAlpha(None, int(255 * clamp(a)))
    th = turbo_th(t)
    rev(cv, PJ, "x", AX, *T_HOUSE, mix(hx("#5a5350"), hx("#ff5a1a"), 0.5 * hot), fill_a=0.14,
        edge=mix(hx("#9c8f88"), hx("#ff8a3d"), hot), edge_w=1.6, glow=0.6 * hot)
    if hot > 0:
        cv.drawCircle(TURB_CEN[0], TURB_CEN[1], 110, paint(hx("#ff6a1a"), a=0.32 * hot, blur=40))
    wheel(cv, PJ, "x", AX, TURB["nose"], TURB["back"], TURB["hub"], TURB["tip"], TURB["nb"], -th,
          mix(TURB_C, hx("#c0552a"), 0.5 * hot), blade=mix(hx("#8c8784"), hx("#ff9a4a"), 0.6 * hot), twist=-0.5,
          bp_r=TURB["bp"], rim=mix(AMBER, YEL, hl_t), rim_a=0.45 + 0.5 * max(hot, hl_t), blur=2 if omega(t) > 0.4 else 0)
    rev(cv, PJ, "x", AX, *CTR_HOUSE, hx("#3e4a5e"))
    rev(cv, PJ, "x", AX, [-112, 112], [9, 9], STEEL)
    rev(cv, PJ, "x", AX, *C_HOUSE, hx("#8da2c0"), fill_a=0.12, edge=hx("#9fb6d8"), edge_w=1.4)
    wheel(cv, PJ, "x", AX, COMP["nose"], COMP["back"], COMP["hub"], COMP["tip"], COMP["nb"], -th, COMP_C,
          blade=hx("#d3dcea"), twist=0.75, splitters=True, bp_r=COMP["bp"], rim=mix(CYAN, YEL, hl_c),
          rim_a=0.45 + 0.5 * hl_c, blur=2 if omega(t) > 0.4 else 0)
    cv.restore()


def draw_throttle(cv, t, a):
    k = throttle_open(t)
    cx, cy = THR_PT
    ang = math.radians(90 * (1 - k) * 0.92)       # shut = across the pipe (pipe runs ~vertical here)
    r = 34
    dx, dy = r * math.cos(ang), r * math.sin(ang)
    # plate across a vertical pipe: shut -> horizontal line
    c = mix(RED, hx("#d6dee9"), clamp(k * 2.5))
    p0 = (cx - r * math.cos(math.radians(90 * k)), cy - r * math.sin(math.radians(90 * k)))
    p1 = (cx + r * math.cos(math.radians(90 * k)), cy + r * math.sin(math.radians(90 * k)))
    cv.drawLine(p0[0], p0[1], p1[0], p1[1], paint(c, a=a * 0.45, stroke=18, blur=8))
    cv.drawLine(p0[0], p0[1], p1[0], p1[1], paint(c, a=a, stroke=8, cap=skia.Paint.kRound_Cap))
    cv.drawCircle(cx, cy, 8, paint(hx("#0b111c"), a=a))
    cv.drawCircle(cx, cy, 8, paint(c, a=a, stroke=3))


def chamber_state(i, t):
    """What is inside cylinder i: ('burn', k) flame, ('gas', k) hot gas, ('air', k) fresh charge, plus fuel."""
    c = cyc(i, t)
    m = mode(t)
    fuel = m in ("als",) or (m == "stage" and t >= T_FUEL)
    late = m == "als" or (m == "stage" and t >= T_LATE)
    burning = m in ("full", "als", "stage") and not (m == "stage" and t < T_FUEL)
    return c, m, fuel, late, burning


def draw_engine(cv, t, a=1.0):
    if a <= 0:
        return
    cv.saveLayerAlpha(None, int(255 * clamp(a)))
    x0, x1 = CYL_X[0] - 62, CYL_X[-1] + 62
    # block + head
    blk = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x0, HEAD_B, x1, 1120), 16, 16)
    p = skia.Paint(AntiAlias=True)
    p.setShader(lin_grad((0, HEAD_B), (0, 1120), [hx("#2c3646"), hx("#151b27")]))
    cv.drawRRect(blk, p)
    cv.drawRRect(blk, paint(hx("#5c6b82"), stroke=2.5))
    head = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x0 + 8, HEAD_T, x1 - 8, HEAD_B + 4), 12, 12)
    cv.drawRRect(head, paint(hx("#323d50")))
    cv.drawRRect(head, paint(hx("#6b7b94"), stroke=2))
    for i, cx in enumerate(CYL_X):
        c, m, fuel, late, burning = chamber_state(i, t)
        bx0, bx1 = cx - BORE_W / 2, cx + BORE_W / 2
        cv.drawRect(skia.Rect.MakeLTRB(bx0, HEAD_B, bx1, 1100), paint(hx("#080c14")))
        py = piston_y(c)
        # chamber contents
        top, bot = HEAD_B + 2, py
        if 360 <= c < 720:                        # intake + compression: fresh charge (cyan), fuel droplets
            dens = 0.35 + 0.45 * clamp((c - 540) / 180)
            cv.drawRect(skia.Rect.MakeLTRB(bx0 + 3, top, bx1 - 3, bot), paint(CYAN, a=0.16 * dens + 0.05))
            if fuel:
                rng = np.random.default_rng(i * 31 + int(c // 30))
                for _ in range(9):
                    fx, fy = rng.uniform(bx0 + 8, bx1 - 8), rng.uniform(top + 6, max(top + 8, bot - 6))
                    cv.drawCircle(fx, fy, 3.2, paint(AMBER, a=0.9))
        else:                                      # power + exhaust stroke
            spark = SPARK_LATE if late else SPARK_NORMAL
            cc = c if c < 360 else c - 720
            if burning:
                since = (cc - spark) % 720
                if since < 300 and not (late is False and cc > 200):
                    if late:
                        k = clamp(since / 40) * (1 - clamp((cc - 300) / 60))
                        col_ = mix(YEL, hx("#ff6a1a"), clamp(since / 200))
                    else:
                        k = clamp(1 - since / 110)
                        col_ = mix(hx("#fff3c4"), AMBER, clamp(since / 60))
                    if k > 0:
                        cv.drawRect(skia.Rect.MakeLTRB(bx0 + 3, top, bx1 - 3, bot), paint(col_, a=0.75 * k))
                        cv.drawCircle(cx, (top + bot) / 2, 34, paint(col_, a=0.45 * k, blur=18))
                if not late or since > 200:
                    gk = clamp(1 - (cc - 180) / 180) if cc >= 180 else 1.0
                    cv.drawRect(skia.Rect.MakeLTRB(bx0 + 3, top, bx1 - 3, bot), paint(AMBER, a=0.12 * gk))
            else:
                cv.drawRect(skia.Rect.MakeLTRB(bx0 + 3, top, bx1 - 3, bot), paint(hx("#7f8ea6"), a=0.10))
            # spark at the plug
            if burning:
                ds = (cc - spark) % 720
                if ds < 14:
                    sk = 1 - ds / 14
                    cv.drawCircle(cx, HEAD_T + 30, 22, paint(hx("#bfe9ff"), a=0.8 * sk, blur=8))
                    cv.drawCircle(cx, HEAD_T + 30, 7, paint(INK, a=sk))
        # piston + rod
        pr = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(bx0 + 3, py, bx1 - 3, py + 40), 5, 5)
        pp = skia.Paint(AntiAlias=True)
        pp.setShader(lin_grad((bx0, py), (bx1, py), [hx("#8d9bb0"), hx("#d4dde9"), hx("#7d8aa0")]))
        cv.drawRRect(pr, pp)
        for k in range(3):
            cv.drawLine(bx0 + 3, py + 8 + 6 * k, bx1 - 3, py + 8 + 6 * k, paint(hx("#5a6577"), stroke=1.5))
        th = math.radians(crank_deg(t) - FIRE_OFF[i] / 2 * 0)  # rod drawn vertical-ish
        cv.drawLine(cx, py + 30, cx, 1110, paint(hx("#6b778c"), stroke=9))
        # exhaust valve (left) opens 180-360
        ev_open = math.sin(math.pi * clamp((c - 180) / 180)) if 180 <= c < 360 else 0.0
        vx = cx - 18
        vy = HEAD_B + 2 + 9 * ev_open
        cv.drawLine(vx, HEAD_T + 6, vx, vy, paint(hx("#c7d2e0"), stroke=4))
        cv.drawLine(vx - 12, vy, vx + 12, vy, paint(mix(hx("#c7d2e0"), AMBER, ev_open), stroke=5))
        # spark plug
        cv.drawRect(skia.Rect.MakeLTRB(cx - 5, HEAD_T - 18, cx + 5, HEAD_T + 22), paint(hx("#d6dee9")))
        cv.drawRect(skia.Rect.MakeLTRB(cx - 8, HEAD_T - 34, cx + 8, HEAD_T - 16), paint(hx("#e8edf5")))
    cv.restore()


def draw_packets(cv, t, a=1.0, bursts=True):
    """Exhaust packets travelling down the runners; anti-lag packets burst in the collector."""
    if a <= 0:
        return
    for i, te, kind in EVENTS:
        age = t - te
        if age < 0 or age > 2.4:
            continue
        R = RUNNERS[i]
        Ln = path_len(R)
        s0 = V_GAS * age
        for j in range(7):
            s = s0 - j * 16
            if s < 0 or s > Ln:
                continue
            p, _ = point_at(R, s)
            u = s / Ln
            if kind == "hot":
                c, r = mix(AMBER, hx("#ff8a1f"), u), 8
            elif kind == "cold":
                c, r = hx("#7f8ea6"), 5 if j < 3 else 0
            elif kind == "air":
                c, r = CYAN, 7
            elif kind == "rich":
                c, r = mix(AMBER, YEL, 0.4), 7
            else:
                c, r = flame_col(0.2 + 0.5 * j / 7), 10 - j * 0.6
            if r <= 0:
                continue
            cv.drawCircle(p[0], p[1], r * 2.2, paint(c, a=0.3 * a, blur=r))
            cv.drawCircle(p[0], p[1], r, paint(c, a=a))
    if not bursts:
        return
    for (i, ta) in BURSTS:
        age = (t - ta) / 0.55
        if 0 <= age < 1:
            draw_flame(cv, COLL[0], COLL[1] - 6, 0.15, -1, 44, age, seed=int(ta * 100), a=a)


BURSTS = []
for _i, _te, _k in EVENTS:
    if _k == "flame":
        _ta = _te + RUN_TO_COLL[_i] / V_GAS
        if _ta >= T_EXPL - 0.25 and mode(_ta) in ("als",):
            BURSTS.append((_i, _ta))
BURSTS.sort(key=lambda x: x[1])
BURST_T = np.array([b[1] for b in BURSTS])


def burst_k(t):
    past = BURST_T[BURST_T <= t]
    return math.exp(-(t - float(past[-1])) / 0.18) if len(past) else 0.0


def heat(t):
    """Manifold / turbine glow 0..1: builds while anti-lag runs."""
    k = 0.0
    if T_EXPL - 0.3 < t < T_BACK2 + 0.6:
        k = 0.55 * clamp((t - T_EXPL + 0.3) / 2.5) * (1 - clamp((t - T_BACK2) / 0.6))
    if T_COST < t < T_ROAD + 0.4:
        k = max(k, (0.55 + 0.45 * ease(lin(t, T_HEAT - 0.2, T_SWOFF))) * (1 - ease(lin(t, T_SWOFF + 0.3, T_ROAD + 0.4))))
    return clamp(k + 0.35 * burst_k(t))


def draw_system(cv, t, a):
    if a <= 0:
        return
    cv.saveLayerAlpha(None, int(255 * clamp(a)))
    h = heat(t)
    # pipes (far first)
    pipe(cv, AIR_IN, 58, hx("#5d7499"), glass=True)
    pipe(cv, EXH_OUT, 56, hx("#5d7499"), glass=True)
    pipe(cv, PLENUM, 46, hx("#5d7499"), glass=True)
    pipe(cv, CHARGE, 54, hx("#5d7499"), glass=True)
    for R in RUNNERS:
        if h > 0:
            cv.drawPath(poly_path(R, close=False), paint(hx("#ff5a1a"), a=0.45 * h, stroke=60, blur=16))
        pipe(cv, R, 34, mix(hx("#5d7499"), hx("#ff6a2a"), h), glass=True)
    if h > 0:
        cv.drawCircle(COLL[0], COLL[1], 70, paint(hx("#ff5a1a"), a=0.55 * h, blur=30))
    # intake air: speed follows throttle * turbo
    w = omega(t)
    thr = throttle_open(t)
    sp_air = 60 + 420 * thr * (0.4 + 0.6 * w)
    flow(cv, AIR_IN, t, 160 + 300 * w, 40, CYAN, r=6.5, a=0.5 + 0.5 * w)
    flow(cv, CHARGE, t, sp_air, 36, mix(CYAN, AMBER, 0.35 * w * thr), r=6.5, a=0.25 + 0.75 * clamp(thr * 2))
    flow(cv, PLENUM, t, sp_air * 0.8, 40, CYAN, r=6, a=0.2 + 0.8 * clamp(thr * 2))
    exh_c = hx("#7f8ea6") if mode(t) in ("coast", "off") else (CYAN if mode(t) == "air" else AMBER)
    flow(cv, EXH_OUT, t, 120 + 380 * w, 40, exh_c, r=6.5, a=0.3 + 0.6 * w)
    draw_engine(cv, t)
    draw_packets(cv, t)
    draw_turbo(cv, t, hot=h, hl_t=0.0)
    draw_throttle(cv, t, 1.0)
    cv.restore()


# ================================================================== labels / HUD
def sys_window():
    return T_WHAT + 0.25, T_OUTRO + 0.15


def draw_labels(cv, t):
    brand.label(cv, t, "TURBINE", S(TURB_CEN + np.array([-40, -50])), (90, 440), AMBER, T_TURBO1 - 0.05, T_LAG)
    brand.label(cv, t, "EXHAUST GAS", S(RUNNERS[2][60]), (640, 800), AMBER, T_GAS1 - 0.1, T_LIFT1 + 0.2)
    brand.label(cv, t, "THROTTLE", S(THR_PT + np.array([20, 0])), (830, 1010), RED, T_LIFT1 - 0.05, T_DIES - 0.1)
    brand.label(cv, t, "THROTTLE CRACKED OPEN", S(THR_PT + np.array([20, 0])), (950, 1015), YEL, T_CRACK - 0.05,
                T_KEY - 0.1, align="right")
    brand.label(cv, t, "MANIFOLD", S(COLL + np.array([30, 10])), (660, 790), RED, T_MANI - 0.05, T_BANGW - 0.1)
    brand.label(cv, t, "RIGHT IN FRONT OF THE TURBINE", S(TURB_IN + np.array([-20, 0])), (90, 440), YEL,
                T_FRONT - 0.1, T_BLAST)
    brand.label(cv, t, "TURBO", S(TURB_CEN + np.array([-30, -60])), (90, 440), RED, T_TURBO3 - 0.05, T_SWOFF)
    brand.label(cv, t, "MANIFOLD", S(COLL + np.array([30, 10])), (660, 790), RED, T_MANI3 - 0.05, T_SWOFF + 0.3)


def speed_word(t):
    w = omega(t)
    d = omega(t) - omega(t - 0.15)
    if w > 0.82:
        return "FAST", CYAN if mode(t) != "als" else RED
    if d < -0.004:
        return "SLOWING", AMBER
    if d > 0.004:
        return "SPOOLING", YEL
    return "SLOW", AMBER


def draw_hud(cv, t):
    t0, t1 = sys_window()
    k = win(t, t0 + 0.2, min(T_END, t1), 0.3, 0.3) * (1 - lin(t, T_COST - 0.2, T_COST)) \
        + win(t, T_ROAD + 0.1, T_END, 0.3, 0.3)
    k = clamp(k)
    if k > 0:
        m = mode(t)
        txt, c = {"full": ("FULL THROTTLE", CYAN), "coast": ("OFF THE GAS", AMBER), "stage": ("ANTI-LAG ON", RED),
                  "als": ("ANTI-LAG ON", RED), "air": ("FORD: AIR ONLY", CYAN), "off": ("OFF", MUTED)}[m]
        if T_BACK1 <= t < T_RE and m == "full":
            txt = "BACK ON THE GAS"
        if T_BACK2 <= t < T_COST:
            txt = "BACK ON THE GAS"
        brand.status_pill(cv, k, txt, c)
        val, vc = speed_word(t)
        brand.readout(cv, k, val, "TURBO SPEED", frac=omega(t), bar_color=vc)
        brand.note(cv, "ENGINE SLOWED · SIMPLIFIED", k)
    # cost: heat readout replaces turbo speed
    kc = win(t, T_COST, T_ROAD + 0.1, 0.25, 0.3)
    if kc > 0:
        hh = heat(t)
        on = t < T_SWOFF + 0.2
        brand.status_pill(cv, kc, "ANTI-LAG ON" if on else "ANTI-LAG OFF", RED if on else GREEN)
        brand.readout(cv, kc, "COOLING" if not on else ("TOO HOT" if hh > 0.85 else "HEAT"), "MANIFOLD + TURBO", frac=hh,
                      bar_color=mix(AMBER, RED, hh))


def draw_how_chips(cv, t):
    k = win(t, T_CRACK - 0.4, T_LEAVES + 0.3, 0.25, 0.3)
    if k <= 0:
        return
    items = [("THROTTLE OPEN", eout(lin(t, T_CRACK - 0.1, T_CRACK + 0.2))),
             ("EXTRA FUEL", eout(lin(t, T_FUEL - 0.1, T_FUEL + 0.2))),
             ("LATE SPARK", eout(lin(t, T_LATE - 0.1, T_LATE + 0.2)))]
    brand.chips(cv, k, 1230, items, center=True)


def draw_road(cv, t):
    k = win(t, T_FORD - 0.1, T_OUTRO + 0.1, 0.25, 0.3)
    if k <= 0:
        return
    items = [("THROTTLE OPEN", eout(lin(t, T_OPEN3 - 0.1, T_OPEN3 + 0.2))),
             ("EXTRA FUEL", 0.0),
             ("JUST AIR", eout(lin(t, T_AIR - 0.1, T_AIR + 0.2)))]
    brand.chips(cv, k * eout(lin(t, T_GENTLE - 0.3, T_GENTLE)), 1230, items, center=True)
    kx = eout(lin(t, T_NOFUEL - 0.1, T_NOFUEL + 0.2)) * k
    if kx > 0:
        f = font("inter_xb", 26)
        tot = sum(text_w(n, f, 1.5) + 70 for n, _ in items) + 20
        x0 = (1080 - tot) / 2 + text_w("THROTTLE OPEN", f, 1.5) + 70 + 10
        w = text_w("EXTRA FUEL", f, 1.5) + 70
        cv.drawLine(x0 + 8, 1230, x0 + w - 8, 1230, paint(RED, a=kx, stroke=5))
        cross_icon(cv, x0 + w - 28, 1230, 22, RED, a=kx)
    pill(cv, 540, 1320, "FORD ROAD CARS · NO FLAMES", font("inter_xb", 27), INK, border=CYAN,
         a=k * eout(lin(t, T_FORD - 0.1, T_FORD + 0.2)), align="center", tracking=1.5, dot=CYAN)


# ------------------------------------------------------------------ graph (lag + result)
GT = np.arange(0, 7.0, 1 / 60)
G_LIFT, G_BACK = 1.2, 3.0


def _g_trace(als):
    def E(x):
        if x < G_LIFT or x >= G_BACK:
            return 1.0
        return 0.92 if als else 0.08
    w = np.zeros(len(GT))
    v = 1.0
    for i, x in enumerate(GT):
        e = E(float(x))
        tau = 1.25 if e > v else 0.75
        v += (1 / 60) * (e - v) / tau
        w[i] = v
    return w


G_NO = _g_trace(False)
G_ALS = _g_trace(True)
G_LAG_END = float(GT[np.argmax((GT > G_BACK) & (G_NO > 0.9))])
GRECT = (150, 1215, 780, 125)


def _gpts(w, upto):
    gx, gy, gw, gh = GRECT
    m = GT <= upto
    xs = gx + gw * GT[m] / GT[-1]
    ys = gy + gh - w[m] * (gh - 12)
    return np.stack([xs, ys], 1)


def draw_graph(cv, t):
    k1 = win(t, T_LIFT1 - 0.3, T_RE + 0.4, 0.3, 0.3)
    k2 = win(t, T_RES - 0.2, T_COST - 0.05, 0.3, 0.3)
    k = max(k1, k2)
    if k <= 0:
        return
    cv.saveLayerAlpha(None, int(255 * k))
    gx, gy, gw, gh = GRECT
    brand.graph_box(cv, GRECT, "TURBO SPEED", xlabel="TIME →")
    X = lambda x: gx + gw * x / GT[-1]
    for xx, lab in ((G_LIFT, "LIFT"), (G_BACK, "BACK ON")):
        p = paint(hx("#3a4559"), stroke=2)
        p.setPathEffect(skia.DashPathEffect.Make([8, 6], 0))
        cv.drawLine(X(xx), gy, X(xx), gy + gh, p)
        draw_text(cv, lab, X(xx) + 8, gy + 22, font("inter_sb", 19), MUTED, tracking=2)
    if k1 > 0 and t < T_RES - 0.2:
        # replay through lift (problem) and back on (lag)
        if t < T_BACK1:
            upto = G_LIFT * lin(t, T_LIFT1 - 0.6, T_LIFT1) + (G_BACK - G_LIFT) * lin(t, T_LIFT1, T_BACK1)
        else:
            upto = G_BACK + (GT[-1] - G_BACK) * lin(t, T_BACK1, T_LAGW + 0.3)
        pts = _gpts(G_NO, upto)
        brand.curve(cv, pts, CYAN, width=4)
        brand.dot(cv, pts[-1, 0], pts[-1, 1], CYAN)
        kb = eout(lin(t, T_WAIT - 0.1, T_WAIT + 0.3))
        if kb > 0:
            y = gy + gh + 12
            cv.drawRect(skia.Rect.MakeLTRB(X(G_BACK), gy + 4, X(G_LAG_END), gy + gh), paint(AMBER, a=0.16 * kb))
            cv.drawLine(X(G_BACK), y, X(G_BACK) + (X(G_LAG_END) - X(G_BACK)) * kb, y, paint(AMBER, a=kb, stroke=4))
            kl = eout(lin(t, T_LAGW - 0.15, T_LAGW + 0.15))
            draw_text(cv, "TURBO LAG", (X(G_BACK) + X(G_LAG_END)) / 2, gy + gh / 2 + 10, font("pop_b", 34), AMBER,
                      a=kl, align="center")
    else:
        brand.curve(cv, _gpts(G_NO, GT[-1]), CYAN, a=0.45, width=3)
        draw_text(cv, "NO ANTI-LAG", X(G_BACK) + 14, gy + gh - 22, font("inter_xb", 20), CYAN, a=0.8, tracking=2)
        upto = GT[-1] * ease(lin(t, T_RES - 0.1, T_BOOST + 0.2))
        pts = _gpts(G_ALS, upto)
        brand.curve(cv, pts, RED, width=5)
        brand.dot(cv, pts[-1, 0], pts[-1, 1], RED)
        draw_text(cv, "ANTI-LAG", X(4.3), gy + 44, font("inter_xb", 22), RED, a=eout(lin(t, T_RES, T_RES + 0.4)),
                  tracking=2)
    cv.restore()


# ================================================================== hook world (forest stage)
def draw_rally_car(cv, x, y, s, t, a=1.0):
    """Generic rally hatchback, side view facing right (no badges). x, y: ground under the centre."""
    W_, H_ = 620 * s, 190 * s
    prof = np.array([[-1.0, 0.16], [-1.0, -0.14], [-0.97, -0.50], [-0.84, -0.86], [-0.42, -1.0], [0.08, -0.97],
                     [0.40, -0.62], [0.86, -0.44], [1.0, -0.22], [1.02, 0.10], [0.95, 0.22], [-0.95, 0.22]])
    body = np.stack([x + prof[:, 0] * W_ / 2, y - 58 * s + prof[:, 1] * H_], 1)
    pth = poly_path(spline(np.vstack([body, body[:1]]), 90))
    cv.drawPath(pth, paint(hx("#3b6fb5"), a=a * 0.45, stroke=14 * s, blur=14 * s))
    p = skia.Paint(AntiAlias=True)
    p.setShader(lin_grad((x, y - H_ - 58 * s), (x, y + 30), [hx("#e9eef6"), hx("#b9c4d4"), hx("#6d7a90")]))
    p.setAlphaf(a)
    cv.drawPath(pth, p)
    cv.drawPath(pth, paint(hx("#2a3446"), a=a, stroke=2.5 * s))
    # livery stripes (generic, no text or logos)
    cv.save()
    cv.clipPath(pth, skia.ClipOp.kIntersect, True)
    for k, cc in enumerate((RED, hx("#1d2a44"))):
        q = np.array([[-1.1, -0.18 - 0.16 * k], [1.1, -0.42 - 0.16 * k], [1.1, -0.30 - 0.16 * k], [-1.1, -0.06 - 0.16 * k]])
        qq = np.stack([x + q[:, 0] * W_ / 2, y - 58 * s + q[:, 1] * H_], 1)
        cv.drawPath(poly_path(qq), paint(cc, a=a * 0.9))
    cv.restore()
    win_pts = np.array([[-0.86, -0.48], [-0.75, -0.78], [-0.40, -0.90], [0.06, -0.87], [0.30, -0.58], [-0.80, -0.48]])
    w = np.stack([x + win_pts[:, 0] * W_ / 2, y - 58 * s + win_pts[:, 1] * H_], 1)
    cv.drawPath(poly_path(spline(np.vstack([w, w[:1]]), 60)), paint(hx("#0a1220"), a=a))
    # rear wing
    wx = x - 0.86 * W_ / 2
    wy = y - 58 * s - 1.0 * H_
    cv.drawLine(wx, wy + 10 * s, wx + 10 * s, wy + 34 * s, paint(hx("#1a2130"), a=a, stroke=8 * s))
    cv.drawRoundRect(skia.Rect.MakeLTRB(wx - 46 * s, wy - 10 * s, wx + 40 * s, wy + 6 * s), 5 * s, 5 * s,
                     paint(hx("#1a2130"), a=a))
    # lights
    head = np.array([x + 0.96 * W_ / 2, y - 58 * s - 0.22 * H_])
    cv.drawCircle(head[0], head[1], 26 * s, paint(hx("#ffe9a8"), a=a * 0.5, blur=14 * s))
    cv.drawCircle(head[0], head[1], 9 * s, paint(hx("#fff6d6"), a=a))
    tail = np.array([x - 0.97 * W_ / 2, y - 58 * s - 0.20 * H_])
    cv.drawCircle(tail[0], tail[1], 18 * s, paint(RED, a=a * 0.8, blur=10 * s))
    cv.drawCircle(tail[0], tail[1], 7 * s, paint(RED, a=a))
    # exhaust tip
    ex = np.array([x - 1.0 * W_ / 2 + 4 * s, y - 58 * s + 0.12 * H_])
    cv.drawRoundRect(skia.Rect.MakeLTRB(ex[0] - 16 * s, ex[1] - 8 * s, ex[0] + 26 * s, ex[1] + 8 * s), 6 * s, 6 * s,
                     paint(hx("#9aa5b5"), a=a))
    # mud flaps + wheels
    for wxf in (-0.62, 0.60):
        cx, cy, r = x + wxf * W_ / 2, y - 24 * s, 60 * s
        cv.drawCircle(cx, cy, r, paint(hx("#0a0f18"), a=a))
        cv.drawCircle(cx, cy, r, paint(hx("#3a4456"), a=a, stroke=5 * s))
        cv.drawCircle(cx, cy, r * 0.58, paint(hx("#c7d2e0"), a=a))
        for i in range(6):
            ang = 9.0 * t + i * 2 * math.pi / 6
            cv.drawLine(cx, cy, cx + r * 0.55 * math.cos(ang), cy + r * 0.55 * math.sin(ang),
                        paint(hx("#5a6577"), a=a, stroke=6 * s))
        cv.drawCircle(cx, cy, r * 0.14, paint(hx("#1a2130"), a=a))
        cv.drawRect(skia.Rect.MakeLTRB(cx - r - 14 * s, cy - 4 * s, cx - r - 4 * s, cy + r * 0.9), paint(RED, a=a * 0.9))
    return ex


HOOK_BANGS = [0.18, T_BANG - 0.02, T_SPIT, T_FIRE0, T_LIFTS + 0.05, T_PURPOSE - 0.05]
OUTRO_BANGS = [T_OUTRO + 0.15, T_OUTRO + 0.75]


def draw_world(cv, t, a, zoom=1.0, bangs=HOOK_BANGS, focus=(170, 1100)):
    if a <= 0:
        return
    cv.saveLayerAlpha(None, int(255 * a))
    cv.save()
    cv.translate(*focus)
    cv.scale(zoom, zoom)
    cv.translate(-focus[0], -focus[1])
    look.night_sky(cv, horizon=1040, t=t, glow=hx("#ff8a3d"), glow_a=0.25)
    # trees (two parallax layers)
    for layer, (col_, sp, h0, seed) in enumerate(((hx("#0f1a2a"), 160, 260, 3), (hx("#0a121e"), 420, 420, 9))):
        rng = np.random.default_rng(seed)
        n = 16
        xs0 = rng.uniform(0, 1500, n)
        hs = rng.uniform(0.6, 1.0, n) * h0
        for x0, hh in zip(xs0, hs):
            x = (x0 - sp * t) % 1500 - 200
            base = 1045 + 25 * layer
            tri = np.array([[x, base - hh], [x - hh * 0.28, base], [x + hh * 0.28, base]])
            cv.drawPath(poly_path(tri), paint(col_))
    # gravel road
    cv.drawRect(skia.Rect.MakeLTRB(0, 1060, 1080, 1920), paint(hx("#141018")))
    cv.drawRect(skia.Rect.MakeLTRB(0, 1060, 1080, 1064), paint(hx("#ff8a3d"), a=0.25))
    rng = np.random.default_rng(2)
    for _ in range(60):
        x0, y0 = rng.uniform(0, 1400), rng.uniform(1075, 1400)
        x = (x0 - 900 * t) % 1400 - 100
        cv.drawCircle(x, y0, rng.uniform(1.5, 3.5), paint(hx("#5a4f5a"), a=0.6))
    shake = 2.0 * math.sin(t * 37) * math.sin(t * 13)
    cx = 585 + 18 * math.sin(t * 0.9)
    ex = draw_rally_car(cv, cx, 1215 + shake, 1.3, t)
    # dust plume behind
    for k in range(8):
        age = ((t * 1.6 + k / 8) % 1.0)
        look.puff(cv, ex[0] - 40 - 260 * age, 1160 - 40 * age, age * 0.9, life=0.9, size=50, c=hx("#6a6070"), a=0.35,
                  drift=(0, 0))
    # flames out of the exhaust
    for i, tb in enumerate(bangs):
        age = (t - tb) / 0.5
        if 0 <= age < 1:
            draw_flame(cv, ex[0] - 18, ex[1], -1, 0.05, 56, age, seed=i + 3)
            # light on the ground
            cv.drawCircle(ex[0] - 60, 1240, 200, paint(hx("#ff8a1f"), a=0.18 * (1 - age), blur=60))
    cv.restore()
    cv.restore()


def draw_hook(cv, t):
    if t > T_WHAT + 0.9:
        return
    zoom = 1 + 2.4 * ease(lin(t, T_WHAT - 0.15, T_WHAT + 0.6))
    a = 1 - lin(t, T_WHAT + 0.2, T_WHAT + 0.65)
    draw_world(cv, t, clamp(a), zoom=zoom)
    # BANG pops
    POS = [(230, 900), (480, 790), (260, 690), (500, 610)]
    for i, tb in enumerate(HOOK_BANGS[1:5]):
        k = eback(lin(t, tb - 0.03, tb + 0.12))
        o = lin(t, tb + 0.35, tb + 0.6)
        if k <= 0 or o >= 1 or t > T_WHAT:
            continue
        x, y = POS[i]
        draw_text(cv, "BANG!" if i % 2 == 0 else "POP!", x, y, font("pop_b", 92 - 6 * i), YEL,
                  a=clamp(k) * (1 - clamp(o)), align="center", glow=10, glow_c=AMBER)
    brand.stamp(cv, t, "ON PURPOSE", T_PURPOSE - 0.12, dur=1.0, center=(540, 1300), color=RED)
    brand.stamp(cv, t, "BUT WHY?", T_WHY - 0.05, dur=1.15, center=(540, 1300), color=YEL, bg=hx("#2a2405"))


def draw_outro(cv, t):
    if t < T_OUTRO - 0.4:
        return
    a = ease(lin(t, T_OUTRO - 0.35, T_OUTRO + 0.05))
    draw_world(cv, t, a, bangs=OUTRO_BANGS)


# ================================================================== compose
def draw(cv, t):
    kE = 1 - current.ending_k(t)
    cv.saveLayerAlpha(None, int(255 * clamp(kE)))
    draw_hook(cv, t)
    t0, t1 = sys_window()
    k_sys = win(t, t0, t1, 0.45, 0.4)
    shake = 5 * burst_k(t) if k_sys > 0 else 0
    cv.save()
    cv.translate(shake * math.sin(t * 90), shake * math.cos(t * 70))
    cv.translate(*SYS_PIV)
    cv.scale(SYS_S, SYS_S)
    cv.translate(-SYS_PIV[0], -SYS_PIV[1])
    draw_system(cv, t, k_sys)
    cv.restore()
    if k_sys > 0.05:
        draw_labels(cv, t)
        draw_hud(cv, t)
        draw_graph(cv, t)
        draw_how_chips(cv, t)
        draw_road(cv, t)
    brand.stamp(cv, t, "KEEP IT SPINNING?", T_FOOT - 0.1, dur=2.0, center=(540, 1280), color=YEL, bg=hx("#2a2405"))
    brand.stamp(cv, t, "ANTI-LAG", T_CHEATS - 0.25, dur=0.9, center=(540, 1290), color=RED)
    brand.stamp(cv, t, "STILL BURNING", T_BURN - 0.05, dur=1.3, center=(540, 1270), color=AMBER, bg=hx("#2a1c05"))
    brand.stamp(cv, t, "BANG", T_BANGW - 0.05, dur=1.3, center=(540, 1270), color=RED)
    brand.stamp(cv, t, "STILL SPINNING", T_BLAST, dur=1.6, center=(540, 1270), color=GREEN, bg=hx("#07261a"))
    brand.stamp(cv, t, "NO LAG", T_NOLAG - 0.05, dur=1.4, center=(540, 1030), color=GREEN, bg=hx("#07261a"))
    brand.stamp(cv, t, "SWITCHES OFF", T_SWOFF, dur=1.6, center=(540, 1270), color=GREEN, bg=hx("#07261a"))
    draw_outro(cv, t)
    cv.restore()


# ================================================================== sound (synthesized here)
SR = 48000
SFX_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sfx")


def _norm(x, pk=0.9):
    x = np.asarray(x, np.float64)
    x = x / (np.abs(x).max() + 1e-9) * pk
    n = int(0.004 * SR)
    x[:n] *= np.linspace(0, 1, n)
    x[-n:] *= np.linspace(1, 0, n)
    return x.astype(np.float32)


def _bang(seed=1):
    """Exhaust afterfire: sharp crack + low thump + short rumble tail."""
    from scipy import signal
    rng = np.random.default_rng(seed)
    N = int(0.6 * SR)
    tt = np.arange(N) / SR
    b, a = signal.butter(2, [500 / (SR / 2), 7000 / (SR / 2)], "band")
    crack = signal.lfilter(b, a, rng.standard_normal(N)) * np.exp(-tt / 0.018)
    thump = np.sin(2 * np.pi * (70 + 60 * np.exp(-tt / 0.03)) * tt) * np.exp(-tt / 0.09)
    b2, a2 = signal.butter(2, 260 / (SR / 2), "low")
    rum = signal.lfilter(b2, a2, rng.standard_normal(N)) * np.exp(-tt / 0.16) * 2.5
    return _norm(0.9 * crack + 1.2 * thump + rum, 0.95)


def _whine():
    """Turbo whine across the whole video, pitch and level follow the spool model."""
    N = int(T_TOTAL * SR)
    tt = np.arange(N) / SR
    w = np.interp(tt, _TG, _W)
    f = 900 + 3200 * w
    ph = 2 * np.pi * np.cumsum(f) / SR
    lvl = np.clip(w, 0, 1) ** 1.5
    x = (np.sin(ph) + 0.3 * np.sin(2 * ph)) * lvl
    # quiet in the hook/outro world and under the end card
    g = np.clip((tt - T_WHAT) / 0.6, 0, 1) * np.clip((T_OUTRO - tt) / 0.4, 0, 1)
    return _norm(x * g, 0.5)


def _make_sfx():
    import soundfile as sf
    os.makedirs(SFX_DIR, exist_ok=True)
    for name, x in {"bang": _bang(1), "bang2": _bang(5), "whine": _whine()}.items():
        sf.write(os.path.join(SFX_DIR, f"{name}.wav"), x, SR)


BEAT_ANCHOR = T_EXPL
MUSIC_START = T_WHAT


def sound():
    _make_sfx()
    sfx = [(tb, "bang" if i % 2 == 0 else "bang2", 0.75) for i, tb in enumerate(HOOK_BANGS)]
    sfx += [(tb, "bang", 0.6) for tb in OUTRO_BANGS]
    sfx += [(0.0, "whine", 0.22)]
    sfx += [(T_WHAT + 0.05, "whoosh_big", 0.4), (T_LIFT1, "clunk", 0.4), (T_DIES, "whoosh_down", 0.3),
            (T_BACK1, "whoosh_up", 0.3), (T_LAGW, "tick", 0.3), (T_FOOT, "impact", 0.3), (T_CHEATS - 0.2, "impact", 0.35),
            (T_CRACK, "clunk", 0.3), (T_FUEL, "tick", 0.3), (T_LATE, "spark", 0.4), (T_BACK2, "whoosh_up", 0.3),
            (T_NOLAG, "impact", 0.3), (T_COST, "whoosh_big", 0.3), (T_SWOFF, "clunk", 0.35), (T_ROAD, "whoosh_big", 0.3),
            (T_NOFUEL, "tick", 0.3)]
    for i, (_, ta) in enumerate(BURSTS):
        sfx.append((ta, "bang" if i % 2 == 0 else "bang2", 0.55))
    return {"build": (T_RE, T_KEY), "drop": (T_EXPL, T_OUTRO - 0.05), "sfx": sfx, "music_gain": 0.75}
