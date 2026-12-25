"""How disc brakes actually work: visuals + sound plan. Every cue is tied to a narration word via F(line, word).

Scenes
  HOOK  (hook, what)   Side-on night street: a generic car (no badges) brakes to a stop at a red light, brake lights
                       flaring as the foot goes down. Pills: YOUR FOOT ~70 LB vs THE CAR ~4,000 LB. On "car?" the
                       front wheel x-rays to the rotor and caliper; on "what" we push in to the wheel.
  CHAIN (lever .. outro) One flat schematic at ONE scale (60 px per inch), built as it is named:
                       pedal lever on its pivot (6.2 : 1, rod attached 1/6.2 of the way down), master cylinder
                       (1 in bore), amber brake line, floating caliper in section (2 in piston) on an edge-on
                       VENTED rotor (two cheeks + vane channel). A 3/4 WHEEL VIEW (3D vented rotor + caliper) spins
                       and slows. FORCE LEDGER on top fills in: FOOT 70 LB -> PUSHROD 434 LB -> FLUID ~550 PSI ->
                       PADS ~1,700 LB. Key: the same PSI pill pops at the master cylinder, the line and the caliper;
                       AREA card (big piston = four small-piston areas, quadrants light up). Trade: release and slow
                       re-apply with live TRAVEL bars (caliper piston moves 1/4 of the master piston; volume kept).
                       Heat: rotor cheeks glow, air pumps up the vane channel. Boost: a vacuum booster drops in and the
                       rod attachment slides down the pedal to ~4 : 1.
Kinematics: caliper piston travel = master travel / 4 (area ratio); rod travel = pad travel / 6.2 (lever ratio).
Gaps are exaggerated for visibility; labelled. Audio synthesized here (tyre roll + brake hiss, rotor hum, airflow).
"""
import math
import os

import numpy as np
import skia

from ev import brand, current, look
from ev.current import tl
from ev.gfx import *
from ev.parts import rev, ring_front, _axmap, _radial_depth

F, L = tl.find, tl.line
T_TOTAL = tl.total
T_END, T_TOPIC = current.t_end, current.t_topic
T_HOOK_OUT = current.hook_out
TAU = 2 * math.pi

# ================================================================== cue times
T_FOOT_H = F("hook", "foot")
T_PEDAL_H = F("hook", "pedal")
T_SEVENTY_H = F("hook", "seventy")
T_STOP_H = F("hook", "stop")
T_TWO_H = F("hook", "two")
T_CAR_H = F("hook", "car?")
T_WHAT = L("what")["start"]
T_MULT = F("what", "multiply")
T_LEVER = L("lever")["start"]
T_PEDAL_L = F("lever", "pedal")
T_LEVERW = F("lever", "lever,")
T_SIX = F("lever", "six")
T_PIVOT = F("lever", "pivot.")
T_SEVENTY_L = F("lever", "seventy")
T_BECOMES = F("lever", "becomes")
T_FOUR_L = F("lever", "four")
T_PARTS = L("parts")["start"]
T_SMALL = F("parts", "small")
T_MASTER = F("parts", "master")
T_LINE = F("parts", "line", 0)
T_FLUID = F("parts", "fluid,")
T_BARELY = F("parts", "barely")
T_WHEEL = F("parts", "wheel,")
T_CALIPER = F("parts", "caliper,")
T_STEEL = F("parts", "steel")
T_ROTOR = F("parts", "rotor.")
T_RE = L("rehook")["start"]
T_CANT = F("rehook", "can't")
T_WHERE = F("rehook", "where")
T_KEY = L("key")["start"]
T_PRESSURE = F("key", "pressure")
T_SAME_K = F("key", "same")
T_EVERY = F("key", "everywhere")
T_FIVE = F("key", "five")
T_SQUARE = F("key", "square")
T_CALIPER_K = F("key", "caliper")
T_FOUR_A = F("key", "four", 0)
T_AREA = F("key", "area,")
T_FOUR_B = F("key", "four", 1)
T_HARDER = F("key", "harder,")
T_CLAMP = F("key", "clamping")
T_SEVENTEEN = F("key", "seventeen")
T_TRADE = L("trade")["start"]
T_CATCH = F("trade", "catch:")
T_BIG = F("trade", "big")
T_QUARTER = F("trade", "quarter")
T_FAR = F("trade", "far.")
T_TRADEW = F("trade", "trade")
T_TRAVEL = F("trade", "travel")
T_HEAT = L("heat")["start"]
T_FRICTION = F("heat", "friction")
T_MOTION = F("heat", "motion")
T_HEATW = F("heat", "heat,")
T_VANES = F("heat", "vanes")
T_AIR = F("heat", "air")
T_COOL = F("heat", "cool")
T_BOOST = L("boost")["start"]
T_VACUUM = F("boost", "brake")
T_SHORTER = F("boost", "shorter")
T_JOB = F("boost", "job.")
T_OUTRO = L("outro")["start"]

S_HOOK = (0.0, T_LEVER + 0.35)
S_CHAIN = (T_LEVER - 0.25, T_TOTAL + 1.0)


def scene_k(t, s, fin=0.3, fout=0.3):
    return win(t, s[0], s[1], fin, fout)


def appear(t, t0):
    return eout(lin(t, t0 - 0.15, t0 + 0.35))


C_STEEL = hx("#aab4c3")
C_DARK = hx("#2a3242")
C_TYRE = hx("#191c22")
C_FLUID = AMBER
C_PAD = hx("#6b5a4a")
C_BODY = hx("#5c6b80")

# ================================================================== HOOK: night street, car brakes to a stop
ROAD_Y = 1210
WR = 64                      # wheel radius (px)
X_STOP = 470.0               # car centre x when stopped
T_STOPPED = T_CAR_H + 0.25
V0 = 700.0                   # px/s at frame 0 (car already moving)
T_BRAKE_ON = T_PEDAL_H - 0.1


def car_x(t):
    """Car centre x: constant speed until the brakes come on, then constant deceleration to X_STOP at T_STOPPED."""
    tb, ts = T_BRAKE_ON, T_STOPPED
    dec_d = V0 * (ts - tb) / 2            # distance covered while braking
    x_b = X_STOP - dec_d                  # where braking starts
    if t <= tb:
        return x_b - V0 * (tb - t)
    if t >= ts:
        return X_STOP
    u = t - tb
    a = V0 / (ts - tb)
    return x_b + V0 * u - 0.5 * a * u * u


def car_speed(t):
    if t <= T_BRAKE_ON:
        return V0
    return max(0.0, V0 * (1 - (t - T_BRAKE_ON) / (T_STOPPED - T_BRAKE_ON)))


CAR = np.array([[-300, -18], [-298, -70], [-270, -96], [-150, -104], [-95, -158], [-20, -170], [80, -168],
                [150, -112], [262, -98], [300, -70], [304, -18], [270, 0], [-270, 0]], float)
GLASS = np.array([[-140, -108], [-90, -152], [-24, -162], [70, -160], [130, -112]], float)
W_REAR, W_FRONT = -190.0, 182.0


