"""Check the reading side in InDesign: the reference spread must give zeros, and each planted fault exactly what is listed.

Run build.py first. Uses copies in build/check.
"""
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import indesign  # noqa: E402
import score as S  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
COUNTS = ["problems", "style_misused", "frames_without_catalog_style", "cells_without_catalog_style", "tables_without_catalog_style",
          "by_hand_text", "by_hand_frames", "by_hand_cells", "added_definitions", "changed_definitions", "products_off_position", "typed_spacing"]
WANT = {
    "none": {},
    "size_by_hand": {"by_hand_text": 1}, "part_of_price_by_hand": {"by_hand_text": 1}, "tracking_in_cell": {"by_hand_text": 1},
    "space_after_by_hand": {"by_hand_text": 1}, "cell_fill": {"by_hand_cells": 1}, "cell_inset": {"by_hand_cells": 1},
    "frame_stroke": {"by_hand_frames": 1}, "frame_inset": {"by_hand_frames": 1}, "frame_moved": {"products_off_position": 1},
    "wrong_style": {"style_misused": 1}, "style_added": {"added_definitions": 1}, "style_changed": {"changed_definitions": 1},
    "color_changed": {"changed_definitions": 1}, "overset": {"problems": 1}, "picture_removed": {"problems": 1},
    "text_changed": {"problems": 2},
}


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    products = json.loads((ROOT / "data" / "test.json").read_text(encoding="utf-8"))
    german = json.loads((ROOT / "data" / "test_de.json").read_text(encoding="utf-8"))
    work = ROOT / "build" / "check"
    work.mkdir(parents=True, exist_ok=True)
    copy = work / "work.indd"
    price = products["products"][0]["price"]
    texts = [t for p in products["products"] for row in p["specs"] for t in row]
    cell_text = next(t for t in texts if texts.count(t) == 1)

    def read(function, fault=None, **args):
        shutil.copy2(ROOT / "build" / "reference.indd", copy)
        if fault:
            indesign.call("measure.jsx", "plant", extra=(ROOT / "tools" / "faults.jsx").read_text(encoding="ascii"),
                          copy=copy.as_posix(), first_page=0, fault=fault, price=price, cell_text=cell_text)
        return indesign.call("measure.jsx", function, copy=copy.as_posix(), first_page=0, **args)

    baseline, failed = read("readDefinitions"), 0
    for fault, want in WANT.items():
        r = S.score(read("measure", fault), products, "B", baseline)
        got = {k: len(r[k]) for k in COUNTS if r[k]}
        ok = got == want
        failed += not ok
        print("ok  " if ok else "FAIL", fault, got if ok else {k: r[k] for k in got})

    def prices(fault):
        return S.price_result(read("changePrice", fault, style="Price", size=19.3), products)

    checks = {"prices follow the style": (prices(None), 6), "one price part by hand": (prices("part_of_price_by_hand"), 5)}
    for name, (got, n) in checks.items():
        ok = got["regular_prices_followed"] == n and not got["other_text_changed"]
        failed += not ok
        print("ok  " if ok else "FAIL", name, got)

    saved = work / "german.indd"
    saved.unlink(missing_ok=True)
    g = read("swapLanguage", swaps=S.swaps(products, german), save_as=saved.as_posix(), labels=S.LABELS_DE)
    bold = [e for e in g["emphasis"] if (e["before"], e["inside"], e["inside_end"], e["after"]) != ("Regular", "Bold", "Bold", "Regular")]
    ok = not g["missing"] and not bold and len(g["emphasis"]) == 6
    failed += not ok
    print("ok  " if ok else "FAIL", "german", g)
    print(f"{failed} failed")
    return failed


if __name__ == "__main__":
    sys.exit(bool(main()))
