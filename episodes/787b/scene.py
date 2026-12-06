"""Mazda 787B / R26B four-rotor visuals + sound plan. Every cue is tied to a narration word via F(line, word).

Scenes
  HOOK    (hook)    night race straight, a generic white Group C style prototype (no livery, no badges) screaming
                    past; an oscilloscope strip draws the sound as a train of sharp spikes. "BEST SOUNDING EVER?"
                    tag, then the WHERE DOES IT COME FROM? stamp. The engine bay x-rays: four rotor housings.
  STACK   (what, rotors)  3/4 view of four rotor units on one eccentric shaft (lobes 90 deg apart so they take turns),
                    labels, then a SHAFT vs ROTOR turn counter (exactly 3:1) and a red flash on each rotor as one of
                    its chambers reaches top dead centre: one firing per rotor per shaft turn.
  DIALS   (v8, rehook)  one shaft turn of the R26B vs one crank turn of a V8: four bangs each. SAME COUNT, then
                    SAME SOUND? over both.
  PORT    (key)     face-on x-ray of one rotor with PERIPHERAL ports modelled (wankel.py): the apex sweeps past the
                    exhaust port, the burning chamber is suddenly connected and blasts down the pipe. Pressure graph:
                    sharp spike (port) vs soft bump (poppet valve), illustrative.
  PITCH   (pitch)   tachometer to ~9,000 rpm and a scrolling spike train: 4 per turn x 150 turns/s = 600 per second.
  INTAKE  (intake)  cutaway of four telescopic intake trumpets sliding long (torque) and short (power).
  RESULT  (result)  the car again, ~700 PS / LE MANS 1991 / ONLY ROTARY WINNER chips, a chequered line.
  OUTRO   (outro)   the port view again, blasting on every opening, fades into the end card.
Audio: four-rotor note synthesized here (four sharp exhaust pulses per shaft turn), a soft V8-style note for contrast.
"""
import math
import os

import numpy as np
import skia
from scipy.interpolate import PchipInterpolator

import wankel as wk
from ev import brand, current, look
from ev.current import tl
from ev.gfx import *
from ev.parts import cyl3, pipe

F, L = tl.find, tl.line
T_TOTAL = tl.total
T_END, T_TOPIC = current.t_end, current.t_topic
T_HOOK_OUT = current.hook_out
TAU = 2 * math.pi

# ================================================================== cue times
T_EVERYONE = F("hook", "everyone")
T_BEST = F("hook", "best")
T_SO_H = F("hook", "so")
T_SCREAM = F("hook", "scream")
T_COME = F("hook", "come")
T_WHAT = L("what")["start"]
T_FOURR = F("what", "four")
T_ROT = L("rotors")["start"]
T_R26B = F("rotors", "r26b")
T_FOURR2 = F("rotors", "four")
T_SHAFT1 = F("rotors", "shaft.")
T_EACH = F("rotors", "each")
T_ONCE1 = F("rotors", "once")
T_THREE = F("rotors", "three")
T_SHAFT2 = F("rotors", "shaft", 1)
T_FIRES = F("rotors", "fires")
T_EVERYSH = F("rotors", "every", 1)
T_V8 = L("v8")["start"]
T_BANGS = F("v8", "bangs")
T_SAME = F("v8", "same")
T_V8W = F("v8", "v8.")
T_RE = L("rehook")["start"]
T_ONE_RE = F("rehook", "one?")
T_KEY = L("key")["start"]
T_NOVALVE = F("key", "valve.")
T_PORT = F("key", "port")
T_WALL = F("key", "wall.")
T_TIP = F("key", "tip")
T_PAST = F("key", "past,")
T_BLASTS = F("key", "blasts")
T_ONCE_K = F("key", "once.")
T_SPIKE = F("key", "spike,")
T_BUMP = F("key", "bump.")
T_PITCH = L("pitch")["start"]
T_NINE = F("pitch", "nine")
T_RPM = F("pitch", "rpm,")
T_SIX = F("pitch", "six")
T_SECOND = F("pitch", "second.")
T_SHRIEK = F("pitch", "shriek.")
T_INTAKE = L("intake")["start"]
T_TRUMP = F("intake", "trumpets")
T_SLIDE = F("intake", "slide.")
T_LONG = F("intake", "long")
T_TORQUE = F("intake", "torque,")
T_SHORT = F("intake", "short")
T_POWER = F("intake", "power.")
T_RESULT = L("result")["start"]
T_HP = F("result", "horsepower.")
T_WON = F("result", "won")
T_ONLY = F("result", "only")
T_OUTRO = L("outro")["start"]
T_RIPS = F("outro", "rips")
T_EVERY_O = F("outro", "every")

S_HOOK = (0.0, T_WHAT + 0.35)
S_STACK = (T_WHAT - 0.15, T_V8 + 0.3)
S_DIALS = (T_V8 - 0.1, T_KEY + 0.3)
S_PORT = (T_KEY - 0.1, T_PITCH + 0.3)
S_PITCH = (T_PITCH - 0.1, T_INTAKE + 0.3)
S_INTAKE = (T_INTAKE - 0.1, T_RESULT + 0.3)
S_RESULT = (T_RESULT - 0.1, T_OUTRO + 0.3)
S_OUT = (T_OUTRO - 0.1, T_TOTAL + 1.0)


def scene_k(t, s, fin=0.3, fout=0.3):
    return win(t, s[0], s[1], fin, fout)


# ================================================================== shaft angle over time (animation slowed)
TRACK = 0          # the chamber we follow in the port beat


def _build_theta():
    keys = [(0.0, 0.0)]

    def run(t1, rps):
        t0, th0 = keys[-1]
        keys.append((t1, th0 + rps * TAU * (t1 - t0)))

    run(T_WHAT, 3.0)
    run(T_ROT, 1.2)
    run(T_THREE - 0.1, 0.4)
    keys.append((T_SHAFT2 + 0.2, keys[-1][1] + 3 * TAU))      # exactly 3 shaft turns = 1 rotor turn
    run(T_V8, 0.45)
    run(T_KEY, 0.4)
    run(T_KEY + 0.8, 0.2)
    # the tracked chamber's leading apex uncovers the exhaust port exactly on "past"
    th_open = wk.ex_open_th(TRACK, keys[-1][1] + 0.12 * TAU * (T_PAST - T_KEY - 0.8) + 1.2)
    while th_open < keys[-1][1] + 0.6:
        th_open += wk.CYCLE
    keys.append((T_PAST, th_open))
    keys.append((T_ONCE_K + 0.3, th_open + 0.9))
    run(T_PITCH, 0.12)
    run(T_OUTRO, 1.5)
    run(T_TOTAL + 1.0, 0.35)
    ts = np.array([k[0] for k in keys])
    ths = np.array([k[1] for k in keys])
    keep = np.concatenate([[True], np.diff(ts) > 1e-3])
    ts, ths = ts[keep], ths[keep]
    assert np.all(np.diff(ths) > 0), "shaft must only turn forwards"
    return PchipInterpolator(ts, ths), th_open