def draw_wheel_side(cv, cx, cy, ang, xray, glow):
    cv.drawCircle(cx, cy, WR, paint(C_TYRE))
    cv.drawCircle(cx, cy, WR, paint(hx("#3a4252"), stroke=2))
    cv.drawCircle(cx, cy, WR * 0.66, paint(hx("#7d8796"), a=1 - 0.8 * xray))
    for j in range(5):
        th = ang + j * TAU / 5
        cv.drawLine(cx + 8 * math.cos(th), cy + 8 * math.sin(th), cx + WR * 0.62 * math.cos(th),
                    cy + WR * 0.62 * math.sin(th), paint(hx("#2b3240"), a=1 - 0.8 * xray, stroke=7))
    if xray > 0:
        # rotor (disc) + caliper at the upper rear of the front wheel
        cv.drawCircle(cx, cy, WR * 0.58, paint(hx("#9aa4b3"), a=xray))
        cv.drawCircle(cx, cy, WR * 0.58, paint(CYAN, a=xray, stroke=2.5))
        cv.drawCircle(cx, cy, WR * 0.22, paint(hx("#3a4456"), a=xray))
        for j in range(8):
            th = ang + j * TAU / 8
            cv.drawCircle(cx + WR * 0.42 * math.cos(th), cy + WR * 0.42 * math.sin(th), 2.6,
                          paint(hx("#3a4456"), a=xray))
        cal = skia.Path()
        r0, r1 = WR * 0.38, WR * 0.66
        a0, a1 = math.radians(200), math.radians(250)
        cal.addArc(skia.Rect.MakeLTRB(cx - r1, cy - r1, cx + r1, cy + r1), math.degrees(a0), math.degrees(a1 - a0))
        cal.arcTo(skia.Rect.MakeLTRB(cx - r0, cy - r0, cx + r0, cy + r0), math.degrees(a1), -math.degrees(a1 - a0),
                  False)
        cal.close()
        if glow > 0:
            cv.drawPath(cal, paint(RED, a=0.7 * glow * xray, blur=10))
        cv.drawPath(cal, paint(mix(STEEL_D, RED, 0.75), a=xray))
        cv.drawPath(cal, paint(RED, a=xray, stroke=2.5))


CAM_K = 0.95


def cam(t):
    return CAM_K * (car_x(t) - X_STOP)


_BLD = None


def _buildings():
    global _BLD
    if _BLD is None:
        rng = np.random.default_rng(4)
        out, x = [], 0.0
        while x < 1400:
            w = rng.uniform(90, 170)
            h = rng.uniform(160, 420)
            wins = [(wx - x, wy) for wy in np.arange(ROAD_Y - 100 - h, ROAD_Y - 140, 34)
                    for wx in np.arange(x + 12, x + w - 24, 26) if rng.uniform() < 0.22]
            out.append((x, w, h, wins))
            x += w
        _BLD = (out, x)
    return _BLD


def draw_street(cv, t):
    look.night_sky(cv, horizon=ROAD_Y - 120, glow=hx("#ff5a3d"), glow_a=0.25, seed=7, stars=90, t=t)
    c = cam(t)
    blds, period = _buildings()
    off = (-0.45 * c) % period
    for rep in (-1, 0, 1):
        for (x, w, h, wins) in blds:
            xx = x + off + rep * period - 20
            if xx > W or xx + w < 0:
                continue
            cv.drawRect(skia.Rect.MakeLTRB(xx, ROAD_Y - 120 - h, xx + w - 8, ROAD_Y - 118), paint(hx("#0a111c")))
            for (dx, wy) in wins:
                cv.drawRect(skia.Rect.MakeXYWH(xx + dx, wy, 10, 14), paint(hx("#ffd99a"), a=0.35))
    # pavement + road
    cv.drawRect(skia.Rect.MakeLTRB(0, ROAD_Y - 120, W, ROAD_Y - 60), paint(hx("#141a24")))
    cv.drawRect(skia.Rect.MakeLTRB(0, ROAD_Y - 60, W, H), paint(hx("#10141b")))
    cv.drawLine(0, ROAD_Y - 60, W, ROAD_Y - 60, paint(hx("#3a4252"), stroke=3))
    # lane dashes + street lamps scroll with the road
    for j in range(-2, 12):
        x = (j * 240 - c) % 2640 - 300
        cv.drawRect(skia.Rect.MakeXYWH(x, ROAD_Y + 130, 120, 10), paint(hx("#d9d2b8"), a=0.35))
    for j in range(-2, 6):
        x = (j * 620 - c + 120) % 3100 - 400
        if -100 < x < W + 100:
            cv.drawRect(skia.Rect.MakeLTRB(x - 5, 760, x + 5, ROAD_Y - 90), paint(hx("#1c2432")))
            cv.drawLine(x, 762, x + 50, 762, paint(hx("#1c2432"), stroke=8))
            look.bloom(cv, x + 52, 772, 9, hx("#ffd99a"), a=0.7)
    # stop line + traffic light (fixed in the world: arrive as the car stops)
    sx = -c
    cv.drawRect(skia.Rect.MakeLTRB(800 + sx, ROAD_Y - 2, 822 + sx, ROAD_Y + 60), paint(hx("#d9d2b8"), a=0.5))
    cv.drawRect(skia.Rect.MakeLTRB(868 + sx, 690, 880 + sx, ROAD_Y - 70), paint(hx("#2a3242")))
    box = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(838 + sx, 640, 910 + sx, 840), 14, 14)
    cv.drawRRect(box, paint(hx("#0b0f16")))
    cv.drawRRect(box, paint(hx("#3a4252"), stroke=2))
    look.bloom(cv, 874 + sx, 676, 18, RED, a=0.95)
    cv.drawCircle(874 + sx, 740, 18, paint(hx("#3a2a10")))
    cv.drawCircle(874 + sx, 804, 18, paint(hx("#0f2a1a")))
    look.wet_reflection(cv, 874 + sx, ROAD_Y + 10, ROAD_Y + 220, 40, RED, a=0.3)


def draw_car_side(cv, t, x, xray, zoom_c=None):
    y = ROAD_Y
    ang_rear = ang_front = 0.0
    ang = car_x(t) / WR
    brake = eout(lin(t, T_BRAKE_ON, T_BRAKE_ON + 0.2))
    look.soft_shadow(cv, x, y + 6, 640, 26, a=0.6)
    # headlight beam
    look.beam(cv, (x + 300, y - 70), (x + 760, y - 10), 8, 70, a=0.28)
    body = CAR + np.array([x, y - WR + 8])
    cv.drawPath(poly_path(body), paint(hx("#2f5b7a"), a=1 - 0.55 * xray))
    cv.drawPath(poly_path(body), paint(hx("#7fb0d6"), a=0.7, stroke=2.5))
    g = GLASS + np.array([x, y - WR + 8])
    gp = skia.Paint(AntiAlias=True)
    gp.setShader(lin_grad((x, y - 230), (x, y - 160), [hx("#6f95c4"), hx("#0f1a2b")]))
    gp.setAlphaf(1 - 0.6 * xray)
    cv.drawPath(poly_path(g), gp)
    cv.drawLine(x - 20, y - WR - 152, x - 20, y - WR - 100, paint(hx("#2f5b7a"), stroke=6))
    # door line + handle
    cv.drawLine(x - 30, y - WR - 92, x - 30, y - WR - 8, paint(hx("#173248"), stroke=2))
    cv.drawLine(x + 132, y - WR - 92, x + 132, y - WR - 8, paint(hx("#173248"), stroke=2))
    # lights
    look.bloom(cv, x + 296, y - WR - 64, 9, hx("#fff4d6"), a=0.95)
    look.bloom(cv, x - 294, y - WR - 66, 7 + 7 * brake, RED, a=0.45 + 0.55 * brake)
    if brake > 0:
        look.wet_reflection(cv, x - 294, y + 8, y + 160, 30, RED, a=0.3 * brake)
    hot = win(t, T_CAR_H - 0.2, T_LEVER, 0.3, 0.3)
    draw_wheel_side(cv, x + W_REAR, y - WR + 4, ang, 0.0, 0.0)
    draw_wheel_side(cv, x + W_FRONT, y - WR + 4, ang, xray, hot * (0.6 + 0.4 * math.sin(t * 9)))
    return (x + W_FRONT, y - WR + 4)


