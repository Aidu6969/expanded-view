"""Wankel rotor geometry for the 787B episode (same kinematics as episodes/rotary-13b, plus PERIPHERAL ports).

Profile units, y down. Housing = epitrochoid x = e cos3a + R cos a, y = e sin3a + R sin a (R = 210, e = 30).
Shaft angle th; rotor centre e(cos th, sin th); rotor angle th/3. Apex k sits ON the housing at trochoid parameter
a_k = th/3 + 2 pi k/3, so chamber k (apex k -> apex k+1) covers the housing wall a in [a_k, a_k + 2pi/3).
A peripheral port at wall parameter a_p is therefore open to whichever chamber covers it; it changes chamber exactly
when an apex (with its seal) sweeps across it. Cycle phase psi_k = th - pi/2 + 2 pi k (mod 6 pi):
0 = bottom dead centre (start of intake), 3 pi = top dead centre (spark), 4.5 pi = start of exhaust stroke.
check() asserts: apexes on the housing, flanks clear the wall, the exhaust port only ever connects to a chamber that is
late in its power stroke (blowdown) or exhausting, the intake port only to a chamber that is intaking (or in the
short overlap around top-of-exhaust), and one power pulse per rotor per shaft turn.
"""
import math

import numpy as np
from matplotlib.path import Path as MPath

R_, E_ = 210.0, 30.0
SAG = 38.0
DEPTH = 80.0
TAU = 2 * math.pi
CYCLE = 6 * math.pi


def troch(a):
    a = np.asarray(a, float)
    return np.stack([E_ * np.cos(3 * a) + R_ * np.cos(a), E_ * np.sin(3 * a) + R_ * np.sin(a)], -1)


def troch_normal(a):
    d = np.array([-3 * E_ * math.sin(3 * a) - R_ * math.sin(a), 3 * E_ * math.cos(3 * a) + R_ * math.cos(a)])
    n = np.array([d[1], -d[0]])
    return n / np.linalg.norm(n)


def housing_prof(off=0.0, n=360):
    a = np.linspace(0, TAU, n, endpoint=False)
    p = troch(a)
    if off:
        d = np.stack([-3 * E_ * np.sin(3 * a) - R_ * np.sin(a), 3 * E_ * np.cos(3 * a) + R_ * np.cos(a)], -1)
        nrm = np.stack([d[:, 1], -d[:, 0]], -1)
        nrm /= np.linalg.norm(nrm, axis=1, keepdims=True)
        p = p + off * nrm
    return p


def rcenter(th):
    return np.array([E_ * math.cos(th), E_ * math.sin(th)])


def apexes(th):
    c, ph = rcenter(th), th / 3
    return [c + R_ * np.array([math.cos(ph + TAU * k / 3), math.sin(ph + TAU * k / 3)]) for k in range(3)]


def flank(th, k, n=24, sag=SAG, endpoint=False):
    ph = th / 3
    a0, a1 = ph + TAU * k / 3, ph + TAU * (k + 1) / 3
    c = rcenter(th)
    p0 = c + R_ * np.array([math.cos(a0), math.sin(a0)])
    p1 = c + R_ * np.array([math.cos(a1), math.sin(a1)])
    m = (a0 + a1) / 2
    out = np.array([math.cos(m), math.sin(m)])
    u = np.linspace(0, 1, n + 1 if endpoint else n, endpoint=endpoint)[:, None]
    return p0 + (p1 - p0) * u + out * sag * 4 * u * (1 - u)


def rotor_prof(th, n=24, sag=SAG):
    return np.vstack([flank(th, k, n, sag) for k in range(3)])


def chamber_prof(th, k, n=60):
    a0 = th / 3 + TAU * k / 3
    al = np.linspace(a0, a0 + TAU / 3, n)
    return np.vstack([troch(al), flank(th, k, 30, endpoint=True)[::-1]])


def _area(p):
    return 0.5 * abs(np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]))


_VG = np.linspace(0, CYCLE, 721)
_V0 = np.array([_area(chamber_prof(th, 0)) for th in _VG])
V_MIN, V_MAX = _V0.min(), _V0.max()


def vol(th, k):
    return float(np.interp((th + TAU * k) % CYCLE, _VG, _V0))


def psi(th, k):
    return (th - math.pi / 2 + TAU * k) % CYCLE


STAGE_NAMES = ["INTAKE", "COMPRESSION", "POWER", "EXHAUST"]


