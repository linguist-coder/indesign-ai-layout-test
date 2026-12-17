// Builds the blank document, the template, the sample spread and the reference spread.
var MM = { left: 15, col: 170 / 3, gut: 5, rows: [35, 119, 203], rowH: 78, textH: 50, specTop: 54 };
function colX(i) { return MM.left + i * (MM.col + MM.gut); }

function newDoc() {
    var d = app.documents.add(false);
    with (d.viewPreferences) {
        horizontalMeasurementUnits = MeasurementUnits.MILLIMETERS;
        verticalMeasurementUnits = MeasurementUnits.MILLIMETERS;
        rulerOrigin = RulerOrigin.PAGE_ORIGIN;
    }
    with (d.documentPreferences) {
        pageWidth = 210; pageHeight = 297; facingPages = true; pagesPerDocument = 1;
        documentBleedUniformSize = true; documentBleedTopOffset = 3;
    }
    d.textPreferences.typographersQuotes = false;
    d.sections[0].continueNumbering = false;
    d.sections[0].pageNumberStart = 2;
    d.pages.add(LocationOptions.AT_END);
    return d;
}

function swatch(d, name, cmyk) {
    return d.colors.add({ name: name, model: ColorModel.PROCESS, space: ColorSpace.CMYK, colorValue: cmyk });
}

function pStyle(d, name, props) {
    var s = d.paragraphStyles.add({ name: name });
    s.basedOn = d.paragraphStyles.itemByName('$ID/[No paragraph style]');
    s.appliedFont = app.fonts.itemByName('Arial\tRegular');
    s.hyphenation = false;
    s.alignToBaseline = false;
    s.appliedLanguage = app.languagesWithVendors.itemByName('English: USA');
    for (var k in props) s[k] = props[k];
    return s;
}

function addStyles(d) {
    var teal = swatch(d, 'Catalog Teal', [80, 30, 40, 10]);
    var ink = swatch(d, 'Catalog Ink', [70, 45, 40, 60]);
    var grey = swatch(d, 'Catalog Grey', [10, 5, 5, 45]);
    var panel = swatch(d, 'Catalog Panel', [8, 2, 4, 0]);
    var bold = app.fonts.itemByName('Arial\tBold');
    pStyle(d, 'Section Title', { appliedFont: bold, pointSize: 26, leading: 30, fillColor: teal });
    pStyle(d, 'Product Name', { appliedFont: bold, pointSize: 14, leading: 17, fillColor: ink, spaceAfter: 1 });
    pStyle(d, 'Product Code', { pointSize: 8, leading: 10, fillColor: grey, spaceAfter: 1.5 });
    pStyle(d, 'Product Description', { pointSize: 9, leading: 12, fillColor: ink, spaceAfter: 1.5 });
    pStyle(d, 'Price', { appliedFont: bold, pointSize: 14, leading: 17, fillColor: teal });
    pStyle(d, 'Spec Label', { appliedFont: bold, pointSize: 8, leading: 10, fillColor: ink });
    pStyle(d, 'Spec Value', { pointSize: 8, leading: 10, fillColor: ink });
    pStyle(d, 'Page Number', { pointSize: 8, leading: 10, fillColor: grey });
    var key = d.characterStyles.add({ name: 'Key Detail' });
    key.fontStyle = 'Bold';

    function cellStyle(name, para, fill) {
        var c = d.cellStyles.add({ name: name });
        c.appliedParagraphStyle = d.paragraphStyles.itemByName(para);
        c.topInset = 1; c.bottomInset = 1; c.leftInset = 2; c.rightInset = 2;
        c.verticalJustification = VerticalJustification.CENTER_ALIGN;
        c.fillColor = fill;
        c.topEdgeStrokeWeight = 0.5; c.topEdgeStrokeColor = grey; c.leftEdgeStrokeWeight = 0; c.rightEdgeStrokeWeight = 0;
        c.bottomEdgeStrokeWeight = 0.5; c.bottomEdgeStrokeColor = grey;
        return c;
    }
    var label = cellStyle('Spec Label Cell', 'Spec Label', panel);
    var value = cellStyle('Spec Value Cell', 'Spec Value', d.swatches.itemByName('None'));
    var t = d.tableStyles.add({ name: 'Spec Table' });
    t.bodyRegionCellStyle = value;
    t.leftColumnRegionCellStyle = label;
    t.topBorderStrokeWeight = 0.5; t.topBorderStrokeColor = grey;
    t.bottomBorderStrokeWeight = 0.5; t.bottomBorderStrokeColor = grey;
    t.leftBorderStrokeWeight = 0; t.rightBorderStrokeWeight = 0;
    t.spaceBefore = 0; t.spaceAfter = 0;

    function objStyle(name, isImage) {
        var o = d.objectStyles.add({ name: name });
        o.enableFill = true; o.fillColor = d.swatches.itemByName('None');
        o.enableStroke = true; o.strokeColor = d.swatches.itemByName('None'); o.strokeWeight = 0;
        if (isImage) {
            o.enableFrameFittingOptions = true;
            o.frameFittingOptions.fittingOnEmptyFrame = EmptyFrameFittingOptions.FILL_PROPORTIONALLY;
            o.frameFittingOptions.fittingAlignment = AnchorPoint.CENTER_ANCHOR;
        } else {
            o.enableTextFrameGeneralOptions = true;
            o.textFramePreferences.insetSpacing = [0, 0, 0, 0];
            o.textFramePreferences.verticalJustification = VerticalJustification.TOP_ALIGN;
        }
        return o;
    }
    objStyle('Product Image', true);
    objStyle('Product Text', false);
    objStyle('Spec Frame', false);
    objStyle('Section Title Frame', false);
}