def draw_hook(cv, t, k):
    if k <= 0:
        return
    x = car_x(t) - cam(t)
    zoom = ease(lin(t, T_MULT - 0.3, T_LEVER + 0.3))
    fc = (X_STOP + W_FRONT, ROAD_Y - WR + 4)
    cv.saveLayerAlpha(None, int(255 * k))
    cv.save()
    if zoom > 0:
        cv.translate(*fc)
        cv.scale(1 + 3.0 * zoom, 1 + 3.0 * zoom)
        cv.translate(-fc[0], -fc[1])
    draw_street(cv, t)
    xray = eout(lin(t, T_CAR_H - 0.3, T_CAR_H + 0.2))
    wc = draw_car_side(cv, t, x, xray)
    cv.restore()
    look.vignette(cv, 0.35)
    cv.restore()
    kk = k * (1 - zoom)
    # foot vs car pills
    fk = win(t, T_SEVENTY_H - 0.15, T_MULT, 0.25, 0.3) * kk
    if fk > 0:
        pill(cv, 70, 560, "YOUR FOOT ≈ 70 LB", font("inter_xb", 34), INK, border=CYAN, a=fk, tracking=2, dot=CYAN)
    ck = win(t, T_TWO_H - 0.15, T_MULT, 0.25, 0.3) * kk
    if ck > 0:
        pill(cv, 70, 650, "THE CAR ≈ 4,000 LB", font("inter_xb", 34), INK, border=RED, a=ck, tracking=2, dot=RED)
    # speed readout while braking
    brand.label(cv, t, "DISC BRAKE", wc, (560, 960), RED, T_CAR_H - 0.1, T_MULT - 0.2)
    brand.stamp(cv, t, "70 LB STOPS 2 TONS?", T_CAR_H - 0.1, dur=T_MULT - T_CAR_H + 0.1, center=(540, 875))


# ================================================================== CHAIN: flat schematic at one scale
PX_IN = 60.0                 # px per inch (master bore 1 in -> r 30; caliper piston 2 in -> r 60)
PIV = np.array([170.0, 440.0])
ARM = 400.0
RATIO0 = 6.2
ARM_ANG0 = math.radians(98)  # arm direction at rest (from +x, y down): hangs down, pad slightly forward
MC_Y = 504.0
MC_X0, MC_X1 = 300.0, 600.0
MC_R = 30.0
MC_PIST0 = 330.0             # master piston face x at rest
# caliper section (rotor edge-on, vertical)
ROT_X0, ROT_X1 = 660.0, 720.0
CHEEK = 20.0
ROT_TOP = 930.0
CAL_Y = 1055.0
CAL_R = 60.0
BORE_X0 = 470.0              # back of the caliper bore
PIST_LEN = 120.0
PAD_BACK, PAD_FRIC = 10.0, 20.0
G0 = 3.0                     # running clearance each side (px)
TRAVEL_CAL = 2 * G0          # caliper piston travel relative to the bore to clamp (floating caliper)
TRAVEL_MC = TRAVEL_CAL * 4   # area ratio 4
PIPE = np.array([[600, MC_Y], [680, MC_Y], [680, 650], [400, 650], [400, CAL_Y], [BORE_X0, CAL_Y]], float)
WV = (215.0, 1150.0)
DXC = 55.0                   # whole schematic shifted right         # 3/4 wheel view centre


def apply_k(t):
    """Brake apply 0..1 (1 = pads touching). Lever beat: foot pre-loads; key: full apply; trade: release + slow
    re-apply; held after; released as the end card arrives."""
    a = 0.22 * eout(lin(t, T_SEVENTY_L - 0.2, T_FOUR_L))
    a = a + (1 - a) * ease(lin(t, T_KEY - 0.3, T_PRESSURE + 0.4))
    rel = ease(lin(t, T_CATCH - 0.1, T_CATCH + 0.4))
    re = ease(lin(t, T_BIG - 0.1, T_FAR + 0.1))
    if t >= T_CATCH - 0.1:
        a = 1 - rel + rel * re
    return a


def pressure_k(t):
    """Line pressure 0..1 (1 = ~550 psi). Only after the pads touch."""
    p = ease(lin(t, T_PRESSURE, T_EVERY + 0.2))
    if t >= T_CATCH - 0.1:
        p = (1 - ease(lin(t, T_CATCH - 0.1, T_CATCH + 0.3))) + ease(lin(t, T_FAR, T_FAR + 0.4))
        p = clamp(p)
    if t > T_BOOST:
        p = clamp(p)
    return p


def boost_k(t):
    return ease(lin(t, T_VACUUM - 0.2, T_SHORTER + 0.3))


def ratio(t):
    return RATIO0 + (4.0 - RATIO0) * ease(lin(t, T_SHORTER - 0.1, T_JOB))


def geom(t):
    """Positions from the apply state: pedal angle, rod point, master piston x, caliper piston + body shift."""
    a = apply_k(t)
    mc_move = TRAVEL_MC * a
    r = ratio(t)
    rod_r = ARM / r
    # rod point moves by mc_move horizontally; rotate the arm so the rod point's x shifts by mc_move
    d0 = np.array([math.cos(ARM_ANG0), math.sin(ARM_ANG0)])
    rx0 = PIV[0] + rod_r * d0[0]
    # small-angle rotation: x of rod point = PIV.x + rod_r*cos(ang)
    ang = math.acos(clamp((rx0 + mc_move - PIV[0]) / rod_r, -1, 1))
    d = np.array([math.cos(ang), math.sin(ang)])
    rod = PIV + rod_r * d
    pad = PIV + ARM * d
    cal_move = mc_move / 4.0
    return {"a": a, "d": d, "rod": rod, "pad": pad, "mc": MC_PIST0 + mc_move, "cal": cal_move,
            "inner": cal_move - 0.0, "shift": 0.0}


def pad_offsets(g):
    """Floating caliper: piston pushes the inner pad toward the rotor (x+); the body slides back (x-) pulling the outer
    pad in. Each closes G0 at full apply."""
    s = g["cal"] / 2.0
    return s, -s       # inner pad moves +s, caliper body moves -s


def draw_pipe(cv, pts, w, a, fill_k, glow):
    pth = poly_path(pts, close=False)
    cv.drawPath(pth, paint(hx("#3a4456"), a=a, stroke=w + 8, join=skia.Paint.kRound_Join))
    cv.drawPath(pth, paint(hx("#0b111c"), a=a, stroke=w + 2, join=skia.Paint.kRound_Join))
    if fill_k > 0:
        # fill along the pipe up to fill_k of its length
        segs = np.diff(pts, axis=0)
        lens = np.hypot(segs[:, 0], segs[:, 1])
        tot = lens.sum() * fill_k
        out = [pts[0]]
        acc = 0.0
        for i, ln in enumerate(lens):
            if acc + ln >= tot:
                out.append(pts[i] + segs[i] * (tot - acc) / ln)
                break
            out.append(pts[i + 1])
            acc += ln
        fp = poly_path(np.array(out), close=False)
        if glow > 0:
            cv.drawPath(fp, paint(C_FLUID, a=0.5 * glow * a, stroke=w + 14, blur=10, join=skia.Paint.kRound_Join))
        cv.drawPath(fp, paint(mix(hx("#7a4a08"), C_FLUID, 0.5 + 0.5 * glow), a=a, stroke=w,
                              join=skia.Paint.kRound_Join))


def pressure_dots(cv, t, pts, a, p):
    """Little pressure ticks moving along the line while it pressurises (flow is tiny; pulse shows pressure)."""
    if a <= 0 or p <= 0:
        return
    segs = np.diff(pts, axis=0)
    lens = np.hypot(segs[:, 0], segs[:, 1])
    tot = lens.sum()
    for j in range(22):
        d = (j / 22 * tot + 60 * t) % tot
        acc = 0
        for i, ln in enumerate(lens):
            if acc + ln >= d:
                q = pts[i] + segs[i] * (d - acc) / ln
                break
            acc += ln
        cv.drawCircle(*q, 3.2, paint(hx("#fff1c9"), a=0.7 * a * p))


