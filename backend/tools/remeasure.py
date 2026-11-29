"""Step R of the 3D guide: the NEW measurements the old-base fix depends on, before printing reprint_g / h.

    python3.13 backend/tools/remeasure.py  ->  viewer/data/remeasure.json + viewer/data/remeasure/R*.png

Only what was never measured (round 1 on 23 Nov covered the bearing, rods, LM6UU, the gauge and the printed holes):
the MG996R horn, the height stack on the old base (decides the spacer's thickness), the turret plate's hub and holes,
and the crank horn's last hole (decides the new lift link). Each row: CAD value, OK range, what to do if outside.
"""
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Circle, Rectangle, Polygon, FancyArrowPatch, Arc  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "viewer", "data", "remeasure")
RED, INK, PART, HORN, METAL, BASE = "#d00000", "#14181d", "#6b93db", "#f2f2f2", "#9aa3ad", "#c9d6ea"

ROWS_DONE = [   # 2026-11-28 / 29: measured, applied (kept for the record, not shown as inputs)
    ("R1", "MG996R horn hole spacing", "16.0"), ("R3", "MG996R horn top boss", "0 (flat)"), ("R4", "MG996R horn Ø", "20.75"),
    ("R5", "bearing top -> spline / horn top", "7.2 / 7.6"), ("R9", "turret hub inside", "spacer fits"),
    ("R11", "turret seat above the bearing", "1.94"), ("R10", "hub recess depth", "7.33"),
    ("S1-S6", "SG90 single-arm horn: hub Ø / height / arm / width hub / width tip / length", "7.0 / 3.9 / 1.4 / 5.3 / 4.24 / 16.15"),
]
ROWS = [
    # id, section, what, how, cad/typical, lo, hi, kind, if outside  (kind "num" in mm or deg; "yesno": first option is OK)
    ("R12", "Lift: picks the lift link (CA-303 / 304 / 305)", "MG90S lift horn: centre -> the hole the link uses",
     "Horn off the servo. Spline centre (the screw hole) to the centre of the hole the link pin goes in",
     14.0, 12.5, 15.5, "num", "Below 12.5 or above 15.5: tell me, I draw a link for it. 13 -> CA-303 (LIFT_UP 102), 14 -> CA-304 (98), 15 -> CA-305 (94)"),
    ("L1", "Lift: why the servo got hot", "Carriage slides by hand, link OFF",
     "Unhook the link. Push the carriage up and down the rods with one finger, bottom to top cap",
     ["slides freely", "sticks / binds"], None, None, "yesno",
     "Binds: the rods aren't parallel or the LM6UU bearings are tight. Loosen the top cap screws, slide it again, retighten; sand a tight bore"),
    ("L2", "Lift: why the servo got hot", "Free travel, link OFF",
     "Carriage at the very bottom, then pushed up to touch the top cap: how far it moved (mark the rod, measure the mark)",
     16.0, 16.0, 40.0, "num", "Under 16: the lift (about 15 mm) runs into the cap or the bottom. Tell me the number"),
    ("L3", "Lift: why the servo got hot", "Horn angle at the bottom (servo at 30°)",
     "lift_test: type a (holds at 30), carriage at the bottom, link ON. Phone level app on the horn arm: degrees below horizontal",
     34.0, 25.0, 45.0, "num", "Pull the horn off, turn it one spline tooth (about 18°: the MG90S spline has 20 teeth) toward 34°, press it back on"),
    ("L4", "Lift: why the servo got hot", "Servo temperature after 3 sweeps",
     "lift_test: f to find the top, U, then s (3 slow sweeps). Touch the servo case right after",
     ["warm or cool", "too hot to hold"], None, None, "yesno",
     "Too hot: it's still pushing on an end. Run b and f again and stop 2-3° earlier; send me R12 + L2 + L3"),
]


def fig():
    f, ax = plt.subplots(figsize=(3.6, 2.6), dpi=150)
    ax.set_aspect("equal")
    ax.axis("off")
    return f, ax


