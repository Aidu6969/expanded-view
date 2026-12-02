"""Starter motor visuals + sound plan. Every cue is tied to a narration word via F(line, word).

Scenes
  DASH    (hook)      night, driver's view: windshield, instrument binnacle with the tach, steering wheel rim, a key
                      turns in the ignition and the needle starts to crank. X-ray push into the starter:
                      the pinion shoots out, bites the flywheel ring, cranks, the engine fires -> SO WHY NO DAMAGE?
  MECH    (what..)    3/4 view: flywheel ring gear (face) + starter motor behind it along the crank axis, pinion on its
                      nose, overrunning-clutch drum, shift fork (lever), solenoid on top with its heavy contacts,
                      battery cable and the thin wire from the key.
          problem     only the engine: STOPPED; loop TURNING -> AIR + FUEL -> POWER needs a first spin.
          parts       starter, pinion, ring gear, flywheel labelled as named.
          how         key -> small current -> solenoid; job 1 lever shoves the pinion in; job 2 contacts close,
                      battery current floods the motor; cranking.
          spin        speed panel: motor thousands of rpm vs engine ~100 rpm; SPEED -> MUSCLE.
          rehook      engine fires, ring races, pinion would be spun far too fast: OVERSPEED.
  CLUTCH  (key)       face-on roller one-way clutch: motor side (inner) drives -> rollers wedge, LOCKED; pinion side
                      (outer) overruns -> rollers roll to the wide end, FREEWHEELING.
  MECH    (result)    key released: contacts open, spring pulls the pinion back out; engine keeps running.

Model: ring speed w_r(t) (rad/s on screen, slowed) is set per phase; the pinion meshes at ratio NR/NP (10 vs 40 teeth,
simplified: real ring gears have far more teeth); while cranking, motor speed = pinion speed; once the engine fires the
clutch freewheels, so the motor keeps its own speed while the pinion follows the ring.
"""
import math
import os

import numpy as np
import skia

from ev import brand, current, look
from ev.current import tl
from ev.gfx import *
from ev.parts import flow, rev

F, L = tl.find, tl.line
T_TOTAL = tl.total
T_END, T_TOPIC = current.t_end, current.t_topic
T_HOOK_OUT = current.hook_out

# ================================================================== cue times
T_START = F("hook", "start")
T_TINY = F("hook", "tiny")
T_SHOOT = F("hook", "shoots")
T_BITES = F("hook", "bites")
T_WRECK = F("hook", "wreck")
T_FIRESH = F("hook", "fires?")
T_WHAT = L("what")["start"]
T_REALLY = F("what", "really")
T_SECOND = F("what", "second.")
T_PROB = L("problem")["start"]
T_CANT = F("problem", "can't")
T_POWER = F("problem", "power")
T_TURNING = F("problem", "turning.")
T_SPIN0 = F("problem", "spin")
T_PARTS = L("parts")["start"]
T_STARTER = F("parts", "starter")
T_BOLTED = F("parts", "bolted")
T_PINION = F("parts", "pinion.")
T_RING = F("parts", "ring")
T_FLY = F("parts", "flywheel.")
T_HOW = L("how")["start"]
T_KEYW = F("how", "key,")
T_CURRENT = F("how", "current")
T_SOL = F("how", "solenoid,")
T_TWO = F("how", "two")
T_SHOVES = F("how", "shoves")
T_CLOSES = F("how", "closes")
T_HUNDREDS = F("how", "hundreds")
T_MOTORW = F("how", "motor.")
T_SPIN = L("spin")["start"]
T_GIANT = F("spin", "giant")
T_THOUS = F("spin", "thousands")
T_ENGW = F("spin", "engine")
T_HUND = F("spin", "hundred.")
T_MUSCLE = F("spin", "muscle.")
T_RE = L("rehook")["start"]
T_FIRES = F("rehook", "fires")
T_IDLE = F("rehook", "idle.")
T_TRYING = F("rehook", "trying")
T_KEY = L("key")["start"]
T_ONEWAY = F("key", "one-way")
T_PUSH = F("key", "push")
T_CANTK = F("key", "can't")
T_BACKK = F("key", "back.")
T_FREE = F("key", "freewheels,")
T_BIKE = F("key", "bike")
T_RES = L("result")["start"]
T_LET = F("result", "let")
T_SPRING = F("result", "spring")
T_YANK = F("result", "yanks")
T_OUTRO = L("outro")["start"]

# ================================================================== model
NR, NP = 40, 10
RATIO = NR / NP
W_CRANK = 0.9          # ring rad/s while cranking (slowed)
W_RUN = 5.0            # ring rad/s once the engine runs (slowed)
W_MOTOR_FREE = W_CRANK * RATIO


def engaged(t):
    """Pinion travel 0 = parked .. 1 = meshed with the ring."""
    if t < T_WHAT:
        return ease(lin(t, T_SHOOT - 0.05, T_SHOOT + 0.22)) * (1 - ease(lin(t, T_WHAT - 0.25, T_WHAT)))
    return ease(lin(t, T_SHOVES - 0.05, T_SHOVES + 0.45)) * (1 - ease(lin(t, T_YANK - 0.1, T_YANK + 0.25)))


def contacts(t):
    if t < T_WHAT:
        return clamp(lin(t, T_BITES - 0.15, T_BITES - 0.05)) * (1 - lin(t, T_WHAT - 0.3, T_WHAT - 0.2))
    return clamp(lin(t, T_CLOSES + 0.1, T_CLOSES + 0.2)) * (1 - lin(t, T_LET, T_LET + 0.1))


def energised(t):
    if t < T_WHAT:
        return clamp(lin(t, T_SHOOT - 0.15, T_SHOOT - 0.05)) * (1 - lin(t, T_WHAT - 0.3, T_WHAT - 0.2))
    return clamp(lin(t, T_SOL - 0.3, T_SOL)) * (1 - lin(t, T_LET, T_LET + 0.1))


def w_ring(t):
    if t < T_WHAT:
        return smooth(t, [(T_BITES, 0.0), (T_BITES + 0.3, W_CRANK), (T_FIRESH - 0.1, W_CRANK), (T_FIRESH + 0.5, W_RUN)])
    return smooth(t, [(T_HUNDREDS, 0.0), (T_HUNDREDS + 0.5, W_CRANK), (T_FIRES, W_CRANK), (T_FIRES + 0.7, W_RUN)])


def cranking(t):
    return (T_BITES <= t < T_FIRESH) or (T_HUNDREDS <= t < T_FIRES)