_THF, TH_OPEN = _build_theta()


def theta(t):
    return float(_THF(t))


# ================================================================== drawing one rotor unit
def ojp(cx, cy, s, dx=0.2, dy=-0.15):
    return Proj(cx, cy, s, dx=dx, dy=dy)


def P2(pj, pts, z):
    pts = np.asarray(pts, float)
    return pj(pts[:, 0], pts[:, 1], np.full(len(pts), z))


def ch_color(th, k):
    st = wk.stage(th, k)
    ps = wk.psi(th, k)
    if st == 2:
        return mix(RED, AMBER, clamp((ps - 3 * math.pi) / (1.5 * math.pi)) * 0.6)
    if st == 3:
        return mix(AMBER, MUTED, clamp((ps - 4.5 * math.pi) / (1.0 * math.pi)))
    if st == 1:
        return mix(CYAN, AMBER, clamp((ps - 1.5 * math.pi) / (1.5 * math.pi)))
    return CYAN


def _plug_pos():
    """Spark plugs sit where the chamber is at top dead centre (minimum volume)."""
    th = 3 * math.pi + math.pi / 2          # psi_0 = 3 pi
    cp = wk.chamber_prof(th, 0, 40)
    return cp[:40].mean(0)


PLUG_C = _plug_pos()


def port_wall(a_p, hw=wk.PORT_HW):
    al = np.linspace(a_p - hw, a_p + hw, 10)
    return wk.troch(al)


def duct_pts(a_p, length=260.0, bend=0.0):
    """Centre line of the port's pipe, leaving the housing along the wall normal (profile units)."""
    p0 = wk.troch(a_p)
    n = wk.troch_normal(a_p)
    if np.dot(n, p0) < 0:
        n = -n
    pts = [p0 + n * d for d in np.linspace(0, length, 12)]
    pts = np.array(pts)
    if bend:
        u = np.linspace(0, 1, 12)[:, None] ** 2
        pts = pts + u * np.array([bend, 0.0])
    return pts


DUCT_EX = duct_pts(wk.A_EX, 300.0, 140.0)
DUCT_IN = duct_pts(wk.A_IN, 260.0, -120.0)


def draw_unit(cv, pj, th, a=1.0, ch_a=0.8, glow=0.0, ports=0.0, ducts=0.0, plugs=0.0, spark=0.0, seals=0.0,
              z0=0.0, housing_a=1.0, blast=0.0, slim=False):
    """One rotor + housing in an oblique x-ray. ports: peripheral port mouths; ducts: their pipes + gas."""
    if a <= 0:
        return
    cv.saveLayerAlpha(None, int(255 * clamp(a)))
    zf, zb = z0, z0 + wk.DEPTH
    if housing_a > 0:
        extrude(cv, pj, wk.housing_prof(46.0, 160 if slim else 220), zf, zb, hx("#2a3446"), alpha=0.55 * housing_a)
        hp_b = poly_path(P2(pj, wk.housing_prof(0, 200), zb))
        cv.drawPath(hp_b, paint(hx("#0a111d"), a=0.92 * housing_a))
    # pipes behind the housing face
    if ducts > 0:
        for duct, c in ((DUCT_EX, hx("#6b5a4a")), (DUCT_IN, hx("#3f5470"))):
            sp = P2(pj, duct, zf + wk.DEPTH / 2)
            pipe(cv, sp, 60 * pj.s, c, a=ducts * housing_a)
    # rotor
    rp = wk.rotor_prof(th, 18 if slim else 28)
    extrude(cv, pj, rp, zf + 8, zb - 8, STEEL, rim=RED if glow > 0 else None, rim_w=3.0, rim_glow=glow)
    c = wk.rcenter(th)
    if not slim:
        lobe = circle_prof(c[0], c[1], 64.0, 40)
        cv.drawPath(poly_path(P2(pj, lobe, zf + 7)), paint(hx("#3a4456")))
        cv.drawPath(poly_path(P2(pj, lobe, zf + 7)), paint(hx("#5a6577"), stroke=2))
        sc_ = pj(0.0, 0.0, zf + 3)
        cv.drawCircle(*sc_, 24 * pj.s, paint(hx("#6b7688")))
        cv.drawCircle(*sc_, 24 * pj.s, paint(hx("#20262f"), stroke=2))
        cc_ = pj(c[0], c[1], zf + 3)
        tip = np.array(sc_) + (np.array(cc_) - np.array(sc_)) * 1.9
        cv.drawLine(*sc_, *tip, paint(RED, a=0.7, stroke=5 * pj.s + 1, cap=skia.Paint.kRound_Cap))
    if seals > 0:
        for ap in wk.apexes(th):
            d = ap - c
            d /= np.linalg.norm(d)
            q0, q1 = pj(*(ap - d * 16), zf + 8), pj(*(ap - d * 1.0), zf + 8)
            cv.drawLine(*q0, *q1, paint(YEL, a=seals, stroke=6 * pj.s, cap=skia.Paint.kButt_Cap))
    # chambers
    if ch_a > 0:
        for k in range(3):
            cc = ch_color(th, k)
            pth = poly_path(P2(pj, wk.chamber_prof(th, k, 30 if slim else 50), zf + 8))
            cv.drawPath(pth, paint(cc, a=0.42 * ch_a))
            cv.drawPath(pth, paint(cc, a=0.75 * ch_a, stroke=2.5))
    # front housing outline
    if housing_a > 0:
        hp = poly_path(P2(pj, wk.housing_prof(0, 200), zf))
        cv.drawPath(hp, paint(CYAN, a=0.35 * housing_a, stroke=7, blur=6))
        cv.drawPath(hp, paint(CYAN, a=0.9 * housing_a, stroke=2.5))
    # peripheral port mouths: a gap in the wall, lit by whatever chamber is behind it
    if ports > 0:
        for a_p, nm in ((wk.A_EX, "ex"), (wk.A_IN, "in")):
            frac, kk = wk.port_open(th, a_p)
            seg = P2(pj, port_wall(a_p), zf)
            cv.drawPath(poly_path(seg, close=False), paint(hx("#020407"), a=ports, stroke=9 * pj.s))
            cc = ch_color(th, kk) if frac > 0.05 else MUTED
            cv.drawPath(poly_path(seg, close=False), paint(cc, a=ports * (0.4 + 0.6 * frac), stroke=4 * pj.s))
    # gas leaving through the exhaust pipe: one puff per chamber opening, travelling with shaft angle
    if ducts > 0:
        sp = P2(pj, DUCT_EX, zf + wk.DEPTH / 2)
        from ev.parts import point_at, path_len
        Ld = path_len(sp)
        for k in range(3):
            d = wk.psi(th, k) - 4.1 * math.pi
            if d < 0 or d > 3.5:
                continue
            front = Ld * d / 2.2
            strength = math.exp(-d / 1.1) * (0.5 + 0.5 * blast)
            for j in range(12):
                dd = front - j * 16 * pj.s
                if dd < 0 or dd > Ld:
                    continue
                p, tv = point_at(sp, dd)
                rr = (18 - j * 0.9) * pj.s * (0.7 + 0.6 * blast)
                col_ = mix(hx("#fff0c0"), RED, clamp(j / 8))
                cv.drawCircle(*p, rr * 1.8, paint(col_, a=0.35 * strength * ducts, blur=rr * 0.8))
                cv.drawCircle(*p, rr, paint(col_, a=0.85 * strength * ducts))
    # spark plugs
    if plugs > 0:
        for dx in (-34, 0, 34):
            p = PLUG_C + np.array([dx, 0.0])
            q0 = pj(p[0], p[1] - 110, zf + 40)
            q1 = pj(p[0], p[1] - 8, zf + 40)
            cv.drawLine(*q0, *q1, paint(hx("#d9dee8"), a=plugs, stroke=9 * pj.s))
            if spark > 0:
                look.bloom(cv, q1[0], q1[1] + 4 * pj.s, 20 * pj.s, hx("#bfe8ff"), a=spark * plugs)
    cv.restore()