def draw_pedal(cv, t, g, a, hl, foot_k):
    if a <= 0:
        return
    d = g["d"]
    pad = g["pad"]
    # arm
    cv.drawLine(*PIV, *pad, paint(hx("#000000"), a=0.4 * a, stroke=22, blur=6))
    cv.drawLine(*PIV, *pad, paint(mix(C_STEEL, CYAN, 0.5 * hl), a=a, stroke=16, cap=skia.Paint.kRound_Cap))
    # pad
    n = np.array([d[1], -d[0]])      # perpendicular (toward +x roughly)
    pp = np.array([pad - d * 4 - n * 6 + d * 40 * 0, pad])
    cv.save()
    cv.translate(*pad)
    cv.rotate(math.degrees(math.atan2(d[1], d[0])) - 90)
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-46, -14, 92, 28), 10, 10)
    cv.drawRRect(rr, paint(hx("#20262f"), a=a))
    cv.drawRRect(rr, paint(mix(hx("#5a6577"), CYAN, hl), a=a, stroke=2.5))
    cv.restore()
    # pivot
    cv.drawCircle(*PIV, 16, paint(hx("#2a3242"), a=a))
    cv.drawCircle(*PIV, 16, paint(YEL if hl > 0 else C_STEEL, a=a, stroke=3))
    cv.drawCircle(*PIV, 5, paint(INK, a=a))
    # foot (simple shoe) pressing from behind the pad
    if foot_k > 0:
        base = pad + np.array([-1.0, 0.0]) * 20
        shoe = np.array([[-120, -30], [-30, -38], [-4, -24], [0, 18], [-40, 34], [-120, 30], [-134, 0]], float)
        sh = shoe + base
        cv.drawPath(poly_path(sh), paint(hx("#1d2a3a"), a=a * foot_k))
        cv.drawPath(poly_path(sh), paint(hx("#4f6f8f"), a=a * foot_k, stroke=2.5))
        # leg going up-left out of frame
        cv.drawLine(base[0] - 95, base[1] - 20, base[0] - 170, base[1] - 260,
                    paint(hx("#1d2a3a"), a=a * foot_k, stroke=46, cap=skia.Paint.kRound_Cap))


def arrow(cv, p0, p1, c, a, w=8, head=20):
    if a <= 0:
        return
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    d = p1 - p0
    L_ = np.hypot(*d)
    if L_ < 1:
        return
    u = d / L_
    n = np.array([-u[1], u[0]])
    q = p1 - u * head
    cv.drawLine(*p0, *q, paint(c, a=0.45 * a, stroke=w * 2.2, blur=6))
    cv.drawLine(*p0, *q, paint(c, a=a, stroke=w, cap=skia.Paint.kRound_Cap))
    tri = np.array([p1, q + n * head * 0.7, q - n * head * 0.7])
    cv.drawPath(poly_path(tri), paint(c, a=a))


def draw_master(cv, t, g, a, hl, fill_k, glow, boost):
    if a <= 0:
        return
    y0, y1 = MC_Y - MC_R - 10, MC_Y + MC_R + 10
    body = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(MC_X0, y0, MC_X1, y1), 12, 12)
    cv.drawRRect(body, paint(hx("#1c2533"), a=a))
    cv.drawRRect(body, paint(mix(hx("#5d6879"), CYAN, hl), a=a, stroke=3))
    # bore
    cv.drawRect(skia.Rect.MakeLTRB(MC_X0 + 8, MC_Y - MC_R, MC_X1 - 8, MC_Y + MC_R), paint(hx("#0b111c"), a=a))
    # fluid in front of the piston
    px = g["mc"]
    if fill_k > 0:
        cv.drawRect(skia.Rect.MakeLTRB(px + 14, MC_Y - MC_R, MC_X1 - 8, MC_Y + MC_R),
                    paint(mix(hx("#7a4a08"), C_FLUID, 0.5 + 0.5 * glow), a=a * clamp(fill_k * 3)))
        if glow > 0:
            cv.drawRect(skia.Rect.MakeLTRB(px + 14, MC_Y - MC_R, MC_X1 - 8, MC_Y + MC_R),
                        paint(C_FLUID, a=0.35 * glow * a, blur=8))
    # piston
    cv.drawRect(skia.Rect.MakeLTRB(px - 6, MC_Y - MC_R + 2, px + 14, MC_Y + MC_R - 2), paint(C_STEEL, a=a))
    cv.drawRect(skia.Rect.MakeLTRB(px - 6, MC_Y - MC_R + 2, px + 14, MC_Y + MC_R - 2),
                paint(mix(hx("#3a4456"), CYAN, hl), a=a, stroke=2))
    # reservoir
    res = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(400, 418, 520, y0 + 2), 10, 10)
    cv.drawRRect(res, paint(hx("#20303f"), a=0.85 * a))
    cv.drawRect(skia.Rect.MakeLTRB(406, 438, 514, y0 - 2), paint(C_FLUID, a=0.35 * a))
    cv.drawRRect(res, paint(hx("#5d6879"), a=a, stroke=2))
    # pushrod from the pedal (through the booster when fitted)
    rod = g["rod"]
    cv.drawLine(rod[0], rod[1], px - 6, MC_Y, paint(hx("#d7dde6"), a=a, stroke=7, cap=skia.Paint.kRound_Cap))
    cv.drawCircle(*rod, 7, paint(YEL, a=a))
    if boost > 0:
        bx0, bx1 = 215.0, 295.0
        dr = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(bx0, MC_Y - 86, bx1, MC_Y + 86), 26, 26)
        cv.saveLayerAlpha(None, int(255 * clamp(boost * a)))
        cv.drawRRect(dr, paint(GREEN, a=0.35, blur=14))
        cv.drawRRect(dr, paint(hx("#123024")))
        cv.drawRRect(dr, paint(GREEN, stroke=4))
        dx = 255 + 8 * apply_k(t)
        cv.drawLine(dx, MC_Y - 78, dx, MC_Y + 78, paint(GREEN, a=0.8, stroke=4))
        draw_text(cv, "VAC", 255, MC_Y + 70, font("inter_xb", 20), INK, align="center", tracking=1)
        cv.restore()


