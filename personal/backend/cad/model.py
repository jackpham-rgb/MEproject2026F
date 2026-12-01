"""Concept A detail model: every part, its group, material, and the robot's kinematics.

Units: millimetres. World frame at the HOME pose: origin = turntable axis on the table
(the robot's location, Figure 2 vertex), +Y -> START can (0, 127), +X -> TARGET can (127, 0), +Z up.

Groups (one rigid body each, so they map 1:1 to Fusion/SolidWorks components and joints):
  fixed    base (with bearing tower), 6807 bearing, electronics tray, MG996R, Arduino, buck, breadboard
  turret   turret plate + hub, horn, rods, spine, top cap, lift servo + bracket
  crank    lift crank (rotates about the lift-servo shaft, an X-axis line)
  lift     carriage, 4x LM6UU, beam, wrist bracket, wrist servo, link
  wrist    wrist horn, flange, gripper plates, posts, bumper, gripper servo, axles
  finger_L / finger_R   gear + arm + pad (each rotates about its axle, a Z line in the wrist frame)
  can      the test can

Purchased-part envelopes use typical datasheet dimensions (marked VERIFY): measure your
actual parts with calipers before printing and edit the numbers in P below.
"""
import math

import cadquery as cq
from OCP.gp import gp_Trsf, gp_Ax1, gp_Pnt, gp_Dir, gp_Vec

IN = 25.4

# --------------------------------------------------------------------------------------
# Parameters (mm)
# --------------------------------------------------------------------------------------
P = dict(
    # standard empty 12 oz Coca-Cola can (355 ml): 66.2 mm body, 122.2 mm tall, tapered neck and base
    can_d=66.2, can_h=122.2, can_r_pos=5.0 * IN,
    grip_z=122.2 / 2,                       # wrist roll axis height = can mid-height (61.1)
    base_w=152.0, base_h=52.0, base_wall=3.0, base_top=4.0,
    sweep_a0=-30.0, sweep_a1=145.0, tower_r=28.0,       # base is cut away in this sector (arm, open arms, can)
    servo_ang=225.0,                                     # MG996R body points away from the sweep
    bear_id=35.0, bear_od=47.0, bear_w=7.0,              # 6807-2RS deep-groove bearing
    tray_len=95.0, tray_t=4.0, tray_wall_h=28.0,
    turret_r=40.0, turret_t=6.0, turret_front=22.0,
    rod_x=17.0, rod_y=12.0, rod_d=6.0, rod_top=168.0, rod_len=112.0,
    lm_od=12.0, lm_len=19.0,
    car_x=26.0, car_y0=2.0, car_y1=22.0, car_z0=69.0, car_h=62.0,
    beam_w=20.0, beam_t=10.0,
    lift_crank=14.0, lift_theta0=-34.0, lift_span=68.0,             # crank -34 .. +34 deg -> 15.7 mm (>= 15.2 required);
    #   symmetric so the crank top stays 0.7 mm under the top cap (a 65 deg swing from -22.5 hit it).
    #   14 = the LAST hole of the SG90/MG90S single-arm horn in the bag (was 20 mm with a 45 deg swing: no bagged horn
    #   reaches 20 mm). Firmware LIFT_UP 75 -> 98.
    lift_servo_tip=(-3.0, -6.0, 150.0),
    wrist_tip_y=62.0,        # 58.5 -> 62: the real MG90S body (32.7 overall) reached the base tower (r 28) at the bottom of the lift
    plate_x=31.0, plate_y1=91.0, plate_bot=(68.5, 72.5), plate_top=(79.5, 82.0),
    pivot_x=8.1, pivot_y=83.0, gear_r=8.0, finger_z=(73.0, 79.0),
    gear_z=16, gear_m=1.0, gear_pa=20.0, gear_x=0.10, gear_thin=0.10,   # involute spur gears on the fingers:
    # 16T module 1, 20 deg; profile shift +0.1 each (16T < 17T undercut limit; also fills the 16.2 mm
    # centre distance: standard 16.0); each tooth thinned 0.1 mm at the pitch circle -> 0.2 mm backlash
    pad_z=(46.0, 86.0),        # 40 mm pads centred near can mid-height (61.1)
    pad_t=5.5, pad_half_angle=28.0, grip_open_angle=75.0,
    # gripper drive (like the earlier prototype): the SG90's round horn sits flat on the left finger's gear,
    # 2 servo-bag screws through the horn into the gear; the spline goes into the horn's hub from above.
    # The horn is TRIMMED to Ø12 (flush cutters): a full Ø20 horn would hit the servo post and reach the can bumper
    ghorn_r=6.0, ghorn_disc=1.5, ghorn_hub_r=3.6, ghorn_hub_h=3.0, ghorn_screw_r=5.0, ghorn_gap=0.3,
    print_density=1.27, print_fill=0.60,                             # PETG, ~3 walls + 30 % infill
)
P["can_y"] = P["can_r_pos"]
P["grip_spline_tip"] = P["finger_z"][1] + P["ghorn_gap"] + P["ghorn_disc"] + 0.5   # SG90 spline end, 2.5 mm into the horn hub
P["base_top_z"] = P["base_h"]
P["turret_z0"] = 53.0                                                 # servo tip 50 + 3 mm horn
P["turret_z1"] = P["turret_z0"] + P["turret_t"]                       # 59
P["car_z1"] = P["car_z0"] + P["car_h"]                                # 129
# lift = slider-crank: crank pin on the servo horn, a straight link to the carriage's pivot (y 12, 2 mm over its top).
# The link length makes h = 0 at theta0 (the can is gripped at its middle, so it is set down level after the flip).
LIFT_PIVOT = (12.0, P["car_z1"] + 2.0)                                # (y, z) of the link's carriage end at h = 0


def lift_pin(th_deg):
    _, ly, lz = P["lift_servo_tip"]
    t = math.radians(th_deg)
    return ly + P["lift_crank"] * math.cos(t), lz + P["lift_crank"] * math.sin(t)


_p0 = lift_pin(P["lift_theta0"])
P["lift_link_len"] = math.dist(_p0, LIFT_PIVOT)                       # 20 mm crank: 9.35; 14 mm crank: 12.7


def lift_h(th_deg):
    """Carriage height above its lowest point for crank angle th (exact slider-crank, vertical slide at y = 12)."""
    py, pz = lift_pin(th_deg)
    return pz - math.sqrt(P["lift_link_len"] ** 2 - (LIFT_PIVOT[0] - py) ** 2) - LIFT_PIVOT[1]


P["lift_stroke"] = lift_h(P["lift_theta0"] + P["lift_span"]) - lift_h(P["lift_theta0"])

# AS BUILT (2026-12-01): the printed link CA-304 (sized for a 14 mm crank, the length above) sits in the horn's
# MEASURED 17.4 mm hole. Same link + same carriage pivot, so the horn rests ~20 deg below horizontal at the bottom and
# ~34 deg of swing gives the calibrated 10 mm lift (LIFT_DOWN 139 -> LIFT_UP 52 on the real servo). Printed parts unchanged.
AS_BUILT_CRANK, AS_BUILT_STROKE = 17.4, 10.0
_L14 = P["lift_link_len"]
P["lift_crank"] = AS_BUILT_CRANK


def _bottom_err(th):                       # carriage pivot height error at crank angle th with the fixed link
    py, pz = lift_pin(th)
    dx = LIFT_PIVOT[0] - py
    return (pz - math.sqrt(max(_L14 ** 2 - dx * dx, 0.0))) - LIFT_PIVOT[1] if abs(dx) < _L14 else 1e9


