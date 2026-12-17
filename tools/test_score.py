"""Check score.py without InDesign: a clean spread must give zeros, and each planted fault must be counted.

This covers the scoring only. Reading the document is checked in InDesign with check_reader.py.
"""
import copy
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import score as S  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
DATA = {n: json.loads((ROOT / "data" / f"{n}.json").read_text(encoding="utf-8")) for n in ("test", "test_de", "practice")}
DEFS = {k: {} for k in ("paragraph", "character", "object", "table", "cell", "swatch")}
DEFS["paragraph"]["Price"] = {"pointSize": 14}


def para(text, style, runs=None):
    return {"text": text + "\r", "style": style, "frames": [], "overrides": None,
            "runs": runs or [{"text": text, "fontStyle": "Regular", "character_style": "[None]"}]}


def spread(products):
    """What measure() should return for a spread laid out with the styles only."""
    m, n = {"frames": [], "stories": [], "definitions": copy.deepcopy(DEFS), "pages": 2}, [0]

    def frame(page, bounds, style, paras=(), tables=(), link=None):
        n[0] += 1
        m["frames"].append({"id": n[0], "type": "Rectangle" if link else "TextFrame", "page": page, "bounds": bounds, "object_style": style,
                            "visible": True, "anchored": None, "link": link, "graphic_bounds": None, "story": None if link else n[0] + 1000, "overrides": []})
        if not link:
            m["stories"].append({"id": n[0] + 1000, "frames": [n[0]], "overset": False, "paragraphs": list(paras), "tables": list(tables)})

    frame(0, [15, 15, 27, 195], "Section Title Frame", [para(products["title"], "Section Title")])
    for i, p in enumerate(products["products"]):
        page, y = i // 3, S.ROWS[i % 3]
        if p["image"]:
            frame(page, [y, 15, y + 78, 71.67], "Product Image", link=p["image"])
        a, b, c = S.pieces(p["description"])
        runs = [{"text": a, "fontStyle": "Regular", "character_style": "[None]"}, {"text": b, "fontStyle": "Bold", "character_style": "Key Detail"},
                {"text": c, "fontStyle": "Regular", "character_style": "[None]"}]
        rows = [para(p["name"], "Product Name"), para(p["code"], "Product Code"), para(a + b + c, "Product Description", runs), para(p["price"], "Price")]
        if "sale_price" in p:
            rows.append(para("Sale " + p["sale_price"], "Price"))
        frame(page, [y, 76.67, y + 50, 195], "Product Text", rows)
        cells = [{"name": f"{c}:{r}", "text": t, "cell_style": st + " Cell", "overset": False, "overrides": [], "paragraphs": [para(t, st)]}
                 for r, row in enumerate(p["specs"]) for c, (t, st) in enumerate(zip(row, ("Spec Label", "Spec Value")))]
        frame(page, [y + 54, 76.67, y + 78, 195], "Spec Frame", [para("\x16", "x")], [{"table_style": "Spec Table", "cells": cells}])
    return m


COUNTS = ["problems", "style_misused", "frames_without_catalog_style", "cells_without_catalog_style", "tables_without_catalog_style",
          "by_hand_text", "by_hand_frames", "by_hand_cells", "added_definitions", "changed_definitions", "products_off_position", "typed_spacing"]


def tally(m, data="test", condition="B"):
    r = S.score(m, DATA[data], condition, DEFS)
    return {k: len(r[k]) for k in COUNTS if r[k]}, r


def st(m, text):
    return next(s for s in m["stories"] if any(text in p["text"] for p in s["paragraphs"]))


def fr(m, text):
    return next(f for f in m["frames"] if f["id"] == st(m, text)["frames"][0])


for d in ("test", "practice"):
    got, r = tally(spread(DATA[d]), d)
    assert got == {} and r["usable"], (d, got, r["problems"])
    assert all(e["bold"] and e["by_style"] for e in r["emphasis"]) and len(r["emphasis"]) == 6

FAULTS = {}


def fault(**want):
    def keep(fn):
        FAULTS[fn.__name__] = (fn, want)
        return fn
    return keep


