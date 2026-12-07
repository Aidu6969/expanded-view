"""Twin-screw rotor geometry (Lysholm style, 3-lobe male / 5-lobe female, like the Hellcat's IHI unit).

Global frame (profile units): male centre at (0, 0), female centre at (A, 0).
The male turns at w, the female at -w * ZM / ZF (opposite direction, pitch circles roll without slip).
The male profile is defined directly; the female profile is GENERATED as the part of a disk that the male never
sweeps through (its conjugate envelope, with a running clearance), so the drawn pair can never overlap.
Profiles are illustrative (not IHI's real profile); the lobe counts and speed ratio are real.
"""
import math
import os

import numpy as np

ZM, ZF = 3, 5
RPM_, RPF = 60.0, 100.0          # pitch radii (ratio 3:5)
A = RPM_ + RPF                   # centre distance
M_ROOT, M_TIP = 47.0, 99.0       # male root / tip radius
F_OUT = A - M_ROOT - 2.0         # female outer radius
CLEAR = 2.2                      # running clearance (never touching)
RATIO = ZM / ZF                  # female speed / male speed
TAU = 2 * math.pi


def male_prof(th=0.0, n=240):
    """Male rotor outline rotated by th, in its own centre frame."""
    phi = np.linspace(0, TAU, n, endpoint=False)
    g = (0.5 + 0.5 * np.cos(ZM * phi)) ** 1.15
    r = M_ROOT + (M_TIP - M_ROOT) * g
    a = phi + th
    return np.stack([r * np.cos(a), r * np.sin(a)], 1)


def _gen_female():
    import skia
    from skimage import measure
    S = 2.0                       # px per unit
    N = int(2 * (F_OUT + 6) * S)
    c = N / 2
    surf = skia.Surface(N, N)
    cv = surf.getCanvas()
    cv.clear(skia.ColorBLACK)
    cv.drawCircle(c, c, F_OUT * S, skia.Paint(Color=skia.ColorWHITE, AntiAlias=True))
    cut = skia.Paint(Color=skia.ColorBLACK, AntiAlias=True)
    cut_s = skia.Paint(Color=skia.ColorBLACK, AntiAlias=True, Style=skia.Paint.kStroke_Style,
                       StrokeWidth=2 * CLEAR * S, StrokeJoin=skia.Paint.kRound_Join)
    base = male_prof(0.0, 360)
    steps = 1500
    for th_m in np.linspace(0, TAU / RATIO, steps, endpoint=False):
        th_f = -th_m * RATIO
        pm = base @ np.array([[math.cos(th_m), math.sin(th_m)], [-math.sin(th_m), math.cos(th_m)]])
        pg = pm - np.array([A, 0.0])
        cf, sf = math.cos(-th_f), math.sin(-th_f)
        pf = pg @ np.array([[cf, sf], [-sf, cf]])
        pth = skia.Path()
        pth.addPoly([skia.Point(c + x * S, c + y * S) for x, y in pf], True)
        cv.drawPath(pth, cut)
        cv.drawPath(pth, cut_s)
    img = surf.makeImageSnapshot().toarray()[:, :, 0].astype(float) / 255.0
    cs = measure.find_contours(img, 0.5)
    cmax = max(cs, key=len)
    pts = np.stack([(cmax[:, 1] - c) / S, (cmax[:, 0] - c) / S], 1)
    # resample evenly
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
    u = np.linspace(0, d[-1], 400, endpoint=False)
    return np.stack([np.interp(u, d, pts[:, 0]), np.interp(u, d, pts[:, 1])], 1)


_CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "female_prof.npy")
if os.path.exists(_CACHE):
    FEMALE0 = np.load(_CACHE)
else:
    FEMALE0 = _gen_female()
    np.save(_CACHE, FEMALE0)


def female_prof(th=0.0):
    c, s = math.cos(th), math.sin(th)
    return FEMALE0 @ np.array([[c, s], [-s, c]])


def female_angle(th_m):
    return -th_m * RATIO


def min_gap(th_m):
    """Smallest distance between the two rotor outlines at male angle th_m (check: always > 0)."""
    m = male_prof(th_m, 360)
    f = female_prof(female_angle(th_m)) + np.array([A, 0.0])
    d = np.linalg.norm(m[:, None, :] - f[None, :, :], axis=2)
    return float(d.min())


def check():
    gaps = [min_gap(t) for t in np.linspace(0, TAU, 60)]
    return min(gaps)


if __name__ == "__main__":
    print("female points", len(FEMALE0), "radius range", np.linalg.norm(FEMALE0, axis=1).min(),
          np.linalg.norm(FEMALE0, axis=1).max())
    print("min gap over a turn", check())