def draw_caliper(cv, t, g, a, hl, fill_k, glow, heat, hl_rotor, a_rotor, clamp_k):
    s_in, s_body = pad_offsets(g)
    # ---- rotor (edge-on, vented): two cheeks with a vane channel between
    if a_rotor > 0:
        cheek_c = mix(mix(hx("#8f9aab"), hx("#ff8a2a"), 0.7 * heat), RED, 0.4 * heat)
        for (x0, x1) in ((ROT_X0, ROT_X0 + CHEEK), (ROT_X1 - CHEEK, ROT_X1)):
            pp = skia.Paint(AntiAlias=True)
            pp.setShader(lin_grad((0, ROT_TOP), (0, 1390), [(*cheek_c[:3], a_rotor), (*cheek_c[:3], 0.0)], [0.55, 1.0]))
            cv.drawRect(skia.Rect.MakeLTRB(x0, ROT_TOP, x1, 1390), pp)
            if heat > 0:
                cv.drawRect(skia.Rect.MakeLTRB(x0, ROT_TOP, x1, 1240), paint(hx("#ff6a2a"), a=0.5 * heat * a_rotor,
                                                                           blur=12))
        # vane channel
        ch = skia.Paint(AntiAlias=True)
        ch.setShader(lin_grad((0, ROT_TOP), (0, 1400), [hx("#0d1420", a_rotor), hx("#0d1420", 0.0)],
                              [0.6, 1.0]))
        cv.drawRect(skia.Rect.MakeLTRB(ROT_X0 + CHEEK, ROT_TOP, ROT_X1 - CHEEK, 1400), ch)
        # vane edges (dashed: vanes run radially, we see their cut edges)
        for x in (ROT_X0 + CHEEK, ROT_X1 - CHEEK):
            cv.drawLine(x, ROT_TOP, x, 1330, paint(hx("#4b5566"), a=0.7 * a_rotor, stroke=1.5))
        if hl_rotor > 0:
            cv.drawRect(skia.Rect.MakeLTRB(ROT_X0, ROT_TOP, ROT_X1, 1330), paint(CYAN, a=0.6 * hl_rotor * a_rotor,
                                                                              stroke=3))
    if a <= 0:
        return
    # ---- caliper body (slides by s_body): inboard housing with bore, bridge over the rim, outboard leg
    bx = s_body
    body = skia.Path()
    xi0, xi1 = BORE_X0 - 30 + bx, ROT_X0 - PAD_BACK - PAD_FRIC - G0 - 4 + bx   # inboard housing
    xo0, xo1 = ROT_X1 + G0 + PAD_FRIC + PAD_BACK + bx, ROT_X1 + G0 + PAD_FRIC + PAD_BACK + 50 + bx
    ytop, ybot = 860.0, 1200.0
    body.moveTo(xi0, ybot)
    body.lineTo(xi0, ytop + 20)
    body.quadTo(xi0, ytop, xi0 + 20, ytop)
    body.lineTo(xo1 - 20, ytop)
    body.quadTo(xo1, ytop, xo1, ytop + 20)
    body.lineTo(xo1, 1160)
    body.lineTo(xo0, 1160)
    body.lineTo(xo0, ROT_TOP - 16)
    body.lineTo(xi1 + 34, ROT_TOP - 16)
    body.lineTo(xi1 + 34, CAL_Y - CAL_R - 30)
    body.lineTo(xi1, CAL_Y - CAL_R - 30)
    body.lineTo(xi1, ybot)
    body.close()
    cv.saveLayerAlpha(None, int(255 * a))
    cv.drawPath(body, paint(mix(C_BODY, RED, 0.25 + 0.3 * hl)))
    cv.drawPath(body, paint(mix(hx("#8a96a8"), RED, hl), stroke=3))
    # bore (cut into the inboard housing)
    bore = skia.Rect.MakeLTRB(BORE_X0 + bx, CAL_Y - CAL_R, xi1 + 1, CAL_Y + CAL_R)
    cv.drawRect(bore, paint(hx("#0b111c")))
    pist_front = ROT_X0 - PAD_BACK - PAD_FRIC - G0 + s_in      # piston face touches the inner pad's backing plate
    pist_back = pist_front - PIST_LEN
    if fill_k > 0:
        fr = skia.Rect.MakeLTRB(BORE_X0 + bx, CAL_Y - CAL_R, pist_back, CAL_Y + CAL_R)
        cv.drawRect(fr, paint(mix(hx("#7a4a08"), C_FLUID, 0.5 + 0.5 * glow), a=clamp(fill_k)))
        if glow > 0:
            cv.drawRect(fr, paint(C_FLUID, a=0.35 * glow, blur=8))
    # piston (cup)
    pr = skia.Rect.MakeLTRB(pist_back, CAL_Y - CAL_R + 3, pist_front, CAL_Y + CAL_R - 3)
    cv.drawRect(pr, paint(hx("#c9d1dc")))
    cv.drawRect(pr, paint(mix(hx("#3a4456"), RED, hl), stroke=2.5))
    cv.drawRect(skia.Rect.MakeLTRB(pist_back + 16, CAL_Y - CAL_R + 18, pist_front - 18, CAL_Y + CAL_R - 18),
                paint(hx("#7d8798")))
    # inlet port
    cv.drawRect(skia.Rect.MakeLTRB(BORE_X0 - 30 + bx, CAL_Y - 8, BORE_X0 + bx, CAL_Y + 8), paint(hx("#0b111c")))
    cv.restore()
    # ---- pads: inner (moves with piston), outer (moves with body)
    for side in (-1, 1):
        if side < 0:
            xb1 = pist_front + PAD_BACK
            xb0 = pist_front
            xf0, xf1 = xb1, xb1 + PAD_FRIC
        else:
            xb0 = xo0 - PAD_BACK
            xb1 = xo0
            xf0, xf1 = xb0 - PAD_FRIC, xb0
        y0, y1 = 950.0, 1150.0
        cv.drawRect(skia.Rect.MakeLTRB(xb0, y0 - 6, xb1, y1 + 6), paint(hx("#9aa4b3"), a=a))
        cv.drawRect(skia.Rect.MakeLTRB(xf0, y0, xf1, y1), paint(mix(C_PAD, hx("#ff6a2a"), 0.6 * heat), a=a))
        if clamp_k > 0:
            cv.drawRect(skia.Rect.MakeLTRB(xf0, y0, xf1, y1), paint(RED, a=0.6 * clamp_k * a, blur=8))
        cv.drawRect(skia.Rect.MakeLTRB(xf0, y0, xf1, y1), paint(hx("#2b2118"), a=a, stroke=1.5))


def draw_box3(cv, pj, x0, x1, y0, y1, z0, z1, base, a, edge):
    """Axis-aligned box in 3D with simple face shading (visible faces only)."""
    P = lambda X, Y, z: pj(X, Y, z)
    faces = [
        ((x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (0, 0, -1)),
        ((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1), (0, 0, 1)),
        ((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1), (0, -1, 0)),
        ((x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1), (0, 1, 0)),
        ((x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1), (-1, 0, 0)),
        ((x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1), (1, 0, 0)),
    ]
    for f in faces:
        n = f[4]
        if pj.depth(*n) - pj.depth(0, 0, 0) >= 0:
            continue
        pts = np.array([P(*v) for v in f[:4]])
        k = {(0, -1, 0): 1.2, (0, 0, -1): 0.9, (0, 0, 1): 0.9, (-1, 0, 0): 0.75, (1, 0, 0): 0.75}.get(n, 0.6)
        cv.drawPath(poly_path(pts), paint(shade(base, k), a=a))
        cv.drawPath(poly_path(pts), paint(edge, a=a, stroke=2))


def wheel_omega(t):
    """Wheel-view spin rate (rad/s, slowed): steady, then slowing once the pads clamp, stopped by the heat beat."""
    w0 = 2.4
    k = ease(lin(t, T_HEAT, T_COOL))
    return w0 * (1 - k)


def _wheel_ang():
    ts = np.arange(0, T_TOTAL + 1.0, 1 / 120)
    w = np.array([wheel_omega(x) for x in ts])
    return ts, np.concatenate([[0], np.cumsum((w[1:] + w[:-1]) / 2 * np.diff(ts))])


_WT, _WA = _wheel_ang()


def draw_wheel_view(cv, t, a, heat, clamp_k, air_k):
    if a <= 0:
        return
    ang = float(np.interp(t, _WT, _WA))
    pj = Proj(WV[0], WV[1], 1.0, yaw=34, pitch=16)
    cv.saveLayerAlpha(None, int(255 * a))
    hub_c = hx("#7d8798")
    disc_c = mix(mix(hx("#9aa4b3"), hx("#ff8a2a"), 0.7 * heat), RED, 0.35 * heat)
    # rotor: vented disc, axis X (toward the viewer); outboard hat + hub on +X
    rev(cv, pj, "x", (0, 0), [-14, -14, 14, 14], [30, 100, 100, 30], disc_c, edge=hx("#3a4456"))
    # vane slots on the rim (front-facing only)
    for j in range(36):
        th = ang + j * TAU / 36
        if _radial_depth(pj, "x", th) < 0.1:
            p0 = pj(*_axmap("x", -5, 100.5, th, (0, 0)))
            p1 = pj(*_axmap("x", 5, 100.5, th, (0, 0)))
            cv.drawLine(*p0, *p1, paint(hx("#1a2130"), stroke=3))
    # drilled index marks on the outer face (turn with the rotor)
    for j in range(10):
        th = ang + j * TAU / 10 + 0.3
        q = pj(*_axmap("x", 14.5, 78, th, (0, 0)))
        cv.drawCircle(*q, 3.2, paint(hx("#3a4456")))
    # hat + hub
    rev(cv, pj, "x", (0, 0), [14, 14, 34, 34], [56, 56, 50, 20], hub_c, edge=hx("#3a4456"))
    for j in range(5):
        th = ang + j * TAU / 5
        q = pj(*_axmap("x", 34.5, 34, th, (0, 0)))
        cv.drawCircle(*q, 5, paint(YEL if j == 0 else hx("#2a3242")))
    if heat > 0:
        th = np.linspace(0, TAU, 73)
        rp = pj(*_axmap("x", 14, 92, th, (0, 0)))
        cv.drawPath(poly_path(rp), paint(hx("#ff6a2a"), a=0.45 * heat, stroke=16, blur=12))
    # air pumped out of the vanes (radially), once the heat beat starts
    if air_k > 0:
        for j in range(12):
            th = j * TAU / 12 + 0.2
            ph = (t * 0.9 + j * 0.37) % 1.0
            r = 104 + 60 * ph
            q = pj(*_axmap("x", 0, r, th, (0, 0)))
            cv.drawCircle(*q, 4.0, paint(CYAN, a=air_k * (1 - ph) * 0.9))
    # caliper straddling the rim at the top
    draw_box3(cv, pj, -26, 26, -118, -70, -42, 42, mix(C_BODY, RED, 0.4), 1.0, mix(hx("#8a96a8"), RED, 0.5))
    if clamp_k > 0:
        q = pj(26, -94, 0)
        cv.drawCircle(*q, 30, paint(RED, a=0.4 * clamp_k, blur=12))
    cv.restore()


def ledger(cv, t, a):
    if a <= 0:
        return
    boxes = [("FOOT", "70 LB", CYAN, T_SEVENTY_L), ("PUSHROD", "434 LB", CYAN, T_FOUR_L),
             ("FLUID", "≈550 PSI", AMBER, T_FIVE), ("PADS", "≈1,700 LB", RED, T_SEVENTEEN)]
    x0, w, gap, y = 60.0, 196.0, 30.0, 298.0
    for i, (name, val, c, tv) in enumerate(boxes):
        x = x0 + i * (w + gap)
        on = eout(lin(t, tv - 0.15, tv + 0.25))
        pop = 1 + 0.12 * (1 - eback(lin(t, tv - 0.15, tv + 0.3))) if on > 0 else 1
        rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, 92), 18, 18)
        cv.drawRRect(rr, paint(mix(hx("#0b111c"), shade(c, 0.25), 0.6 * on), a=0.9 * a))
        if on > 0:
            cv.drawRRect(rr, paint(c, a=0.45 * on * a, blur=12))
        cv.drawRRect(rr, paint(mix(hx("#2a3446"), c, on), a=a, stroke=2.5))
        draw_text(cv, name, x + w / 2, y + 30, font("inter_xb", 19), mix(MUTED, c, on), a=a, align="center",
                  tracking=3)
        cv.save()
        cv.translate(x + w / 2, y + 74)
        cv.scale(pop, pop)
        f = font("inter_blk", 38)
        while text_w(val if on > 0 else "—", f) > w - 18:
            f = font("inter_blk", f.getSize() - 2)
        draw_text(cv, val if on > 0.02 else "—", 0, 0, f, INK if on > 0 else MUTED, a=a, align="center")
        cv.restore()
        if i < 3:
            ax = x + w + 4
            cv.drawLine(ax, y + 46, ax + gap - 10, y + 46, paint(MUTED, a=a, stroke=3))
            cv.drawPath(poly_path(np.array([[ax + gap - 6, y + 46], [ax + gap - 14, y + 40], [ax + gap - 14, y + 52]])),
                        paint(MUTED, a=a))


