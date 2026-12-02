"""Grade model for Set 04 (same anchors as Set 03; depth is now the EFFECTIVE depth, from the lip tangent): V-grade at 0 deg (good feet) from the measured grip, and the slope with board angle.

Anchors (Set 03 research report, section 5; to be calibrated with logged ascents in the app):
  edges with 5-10 deg incut: >= 35 mm ~ V0, 20-25 ~ V1-2, 15-18 ~ V2-3, 10-12 ~ V3-4, 8-10 ~ V4-5;
  log-linear in depth below 15 mm (finger force rises steeply from 5 to 15 mm, Amca et al. 2012);
  each +5 deg of incut ~ -1/2 grade, each -5 deg (sloping) ~ +3/4 grade;
  slopers 15-25 deg ~ V1-2, 30-40 deg ~ V3-4; pinches get harder with width and without a thumb catch.
"""
import math
import numpy as np

ANGLES = (0, 10, 20, 30, 40)


def edge_g0(d, a, w, typ, fingers=0, lip_a=2.5):
    if d >= 15:
        base = float(np.interp(d, [15, 17, 20, 25, 30, 35], [3.0, 2.6, 2.0, 1.1, 0.5, 0.0]))
    else:
        base = 3.0 + 3.18 * math.log(15.0 / max(d, 4.0))
    inc = -0.1 * (a - 7.5) if a >= 0 else 0.75 + 0.15 * (-a)
    g = base + inc          # effective depth already allows for the lip round (report 3.4)
    if typ == 'fingeredge':
        g += {2: 0.9, 3: 0.4}[int(fingers)]
    else:
        g += 0.4 * max(0.0, (60.0 - w) / 20.0)
    return max(0.0, g)


def edge_slope(d, a):
    return 0.08 + 0.03 * float(np.clip((25 - a) / 25, 0, 1)) + 0.02 * float(np.clip((25 - d) / 15, 0, 1))


def sloper_g0(b, w):
    return float(np.interp(b, [10, 15, 20, 25, 30, 35, 40], [0.6, 1.0, 1.5, 2.0, 2.8, 3.5, 4.2])) + 0.3 * max(0.0, (100 - w) / 30)


def pinch_g0(w, inc_faces, cap, taper=0.0):
    """w: blade width at the top (thumb to fingers); taper: degrees the faces lean in towards the top (a sloping
    pinch, harder; report 3.3 taper 5-15 deg)"""
    g = float(np.interp(w, [36, 45, 55, 65, 75, 80], [2.2, 1.6, 2.0, 2.8, 3.8, 4.4]))
    g += -0.5 * inc_faces - 0.4 * (cap >= 12) + 0.3 * (cap == 0) + 0.08 * max(0.0, taper)
    return max(0.5, g)


def solve(fun, lo, hi, target, n=40):
    """x in [lo, hi] with fun(x) ~ target, fun monotone either way; clipped to the range"""
    flo, fhi = fun(lo), fun(hi)
    if (target - flo) * (target - fhi) > 0:
        return lo if abs(target - flo) < abs(target - fhi) else hi
    a, b = lo, hi
    for _ in range(n):
        m = 0.5 * (a + b)
        if (fun(m) - target) * (flo - target) > 0:
            a, flo = m, fun(m)
        else:
            b = m
    return 0.5 * (a + b)


def tier(g0):
    if g0 is None:
        return None
    if g0 < 2.0:
        return 'easy'
    if g0 < 3.0:
        return 'int'
    if g0 < 4.0:
        return 'adv'
    return 'hard'