P["lift_theta0"] = min((t / 10 for t in range(-600, 0)), key=lambda t: abs(_bottom_err(t)))
P["lift_link_len"] = _L14
_h0 = lift_h(P["lift_theta0"])
P["lift_span"] = min((s / 10 for s in range(50, 700)), key=lambda s: abs(lift_h(P["lift_theta0"] + s) - _h0 - AS_BUILT_STROKE))
P["lift_stroke"] = lift_h(P["lift_theta0"] + P["lift_span"]) - _h0

# 3D-print tolerances (PETG, 0.4 mm nozzle). Every hole below is sized from this table.
# Print tolerance_coupon.stl first and adjust if your printer runs tight or loose.
# Fasteners: Harbor Freight 57-pc stainless machine-screw kit #67675 (pan-head Phillips, NO nuts):
#   12x #6-32x1/2, 10x #8-32x1/2, 10x #8-32x3/4, 10x #10-24x3/4, 10x 1/4-20x3/4, 5x 1/4-20x1.
# No nuts -> screws self-thread into printed pilot holes (fine in PETG for these loads).
TOL = dict(
    # MEASURED 2026-11-23 (docs/17, tolerance gauge + plate 1 parts, PETG 235/80, 0.2 mm, uncalibrated CR-6 SE):
    #   holes print ~1.05 mm UNDER in diameter (6-12.5 mm holes: -0.92..-1.15; 47 mm ring -0.81..-1.10),
    #   round bosses ~0.55-0.80 OVER, long flat outsides +0.24 on 80 mm. So CAD = wanted real size + that offset.
    #   (old values, before the measurement, in brackets)
    n6_clear=4.8,      # [3.9] #6-32 (3.51 mm major) passes freely: real ~3.75
    n6_pilot=3.9,      # [2.9] #6-32 cuts its own thread: real ~2.85
    n6_head=8.1,       # [7.2] pan-head pocket (head 6.6 mm): real ~7.05
    n8_clear=5.6,      # [4.6] #8-32 (measured 4.06 major): real ~4.55
    n8_pilot=4.5,      # [3.5]
    servo_pilot=2.7,   # [1.7] self-tapping screws from the servo bags: real ~1.6 (small holes close up even more)
    servo_run=3.5,     # [2.4] servo-bag screw as a PIN: the part turns on it (lift link crank end): real ~2.4
    rod_press=7.05,    # [6.0] 6 mm rod (measured 6.00): gauge 6.00->4.91 ... 6.45->5.33 => real ~5.95, light press
    lm_press=13.3,     # [12.15, 13.0] LM6UU (measured 11.95): 13.0 printed ~12.0 = too tight with support bits left
                       #   inside, so 13.3 => real ~12.25: slides in by hand; loose -> one wrap of tape on the bearing
    run_bore=4.8,      # [3.9] gear on a #6 screw axle: running clearance, real ~3.75
    peg=2.5,           # [2.8] printed peg for 3.2 mm board holes (pegs print over): real ~2.8
    bear_shaft=34.3,   # [34.95] hub into the 6807 bore (measured 35.00): printed 34.95->35.5, gauge post 34.80->35.6
                       #   => real ~34.9; a loose hub gets a wrap of tape, an oversize one needs sanding (harder)
    bear_housing=48.0, # [47.1] 6807 outer race (measured 47.00): printed 47.10->46.0, gauge ring 47.25->46.44 => real ~47.05
    gap_moving=0.5,    # minimum gap between parts that move relative to each other
    gear_backlash=0.2, # added to the gear centre distance (the printed gears mesh well: unchanged)
)
# A CALIBRATED printer (print service, makerspace) prints holes close to size: export with the nominal fits instead
# of this CR-6 SE's +1 mm correction:  CA_NOMINAL_HOLES=1 python3.13 personal/backend/cad/print_prep.py  -> cad/print/nominal/
import os as _os  # noqa: E402
if _os.environ.get("CA_NOMINAL_HOLES"):
    TOL.update(n6_clear=3.9, n6_pilot=2.9, n6_head=7.2, n8_clear=4.6, n8_pilot=3.5, servo_pilot=1.7, servo_run=2.4,
               rod_press=6.0, lm_press=12.15, run_bore=3.9, peg=2.8, bear_shaft=34.95, bear_housing=47.1)

# Firmware angles: the DESIGN nominal mapping used by the CAD motion checks. The robot's real (raw, measured) servo
# angles live in firmware/concept_a/concept_a.ino and firmware/CALIBRATION.md; they differ because each horn sits on its own tooth.
FW = dict(TURN_START=135, TURN_TARGET=45, LIFT_DOWN=30, LIFT_UP=98, WRIST_UP=0, WRIST_FLIP=180,
          GRIP_OPEN=20, GRIP_CLOSED=95, GRIP_RELEASE=70)   # release opens only 25 deg (gripper is upside down there)

COLORS = dict(print="#3d7be0", print2="#e0a33d", tpu="#2f2f2f", servo="#1f2329", steel="#b8bcc2",
              pcb="#1d6b4a", alu="#c0202a", brass="#c9a24a")


# --------------------------------------------------------------------------------------
# Geometry helpers
# --------------------------------------------------------------------------------------
def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0).translate(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))


def teardrop_z(x, y, r, z0, z1, up=(0, 1), flank=55.0, cap=None):
    """Hole along Z that prints lying on its side without support: circle + a point toward `up` (the print's up
    direction, in XY). Flanks at `flank` deg from horizontal, steeper than the 50 deg support threshold.
    cap = how far from the centre (along `up`) the point may reach: it is cut flat there, to stay inside a wall."""
    a = math.radians(90 - flank)
    d = r / math.cos(math.radians(flank))
    pts = [(r * math.cos(a), r * math.sin(a)), (0, d), (-r * math.cos(a), r * math.sin(a)), (0, 0)]
    tri = cq.Workplane("XY").polyline(pts).close().extrude(z1 - z0)              # local: point along +Y
    if cap is not None and cap < d:
        tri = tri.cut(cq.Workplane("XY").box(4 * d, 2 * d, 3 * (z1 - z0), centered=(True, False, True)).translate((0, cap, 0)))
    ang = math.degrees(math.atan2(-up[0], up[1]))                               # rotate +Y onto `up`
    tri = tri.rotate((0, 0, 0), (0, 0, 1), ang).translate((x, y, z0))
    return cyl(x, y, r, z0, z1).union(tri)


def cyl(x, y, r, z0, z1):
    return cq.Workplane("XY").workplane(offset=z0).center(x, y).circle(r).extrude(z1 - z0)


def hole_z(wp, pts, d, z0, z1):
    for x, y in pts:
        wp = wp.cut(cyl(x, y, d / 2, z0, z1))
    return wp


def trsf_axes(origin, xdir, zdir):
    """Transform mapping local (x along xdir, z along zdir) to world, local origin -> origin."""
    xd = [c / math.sqrt(sum(v * v for v in xdir)) for c in xdir]
    zd = [c / math.sqrt(sum(v * v for v in zdir)) for c in zdir]
    yd = [zd[1] * xd[2] - zd[2] * xd[1], zd[2] * xd[0] - zd[0] * xd[2], zd[0] * xd[1] - zd[1] * xd[0]]
    t = gp_Trsf()
    t.SetValues(xd[0], yd[0], zd[0], origin[0], xd[1], yd[1], zd[1], origin[1], xd[2], yd[2], zd[2], origin[2])
    return t


def moved(wp, t):
    return cq.Workplane("XY").add(wp.val().moved(cq.Location(t)))


