// Reads a finished document. Judges nothing; score.py does that. Works on copies only.
var TEXT_PROPS = ['pointSize', 'leading', 'tracking', 'horizontalScale', 'verticalScale', 'baselineShift', 'skew', 'fontStyle',
    'fillTint', 'strokeWeight', 'capitalization', 'underline', 'strikeThru', 'position', 'justification', 'leftIndent', 'rightIndent',
    'firstLineIndent', 'spaceBefore', 'spaceAfter', 'hyphenation', 'noBreak', 'desiredWordSpacing', 'bulletsAndNumberingListType'];
var FRAME_PROPS = ['strokeWeight', 'fillTint', 'strokeTint', 'topLeftCornerOption'];
var TFP_PROPS = ['textColumnCount', 'verticalJustification', 'autoSizingType', 'firstBaselineOffset', 'ignoreWrap'];
var CELL_PROPS = ['topInset', 'bottomInset', 'leftInset', 'rightInset', 'topEdgeStrokeWeight', 'bottomEdgeStrokeWeight',
    'leftEdgeStrokeWeight', 'rightEdgeStrokeWeight', 'verticalJustification', 'fillTint'];

function printable(x) {
    if (x === null || x === undefined) return null;
    if (typeof x === 'number') return Math.round(x * 1000) / 1000;
    if (typeof x === 'object' && x.hasOwnProperty('name')) return String(x.name);
    return String(x);
}
function props(o, names, extra) {
    var out = {}, i;
    for (i = 0; i < names.length; i++) out[names[i]] = tryGet(function () { return printable(o[names[i]]); }, null);
    for (i = 0; i < extra.length; i++) out[extra[i]] = tryGet(function () { return plainName(o[extra[i]]); }, null);
    return out;
}
function textProps(r) {
    var o = props(r, TEXT_PROPS, ['fillColor', 'strokeColor']);
    o.font = tryGet(function () { return r.appliedFont.fontFamily; }, null);
    return o;
}
function openWork(path) {
    var d = app.open(File(path), false);
    d.viewPreferences.rulerOrigin = RulerOrigin.PAGE_ORIGIN;
    d.viewPreferences.horizontalMeasurementUnits = MeasurementUnits.MILLIMETERS;
    d.viewPreferences.verticalMeasurementUnits = MeasurementUnits.MILLIMETERS;
    return d;
}
function pageOf(item) { return tryGet(function () { return item.parentPage.documentOffset; }, null); }