# ================================================================== the car (generic Group C style prototype)
CAR_PROF = np.array([[-14, -24], [-16, -64], [30, -72], [150, -74], [196, -104], [266, -110], [318, -90],
                     [420, -58], [474, -38], [480, -22], [400, -12], [60, -12]], float)
WHEEL_X = (78.0, 392.0)
WHEEL_R = 33.0
C_TIRE = hx("#15171b")


def car_proj(cx, cy, s):
    return Proj(cx, cy, s, yaw=78, pitch=8)


def draw_car(cv, pj, t, xray=0.0, fire=0.0):
    """Facing +X, wheels on Y = 0 (cm). White body, red stripe, no lettering, no badges."""
    zf, zb = -95.0, 95.0
    for x in WHEEL_X:
        cyl3(cv, pj, (x, -WHEEL_R, zb - 30), (x, -WHEEL_R, zb), WHEEL_R, C_TIRE, n=32, edge=hx("#000000"))
    # rear wing (far end plate, plane, near end plate)
    extrude(cv, pj, np.array([[-30, -118], [40, -118], [40, -106], [-30, -102]]), zf + 5, zb - 5, hx("#dfe3ea"))
    body = hx("#e9edf3")
    extrude(cv, pj, CAR_PROF, zf, zb, body, alpha=1 - 0.55 * xray)
    # stripe
    st = pj(np.array([30, 420, 440, 30]), np.array([-52, -46, -40, -44]), np.full(4, zf - 1))
    cv.drawPath(poly_path(st), paint(RED, a=0.9 * (1 - 0.5 * xray)))
    # canopy glass
    sw = pj(np.array([204, 262, 312, 200]), np.array([-102, -106, -90, -90]), np.full(4, zf - 1))
    g = skia.Paint(AntiAlias=True)
    g.setShader(lin_grad(tuple(sw[0]), tuple(sw[2]), [hx("#8fb3df"), hx("#0f1a2b")]))
    cv.drawPath(poly_path(sw), g)
    # x-ray: four rotor housings in a row behind the cockpit (engine mid-mounted, lengthways)
    if xray > 0:
        box = pj(np.array([40, 190, 190, 40]), np.array([-70, -70, -22, -22]), np.zeros(4))
        cv.drawPath(poly_path(box), paint(hx("#06202c"), a=0.9 * xray))
        cv.drawPath(poly_path(box), paint(CYAN, a=0.8 * xray, stroke=2))
        for i in range(4):
            x0 = 52 + i * 34
            q = pj(np.array([x0, x0 + 24, x0 + 24, x0]), np.array([-64, -64, -28, -28]), np.zeros(4))
            th_i = theta(t) + i * math.pi / 2
            sk = wk.spark_k(th_i)
            cv.drawPath(poly_path(q), paint(mix(STEEL_D, RED, sk), a=xray))
            if sk > 0.2:
                cv.drawPath(poly_path(q), paint(RED, a=0.6 * sk * xray, blur=8))
    rot = -t * 14.0
    for x in WHEEL_X:
        cyl3(cv, pj, (x, -WHEEL_R, zf - 4), (x, -WHEEL_R, zf + 26), WHEEL_R, C_TIRE, n=40, edge=hx("#000000"))
        hub = pj(x, -WHEEL_R, zf - 5)
        r = 22 * pj.s
        cv.drawCircle(*hub, r, paint(hx("#c4ccd8")))
        for k in range(6):
            an = rot + k * TAU / 6
            cv.drawLine(hub[0], hub[1], hub[0] + r * math.cos(an), hub[1] + r * math.sin(an),
                        paint(hx("#3b4352"), stroke=3.0 * pj.s / 0.55))
    hl = pj(470, -40, zf + 22)
    look.bloom(cv, hl[0], hl[1], 9 * pj.s / 0.55, hx("#fff4d6"), a=0.95)
    tlp = pj(-14, -50, zf + 20)
    look.bloom(cv, tlp[0], tlp[1], 6 * pj.s / 0.55, RED, a=0.85)
    ex = pj(-16, -30, 0)
    if fire > 0:
        look.bloom(cv, ex[0] - 10, ex[1], 16 * pj.s / 0.55, AMBER, a=fire)
    return hl


TRACK_Y = 1180.0


