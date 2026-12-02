"""Pilot test coupons for Set 04 (report section 6).

1. Floor-ladder discs: the bolt seat of a Set 04 hold on its own, at 8, 10, 12 and 15 mm of floor under the washer,
   with the open 31 mm counterbore, the 30.3 mm washer seat and its three crush ribs (press a DIN 9021 washer in,
   no print pause), plus four 10 mm holes on a 72 mm circle to hang the pull strap. Bolt the disc to a T-nut in a test
   panel and pull it off through the four holes until the floor punches through. Print them twice: once solid, once
   with the light recipe (8 walls, 20 % gyroid, 100 % cylinder 40 mm round the bolt).
2. Material bars (report section 6, phase 0): 10 x 10 x 80 mm bars printed standing (layers across the bar, for the
   across-layer strength) and lying (layers along it), for a 3-point bend test at 23 and 65 deg C.

usage: python coupons.py <out_dir>   (writes <out>/pilot/coupon_*.stl)
"""
import sys, os, math
import manifold3d as m3
import rules as R
from mesher import write_stl


def disc(floor):
    top = floor + R.WASHER_T + R.HEAD_H + R.HEAD_RECESS + 2.0
    body = m3.Manifold.cylinder(top, 45.0, 45.0, 128)
    rb, rs, rc = R.BORE_R, R.SEAT_R, R.CB_R
    zr = floor + R.RIB_H + 0.5
    prof = [(0, -2), (rb + 2.6, -2), (rb + 0.6, 0), (rb, 0.6), (rb, floor), (rs - 0.5, floor), (rs, floor + 0.5), (rs, zr),
            (rc, zr + (rc - rs)), (rc, top + 2), (0, top + 2)]
    cut = m3.Manifold.revolve(m3.CrossSection([prof]), 120)
    for k in range(3):
        rib = m3.Manifold.cube((rs + 0.35 - R.RIB_R, 1.6, R.RIB_H + 0.1)).translate((R.RIB_R, -0.8, floor - 0.1))
        cut = cut - rib.rotate((0, 0, 90 + 120 * k))
    body = body - cut
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        body = body - m3.Manifold.cylinder(top + 4, 5.0, 5.0, 48).translate((36 * math.cos(a), 36 * math.sin(a), -2))
    return body


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '..'
    os.makedirs(f'{out}/pilot', exist_ok=True)
    for fl in (8.0, 10.0, 12.0, 15.0):
        M = disc(fl)
        p = f'{out}/pilot/coupon_floor{int(fl):02d}.stl'
        write_stl(M, p, name=f'Zekreet Board Set 04 floor-ladder coupon, floor {fl:.0f} mm')
        print(p, round(M.volume() / 1000, 1), 'cm3')
    bar_z = m3.Manifold.cube((10, 10, 80))
    bar_xy = m3.Manifold.cube((80, 10, 10))
    write_stl(bar_z, f'{out}/pilot/coupon_bar_standing_10x10x80.stl', name='Zekreet Set 04 bar, layers across')
    write_stl(bar_xy, f'{out}/pilot/coupon_bar_lying_80x10x10.stl', name='Zekreet Set 04 bar, layers along')
    print('bars written')