def rot(point, direction, deg):
    t = gp_Trsf()
    t.SetRotation(gp_Ax1(gp_Pnt(*point), gp_Dir(*direction)), math.radians(deg))
    return t


def trans(dx, dy, dz):
    t = gp_Trsf()
    t.SetTranslation(gp_Vec(dx, dy, dz))
    return t


def mul(*ts):
    """mul(a, b, c) = a*b*c (c applied first)."""
    r = gp_Trsf()
    for t in ts:
        r = r.Multiplied(t)
    return r


def cyl_dir(a, d, r, L):
    """Cylinder of radius r starting at point a, running L along direction d (any axis)."""
    perp = (1, 0, 0) if abs(d[0]) < 0.9 else (0, 1, 0)
    return moved(cyl(0, 0, r, 0, L), trsf_axes(a, perp, d))


def bar(p1, p2, w, z0, z1):
    (x1, y1), (x2, y2) = p1, p2
    L = math.hypot(x2 - x1, y2 - y1)
    b = cq.Workplane("XY").box(L + w, w, z1 - z0).translate(((x1 + x2) / 2, (y1 + y2) / 2, (z0 + z1) / 2))
    return b.rotate(((x1 + x2) / 2, (y1 + y2) / 2, 0), ((x1 + x2) / 2, (y1 + y2) / 2, 1),
                    math.degrees(math.atan2(y2 - y1, x2 - x1)))


# --------------------------------------------------------------------------------------
# Purchased-part envelopes (typical dims, VERIFY with calipers)
# --------------------------------------------------------------------------------------
def micro_servo_local(mounting_holes=True):
    """SG90 / MG90S class. Local frame: spline tip at origin, spline along +Z,
    body along +X from the shaft (shaft 5.95 from the body end)."""
    L, W, Hb = 22.8, 12.2, 22.7
    x0, x1 = -5.95, L - 5.95
    body = box(x0, x1, -W / 2, W / 2, -32.7, -5.8)        # datasheet (Miuzei MG90S): 32.7 overall, spline 10.2 over the tabs
    flange_z = -12.6                                       # tab underside (top -10.1): unchanged, matches the datasheet
    tabs = box(x0 - 4.85, x1 + 4.85, -W / 2, W / 2, flange_z, flange_z + 2.5)
    if mounting_holes:
        cx = (x0 + x1) / 2
        for hx in (cx - 13.75, cx + 13.75):
            tabs = tabs.cut(cyl(hx, 0, 1.0, flange_z - 1, flange_z + 4))
    boss = cyl(0, 0, 5.8, -5.8, -4.0)
    spline = cyl(0, 0, 2.4, -4.0, 0.0)
    return body.union(tabs).union(boss).union(spline)


def mg996r_local():
    """MG996R. Local: spline tip at origin along +Z, body along +X (shaft 10.2 from the end)."""
    x0, x1 = -10.2, 30.5
    body = box(x0, x1, -9.85, 9.85, -42.9, -4.8)          # datasheet: 40.7 x 19.7 x 42.9 OVERALL (case 38.1 + spline 4.8);
    fz = -42.9 + 26.5                                      # the old model had 42.9 as the case alone: spline 5 mm too high
    tabs = box(x0 - 6.9, x1 + 6.9, -9.85, 9.85, fz, fz + 2.5)
    cx = (x0 + x1) / 2
    for hx in (cx - 24.75, cx + 24.75):
        for hy in (-5, 5):
            tabs = tabs.cut(cyl(hx, hy, 2.3, fz - 1, fz + 4))
    spline = cyl(0, 0, 3.0, -4.8, 0.0)
    return body.union(tabs).union(spline)


MICRO_HOLES_X = (-5.95 + 22.8 - 5.95) / 2   # body centre x in the micro-servo local frame (5.45)


def involute_gear(cx, cy, z0, z1, tooth0_deg, p=None):
    """Involute spur gear (profile-shifted, thinned for backlash) as a solid, centred at (cx, cy),
    extruded z0..z1, with a tooth centred at tooth0_deg. Returns (solid, info dict)."""
    p = p or P
    z, m, pa, x, thin = p["gear_z"], p["gear_m"], math.radians(p["gear_pa"]), p["gear_x"], p["gear_thin"]
    r = m * z / 2
    rb = r * math.cos(pa)
    ra = r + m * (1 + x)
    rf = r - m * (1.25 - x)
    inv = lambda a: math.tan(a) - a
    s_p = m * (math.pi / 2 + 2 * x * math.tan(pa)) - thin                # tooth thickness at the pitch circle
    psi_p = s_p / (2 * r)                                                 # half-thickness angle at the pitch circle

    def half_angle(rho):                                                  # half-thickness angle at radius rho >= rb
        return psi_p + inv(pa) - inv(math.acos(rb / rho))

    n_inv = 10
    radii = [max(rb, rf) + (ra - max(rb, rf)) * i / n_inv for i in range(n_inv + 1)]
    pts = []
    pitch = 2 * math.pi / z
    for k in range(z):
        c = math.radians(tooth0_deg) + k * pitch
        # root arc from the previous gap middle to this tooth's flank start
        flank_l = [(rho, c - half_angle(rho)) for rho in radii]          # leading flank, root -> tip
        flank_r = [(rho, c + half_angle(rho)) for rho in reversed(radii)]  # trailing flank, tip -> root
        gap_prev = c - pitch / 2
        a_root_l = flank_l[0][1]
        pts.append((rf, gap_prev))
        pts.append((rf, a_root_l))                                       # radial line rf -> rb (below base circle)
        pts += flank_l
        tip_a0, tip_a1 = flank_l[-1][1], flank_r[0][1]
        pts += [(ra, tip_a0 + (tip_a1 - tip_a0) * t / 3) for t in (1, 2)]   # tip land
        pts += flank_r
        pts.append((rf, flank_r[-1][1]))
    xy = [(cx + rho * math.cos(a), cy + rho * math.sin(a)) for rho, a in pts]
    clean = [xy[0]]
    for q in xy[1:]:
        if math.dist(q, clean[-1]) > 1e-4:
            clean.append(q)
    solid = cq.Workplane("XY").workplane(offset=z0).polyline(clean).close().extrude(z1 - z0)
    info = dict(r=r, rb=rb, ra=ra, rf=rf, s_pitch=s_p, tip_thickness=2 * half_angle(ra) * ra)
    return solid, info