def w_motor(t):
    if cranking(t):
        return w_ring(t) * RATIO
    return W_MOTOR_FREE * contacts(t) if t >= T_FIRESH else 0.0


DT = 1 / 120
_TG = np.arange(0, T_TOTAL + 1, DT)
_WR = np.array([w_ring(float(x)) for x in _TG])
_WP = np.array([w_ring(float(x)) * RATIO * (engaged(float(x)) > 0.5) for x in _TG])
_WM = np.array([w_motor(float(x)) for x in _TG])
_RESET = _TG >= T_WHAT


def _integ(w):
    th = np.cumsum(w) * DT
    i0 = np.argmax(_RESET)
    th[i0:] -= th[i0]
    return th


_THR, _THP, _THM = _integ(_WR), _integ(_WP), _integ(_WM)


def th_ring(t):
    return float(np.interp(t, _TG, _THR))


def th_pin(t):
    return -float(np.interp(t, _TG, _THP))


def th_motor(t):
    return -float(np.interp(t, _TG, _THM))


# ================================================================== 3D layout
PJ = Proj(320, 900, 1.15, yaw=58, pitch=20)
R_PITCH = 220.0
MOD = 2 * R_PITCH / NR
RP_PITCH = MOD * NP / 2
ADD = 8.0
PX = R_PITCH + RP_PITCH            # pinion axis X
RING_Z = (0.0, 26.0)
PARK = 85.0                          # pinion travel along the axis
MOTOR_Z = (150.0, 400.0)
SOL_Y, SOL_Z = -150.0, (175.0, 380.0)
PIV = (-100.0, 124.0)                # fork pivot (Y, z)


def gear_prof(cx, cy, n, r_root, r_tip, th, offset=0.0):
    p = math.pi / n
    pts = []
    for k in range(n):
        a = th + offset + 2 * k * p
        for da, r in ((-0.62, r_root), (-0.34, r_tip), (0.34, r_tip), (0.62, r_root)):
            pts.append((cx + r * math.cos(a + da * p), cy + r * math.sin(a + da * p)))
        for j in (0.33, 0.66):
            aa = a + (0.62 + 0.76 * j) * p
            pts.append((cx + r_root * math.cos(aa), cy + r_root * math.sin(aa)))
    return np.array(pts)


def pin_z(t):
    return PARK * (1 - engaged(t))


def P3(X, Y, z):
    return np.array(PJ(X, Y, z), float)


RING_C = P3(0, 0, 0)
PIN_C_MESH = P3(PX, 0, 0)


# ================================================================== drawing: mechanism
def draw_ring(cv, t, a=1.0, hl=0.0, fire=0.0):
    th = th_ring(t)
    prof = gear_prof(0, 0, NR, R_PITCH - ADD, R_PITCH + ADD, th)
    base = mix(hx("#9aa6b8"), hx("#ff8a3d"), 0.4 * fire)
    extrude(cv, PJ, prof, RING_Z[0], RING_Z[1], base, alpha=a, rim=mix(hx("#c9d4e4"), YEL, hl) if hl > 0 else None,
            rim_w=2.5, rim_glow=hl)
    if a <= 0:
        return
    cv.saveLayerAlpha(None, int(255 * clamp(a)))
    # flywheel face: darker disc inside the ring teeth, bolt circle, crank hub, a paint mark to show rotation
    disc = PJ.pts(circle_prof(0, 0, R_PITCH - 24, 72), RING_Z[0] - 0.5)
    cv.drawPath(poly_path(disc), paint(hx("#3a4456")))
    cv.drawPath(poly_path(disc), paint(hx("#6f7c92"), stroke=2))
    face = PJ.pts(circle_prof(0, 0, R_PITCH - 56, 72), RING_Z[0] - 0.6)
    cv.drawPath(poly_path(face), paint(hx("#4a5568")))
    for k in range(6):
        ang = th + k * math.pi / 3
        b = P3(70 * math.cos(ang), 70 * math.sin(ang), -0.8)
        cv.drawCircle(b[0], b[1], 11, paint(hx("#222a38")))
        cv.drawCircle(b[0], b[1], 11, paint(hx("#8d9bb0"), stroke=2))
    hub = PJ.pts(circle_prof(0, 0, 40, 48), -1.0)
    cv.drawPath(poly_path(hub), paint(hx("#2a3242")))
    cv.drawPath(poly_path(hub), paint(hx("#9aa6b8"), stroke=2.5))
    m0, m1 = P3(105 * math.cos(th), 105 * math.sin(th), -1), P3(170 * math.cos(th), 170 * math.sin(th), -1)
    cv.drawLine(m0[0], m0[1], m1[0], m1[1], paint(RED, stroke=9, cap=skia.Paint.kRound_Cap))
    if fire > 0:
        cv.drawCircle(RING_C[0], RING_C[1], 200, paint(hx("#ff8a1f"), a=0.45 * fire, blur=60))
        cv.drawCircle(RING_C[0], RING_C[1], 70, paint(hx("#fff1c4"), a=0.6 * fire, blur=20))
    cv.restore()