def stage(th, k):
    return int(psi(th, k) // (1.5 * math.pi)) % 4


# ---------------------------------------------------------------- peripheral ports
# The chamber over a wall point a_p starts covering it when its leading apex passes; that happens at
# psi = 3 a_p - 5 pi / 2 (mod 6 pi). Exhaust: open at psi = 4.1 pi (blowdown near the end of the power stroke),
# stays connected until psi = 6.1 pi (a short overlap). Intake: open at psi = 5.9 pi until psi = 1.9 pi.
A_EX = (4.1 * math.pi + 2.5 * math.pi) / 3 % TAU       # = 0.2 pi (36 deg): lower right
A_IN = (5.9 * math.pi + 2.5 * math.pi) / 3 % TAU       # = 0.8 pi (144 deg): lower left
PORT_HW = math.radians(7.0)                             # half-width of a port in wall parameter


def chamber_at(th, a):
    """Index of the chamber covering wall parameter a."""
    rel = (a - th / 3) % TAU
    return int(rel // (TAU / 3)) % 3


def port_open(th, a_p):
    """Open fraction of a peripheral port (0 while an apex seal is right over it) and the chamber behind it."""
    rel = (a_p - th / 3) % (TAU / 3)
    d = min(rel, TAU / 3 - rel)                 # wall-parameter distance from the nearest apex
    frac = float(np.clip((d - 0.012) / (PORT_HW * 0.9), 0, 1))
    return frac, chamber_at(th, a_p)


def ex_open_th(k, near):
    """Shaft angle closest to `near` at which chamber k's leading apex uncovers the exhaust port."""
    base = 3 * A_EX - TAU * (k + 1)
    n = round((near - base) / CYCLE)
    return base + n * CYCLE


def spark_k(th):
    best = 0.0
    for k in range(3):
        d = psi(th, k) - 3 * math.pi
        if -0.15 < d < 0.9:
            best = max(best, 1 - (d + 0.15) / 1.05)
    return best


def blast_k(th, k):
    """0..1 strength of the exhaust blast of chamber k just after its port opens (decays quickly)."""
    ps = psi(th, k)
    d = ps - 4.1 * math.pi
    if d < 0 or d > 1.6:
        return 0.0
    return math.exp(-d / 0.45)


def check():
    bad = []
    from scipy.spatial import cKDTree
    hp = housing_prof(0, 2000)
    tree, hpath = cKDTree(hp), MPath(hp)
    worst = 1e9
    for th in np.linspace(0, CYCLE, 240):
        r = rotor_prof(th, 20)
        msk = np.ones(len(r), bool)
        msk[::20] = False
        d, _ = tree.query(r[msk])
        d = np.where(hpath.contains_points(r[msk]), d, -d)
        worst = min(worst, d.min())
        for p in apexes(th):
            if tree.query(p)[0] > 2.0:
                bad.append(f"apex off housing at th={th:.2f}")
                break
    if worst <= 0.5:
        bad.append(f"rotor flank hits the housing ({worst:.2f})")
    for th in np.linspace(0, CYCLE, 1440):
        f, k = port_open(th, A_EX)
        ps = psi(th, k)
        if f > 0.2 and not (4.05 * math.pi <= ps or ps <= 0.15 * math.pi):
            bad.append(f"exhaust port open to chamber at psi={ps / math.pi:.2f} pi")
            break
        f, k = port_open(th, A_IN)
        ps = psi(th, k)
        if f > 0.2 and not (ps >= 5.85 * math.pi or ps <= 1.95 * math.pi):
            bad.append(f"intake port open to chamber at psi={ps / math.pi:.2f} pi")
            break
    # exhaust stroke really shrinks, intake really grows
    for k in range(3):
        th = math.pi / 2 - TAU * k + 0.75 * math.pi       # mid intake
        if vol(th + 0.01, k) <= vol(th - 0.01, k):
            bad.append("intake not expanding")
        th = math.pi / 2 - TAU * k + 5.25 * math.pi       # mid exhaust
        if vol(th + 0.01, k) >= vol(th - 0.01, k):
            bad.append("exhaust not shrinking")
    # one spark (TDC) per shaft turn per rotor
    n_tdc = sum(1 for th in np.linspace(0, CYCLE, 6000, endpoint=False) for k in range(3)
                if abs(psi(th, k) - 3 * math.pi) < CYCLE / 6000 / 2)
    if n_tdc != 3:
        bad.append(f"{n_tdc} TDC events per rotor turn (want 3 = one per shaft turn)")
    if bad:
        raise AssertionError("; ".join(sorted(set(bad))[:5]))


check()
