# indesign-ai-layout-test

Claude laid out the same catalog spread in InDesign 15 times. Only the material it got beforehand changed. Then I revised the template and the rules and ran it three more times. This is everything I used, with the results.

Article: https://www.linguist-coder.com/2026/12/claude-indesign-layout-test.html

## What is here

| Folder | Contents |
|---|---|
| `template/` | The catalog template as IDML: styles, colors, parent page, guides. The revised one has one more character style. |
| `materials/` | The request, the written rules and the other notes Claude got, word for word |
| `data/`, `images/` | Invented products, a German version of the test set, and drawn pictures |
| `tools/` | The scripts that build the template, run Claude, and read the finished files |
| `results/` | For each run: Claude's report, the counts, time and cost, and both pages as images |

Runs are named by version and number. A = written measurements only, B = template, C = template and finished spread, D = template and rules, E = all three. F = the revised template and rules, made after the other 15. `results/order.json` has the order, drawn at random before the first run (A to E only).

If you only want the rules as a starting point for your own template, take [`materials/rules_revised.md`](materials/rules_revised.md). Add a line for every exception in your content. The first version, [`materials/rules.md`](materials/rules.md), had none for sale prices, and Claude set the old and the new price alike.

## Run it

You need Windows, InDesign (I used 2027, version 22.0), Python 3.12 and [Claude Code](https://code.claude.com/docs/en/overview), signed in. The template uses Arial. Close all InDesign documents first and leave InDesign alone while it works. The scripts reset InDesign's Find/Change settings.

Run these in the folder that contains this README:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe tools\build.py
.\.venv\Scripts\python.exe tools\check_reader.py
.\.venv\Scripts\python.exe tools\run.py B practice runs\practice_B1
.\.venv\Scripts\python.exe tools\score.py runs\practice_B1
```

`build.py` makes the template and the finished spread. `check_reader.py` plants 16 known faults in a clean spread, one at a time, and checks that each is counted. `run.py` does one run and needs a new output folder each time. `tools\run_all.py` runs versions A to E, 15 runs in all. For F, use `tools\run.py F test runs\test_F1` and repeat with new folder names. Run `score.py` on each folder afterward. The practice products have no German version, so `score.py` skips that part for them.

Claude receives the product data, the materials and images of the pages. It writes scripts that run in InDesign on your PC. `tools/guard.py` blocks some commands that reach files or other documents. It is there to stop accidents and is not a security boundary.

## What the counts miss

`score.py` was written before the runs and did not catch everything. Run A1 has black outlines around its text frames and still says `"usable": true`. It also does not judge the two prices that look alike in D and E, the table row heights (listed for information only) or the column widths. Look at the pages.

## License

MIT