def dim(ax, p0, p1, text, off=(0, 0), both=True):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="<|-|>" if both else "-|>", mutation_scale=9, color=RED, lw=1.6))
    ax.text((p0[0] + p1[0]) / 2 + off[0], (p0[1] + p1[1]) / 2 + off[1], text, color=RED, fontsize=8.5, ha="center", va="center",
            fontweight="bold", bbox=dict(fc="white", ec="none", pad=0.6))


def horn_top(ax, r=12.5, trim=None, boss=False):
    ax.add_patch(Circle((0, 0), r, fc=HORN, ec=INK, lw=1.2))
    if trim:
        ax.add_patch(Circle((0, 0), trim, fc="none", ec=RED, lw=1.2, ls="--"))
    for k in range(4):
        for rr in (5.5, 8.0, 10.5):
            import math
            a = math.radians(45 + 90 * k)
            ax.add_patch(Circle((rr * math.cos(a), rr * math.sin(a)), 0.8, fc="white", ec=INK, lw=0.8))
    ax.add_patch(Circle((0, 0), 3.0 if not boss else 4.0, fc="#dddddd" if boss else "white", ec=INK, lw=1))
    ax.add_patch(Circle((0, 0), 1.3, fc="white", ec=INK, lw=0.8))


def stack(ax, horn=True):
    """Section through the old base at the centre: base top, bearing, servo blocks, servo, spline, horn."""
    ax.add_patch(Rectangle((-40, 44), 80, 8, fc="none", ec="none"))
    ax.add_patch(Rectangle((-40, 49), 16.5, 3, fc=BASE, ec=INK, lw=1))                    # base top (left)
    ax.add_patch(Rectangle((23.5, 49), 16.5, 3, fc=BASE, ec=INK, lw=1))
    for s in (-1, 1):
        ax.add_patch(Rectangle((s * 17.5 - (6 if s > 0 else 0), 45), 6, 7, fc=METAL, ec=INK, lw=1))   # bearing rings (section)
        x0 = 10.7 if s > 0 else -20.7
        ax.add_patch(Rectangle((x0, 31), 10, 13, fc=BASE, ec=INK, lw=1, hatch="///"))            # servo blocks
    ax.text(15.7, 37, "servo\nblock", fontsize=6, ha="center", va="center")
    ax.add_patch(Rectangle((-10, 20), 20, 20.2, fc="#2b2f35", ec=INK, lw=1))                   # MG996R case top
    ax.add_patch(Rectangle((-3, 40.2), 6, 4.8, fc="#555", ec=INK, lw=1))                       # spline
    if horn:
        ax.add_patch(Rectangle((-10.4, 45), 20.8, 3, fc=HORN, ec=INK, lw=1.2))
        ax.add_patch(Rectangle((-5, 42), 10, 3, fc=HORN, ec=INK, lw=1.2))
    ax.plot([-40, 40], [52, 52], color=INK, lw=0.6, ls=":")
    ax.text(-39, 53.2, "bearing / base top face", fontsize=6.5, ha="left")
    ax.set_xlim(-42, 42)
    ax.set_ylim(17, 60)


def sh(ax):
    """SG90 single-arm horn from above: round hub + tapered arm with holes."""
    ax.add_patch(Polygon([(2.5, -2.75), (14.2, -2.0), (14.2, 2.0), (2.5, 2.75)], closed=True, fc=HORN, ec=INK, lw=1.2))
    ax.add_patch(Circle((14.2, 0), 2.0, fc=HORN, ec=INK, lw=1.2))
    ax.add_patch(Circle((0, 0), 3.5, fc=HORN, ec=INK, lw=1.2))
    ax.add_patch(Circle((0, 0), 1.0, fc="white", ec=INK))
    for x in (6, 8.5, 11, 13.5):
        ax.add_patch(Circle((x, 0), 0.6, fc="white", ec=INK, lw=0.7))


