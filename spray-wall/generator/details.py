"""Large-scale section details (paper mm)."""
import math
import design as D
from svgkit import *
from d2 import View

def frame(w, h): return Svg(w, h, autofit=True)

def ply_section(v, x0, x1, y0=0, t=18, fill=PLY):
    v.rect(x0, y0, x1, y0 + t, fill=fill, c=PLY_EDGE, sw=0.3)
    # veneer lines
    for i in range(1, 6):
        yy = y0 + t * i / 6
        v.line((x0, yy), (x1, yy), c=PLY_EDGE, w=0.12, op=0.7)

def tnut_detail():
    """section through a T-nut position (scale 2:1): face at the top, back below."""
    k = 1.8; s = frame(78, 70); v = View(s, k, 39, 22, flip=False)   # y downward = into the wall
    ply_section(v, -18, 18, 0)
    v.rect(-6.5, 0, 6.5, 18, fill='#fff', c='none')                  # 13 mm hole
    # T-nut: flange on the back face, barrel up into the hole
    v.rect(-12.5, 18, 12.5, 19.6, fill=TNUT, c=INK, sw=0.2)
    v.rect(-6.3, 6, 6.3, 18, fill='#7a7a7a', c=INK, sw=0.2)
    for xp in (-10, 10): v.poly([(xp - 1, 18), (xp + 1, 18), (xp, 13)], fill=TNUT, c=INK, sw=0.15)
    # hold + bolt
    v.rect(-16, -14, 16, 0, fill='#e9c46a', c=INK, sw=0.25)
    v.rect(-10, -14, 10, -9, fill='#fff', c=INK, sw=0.2)                 # counterbore
    v.rect(-8, -12.5, 8, -9, fill='#555', c=INK, sw=0.2)                 # bolt head
    v.rect(-10, -9, 10, -8, fill='#999', c=INK, sw=0.15)                 # washer
    v.rect(-5, -8, 5, 24, fill='#9a9a9a', c=INK, sw=0.2)                 # bolt shank
    s.leader(*v.p(0, -11), *v.p(24, -16), '1'); s.leader(*v.p(14, 3), *v.p(24, 3), '2')
    s.leader(*v.p(-5, 12), *v.p(-24, 12), '3'); s.leader(*v.p(10, 19), *v.p(24, 22), '4'); s.leader(*v.p(0, 23), *v.p(-14, 30), '5')
    v.dim((-18, 0), (-18, 18), '18', off=4, size=2.2)
    v.dim((-6.5, 18 + 9), (6.5, 18 + 9), 'Ø13', off=-2, size=2.2)
    return s

def led_detail():
    k = 1.8; s = frame(70, 70); v = View(s, k, 35, 22, flip=False)
    ply_section(v, -16, 16, 0)
    v.rect(-6.5, 0, 6.5, 18, fill='#fff', c='none')
    v.rect(-6, 0, 6, 26, fill='#e8f4f2', c=INK, sw=0.2)        # 12 mm pixel, lens flush with face
    v.rect(-6, -0.3, 6, 1.5, fill=LED, c='none')
    v.poly([(-6, 18), (-9, 22), (-6, 22)], fill='#cfd8d6', c='none'); v.poly([(6, 18), (9, 22), (6, 22)], fill='#cfd8d6', c='none')
    for xx in (-2.5, 0, 2.5): v.line((xx, 26), (xx + (xx * 1.5), 40), c=['#c0392b', '#2b2b2b', '#2980b9'][int((xx + 2.5) / 2.5)], w=0.6)
    s.leader(*v.p(0, 0.5), *v.p(20, -8), '1'); s.leader(*v.p(7.5, 20), *v.p(20, 22), '2'); s.leader(*v.p(1, 34), *v.p(-16, 36), '3')
    v.dim((-16, 0), (-16, 18), '18', off=4, size=2.2)
    v.dim((-6.5, -4), (6.5, -4), 'Ø13', off=2, size=2.2)
    return s

