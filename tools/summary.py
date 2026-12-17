"""Print what the runs gave, one line per run, then the details."""
import json
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[1] / "runs"
KEYS = ["problems", "style_misused", "frames_without_catalog_style", "cells_without_catalog_style", "by_hand_text", "by_hand_frames", "by_hand_cells",
        "added_definitions", "changed_definitions", "products_off_position", "typed_spacing", "empty_paragraphs"]
for c in "ABCDE":
    for n in "123":
        d = ROOT / f"test_{c}{n}"
        r, i = (json.loads((d / f).read_text(encoding="utf-8")) for f in ("score.json", "run.json"))
        g, p = r["german"], r["price_change"]
        print(f"== {c}{n} {i['ended']} {i['seconds']}s ${i['cost_usd']:.2f} turns {i['turns']} | usable {r['usable']} | price {p['regular_prices_followed']}/6 other {p['other_text_changed']}"
              f" | table {r['table_heights_mm']} | de replaced {g['replaced']} missing {g['missing']} overset {[x[:12] for x in g['new_overset']]} cells {len(g['new_overset_cells'])}"
              f" bold {sum((e['before'], e['inside'], e['inside_end'], e['after']) == ('Regular', 'Bold', 'Bold', 'Regular') for e in g['emphasis'])}/{len(g['emphasis'])}"
              f" | emph {sum(e['by_style'] for e in r['emphasis'])}/6 | labels {r['labels_added']}")
        for k in KEYS:
            if r[k]:
                print("   ", k, r[k] if isinstance(r[k], int) else f"{len(r[k])} {[str(x)[:170] for x in r[k][:3 if c == 'A' else 6]]}")
