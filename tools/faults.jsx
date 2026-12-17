// Plants one known fault in a copy of the reference spread, so the reader can be checked against it.
function findPara(d, text) {
    for (var i = 0; i < d.stories.length; i++) {
        var s = d.stories[i], j, k;
        for (j = 0; j < s.paragraphs.length; j++) if (trimmed(s.paragraphs[j].contents) === text) return s.paragraphs[j];
        for (j = 0; j < s.tables.length; j++) for (k = 0; k < s.tables[j].cells.length; k++) {
            if (trimmed(s.tables[j].cells[k].contents) === text) return s.tables[j].cells[k].paragraphs[0];
        }
    }
    throw new Error('not found: ' + text);
}
function frameOf(p) { return p.parentTextFrames[0]; }
function cellOf(p) { return p.parent; }
function picture(d, name) {
    for (var i = 0; i < d.links.length; i++) if (d.links[i].name === name) return d.links[i].parent.parent;
    throw new Error('no picture ' + name);
}

var PLANT = {
    none: function () {},
    size_by_hand: function (d) { findPara(d, 'DE-101').pointSize = 9; },
    part_of_price_by_hand: function (d) { findPara(d, ARGS.price).characters[2].fillColor = d.colors.itemByName('Catalog Ink'); },
    tracking_in_cell: function (d) { findPara(d, ARGS.cell_text).tracking = -20; },
    space_after_by_hand: function (d) { findPara(d, 'DE-101').spaceAfter = 4; },
    cell_fill: function (d) { cellOf(findPara(d, ARGS.cell_text)).fillColor = d.colors.itemByName('Catalog Teal'); },
    cell_inset: function (d) { cellOf(findPara(d, ARGS.cell_text)).topInset = 2; },
    frame_stroke: function (d) { var f = frameOf(findPara(d, 'DE-101')); f.strokeWeight = 1; f.strokeColor = d.colors.itemByName('Catalog Ink'); },
    frame_inset: function (d) { frameOf(findPara(d, 'DE-101')).textFramePreferences.insetSpacing = [2, 0, 0, 0]; },
    frame_moved: function (d) { frameOf(findPara(d, 'DE-101')).move(undefined, [0, 1]); },
    wrong_style: function (d) { findPara(d, 'DE-101').applyParagraphStyle(d.paragraphStyles.itemByName('Product Description'), true); },
    style_added: function (d) { d.paragraphStyles.add({ name: 'Sale Price' }); },
    style_changed: function (d) { d.paragraphStyles.itemByName('Price').leading = 16; },
    color_changed: function (d) { d.colors.itemByName('Catalog Teal').colorValue = [80, 30, 40, 20]; },
    overset: function (d) { var f = frameOf(findPara(d, 'DE-103')), b = f.geometricBounds; f.geometricBounds = [b[0], b[1], b[0] + 20, b[3]]; },
    picture_removed: function (d) { picture(d, 'DE-101.png').remove(); },
    text_changed: function (d) { findPara(d, 'DE-101').characters[3].contents = '9'; }
};
function plant() {
    var d = openWork(ARGS.copy);
    try { PLANT[ARGS.fault](d); d.save(); return true; } finally { d.close(SaveOptions.NO); }
}
