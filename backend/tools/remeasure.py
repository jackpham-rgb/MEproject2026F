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
]
ROWS = [
    # id, section, what, how, cad/typical, lo, hi, kind, if outside
    ("S1", "SG90 single-arm horn (left finger v4)", "Hub outside Ø", "Big jaws across the round hub (the part the spline goes into)",
     7.0, 6.0, 8.0, "num", "Any value is fine: the pocket is drawn to your number"),
    ("S2", "SG90 single-arm horn (left finger v4)", "Total height: hub top to arm underside", "Lay it flat, arm down; jaws over the hub top",
     4.0, 3.0, 5.5, "num", "Decides how deep the pocket and how long the spline grip"),
    ("S3", "SG90 single-arm horn (left finger v4)", "Arm thickness", "Jaws across the flat arm, halfway along", 1.5, 1.0, 2.5, "num",
     "Pocket depth"),
    ("S4", "SG90 single-arm horn (left finger v4)", "Arm width next to the hub", "Jaws across the arm right where it leaves the hub",
     5.5, 4.0, 7.0, "num", "Over 6: the finger's arm gets widened more"),
    ("S5", "SG90 single-arm horn (left finger v4)", "Arm width at the tip", "Jaws across the rounded end", 4.0, 2.5, 5.5, "num", "Pocket shape"),
    ("S6", "SG90 single-arm horn (left finger v4)", "Hub centre -> arm tip", "From the middle of the hub (the screw hole) to the very end of the arm",
     15.0, 10.0, 22.0, "num", "Longer than ~16: I make the pocket shorter and you trim the tip"),
    ("R12", "MG90S lift horn (picks the lift link)", "Single-arm horn: centre -> LAST hole", "Spline centre to the centre of the outermost hole",
     14.0, 13.5, 14.5, "num", "13 -> link with 1 notch (LIFT_UP 102), 14 -> 2 notches (98), 15 -> 3 notches (94)"),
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
    elif rid == "R12":
        ax.add_patch(Polygon([(-3.8, -3), (17, -2), (17, 2), (-3.8, 3)], closed=True, fc=HORN, ec=INK, lw=1.2))
        ax.add_patch(Circle((0, 0), 3.8, fc=HORN, ec=INK, lw=1.2))
        ax.add_patch(Circle((0, 0), 1.2, fc="white", ec=INK))
        for x in (6, 8, 10, 12, 14):
            ax.add_patch(Circle((x, 0), 0.7, fc="white", ec=INK, lw=0.8))
        ax.add_patch(Circle((14, 0), 1.3, fc="none", ec=RED, lw=1.5))
        dim(ax, (0, -5.5), (14, -5.5), "14.0", off=(0, -2))
        ax.text(7, 5.5, "single-arm horn (MG90S bag)", fontsize=7, ha="center")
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
    json.dump(dict(rows=rows, title="Last measurements: the SG90 single-arm horn + R12",
                   done=[dict(id=a, what=b, value=c) for a, b, c in ROWS_DONE],
                   note="Everything else is measured. S1-S6: the SG90 single-arm horn, for left finger v4 (horn along the finger's arm, "
                        "no cutting). R12: the MG90S lift horn's last hole, which picks the lift link."),
              open(os.path.join(ROOT, "viewer", "data", "remeasure.json"), "w"), indent=1, ensure_ascii=False)
    print(f"wrote viewer/data/remeasure.json + {len(rows)} pictures")


if __name__ == "__main__":
    main()