def draw_track(cv, t, spd=1400.0, a=1.0):
    look.night_sky(cv, 930, glow=hx("#ff8a4d"), glow_a=0.25, t=t)
    look.haze(cv, 700, 990, a=0.10)
    top = TRACK_Y - 80
    rp = skia.Paint()
    rp.setShader(lin_grad((0, top), (0, H), [hx("#1d2129"), hx("#0b0d11")]))
    cv.drawRect(skia.Rect.MakeLTRB(0, top, W, H), rp)
    # red/white kerb
    off = (t * spd) % 120
    for i in range(-1, 11):
        x = i * 120 - off
        cv.drawRect(skia.Rect.MakeXYWH(x, top, 60, 14), paint(RED, a=0.8))
        cv.drawRect(skia.Rect.MakeXYWH(x + 60, top, 60, 14), paint(hx("#e8e8e8"), a=0.8))
    # grandstand lights and fence posts
    off2 = (t * spd * 0.35) % 260
    for i in range(-1, 6):
        x = i * 260 - off2
        cv.drawLine(x, top, x, top - 210, paint(hx("#2b313d"), stroke=5))
        look.bloom(cv, x + 130, top - 380, 10, hx("#ffe2b0"), a=0.7)
    cv.drawLine(0, top - 150, W, top - 150, paint(hx("#2b313d"), stroke=3))
    cv.drawLine(0, top - 100, W, top - 100, paint(hx("#2b313d"), stroke=2))


# ================================================================== oscilloscope (the sound as spikes)
def pulse_wave(x):
    """Exhaust pressure at the port for one rotor pulse, x = phase 0..1 (sharp rise, fast decay)."""
    x = np.asarray(x, float)
    return np.where(x < 0.04, x / 0.04, np.exp(-(x - 0.04) / 0.11))


def soft_wave(x):
    """A poppet valve's softer pulse (illustrative)."""
    x = np.asarray(x, float)
    return np.sin(np.pi * np.clip(x / 0.75, 0, 1)) ** 2 * 0.62


def draw_scope(cv, t, a, y=600, h=130, density=14.0, speed=4.0, shape="spike", label="SOUND · LIVE"):
    if a <= 0:
        return
    x0, x1 = 90, 990
    cv.saveLayerAlpha(None, int(255 * clamp(a)))
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x0 - 10, y - h / 2 - 40, x1 + 10, y + h / 2 + 20), 20, 20)
    cv.drawRRect(rr, paint(hx("#07101a"), a=0.88))
    cv.drawRRect(rr, paint(hx("#1f4a3d"), stroke=2))
    for gx in np.linspace(x0, x1, 10):
        cv.drawLine(gx, y - h / 2, gx, y + h / 2, paint(hx("#123026"), stroke=1))
    draw_text(cv, label, x0 + 10, y - h / 2 - 12, font("inter_xb", 20), GREEN, tracking=3)
    xs = np.linspace(x0, x1, 500)
    ph = (xs - x0) / (x1 - x0) * density + t * speed
    v = pulse_wave(ph % 1.0) if shape == "spike" else soft_wave(ph % 1.0)
    rng = np.random.default_rng(int(t * 30))
    v = v + 0.04 * rng.standard_normal(len(v))
    pts = np.stack([xs, y + h / 2 - 10 - v * (h - 20)], 1)
    cv.drawPath(poly_path(pts, close=False), paint(GREEN, a=0.5, stroke=6, blur=5))
    cv.drawPath(poly_path(pts, close=False), paint(hx("#8dffc8"), stroke=2.5))
    cv.restore()


# ================================================================== HOOK
def draw_hook(cv, t, k):
    if k <= 0:
        return
    cv.saveLayerAlpha(None, int(255 * k))
    draw_track(cv, t)
    push = ease(lin(t, T_COME - 0.2, T_WHAT + 0.3))
    s = 1.55 + 1.2 * push
    focus = 220 + (115 - 220) * push
    x0 = 540 - focus * s * 0.98
    y0 = TRACK_Y + 70 + push * 220
    bob = 1.2 * math.sin(t * 9)
    pj = car_proj(x0, y0 + bob, s)
    look.soft_shadow(cv, x0 + 240 * s, y0 + 4, 560 * s, 40 * s / 0.66, a=0.6)
    xray = eout(lin(t, T_COME - 0.3, T_COME + 0.3))
    fire = 0.5 + 0.5 * math.sin(t * 50) if t > T_SCREAM - 0.2 else 0.0
    hl = draw_car(cv, pj, t, xray=xray, fire=fire * (1 - xray))
    look.beam(cv, hl, (hl[0] + 520, hl[1] + 30), 8, 100, a=0.2)
    look.vignette(cv, 0.45)
    cv.restore()
    # live scope from the first frame (motion on frame 1)
    sk = k * (1 - eout(lin(t, T_COME - 0.1, T_COME + 0.4)))
    draw_scope(cv, t, sk, y=620, density=10 + 6 * clamp(t / 3), speed=7.0)
    kt = win(t, T_BEST - 0.1, T_SO_H - 0.05, 0.2, 0.2) * k
    if kt > 0:
        pill(cv, 540, 790, "BEST SOUNDING RACE CAR EVER?", font("inter_xb", 32), INK, border=YEL, a=kt,
             align="center", tracking=2, dot=YEL)
    ks = win(t, T_SCREAM - 0.1, T_WHAT + 0.3, 0.2, 0.2) * k
    if ks > 0:
        pill(cv, 540, 790, "THE SCREAM: WHERE IS IT MADE?", font("inter_xb", 32), INK, border=RED, a=ks,
             align="center", tracking=2, dot=RED)
    if t > T_COME - 0.3:
        brand.label(cv, t, "4 ROTORS", (540 + 30, y0 - 110 * s / 2.6), (640, 1000), RED, T_COME + 0.1, T_WHAT + 0.3)


# ================================================================== STACK (four rotors on one shaft)
Z_STEP = 250.0


def stack_cam(t):
    kz = ease(lin(t, T_WHAT - 0.2, T_WHAT + 1.2))
    s = 0.46 + (0.56 - 0.46) * kz
    return ojp(300 - 60 * kz, 940, s, 0.85, -0.5)


