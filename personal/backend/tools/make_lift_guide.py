"""3D guide tab "Lift test": only the lift column, cut out of the full build guide (web/data/final.json).

    python3 personal/backend/tools/make_lift_guide.py  ->  web/data/lift.json   (open web/assembly.html?data=lift)

Keeps final.json's steps 5-7 and 9-11 (bearings, link, servo, spine on the plate, rods, top cap) and moves the crank
(step 8) to the END, so the horn goes on with the carriage resting at the bottom on the rods. Crank text updated for
the measured 17.4 mm horn hole: horn ~20° below horizontal at the bottom, 10 mm lift (~34° of servo swing).
Only the meshes, screws and glue those steps show are written (about a third of final.json).
Run make_final_guide.py first if final.json changes.
"""
import copy
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
SRC = os.path.join(ROOT, "web", "data", "final.json")
OUT = os.path.join(ROOT, "web", "data", "lift.json")
CRANK = {"lift_crank", "screw_16", "screw_17"}

CRANK_TEXT = dict(
    title="Crank last: horn on the link, then on the lift servo (17.4 mm hole, ~20°)",
    note="Link's free end onto the horn's 17.4 mm hole FIRST, then (carriage resting at the bottom) press the horn onto the "
         "spline ~20° below horizontal + centre screw",
    fit="<b>The link must turn on the crank screw</b> (open the link's small hole to 3/32″ so the screw bites the horn only). "
        "With your 17.4 mm hole: horn <b>~20° below horizontal</b> at the bottom (CA-304; CA-303 16°, CA-305 24°), the link "
        "nearly vertical (3–8° lean). <b>10 mm of lift ≈ 34° of servo swing.</b> The knee locks at ~51° below: never set the "
        "horn lower than the nearest tooth to 20° (the spline moves in 18° steps: if unsure, one tooth higher).",
    how="1) Carriage resting at the bottom on the rods, a tape mark on a rod 10 mm above the carriage's top edge. "
        "2) A servo-bag screw through the link's small hole into the horn's <b>17.4 mm hole</b>. "
        "3) Press the horn onto the spline at the tooth nearest <b>20° below horizontal</b>, then the centre screw. "
        "4) Control panel, Lift card: −1 until the carriage just sits on the bottom with the link slack, +1, <b>Save → Down</b>; "
        "+1/+5 up to the tape, <b>Save → Up</b> (expect ~34° above Down). 5) Go to Down / Up 3×, then touch the servo: warm is OK, "
        "too hot = ALL LIMP. Record it on the lift test page (web/lift_test.html).",
)


def main():
    d = json.load(open(SRC))
    by_n = {s["n"]: s for s in d["steps"]}
    keep = [copy.deepcopy(by_n[n]) for n in (5, 6, 7, 9, 10, 11)]
    for s in keep[3:]:                                            # the crank isn't on yet in steps 9-11
        s["show"] = [x for x in s["show"] if x not in CRANK]
        s["new"] = [x for x in s["new"] if x not in CRANK]
        s["screws"] = [x for x in s["screws"] if x not in CRANK]
    crank = copy.deepcopy(by_n[8])
    crank.update(CRANK_TEXT)
    crank["badge"] = ["MG90S lift", "60 → carriage resting at the bottom, horn ~20° below horizontal (bigger numbers lift; 10 mm ≈ 94)"]
    crank["show"] = sorted(set(by_n[11]["show"]) | {"lift_crank", "screw_16", "screw_17"})
    crank["level"] = "try"
    keep.append(crank)
    for i, s in enumerate(keep, 1):
        s["n"] = i
    keep[1]["note"] = keep[1].get("note", "") + " · a nylon washer under the screw head stops the link rocking"
    used = set()
    for s in keep:
        used |= set(s["show"]) | set(s["new"]) | set(s["screws"]) | set(s.get("glue", []))
    out = {k: v for k, v in d.items() if k not in ("meshes", "screws", "glue", "steps", "motion", "final")}
    out["meshes"] = [m for m in d["meshes"] if m["owner"] in used]
    out["screws"] = [s for s in d["screws"] if s["name"] in used]
    out["glue"] = [g for g in d["glue"] if g["name"] in used]
    out["steps"] = keep
    out["printed"] = [p for p in d["printed"] if p in used]
    out["lift"] = True
    out["names"] = {**d["names"], "lift_crank": "Single-arm horn, link in the 17.4 mm hole"}
    out["title"] = "Lift test: the lift column only"
    json.dump(out, open(OUT, "w"), separators=(",", ":"))
    print(f"wrote {os.path.relpath(OUT, ROOT)}: {len(keep)} steps, {len(out['meshes'])} meshes "
          f"({os.path.getsize(OUT) / 1e6:.1f} MB vs {os.path.getsize(SRC) / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