function readParagraph(p) {
    var runs = [], rs = p.textStyleRanges;
    for (var i = 0; i < rs.length; i++) {
        var o = textProps(rs[i]);
        o.text = String(rs[i].contents);
        o.character_style = plainName(rs[i].appliedCharacterStyle);
        runs.push(o);
    }
    var fs = tryGet(function () { return p.parentTextFrames; }, []), ids = [];
    for (i = 0; i < fs.length; i++) ids.push(fs[i].id);
    return { text: String(p.contents), style: plainName(p.appliedParagraphStyle), runs: runs, frames: ids };
}
function targetPages(d) {
    var t = {};
    for (var i = ARGS.first_page; i < d.pages.length; i++) t[i] = true;
    return t;
}
function storiesIn(d, targets) {
    // Every story with a frame on the target pages or on the pasteboard, with all of its frames.
    var out = [], all = d.stories;
    for (var i = 0; i < all.length; i++) {
        var s = all[i], on = false, boxes = [];
        for (var j = 0; j < s.textContainers.length; j++) {
            var f = s.textContainers[j], pg = pageOf(f);
            if ((pg === null || targets[pg]) && f.parent.constructor.name !== 'MasterSpread') on = true;
            boxes.push(f.id);
        }
        if (on) out.push({ story: s, frames: boxes });
    }
    return out;
}
function definitions(d) {
    var out = { paragraph: {}, character: {}, object: {}, table: {}, cell: {}, swatch: {} }, i, s;
    for (i = 0; i < d.allParagraphStyles.length; i++) { s = d.allParagraphStyles[i]; out.paragraph[s.name] = textProps(s); }
    for (i = 0; i < d.allCharacterStyles.length; i++) { s = d.allCharacterStyles[i]; out.character[s.name] = textProps(s); }
    for (i = 0; i < d.allObjectStyles.length; i++) { s = d.allObjectStyles[i]; out.object[s.name] = props(s, FRAME_PROPS, ['fillColor', 'strokeColor']); }
    for (i = 0; i < d.allTableStyles.length; i++) {
        s = d.allTableStyles[i];
        out.table[s.name] = props(s, ['topBorderStrokeWeight', 'bottomBorderStrokeWeight', 'leftBorderStrokeWeight', 'rightBorderStrokeWeight'], ['bodyRegionCellStyle', 'leftColumnRegionCellStyle']);
    }
    for (i = 0; i < d.allCellStyles.length; i++) { s = d.allCellStyles[i]; out.cell[s.name] = props(s, CELL_PROPS, ['fillColor', 'appliedParagraphStyle']); }
    for (i = 0; i < d.swatches.length; i++) {
        s = d.swatches[i].getElements()[0];
        out.swatch[d.swatches[i].name] = tryGet(function () { return s.colorValue.join('/'); }, s.constructor.name);
    }
    return out;
}
function frameProps(f) {
    var o = props(f, FRAME_PROPS, ['fillColor', 'strokeColor']);
    if (f.constructor.name === 'TextFrame') {
        var t = f.textFramePreferences, x = props(t, TFP_PROPS, []);
        for (var k in x) if (x.hasOwnProperty(k)) o[k] = x[k];
        o.insets = tryGet(function () {
            var v = t.insetSpacing;
            return v instanceof Array ? [round2(v[0]), round2(v[1]), round2(v[2]), round2(v[3])].join('/') : String(v);
        }, null);
    }
    return o;
}
function cellProps(c) { return props(c, CELL_PROPS, ['fillColor', 'topEdgeStrokeColor', 'bottomEdgeStrokeColor']); }
function changed(a, b) {
    var out = [];
    for (var k in a) if (a.hasOwnProperty(k) && a[k] !== b[k]) out.push(k + ': ' + a[k] + ' (style: ' + b[k] + ')');
    return out;
}
function clearedText(p) {
    // Formatting of each character before and after clearing overrides. Character styles stay in place.
    // Clearing can merge ranges, so ranges cannot be compared one to one. Slow, but fine for one spread.
    var n = p.characters.length, before = [], count = 0, first = null, i;
    for (i = 0; i < n; i++) before.push(textProps(p.characters[i]));
    p.clearOverrides(OverrideType.ALL);
    for (i = 0; i < n; i++) {
        var diff = changed(before[i], textProps(p.characters[i]));
        if (diff.length) { count++; if (!first) first = diff; }
    }
    return count ? { characters: count, first: first } : null;
}

function shown(item) {
    if (!item.itemLayer.visible) return false;
    for (var x = item; x.hasOwnProperty('visible'); x = x.parent) {
        if (!x.visible) return false;
        if (x.parent.constructor.name !== 'Group') break;
    }
    return true;
}

function measure() {
    var d = openWork(ARGS.copy);
    try {
        var targets = targetPages(d), frames = [], items = [], stories = [], i, j, k, q, all = d.allPageItems;
        for (i = 0; i < all.length; i++) {
            var it = all[i].getElements()[0], pg = pageOf(it), type = it.constructor.name;
            if (type === 'Image' || type === 'PDF' || type === 'EPS' || type === 'Group') continue;
            if (it.parent.constructor.name === 'MasterSpread') continue;
            if (pg !== null && !targets[pg]) continue;
            var b = it.geometricBounds, g = tryGet(function () { return it.graphics[0].isValid ? it.graphics[0] : null; }, null), gb = null;
            if (g) { gb = g.geometricBounds; gb = [round2(gb[0]), round2(gb[1]), round2(gb[2]), round2(gb[3])]; }
            items.push(it);
            frames.push({ id: it.id, type: type, page: pg, bounds: [round2(b[0]), round2(b[1]), round2(b[2]), round2(b[3])],
                object_style: plainName(it.appliedObjectStyle), visible: shown(it), anchored: it.parent.constructor.name === 'Character' ? it.parent.parentStory.id : null,
                link: g ? tryGet(function () { return g.itemLink.name; }, 'embedded') : null, graphic_bounds: gb,
                story: type === 'TextFrame' ? it.parentStory.id : null, before: frameProps(it) });
        }
        var list = storiesIn(d, targets);
        for (i = 0; i < list.length; i++) {
            var s = list[i].story, row = { id: s.id, frames: list[i].frames, overset: s.overflows, paragraphs: [], tables: [] };
            for (j = 0; j < s.paragraphs.length; j++) row.paragraphs.push(readParagraph(s.paragraphs[j]));
            for (j = 0; j < s.tables.length; j++) {
                var t = s.tables[j], cells = [];
                for (k = 0; k < t.cells.length; k++) {
                    var c = t.cells[k], ps = [];
                    for (q = 0; q < c.paragraphs.length; q++) ps.push(readParagraph(c.paragraphs[q]));
                    cells.push({ name: c.name, text: String(c.contents), cell_style: plainName(c.appliedCellStyle), overset: c.overflows, paragraphs: ps, before: cellProps(c) });
                }
                row.tables.push({ table_style: plainName(t.appliedTableStyle), height: round2(t.height), cells: cells });
            }
            stories.push(row);
        }
        var defs = definitions(d);
        // Second pass: clear overrides in this copy and see what changes.
        for (i = 0; i < items.length; i++) {
            items[i].clearObjectStyleOverrides();
            frames[i].overrides = changed(frames[i].before, frameProps(items[i]));
        }
        for (i = 0; i < list.length; i++) {
            s = list[i].story;
            for (j = 0; j < s.tables.length; j++) for (k = 0; k < s.tables[j].cells.length; k++) {
                var cell = s.tables[j].cells[k], rec = stories[i].tables[j].cells[k];
                for (q = 0; q < cell.paragraphs.length; q++) rec.paragraphs[q].overrides = clearedText(cell.paragraphs[q]);
                cell.clearCellStyleOverrides(false);
                rec.overrides = changed(rec.before, cellProps(cell));
            }
            for (j = 0; j < s.paragraphs.length; j++) {
                var hasTable = stories[i].paragraphs[j].text.indexOf('\u0016') >= 0;
                stories[i].paragraphs[j].overrides = hasTable ? null : clearedText(s.paragraphs[j]);
            }
        }
        return { frames: frames, stories: stories, definitions: defs, pages: d.pages.length };
    } finally { d.close(SaveOptions.NO); }
}