def draw_stack(cv, t, k):
    if k <= 0:
        return
    pj = stack_cam(t)
    th = theta(t)
    ka = eout(lin(t, T_WHAT - 0.1, T_WHAT + 0.6))
    fire_on = win(t, T_FIRES - 0.2, T_V8 + 0.4, 0.2, 0.3)
    zs = [i * Z_STEP for i in range(4)]
    # shaft
    cyl3(cv, pj, (0, 0, -120), (0, 0, zs[-1] + wk.DEPTH + 140), 24, hx("#6b7688"), alpha=k * ka,
         edge=hx("#20262f"))
    for i in reversed(range(4)):
        th_i = th + i * math.pi / 2
        sk = wk.spark_k(th_i)
        draw_unit(cv, pj, th_i, a=k * ka, ch_a=0.75, glow=max(sk * (0.35 + 0.65 * fire_on), 0.0), z0=zs[i],
                  housing_a=0.8, slim=True)
        if sk > 0.3 and fire_on > 0:
            q = pj(PLUG_C[0], PLUG_C[1], zs[i] + 8)
            look.bloom(cv, q[0], q[1], 40 * pj.s / 0.5, AMBER, a=sk * fire_on * k)
    cyl3(cv, pj, (0, 0, -120), (0, 0, -2), 24, hx("#6b7688"), alpha=k * ka, edge=hx("#20262f"))
    # spec pill
    sp = win(t, T_FOURR - 0.2, T_ONCE1 - 0.2, 0.3, 0.3) * k
    if sp > 0:
        pill(cv, 540, 1330, "R26B · 4 ROTORS · 2.6 L", font("inter_xb", 32), INK, border=RED, a=sp, align="center",
             tracking=2, dot=RED)
    # labels: rotors 1..4, the shaft
    for i in range(4):
        q = pj(0, -300, zs[i] + wk.DEPTH / 2)
        tt = T_FOURR2 + 0.12 * i
        kk = win(t, tt - 0.1, T_EACH, 0.2, 0.3) * k
        if kk > 0:
            draw_text(cv, str(i + 1), q[0], q[1] + 20, font("inter_blk", 56), RED, a=kk, align="center", glow=8)
    sp_ = pj(0, 0, zs[-1] + wk.DEPTH + 120)
    brand.label(cv, t, "ONE ECCENTRIC SHAFT", tuple(sp_), (560, 520), AMBER, T_SHAFT1 - 0.2, T_ONCE1 - 0.1)
    # 3:1 counter
    ck = win(t, T_ONCE1 - 0.2, T_FIRES + 0.1, 0.25, 0.3) * k
    if ck > 0:
        th0 = theta(T_THREE - 0.1)
        turns = clamp((th - th0) / TAU, 0, 3)
        for nm, v, c_, x in (("SHAFT TURNS", turns, RED, 290), ("ROTOR TURNS", turns / 3, YEL, 790)):
            draw_text(cv, f"{v:.1f}", x, 1200, font("inter_blk", 80), INK, a=ck, align="center")
            draw_text(cv, nm, x, 1242, font("inter_sb", 24), c_, a=ck, align="center", tracking=3)
        k31 = ck * eout(lin(t, T_SHAFT2 - 0.1, T_SHAFT2 + 0.3))
        if k31 > 0.01:
            draw_text(cv, "3 : 1", 540, 1196, font("inter_blk", 56), RED, a=k31, align="center")
    fk = win(t, T_FIRES - 0.1, T_V8 + 0.3, 0.25, 0.3) * k
    if fk > 0:
        pill(cv, 540, 1330, "EACH ROTOR: 1 FIRING PER SHAFT TURN", font("inter_xb", 28), INK, border=AMBER, a=fk,
             align="center", tracking=2, dot=AMBER)


# ================================================================== DIALS (four bangs per turn, like a V8)
def draw_dial(cv, t, cx, cy, R, title, sub, c, ang, a, lit_shape):
    if a <= 0:
        return
    cv.saveLayerAlpha(None, int(255 * clamp(a)))
    cv.drawCircle(cx, cy, R + 18, paint(hx("#0b111c"), a=0.92))
    cv.drawCircle(cx, cy, R + 18, paint(c, a=0.6, stroke=3))
    cv.drawCircle(cx, cy, R - 20, paint(hx("#263043"), stroke=3))
    for j in range(4):
        m = -math.pi / 2 + j * math.pi / 2
        since = (ang - m) % TAU
        lit = math.exp(-since / 0.5) if since < 2.5 else 0.0
        mx, my = cx + (R - 20) * math.cos(m), cy + (R - 20) * math.sin(m)
        cv.drawCircle(mx, my, 22 + 10 * lit, paint(c, a=0.25 + 0.75 * lit))
        if lit > 0.05:
            cv.drawCircle(mx, my, 40, paint(c, a=0.6 * lit, blur=14))
    na = ang - math.pi / 2
    cv.drawLine(cx, cy, cx + (R - 50) * math.cos(na), cy + (R - 50) * math.sin(na),
                paint(INK, stroke=8, cap=skia.Paint.kRound_Cap))
    cv.drawCircle(cx, cy, 16, paint(INK))
    draw_text(cv, title, cx, cy + R + 76, font("inter_xb", 34), c, align="center", tracking=3)
    draw_text(cv, sub, cx, cy + R + 114, font("inter_sb", 22), MUTED, align="center", tracking=2)
    cv.restore()


def draw_dials(cv, t, k):
    if k <= 0:
        return
    th = theta(t)
    ang = (th - theta(T_V8)) % TAU
    ka = eout(lin(t, T_V8 - 0.1, T_V8 + 0.4)) * k
    kb = eout(lin(t, T_V8W - 0.6, T_V8W - 0.1)) * k
    dim = 1 - 0.5 * win(t, T_RE, T_KEY + 0.4, 0.3, 0.1)
    draw_dial(cv, t, 290, 760, 200, "R26B", "1 SHAFT TURN", RED, ang, ka * dim, "spike")
    draw_dial(cv, t, 790, 760, 200, "V8", "1 CRANK TURN", CYAN, ang, kb * dim, "soft")
    for x, kk, c in ((290, ka, RED), (790, kb, CYAN)):
        bk = kk * eout(lin(t, T_BANGS - 0.2, T_BANGS + 0.2))
        if bk > 0:
            pill(cv, x, 1150, "4 BANGS", font("inter_blk", 34), INK, border=c, a=bk * dim, align="center",
                 tracking=3)
    brand.stamp(cv, t, "SAME COUNT", T_SAME - 0.05, dur=T_RE - T_SAME + 0.1, center=(540, 1300), color=GREEN,
                bg=hx("#06241a"))
    brand.stamp(cv, t, "SAME SOUND?", T_ONE_RE - 0.6, dur=T_KEY - T_ONE_RE + 0.7, center=(540, 1300), color=YEL,
                bg=hx("#2a2405"))
    qk = win(t, T_RE + 0.1, T_KEY + 0.2, 0.25, 0.2) * k
    if qk > 0:
        draw_text(cv, "?", 540, 830, font("inter_blk", 200), YEL, a=qk, align="center", glow=14)


