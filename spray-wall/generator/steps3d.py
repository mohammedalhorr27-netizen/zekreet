"""Small 3-D scenes for the build steps."""
import math
import design as D, model3d as M
from scene3d import Scene, v_add, v_mul, v_sub
from svgkit import *

def trestles(sc, th=90, n=(600, 1700, 2800, 3700)):
    for u in n:
        for X in (300, D.W - 300):
            sc.box(M.W3(u + 60, 0, X - 60), (1, 0, 0), (0, 1, 0), (0, 0, 1), 120, 120, 300, '#9b7b52', tile=9999, layer=1)

def step(n, view='front', yaw=None, pitch=24):
    pp = {'ply', 'joists', 'plates', 'strongback'}
    if n == 1:   # steel base
        sc = M.build(0, parts=('base',), view=view, yaw=yaw, pitch=pitch)
    elif n == 2:  # frame hinged, lying flat at 90 on trestles
        sc = M.build(90, parts=('base', 'panel'), view='front', yaw=-40 if yaw is None else yaw, pitch=30, panel_parts={'joists', 'plates', 'strongback'})
        trestles(sc)
    elif n == 3:  # frame raised to 0, struts pinned
        sc = M.build(0, parts=('base', 'panel', 'struts'), view='front', yaw=-40, pitch=pitch, panel_parts={'joists', 'plates', 'strongback'})
    elif n == 4:  # sheets on, bottom row
        sc = M.build(0, parts=('base', 'panel', 'struts'), view='front', yaw=-40, pitch=pitch, panel_parts={'joists', 'plates', 'strongback', 'ply'})
    elif n == 5:  # service position: panel face down at 90
        sc = M.build(90, parts=('base', 'panel'), view='back', yaw=150, pitch=38, panel_parts={'ply', 'joists', 'plates', 'strongback', 'backers'})
        trestles(sc)
    elif n == 6:  # finished at 40 with mats and holds
        sc = M.build(40, parts=('base', 'panel', 'struts', 'holds', 'mats'), view='front', yaw=-40, pitch=pitch, mats_op=0.8)
    return sc
