"""Build the documents. With no names, all of them: python tools/build.py [template_revised ...]"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import indesign  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
jobs = sys.argv[1:] or ["blank", "template", "template_sample", "template_revised", "reference", "reference_practice"]
data = {n: json.loads((ROOT / "data" / f"{n}.json").read_text(encoding="utf-8")) for n in ("sample", "practice", "test")}
(ROOT / "build").mkdir(exist_ok=True)
for row in indesign.call("build.jsx", "buildAll", jobs=jobs, out=(ROOT / "build").as_posix(), images=(ROOT / "images").as_posix(), **data):
    print(row)