# --------------------------------------------------------------------------------------
# Part definitions
# --------------------------------------------------------------------------------------
def build_parts():
    p = P
    parts = []

    def add(name, group, shape, material, mass=None, collide=None, note=""):
        parts.append(dict(name=name, group=group, shape=shape, material=material, mass=mass,
                          collide=collide if collide is not None else shape, note=note))

    gz = p["grip_z"]

    # ---------------- fixed: base ----------------
    W, H, wall, top = p["base_w"], p["base_h"], p["base_wall"], p["base_top"]
    half = W / 2
    rt = p["tower_r"]

    def sector(r_in, a0, a1, z0, z1):
        angs = [math.radians(a0 + (a1 - a0) * i / 24) for i in range(25)]
        pts = [(r_in * math.cos(a), r_in * math.sin(a)) for a in angs] + [(400 * math.cos(a), 400 * math.sin(a)) for a in reversed(angs)]
        return cq.Workplane("XY").workplane(offset=z0).polyline(pts).close().extrude(z1 - z0)

    def servo_frame(wp):                                  # MG996R-local -> world (body points along servo_ang)
        return wp.rotate((0, 0, 0), (0, 0, 1), p["servo_ang"])

    srv_tip_z = p["turret_z0"] - 3.0                      # 50: horn sits 3 mm under the turret plate
    flange_top = srv_tip_z - 42.9 + 26.5 + 2.5            # 36.1 (was 31.1 with the wrong MG996R height: sand 5 mm off)
    base = box(-half, half, -half, half, 0, H).cut(sector(rt, p["sweep_a0"], p["sweep_a1"], -1, H + 1))
    cavity = box(-half + wall, half - wall, -half + wall, half - wall, 0, H - top).cut(
        sector(rt - wall, p["sweep_a0"] - 3, p["sweep_a1"] + 3, -1, H + 1))
    base = base.cut(cavity)
    # trim the two sharp tips the sweep cut leaves on the square (no function; tip-over margin
    # changes ~1 mm): chamfer each one and close the new face with a wall
    outer = box(-half, half, -half, half, 0, H).cut(sector(rt, p["sweep_a0"], p["sweep_a1"], -1, H + 1))
    for a_deg, sx, c in ((p["sweep_a1"], -1, 30.0), (p["sweep_a0"], 1, 15.0)):   # right tip limited by the ballast pocket
        a = math.radians(a_deg)
        tip = (sx * half, sx * half * math.tan(a))
        d_slant = (-math.cos(a), -math.sin(a))                                     # along the cut edge, toward the tower
        p1 = (tip[0], tip[1] - c)                                                  # along the square edge
        p2 = (tip[0] + c * d_slant[0], tip[1] + c * d_slant[1])
        ux, uy = p2[0] - p1[0], p2[1] - p1[1]
        L = math.hypot(ux, uy); ux, uy = ux / L, uy / L
        nx, ny = uy, -ux                                                           # normal; flip it to point at the tip
        if (tip[0] - p1[0]) * nx + (tip[1] - p1[1]) * ny < 0:
            nx, ny = -nx, -ny
        e1 = (p1[0] - 6 * ux, p1[1] - 6 * uy); e2 = (p2[0] + 6 * ux, p2[1] + 6 * uy)
        poly = lambda pts: cq.Workplane("XY").workplane(offset=-1).polyline(pts).close().extrude(H + 2)
        slab = poly([e1, e2, (e2[0] - wall * nx, e2[1] - wall * ny), (e1[0] - wall * nx, e1[1] - wall * ny)])
        base = base.union(slab.intersect(outer))
        base = base.cut(poly([e1, e2, (e2[0] + 200 * nx, e2[1] + 200 * ny), (e1[0] + 200 * nx, e1[1] + 200 * ny)]))
    # bearing seat in the tower top: floor ring + pocket for the 6807 outer race
    base = base.union(cyl(0, 0, rt, H - top - 7, H - top).cut(cyl(0, 0, 18, H - top - 8, H)))
    base = base.cut(cyl(0, 0, TOL["bear_housing"] / 2, H - p["bear_w"], H + 1)).cut(cyl(0, 0, 18, H - top - 9, H + 1))
    base = base.cut(servo_frame(box(-10.7, 31.0, -10.4, 10.4, 0, srv_tip_z - 5 + 0.5)))      # MG996R body clearance
    for bx, (x0, x1), ztop in ((-14.6, (-19.6, -10.6), H - p["bear_w"] - 1),                  # stays 1 mm under the hub
                               (34.9, (30.7, 39.6), H - top)):                                  # MG996R flange blocks
        blk = box(x0, x1, -10, 10, flange_top, ztop)
        blk = hole_z(blk, [(bx, -5), (bx, 5)], TOL["n8_pilot"], flange_top - 1, flange_top + 11)   # #8-32x1/2 from below
        base = base.union(servo_frame(blk))
    for cx, cy in ((-60, -60), (60, -60)):                                                     # ballast pockets (outside the sweep)
        base = base.union(cyl(cx, cy, 12.5, 0, H - top).cut(cyl(cx, cy, 10.5, 0, H - top - 2)))
    for x in (-50, 50):                                                                         # notches: the tray tabs slide under here
        base = base.cut(box(x - 6.4, x + 6.4, -half - 1, -half + 9.4, -1, 5.4))
    base = base.cut(cyl(-34, -34, 7.0, H - top - 1, H + 1))                                    # cable hole from the turret
    base = base.cut(box(-15, 15, -half - 1, -half + wall + 1, 8, 22))                          # cable exit to the tray
    for x in (-50, 50):
        base = base.union(box(x - 6, x + 6, -half + wall, -half + wall + 8, 5, 14)).cut(
            cyl(x, -half + wall + 4, TOL["n6_pilot"] / 2, 0, 15))                               # tray screw #6-32x1/2 from below
    add("base", "fixed", base, "PETG", note="Print top-down (top face on the bed). The arm/can sweep sector is cut away, "
        "leaving a 28 mm tower that holds the 6807 bearing (47.1 mm press pocket). MG996R: 4x #8-32x1/2 up into "
        "pilot holes. Corner pockets take steel washers as ballast.")

    # ---------------- fixed: electronics tray ----------------
    ty0, ty1 = -half - p["tray_len"], -half
    tray = box(-half, half, ty0, ty1, 0, p["tray_t"])
    tray = tray.union(box(-half, half, ty0, ty0 + 3, 0, p["tray_wall_h"]))              # front panel
    tray = tray.union(box(-half, -half + 3, ty0, ty1, 0, 12)).union(box(half - 3, half, ty0, ty1, 0, 12))
    for x in (-50, 50):                                                                  # tabs that slide under the base wall
        tray = tray.union(box(x - 6, x + 6, ty1, ty1 + 9, 0, 5))
        tray = tray.cut(cyl(x, -half + wall + 4, TOL["n6_clear"] / 2, -1, 6)).cut(cyl(x, -half + wall + 4, TOL["n6_head"] / 2, -1, 2.6))
    # panel: start button (12 mm), LED (5 mm), DC jack (8 mm)
    for (x, d) in ((15, 12.2), (40, 5.2), (65, 8.2)):
        tray = tray.cut(cyl_dir((x, ty0 - 1, 15), (0, 1, 0), d / 2, 5))
    # Arduino Uno standoffs (board origin at (-72, ty0 + 8)), hole pattern from the Uno R3 drawing
    uno_o = (-72.0, ty0 + 8.0)
    uno_holes = [(14.0, 2.5), (15.3, 50.7), (66.1, 7.6), (66.1, 35.5)]
    for hx, hy in uno_holes:                                                             # standoff + 3 mm peg (no #4 screws in the kit)
        x, y = uno_o[0] + hx, uno_o[1] + hy
        tray = tray.union(cyl(x, y, 3.0, p["tray_t"], p["tray_t"] + 6)).union(cyl(x, y, TOL["peg"] / 2, p["tray_t"] + 6, p["tray_t"] + 9))
    # buck converter standoffs (XL4015 5 A module, 54 x 23, holes ~48 x 17  VERIFY)
    bk_o = (8.0, ty0 + 22.0)                                                          # 19 mm behind the panel: room for the button / jack bodies
    for hx, hy in ((3, 3), (51, 3), (3, 20), (51, 20)):
        x, y = bk_o[0] + hx, bk_o[1] + hy
        tray = tray.union(cyl(x, y, 3.0, p["tray_t"], p["tray_t"] + 5)).union(cyl(x, y, 1.3, p["tray_t"] + 5, p["tray_t"] + 8))
    tray = tray.cut(box(-half - 1, -half + 4, uno_o[1] + 30, uno_o[1] + 46, p["tray_t"] + 6.5, 13))   # Uno jack / USB overhang the side wall
    add("electronics_tray", "fixed", tray, "PETG", note="2x #6-32x1/2 up through the tabs into the base. "
        "The Uno and the buck sit on printed pegs (dab of hot glue); mini breadboard is self-adhesive.")

    # ---------------- fixed: purchased ----------------
    bear = cyl(0, 0, p["bear_od"] / 2, H - p["bear_w"], H).cut(cyl(0, 0, p["bear_id"] / 2, H - p["bear_w"] - 1, H + 1))
    add("bearing_6807", "fixed", bear, "buy", mass=30.0, note="6807-2RS, 35 x 47 x 7 mm: carries the turret")
    srv = servo_frame(moved(mg996r_local(), trsf_axes((0, 0, srv_tip_z), (1, 0, 0), (0, 0, 1))))
    add("turntable_servo_MG996R", "fixed", srv, "buy", mass=55.0)
    uno = box(uno_o[0], uno_o[0] + 68.6, uno_o[1], uno_o[1] + 53.3, p["tray_t"] + 6, p["tray_t"] + 7.6)
    uno = uno.union(box(uno_o[0] - 6, uno_o[0] + 10, uno_o[1] + 32, uno_o[1] + 44, p["tray_t"] + 7.6, p["tray_t"] + 18.6))
    for hx, hy in uno_holes:                                                             # 3.2 mm mounting holes (the pegs go through)
        uno = uno.cut(cyl(uno_o[0] + hx, uno_o[1] + hy, 1.6, p["tray_t"] + 5, p["tray_t"] + 9))
    add("arduino_uno", "fixed", uno, "buy", mass=25.0)
    buck = box(bk_o[0], bk_o[0] + 54, bk_o[1], bk_o[1] + 23, p["tray_t"] + 5, p["tray_t"] + 19)
    for hx, hy in ((3, 3), (51, 3), (3, 20), (51, 20)):                                  # 3 mm mounting holes (the pegs go through)
        buck = buck.cut(cyl(bk_o[0] + hx, bk_o[1] + hy, 1.5, p["tray_t"] + 4, p["tray_t"] + 20))
    add("buck_XL4015", "fixed", buck,
        "buy", mass=25.0, note="XL4015 5 A buck set to 5.8 V for the servos; MG996R power on its OUT terminals  VERIFY footprint")
    add("mini_breadboard", "fixed", box(8, 55, ty0 + 49, ty0 + 84, p["tray_t"], p["tray_t"] + 8.5), "buy", mass=10.0,
        note="5.8 V servo rail from the buck + 1000 uF capacitor")
    add("capacitor_1000uF", "fixed", cyl(48, ty0 + 66, 5.0, p["tray_t"] + 8.5, p["tray_t"] + 24.5), "buy", mass=3.0,
        note="1000 uF 16 V electrolytic across the servo rail (10 x 16 mm)")
    # panel parts behind the front panel (inner face y = ty0 + 3): body depth incl. solder lugs
    # bodies go in from the front through the panel holes (12.2 / 5.2 / 8.2 mm), so they are no wider than the holes
    for nm, x, r, depth, m_ in (("start_button", 15, 6.0, 16, 4.0), ("status_led", 40, 2.5, 10, 0.5), ("dc_jack", 65, 3.9, 16, 3.0)):
        add(nm, "fixed", cyl_dir((x, ty0 + 3, 15), (0, 1, 0), r, depth), "buy", mass=m_)

    # ---------------- turret ----------------
    tz0, tz1 = p["turret_z0"], p["turret_z1"]
    tp = cyl(0, 0, p["turret_r"], tz0, tz1).intersect(box(-60, 60, -60, p["turret_front"], tz0 - 1, tz1 + 1))   # "D" plate
    tp = tp.union(cyl(0, 0, TOL["bear_shaft"] / 2, H - p["bear_w"] + 0.6, tz0))                # hub in the bearing bore (0.6 mm over the servo)
    tp = tp.union(cyl(0, 0, 19.5, H, tz0))                                                      # shoulder on the inner race
    tp = tp.cut(cyl(0, 0, 13.5, H - p["bear_w"] - 1, tz0))                                      # room for the horn
    tp = tp.cut(box(-6, 6, -41, -33, tz0 - 1, tz1 + 1))                                         # cable notch at the back
    for a in (45, 135, 225, 315):                                                        # horn: servo-bag screws
        tp = tp.cut(cyl(8 * math.cos(math.radians(a)), 8 * math.sin(math.radians(a)), TOL["servo_pilot"] / 2, tz0 - 1, tz1 + 1))
    rx, ry = p["rod_x"], p["rod_y"]
    for sx in (-1, 1):                                                                   # rod bosses
        tp = tp.union(cyl(sx * rx, ry, 7.0, tz1, tz1 + 6))
        tp = tp.cut(cyl(sx * rx, ry, TOL["rod_press"] / 2, tz0 + 2, tz1 + 7))             # blind: rod sits on the bottom
    tp = tp.union(box(-25, 25, -24, -8, tz1, tz1 + 4))                                  # spine foot
    tp = tp.cut(cyl(-15, -16, TOL["n6_pilot"] / 2, tz0 + 1, tz1 + 5)).cut(cyl(15, -16, TOL["n6_pilot"] / 2, tz0 + 1, tz1 + 5))
    add("turret_plate", "turret", tp, "PETG", note="D-shaped plate + hub. The hub presses into the 6807 bore (34.95 mm) and "
        "the shoulder rests on the inner race. Horn: 4 servo-bag screws. Rods press into blind 6.0 mm holes. "
        "Spine: 2x #6-32x1/2 from above.")
    add("turntable_horn", "turret", cyl(0, 0, 12.5, tz0 - 3, tz0), "buy", mass=4.0, note="MG996R round horn (25T)")
    for sx, nm in ((-1, "rod_L"), (1, "rod_R")):
        add(nm, "turret", cyl(sx * rx, ry, 2.99, tz0 + 2, tz0 + 2 + p["rod_len"]), "buy",
            mass=math.pi * 0.3 ** 2 * p["rod_len"] / 10 * 7.85, note="6 mm steel rod, cut to 112 mm, captured in blind holes")
    spine = box(-25, 25, -24, -18, tz1 + 4, p["rod_top"] - 6)
    # flange on top of the turret plate's spine foot (tz1 .. tz1+4), screws from above into the plate
    spine = spine.union(box(-25, 25, -24, -12, tz1 + 4, tz1 + 8)).cut(cyl(-15, -16, TOL["n6_clear"] / 2, tz1 + 3, tz1 + 9)).cut(cyl(15, -16, TOL["n6_clear"] / 2, tz1 + 3, tz1 + 9))
    spine = spine.cut(cyl(-15, -21, TOL["n6_pilot"] / 2, p["rod_top"] - 18, p["rod_top"])).cut(cyl(15, -21, TOL["n6_pilot"] / 2, p["rod_top"] - 18, p["rod_top"]))
    for sx in (-1, 1):                                                                     # head relief: the #6 pan head
        spine = spine.cut(cyl(sx * 15, -16, 3.8, tz1 + 8, tz1 + 14))                    # (6.6) would hit the wall 2 mm away
    spine = spine.cut(box(-8, 8, -25, -17, tz1 + 12, tz1 + 50))                          # cable window
    # lift-servo bracket: frame behind the servo tabs (servo body x 2.8..25.5, tabs at x 7.1..9.6)
    ltx, lty, ltz = p["lift_servo_tip"]
    # 2026-11-30: the 4 mm bracket's top bar bent (it's a cantilever from the spine wall, printed with its layers across it):
    # now 8 mm thick (x 9.6..17.6, ~8x stiffer in bending), both bars taller, and a gusset where it meets the spine wall.
    # Still open at the front (the carriage passes 2 mm in front of it) so the servo slides in from the left, plug first.
    brk = box(9.6, 17.6, -18, 0.1, ltz - 24, ltz + 11.8).cut(box(9, 18, -12.4, 0.4, ltz - 16.85 - 0.3, ltz + 5.95 + 0.3))
    brk = brk.union(box(17.6, 21.0, -18, -14.5, ltz - 24, ltz + 11.8))                     # root gusset (clear of the servo body, y > -12.2)
    for hz in (ltz - (MICRO_HOLES_X - 13.75), ltz - (MICRO_HOLES_X + 13.75)):      # servo tab screws (M2)
        brk = brk.cut(cyl_dir((9, -6, hz), (1, 0, 0), 0.85, 10))
    spine = spine.union(brk)
    add("spine", "turret", spine, "PETG", note="Back spine of the column + lift-servo bracket. 2x #6-32x1/2 into the "
        "turret plate, top cap screws thread into its top. Lift servo: 2 servo-bag screws.")
    cap = box(-27, 27, -24, 20, p["rod_top"] - 6, p["rod_top"])
    for sx in (-1, 1):
        cap = cap.cut(cyl(sx * rx, ry, TOL["rod_press"] / 2, p["rod_top"] - 7, p["rod_top"] - 1))      # blind
        cap = cap.cut(cyl(sx * 15, -21, TOL["n6_clear"] / 2, p["rod_top"] - 7, p["rod_top"] + 1))
    add("top_cap", "turret", cap, "PETG", note="Captures the rod tops (blind 6.0 mm holes); 2x #6-32x1/2 into the spine.")
    # lift servo: tip at (ltx, lty, ltz), shaft pointing -X, body along -Z
    lsrv = moved(micro_servo_local(), trsf_axes((ltx, lty, ltz), (0, 0, -1), (-1, 0, 0)))
    add("lift_servo_MG90S", "turret", lsrv, "buy", mass=13.4)

    # ---------------- crank (about the lift-servo shaft) ----------------
    R = p["lift_crank"]
    th0 = math.radians(p["lift_theta0"])
    pin = (lty + R * math.cos(th0), ltz + R * math.sin(th0))
    crank2d = cq.Workplane("XY").polyline(
        [(lty, ltz - 3.5), (pin[0], pin[1] - 3.5), (pin[0], pin[1] + 3.5), (lty, ltz + 3.5)]).close().extrude(2.5)
    crank2d = crank2d.union(cq.Workplane("XY").center(lty, ltz).circle(5).extrude(2.5))
    crank = moved(crank2d, trsf_axes((ltx - 2.5, 0, 0), (0, 1, 0), (1, 0, 0)))
    add("lift_crank", "crank", crank, "buy", mass=1.0, note="MG90S single-arm horn (from the bag): the link on its LAST hole, ~14 mm from the centre")

    # ---------------- lift ----------------
    cx_, cy0, cy1, cz0, cz1 = p["car_x"], p["car_y0"], p["car_y1"], p["car_z0"], p["car_z1"]
    car = box(-cx_, cx_, cy0, cy1, cz0, cz1)
    lm_z = [(cz0, cz0 + p["lm_len"]), (cz1 - p["lm_len"], cz1)]
    for sx in (-1, 1):
        # printed lying on its +X side (print up = -X: the arm beam's layers then run along its length, the strong
        # way): teardrop holes pointing -X, so no support grows inside the pockets; the point stops 1.6 mm inside the wall
        up = (-1, 0)
        car = car.cut(teardrop_z(sx * rx, ry, 3.6, cz0 - 1, cz1 + 1, up=up, cap=cx_ + sx * rx - 1.6))       # rod clearance
        for z0, z1 in lm_z:
            car = car.cut(teardrop_z(sx * rx, ry, TOL["lm_press"] / 2, z0, z1, up=up, cap=cx_ + sx * rx - 1.6))  # LM6UU
    # lightening window through the body between the upper and lower bearing pockets (2 mm clear of them, 5.7 mm from
    # the rod holes' points): ~8 % less plastic; its top prints as a 20 mm bridge (no support)
    car = car.cut(box(-7.0, 5.0, cy0 - 1, cy1 + 1, cz0 + p["lm_len"] + 2, cz1 - p["lm_len"] - 2))
    car = car.cut(box(-9.0, -1.0, 6.5, 17.5, cz1 - 3.5, cz1 + 1))                       # relief: the link end swings here
    #                                                       (and the pivot screw's pan head sits in it, x -5.5..-3.1)
    car = car.union(box(-11.5, -9.0, 8, 16, cz1, cz1 + 6)).cut(
        cyl_dir((-12.5, 12, cz1 + 2), (1, 0, 0), TOL["n6_pilot"] / 2, 5))                 # link pivot: #6-32x1/2 threads in
    # the pivot boss overhung the left upper LM6UU pocket by ~0.5 mm (the bearing goes in from the top): curved notch,
    # bearing radius 6 + 0.2, through the boss; 1.7 mm of boss is left round the pivot screw (a 2 N load)
    car = car.cut(cyl(-rx, ry, 6.2, cz1 - 0.5, cz1 + 7))
    # arm beam + wrist bracket (wrist servo body passes through the bracket window)
    by1 = p["wrist_tip_y"] - 28.5 + 15.9                                                   # tab plane y (45.9)
    beam = box(-p["beam_w"] / 2, p["beam_w"] / 2, cy1 - 1, by1, cz0, cz0 + p["beam_t"])
    brkt = box(-11, 11, by1 - 4, by1, gz - 24, cz0 + p["beam_t"])
    w_body_z = (gz + 5.95 - 22.8, gz + 5.95)
    brkt = brkt.cut(box(-6.4, 6.4, by1 - 5, by1 + 1, w_body_z[0] - 0.3, w_body_z[1] + 0.3))
    for hz in (gz - (MICRO_HOLES_X - 13.75), gz - (MICRO_HOLES_X + 13.75)):           # wrist-servo tab screws (M2)
        brkt = brkt.cut(cyl_dir((0, by1 - 5, hz), (0, 1, 0), 0.85, 7))
    # side gussets where the beam meets the wrist bracket (it snapped there, printed standing): 8 mm triangles under
    # the beam, outside the wrist servo body (x +-6.4), on both sides
    for g0, g1 in ((-11.0, -7.2), (7.2, 11.0)):
        gus = cq.Workplane("YZ").polyline([(by1 - 4, cz0), (by1 - 12, cz0), (by1 - 4, cz0 - 8)]).close().extrude(g1 - g0).translate((g0, 0, 0))
        car = car.union(gus)
    car = car.union(beam).union(brkt)
    add("carriage_arm", "lift", car, "PETG", note="Carriage + arm + wrist bracket in one print. 4x LM6UU "
        "(teardrop pockets: no support inside, ~12.25 mm as printed, 43 mm apart on each rod). Wrist servo: 2 servo-bag screws. Link pivot: #6-32x1/2.")
    for sx in (-1, 1):
        for i, (z0, z1) in enumerate(lm_z):
            lm = cyl(sx * rx, ry, p["lm_od"] / 2, z0, z1).cut(cyl(sx * rx, ry, 3.0, z0 - 1, z1 + 1))
            add(f"LM6UU_{'L' if sx < 0 else 'R'}{i + 1}", "lift", lm, "buy", mass=8.0)
    # straight link from the carriage pivot to the crank pin (it leans when the pin is off the y = 12 line)
    pv = LIFT_PIVOT
    wp = lambda: cq.Workplane("YZ").workplane(offset=-8.5)                                 # noqa: E731  x -8.5 .. -5.5
    ang_l = math.degrees(math.atan2(pin[1] - pv[1], pin[0] - pv[0]))
    link = wp().center(*pv).circle(3.5).extrude(3.0).union(wp().center(*pin).circle(3.5).extrude(3.0)).union(
        wp().center((pv[0] + pin[0]) / 2, (pv[1] + pin[1]) / 2).transformed(rotate=(0, 0, ang_l))
        .rect(math.dist(pv, pin), 7.0).extrude(3.0))
    link = cq.Workplane("XY").add(link.val())
    link = link.cut(cyl_dir((-9, pv[0], pv[1]), (1, 0, 0), TOL["n6_clear"] / 2, 4)).cut(cyl_dir((-9, pin[0], pin[1]), (1, 0, 0), TOL["servo_run"] / 2, 4))
    add("lift_link", "lift", link, "PETG", note="Link crank -> carriage. Carriage end: #6-32x1/2 pivot (3.9 mm running hole). "
        "Crank end: 2.4 mm running hole, servo-bag screw from outside through the link into the horn (the link turns on it).")
    wsrv = moved(micro_servo_local(), trsf_axes((0, p["wrist_tip_y"], gz), (0, 0, -1), (0, 1, 0)))
    add("wrist_servo", "lift", wsrv, "buy", mass=13.0, note="micro servo that reaches 180 deg (or 270 deg type)")

    # ---------------- wrist (rotates about the Y line x=0, z=grip_z) ----------------
    wy = p["wrist_tip_y"]
    # bagged CROSS horn (no round horn in the SG90/MG90S bag): long arms trimmed to 11 mm, short arms 8.5 mm, 2.5 thick
    horn = box(-11, 11, wy - 2.5, wy, gz - 2.75, gz + 2.75).union(box(-2.5, 2.5, wy - 2.5, wy, gz - 8.5, gz + 8.5)).union(
        cyl_dir((0, wy - 2.5, gz), (0, 1, 0), 3.8, 2.5))
    add("wrist_horn", "wrist", horn, "buy", mass=1.0, note="micro-servo CROSS horn from the bag, long arms trimmed to 11 mm")
    px, py1 = p["plate_x"], p["plate_y1"]
    pb, pt = p["plate_bot"], p["plate_top"]
    gr = box(-14, 14, wy, wy + 3, gz - 13, pb[1])                                         # flange on the horn
    for hx, hz in ((7.7, 0), (-7.7, 0), (0, 6.0), (0, -6.0)):                           # pilots on the cross horn's arms
        gr = gr.cut(cyl_dir((hx, wy - 1, gz + hz), (0, 1, 0), TOL["servo_pilot"] / 2, 6))
    gr = gr.union(box(-px, px, wy, py1, pb[0], pb[1]))                                    # bottom plate (4 mm: axle thread)
    gr = gr.union(box(-px, px, wy, py1, pt[0], pt[1]))                                    # top plate
    # trim (2026-11-24): nothing touches the plate wings in front of the back strip. Top plate keeps its left side
    # (gripper-servo post at x -27), loses the right wing; the bottom plate keeps only the strip under the gears (+-16)
    gr = gr.cut(box(16, px + 1, wy + 6, py1 + 1, pt[0] - 1, pt[1] + 1))
    for x0, x1 in ((-px - 1, -16), (16, px + 1)):
        gr = gr.cut(box(x0, x1, wy + 6, py1 + 1, pb[0] - 1, pb[1] + 1))
    for x in (-15, 0, 15):                                                                # back posts (inside the finger swing)
        gr = gr.union(box(x - 3, x + 3, wy, wy + 6, pb[1], pt[0]))
    pvx, pvy = p["pivot_x"], p["pivot_y"]
    gr = gr.cut(cyl(pvx, pvy, TOL["n6_clear"] / 2, pt[0] - 1, pt[1] + 1))                 # right axle: clear in the top plate
    gr = gr.cut(cyl(pvx, pvy, TOL["n6_pilot"] / 2, pb[0] - 1, pb[1] + 1))                 # ... threads into the bottom plate
    hz0 = p["finger_z"][1] + p["ghorn_gap"]                                                # horn disc bottom (on the gear)
    gr = gr.cut(cyl(-pvx, pvy, p["ghorn_r"] + 2.0, pt[0] - 1, pt[1] + 1))                 # the horn turns inside the top plate;
    #                                                       Ø16 (was 14) so a screwdriver reaches the 2 horn screws at r 5
    # gripper servo posts (servo tabs at z = pt1 + 0.5 + 6.8)
    spl_tip = p["grip_spline_tip"]
    gs_face = spl_tip + 5.8                                                                # servo raised to sit on the horn
    tab_z = gs_face - 5.8 + 10.1                                                          # underside of the servo tabs
    gs_cx = -pvx - MICRO_HOLES_X
    for hx in (gs_cx - 13.75, gs_cx + 13.75):
        gr = gr.union(box(hx - 2, hx + 2, pvy - 3, pvy + 3, pt[1], tab_z)).cut(cyl(hx, pvy, 0.85, tab_z - 6, tab_z + 1))   # 4 mm: only under the tabs
    add("gripper_frame", "wrist", gr, "PETG", note="Flange + 2 plates + posts in one print. Wrist horn: 4 servo-bag "
        "screws. Right gear axle: #6-32x1/2 from the top. Left gear rides on the gripper-servo horn. Servo: 2 servo-bag screws.")
    add("can_bumper", "wrist", box(-2.5, 2.5, py1, py1 + 1.6, pb[0], pt[1]), "silicone", note="can stop, 5 mm wide (clears the gear tips by 0.67 mm), cut from the 1/16 in silicone sheet: place the can against it")
    gsrv = moved(micro_servo_local(), trsf_axes((-pvx, pvy, spl_tip), (-1, 0, 0), (0, 0, -1)))
    add("gripper_servo_SG90", "wrist", gsrv, "buy", mass=9.0)
    add("axle_R", "wrist", cyl(pvx, pvy, 1.75, pt[1] - 12.7, pt[1]), "buy", mass=1.6, note="#6-32x1/2 (kit), right-gear axle")

    # ---------------- fingers (right built, left mirrored) ----------------
    fz0, fz1 = p["finger_z"]
    cy = p["can_y"]
    rc = p["can_d"] / 2
    pts = [(pvx, pvy), (pvx + 9, pvy + 3), (rc + 4.5, 100.0), (rc + 4.5, 150.0)]
    arm = cyl(pvx, pvy, 5.0, fz0, fz1)
    for a, b in zip(pts[:-1], pts[1:]):
        arm = arm.union(bar(a, b, 5.0, fz0, fz1))
    pz0, pz1 = p["pad_z"]
    ha = math.radians(p["pad_half_angle"])
    ring = cyl(0, cy, rc + p["pad_t"], pz0, pz1).cut(cyl(0, cy, rc, pz0 - 1, pz1 + 1))
    wedge = cq.Workplane("XY").workplane(offset=pz0 - 1).polyline(
        [(0, cy), (200 * math.cos(ha), cy - 200 * math.sin(ha)), (200 * math.cos(ha), cy + 200 * math.sin(ha))]).close().extrude(pz1 - pz0 + 2)
    pad = ring.intersect(wedge)
    pad = pad.union(box(rc + 2, rc + 7, cy - 13, cy + 13, pz0, pz1))
    pad = pad.cut(cyl(0, cy, rc, pz0 - 1, pz1 + 1))
    # meshing involute gears: the right gear has a tooth on the line of centres (pointing at the
    # left gear), the left gear has a gap there (tooth offset half a pitch)
    pitch_deg = 360.0 / p["gear_z"]
    gear_R, _ = involute_gear(pvx, pvy, fz0, fz1, 180.0)
    gear_L, _ = involute_gear(-pvx, pvy, fz0, fz1, pitch_deg / 2)
    fR = arm.union(pad).union(gear_R).cut(cyl(pvx, pvy, TOL["run_bore"] / 2, fz0 - 1, fz1 + 1))
    fL = arm.union(pad).mirror("YZ").union(gear_L)
    for sx in (-1, 1):                                                                     # 2 pilots: horn screws into the gear
        fL = fL.cut(cyl(-pvx, pvy + sx * p["ghorn_screw_r"], TOL["servo_pilot"] / 2, fz0 + 1.5, fz1 + 1))
    add("finger_R", "finger_R", fR, "PETG", note="Involute gear (16T, m1, 20 deg, +0.1 profile shift, 0.2 mm backlash) + arm + can pad. Print "
        "flat. Runs on a #6-32 axle (3.9 mm bore). Line the pad with the 1/16 in (1.6 mm) silicone sheet: 32 x 40 mm.")
    add("finger_L", "finger_L", fL, "PETG", note="Mirror of finger_R (gear turned half a tooth so the two mesh). The SG90 round horn is "
        "screwed flat on its gear (2 servo-bag screws into 1.7 mm pilots, 5 mm from the centre); the spline goes into the horn.")
    hz0 = fz1 + p["ghorn_gap"]
    # bagged DOUBLE-ARM horn, arms cut to 7 mm from the centre (14 long, 5.5 wide); turns inside the 16 mm opening
    # arms front-to-back (along y): along x its end would clip the servo post beside the opening on the way in
    ghorn = box(-pvx - 2.75, -pvx + 2.75, pvy - 7, pvy + 7, hz0, hz0 + p["ghorn_disc"]).union(
        cyl(-pvx, pvy, p["ghorn_hub_r"], hz0 + p["ghorn_disc"], hz0 + p["ghorn_disc"] + p["ghorn_hub_h"]))
    add("gripper_horn", "finger_L", ghorn, "buy", mass=1.0, note="SG90 double-arm horn (in the bag), arms cut to 7 mm, screwed to the left gear")

    # ---------------- tolerance test coupon (print first; not part of the assembly) ----------------
    cp = box(0, 70, 0, 22, 0, 8)
    for i, (d, lbl) in enumerate([(TOL["n6_clear"], "6c"), (TOL["n6_pilot"], "6p"), (TOL["n8_clear"], "8c"),
                                  (TOL["n8_pilot"], "8p"), (TOL["rod_press"], "rod"), (TOL["lm_press"], "lm")]):
        cp = cp.cut(cyl(6 + i * 11.3, 11, d / 2, -1, 9))
    add("tolerance_coupon", "coupon", cp.translate((-35, -260, 0)), "PETG",
        note="Holes left to right: #6 clear 3.9, #6 pilot 2.9, #8 clear 4.6, #8 pilot 3.5, rod 6.0, LM6UU 12.15. "
             "Check each fit, then edit TOL in model.py.")

    # ---------------- can ----------------
    # Coke can: standing ring 50.8 mm -> body 66.2 mm (z 9..110) -> neck -> 54/55 mm top seam
    def cone(r1, r2, z0, z1):
        return cq.Workplane("XY").add(cq.Solid.makeCone(r1, r2, z1 - z0, cq.Vector(0, cy, z0), cq.Vector(0, 0, 1)))
    can = cone(25.4, 31.0, 0, 4).union(cone(31.0, rc, 4, 9)).union(cyl(0, cy, rc, 9, 110))
    can = can.union(cone(rc, 28.6, 110, 118)).union(cone(28.6, 27.6, 118, p["can_h"]))
    add("test_can", "can", can, "can", mass=15.0, note="standard empty 12 oz Coke can, ~15 g")
    return parts


