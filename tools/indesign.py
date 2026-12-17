"""Run a script in InDesign over COM. One call, one COM session."""
import json
from pathlib import Path

import pythoncom
import win32com.client

HERE = Path(__file__).parent
JAVASCRIPT = 1246973031
# AUTO_VALUE: geometry follows the rulers of the document (mm), type sizes stay in points. Setting mm here would make type sizes mm too.
TAIL = """
(function () {
    var sp = app.scriptPreferences, unit = sp.measurementUnit, level = sp.userInteractionLevel;
    sp.measurementUnit = AutoEnum.AUTO_VALUE; sp.userInteractionLevel = UserInteractionLevels.NEVER_INTERACT;
    try { return '{"ok":true,"data":' + toJSON(%s()) + '}'; }
    catch (e) { return '{"ok":false,"error":' + escText(String(e) + ' (line ' + e.line + ')') + '}'; }
    finally { sp.measurementUnit = unit; sp.userInteractionLevel = level; }
})();
"""


class InDesignError(Exception):
    pass


def call(script, function, extra="", **args):
    """script: file name in this folder. function: the one to call. extra: code to add before the call."""
    source = "var ARGS = " + json.dumps(args, ensure_ascii=True) + ";\n"
    source += (HERE / "common.jsx").read_text(encoding="ascii") + (HERE / script).read_text(encoding="ascii")
    source += extra + TAIL % function
    pythoncom.CoInitialize()
    try:
        raw = win32com.client.Dispatch("InDesign.Application").DoScript(source, JAVASCRIPT)
    except pythoncom.com_error as e:
        detail = e.excepinfo[2] if e.excepinfo else e
        raise InDesignError(f"InDesign rejected the script: {detail}") from e
    finally:
        pythoncom.CoUninitialize()
    reply = json.loads(raw)
    if not reply["ok"]:
        raise InDesignError(reply["error"])
    return reply["data"]