def seam_detail():
    """vertical section through the horizontal seam (Y = SEAM_Y), face on the left."""
    k = 1.25; s = frame(86, 92); v = View(s, k, 28, 6, flip=False)
    # x = depth behind the face (0..), y = distance down from 40 mm above the seam
    def Y(yy): return 40 - (yy)          # yy relative to the seam, up positive
    ply_section_v = lambda y0, y1: v.rect(0, Y(y1), 18, Y(y0), fill=PLY, c=PLY_EDGE, sw=0.3)
    ply_section_v(0, 40); ply_section_v(-30, 0)
    v.line((0, Y(0)), (18, Y(0)), c=INK, w=0.35)
    v.rect(18, Y(25), 36, Y(-25), fill='#c9a56a', c=TIMBER_DK, sw=0.3)
    # LED notch shown dashed (at the offset columns)
    v.rect(18, Y(-5), 36, Y(-25), fill='none', c=TIMBER_DK, sw=0.2, dash='0.8 0.6')
    # screws from the face
    for yy in (12, -12):
        v.poly([(0, Y(yy) - 2.2), (0, Y(yy) + 2.2), (3, Y(yy) + 1), (30, Y(yy) + 0.6), (30, Y(yy) - 0.6), (3, Y(yy) - 1)], fill='#7a7a7a', c=INK, sw=0.15)
    # glue lines
    v.line((18.4, Y(25)), (18.4, Y(-25)), c='#e0b100', w=0.5)
    s.leader(*v.p(9, Y(30)), *v.p(48, Y(36)), '1'); s.leader(*v.p(27, Y(15)), *v.p(48, Y(18)), '2'); s.leader(*v.p(20, Y(12)), *v.p(48, Y(2)), '3')
    s.leader(*v.p(27, Y(-18)), *v.p(48, Y(-16)), '4'); s.leader(*v.p(18.4, Y(-28)), *v.p(48, Y(-32)), '5')
    v.dim((36, Y(25)), (36, Y(-25)), '50', off=-4, size=2.2)
    v.dim((18, Y(-36)), (36, Y(-36)), '18', off=2.5, size=2.2)
    s.text(*v.p(-3, Y(0)), f'Y {D.SEAM_Y}', size=2.2, anchor='end', c=MAROON)
    return s

def hinge_detail():
    """section through a hinge at 0 deg (scale 1:4): hinge beam, barrel, leaf under the bottom plate."""
    k = 0.32; s = frame(96, 92); v = View(s, k, 70, 86)
    # world: u (right = forward), v up.  panel at 0 deg: face plane u=0, back to u=-163
    v.rect(-120, 195, -20, 295, fill=STEEL, c=STEEL_DK, sw=0.35)
    v.rect(-115, 200, -25, 290, fill='#fff', c='none')
    v.rect(-120, 0, -20, 195, fill='none', c=STEEL_DK, sw=0.25, dash='1 0.8')   # foot (at feet only)
    v.rect(-115, 295, -25, 310 - 8, fill=RUBBER, c='none')                         # rubber pad 7 mm
    v.circle(0, D.HP, 15, fill=STEEL_DK, c=INK, sw=0.3); v.circle(0, D.HP, 5, fill=STEEL, c=INK, sw=0.2)
    v.rect(-20, D.HP - 15, 0, D.HP - 7, fill=STEEL_DK, c=INK, sw=0.2)               # fixed leaf to beam
    v.rect(-150, D.HP + 0, 0, D.HP + 8, fill=STEEL_DK, c=INK, sw=0.2)               # moving leaf under plate
    v.rect(-163, D.HP + 8, -18, D.HP + 8 + 45, fill=TIMBER, c=TIMBER_DK, sw=0.3)    # bottom plate (45 thick)
    v.rect(-18, D.HP + 8, 0, D.HP + 260, fill=PLY, c=PLY_EDGE, sw=0.3)            # plywood
    v.rect(-163, D.HP + 53, -18, D.HP + 260, fill=TIMBER, c=TIMBER_DK, sw=0.3, op=0.55)   # joist (beyond)
    for uu in (-120, -60):
        v.rect(uu - 6, D.HP - 2, uu + 6, D.HP + 8 + 45 + 12, fill='#9a9a9a', c=INK, sw=0.2)
        v.rect(uu - 12, D.HP + 53, uu + 12, D.HP + 58, fill='#777', c=INK, sw=0.15)
    v.line((-280, 0), (110, 0), c=INK, w=0.4)
    s.leader(*v.p(-70, 245), *v.p(-260, 120), '1'); s.leader(*v.p(0, D.HP), *v.p(90, D.HP + 60), '2'); s.leader(*v.p(-140, D.HP + 4), *v.p(-260, D.HP + 40), '3')
    s.leader(*v.p(-60, D.HP + 120), *v.p(-260, D.HP + 200), '4'); s.leader(*v.p(-9, D.HP + 200), *v.p(90, D.HP + 230), '5'); s.leader(*v.p(-70, 298), *v.p(90, 230), '6')
    v.dim((60, 0), (60, D.HP), f'{D.HP}', off=-3, size=2.2)
    return s