function addParent(d) {
    var m = d.masterSpreads[0];
    m.namePrefix = 'A'; m.baseName = 'Catalog';
    for (var i = 0; i < m.pages.length; i++) {
        var p = m.pages[i];
        p.marginPreferences.properties = { top: 35, bottom: 16, left: 15, right: 15, columnCount: 3, columnGutter: 5 };
        // Every edge that is scored has a guide, so all template conditions can find it.
        var at = i === 0 ? [15, 27] : [];
        for (var r = 0; r < 3; r++) at.push(MM.rows[r], MM.rows[r] + MM.textH, MM.rows[r] + MM.specTop, MM.rows[r] + MM.rowH);
        for (r = 0; r < at.length; r++) p.guides.add(undefined, { orientation: HorizontalOrVertical.HORIZONTAL, location: at[r] });
        var f = p.textFrames.add({ geometricBounds: [285, 15, 290, 195] });
        f.contents = SpecialCharacters.AUTO_PAGE_NUMBER;
        f.paragraphs[0].appliedParagraphStyle = d.paragraphStyles.itemByName('Page Number');
        f.paragraphs[0].justification = Justification.AWAY_FROM_BINDING_SIDE;
    }
    for (i = 0; i < d.pages.length; i++) d.pages[i].appliedMaster = m;
}

function put(page, kind, bounds) {
    var f = page.textFrames.add({ geometricBounds: bounds });
    f.applyObjectStyle(page.parent.parent.objectStyles.itemByName(kind), true, true);
    return f;
}

function layProducts(d, pages, data, images) {
    var ps = d.paragraphStyles, title = put(pages[0], 'Section Title Frame', [15, 15, 27, 195]);
    title.contents = data.title;
    title.paragraphs[0].applyParagraphStyle(ps.itemByName('Section Title'), true);
    for (var i = 0; i < data.products.length; i++) {
        var p = data.products[i], page = pages[Math.floor(i / 3)], y = MM.rows[i % 3];
        if (p.image) {
            var im = page.rectangles.add({ geometricBounds: [y, colX(0), y + MM.rowH, colX(0) + MM.col] });
            im.applyObjectStyle(d.objectStyles.itemByName('Product Image'), true, true);
            im.place(File(images + '/' + p.image));
        }
        var tf = put(page, 'Product Text', [y, colX(1), y + MM.textH, 195]);
        var parts = p.description.split('**');
        var lines = [p.name, p.code, parts.join(''), p.price], names = ['Product Name', 'Product Code', 'Product Description', 'Price'];
        if (p.sale_price) { lines.push('Sale ' + p.sale_price); names.push('Price'); }
        tf.contents = lines.join('\r');
        for (var k = 0; k < lines.length; k++) tf.parentStory.paragraphs[k].applyParagraphStyle(ps.itemByName(names[k]), true);
        tf.parentStory.paragraphs[2].characters.itemByRange(parts[0].length, parts[0].length + parts[1].length - 1)
            .applyCharacterStyle(d.characterStyles.itemByName('Key Detail'));
        var sf = put(page, 'Spec Frame', [y + MM.specTop, colX(1), y + MM.rowH, 195]);
        var t = sf.insertionPoints[0].tables.add({ bodyRowCount: p.specs.length, columnCount: 2, headerRowCount: 0 });
        t.appliedTableStyle = d.tableStyles.itemByName('Spec Table');
        t.columns[0].width = 35; t.columns[1].width = 195 - colX(1) - 35;
        for (var r = 0; r < p.specs.length; r++) for (var c = 0; c < 2; c++) {
            t.rows[r].cells[c].contents = p.specs[r][c];
            t.rows[r].cells[c].appliedCellStyle = d.cellStyles.itemByName(c ? 'Spec Value Cell' : 'Spec Label Cell');
            t.rows[r].cells[c].clearCellStyleOverrides(true);
        }
        t.rows.everyItem().autoGrow = true;
        t.rows.everyItem().minimumHeight = 5.5;
    }
}

function saveAs(d, name) {
    d.save(File(ARGS.out + '/' + name + '.indd'));
    d.exportFile(ExportFormat.INDESIGN_MARKUP, File(ARGS.out + '/' + name + '.idml'), false);
}

function pagesFrom(d, start) { return [d.pages[start], d.pages[start + 1]]; }

function buildAll() {
    var made = [], d, jobs = ARGS.jobs;
    for (var i = 0; i < jobs.length; i++) {
        d = newDoc();
        try {
            var name = jobs[i];
            if (name !== 'blank') { addStyles(d); addParent(d); }
            if (name === 'template_revised') {
                // The style that was missing: an old price next to a sale price.
                d.characterStyles.add({ name: 'Former Price', fillColor: d.colors.itemByName('Catalog Grey'), strikeThru: true });
            }
            if (name === 'template_sample') {
                layProducts(d, pagesFrom(d, 0), ARGS.sample, ARGS.images);
                d.pages.add(LocationOptions.AT_END); d.pages.add(LocationOptions.AT_END);
            }
            if (name === 'reference') layProducts(d, pagesFrom(d, 0), ARGS.test, ARGS.images);
            if (name === 'reference_practice') layProducts(d, pagesFrom(d, 0), ARGS.practice, ARGS.images);
            saveAs(d, name);
            var over = [];
            for (var s = 0; s < d.stories.length; s++) if (d.stories[s].overflows) over.push(d.stories[s].contents.substring(0, 30));
            var spreads = [];
            for (s = 0; s < d.spreads.length; s++) spreads.push(d.spreads[s].pages.length);
            made.push({ name: name, pages: d.pages.length, spreads: spreads, overset: over });
        } finally { if (d.isValid) d.close(SaveOptions.NO); }
    }
    return made;
}