# ================================================================== PORT (the key beat)
def port_cam(t):
    return ojp(560, 700, 1.22, 0.2, -0.15)


def graph_xy(x, v, rect):
    gx, gy, gw, gh = rect
    return gx + gw * x, gy + gh - gh * v


G_RECT = (170, 1150, 740, 150)


def draw_pressure_graph(cv, t, a):
    if a <= 0:
        return
    cv.saveLayerAlpha(None, int(255 * clamp(a)))
    brand.graph_box(cv, G_RECT, "EXHAUST PULSE · ILLUSTRATIVE", xlabel="TIME")
    xs = np.linspace(0, 1, 220)
    ps = np.stack([graph_xy(x, float(pulse_wave((x - 0.1) / 0.8)) if x > 0.1 else 0.0, G_RECT) for x in xs])
    pv = np.stack([graph_xy(x, float(soft_wave((x - 0.1) / 0.8)) if x > 0.1 else 0.0, G_RECT) for x in xs])
    kp = lin(t, T_PAST - 0.1, T_ONCE_K + 0.2)
    brand.curve(cv, ps, RED, prog=kp)
    kv = lin(t, T_BUMP - 0.4, T_BUMP + 0.4)
    if kv > 0:
        brand.curve(cv, pv, CYAN, prog=kv, width=4)
    lk = eout(lin(t, T_SPIKE - 0.2, T_SPIKE + 0.2))
    if lk > 0:
        pill(cv, 420, G_RECT[1] + 20, "PORT: SHARP SPIKE", font("inter_xb", 22), INK, border=RED, a=lk,
             tracking=1.5)
    if kv > 0:
        pill(cv, 420, G_RECT[1] + 70, "VALVE: SOFT BUMP", font("inter_xb", 22), INK, border=CYAN, a=clamp(kv * 2),
             tracking=1.5)
    cv.restore()


def draw_port(cv, t, k, outro=False):
    if k <= 0:
        return
    th = theta(t)
    pj = port_cam(t) if not outro else ojp(560, 760, 1.15, 0.2, -0.15)
    blast = win(t, T_PAST - 0.1, T_SPIKE, 0.1, 0.6) if not outro else 0.6
    ke = 1 - current.ending_k(t) if outro else 1.0
    draw_unit(cv, pj, th, a=k * ke, ch_a=0.85, ports=1.0, ducts=1.0, plugs=1.0, spark=wk.spark_k(th), seals=1.0,
              blast=blast)
    if outro:
        return
    exm = wk.troch(wk.A_EX)
    q = pj(exm[0], exm[1], 0)
    brand.stamp(cv, t, "NO VALVE", T_NOVALVE - 0.3, dur=T_PORT - T_NOVALVE + 0.35, center=(540, 1290), color=YEL,
                bg=hx("#2a2405"))
    brand.label(cv, t, "EXHAUST PORT", tuple(q), (650, 1090), AMBER, T_PORT - 0.1, T_TIP + 0.1)
    # the apex seal that does the opening
    if T_TIP - 0.2 < t < T_ONCE_K + 0.3:
        aps = wk.apexes(th)
        lead = aps[(TRACK + 1) % 3]
        qa = pj(lead[0], lead[1], 8)
        brand.label(cv, t, "ROTOR TIP", tuple(qa), (70, 1010), YEL, T_TIP - 0.1, T_ONCE_K + 0.2)
        ring_k = win(t, T_TIP - 0.1, T_ONCE_K, 0.2, 0.3)
        cv.drawCircle(*qa, 34, paint(YEL, a=0.9 * ring_k, stroke=4))
    brand.stamp(cv, t, "ALL AT ONCE", T_BLASTS - 0.05, dur=T_SPIKE - T_BLASTS + 0.1, center=(540, 1040))
    draw_pressure_graph(cv, t, win(t, T_PAST - 0.2, T_PITCH + 0.2, 0.25, 0.3))


# ================================================================== PITCH
def rpm_at(t):
    return 3000 + 6000 * ease(lin(t, T_PITCH, T_RPM + 0.2))


def draw_pitch(cv, t, k):
    if k <= 0:
        return
    rpm = rpm_at(t)
    cv.saveLayerAlpha(None, int(255 * clamp(k)))
    brand.gauge(cv, 540, 760, 230, rpm, vmax=10000, redline=9000)
    cv.restore()
    win_s = 0.03                         # seconds shown across the graph
    dens = 4 * rpm / 60 * win_s
    sh = getattr(draw_pitch, "_ph", None)
    gk = win(t, T_PITCH + 0.2, T_INTAKE + 0.3, 0.3, 0.3) * k
    draw_scope(cv, t, gk, y=1255, h=140, density=dens, speed=dens * 1.2, label="EXHAUST PULSES · 30 MS WINDOW")
    ck = win(t, T_SIX - 0.2, T_INTAKE + 0.3, 0.2, 0.3) * k
    if ck > 0:
        n = int(round(4 * rpm_at(t) / 60 * clamp(lin(t, T_SIX - 0.2, T_SIX + 0.4)) / 10) * 10)
        draw_text(cv, f"{n}", 540, 1066, font("inter_blk", 92), RED, a=ck, align="center", glow=10)
        draw_text(cv, "PULSES PER SECOND", 540, 1104, font("inter_sb", 26), MUTED, a=ck, align="center", tracking=3)
    mk = win(t, T_NINE - 0.2, T_SIX - 0.2, 0.2, 0.2) * k
    if mk > 0:
        pill(cv, 540, 1080, "4 PER TURN × 150 TURNS / S", font("inter_xb", 30), INK, border=AMBER, a=mk,
             align="center", tracking=2)
    brand.stamp(cv, t, "SHRIEK", T_SHRIEK - 0.05, dur=T_INTAKE - T_SHRIEK + 0.2, center=(540, 470))


# ================================================================== INTAKE (sliding trumpets)
def trumpet_len(t):
    """0 = short, 1 = long. Slides with the narration: long on 'long', short on 'short'."""
    base = 0.5 + 0.5 * math.sin((t - T_INTAKE) * 3.2)
    kl = win(t, T_LONG - 0.3, T_SHORT - 0.2, 0.3, 0.3)
    ks = clamp(lin(t, T_SHORT - 0.2, T_SHORT + 0.3))
    v = base * (1 - max(kl, ks)) + 1.0 * kl
    return v * (1 - ks)