def draw_starter(cv, t, a=1.0, hl_motor=0.0, hl_pin=0.0, hl_clutch=0.0, hl_sol=0.0, pin_hot=0.0):
    if a <= 0:
        return
    cv.saveLayerAlpha(None, int(255 * clamp(a)))
    e = engaged(t)
    pz = pin_z(t)
    en = energised(t)
    ct = contacts(t)
    # motor body (far) + end cap
    rev(cv, PJ, "z", (PX, 0), [MOTOR_Z[0], MOTOR_Z[0] + 12, MOTOR_Z[1] - 12, MOTOR_Z[1]], [70, 84, 84, 74],
        mix(hx("#56637a"), hx("#7a5a2a"), 0.35 * ct), edge=mix(hx("#9fb0c8"), YEL, hl_motor) if hl_motor else None,
        glow=hl_motor)
    # armature glow when current flows
    if ct > 0:
        c0 = P3(PX, 0, (MOTOR_Z[0] + MOTOR_Z[1]) / 2)
        cv.drawCircle(c0[0], c0[1], 90, paint(AMBER, a=0.22 * ct, blur=30))
    # front nose housing
    rev(cv, PJ, "z", (PX, 0), [MOTOR_Z[0] - 15, MOTOR_Z[0]], [40, 62], hx("#6b7890"))
    # shaft from nose to the clutch drum
    rev(cv, PJ, "z", (PX, 0), [min(pz + 50, MOTOR_Z[0] - 22), MOTOR_Z[0] - 15], [15, 15], STEEL)
    # shaft mark (motor speed)
    thm = th_motor(t)
    sm = P3(PX + 15 * math.cos(thm), 15 * math.sin(thm), MOTOR_Z[0] - 30)
    cv.drawCircle(sm[0], sm[1], 5, paint(CYAN))
    # overrunning clutch drum (moves with the pinion)
    rev(cv, PJ, "z", (PX, 0), [pz + 26, pz + 30, pz + 48, pz + 52], [36, 46, 46, 40],
        mix(hx("#7d8aa0"), YEL, 0.35 * hl_clutch), edge=YEL if hl_clutch else None, glow=hl_clutch)
    # pinion gear
    thp = th_pin(t)
    prof = gear_prof(PX, 0, NP, RP_PITCH - ADD, RP_PITCH + ADD, thp, offset=math.pi / NP)
    base = mix(hx("#c3cdda"), hx("#ff6a4a"), 0.6 * pin_hot)
    rim = YEL if hl_pin > 0 else (RED if pin_hot > 0 else None)
    extrude(cv, PJ, prof, pz, pz + 26, base, rim=rim, rim_w=2.5, rim_glow=max(hl_pin, pin_hot))
    if pin_hot > 0:
        pc = P3(PX, 0, pz)
        cv.drawCircle(pc[0], pc[1], 80, paint(RED, a=0.35 * pin_hot, blur=26))
    # shift fork (lever): bottom in the drum's collar groove, pivot, top on the solenoid plunger
    zb = pz + 39
    zt = 2 * PIV[1] - zb
    yb, yt = -40.0, SOL_Y
    p_b, p_piv, p_t = P3(PX, yb, zb), P3(PX, PIV[0], PIV[1]), P3(PX, yt, zt)
    cv.drawLine(p_b[0], p_b[1], p_t[0], p_t[1], paint(hx("#2a3242"), stroke=16, cap=skia.Paint.kRound_Cap))
    cv.drawLine(p_b[0], p_b[1], p_t[0], p_t[1], paint(hx("#b8c4d4"), stroke=10, cap=skia.Paint.kRound_Cap))
    cv.drawCircle(p_piv[0], p_piv[1], 9, paint(hx("#0b111c")))
    cv.drawCircle(p_piv[0], p_piv[1], 9, paint(INK, stroke=3))
    # plunger rod from the lever top into the solenoid
    rev(cv, PJ, "z", (PX, SOL_Y), [zt, SOL_Z[0] + 10], [11, 11], hx("#d6dee9"))
    # solenoid can (nearest, on top)
    sol_base = mix(hx("#5d6a82"), hx("#8a6a2a"), 0.5 * en)
    rev(cv, PJ, "z", (PX, SOL_Y), [SOL_Z[0], SOL_Z[0] + 8, SOL_Z[1] - 8, SOL_Z[1]], [44, 54, 54, 46], sol_base,
        edge=mix(hx("#9fb0c8"), AMBER, max(en, hl_sol)), glow=max(0.7 * en, hl_sol))
    if en > 0:
        c0 = P3(PX, SOL_Y, (SOL_Z[0] + SOL_Z[1]) / 2)
        cv.drawCircle(c0[0], c0[1], 70, paint(AMBER, a=0.25 * en, blur=24))
    # heavy contacts on the back cap: two studs + copper bridge that the plunger pushes onto them
    for dx in (-26, 26):
        s0, s1 = P3(PX + dx, SOL_Y - 30, SOL_Z[1] + 2), P3(PX + dx, SOL_Y - 30, SOL_Z[1] + 26)
        cv.drawLine(s0[0], s0[1], s1[0], s1[1], paint(hx("#c9a25a"), stroke=10, cap=skia.Paint.kRound_Cap))
    zbridge = SOL_Z[1] + 26 + 18 * (1 - ct)
    b0, b1 = P3(PX - 34, SOL_Y - 30, zbridge), P3(PX + 34, SOL_Y - 30, zbridge)
    cv.drawLine(b0[0], b0[1], b1[0], b1[1], paint(mix(hx("#b87333"), YEL, ct), stroke=9, cap=skia.Paint.kRound_Cap))
    if ct > 0:
        cv.drawLine(b0[0], b0[1], b1[0], b1[1], paint(YEL, a=0.6 * ct, stroke=22, blur=8))
    cv.restore()


# wiring (screen space)
STUD_A = P3(PX - 26, SOL_Y - 30, SOL_Z[1] + 26)
STUD_B = P3(PX + 26, SOL_Y - 30, SOL_Z[1] + 26)
SOL_FRONT_TOP = P3(PX, SOL_Y - 52, SOL_Z[0] + 30)
MOTOR_TOP = P3(PX, -80, MOTOR_Z[1] - 40)
BATT = (760.0, 520.0)
KEY_NODE = (170.0, 560.0)
CABLE_BATT = np.array([BATT, (BATT[0] + 10, 560), (STUD_A[0] - 6, STUD_A[1] - 40), tuple(STUD_A)])
CABLE_MOTOR = np.array([tuple(STUD_B), (STUD_B[0] + 50, STUD_B[1] + 40), (MOTOR_TOP[0] + 40, MOTOR_TOP[1] - 10),
                        tuple(MOTOR_TOP)])
WIRE_KEY = np.array([KEY_NODE, (420, 560), (SOL_FRONT_TOP[0] - 40, SOL_FRONT_TOP[1] - 50), tuple(SOL_FRONT_TOP)])


def _smooth_path(pts, n=80):
    from ev.parts import spline
    return spline(pts, n)


CABLE_BATT = _smooth_path(CABLE_BATT)
CABLE_MOTOR = _smooth_path(CABLE_MOTOR)
WIRE_KEY = _smooth_path(WIRE_KEY)


