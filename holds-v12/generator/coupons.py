"""Pilot test coupons for Set 03 (report: physical validation plan, step 3).

Floor-ladder discs: the bolt seat of a hold, printed on its own at 8, 10, 12 and 15 mm of floor under the washer,
with the production settings (6 walls, 100 % infill, 0.20 mm layers, base down). Each disc has the 32 mm captive
washer pocket (pause at its top and drop a DIN 9021 washer in), the 20 mm head bore and the 11 mm bolt bore, plus
four 10 mm holes on a 72 mm circle to hang the pull strap. Bolt the disc to a T-nut in a test panel and pull it off
through the four holes until the floor punches through.

usage: python coupons.py <out_dir>   (writes <out>/pilot/coupon_floor##_pause##.#.stl)
"""
import sys, os
import manifold3d as m3
import rules as R
from mesher import write_stl


def disc(floor):
    zp = floor + R.POCKET_H
    top = zp + 6.0
    body = m3.Manifold.cylinder(top, 45.0, 45.0, 128)
    rb, rc, rh = R.BORE_R, R.CB_R, R.HB_R
    prof = [(0, -2), (rb + 2.6, -2), (rb + 0.6, 0), (rb, 0.6), (rb, floor), (rc - 0.6, floor), (rc, floor + 0.6), (rc, zp),
            (rh, zp), (rh, top + 2), (0, top + 2)]
    cut = m3.Manifold.revolve(m3.CrossSection([prof]), 96)
    body = body - cut
    for k in range(4):
        import math
        a = k * math.pi / 2 + math.pi / 4
        body = body - m3.Manifold.cylinder(top + 4, 5.0, 5.0, 48).translate((36 * math.cos(a), 36 * math.sin(a), -2))
    return body, zp


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '..'
    os.makedirs(f'{out}/pilot', exist_ok=True)
    for fl in (8.0, 10.0, 12.0, 15.0):
        M, zp = disc(fl)
        p = f'{out}/pilot/coupon_floor{int(fl):02d}_pause{zp:.1f}.stl'
        write_stl(M, p, name=f'Zekreet Board Set 03 floor-ladder coupon, floor {fl:.0f} mm')
        print(p, round(M.volume() / 1000, 1), 'cm3')
