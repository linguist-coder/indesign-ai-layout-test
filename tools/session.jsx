// What Claude can reach during a run: read the document, run a script, see a page.
function openCopy() {
    var d = app.open(File(ARGS.doc_path), true);
    app.findTextPreferences = NothingEnum.NOTHING; app.changeTextPreferences = NothingEnum.NOTHING;
    app.findGrepPreferences = NothingEnum.NOTHING; app.changeGrepPreferences = NothingEnum.NOTHING;
    app.findObjectPreferences = NothingEnum.NOTHING; app.changeObjectPreferences = NothingEnum.NOTHING;
    var finders = ['findChangeTextOptions', 'findChangeGrepOptions', 'findChangeObjectOptions'];
    var flags = ['includeFootnotes', 'includeHiddenLayers', 'includeLockedLayersForFind', 'includeLockedStoriesForFind', 'includeMasterPages', 'caseSensitive', 'wholeWord'];
    for (var i = 0; i < finders.length; i++) for (var j = 0; j < flags.length; j++) tryGet(function () { app[finders[i]][flags[j]] = false; }, null);
    return { doc_id: d.id, version: app.version, open_documents: app.documents.length };
}
function closeCopy() { var d = getDoc(); try { if (ARGS.save) d.save(); } finally { d.close(SaveOptions.NO); } return { closed: true }; }

function styleNames(all) {
    var out = [];
    for (var i = 0; i < all.length; i++) if (all[i].name.charAt(0) !== '[') out.push(all[i].name);
    return out;
}
function paraFacts(d) {
    var out = [], all = d.allParagraphStyles;
    for (var i = 0; i < all.length; i++) {
        var s = all[i]; if (s.name.charAt(0) === '[') continue;
        out.push({ name: s.name, font: tryGet(function () { return s.appliedFont.fontFamily; }, null), font_style: String(s.fontStyle),
            size_pt: s.pointSize, leading_pt: s.leading === Leading.AUTO ? 'auto' : s.leading, color: plainName(s.fillColor) });
    }
    return out;
}
function readState() {
    var d = getDoc(), pages = [], i, j;
    for (i = 0; i < d.pages.length; i++) {
        var p = d.pages[i], items = [], all = p.pageItems;
        for (j = 0; j < all.length; j++) {
            var it = all[j].getElements()[0], b = it.geometricBounds;
            items.push({ id: it.id, type: it.constructor.name, bounds: [round2(b[0]), round2(b[1]), round2(b[2]), round2(b[3])],
                object_style: plainName(it.appliedObjectStyle),
                text: it.hasOwnProperty('contents') ? String(it.contents).substring(0, 60) : null,
                overset: it.hasOwnProperty('overflows') ? it.overflows : null,
                link: tryGet(function () { return it.allGraphics[0].itemLink.name; }, null) });
        }
        var g = [], guides = tryGet(function () { return p.appliedMaster.pages[p.side === PageSideOptions.RIGHT_HAND ? 1 : 0].guides; }, []);
        for (j = 0; j < guides.length; j++) g.push({ direction: guides[j].orientation === HorizontalOrVertical.HORIZONTAL ? 'horizontal' : 'vertical', at: round2(guides[j].location) });
        var m = p.marginPreferences;
        pages.push({ name: p.name, side: p.side === PageSideOptions.RIGHT_HAND ? 'right' : 'left', parent: tryGet(function () { return p.appliedMaster.name; }, null),
            margins: { top: m.top, bottom: m.bottom, left: round2(m.left), right: round2(m.right), columns: m.columnCount, gutter: round2(m.columnGutter) },
            parent_guides: g, items: items });
    }
    var sw = [];
    for (i = 0; i < d.swatches.length; i++) sw.push(d.swatches[i].name);
    return { page_size: [d.documentPreferences.pageWidth, d.documentPreferences.pageHeight], pages: pages,
        paragraph_styles: paraFacts(d), character_styles: styleNames(d.allCharacterStyles), object_styles: styleNames(d.allObjectStyles),
        table_styles: styleNames(d.allTableStyles), cell_styles: styleNames(d.allCellStyles), swatches: sw };
}
function viewPage() {
    var d = getDoc(), p = d.pages.itemByName(ARGS.page);
    if (!p.isValid) throw new Error('no page named ' + ARGS.page);
    var x = app.pngExportPreferences, saved = { a: x.pngExportRange, b: x.pageString, c: x.exportResolution, e: x.exportingSpread };
    try {
        x.pngExportRange = PNGExportRangeEnum.EXPORT_RANGE; x.exportingSpread = false;
        x.exportResolution = ARGS.dpi; x.pageString = '+' + (p.documentOffset + 1);
        d.exportFile(ExportFormat.PNG_FORMAT, File(ARGS.png), false);
    } finally { x.pngExportRange = saved.a; x.pageString = saved.b; x.exportResolution = saved.c; x.exportingSpread = saved.e; }
    return { page: p.name };
}
