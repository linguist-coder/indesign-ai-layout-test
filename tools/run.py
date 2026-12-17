"""One run: python tools/run.py A practice runs/practice_A1

Conditions: A words only, B template, C template + sample, D template + rules, E template + sample + rules,
F revised template + revised rules, made after the first 15 runs.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import indesign  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
START = {"A": "blank", "B": "template", "C": "template_sample", "D": "template", "E": "template_sample", "F": "template_revised"}
GIVEN = {"A": ["spec_in_words"], "B": ["template_note"], "C": ["template_note", "sample_note"],
         "D": ["template_note", "rules"], "E": ["template_note", "sample_note", "rules"],
         "F": ["template_note", "rules_revised"]}


def text(name):
    return (ROOT / "materials" / f"{name}.md").read_text(encoding="utf-8").strip()


def prompt(condition, products):
    parts = [text("request"), *[text(x) for x in GIVEN[condition]],
             "The content, as JSON:\n\n```json\n" + json.dumps(products, ensure_ascii=False, indent=1) + "\n```"]
    return "\n\n---\n\n".join(parts) + "\n"


def ask_claude(a, ask, out, doc, products):
    # The pictures are copied into the run folder, so a script can never damage the originals.
    names = [p["image"] for p in products["products"] if p["image"]]
    (out / "images").mkdir()
    for name in names:
        shutil.copy2(ROOT / "images" / name, out / "images" / name)
    job, config = out / "job.json", out / "mcp.json"
    job.write_text(json.dumps({**doc, "out": str(out), "images": (out / "images").as_posix(), "max_calls": a.max_calls,
                               "image_names": names}), encoding="utf-8")
    config.write_text(json.dumps({"mcpServers": {"layout": {
        "command": sys.executable, "args": [str(ROOT / "tools" / "server.py")],
        "env": {"LAYOUT_JOB": str(job), "PYTHONIOENCODING": "utf-8"}}}}), encoding="utf-8")
    cmd = [shutil.which("claude"), "-p", "--model", a.model, "--output-format", "stream-json", "--verbose",
           "--no-session-persistence", "--tools", "", "--setting-sources", "", "--strict-mcp-config",
           "--mcp-config", str(config), "--allowedTools", "mcp__layout", "--disable-slash-commands",
           "--system-prompt-file", str(ROOT / "materials" / "system.md")]
    env = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDE")}
    began, ended = time.time(), "finished"
    with tempfile.TemporaryDirectory(prefix="layout_", ignore_cleanup_errors=True) as empty:
        p = subprocess.Popen(cmd, cwd=empty, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                             text=True, encoding="utf-8", errors="replace")
        try:
            stdout, stderr = p.communicate(ask, timeout=a.timeout)
        except subprocess.TimeoutExpired:
            ended = "timeout"
            subprocess.run(["taskkill", "/PID", str(p.pid), "/T", "/F"], capture_output=True)  # the tool server too
            stdout, stderr = p.communicate()
    (out / "stderr.txt").write_text(stderr, encoding="utf-8")
    return stdout, p.returncode, ended, round(time.time() - began)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("condition", choices=list(START))
    ap.add_argument("data", choices=["practice", "test"])
    ap.add_argument("out")
    ap.add_argument("--model", default="claude-sonnet-5-5")
    ap.add_argument("--max-calls", type=int, default=40)
    ap.add_argument("--timeout", type=int, default=1800)
    ap.add_argument("--print-prompt", action="store_true")
    a = ap.parse_args()
    products = json.loads((ROOT / "data" / f"{a.data}.json").read_text(encoding="utf-8"))
    ask = prompt(a.condition, products)
    if a.print_prompt:
        sys.stdout.reconfigure(encoding="utf-8")
        print(ask)
        return

    out = Path(a.out).resolve()
    out.mkdir(parents=True)
    doc_path = out / "result.indd"
    shutil.copy2(ROOT / "build" / f"{START[a.condition]}.indd", doc_path)
    (out / "prompt.md").write_text(ask, encoding="utf-8")
    opened = indesign.call("session.jsx", "openCopy", doc_path=doc_path.as_posix())
    doc = {"doc_id": opened["doc_id"], "doc_path": doc_path.as_posix()}
    if opened["open_documents"] != 1:
        indesign.call("session.jsx", "closeCopy", save=False, **doc)
        sys.exit("Close the other InDesign documents first.")

    try:
        stdout, code, ended, seconds = ask_claude(a, ask, out, doc, products)
    finally:
        indesign.call("session.jsx", "closeCopy", save=True, **doc)
    (out / "transcript.jsonl").write_text(stdout, encoding="utf-8")

    last = {}
    for line in stdout.splitlines():
        try:
            row = json.loads(line)
        except ValueError:  # the last line can be cut off after a timeout
            continue
        if isinstance(row, dict) and row.get("type") == "result":
            last = row
    if ended == "finished" and (code or last.get("is_error") or not last):
        ended = "error"
    (out / "report.md").write_text(str(last.get("result", "")), encoding="utf-8")
    info = {"condition": a.condition, "data": a.data, "model": a.model, "ended": ended, "seconds": seconds,
            "cost_usd": last.get("total_cost_usd"), "turns": last.get("num_turns"), "max_calls": a.max_calls,
            "indesign": opened["version"]}
    (out / "run.json").write_text(json.dumps(info, indent=1), encoding="utf-8")
    print(json.dumps(info))


if __name__ == "__main__":
    main()