def area_card(cv, t, a):
    """Right column: piston faces at the same scale; the big one split into 4 quarters = 4 small-piston areas."""
    if a <= 0:
        return
    x0, y0, x1, y1 = 75.0, 880.0, 340.0, 1350.0
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x0, y0, x1, y1), 22, 22)
    cv.drawRRect(rr, paint(hx("#07101a"), a=0.94 * a))
    cv.drawRRect(rr, paint(hx("#2a3446"), a=a, stroke=2))
    cx = (x0 + x1) / 2
    trade = ease(lin(t, T_CATCH - 0.2, T_CATCH + 0.3))
    ka = a * (1 - trade)
    if ka > 0:
        draw_text(cv, "PISTON AREA", cx, y0 + 40, font("inter_xb", 20), MUTED, a=ka, align="center", tracking=3)
        sa = appear(t, T_CALIPER_K - 0.1)
        cv.drawCircle(cx, y0 + 100, MC_R, paint(hx("#c9d1dc"), a=ka * sa))
        cv.drawCircle(cx, y0 + 100, MC_R, paint(CYAN, a=ka * sa, stroke=3))
        draw_text(cv, "MASTER · 1 IN", cx, y0 + 160, font("inter_xb", 19), CYAN, a=ka * sa, align="center",
                  tracking=1)
        cy = y0 + 255
        cv.drawCircle(cx, cy, CAL_R, paint(hx("#2a3242"), a=ka * sa))
        for q in range(4):
            on = eout(lin(t, T_FOUR_A + 0.12 * q, T_FOUR_A + 0.12 * q + 0.25))
            if on > 0:
                pth = skia.Path()
                pth.moveTo(cx, cy)
                pth.arcTo(skia.Rect.MakeLTRB(cx - CAL_R, cy - CAL_R, cx + CAL_R, cy + CAL_R), -90 + 90 * q, 90, False)
                pth.close()
                cv.drawPath(pth, paint(mix(hx("#c9d1dc"), RED, 0.35), a=ka * on))
                cv.drawPath(pth, paint(hx("#07101a"), a=ka * on, stroke=3))
        cv.drawCircle(cx, cy, CAL_R, paint(RED, a=ka * sa, stroke=3))
        draw_text(cv, "CALIPER · 2 IN", cx, cy + 96, font("inter_xb", 19), RED, a=ka * sa, align="center",
                  tracking=1)
        k4 = appear(t, T_AREA)
        draw_text(cv, "4× AREA", cx, y1 - 66, font("inter_blk", 36), INK, a=ka * k4, align="center", tracking=2)
        k5 = appear(t, T_HARDER)
        draw_text(cv, "4× FORCE", cx, y1 - 22, font("inter_blk", 36), RED, a=ka * k5, align="center", tracking=2)
    kt = a * trade
    if kt > 0:
        draw_text(cv, "PISTON TRAVEL", cx, y0 + 40, font("inter_xb", 20), MUTED, a=kt, align="center", tracking=3)
        g = geom(t)
        mc_f = (g["mc"] - MC_PIST0) / TRAVEL_MC
        cal_f = g["cal"] / TRAVEL_MC
        for i, (name, fr, c) in enumerate((("MASTER", mc_f, CYAN), ("CALIPER", cal_f, RED))):
            bx = cx - 62 + i * 124
            by0, by1 = y0 + 80, y0 + 300
            cv.drawLine(bx, by1, bx, by0, paint(hx("#263043"), a=kt, stroke=26, cap=skia.Paint.kRound_Cap))
            if fr > 0.01:
                cv.drawLine(bx, by1, bx, by1 - (by1 - by0) * clamp(fr), paint(c, a=kt, stroke=26,
                                                                              cap=skia.Paint.kRound_Cap))
            draw_text(cv, name, bx, by1 + 42, font("inter_xb", 18), c, a=kt, align="center", tracking=1)
        kq = appear(t, T_QUARTER)
        draw_text(cv, "¼ THE", cx, y1 - 70, font("inter_blk", 32), INK, a=kt * kq, align="center", tracking=2)
        draw_text(cv, "TRAVEL", cx, y1 - 30, font("inter_blk", 32), RED, a=kt * kq, align="center", tracking=2)