def draw_wiring(cv, t, a):
    if a <= 0:
        return
    ct = contacts(t)
    en = energised(t)
    for pth, w in ((CABLE_BATT, 22), (CABLE_MOTOR, 22)):
        cv.drawPath(poly_path(pth, close=False), paint(hx("#0b111c"), a=a, stroke=w + 6, cap=skia.Paint.kRound_Cap))
        cv.drawPath(poly_path(pth, close=False), paint(mix(hx("#7a2a2a"), RED, 0.6 * ct), a=a, stroke=w,
                                                       cap=skia.Paint.kRound_Cap))
    cv.drawPath(poly_path(WIRE_KEY, close=False), paint(hx("#0b111c"), a=a, stroke=9))
    cv.drawPath(poly_path(WIRE_KEY, close=False), paint(mix(hx("#5a6577"), AMBER, en), a=a, stroke=5))
    # battery current: always available up to the open contacts; through the motor only when they close
    flow(cv, CABLE_BATT, t, 260, 30, AMBER, r=6, a=a * (0.35 + 0.65 * ct))
    if ct > 0:
        flow(cv, CABLE_MOTOR, t, 420, 26, AMBER, r=7, a=a * ct)
    if en > 0:
        flow(cv, WIRE_KEY, t, 220, 42, AMBER, r=4, a=a * en, glow=True)
    # battery
    bx, by = BATT
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(bx - 70, by - 60, 140, 80), 10, 10)
    cv.drawRRect(rr, paint(hx("#1a2130"), a=a))
    cv.drawRRect(rr, paint(hx("#6b7b94"), a=a, stroke=2.5))
    for dx, s in ((-38, "−"), (38, "+")):
        cv.drawRect(skia.Rect.MakeXYWH(bx + dx - 10, by - 74, 20, 14), paint(hx("#c9a25a"), a=a))
    draw_text(cv, "12 V", bx, by - 10, font("inter_xb", 26), INK, a=a, align="center", tracking=2)
    # key node
    kx, ky = KEY_NODE
    cv.drawCircle(kx, ky, 34, paint(hx("#0b111c"), a=a))
    cv.drawCircle(kx, ky, 34, paint(mix(MUTED, AMBER, en), a=a, stroke=3))
    draw_key_icon(cv, kx, ky, 0.55, math.radians(70 * en), a)


def draw_key_icon(cv, x, y, s, ang, a=1.0):
    cv.save()
    cv.translate(x, y)
    cv.rotate(math.degrees(ang))
    cv.scale(s, s)
    cv.drawCircle(-30, 0, 26, paint(hx("#d6dee9"), a=a))
    cv.drawCircle(-30, 0, 10, paint(hx("#0b111c"), a=a))
    cv.drawRect(skia.Rect.MakeLTRB(-6, -9, 52, 9), paint(hx("#d6dee9"), a=a))
    for xx in (14, 28, 42):
        cv.drawRect(skia.Rect.MakeLTRB(xx, 9, xx + 8, 18), paint(hx("#d6dee9"), a=a))
    cv.restore()


# ================================================================== hook: driver's view
def draw_dash(cv, t, a):
    if a <= 0:
        return
    cv.saveLayerAlpha(None, int(255 * clamp(a)))
    look.night_sky(cv, horizon=700, t=t, glow=hx("#3d7aff"), glow_a=0.18)
    # hood edge
    hood = np.array([[0, 700], [1080, 700], [1080, 660], [760, 640], [320, 640], [0, 660]])
    cv.drawPath(poly_path(hood), paint(hx("#0c111b")))
    # dashboard
    dash = skia.Path()
    dash.moveTo(0, 690); dash.cubicTo(300, 640, 780, 640, 1080, 690); dash.lineTo(1080, 1920); dash.lineTo(0, 1920)
    dp = skia.Paint(AntiAlias=True)
    dp.setShader(lin_grad((0, 650), (0, 1500), [hx("#1b2333"), hx("#0b0f17")]))
    cv.drawPath(dash, dp)
    cv.drawPath(dash, paint(hx("#3a4559"), stroke=2))
    # binnacle hood
    bh = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(240, 690, 840, 1180), 120, 120)
    cv.drawRRect(bh, paint(hx("#070a10")))
    cv.drawRRect(bh, paint(hx("#2a3446"), stroke=3))
    # tach: cranking flicker after the key turns
    rpm = 0.0
    if t > 0.55:
        rpm = 200 + 45 * math.sin(t * 26) * clamp(lin(t, 0.55, 0.9))
        rpm *= clamp(lin(t, 0.55, 0.8))
    brand.gauge(cv, 540, 950, 200, rpm, vmax=8000, redline=6500, step_minor=500, step_major=1000, readout="", unit="")
    if t > 0.6:
        draw_text(cv, "CRANKING", 540, 1065, font("inter_xb", 34), YEL, a=clamp(lin(t, 0.6, 0.8)), align="center",
                  tracking=3)
    # warning lamps flash on then off (bulb check)
    on = win(t, 0.2, 0.9, 0.05, 0.2)
    for i, (x, c) in enumerate(((330, RED), (750, AMBER))):
        cv.drawCircle(x, 1110, 14, paint(mix(hx("#1a2130"), c, on)))
        if on > 0:
            cv.drawCircle(x, 1110, 24, paint(c, a=0.5 * on, blur=10))
    # steering wheel rim (in front)
    rim = paint(hx("#121722"), stroke=78)
    cv.drawArc(skia.Rect.MakeLTRB(40, 1150, 1040, 2150), 180, 180, False, rim)
    cv.drawArc(skia.Rect.MakeLTRB(40, 1150, 1040, 2150), 200, 140, False, paint(hx("#3a4559"), stroke=3))
    # ignition: lock cylinder + key turning to START
    kx, ky = 905, 1080
    cv.drawCircle(kx, ky, 52, paint(hx("#2a3242")))
    cv.drawCircle(kx, ky, 52, paint(hx("#8d9bb0"), stroke=4))
    for i, lab in enumerate(("OFF", "ON", "START")):
        ang = math.radians(-90 + 45 * i)
        draw_text(cv, lab, kx + 84 * math.cos(ang) - 20, ky + 84 * math.sin(ang) + 8, font("inter_xb", 18),
                  RED if lab == "START" else MUTED, tracking=1)
    turn = math.radians(-90 + 90 * ease(lin(t, 0.1, 0.5)))
    draw_key_icon(cv, kx, ky, 1.0, turn)
    # hand/finger glow on the key
    cv.drawCircle(kx, ky, 70, paint(YEL, a=0.18 * win(t, 0.1, 0.8, 0.1, 0.3), blur=20))
    cv.restore()


# ================================================================== problem: feedback loop
def draw_loop(cv, t):
    k = win(t, T_CANT - 0.2, T_PARTS + 0.1, 0.3, 0.3)
    if k <= 0:
        return
    items = [("TURNING", eout(lin(t, T_TURNING - 0.6, T_TURNING - 0.3))),
             ("AIR + FUEL IN", eout(lin(t, T_POWER - 0.4, T_POWER - 0.1))),
             ("POWER", eout(lin(t, T_POWER - 0.1, T_POWER + 0.2)))]
    brand.chips(cv, k, 1250, items, center=True)
    # loop-back arrow under the chips: power keeps it turning
    ka = k * eout(lin(t, T_TURNING - 0.1, T_TURNING + 0.4))
    if ka > 0:
        p = skia.Path()
        p.moveTo(760, 1285); p.cubicTo(760, 1350, 320, 1350, 320, 1290)
        cv.drawPath(p, paint(GREEN, a=ka, stroke=4))
        cv.drawPath(poly_path(np.array([[320, 1278], [308, 1300], [332, 1300]])), paint(GREEN, a=ka))
    # first turn missing: the loop needs a push
    kq = k * eout(lin(t, T_SPIN0 - 0.2, T_SPIN0 + 0.2))
    if kq > 0:
        draw_text(cv, "WHO GIVES THE FIRST TURN?", 540, 1360, font("inter_xb", 26), YEL, a=kq, align="center",
                  tracking=2)


