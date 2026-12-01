"""Build web/concepts.html: the four concepts animated side by side.

    python3 personal/backend/tools/build_concepts_viewer.py

Embeds web/data/mechanism.json (Concept D geometry) into web/concepts_template.html.
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
mech = json.load(open(os.path.join(ROOT, "web/data/mechanism.json")))
c = open(os.path.join(ROOT, "web/concepts_template.html")).read()
c = c.replace("__MECH__", json.dumps(mech, separators=(",", ":")))
open(os.path.join(ROOT, "web/concepts.html"), "w").write(c)
print(f"web/concepts.html: {len(c) // 1024} KB")