function eachParagraph(d, fn) {
    // Last to first inside a story, so replacing text does not move the ones still to come.
    var targets = targetPages(d), list = storiesIn(d, targets);
    function ours(p) {
        // A story can run over from the sample pages. Overset text has no frame and is kept.
        var fs = tryGet(function () { return p.parentTextFrames; }, []);
        if (!fs.length) return true;
        for (var n = 0; n < fs.length; n++) { var pg = pageOf(fs[n]); if (pg === null || targets[pg]) return true; }
        return false;
    }
    for (var i = 0; i < list.length; i++) {
        var s = list[i].story, j, k, q;
        for (j = 0; j < s.tables.length; j++) for (k = 0; k < s.tables[j].cells.length; k++) {
            var c = s.tables[j].cells[k];
            for (q = c.paragraphs.length - 1; q >= 0; q--) if (ours(c.paragraphs[q])) fn(c.paragraphs[q]);
        }
        for (j = s.paragraphs.length - 1; j >= 0; j--) if (ours(s.paragraphs[j])) fn(s.paragraphs[j]);
    }
}
function trimmed(s) { return String(s).replace(/[\r\n]+$/, ''); }

function lookOf(p) {
    // Size and color of every printing character.
    var n = trimmed(p.contents).length, out = [];
    for (var i = 0; i < n; i++) out.push([p.characters[i].pointSize, plainName(p.characters[i].fillColor)]);
    return out;
}

function changePrice() {
    // Change one paragraph style and list the text that followed.
    var d = openWork(ARGS.copy);
    try {
        var style = null, i, before = [], rows = [], n = 0;
        for (i = 0; i < d.allParagraphStyles.length; i++) if (d.allParagraphStyles[i].name === ARGS.style) style = d.allParagraphStyles[i];
        if (!style) return { style_found: false, rows: [] };
        eachParagraph(d, function (p) { before.push(lookOf(p)); });
        var mark = d.colors.add({ name: 'Price test', model: ColorModel.PROCESS, space: ColorSpace.CMYK, colorValue: [0, 100, 100, 0] });
        style.pointSize = ARGS.size; style.fillColor = mark;
        eachParagraph(d, function (p) {
            var t = trimmed(p.contents), was = before[n++];
            if (!t.length) return;
            var now = lookOf(p), size = '', color = '', moved = false;
            for (var k = 0; k < now.length; k++) {
                size += now[k][0] === ARGS.size && was[k][0] !== ARGS.size ? '1' : '0';
                color += now[k][1] === 'Price test' ? '1' : '0';
                if (now[k][0] !== was[k][0] || now[k][1] !== was[k][1]) moved = true;
            }
            if (moved) rows.push({ text: String(p.contents).substring(0, now.length), size: size, color: color });
        });
        return { style_found: true, rows: rows };
    } finally { d.close(SaveOptions.NO); }
}