# ================================================================== spin: speed trade panel
def draw_speed(cv, t):
    k = win(t, T_THOUS - 0.3, T_RE + 0.2, 0.3, 0.3)
    if k <= 0:
        return
    cv.saveLayerAlpha(None, int(255 * k))
    x0, y0, w, h = 110, 1205, 860, 190
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x0 - 20, y0 - 20, w, h), 22, 22)
    cv.drawRRect(rr, paint(hx("#0b111c"), a=0.9))
    cv.drawRRect(rr, paint(hx("#2a3446"), stroke=2))
    rows = [("MOTOR", "3,000–6,000 RPM", 0.92, CYAN, T_THOUS), ("ENGINE", "≈ 100 RPM", 0.06, AMBER, T_ENGW)]
    for i, (name, val, frac, c, t0) in enumerate(rows):
        y = y0 + 40 + 80 * i
        kk = eout(lin(t, t0 - 0.1, t0 + 0.5))
        draw_text(cv, name, x0, y + 10, font("inter_xb", 26), MUTED, tracking=2)
        bx0, bx1 = x0 + 140, x0 + 520
        cv.drawLine(bx0, y, bx1, y, paint(hx("#263043"), stroke=16, cap=skia.Paint.kRound_Cap))
        cv.drawLine(bx0, y, bx0 + max(4, (bx1 - bx0) * frac * kk), y, paint(c, stroke=16, cap=skia.Paint.kRound_Cap))
        draw_text(cv, val, x0 + 540, y + 12, font("inter_blk", 32), INK, a=kk)
    cv.restore()


# ================================================================== key: roller one-way clutch
CL_C = np.array([540.0, 880.0])
CL_RI, CL_RO = 92.0, 240.0
CL_RNARROW, CL_RWIDE = 134.0, 162.0
CL_ROLLER = 21.0
CL_N = 5
CL_SPAN = math.radians(56)


def clutch_state(t):
    """(outer angle, inner angle, roller u 0 = wedged .. 1 = wide end, mode)"""
    t_lock, t_free = T_PUSH - 0.1, T_CANTK
    w_in_lock, w_out_free, w_in_free = 1.3, 5.0, 0.9
    # integrate piecewise (closed form)
    tt = max(0.0, t - t_lock)
    tf = max(0.0, t - t_free)
    th_in = w_in_lock * tt - (w_in_lock - w_in_free) * tf
    th_out = w_in_lock * tt + (w_out_free - w_in_lock) * (tf - (1 - math.exp(-tf / 0.4)) * 0.4)
    u = 0.55 * ease(lin(t, t_free, t_free + 0.5))
    mode = "free" if t >= t_free else "lock"
    return th_out, th_in, u, mode


def floor_r(phi):
    """Outer race inner surface radius at local pocket angle phi (0..span), narrow end at phi = span."""
    if phi < 0 or phi > CL_SPAN:
        return CL_RI + 2 * CL_ROLLER + 26
    return CL_RWIDE - (CL_RWIDE - CL_RNARROW) * (phi / CL_SPAN)


def draw_clutch(cv, t, a):
    if a <= 0:
        return
    th_out, th_in, u, mode = clutch_state(t)
    cx, cy = CL_C
    cv.saveLayerAlpha(None, int(255 * clamp(a)))
    s = 0.85 + 0.15 * eout(clamp(a))
    cv.save()
    cv.translate(cx, cy)
    cv.scale(s, s)
    cv.translate(-cx, -cy)
    cv.drawCircle(cx, cy, CL_RO + 40, paint(hx("#0b111c"), a=0.92))
    cv.drawCircle(cx, cy, CL_RO + 40, paint(hx("#2a3446"), stroke=2))
    # outer race (pinion side) with pockets
    hot = 1.0 if mode == "free" else 0.0
    outer = skia.Path()
    outer.addCircle(cx, cy, CL_RO)
    pocket = []
    pitch = 2 * math.pi / CL_N
    for k in range(CL_N):
        a0 = th_out + k * pitch
        for j in range(16):
            phi = -0.08 + (CL_SPAN + 0.16) * j / 15
            r = floor_r(min(max(phi, 0), CL_SPAN)) if 0 <= phi <= CL_SPAN else CL_RI + 3
            pocket.append((cx + r * math.cos(a0 + phi), cy + r * math.sin(a0 + phi)))
        for j in range(6):
            phi = CL_SPAN + 0.08 + (pitch - CL_SPAN - 0.16) * j / 5
            pocket.append((cx + (CL_RI + 3) * math.cos(a0 + phi), cy + (CL_RI + 3) * math.sin(a0 + phi)))
    op = skia.Paint(AntiAlias=True)
    op.setShader(lin_grad((cx - CL_RO, cy - CL_RO), (cx + CL_RO, cy + CL_RO), [hx("#c3cdda"), hx("#6b778c")]))
    cv.drawPath(outer, op)
    cv.drawPath(poly_path(np.array(pocket)), paint(hx("#0a0f18")))
    cv.drawCircle(cx, cy, CL_RO, paint(mix(hx("#e0e6ef"), RED, 0.0), stroke=3))
    # pinion teeth around the outer race (it IS the pinion's side)
    for k in range(20):
        ang = th_out + k * 2 * math.pi / 20
        p0 = (cx + CL_RO * math.cos(ang), cy + CL_RO * math.sin(ang))
        p1 = (cx + (CL_RO + 22) * math.cos(ang), cy + (CL_RO + 22) * math.sin(ang))
        cv.drawLine(p0[0], p0[1], p1[0], p1[1], paint(hx("#aab6c6"), stroke=16))
    # inner hub (motor shaft side)
    ip = skia.Paint(AntiAlias=True)
    ip.setShader(lin_grad((cx - CL_RI, cy - CL_RI), (cx + CL_RI, cy + CL_RI), [hx("#7fd9ff"), hx("#1d6c8a")]))
    cv.drawCircle(cx, cy, CL_RI, ip)
    cv.drawCircle(cx, cy, CL_RI, paint(CYAN, stroke=3))
    for k in range(6):
        ang = th_in + k * math.pi / 3
        cv.drawLine(cx + 26 * math.cos(ang), cy + 26 * math.sin(ang), cx + 74 * math.cos(ang),
                    cy + 74 * math.sin(ang), paint(hx("#0b3a4d"), stroke=10, cap=skia.Paint.kRound_Cap))
    cv.drawCircle(cx, cy, 22, paint(hx("#0b111c")))
    # rollers + springs
    lock = 1.0 - u / 0.55 if mode == "free" else 1.0
    for k in range(CL_N):
        a0 = th_out + k * pitch
        phi = CL_SPAN - 0.13 - u * (CL_SPAN - 0.35)
        rr = CL_RI + CL_ROLLER
        rx, ry = cx + rr * math.cos(a0 + phi), cy + rr * math.sin(a0 + phi)
        # spring from the wide end wall to the roller
        sx, sy = cx + rr * math.cos(a0 + 0.04), cy + rr * math.sin(a0 + 0.04)
        n = 9
        pts = []
        for j in range(n + 1):
            f = j / n
            px, py = sx + (rx - sx) * f * 0.8, sy + (ry - sy) * f * 0.8
            nx, ny = -(ry - sy), (rx - sx)
            ln = math.hypot(nx, ny) + 1e-9
            o = (7 if j % 2 else -7) if 0 < j < n else 0
            pts.append((px + nx / ln * o, py + ny / ln * o))
        cv.drawPath(poly_path(np.array(pts), close=False), paint(hx("#9aa6b8"), stroke=2.5))
        c = mix(AMBER, GREEN, lock) if mode == "lock" else mix(YEL, CYAN, clamp(u / 0.55))
        if mode == "lock":
            c = GREEN
            cv.drawCircle(rx, ry, CL_ROLLER + 10, paint(GREEN, a=0.4, blur=8))
        cv.drawCircle(rx, ry, CL_ROLLER, paint(mix(hx("#d6dee9"), c, 0.35)))
        cv.drawCircle(rx, ry, CL_ROLLER, paint(c, stroke=3))
        spin = (th_out - th_in) * (rr / CL_ROLLER) * 0.5
        cv.drawLine(rx, ry, rx + 15 * math.cos(spin), ry + 15 * math.sin(spin), paint(hx("#3a4456"), stroke=3))
    cv.restore()
    # direction arrows + text
    f = font("inter_xb", 24)
    draw_text(cv, "MOTOR SIDE", cx, cy + 6, font("inter_xb", 17), INK, align="center", tracking=1)
    cv.restore()