def draw_chain(cv, t, k):
    if k <= 0:
        return
    ke = 1 - current.ending_k(t)
    kk = clamp(k * ke)
    g = geom(t)
    p = pressure_k(t)
    heat = ease(lin(t, T_FRICTION - 0.2, T_HEATW + 0.3)) * (1 - 0.35 * ease(lin(t, T_AIR, T_COOL + 0.6)))
    a_ped = appear(t, T_PEDAL_L)
    a_mc = appear(t, T_MASTER)
    a_line = appear(t, T_LINE)
    fill = ease(lin(t, T_FLUID - 0.2, T_BARELY + 0.4))
    a_cal = appear(t, T_CALIPER)
    a_rot = appear(t, T_STEEL)
    a_wv = appear(t, T_ROTOR)
    hl_ped = win(t, T_LEVERW - 0.1, T_PARTS, 0.2, 0.3)
    hl_mc = win(t, T_MASTER - 0.1, T_LINE, 0.2, 0.3)
    hl_cal = win(t, T_CALIPER - 0.1, T_STEEL, 0.2, 0.3) + win(t, T_CALIPER_K - 0.1, T_TRADE, 0.2, 0.3)
    hl_rot = win(t, T_STEEL - 0.1, T_RE, 0.2, 0.3)
    glow = p * (0.75 + 0.25 * math.sin(t * 8))
    clamp_k = p * clamp((g["a"] - 0.9) * 10)
    boost = boost_k(t)
    foot_k = appear(t, T_SEVENTY_L - 0.3)
    card = win(t, T_CALIPER_K - 0.2, T_HEAT + 0.2, 0.3, 0.3)

    cv.save()
    cv.translate(DXC, 0)
    zk = 1 - ease(lin(t, T_PARTS - 0.4, T_SMALL + 0.1))
    if zk > 0:
        z = 1 + 0.55 * zk
        cv.translate(PIV[0] + 170 * zk, PIV[1] + 20 * zk)
        cv.scale(z, z)
        cv.translate(-PIV[0], -PIV[1])
    cv.saveLayerAlpha(None, int(255 * kk))
    # pipe first (behind)
    if a_line > 0:
        draw_pipe(cv, PIPE, 14, a_line, fill, glow)
        pressure_dots(cv, t, PIPE, a_line, p)
    draw_master(cv, t, g, a_mc, hl_mc, fill, glow, boost)
    draw_caliper(cv, t, g, a_cal, clamp(hl_cal), fill, glow, heat, hl_rot, a_rot, clamp_k)
    draw_pedal(cv, t, g, a_ped, hl_ped, foot_k)
    draw_wheel_view(cv, t, a_wv * (1 - card), heat, clamp_k, ease(lin(t, T_VANES - 0.2, T_AIR + 0.2)) *
                    (1 - ease(lin(t, T_BOOST + 0.5, T_BOOST + 1.2))))
    # air up the edge-on vane channel
    ak = ease(lin(t, T_VANES - 0.2, T_AIR + 0.2)) * (1 - ease(lin(t, T_BOOST + 0.5, T_BOOST + 1.2)))
    if ak > 0:
        xc = (ROT_X0 + ROT_X1) / 2
        for j in range(9):
            ph = (t * 1.1 + j / 9) % 1.0
            y = 1330 - ph * 460
            cv.drawCircle(xc, y, 4.5, paint(CYAN, a=ak * (0.3 + 0.7 * math.sin(ph * math.pi))))
        arrow(cv, (xc, ROT_TOP - 4), (xc, ROT_TOP - 56), CYAN, ak, w=6, head=16)
    cv.restore()

    # ---- force arrows
    fa = win(t, T_SEVENTY_L - 0.2, T_KEY + 0.5, 0.25, 0.4) * kk
    if fa > 0:
        pad = g["pad"]
        arrow(cv, pad + np.array([-120, 46]), pad + np.array([-20, 46]), CYAN, fa, w=6, head=16)
        draw_text(cv, "70 LB", pad[0] - 120, pad[1] + 96, font("inter_blk", 30), CYAN, a=fa)
    ra = win(t, T_FOUR_L - 0.2, T_KEY + 0.5, 0.25, 0.4) * kk
    if ra > 0:
        y = MC_Y + 62
        arrow(cv, (205, y), (295, y), CYAN, ra, w=12, head=22)
        draw_text(cv, "434 LB", 250, y + 46, font("inter_blk", 30), INK, a=ra, align="center")
    cka = win(t, T_CLAMP - 0.2, T_TRADE + 0.2, 0.25, 0.3) * kk
    if cka > 0:
        arrow(cv, (ROT_X0 - 110, 1240), (ROT_X0 - 34, 1240), RED, cka, w=9, head=20)
        arrow(cv, (ROT_X1 + 110, 1240), (ROT_X1 + 34, 1240), RED, cka, w=9, head=20)
        pill(cv, (ROT_X0 + ROT_X1) / 2, 1300, "≈1,700 LB CLAMP", font("inter_xb", 27), INK, border=RED, a=cka,
             align="center", tracking=2, dot=RED)

    # ---- lever ratio: dimension marks along the arm
    dk = win(t, T_SIX - 0.25, T_PARTS + 0.4, 0.25, 0.3) * kk
    if dk > 0:
        d = g["d"]
        n = np.array([d[1], -d[0]])
        if n[0] < 0:
            n = -n
        for (r0, r1, txt, c, off) in ((0, ARM / ratio(t), "1×", YEL, 34), (0, ARM, "6×", CYAN, 70)):
            p0 = PIV + d * r0 + n * off
            p1 = PIV + d * r1 + n * off
            cv.drawLine(*p0, *p1, paint(c, a=dk, stroke=3))
            for q in (p0, p1):
                cv.drawLine(*(q - n * 10), *(q + n * 10), paint(c, a=dk, stroke=3))
            m = (p0 + p1) / 2 + n * 26
            draw_text(cv, txt, m[0], m[1] + 12, font("inter_blk", 34), c, a=dk, align="center")
    # ---- lever ratio
    lk = win(t, T_SIX - 0.2, T_PARTS + 0.4, 0.25, 0.3) * kk
    if lk > 0:
        pill(cv, 300, 700, "6.2 : 1 LEVER", font("inter_xb", 28), INK, border=YEL, a=lk, tracking=2, dot=YEL)
    bk = win(t, T_SHORTER - 0.2, T_END, 0.25, 0.3) * kk
    if bk > 0:
        pill(cv, 425, 780, "≈4 : 1 + BOOSTER", font("inter_xb", 28), INK, border=GREEN, a=bk, tracking=2, dot=GREEN)
    vk = win(t, T_VACUUM - 0.1, T_END, 0.25, 0.3) * kk
    if vk > 0:
        pill(cv, 425, 710, "VACUUM BOOSTER: +300 LB", font("inter_xb", 24), INK, border=GREEN, a=vk, tracking=1)

    # ---- labels (as named)
    brand.label(cv, t, "PIVOT", tuple(PIV + np.array([14, -10])), (300, 418), YEL, T_PIVOT - 0.35, T_PARTS + 0.2)
    brand.label(cv, t, "MASTER CYLINDER", (460, MC_Y + MC_R + 10), (330, 600), CYAN, T_MASTER - 0.1, T_WHEEL)
    brand.label(cv, t, "BRAKE FLUID", tuple(PIPE[2] + np.array([0, -60])), (430, 740), AMBER, T_FLUID - 0.1, T_RE)
    brand.label(cv, t, "CALIPER", (520, 870), (430, 800), RED, T_CALIPER - 0.1, T_RE + 0.2)
    brand.label(cv, t, "PADS", (ROT_X1 + G0 + 10, 950), (790, 900), YEL, T_CALIPER + 0.3, T_RE + 0.2)
    brand.label(cv, t, "ROTOR", (ROT_X1 - 10, 1230), (760, 1230), CYAN, T_STEEL - 0.1, T_RE + 0.2)
    brand.label(cv, t, "PISTON", (BORE_X0 + 50, CAL_Y), (470, 1250), RED, T_CALIPER_K - 0.1, T_AREA + 0.2)
    brand.label(cv, t, "VANES", (ROT_X0 + 30, 1100), (760, 1060), CYAN, T_VANES - 0.1, T_BOOST + 0.2)
    if a_wv > 0:
        wk = a_wv * kk * (1 - win(t, T_BOOST - 0.2, T_END, 0.3, 0.3))
        wk *= 1 - card
        draw_text(cv, "WHEEL VIEW", WV[0], WV[1] + 140, font("inter_xb", 19), MUTED, a=wk, align="center", tracking=3)
    # fluid barely compresses
    bck = win(t, T_BARELY - 0.15, T_WHEEL + 0.1, 0.25, 0.3) * kk
    if bck > 0:
        pill(cv, 575, 820, "BARELY COMPRESSES", font("inter_xb", 26), INK, border=AMBER, a=bck, align="center",
             tracking=2, dot=AMBER)

    # ---- rehook
    qk = win(t, T_RE - 0.05, T_KEY + 0.15, 0.25, 0.2) * kk
    if qk > 0:
        draw_text(cv, "?", 560, 830, font("inter_blk", 200), YEL, a=qk, align="center", glow=16)
    brand.stamp(cv, t, "FLUID ≠ FORCE", T_CANT - 0.2, dur=T_KEY - T_CANT + 0.2, center=(540, 1340), color=YEL,
                bg=hx("#2a2405"))
    # ---- key: same pressure everywhere
    for i, (pos, tt) in enumerate((((450, 578), T_SAME_K), ((540, 650), T_EVERY), ((500, 1228), T_EVERY + 0.35))):
        pk = win(t, tt - 0.1, T_CALIPER_K - 0.1, 0.25, 0.3) * kk
        if pk > 0:
            pill(cv, pos[0], pos[1], "550 PSI", font("inter_blk", 28), INK, border=AMBER, a=pk, align="center",
                 tracking=2, dot=AMBER)
    brand.stamp(cv, t, "SAME PRESSURE", T_SAME_K - 0.15, dur=T_FIVE - T_SAME_K + 0.3, center=(540, 1340), color=AMBER,
                bg=hx("#2a1d05"))
    area_card(cv, t, card * kk)
    brand.stamp(cv, t, "4× HARDER", T_HARDER - 0.1, dur=T_CLAMP - T_HARDER + 0.1, center=(540, 1340))
    # ---- trade
    brand.stamp(cv, t, "TRAVEL → FORCE", T_TRADEW - 0.1, dur=T_HEAT - T_TRADEW + 0.2, center=(540, 1340), color=YEL,
                bg=hx("#2a2405"))
    # ---- heat
    hk = win(t, T_MOTION - 0.15, T_VANES, 0.25, 0.3) * kk
    if hk > 0:
        pill(cv, 540, 1340, "MOTION → HEAT", font("inter_blk", 34), INK, border=hx("#ff6a2a"), a=hk, align="center",
             tracking=3, dot=hx("#ff6a2a"))
    ck = win(t, T_AIR - 0.1, T_BOOST + 0.2, 0.25, 0.3) * kk
    if ck > 0:
        pill(cv, 540, 1340, "AIR PUMPED THROUGH", font("inter_xb", 30), INK, border=CYAN, a=ck, align="center",
             tracking=2, dot=CYAN)
    cv.restore()
    # small print
    nk = kk * (1 - win(t, T_END - 0.4, T_TOTAL + 1, 0.2, 0.1))
    draw_text(cv, "SIMPLIFIED · ONE SCALE · GAPS EXAGGERATED", 540, 1400, font("inter_sb", 18), MUTED, a=0.85 * nk,
              align="center", tracking=2)