function oversetCells(list) {
    var out = [];
    for (var i = 0; i < list.length; i++) for (var j = 0; j < list[i].story.tables.length; j++) {
        var cells = list[i].story.tables[j].cells;
        for (var k = 0; k < cells.length; k++) if (cells[k].overflows) out.push(list[i].story.id + '/' + j + '/' + cells[k].name);
    }
    return out;
}
function swapPriceLine(p, t, used) {
    // A price that shares its paragraph with a label or another price: swap the pieces, right to left.
    var spots = [], i, at, hasPrice = false;
    for (i = 0; i < ARGS.swaps.length; i++) {
        var from = ARGS.swaps[i].from.join('');
        if (from.charAt(0) !== '$') continue;
        at = t.indexOf(from);
        if (at >= 0) { spots.push([at, from.length, ARGS.swaps[i].to.join('')]); used[i] = (used[i] || 0) + 1; hasPrice = true; }
    }
    var alone = t.toLowerCase().replace(/[: ]+$/, ''), label = false;
    for (i = 0; i < ARGS.labels.length; i++) if (alone === ARGS.labels[i][0]) label = true;
    if (!hasPrice && !label) return;
    for (i = 0; i < ARGS.labels.length; i++) {
        at = t.toLowerCase().indexOf(ARGS.labels[i][0]);
        // Longer labels come first in the list, so "sale" inside "sale price" is skipped.
        for (var k = 0; k < spots.length; k++) if (at >= spots[k][0] && at < spots[k][0] + spots[k][1]) at = -1;
        if (at >= 0) spots.push([at, ARGS.labels[i][0].length, ARGS.labels[i][1]]);
    }
    spots.sort(function (a, b) { return b[0] - a[0]; });
    for (i = 0; i < spots.length; i++) p.characters.itemByRange(spots[i][0], spots[i][0] + spots[i][1] - 1).contents = spots[i][2];
}
function swapLanguage() {
    // Replace each matched paragraph piece by piece. Each piece keeps the formatting of its first character.
    var d = openWork(ARGS.copy);
    try {
        var used = {}, missing = [], before = {}, overset = [], emphasis = [], i, hits = 0, list = storiesIn(d, targetPages(d));
        for (i = 0; i < list.length; i++) before[list[i].story.id] = list[i].story.overflows;
        var cellsBefore = oversetCells(list);
        eachParagraph(d, function (p) {
            var t = trimmed(p.contents).replace(/\n/g, ' ');
            for (var n = 0; n < ARGS.swaps.length; n++) {
                var w = ARGS.swaps[n];
                if (t !== w.from.join('')) continue;
                used[n] = (used[n] || 0) + 1; hits++;
                var end = t.length;
                for (var k = w.from.length - 1; k >= 0; k--) {
                    var start = end - w.from[k].length;
                    if (w.from[k].length) p.characters.itemByRange(start, end - 1).contents = w.to[k];
                    end = start;
                }
                return;
            }
            if (t.length <= 40) swapPriceLine(p, t, used);
        });
        for (i = 0; i < ARGS.swaps.length; i++) {
            var lack = ARGS.swaps[i].count - (used[i] || 0);
            if (lack > 0) missing.push(ARGS.swaps[i].from.join('').substring(0, 60) + ' x' + lack);
        }
        d.recompose();
        list = storiesIn(d, targetPages(d));
        for (i = 0; i < list.length; i++) {
            if (list[i].story.overflows && !before[list[i].story.id]) overset.push(String(list[i].story.contents).substring(0, 40));
        }
        eachParagraph(d, function (p) {
            var t = trimmed(p.contents);
            for (var n = 0; n < ARGS.swaps.length; n++) {
                var w = ARGS.swaps[n];
                if (w.to.length < 3 || t !== w.to.join('')) continue;
                var a = w.to[0].length, b = a + w.to[1].length - 1;
                emphasis.push({ text: w.to[1], before: p.characters[0].fontStyle, inside: p.characters[a].fontStyle,
                    inside_end: p.characters[b].fontStyle, after: p.characters[Math.min(b + 1, p.characters.length - 1)].fontStyle });
            }
        });
        var cellsAfter = oversetCells(list), newCells = [];
        for (i = 0; i < cellsAfter.length; i++) if ((',' + cellsBefore.join(',') + ',').indexOf(',' + cellsAfter[i] + ',') < 0) newCells.push(cellsAfter[i]);
        d.save(File(ARGS.save_as));
        return { replaced: hits, missing: missing, new_overset: overset, new_overset_cells: newCells, emphasis: emphasis };
    } finally { if (d.isValid) d.close(SaveOptions.NO); }
}
function readDefinitions() { var d = openWork(ARGS.copy); try { return definitions(d); } finally { d.close(SaveOptions.NO); } }