def draw_clutch_labels(cv, t, a):
    if a <= 0:
        return
    th_out, th_in, u, mode = clutch_state(t)
    brand.label(cv, t, "PINION SIDE", (CL_C[0] + 175, CL_C[1] - 165), (870, 560), RED, T_PUSH - 0.1, T_FREE + 0.3,
                align="right")
    brand.label(cv, t, "ROLLER", (CL_C[0] - 110, CL_C[1] + 60), (90, 1170), YEL, T_PUSH + 0.3, T_BIKE)
    if mode == "lock":
        txt, c = "LOCKED · MOTOR DRIVES", GREEN
    else:
        txt, c = "FREEWHEELING", CYAN
    pill(cv, 540, 1200, txt, font("inter_xb", 30), INK, border=c, a=a, align="center", tracking=2, dot=c)


# ================================================================== labels / HUD
def mech_window():
    return T_TINY, T_OUTRO + 0.2


def draw_labels(cv, t):
    pc = P3(PX, 0, pin_z(t) + 13)
    brand.label(cv, t, "PINION", tuple(pc + np.array([10, -40])), (900, 1000), YEL, T_SHOOT - 0.05, T_BITES + 0.6,
                align="right")
    brand.label(cv, t, "STARTER MOTOR", tuple(P3(PX, -60, 300)), (900, 470), CYAN, T_STARTER - 0.05, T_RING - 0.2,
                align="right")
    brand.label(cv, t, "BOLTED TO THE ENGINE", tuple(P3(PX, 60, MOTOR_Z[0] - 10)), (900, 1110), CYAN,
                T_BOLTED - 0.05, T_PINION - 0.3, align="right")
    brand.label(cv, t, "PINION", tuple(pc + np.array([20, 30])), (900, 1110), YEL, T_PINION - 0.1, T_HOW - 0.1,
                align="right")
    brand.label(cv, t, "RING GEAR", tuple(P3(-170, -170, 0)), (90, 560), YEL, T_RING - 0.05, T_HOW - 0.1)
    brand.label(cv, t, "FLYWHEEL", tuple(P3(-60, 80, 0)), (90, 1130), CYAN, T_FLY - 0.05, T_HOW - 0.1)
    brand.label(cv, t, "SOLENOID", tuple(P3(PX, SOL_Y - 40, 250)), (600, 450), AMBER, T_SOL - 0.05, T_CLOSES + 0.8,
                align="right")
    brand.label(cv, t, "HEAVY CONTACTS", tuple(STUD_B), (660, 470), YEL, T_CLOSES - 0.05, T_MOTORW + 0.3,
                align="right")
    brand.label(cv, t, "ENGINE", tuple(RING_C + np.array([0, 0])), (90, 560), AMBER, T_PROB + 0.1, T_PARTS - 0.1)
    brand.label(cv, t, "ONE-WAY CLUTCH", tuple(P3(PX, -46, pin_z(t) + 40)), (90, 520), YEL, T_ONEWAY - 0.1,
                T_PUSH + 0.1)


