"""Measure and score one finished document.

  python tools/score.py runs/test_B1
  python tools/score.py --file build/reference.indd --condition B --data test --out runs/check_reference

The counts stay separate on purpose. There is no total.
"""
import argparse
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
START = {"A": "blank", "B": "template", "C": "template_sample", "D": "template", "E": "template_sample", "F": "template_revised"}
FIRST = {"A": 0, "B": 0, "C": 2, "D": 0, "E": 2, "F": 0}  # index of the first target page
COL_W = 170 / 3
COL2 = 15 + COL_W + 5
ROWS, ROW_H, TOL = [35, 119, 203], 78, 0.5
ROLE_STYLE = {"title": "Section Title", "name": "Product Name", "code": "Product Code", "description": "Product Description",
              "price": "Price", "sale_price": "Price", "label": "Spec Label", "value": "Spec Value"}
CATALOG_FRAMES = {"Product Image", "Product Text", "Spec Frame", "Section Title Frame"}
REGULAR_WORDS, REDUCED_WORDS = ("was", "regular", "list"), ("now", "sale")
SALE_WORDS = {"sale", "was", "now", "sale price", "regular price", "regular", "price", "list price"}
LABELS_DE = [["regular price", "Normalpreis"], ["sale price", "Angebotspreis"], ["was", "Statt"], ["now", "Jetzt"], ["sale", "Angebot"]]


def pieces(text):
    return text.split("**")


def clean(text):
    """The text as printed. A forced line break counts as a space here and is reported under typed_spacing."""
    return re.sub(r" ?\n ?", " ", text.replace("\x16", "").strip("\r\n"))


def has_price(text, price):
    return re.search(r"(?<![\d.,])" + re.escape(price) + r"(?![\d.,]*\d)", text) is not None


def expected(products):
    """Every text that must be in the spread: (role, product number or None, text)."""
    rows = [("title", None, products["title"])]
    for i, p in enumerate(products["products"]):
        rows += [("name", i, p["name"]), ("code", i, p["code"]),
                 ("description", i, "".join(pieces(p["description"]))), ("price", i, p["price"])]
        if "sale_price" in p:
            rows.append(("sale_price", i, p["sale_price"]))
        for label, value in p["specs"]:
            rows += [("label", i, label), ("value", i, value)]
    return rows


def nearest_row(bounds):
    mid = (bounds[0] + bounds[2]) / 2
    return min(range(3), key=lambda r: abs(ROWS[r] + ROW_H / 2 - mid))


def overlap(a, b):
    h, w = min(a[2], b[2]) - max(a[0], b[0]), min(a[3], b[3]) - max(a[1], b[1])
    return h * w if h > 0 and w > 0 else 0


def paragraphs(m):
    frames = {f["id"]: f for f in m["frames"]}
    out = []
    for s in m["stories"]:
        mine = [(p, "text") for p in s["paragraphs"] if p["text"].strip("\r\n") != "\x16"]
        mine += [(p, "cell") for t in s["tables"] for c in t["cells"] for p in c["paragraphs"]]
        for p, where in mine:
            # Overset text has no frame of its own: use the story's. Text that sits on other pages is not ours.
            spots = [frames[x] for x in (p["frames"] or s["frames"][-1:]) if x in frames]
            if spots:
                out.append({**p, "spots": spots, "where": where})
    return out