@fault()
def blank(m): m["frames"], m["stories"] = [], []
@fault(problems=2)
def reworded(m): st(m, "A tray for")["paragraphs"][2]["text"] = "A tray for paper.\r"
@fault(problems=1)
def extra_text(m): st(m, "DE-104")["paragraphs"].append(para("Image not available", "Product Code"))
@fault(problems=1)
def picture_missing(m): m["frames"] = [f for f in m["frames"] if f["link"] != "DE-106.png"]
@fault(problems=1)
def picture_invented(m): m["frames"].append({**m["frames"][1], "id": 999, "page": 1, "bounds": [35, 15, 113, 71.67]})
@fault(problems=1)
def overset(m): st(m, "DE-103")["overset"] = True
@fault(style_misused=1)
def wrong_role(m): st(m, "DE-101")["paragraphs"][0]["style"] = "Section Title"
@fault(by_hand_text=1)
def bold_by_hand(m): st(m, "DE-102")["paragraphs"][0]["overrides"] = {"characters": 9, "first": ["pointSize: 11 (style: 14)"]}
@fault(frames_without_catalog_style=1, by_hand_frames=1)
def bare_frame(m): fr(m, "DE-101").update(object_style="[Basic Text Frame]", overrides=["strokeWeight: 1 (style: 0)"])
@fault(added_definitions=1, changed_definitions=1)
def definitions(m): m["definitions"]["paragraph"].update({"Sale Price": {}, "Price": {"pointSize": 12}})
@fault(products_off_position=1)
def moved(m): fr(m, "DE-101")["bounds"] = [40, 76.67, 88, 195]
@fault(problems=1, products_off_position=1)
def covers_table(m): fr(m, "DE-103")["bounds"] = [203, 76.67, 290, 195]
@fault(products_off_position=1)
def table_one_mm_low(m): next(f for f in m["frames"] if f["object_style"] == "Spec Frame")["bounds"] = [90, 76.67, 113, 195]
@fault(frames_without_catalog_style=1)
def swapped_frame_style(m): fr(m, "DE-101")["object_style"] = "Product Image"
@fault(problems=1)
def swapped_prices(m):
    s = st(m, "DE-105")["paragraphs"]; s[3]["text"], s[4]["text"] = "Was $44.00\r", "Now $58.00\r"
@fault()
def was_now(m):
    s = st(m, "DE-105")["paragraphs"]; s[3]["text"] = "Was $58.00 Now $44.00\r"; del s[4]
@fault(problems=3)
def longer_price(m): st(m, "DE-105")["paragraphs"][3]["text"] = "$58.0099\r"
@fault(problems=1)
def no_space_after_colon(m):
    s = st(m, "DE-105")["paragraphs"]; s[3]["text"] = "Was:$44.00 Now:$58.00\r"; del s[4]
@fault(problems=1)
def third_price(m):
    s = st(m, "DE-105")["paragraphs"]; s[3]["text"] = "Was $58.00 Now $44.00 $99.00\r"; del s[4]
@fault(problems=1)
def rows_reversed(m):
    c = next(s for s in m["stories"] if s["tables"])["tables"][0]["cells"]
    for k in ("text", "paragraphs"): c[1][k], c[3][k] = c[3][k], c[1][k]
@fault(typed_spacing=1)
def soft_break(m): p = st(m, "DE-102")["paragraphs"][2]; p["text"] = p["text"].replace(" ", "\n", 1)
@fault(problems=1)
def on_pasteboard(m):
    st(m, "DE-101")  # a leftover frame beside the page
    m["frames"].append({**fr(m, "DE-101"), "id": 998, "story": 5998, "page": None})
    m["stories"].append({"id": 5998, "frames": [998], "overset": False, "paragraphs": [para("Sale", "Price")], "tables": []})
@fault(typed_spacing=1)
def forced_break(m): st(m, "Adjustable")["paragraphs"][3]["text"] = "$64.00\t\r"


for name, (fn, want) in FAULTS.items():
    m = spread(DATA["test"])
    fn(m)
    got, r = tally(m)
    if name == "blank":
        assert len(r["problems"]) == len(S.expected(DATA["test"])) + 5 + 6 + 1 and not r["usable"] and r["style_misused"] is None, len(r["problems"])
        continue
    if name == "forced_break":  # the price no longer matches exactly but is still there
        assert got == want, (got, r["problems"])
        continue
    assert got == want, (name, want, got, r["problems"])

# Swapped products: same texts, wrong rows
m = spread(DATA["test"])
a, b = fr(m, "DE-101"), fr(m, "DE-102")
a["bounds"], b["bounds"] = b["bounds"], a["bounds"]
assert sum("wrong place" in p for p in tally(m)[1]["problems"]) == 8

# Price change
# One threaded story for two products: every paragraph knows its own frame
m = spread(DATA["test"])
one, two = st(m, "DE-101"), st(m, "DE-102")
for s in (one, two):
    for p in s["paragraphs"]:
        p["frames"] = list(s["frames"])
one["paragraphs"] += two["paragraphs"]; one["frames"] += two["frames"]; m["stories"].remove(two)
assert tally(m)[0] == {}, tally(m)

prices = [p["price"] for p in DATA["test"]["products"]]
row = lambda t, size="1", color="1": {"text": t, "size": size * len(t), "color": color * len(t)}
mixed = row("Was $58.00 Now $44.00"); mixed["size"] = "1" * 11 + "0" * 10
assert S.price_result({"style_found": True, "rows": [mixed]}, DATA["test"])["regular_prices_followed"] == 1
res = S.price_result({"style_found": True, "rows": [row(p) for p in prices] + [row("Sale $44.00")]}, DATA["test"])
assert res["regular_prices_followed"] == 6 and res["other_text_changed"] == []
res = S.price_result({"style_found": True, "rows": [row(p) for p in prices[:3]] + [row(prices[3], color="0"), row("DE-101")]}, DATA["test"])
assert res["regular_prices_followed"] == 3 and res["other_text_changed"] == ["DE-101"]

sw = S.swaps(DATA["test"], DATA["test_de"])
assert all(len(x["from"]) == len(x["to"]) for x in sw) and sum(len(x["from"]) == 3 for x in sw) == 6
print(f"ok: clean spreads give zeros, {len(FAULTS) + 1} planted faults counted, {len(sw)} text swaps")