def draw_hud(cv, t):
    k_how = win(t, T_KEYW - 0.2, T_SPIN, 0.25, 0.3)
    if k_how > 0:
        en = energised(t)
        txt, c = ("KEY: START", AMBER) if t < T_CLOSES else ("CRANKING", CYAN)
        brand.status_pill(cv, k_how, txt, c)
    k_prob = win(t, T_PROB + 0.1, T_PARTS, 0.25, 0.3)
    if k_prob > 0:
        brand.status_pill(cv, k_prob, "ENGINE STOPPED", RED)
        brand.readout(cv, k_prob, "0", "ENGINE RPM")
    k_amp = win(t, T_HUNDREDS - 0.1, T_SPIN, 0.25, 0.3)
    if k_amp > 0:
        brand.readout(cv, k_amp, "100s", "AMPS INTO THE MOTOR", frac=contacts(t) * 0.85, bar_color=AMBER)
    k_re = win(t, T_FIRES - 0.1, T_KEY + 0.3, 0.2, 0.3)
    if k_re > 0:
        brand.status_pill(cv, k_re, "ENGINE RUNNING", GREEN)
        ks = eout(lin(t, T_TRYING - 0.1, T_TRYING + 0.4))
        brand.readout(cv, k_re, "TOO FAST" if ks > 0.5 else "RACING", "PINION SPEED", frac=0.4 + 0.6 * ks,
                      bar_color=RED)
    k_res = win(t, T_RES - 0.1, T_END, 0.25, 0.3)
    if k_res > 0:
        brand.status_pill(cv, k_res, "KEY RELEASED", MUTED if t < T_YANK else GREEN)
        brand.readout(cv, k_res, "IDLE", "ENGINE RUNS ON ITS OWN")
    k_note = win(t, T_WHAT, T_KEY, 0.3, 0.3) + win(t, T_RES, T_END, 0.3, 0.3)
    if k_note > 0:
        brand.note(cv, "SLOWED · TEETH SIMPLIFIED", clamp(k_note) * 0.9, dy=(30 if (k_amp > 0 or k_re > 0) else 0))


def draw_jobs(cv, t):
    k = win(t, T_TWO - 0.2, T_SPIN, 0.25, 0.3)
    if k <= 0:
        return
    items = [("1 · PUSH THE PINION IN", eout(lin(t, T_SHOVES, T_SHOVES + 0.4))),
             ("2 · CLOSE THE CONTACTS", eout(lin(t, T_CLOSES, T_CLOSES + 0.3)))]
    f = font("inter_xb", 26)
    for i, (name, ok) in enumerate(items):
        y = 1225 + 66 * i
        w = text_w(name, f, 1.5) + 76
        x = 540 - w / 2
        kk = k * eout(lin(t, T_TWO - 0.1 + 0.25 * i, T_TWO + 0.25 + 0.25 * i))
        rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y - 26, w, 52), 26, 26)
        cv.drawRRect(rr, paint(hx("#0b111c"), a=0.92 * kk))
        cv.drawRRect(rr, paint(mix(hx("#3a4252"), GREEN, ok), a=kk, stroke=2.4))
        draw_text(cv, name, x + 20, y + 10, f, mix(MUTED, INK, max(ok, 0.6)), a=kk, tracking=1.5)
        if ok > 0:
            check_icon(cv, x + w - 30, y, 24, GREEN, a=kk * ok)


# ================================================================== compose
def draw_mech(cv, t, a):
    if a <= 0:
        return
    # how much of the starter is shown: full in the hook, dimmed while the problem is the engine alone
    k_st = 1.0 - 0.85 * win(t, T_WHAT + 0.6, T_STARTER + 0.2, 0.4, 0.4)
    k_wire = win(t, T_KEYW - 0.4, T_KEY + 0.2, 0.4, 0.4) + win(t, T_RES - 0.2, T_END, 0.3, 0.3)
    hl_ring = win(t, T_RING - 0.05, T_HOW - 0.2, 0.2, 0.3) + win(t, T_GIANT - 0.1, T_GIANT + 0.9, 0.15, 0.3)
    hl_pin = win(t, T_PINION - 0.1, T_HOW - 0.2, 0.2, 0.3) + win(t, T_SPIN - 0.05, T_SPIN + 0.8, 0.15, 0.3) \
        + win(t, T_SHOOT - 0.1, T_BITES + 0.3, 0.1, 0.3)
    hl_motor = win(t, T_STARTER - 0.05, T_PINION - 0.2, 0.2, 0.3) + win(t, T_THOUS - 0.1, T_ENGW, 0.2, 0.3)
    hl_clutch = win(t, T_ONEWAY - 0.1, T_PUSH + 0.3, 0.2, 0.3)
    hl_sol = win(t, T_SOL - 0.1, T_TWO + 0.4, 0.2, 0.3)
    fire = math.exp(-max(0.0, t - T_FIRESH) / 0.25) * (t >= T_FIRESH - 0.02) * (t < T_WHAT) \
        + math.exp(-max(0.0, t - T_FIRES) / 0.3) * (t >= T_FIRES - 0.02)
    pin_hot = win(t, T_FIRESH + 0.2, T_WHAT - 0.1, 0.2, 0.2) + win(t, T_TRYING - 0.1, T_ONEWAY, 0.2, 0.3)
    cv.saveLayerAlpha(None, int(255 * clamp(a)))
    draw_ring(cv, t, hl=clamp(hl_ring), fire=clamp(fire))
    draw_wiring(cv, t, clamp(k_wire) * k_st)
    draw_starter(cv, t, a=k_st, hl_motor=clamp(hl_motor), hl_pin=clamp(hl_pin), hl_clutch=clamp(hl_clutch),
                 hl_sol=clamp(hl_sol), pin_hot=clamp(pin_hot))
    cv.restore()


def draw_hook_extras(cv, t):
    # VROOM flash text when the engine catches in the hook and rehook
    for tf in (T_FIRESH, T_FIRES):
        k = eback(lin(t, tf - 0.03, tf + 0.15))
        o = lin(t, tf + 0.5, tf + 0.8)
        if k > 0 and o < 1:
            draw_text(cv, "VROOM", 300, 640 if tf == T_FIRESH else 610, font("pop_b", 84), YEL,
                      a=clamp(k) * (1 - clamp(o)), align="center", glow=10, glow_c=AMBER)
    brand.stamp(cv, t, "SO WHY NO DAMAGE?", T_FIRESH + 0.3, dur=T_WHAT - T_FIRESH - 0.2, center=(540, 1265),
                color=YEL, bg=hx("#2a2405"))