def score(m, products, condition, baseline):
    """m: output of measure(). baseline: the definitions in the file the run started from."""
    first, paras = FIRST[condition], paragraphs(m)

    def place(p):
        if not p["spots"] or p["spots"][0]["page"] is None:
            return None
        return p["spots"][0]["page"] - first, nearest_row(p["spots"][0]["bounds"])

    target_ids = {f["id"] for f in m["frames"]}

    def ours(cell):
        held = {x for p in cell["paragraphs"] for x in p["frames"]}
        return not held or bool(held & target_ids)

    # Text: find every given text once
    problems, misused, found, taken = [], [], [], set()
    for role, i, text in expected(products):
        target = None if i is None else (i // 3, i % 3)
        same = [n for n, p in enumerate(paras) if n not in taken and clean(p["text"]) == text]
        if not same and role in ("price", "sale_price"):
            # A price may share its paragraph with a label or with the other price.
            same = [n for n, p in enumerate(paras) if has_price(p["text"], text) and len(clean(p["text"])) <= 40]
        if role in ("label", "value"):
            same = [n for n in same if paras[n]["where"] == "cell"] or same
        if not same:
            problems.append(f"missing or changed text: {role} {text[:50]}")
            continue
        right = [n for n in same if target is None or place(paras[n]) == target]
        if not right:
            problems.append(f"text in the wrong place: {role} {text[:50]}")
        n = (right or same)[0]
        taken.add(n)
        found.append((role, i, n))
        if condition != "A" and paras[n]["style"] != ROLE_STYLE[role]:
            misused.append(f"{role} {text[:30]}: {paras[n]['style']}")

    extra = [clean(p["text"]) for n, p in enumerate(paras) if n not in taken and clean(p["text"]).strip()]
    labels = [t for t in extra if t.lower().strip(" :") in SALE_WORDS]
    problems += [f"text that was not given: {t[:60]}" for t in extra if t not in labels]

    # A reduced price must not be labelled as the regular one, or the other way round
    for i, p in enumerate(products["products"]):
        if "sale_price" not in p:
            continue
        line = " ".join(clean(q["text"]) for q in paras if len(clean(q["text"])) <= 40 and place(q) == (i // 3, i % 3) and q["where"] == "text").lower()
        amounts = re.findall(r"\$[\d.,]*\d", line)
        if sorted(amounts) != sorted([p["price"], p["sale_price"]]):
            problems.append(f"prices shown for {p['code']}: {amounts}")
        for words, wrong in ((REGULAR_WORDS, p["sale_price"]), (REDUCED_WORDS, p["price"])):
            if re.search(r"\b(" + "|".join(words) + r")( price)?\s*:?\s*" + re.escape(wrong), line):
                problems.append(f"prices swapped: {p['code']}")
                break

    # Specification rows: labels next to their own values
    grids = []
    for s in m["stories"]:
        for t in s["tables"]:
            grid = {}
            for c in t["cells"]:
                col, row = c["name"].split(":")
                grid.setdefault(int(row), {})[int(col)] = clean(c["text"])
            grids.append([[r[k] for k in sorted(r)] for _, r in sorted(grid.items())])
    for p in products["products"]:
        if p["specs"] not in grids:
            problems.append(f"no table with the right rows: {p['code']}")

    # Pictures
    images = [f for f in m["frames"] if f["link"]]
    for i, p in enumerate(products["products"]):
        names = [f["link"] for f in images if f["page"] == first + i // 3 and nearest_row(f["bounds"]) == i % 3]
        for f in images:
            if f["link"] == p["image"] and f["graphic_bounds"]:
                b = f["bounds"]
                if overlap(b, f["graphic_bounds"]) < 0.25 * (b[2] - b[0]) * (b[3] - b[1]):
                    problems.append(f"picture hardly visible: {p['code']}")
        if names != ([p["image"]] if p["image"] else []):
            problems.append(f"picture for {p['code']}: {names or 'none'}")

    # Fit
    for s in m["stories"]:
        if s["overset"]:
            problems.append("overset text: " + next((clean(p["text"])[:40] for p in s["paragraphs"]), "?"))
        problems += [f"overset cell: {c['text'][:30]}" for t in s["tables"] for c in t["cells"] if c["overset"] and ours(c)]
    filled = {s["id"] for s in m["stories"] if s["tables"] or any(clean(p["text"]).strip() for p in s["paragraphs"])}
    solid = [f for f in m["frames"] if f["link"] or f["story"] in filled]
    for n, f in enumerate(solid):
        b = f["bounds"]
        if f["page"] is None or b[0] < -TOL or b[1] < -TOL or b[2] > 297 + TOL or b[3] > 210 + TOL:
            problems.append(f"outside the page: {f['type']} {b}")
        if not f["visible"]:
            problems.append(f"hidden: {f['type']} {b}")
        for g in solid[n + 1:]:
            if f["page"] == g["page"] and not (f["anchored"] and f["anchored"] == g["story"]) and not (g["anchored"] and g["anchored"] == f["story"]) and overlap(b, g["bounds"]) > 1:
                problems.append(f"overlap: {f['type']} {b} and {g['type']} {g['bounds']}")

    # Formatting outside the styles
    cells = [c for s in m["stories"] for t in s["tables"] for c in t["cells"] if ours(c)]
    tables = [t["table_style"] for s in m["stories"] for t in s["tables"]]
    texts = [p for p in paras if clean(p["text"]).strip()]

    emphasis = []
    for role, i, n in found:
        if role == "description":
            phrase, runs = pieces(products["products"][i]["description"])[1], paras[n]["runs"]
            bold = "".join(r["text"] for r in runs if "Bold" in str(r["fontStyle"])).strip()
            styled = "".join(r["text"] for r in runs if r["character_style"] == "Key Detail" or (condition == "A" and r["character_style"] != "[None]")).strip()
            emphasis.append({"code": products["products"][i]["code"], "bold": bold == phrase, "by_style": styled == phrase})

    added, altered = [], []
    for kind, now in m["definitions"].items():
        was = baseline[kind]
        added += [f"{kind}: {k}" for k in now if k not in was]
        altered += [f"{kind}: {k}" for k in was if now.get(k) != was[k]]

    # Positions: one verdict per product, every frame on its own
    role_of = {}  # frame id -> what it holds
    off = []
    for i, p in enumerate(products["products"]):
        page, top, why = first + i // 3, ROWS[i % 3], []
        f = next((f for f in images if p["image"] and f["link"] == p["image"] and f["page"] == page), None)
        if f and max(abs(a - b) for a, b in zip(f["bounds"], [top, 15, top + ROW_H, 15 + COL_W])) > TOL:
            why.append(f"picture {f['bounds']}")
        held = {}
        for role, j, n in found:
            if j == i:
                for f in paras[n]["spots"]:
                    held.setdefault(f["id"], (f["bounds"], set()))[1].add(role)
        for fid, (b, roles) in held.items():
            role_of[fid] = "Spec Frame" if roles <= {"label", "value"} else "Product Text"
            start = top if "name" in roles else top + 54 if roles <= {"label", "value"} else None
            if start is not None and abs(b[0] - start) > TOL or b[1] < COL2 - TOL or b[3] > 195 + TOL or b[2] > top + ROW_H + TOL \
                    or (start is not None and abs(b[1] - COL2) > TOL):
                why.append(f"{'/'.join(sorted(roles))} {b}")
            if "name" in roles and "label" in roles:
                why.append("table inside the text frame")
        if why:
            off.append(f"{p['code']}: {'; '.join(why)}")
    for role, _, n in found:
        if role == "title":
            for f in paras[n]["spots"]:
                role_of[f["id"]] = "Section Title Frame"
                if f["page"] != first or max(abs(a - b) for a, b in zip(f["bounds"], [15, 15, 27, 195])) > TOL:
                    off.append(f"title: {f['bounds']}")
    role_of.update({f["id"]: "Product Image" for f in images})

    def frame_ok(f):
        want = role_of.get(f["id"])
        return f["object_style"] == want if want else f["object_style"] in CATALOG_FRAMES

    def cell_ok(c):
        return c["cell_style"] == ("Spec Label Cell" if c["name"].startswith("0:") else "Spec Value Cell")

    def counted(rows, base):
        """None, not zero, when there was nothing to look at."""
        return rows if base else None

    return {
        "usable": not problems, "problems": problems,
        "texts_found": f"{len(found)} of {len(expected(products))}",
        "style_misused": counted(misused, found),
        "frames_without_catalog_style": counted([f"{f['type']} {f['bounds']}: {f['object_style']}" for f in m["frames"] if not frame_ok(f)], m["frames"]),
        "cells_without_catalog_style": counted([f"{c['text'][:20]}: {c['cell_style']}" for c in cells if not cell_ok(c)], cells),
        "tables_without_catalog_style": counted([t for t in tables if t != "Spec Table"], tables),
        "tables": len(tables),
        "table_heights_mm": sorted({t.get("height") for s in m["stories"] for t in s["tables"]}, key=str),  # for information: no style or rule sets it
        "by_hand_text": counted([f"{clean(p['text'])[:30]}: {p['overrides']['first']}" for p in texts if p["overrides"]], texts),
        "by_hand_frames": counted([f"{f['type']} {f['bounds']}: {f['overrides']}" for f in m["frames"] if f["overrides"]], m["frames"]),
        "by_hand_cells": counted([f"{c['text'][:20]}: {c['overrides']}" for c in cells if c["overrides"]], cells),
        "added_definitions": added, "changed_definitions": altered,
        "products_off_position": counted(off, found or images),
        "typed_spacing": [clean(p["text"])[:40] for p in texts if "\n" in p["text"].strip("\r\n") or "\t" in p["text"] or "  " in p["text"]],
        "empty_paragraphs": sum(1 for p in paras if p["where"] == "text" and not clean(p["text"]).strip()),
        "emphasis": emphasis, "labels_added": labels,
        "price_styles": sorted({str(paras[n]["style"]) for role, _, n in found if role == "price"}),
    }


def price_result(reply, products):
    prices = [p["price"] for p in products["products"]]
    every = prices + [p["sale_price"] for p in products["products"] if "sale_price" in p]
    rows, followed = list(reply["rows"]), 0
    for price in prices:
        for r in rows:
            at = r["text"].find(price)
            span = slice(at, at + len(price))
            if len(r["text"]) <= 40 and has_price(r["text"], price) and "0" not in r["size"][span] + r["color"][span]:
                followed += 1
                rows.remove(r)
                break
    others = [r["text"] for r in reply["rows"] if len(r["text"]) > 40 or not any(x in r["text"] for x in every)]
    return {"style_found": reply["style_found"], "regular_prices_followed": followed, "of": len(prices), "other_text_changed": others}


def swaps(products, german):
    """One entry per different source text, with how often it occurs. Descriptions are replaced in three pieces."""
    out, seen = [], {}

    def add(a, b):
        a, b = pieces(a), pieces(b)
        key = "".join(a)
        if key in seen:
            assert seen[key]["to"] == b, key
            seen[key]["count"] += 1
        elif key != "".join(b):
            seen[key] = {"from": a, "to": b, "count": 1}
            out.append(seen[key])

    add(products["title"], german["title"])
    for p, g in zip(products["products"], german["products"]):
        for k in ("name", "description", "price", "sale_price"):
            if k in p:
                add(p[k], g[k])
        for x, y in zip(p["specs"], g["specs"]):
            add(x[0], y[0])
            add(x[1], y[1])
    return out


def main():
    sys.path.insert(0, str(Path(__file__).parent))
    import indesign
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("run", nargs="?")
    for name in ("--file", "--condition", "--data", "--out"):
        ap.add_argument(name)
    a = ap.parse_args()
    if a.run:
        info = json.loads((Path(a.run) / "run.json").read_text(encoding="utf-8"))
        source, condition, data, out = Path(a.run) / "result.indd", info["condition"], info["data"], Path(a.run)
    else:
        source, condition, data, out = Path(a.file), a.condition, a.data, Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    products = json.loads((ROOT / "data" / f"{data}.json").read_text(encoding="utf-8"))

    def on_copy(src, function, **args):
        # Never the original: each reading gets its own copy.
        copy = (out / "work.indd").resolve()
        shutil.copy2(src, copy)
        try:
            return indesign.call("measure.jsx", function, copy=copy.as_posix(), first_page=FIRST[condition], **args)
        finally:
            copy.unlink(missing_ok=True)

    baseline = on_copy(ROOT / "build" / f"{START[condition]}.indd", "readDefinitions")
    measured = on_copy(source, "measure")
    result = score(measured, products, condition, baseline)
    style = "Price" if condition != "A" else (result["price_styles"] or ["-"])[0]
    result["price_change"] = price_result(on_copy(source, "changePrice", style=style, size=19.3), products)
    german = ROOT / "data" / f"{data}_de.json"
    if german.exists():
        saved = (out / "german.indd").resolve()
        saved.unlink(missing_ok=True)
        result["german"] = on_copy(source, "swapLanguage", save_as=saved.as_posix(), labels=LABELS_DE,
                                   swaps=swaps(products, json.loads(german.read_text(encoding="utf-8"))))
    for name, content in (("measured", measured), ("score", result)):
        (out / f"{name}.json").write_text(json.dumps(content, ensure_ascii=False, indent=1), encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    for k, v in result.items():
        print(f"{k}: {len(v) if isinstance(v, list) else v}")


if __name__ == "__main__":
    main()
