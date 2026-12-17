"""Render a document's pages to PNG: python tools/look.py build/reference.indd out_prefix [dpi]"""
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import indesign  # noqa: E402

src, prefix, dpi = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), int(sys.argv[3]) if len(sys.argv) > 3 else 80
copy = prefix.with_name(prefix.name + "_work.indd")
shutil.copy2(src, copy)
doc = {"doc_path": copy.as_posix()}
doc["doc_id"] = indesign.call("session.jsx", "openCopy", **doc)["doc_id"]
try:
    for p in indesign.call("session.jsx", "readState", **doc)["pages"]:
        indesign.call("session.jsx", "viewPage", page=p["name"], png=f"{prefix.as_posix()}_p{p['name']}.png", dpi=dpi, **doc)
        print(p["name"], p["side"], p["margins"], [(i["type"], i["bounds"], i["overset"]) for i in p["items"]][:4])
finally:
    indesign.call("session.jsx", "closeCopy", save=False, **doc)
    copy.unlink()
