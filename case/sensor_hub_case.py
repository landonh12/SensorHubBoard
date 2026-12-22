"""CAN Sensor Hub V0.2 sandwich case (CadQuery). Run: python3 sensor_hub_case.py
Units mm. Board coordinates: X right, Y down from the top-left board corner; Z = 0 at the board underside.
Two halves clamp the board; three #10 screws hold the halves together and to the robot.
"""
import os, cadquery as cq
# ---- board
BW, BH, BT = 44.5, 43.0, 1.6
PEGS = [(41.9, 2.6), (14.4, 40.4)]            # 2.7 mm locating holes
# ---- case parameters
WALL, FLOOR, TOP = 2.0, 1.8, 1.8
GAP = 0.3                                     # board edge to wall
UNDER = 3.0                                   # room under the board for through-hole tails
OVER = 9.0                                    # room over the board (UART header is 8.54 tall)
SPLIT = BT + 0.1                              # lid rim; the 0.1 closes when the screws are tightened
LEDGE = 1.0
PEG_D, SOCKET_D = 2.35, 2.9
SCREW_D, EAR_R = 5.4, 6.6                     # #10 clearance, room for a 1/2 in washer
EARS = [(51.6, 1.0), (51.6, 42.6), (-7.2, 22.0)]
ZB, ZT = -UNDER - FLOOR, BT + OVER + TOP
WAGO = (0.55, 16.05, 15.09)                   # lever-connector body: left, right, rear
WAGO_FIT = 0.3                                # clearance around the body
WAGO_LEVER = 2.0                              # extra room behind the levers near the top; 0 if they do not overhang
HOOD = 51.2                                   # DIO hood, just past the 50.0 mm pin tips

def box(x0, x1, y0, y1, z0, z1, r=0):
    b = cq.Workplane("XY").box(x1-x0, y1-y0, z1-z0, centered=False).translate((x0, -y1, z0))
    return b.edges("|Z").fillet(r) if r else b
def cyl(x, y, d, z0, z1): return cq.Workplane("XY").circle(d/2).extrude(z1-z0).translate((x, -y, z0))
def label(s, x, y, size, ang=0):
    return cq.Workplane("XY").text(s, size, 0.6, kind="bold", font="DejaVu Sans").rotate((0,0,0),(0,0,1),ang).translate((x, -y, ZT-0.6))

def outer(z0, z1):
    o = -GAP-WALL
    s = box(o, BW-o, o, BH-o, z0, z1, 2.5)
    s = s.union(box(BW-6, HOOD, 16.7, 36.0, z0, z1, 1.0))
    for x, y in EARS:                         # ear + web back to the body
        s = s.union(cyl(x, y, 2*EAR_R, z0, z1))
        web = box(BW-2, x, max(y-EAR_R, o), min(y+EAR_R, BH-o), z0, z1) if x > 0 else box(x, 0, y-EAR_R, y+EAR_R, z0, z1)
        s = s.union(web)
    return s
def screws(s):
    for x, y in EARS: s = s.cut(cyl(x, y, SCREW_D, ZB-1, ZT+1))
    return s

def base():
    s = outer(ZB, SPLIT-0.1)
    s = s.cut(box(-GAP, BW+GAP, -GAP, BH+GAP, 0, 9, 0.8))                       # board pocket
    s = s.cut(box(LEDGE, BW-LEDGE, LEDGE, BH-LEDGE, -UNDER, 9, 1.0))            # room for tails
    s = s.cut(box(34.6, 38.1, 40, BH-0.7, -UNDER, 9))                            # UART pin 3 sits near the edge
    for (x, y), b in zip(PEGS, ((39.4, BW-.5, .5, 5.0), (12.2, 16.6, 38.2, BH-.5))):
        s = s.union(box(*b, ZB+.5, 0)).union(cyl(x, y, PEG_D, -1, BT+2.0).faces(">Z").chamfer(0.4))
    s = s.cut(box(BW-0.4, HOOD+1, 17.5, 34.7, -0.55, 9))                          # DIO plugs
    s = s.cut(box(23.7, 36.7, -9, -0.2, -0.7, 9))                                 # USB-C plug overmold
    return screws(s)