# --------------------------------------------------------------------------------------
# Kinematics: servo commands -> group transforms
# --------------------------------------------------------------------------------------
def joints_from_commands(turn, lift, wrist, grip, wrist_range=180):
    psi = -(FW["TURN_START"] - turn)                          # deg about +Z (0 at START, -90 at TARGET)
    th = P["lift_theta0"] + (lift - FW["LIFT_DOWN"]) * P["lift_span"] / (FW["LIFT_UP"] - FW["LIFT_DOWN"])
    h = lift_h(th)
    phi = wrist * 180.0 / wrist_range * (wrist_range / 180.0)
    alpha = max(0.0, (FW["GRIP_CLOSED"] - grip) / (FW["GRIP_CLOSED"] - FW["GRIP_OPEN"]) * P["grip_open_angle"])
    return dict(psi=psi, theta=th, h=h, phi=phi, alpha=alpha)


def group_transforms(j):
    gz = P["grip_z"]
    _, lty, ltz = P["lift_servo_tip"]
    T_turret = rot((0, 0, 0), (0, 0, 1), j["psi"])
    T_crank = mul(T_turret, rot((0, lty, ltz), (1, 0, 0), j["theta"] - P["lift_theta0"]))
    T_lift = mul(T_turret, trans(0, 0, j["h"]))
    T_wrist = mul(T_lift, rot((0, 0, gz), (0, 1, 0), j["phi"]))
    T_fR = mul(T_wrist, rot((P["pivot_x"], P["pivot_y"], 0), (0, 0, 1), -j["alpha"]))
    T_fL = mul(T_wrist, rot((-P["pivot_x"], P["pivot_y"], 0), (0, 0, 1), j["alpha"]))
    I = gp_Trsf()
    return dict(fixed=I, turret=T_turret, crank=T_crank, lift=T_lift, wrist=T_wrist, finger_R=T_fR, finger_L=T_fL)