def draw_intake(cv, t, k):
    if k <= 0:
        return
    cv.saveLayerAlpha(None, int(255 * clamp(k)))
    # rotor housings block (cutaway side view)
    cv.drawRoundRect(skia.Rect.MakeLTRB(130, 1010, 950, 1230), 24, 24, paint(hx("#2a3446")))
    for i in range(4):
        x0 = 160 + i * 200
        cv.drawRoundRect(skia.Rect.MakeLTRB(x0, 1040, x0 + 160, 1200), 18, 18, paint(hx("#141c2a")))
        rot = (theta(t) / 3 + i * math.pi / 6)
        tri = [(x0 + 80 + 60 * math.cos(rot + j * TAU / 3), 1120 + 60 * math.sin(rot + j * TAU / 3)) for j in range(3)]
        cv.drawPath(poly_path(np.array(tri)), paint(STEEL))
    draw_text(cv, "4 ROTORS", 540, 1290, font("inter_xb", 26), MUTED, align="center", tracking=4)
    Lk = trumpet_len(t)
    top_fixed = 840
    for i in range(4):
        cx = 240 + i * 200
        # fixed runner
        cv.drawRect(skia.Rect.MakeLTRB(cx - 34, top_fixed, cx + 34, 1012), paint(hx("#3f5470")))
        cv.drawRect(skia.Rect.MakeLTRB(cx - 34, top_fixed, cx + 34, 1012), paint(CYAN, a=0.6, stroke=2))
        # sliding sleeve with a bell mouth
        top = top_fixed - 40 - 220 * Lk
        cv.drawRect(skia.Rect.MakeLTRB(cx - 44, top, cx + 44, top_fixed + 60), paint(hx("#8f9aab")))
        cv.drawRect(skia.Rect.MakeLTRB(cx - 44, top, cx + 44, top_fixed + 60), paint(hx("#c9d2e0"), stroke=2))
        bell = skia.Path()
        bell.moveTo(cx - 44, top + 30)
        bell.quadTo(cx - 48, top - 10, cx - 78, top - 22)
        bell.lineTo(cx + 78, top - 22)
        bell.quadTo(cx + 48, top - 10, cx + 44, top + 30)
        bell.close()
        cv.drawPath(bell, paint(hx("#aeb7c4")))
        # air in
        for j in range(5):
            ph = (t * 1.8 + j / 5 + i * 0.13) % 1.0
            y = top - 120 + (1012 - top + 120) * ph
            cv.drawCircle(cx, y, 7, paint(CYAN, a=0.8 * math.sin(math.pi * ph)))
    # length marker
    top = top_fixed - 40 - 220 * Lk
    cv.drawLine(980, top - 22, 980, 1012, paint(YEL, stroke=4))
    cv.drawLine(966, top - 22, 994, top - 22, paint(YEL, stroke=4))
    cv.drawLine(966, 1012, 994, 1012, paint(YEL, stroke=4))
    cv.restore()
    kk = k * win(t, T_TRUMP - 0.2, T_RESULT + 0.3, 0.3, 0.3)
    brand.label(cv, t, "INTAKE TRUMPETS", (240 - 78, top - 22), (90, 470), CYAN, T_TRUMP - 0.1, T_LONG - 0.1)
    lk = k * win(t, T_LONG - 0.15, T_SHORT - 0.2, 0.2, 0.2)
    if lk > 0:
        pill(cv, 540, 470, "LONG = LOW-REV TORQUE", font("inter_xb", 32), INK, border=AMBER, a=lk, align="center",
             tracking=2, dot=AMBER)
    sk = k * win(t, T_SHORT - 0.15, T_RESULT + 0.3, 0.2, 0.3)
    if sk > 0:
        pill(cv, 540, 470, "SHORT = HIGH-REV POWER", font("inter_xb", 32), INK, border=RED, a=sk, align="center",
             tracking=2, dot=RED)
    if kk > 0:
        draw_text(cv, "SLIDING SLEEVES", 540, 1370, font("inter_sb", 24), MUTED, a=kk, align="center", tracking=3)


# ================================================================== RESULT
def draw_result(cv, t, k):
    if k <= 0:
        return
    cv.saveLayerAlpha(None, int(255 * k))
    draw_track(cv, t, spd=1700)
    pj = car_proj(540 - 240 * 0.98, TRACK_Y + 70, 1.0)
    look.soft_shadow(cv, 540, TRACK_Y + 74, 500, 30, a=0.6)
    draw_car(cv, pj, t, fire=0.5 + 0.5 * math.sin(t * 50))
    # chequered line over the track at "won"
    ck = eout(lin(t, T_WON - 0.2, T_WON + 0.3))
    if ck > 0:
        sq = 30
        y0 = TRACK_Y - 76
        for i in range(int(W / sq) + 1):
            for j in range(2):
                c = INK if (i + j) % 2 == 0 else hx("#111111")
                cv.drawRect(skia.Rect.MakeXYWH(i * sq, y0 - 2 * sq * ck + j * sq * ck, sq, sq * ck), paint(c, a=ck))
    look.vignette(cv, 0.4)
    cv.restore()
    items = [("~700 PS", T_HP - 0.4, RED, 560), ("LE MANS 1991 WINNER", T_WON - 0.1, YEL, 660),
             ("ONLY ROTARY WINNER", T_ONLY - 0.1, GREEN, 760)]
    for txt, tt, c, y in items:
        kk = eback(lin(t, tt - 0.15, tt + 0.25)) * k
        if kk > 0:
            pill(cv, 540, y, txt, font("inter_blk", 40), INK, border=c, a=clamp(kk), align="center", tracking=3,
                 dot=c)


# ================================================================== OUTRO
def draw_outro(cv, t, k):
    if k <= 0:
        return
    draw_port(cv, t, k, outro=True)
    ke = (1 - current.ending_k(t)) * k
    rk = eback(lin(t, T_RIPS - 0.2, T_RIPS + 0.15)) * ke
    if rk > 0:
        pill(cv, 540, 1300, "NO VALVE · JUST A PORT", font("inter_xb", 32), INK, border=RED, a=clamp(rk),
             align="center", tracking=2, dot=RED)