# ================================================================== header
def draw_header(cv, t):
    k = win(t, T_HOOK_OUT + 0.2, T_END, 0.3, 0.3)
    if k <= 0:
        return
    sec = [(0, "THE STOP", RED), (T_LEVER, "1 · THE LEVER", YEL), (T_PARTS, "2 · THE FLUID", AMBER),
           (T_RE, "THE QUESTION", YEL), (T_KEY, "3 · THE PISTONS", RED), (T_TRADE, "THE CATCH", YEL),
           (T_HEAT, "THE HEAT", hx("#ff6a2a")), (T_BOOST, "THE BOOSTER", GREEN), (T_OUTRO, "DISC BRAKES", RED)]
    txt, c = sec[0][1], sec[0][2]
    for ts, s, cc in sec:
        if t >= ts - 0.1:
            txt, c = s, cc
    brand.status_pill(cv, k, txt, c)
    if t < T_LEVER - 0.2:
        brand.note(cv, "ILLUSTRATION", 0.9 * k, dy=-40)


# ================================================================== draw
def draw(cv, t):
    draw_hook(cv, t, scene_k(t, S_HOOK, 0.0, 0.35))
    draw_chain(cv, t, scene_k(t, S_CHAIN, 0.4, 0.3))
    lk = win(t, T_LEVER - 0.1, T_END, 0.3, 0.3)
    ledger(cv, t, lk * (1 - current.ending_k(t)))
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


def _roll(dur):
    """Tyres on a wet road + soft engine hum, slowing to a stop with a light pad hiss while braking."""
    rng = np.random.default_rng(11)
    n = int(dur * SR)
    tt = np.arange(n) / SR
    v = np.array([car_speed(x) for x in tt[::480]]) / V0
    v = np.interp(tt, tt[::480], v)
    road = _lp(rng.standard_normal(n), 900) - _lp(rng.standard_normal(n), 120) * 0.5
    rpm = 800 + 1200 * v
    ph = np.cumsum(rpm * 2 / 60.0) / SR
    hum = np.sin(np.pi * np.clip((ph % 1.0) / 0.6, 0, 1)) ** 2
    hum = _lp(hum, 400) - _lp(hum, 40)
    braking = ((tt > T_BRAKE_ON) & (tt < T_STOPPED)).astype(float)
    hiss = _hp(_lp(rng.standard_normal(n), 5000), 1800) * braking * v
    x = road * (0.15 + 0.85 * v) + hum * 1.2 + hiss * 0.5
    env = np.minimum(1, tt / 0.05) * np.minimum(1, (dur - tt) / 0.6)
    return _norm(np.tanh(x * 1.2) * env, 0.8)


def _hum(dur):
    """Rotor hum in the wheel view: low tone that winds down as the pads slow it."""
    n = int(dur * SR)
    tt = np.arange(n) / SR
    t_abs = T_ROTOR + tt
    w = np.array([wheel_omega(x) for x in t_abs[::480]])
    w = np.interp(tt, tt[::480], w) / 2.4
    f = 70 + 90 * w
    ph = TAU * np.cumsum(f) / SR
    x = (np.sin(ph) + 0.3 * np.sin(2 * ph)) * w
    env = np.minimum(1, tt / 0.6) * np.minimum(1, (dur - tt) / 0.5)
    return _norm(x * env, 0.5)


def _air(dur):
    """Air rushing through the vanes: band-passed noise swell."""
    rng = np.random.default_rng(3)
    n = int(dur * SR)
    tt = np.arange(n) / SR
    x = _hp(_lp(rng.standard_normal(n), 2500), 400)
    env = np.minimum(1, tt / 0.5) * np.minimum(1, (dur - tt) / 0.6)
    return _norm(x * env, 0.6)


def _make_sfx():
    import soundfile as sf
    os.makedirs(SFX_DIR, exist_ok=True)
    clips = {
        "car_brake": _roll(T_STOPPED + 1.0),
        "rotor_hum": _hum(T_COOL - T_ROTOR + 0.6),
        "vane_air": _air(T_BOOST - T_VANES + 0.6),
    }
    for name, x in clips.items():
        sf.write(os.path.join(SFX_DIR, f"{name}.wav"), x, SR)


BEAT_ANCHOR = T_FOUR_A
MUSIC_START = T_WHAT


def sound():
    _make_sfx()
    sfx = [(0.0, "car_brake", 0.45), (T_CAR_H - 0.25, "impact", 0.4), (T_HOOK_OUT - 0.1, "whoosh_big", 0.3),
           (T_MULT - 0.3, "whoosh_down", 0.35), (T_LEVERW - 0.05, "tick", 0.3), (T_FOUR_L - 0.1, "clunk", 0.3),
           (T_MASTER - 0.05, "tick", 0.3), (T_FLUID - 0.1, "hiss", 0.15), (T_CALIPER - 0.05, "clunk", 0.3),
           (T_ROTOR - 0.05, "rotor_hum", 0.2), (T_CANT - 0.2, "impact", 0.3), (T_SAME_K - 0.1, "whoosh_up", 0.25),
           (T_FOUR_A - 0.05, "tick", 0.3), (T_FOUR_B - 0.05, "impact", 0.35), (T_CLAMP - 0.05, "clunk", 0.4),
           (T_CATCH - 0.1, "hiss", 0.2), (T_QUARTER - 0.05, "tick", 0.3), (T_TRADEW - 0.1, "impact", 0.3),
           (T_HEATW - 0.1, "whoosh_up", 0.25), (T_VANES - 0.1, "vane_air", 0.25), (T_VACUUM - 0.1, "hiss", 0.25),
           (T_SHORTER - 0.05, "clunk", 0.3)]
    return {"build": (T_RE, T_FOUR_A), "drop": (T_FOUR_A, T_OUTRO - 0.05), "sfx": sfx, "music_gain": 0.55}
