// Shared helpers. ExtendScript, ASCII only. ARGS is defined by the caller.
// Documents are addressed by id and path, never through app.activeDocument.
function escText(s) {
    var out = '"'; s = String(s);
    for (var i = 0; i < s.length; i++) {
        var c = s.charCodeAt(i);
        if (c === 34) out += '\\"'; else if (c === 92) out += '\\\\';
        else if (c === 10) out += '\\n'; else if (c === 13) out += '\\r'; else if (c === 9) out += '\\t';
        else if (c < 32 || c > 126) { var h = c.toString(16); out += '\\u' + '0000'.substring(h.length) + h; }
        else out += s.charAt(i);
    }
    return out + '"';
}
function toJSON(v) {
    if (v === null || v === undefined) return 'null';
    var t = typeof v;
    if (t === 'number') return isFinite(v) ? String(v) : 'null';
    if (t === 'boolean') return v ? 'true' : 'false';
    if (t === 'string') return escText(v);
    var i, a = [];
    if (v instanceof Array) { for (i = 0; i < v.length; i++) a.push(toJSON(v[i])); return '[' + a.join(',') + ']'; }
    for (var k in v) if (v.hasOwnProperty(k)) a.push(escText(k) + ':' + toJSON(v[k]));
    return '{' + a.join(',') + '}';
}
function tryGet(fn, fallback) { try { return fn(); } catch (e) { return fallback; } }
function getDoc() {
    var d = app.documents.itemByID(ARGS.doc_id);
    if (!d.isValid) throw new Error('the working document is not open');
    if (d.fullName.fsName !== File(ARGS.doc_path).fsName) throw new Error('document id does not match its path');
    return d;
}
function round2(n) { return Math.round(n * 100) / 100; }
function plainName(x) { return x && x.isValid !== false ? String(x.name) : null; }