# ================================================================== header
def draw_header(cv, t):
    k = win(t, T_WHAT + 0.2, T_END, 0.3, 0.3)
    if k <= 0:
        return
    sec = [(T_WHAT, "MAZDA R26B", RED), (T_ROT, "FOUR ROTORS", RED), (T_V8, "BANGS PER TURN", CYAN),
           (T_KEY, "THE EXHAUST PORT", AMBER), (T_PITCH, "THE PITCH", RED), (T_INTAKE, "THE INTAKE", CYAN),
           (T_RESULT, "LE MANS 1991", YEL), (T_OUTRO, "FOUR ROTOR", RED)]
    txt, c = "R26B", RED
    for ts, s, cc in sec:
        if t >= ts - 0.1:
            txt, c = s, cc
    brand.status_pill(cv, k, txt, c)
    brand.note(cv, "ILLUSTRATION · ANIMATION SLOWED", 0.9 * k, dy=-40)


# ================================================================== draw
def draw(cv, t):
    draw_hook(cv, t, scene_k(t, S_HOOK, 0.0, 0.35))
    draw_stack(cv, t, scene_k(t, S_STACK))
    draw_dials(cv, t, scene_k(t, S_DIALS))
    draw_port(cv, t, scene_k(t, S_PORT))
    draw_pitch(cv, t, scene_k(t, S_PITCH))
    draw_intake(cv, t, scene_k(t, S_INTAKE))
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


def _engine(dur, rpm_fn, per_rev=4, sharp=True, seed=7, doppler=None):
    """Exhaust note from the firing model: per_rev pulses per shaft turn. sharp=True: port pulse (fast rise, fast
    decay, rich in harmonics); False: softer valve-like pulse."""
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    tt = np.arange(n) / SR
    rpm = rpm_fn(tt)
    f = per_rev * rpm / 60.0
    if doppler is not None:
        f = f * doppler(tt)
    ph = np.cumsum(f) / SR
    frac = ph % 1.0
    idx = np.floor(ph).astype(int)
    amp = 0.85 + 0.15 * rng.standard_normal(idx.max() + 2)[idx]
    if sharp:
        pulse = np.where(frac < 0.03, frac / 0.03, np.exp(-(frac - 0.03) / 0.12)) * amp
        noise = rng.standard_normal(n)
        body = pulse * 1.2 + _lp(noise * pulse, 5000) * 0.5 + _hp(noise * pulse ** 3, 2500) * 0.25
    else:
        pulse = np.sin(np.pi * np.clip(frac / 0.75, 0, 1)) ** 2 * amp
        noise = rng.standard_normal(n)
        body = _lp(pulse, 700) * 1.4 + _lp(noise * pulse, 500) * 0.4
    body = body - _lp(body, 60)
    env = np.minimum(1, tt / 0.08) * np.minimum(1, (dur - tt) / 0.3)
    return _norm(np.tanh(1.4 * body) * env, 0.85)


def _blast():
    rng = np.random.default_rng(11)
    n = int(0.6 * SR)
    tt = np.arange(n) / SR
    x = rng.standard_normal(n) * np.exp(-tt / 0.06)
    x = _lp(x, 3000) + 0.6 * np.sin(2 * np.pi * 70 * tt) * np.exp(-tt / 0.08)
    return _norm(x, 0.9)


CUES = {}


def _make_sfx():
    import soundfile as sf
    os.makedirs(SFX_DIR, exist_ok=True)
    d_hook = T_WHAT + 0.4
    clips = {
        "r26b_flyby": _engine(d_hook, lambda tt: 8600 + 300 * np.sin(tt * 0.9), seed=3,
                              doppler=lambda tt: 1.0 + 0.04 * np.tanh((T_COME - tt) * 1.5)),
        "r26b_stack": _engine(T_V8 - T_WHAT + 0.2, lambda tt: 5200 + 0 * tt, seed=5),
        "v8_soft": _engine(max(T_RE - T_SAME, 0.6) + 0.6, lambda tt: 6000 + 0 * tt, sharp=False, seed=9),
        "r26b_rev": _engine(T_INTAKE - T_PITCH + 0.3,
                            lambda tt: 3000 + 6000 * np.clip(tt / max(T_RPM + 0.2 - T_PITCH, 0.5), 0, 1) ** 1.3,
                            seed=13),
        "r26b_result": _engine(T_OUTRO - T_RESULT + 0.3, lambda tt: 8800 + 150 * np.sin(tt * 2), seed=17),
        "port_blast": _blast(),
    }
    for name, x in clips.items():
        sf.write(os.path.join(SFX_DIR, f"{name}.wav"), x, SR)


BEAT_ANCHOR = T_PAST
MUSIC_START = T_WHAT


def sound():
    _make_sfx()
    sfx = [(0.0, "r26b_flyby", 0.55), (T_WHAT - 0.1, "r26b_stack", 0.25), (T_SAME - 0.1, "v8_soft", 0.35),
           (T_PITCH, "r26b_rev", 0.45), (T_RESULT, "r26b_result", 0.4),
           (T_BEST - 0.05, "tick", 0.3), (T_COME - 0.1, "impact", 0.4), (T_HOOK_OUT - 0.1, "whoosh_big", 0.4),
           (T_SHAFT1, "clunk", 0.3), (T_SHAFT2, "tick", 0.35), (T_V8 - 0.15, "whoosh_down", 0.3),
           (T_SAME - 0.05, "tick", 0.35), (T_ONE_RE - 0.6, "impact", 0.35), (T_KEY - 0.15, "whoosh_down", 0.3),
           (T_NOVALVE - 0.3, "impact", 0.35), (T_PAST - 0.02, "port_blast", 0.6), (T_BLASTS - 0.05, "impact", 0.4),
           (T_SHRIEK - 0.05, "impact", 0.4), (T_INTAKE - 0.15, "whoosh_up", 0.3), (T_LONG, "clunk", 0.3),
           (T_SHORT, "clunk", 0.3), (T_WON - 0.1, "impact", 0.4), (T_RIPS - 0.05, "port_blast", 0.4)]
    # a blast on every exhaust-port opening in the outro
    ts = np.arange(T_OUTRO, T_END, 1 / 120)
    prev = 0.0
    for tt in ts:
        b = wk.blast_k(theta(tt), 0) + wk.blast_k(theta(tt), 1) + wk.blast_k(theta(tt), 2)
        if b > 0.9 and prev <= 0.9:
            sfx.append((float(tt), "port_blast", 0.22))
        prev = b
    return {"build": (T_RE, T_PAST), "drop": (T_PAST, T_OUTRO - 0.05), "sfx": sfx, "music_gain": 0.55}