def draw(cv, t):
    kE = 1 - current.ending_k(t)
    cv.saveLayerAlpha(None, int(255 * clamp(kE)))
    # hook: the driver's view, pushing in toward the engine bay
    if t < T_TINY + 0.6:
        z = 1 + 1.6 * ease(lin(t, T_TINY - 0.35, T_TINY + 0.4))
        cv.save()
        cv.translate(540, 1000)
        cv.scale(z, z)
        cv.translate(-540, -1000)
        draw_dash(cv, t, 1 - ease(lin(t, T_TINY - 0.15, T_TINY + 0.35)))
        cv.restore()
    t0, t1 = mech_window()
    k_clutch = win(t, T_PUSH - 0.35, T_RES - 0.05, 0.4, 0.4)
    k_mech = win(t, t0 - 0.2, t1, 0.4, 0.4) * (1 - 0.88 * k_clutch)
    # flash + quick re-frame when the story rewinds to "what really happens"
    flash = math.exp(-max(0.0, t - T_WHAT) / 0.15) * (t >= T_WHAT)
    zi = 0.82 + 0.18 * ease(lin(t, T_TINY - 0.2, T_TINY + 0.5))
    cv.save()
    cv.translate(540, 900)
    cv.scale(zi, zi)
    cv.translate(-540, -900)
    draw_mech(cv, t, k_mech)
    cv.restore()
    if k_mech > 0.05:
        draw_labels(cv, t)
    draw_clutch(cv, t, k_clutch)
    draw_clutch_labels(cv, t, k_clutch)
    draw_hud(cv, t)
    draw_loop(cv, t)
    draw_jobs(cv, t)
    draw_speed(cv, t)
    draw_hook_extras(cv, t)
    if flash > 0.01:
        cv.drawRect(skia.Rect.MakeWH(W, H), paint(hx("#dfe8ff"), a=0.5 * flash))
    brand.stamp(cv, t, "SLOWED WAY DOWN", T_REALLY - 0.05, dur=T_PROB - T_REALLY + 0.1, center=(540, 1265), color=CYAN,
                bg=hx("#06202a"))
    brand.stamp(cv, t, "CAN'T START ITSELF", T_CANT - 0.1, dur=T_POWER - T_CANT - 0.05, center=(540, 1265))
    brand.stamp(cv, t, "SPIN IT FIRST", F("problem", "first.") - 0.05, dur=T_PARTS - F("problem", "first.") + 0.4,
                center=(540, 1265), color=YEL, bg=hx("#2a2405"))
    brand.stamp(cv, t, "BITE", T_SHOVES + 0.3, dur=0.9, center=(540, 1080), color=GREEN, bg=hx("#07261a"))
    brand.stamp(cv, t, "SPEED → MUSCLE", T_MUSCLE - 0.4, dur=T_RE - T_MUSCLE + 0.5, center=(540, 1080), color=YEL,
                bg=hx("#2a2405"))
    brand.stamp(cv, t, "OVERSPEED!", T_TRYING, dur=T_KEY - T_TRYING + 0.1, center=(540, 1265))
    brand.stamp(cv, t, "LIKE A BIKE COASTING", T_BIKE - 0.05, dur=T_RES - T_BIKE, center=(540, 1300), color=YEL,
                bg=hx("#2a2405"))
    brand.stamp(cv, t, "SPRING PULLS IT OUT", T_YANK - 0.05, dur=T_OUTRO - T_YANK + 0.2, center=(540, 1265),
                color=GREEN, bg=hx("#07261a"))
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


def _crank(dur):
    """Starter cranking: motor whine + gear mesh buzz, loaded down on every compression stroke (rr-rr-rr)."""
    from scipy import signal
    rng = np.random.default_rng(3)
    N = int(dur * SR)
    tt = np.arange(N) / SR
    comp = 4.2                                         # compression pulses per second
    load = 0.5 + 0.5 * np.cos(2 * np.pi * comp * tt) ** 2
    f = 150 + 40 * load
    ph = 2 * np.pi * np.cumsum(f) / SR
    whine = np.sin(ph) + 0.6 * np.sin(2 * ph) + 0.35 * np.sin(3 * ph)
    mesh = np.sign(np.sin(ph * 2.5)) * 0.25
    b, a = signal.butter(2, [300 / (SR / 2), 3000 / (SR / 2)], "band")
    nz = signal.lfilter(b, a, rng.standard_normal(N)) * 0.6
    env = np.clip(tt / 0.05, 0, 1) * np.clip((dur - tt) / 0.08, 0, 1)
    return _norm((whine + mesh + nz) * (0.6 + 0.4 * load) * env, 0.8)


def _catch(dur=2.6):
    """Engine catching: a few firing thumps, then a revving idle that settles."""
    from scipy import signal
    rng = np.random.default_rng(7)
    N = int(dur * SR)
    tt = np.arange(N) / SR
    rpm = 900 + 1500 * np.exp(-tt / 0.5) * np.clip(tt / 0.15, 0, 1)
    ff = rpm / 60 * 2                                   # four-cylinder firing frequency
    ph = 2 * np.pi * np.cumsum(ff) / SR
    pulses = np.maximum(0, np.sin(ph)) ** 6
    b, a = signal.butter(2, 900 / (SR / 2), "low")
    body = signal.lfilter(b, a, pulses * (1 + 0.4 * rng.standard_normal(N)))
    hum = 0.4 * np.sin(ph) + 0.2 * np.sin(2 * ph)
    env = np.clip(tt / 0.02, 0, 1) * np.clip((dur - tt) / 0.6, 0, 1)
    return _norm((body * 2.5 + hum) * env, 0.85)


def _make_sfx():
    import soundfile as sf
    os.makedirs(SFX_DIR, exist_ok=True)
    clips = {"crank_hook": _crank(max(0.3, T_FIRESH - T_BITES)), "crank_how": _crank(max(0.3, T_FIRES - T_HUNDREDS)),
             "crank_dash": _crank(max(0.3, T_TINY - 0.55)), "catch": _catch()}
    for name, x in clips.items():
        sf.write(os.path.join(SFX_DIR, f"{name}.wav"), x, SR)


BEAT_ANCHOR = T_FIRES
MUSIC_START = T_WHAT


def sound():
    _make_sfx()
    sfx = [(0.12, "clunk", 0.35), (0.55, "crank_dash", 0.5), (T_SHOOT, "clunk", 0.55), (T_BITES, "crank_hook", 0.55),
           (T_FIRESH, "catch", 0.6), (T_WHAT, "whoosh_big", 0.4), (T_CANT, "impact", 0.3), (T_SPIN0, "whoosh_up", 0.3),
           (T_STARTER, "tick", 0.3), (T_PINION, "tick", 0.3), (T_RING, "tick", 0.3), (T_KEYW, "clunk", 0.3),
           (T_SOL, "tick", 0.3), (T_SHOVES, "clunk", 0.55), (T_CLOSES + 0.1, "clunk", 0.4),
           (T_HUNDREDS, "crank_how", 0.5), (T_MUSCLE - 0.3, "impact", 0.3), (T_FIRES, "catch", 0.6),
           (T_TRYING, "whoosh_up", 0.3), (T_PUSH, "clunk", 0.35), (T_CANTK, "tick", 0.4), (T_BIKE, "whoosh_down", 0.25),
           (T_LET + 0.05, "tick", 0.35), (T_YANK, "clunk", 0.5)]
    return {"build": (T_RE, T_KEY), "drop": (T_FREE, T_OUTRO - 0.05), "sfx": sfx, "music_gain": 0.75}
