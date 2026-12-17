"""MCP server for one run. The job file (LAYOUT_JOB) names the working copy. stdio only."""
import json
import os
import sys
import time
from pathlib import Path

from mcp.server.mcpserver import Image, MCPServer
from mcp.server.mcpserver.exceptions import ToolError

sys.path.insert(0, str(Path(__file__).parent))
import guard  # noqa: E402
import indesign  # noqa: E402

JOB = json.loads(Path(os.environ["LAYOUT_JOB"]).read_text(encoding="utf-8"))
OUT = Path(JOB["out"])
DOC = {"doc_id": JOB["doc_id"], "doc_path": JOB["doc_path"]}
LOG = OUT / "tools.jsonl"
# Counted from the log, so a restarted server does not get a fresh allowance.
COUNT = {"calls": max((json.loads(x)["n"] for x in LOG.read_text(encoding="utf-8").splitlines()), default=0) if LOG.exists() else 0}
server = MCPServer("layout")


def start(tool, **data):
    COUNT["calls"] += 1
    n = COUNT["calls"]
    over = n > JOB["max_calls"]
    log(n, "refused" if over else tool, **data)
    if over:
        raise ToolError("The tool call limit is reached. Write your report now.")
    return n


def log(n, event, **data):
    with LOG.open("a", encoding="utf-8") as f:
        f.write(json.dumps({"n": n, "t": round(time.time(), 1), "event": event, **data}, ensure_ascii=False) + "\n")


def run(n, *args, **kw):
    try:
        return indesign.call(*args, **kw)
    except indesign.InDesignError as e:
        log(n, "error", message=str(e))
        raise ToolError(str(e)) from e


@server.tool()
def read_document() -> str:
    """Pages, margins, guides, page items, styles and colors in the document, as JSON."""
    n = start("read_document")
    return json.dumps(run(n, "session.jsx", "readState", **DOC), ensure_ascii=False)


@server.tool()
def run_script(code: str) -> str:
    """Run ExtendScript on `doc` and get the returned value."""
    n = start("run_script", code=code)
    why = guard.problem(code)
    if why:
        log(n, "blocked", reason=why)
        raise ToolError(f"Not run. The script uses something that is blocked ({why}).")
    extra = ("\nfunction imageFile(name) { for (var i = 0; i < ARGS.image_names.length; i++) "
             "if (ARGS.image_names[i] === name) return File(ARGS.images + '/' + name); "
             "throw new Error('no picture named ' + name); }\n"
             "function __run() { var doc = getDoc(); return (function () {\n" + guard.ascii_only(code) + "\n})(); }\n")
    result = run(n, "session.jsx", "__run", extra=extra, images=JOB["images"], image_names=JOB["image_names"], **DOC)
    text = json.dumps(result, ensure_ascii=False)
    log(n, "result", text=text[:2000])
    return text if len(text) <= 12000 else text[:12000] + " ... (cut)"


@server.tool()
def view_page(page: str) -> Image:
    """See one page as an image. page: the page name, such as "2"."""
    n = start("view_page", page=page)
    png = OUT / f"view_{n:02d}_p{page if page.isalnum() else 'x'}.png"
    run(n, "session.jsx", "viewPage", page=page, png=png.as_posix(), dpi=100, **DOC)
    return Image(path=str(png))


if __name__ == "__main__":
    server.run()
