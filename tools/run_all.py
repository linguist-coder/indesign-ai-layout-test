"""The 15 runs: fix the materials, draw the order, then run. Stops when a run cannot start; run again to continue."""
import hashlib
import json
import random
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / "runs" / "test_plan.json"
FIXED = [*sorted((ROOT / "materials").glob("*.md")), *sorted((ROOT / "data").glob("*.json")), *sorted((ROOT / "tools").glob("*.jsx")),
         *[ROOT / "tools" / f"{n}.py" for n in ("run", "server", "guard", "indesign", "score")],
         *[ROOT / "build" / f"{n}.indd" for n in ("blank", "template", "template_sample")]]


def hashes():
    return {p.relative_to(ROOT).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in FIXED}


if not PLAN.exists():
    order = [f"{c}{n}" for c in "ABCDE" for n in (1, 2, 3)]
    random.SystemRandom().shuffle(order)
    PLAN.write_text(json.dumps({"drawn": time.strftime("%Y-%m-%d %H:%M"), "order": order, "sha256": hashes()}, indent=1), encoding="utf-8")
plan = json.loads(PLAN.read_text(encoding="utf-8"))
print("order:", " ".join(plan["order"]), flush=True)
if "--draw" in sys.argv:
    sys.exit()
if plan["sha256"] != hashes():
    sys.exit("The materials changed after the draw.")
for name in plan["order"]:
    out = ROOT / "runs" / f"test_{name}"
    if out.exists():
        continue
    if subprocess.run([sys.executable, str(ROOT / "tools" / "run.py"), name[0], "test", str(out)]).returncode:
        sys.exit(f"stopped at {name}")