def lid(text=True):
    s = outer(SPLIT, ZT)
    s = s.cut(box(-GAP, BW+GAP, -GAP, BH+GAP, 0, BT+OVER, 0.8))
    # clamp faces on the board: around both pegs, and a lip on the left edge
    for (x, y), b in zip(PEGS, ((39.75, BW+.5, -.5, 4.55), (12.4, 16.35, 38.25, BH+.5))):
        s = s.union(box(*b, BT, ZT-.5)).cut(cyl(x, y, SOCKET_D, 0, BT+2.6))
    s = s.union(box(-.5, 0.8, 30.8, 35.4, BT, ZT-.5))
    # connector openings, all open to the split line so nothing needs support
    # WAGO: close fit on both sides and the rear, open at the front for wires. The curtains stop above the low parts beside it.
    x0, x1, y1 = WAGO[0]-WAGO_FIT, WAGO[1]+WAGO_FIT, WAGO[2]+WAGO_FIT
    s = s.union(box(x1, x1+1.2, -.5, y1+1.2, BT+2.4, ZT-.5)).union(box(-.5, x1+1.2, y1, y1+1.2+WAGO_LEVER, BT+3.0, ZT-.5))
    s = s.cut(box(x0, x1, -9, y1, 0, ZT+1))
    if WAGO_LEVER:                            # 45 degree relief, so it prints without support
        zr = BT+8.8
        s = s.cut(cq.Workplane("YZ").polyline([(-y1+1, zr-WAGO_LEVER), (-y1, zr-WAGO_LEVER), (-y1-WAGO_LEVER, zr), (-y1-WAGO_LEVER, ZT+1), (-y1+1, ZT+1)]).close().extrude(x1-x0).translate((x0, 0, 0)))
    s = s.cut(box(23.7, 36.7, -9, 0.2, 0, 7.2))                                   # USB-C
    s = s.cut(box(16.6, 32.4, BH-.2, BH+9, 0, BT+4.6))                            # I2C1 + I2C2
    s = s.cut(box(BW-.2, BW+9, 9.0, 16.6, 0, BT+4.6))                             # I2C3
    s = s.cut(box(BW-.4, HOOD+1, 17.5, 34.7, 0, BT+3.4))                          # DIO plugs
    # LED light slots: separate channels, flared toward the outside
    tube = box(36.9, 43.8, 4.5, 9.3, BT+1.6, ZT-.5)
    s = s.union(tube)
    for x in (38.4, 40.45, 42.5):
        slot = (cq.Workplane("XY").workplane(offset=BT+1).center(x, -7.0).rect(1.2, 2.6)
                .workplane(offset=ZT-BT-1+.01).center(0, -0.3).rect(1.2, 5.2).loft())
        s = s.cut(slot)
    # RESET: wide slot for a pen tip. BOOT: small recessed pinhole.
    s = s.union(box(38.3, BW+.5, 32.7, BH+.5, BT+3.2, ZT-.5))
    s = s.cut(box(39.15, 43.35, 33.9, 39.1, 0, ZT+1, 1.5)).cut(cyl(41.25, 41.14, 2.0, 0, ZT+1))
    for t in () if not text else (
            ("CANL", 3.11, 21.8, 2.4, 90), ("CANH", 6.61, 21.8, 2.4, 90), ("GND", 10.11, 21.8, 2.4, 90), ("+12V", 13.61, 21.8, 2.4, 90),
            ("USB", 30.2, 1.6, 3.0, 0), ("I2C1", 20.44, 42.2, 2.5, 0), ("I2C2", 28.4, 42.2, 2.5, 0), ("I2C3", 45.0, 12.8, 2.2, 90),
            ("PWR", 38.2, 12.9, 1.9, 90), ("2", 40.45, 11.7, 2.0, 0), ("3", 42.5, 11.7, 2.0, 0),
            ("DIO1", 41.6, 21.2, 2.4, 90), ("DIO0", 41.6, 29.6, 2.4, 90),
            ("S", 49.2, 19.2, 2.0, 0), ("5V", 48.6, 21.74, 2.0, 0), ("G", 49.2, 24.28, 2.0, 0),
            ("S", 49.2, 27.95, 2.0, 0), ("5V", 48.6, 30.49, 2.0, 0), ("G", 49.2, 33.03, 2.0, 0),
            ("RST", 35.8, 36.6, 2.4, 0), ("BOOT", 36.0, 41.2, 2.0, 0), ("CAN SENSOR HUB", 20.0, 30.4, 3.0, 0), ("V0.2", 20.0, 34.6, 3.0, 0)):
        s = s.cut(label(*t))
    return screws(s)

if __name__ == "__main__":
    d = os.path.dirname(os.path.abspath(__file__)); b, l = base(), lid()
    for n, s in (("base", b), ("lid", l)):
        v = s.val(); print(n, "solids", len(s.solids().vals()), "valid", v.isValid(), "volume cm3 %.1f" % (v.Volume()/1000), "z", round(v.BoundingBox().zmin, 2), round(v.BoundingBox().zmax, 2))
        cq.exporters.export(s, f"{d}/sensor_hub_case_{n}.step")
    # STL files are already turned the way they should sit on the print bed
    cq.exporters.export(b.translate((0, 0, -ZB)), f"{d}/sensor_hub_case_base.stl", tolerance=.03, angularTolerance=.15)
    cq.exporters.export(l.rotate((0,0,0),(1,0,0),180).translate((0, 0, ZT)), f"{d}/sensor_hub_case_lid.stl", tolerance=.03, angularTolerance=.15)