def draw(rid):
    f, ax = fig()
    if rid == "R1":
        horn_top(ax)
        dim(ax, (-5.66, -5.66), (5.66, 5.66), "16.0", off=(-3.5, 2.5))
        ax.set_xlim(-15, 15); ax.set_ylim(-14, 14)
    elif rid == "R2":
        horn_top(ax)
        ax.add_patch(Circle((5.66, 5.66), 1.6, fc="none", ec=RED, lw=1.6))
        ax.text(9.5, 10.5, "Ø ~1.8", color=RED, fontsize=8.5, fontweight="bold")
        ax.set_xlim(-15, 15); ax.set_ylim(-14, 14)
    elif rid == "R3":
        ax.add_patch(Rectangle((-12.5, 0), 25, 3, fc=HORN, ec=INK, lw=1.2))
        ax.add_patch(Rectangle((-5, -3), 10, 3, fc=HORN, ec=INK, lw=1.2))
        ax.add_patch(Rectangle((-3.5, 3), 7, 1.5, fc="#dddddd", ec=INK, lw=1, ls="--"))
        dim(ax, (-3.5, 6.2), (3.5, 6.2), "boss Ø (≤ 7)", off=(0, 2))
        ax.text(0, -5.5, "side view: servo side down", fontsize=7, ha="center")
        ax.set_xlim(-15, 15); ax.set_ylim(-8, 11)
    elif rid == "R4":
        horn_top(ax, trim=10.5)
        dim(ax, (-10.5, -11.6), (10.5, -11.6), "≤ 21.0", off=(0, -2))
        ax.text(0, 13.3, "cut along the dashed line", fontsize=7, ha="center", color=RED)
        ax.set_xlim(-15, 15); ax.set_ylim(-15, 15)
    elif rid == "R5":
        stack(ax, horn=False)
        dim(ax, (0, 52), (0, 45), "D1 ≈ 7.0", off=(9, 0))
    elif rid == "R6":
        stack(ax)
        dim(ax, (0, 52), (0, 48), "D2 ≈ 4.0", off=(9, 0))
        ax.text(0, 57.5, "spacer = D2 + 1.0", color=RED, fontsize=8, ha="center", fontweight="bold")
    elif rid == "R7":
        stack(ax)
        dim(ax, (9.5, 52), (9.5, 45), "D3 ≈ 7.0", off=(-9, 0))
        ax.annotate("block top: 8.0 down", (15.7, 44), (25, 26), fontsize=6.5, color=RED, arrowprops=dict(arrowstyle="->", color=RED))
    elif rid == "R8":
        stack(ax)
        ax.add_patch(Arc((0, 46.5), 28, 9, theta1=200, theta2=340, color=RED, lw=1.8))
        ax.add_patch(FancyArrowPatch((11, 43.2), (13.5, 44.8), arrowstyle="-|>", mutation_scale=9, color=RED, lw=1.6))
        ax.text(0, 57.5, "turn 180° each way: no contact", color=RED, fontsize=8, ha="center", fontweight="bold")
    elif rid == "R9":
        ax.add_patch(Rectangle((-20, 0), 40, 6, fc=PART, ec=INK, lw=1.2))
        ax.add_patch(Rectangle((-17.5, -6.4), 4, 6.4, fc=PART, ec=INK, lw=1.2))
        ax.add_patch(Rectangle((13.5, -6.4), 4, 6.4, fc=PART, ec=INK, lw=1.2))
        ax.add_patch(Rectangle((-12.4, -5), 24.8, 5, fc="#bfe3c4", ec=INK, lw=1, ls="--"))
        ax.text(0, -2.5, "spacer Ø24.8 goes here", fontsize=6.5, ha="center")
        dim(ax, (-13.5, -8.5), (13.5, -8.5), "hub inside ≈ 26.0", off=(0, -2.2))
        ax.text(0, 8, "turret plate, upside down (section)", fontsize=7, ha="center")
        ax.set_xlim(-22, 22); ax.set_ylim(-13, 11)
    elif rid == "R10":
        ax.add_patch(Circle((0, 0), 16, fc=PART, ec=INK, lw=1.2))
        ax.add_patch(Circle((0, 0), 13.5, fc="#5a83c9", ec=INK, lw=0.8))
        for x, y in ((5.66, 5.66), (-5.66, 5.66), (-5.66, -5.66), (5.66, -5.66)):
            ax.add_patch(Circle((x, y), 0.9, fc="white", ec=INK))
        dim(ax, (-5.66, -5.66), (5.66, 5.66), "16.0", off=(-3.5, 2.5))
        ax.text(0, -15, "turret plate, from below", fontsize=6.5, ha="center", color="white")
        ax.set_xlim(-18, 18); ax.set_ylim(-17, 17)
    elif rid == "R11":
        ax.add_patch(Rectangle((-20, 0), 40, 6, fc=PART, ec=INK, lw=1.2))
        ax.add_patch(Rectangle((4.8, 0), 1.7, 6, fc="white", ec=INK, lw=0.8))
        dim(ax, (9, 0), (9, 6), "≈ 6.0", off=(5, 0))
        ax.text(0, 8.5, "plate section at a screw hole", fontsize=7, ha="center")
        ax.set_xlim(-22, 22); ax.set_ylim(-4, 11)
    elif rid in ("S1", "S4", "S5", "S6"):
        sh(ax)
        if rid == "S1":
            dim(ax, (-3.5, -6.0), (3.5, -6.0), "hub Ø (S1)", off=(0, -2.2))
        elif rid == "S4":
            dim(ax, (4.6, -2.75), (4.6, 2.75), "width at hub (S4)", off=(0, 5.0))
        elif rid == "S5":
            dim(ax, (14.2, -2.0), (14.2, 2.0), "width at tip (S5)", off=(0, 4.2))
        else:
            dim(ax, (0, -6.5), (15.0, -6.5), "centre -> tip (S6)", off=(0, -2.2))
        ax.text(7, 6.8, "SG90 single-arm horn, from above", fontsize=7, ha="center")
        ax.set_xlim(-6, 18); ax.set_ylim(-11, 9)
    elif rid in ("S2", "S3"):
        ax.add_patch(Rectangle((-3.5, 0), 7, 4.0, fc=HORN, ec=INK, lw=1.2))              # hub
        ax.add_patch(Polygon([(3.5, 0), (15, 0), (15, 1.5), (3.5, 1.5)], closed=True, fc=HORN, ec=INK, lw=1.2))
        ax.add_patch(Rectangle((-1.3, 0), 2.6, 4.0, fc="white", ec=INK, lw=0.6, ls="--"))   # spline hole
        if rid == "S2":
            dim(ax, (-5.2, 0), (-5.2, 4.0), "total (S2)", off=(-3.6, 0))
        else:
            dim(ax, (11, 0), (11, 1.5), "arm (S3)", off=(3.5, 1.6))
        ax.text(6, 6.2, "side view, lying arm-down", fontsize=7, ha="center")
        ax.set_xlim(-11, 18); ax.set_ylim(-2, 8)
    elif rid in ("L1", "L2"):
        for x in (-6, 6):
            ax.add_patch(Rectangle((x - 0.6, 0), 1.2, 40, fc=METAL, ec=INK, lw=0.8))
        ax.add_patch(Rectangle((-10, 40), 20, 4, fc=PART, ec=INK, lw=1.2))
        ax.text(0, 45.5, "top cap", fontsize=9.5, ha="center")
        ax.add_patch(Rectangle((-9, 8), 18, 7, fc="#e8891c", ec=INK, lw=1.2))
        ax.text(0, 10.5, "carriage", fontsize=9.5, ha="center")
        if rid == "L1":
            ax.add_patch(FancyArrowPatch((12, 10), (12, 30), arrowstyle="<|-|>", mutation_scale=10, color=RED, lw=1.6))
            ax.text(13.5, 20, "by hand:\nsmooth?", color=RED, fontsize=9.5, va="center")
        else:
            ax.add_patch(Rectangle((-9, 33), 18, 7, fc="none", ec="#e8891c", lw=1.2, ls="--"))
            dim(ax, (-12, 8), (-12, 33), "L2", off=(-5, 0))
        ax.text(0, 2, "link unhooked", fontsize=9.5, ha="center", color=RED)
        ax.set_xlim(-30, 30); ax.set_ylim(-3, 49)
    elif rid == "L3":
        import math as _m
        ax.add_patch(Circle((0, 0), 5, fc="#22346e", ec=INK))
        t = _m.radians(-34)
        ax.plot([0, 14 * _m.cos(t)], [0, 14 * _m.sin(t)], color=INK, lw=7, solid_capstyle="round")
        ax.plot([0, 14 * _m.cos(t)], [0, 14 * _m.sin(t)], color=HORN, lw=5, solid_capstyle="round")
        ax.add_patch(Circle((0, 0), 2.5, fc=HORN, ec=INK))
        ax.plot([0, 18], [0, 0], color=INK, lw=0.8, ls="--")
        ax.add_patch(Arc((0, 0), 26, 26, theta1=-34, theta2=0, color=RED, lw=1.6))
        ax.text(14.5, -4.5, "≈ 34°", color=RED, fontsize=9, fontweight="bold")
        ax.plot([14 * _m.cos(t), 20], [14 * _m.sin(t), 4], color=METAL, lw=3)
        ax.text(20, 5.5, "link to carriage", fontsize=9.5, ha="center")
        ax.text(0, 9, "lift servo at 30°, carriage at the bottom", fontsize=9.5, ha="center")
        ax.set_xlim(-8, 26); ax.set_ylim(-14, 12)
    elif rid == "L4":
        ax.add_patch(Rectangle((-8, -5), 16, 10, fc="#22346e", ec=INK))
        ax.text(0, 0, "MG90S", color="white", fontsize=8, ha="center", va="center")
        ax.text(0, 8, "after 3 sweeps: touch it", fontsize=9.5, ha="center", color=RED)
        ax.text(0, -9, "warm = OK · too hot to hold = stalling", fontsize=9.5, ha="center")
        ax.set_xlim(-16, 16); ax.set_ylim(-12, 11)
    elif rid == "R12":
        ax.add_patch(Polygon([(-3.8, -3), (17, -2), (17, 2), (-3.8, 3)], closed=True, fc=HORN, ec=INK, lw=1.2))
        ax.add_patch(Circle((0, 0), 3.8, fc=HORN, ec=INK, lw=1.2))
        ax.add_patch(Circle((0, 0), 1.2, fc="white", ec=INK))
        for x in (6, 8, 10, 12, 14):
            ax.add_patch(Circle((x, 0), 0.7, fc="white", ec=INK, lw=0.8))
        ax.add_patch(Circle((14, 0), 1.3, fc="none", ec=RED, lw=1.5))
        dim(ax, (0, -5.5), (14, -5.5), "R12: centre -> the hole you use", off=(0, -2))
        ax.text(7, 5.5, "MG90S lift horn (any shape: measure the hole the link pins in)", fontsize=7, ha="center")
        ax.set_xlim(-6, 19); ax.set_ylim(-10, 8)
    f.tight_layout(pad=0.2)
    f.savefig(os.path.join(OUT, rid + ".png"), facecolor="white")
    plt.close(f)


def main():
    os.makedirs(OUT, exist_ok=True)
    rows = []
    for rid, sec, what, how, cad, lo, hi, kind, fix in ROWS:
        draw(rid)
        rows.append(dict(id=rid, sec=sec, what=what, how=how, cad=cad, lo=lo, hi=hi, kind=kind, fix=fix))
    json.dump(dict(rows=rows, title="Last measurements: the lift (R12 + 4 checks)",
                   done=[dict(id=a, what=b, value=c) for a, b, c in ROWS_DONE],
                   note="Everything else is measured (the claw and turret are in reprint_q). Only the lift is left: R12 picks which of the "
                        "3 printed lift links to use, L1-L4 find why the lift servo got hot. Do L1 and L2 with the link unhooked."),
              open(os.path.join(ROOT, "viewer", "data", "remeasure.json"), "w"), indent=1, ensure_ascii=False)
    print(f"wrote viewer/data/remeasure.json + {len(rows)} pictures")


if __name__ == "__main__":
    main()
