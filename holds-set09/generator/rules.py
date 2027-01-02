"""Set 08 numerical assumptions for internal comparisons. No installation or torque specification.
All lengths are mm. Loads are N, stress and modulus are MPa, and density is g/cm³.
Bolt torque scenarios in N m serve only as inputs for the modelled preload.
All capacities require independent testing for the manufactured assembly.
"""
BORE_R = 5.5
CB_R = 15.5
WASHER_R = 15.0
FLOOR = {'XS': 10.0, 'S': 10.0, 'M': 12.0, 'L': 15.0}
TORQUE = {'XS': 8, 'S': 8, 'M': 10, 'L': 10}
BOLT_LENGTHS = [30, 35, 40]
K_NUT = 0.20
SCREW_R = 2.75
SCREW_HEAD_R = 5.0
SCREW_LENGTHS = [20, 25, 30, 35, 40]
PIN_LENGTHS = [30, 35, 40, 45, 50]
SCREW_T_MIN = 12.0
SCREW_BEARING = 15.0
SCREW_F_MAX = 2000.0
SCREWON_TYPES = ('micro', 'chip', 'smear')
SCREW_PULL_MAX = 1600.0
SCREW_PRELOAD = 800.0
F_EN = 2400.0
F_INSERT = 1500.0
INSERT_MAX = 5000.0
F_ROT = 1500.0
E_MOD = 2100.0
NU = 0.35
DENSITY = 1.07
ROT_FACTOR=1.35