def sequence(step_samples=10):
    """The firmware run, then the return home (after the operator removes the can), as
    (label, commands, can_attached) samples. Steps named H-* run with the can removed."""
    S = dict(turn=FW["TURN_START"], lift=FW["LIFT_DOWN"], wrist=FW["WRIST_UP"], grip=FW["GRIP_OPEN"])
    # same order as firmware/concept_a/concept_a.ino (2026-12-01): turn before the flip; raise before opening fully
    steps = [("GRIP", "grip", FW["GRIP_CLOSED"], True), ("LIFT", "lift", FW["LIFT_UP"], True),
             ("TURN", "turn", FW["TURN_TARGET"], True), ("FLIP", "wrist", FW["WRIST_FLIP"], True),
             ("LOWER", "lift", FW["LIFT_DOWN"], True), ("RELEASE", "grip", FW["GRIP_RELEASE"], False),
             ("RAISE", "lift", FW["LIFT_UP"], False), ("OPEN", "grip", FW["GRIP_OPEN"], False),
             ("H-CLOSE", "grip", FW["GRIP_CLOSED"], False), ("H-WRIST", "wrist", FW["WRIST_UP"], False),
             ("H-LOWER", "lift", FW["LIFT_DOWN"], False), ("H-TURN", "turn", FW["TURN_START"], False),
             ("H-OPEN", "grip", FW["GRIP_OPEN"], False)]
    ease = lambda s: s ** 3 * (10 - 15 * s + 6 * s * s)
    out = [("HOME", dict(S), False)]
    for label, joint, target, attached in steps:
        start = S[joint]
        for i in range(1, step_samples + 1):
            S[joint] = start + (target - start) * ease(i / step_samples)
            out.append((label, dict(S), attached if label != "GRIP" else i == step_samples))
    return out