def cleat_detail():
    """strongback on the back edge of a joist (section along X through one joist), scale 1:4."""
    k = 0.3; s = frame(80, 80); v = View(s, k, 40, 74)
    # vertical axis = depth behind the face (up = further back); horizontal = along the panel (s)
    v.rect(-80, 0, 80, 18, fill=PLY, c=PLY_EDGE, sw=0.3)
    v.rect(-80, 18, 80, 163, fill=TIMBER, c=TIMBER_DK, sw=0.3)
    v.rect(-30, 163, 30, 283, fill='#6f7b87', c=STEEL_DK, sw=0.35); v.rect(-26, 167, 26, 279, fill='#fff', c='none')
    v.rect(30, 113, 35, 168, fill=STEEL_DK, c=INK, sw=0.2); v.rect(30, 163, 80, 168, fill=STEEL_DK, c=INK, sw=0.2)
    for yy in (130, 150): v.rect(30, yy - 4, 85, yy + 4, fill='#9a9a9a', c=INK, sw=0.15)
    s.leader(*v.p(0, 230), *v.p(-70, 260), '1'); s.leader(*v.p(33, 140), *v.p(110, 200), '2'); s.leader(*v.p(70, 130), *v.p(110, 100), '3'); s.leader(*v.p(-40, 90), *v.p(-110, 120), '4')
    v.dim((-80, 0), (-80, 283), '283', off=4, size=2.2)
    return s

def lug_detail():
    """end of the strongback, plan seen from behind: lug + strut clevis + M16 pin (scale 1:4)."""
    k = 0.3; s = frame(90, 64); v = View(s, k, 70, 32, flip=False)
    v.rect(-200, -30, 40, 30, fill='#6f7b87', c=STEEL_DK, sw=0.35)       # strongback (X to the left = into the panel)
    v.rect(40, -55, 50, 55, fill=STEEL_DK, c=INK, sw=0.25)               # end plate
    v.rect(50, -10, 100, 10, fill=STEEL, c=INK, sw=0.25)                 # lug
    v.rect(70, -25, 140, -17, fill='#b23a2e', c=INK, sw=0.2); v.rect(70, 17, 140, 25, fill='#b23a2e', c=INK, sw=0.2)   # clevis plates
    v.rect(78, -32, 90, 32, fill='#9a9a9a', c=INK, sw=0.2)               # pin M16
    v.rect(0, -60, 2, 60, fill='none', c=TIMBER_DK, sw=0.25, dash='1 0.8')
    s.text(*v.p(-2, 58), 'X = 0', size=2.1, anchor='end', c=TIMBER_DK)
    s.leader(*v.p(-100, 0), *v.p(-140, -55), '1'); s.leader(*v.p(45, 50), *v.p(10, 80), '2'); s.leader(*v.p(60, 0), *v.p(60, -75), '3'); s.leader(*v.p(84, 30), *v.p(130, 70), '4'); s.leader(*v.p(120, -21), *v.p(165, -55), '5')
    v.dim((0, 40), (84, 40), '50', off=3, size=2.0)
    return s
