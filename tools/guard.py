"""Refuse scripts that reach outside the working document. Runs before InDesign sees the script."""
import re

BLOCKED = {
    "file access": r"\b(File|Folder|Socket|BridgeTalk|ExternalObject)\b|#\s*include|\bevalFile\b",
    "another script engine": r"\bdoScript\b|\beval\b|\bsystem\b|\bcallSystem\b|\bnew\s+Function\b|\bFunction\s*\(",
    "another document": r"\bapp\s*\.\s*(activeDocument|activeWindow|documents|books|libraries|open|quit|layoutWindows)\b",
    "saving or exporting": r"\.\s*(save|saveACopy|exportFile|asynchronousExportFile|packageForPrint|print|close|revert)\s*\(",
    "reaching the application another way": r"\bapp\b(?!\s*\.)|\$\s*\.\s*global|\.\s*documents\b|[\w)\]]\s*\[\s*\"\"\s*\+|\bapp\s*\.\s*parent\b",
    "copy and paste (use duplicate instead)": r"\bapp\s*\.\s*(copy|cut|paste\w*|select|selection)\b",
    "dialogs": r"\b(alert|confirm|prompt)\s*\(|\bnew\s+Window\b|\bapp\s*\.\s*dialogs\b",
    "application settings": r"\bapp\s*\.\s*(scriptPreferences|\w*[Pp]references|\w*Options)\s*\.\s*\w+\s*=(?!=)",
}
ALLOWED_PREFS = re.compile(r"\bapp\s*\.\s*(find|change)(Text|Grep|Object)Preferences\b")


def without_strings(code):
    """Blank out strings and comments, so product text cannot trip the check."""
    pattern = r"//[^\n]*|/\*.*?\*/|\"(?:\\.|[^\"\\\n])*\"|'(?:\\.|[^'\\\n])*'"
    return re.sub(pattern, lambda m: " " if m.group()[0] == "/" else '""', code, flags=re.S)


def problem(code):
    bare = ALLOWED_PREFS.sub("FINDPREFS", without_strings(code))
    for what, pattern in BLOCKED.items():
        hit = re.search(pattern, bare)
        if hit:
            return f"{what}: {hit.group().strip()}"
    return None


def ascii_only(code):
    return "".join(c if ord(c) < 128 else "".join(f"\\u{u:04x}" for u in _utf16(c)) for c in code)


def _utf16(c):
    b = c.encode("utf-16-be")
    return [int.from_bytes(b[i:i + 2], "big") for i in range(0, len(b), 2)]
