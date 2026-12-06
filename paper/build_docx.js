// Build an IEEE-style two-column .docx from paper/final.md
// Markdown subset: "# " title, first lines after title = authors (until blank), "## " section, "### " subsection,
// "1. " numbered items, "| a | b |" tables (first row header; next row separator), "![caption](path)" figures,
// "Table: caption" line before a table. Bold via **x**.
const fs = require('fs'), path = require('path');
const d = require('docx');
const { Document, Packer, Paragraph, TextRun, ImageRun, Table, TableRow, TableCell, WidthType, AlignmentType,
        SectionType, HeadingLevel, BorderStyle, ShadingType, LevelFormat } = d;
const [src, out] = process.argv.slice(2);
const root = path.dirname(src);
const lines = fs.readFileSync(src, 'utf8').split('\n');
const FONT = 'Times New Roman', COLW = 4896; // column width in DXA: (12240 - 2*1080 - 288)/2 ~ 4896 on Letter with 0.75in margins

function runs(text, base = {}) {
  const parts = text.split(/(\*\*[^*]+\*\*)/g).filter(Boolean);
  return parts.map(p => p.startsWith('**') ? new TextRun({ text: p.slice(2, -2), bold: true, font: FONT, ...base })
                                           : new TextRun({ text: p, font: FONT, ...base }));
}
function para(text, opts = {}) {
  return new Paragraph({ children: runs(text, opts.run || {}), alignment: opts.align || AlignmentType.JUSTIFIED,
    spacing: { before: 0, after: 60, line: 228 }, indent: opts.indent, ...opts.p });
}
function pngSize(file) { const b = fs.readFileSync(file); return [b.readUInt32BE(16), b.readUInt32BE(20)]; }
function figure(file, caption, n, Wpt = 238) {
  const f = path.resolve(root, file); const [w, h] = pngSize(f);
  const W = Wpt, H = Math.round(W * h / w);         // 3.3 in at 72 pt/in -> docx-js uses pixels at 96 dpi; 318 px ~ 3.3 in
  return [new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 120, after: 40 }, keepNext: true,
            children: [new ImageRun({ type: 'png', data: fs.readFileSync(f), transformation: { width: Math.round(W * 4 / 3), height: Math.round(H * 4 / 3) } })] }),
          new Paragraph({ alignment: AlignmentType.JUSTIFIED, spacing: { before: 0, after: 160 },
            children: [new TextRun({ text: `Fig. ${n}. `, bold: true, size: 16, font: FONT }), ...runs(caption, { size: 16 })] })];
}
function table(rows, caption, n) {
  const ncol = rows[0].length, cw = Math.floor(COLW / ncol), border = { style: BorderStyle.SINGLE, size: 4, color: '808080' };
  const borders = { top: border, bottom: border, left: border, right: border };
  const t = new Table({ width: { size: cw * ncol, type: WidthType.DXA }, columnWidths: Array(ncol).fill(cw),
    rows: rows.map((r, i) => new TableRow({ tableHeader: i === 0, children: r.map(c => new TableCell({
      width: { size: cw, type: WidthType.DXA }, borders, margins: { top: 30, bottom: 30, left: 50, right: 50 },
      shading: i === 0 ? { type: ShadingType.CLEAR, fill: 'E8E8E8', color: 'auto' } : undefined,
      children: [new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 0, after: 0 },
        children: runs(c.trim(), { size: 15, bold: i === 0 }) })] })) })) });
  return [new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 120, after: 60 }, keepNext: true,
            children: [new TextRun({ text: `TABLE ${['I','II','III','IV','V','VI'][n - 1]}`, size: 16, font: FONT }), new TextRun({ text: '', break: 1 }),
                       ...runs(caption.toUpperCase(), { size: 16 })] }), t,
          new Paragraph({ spacing: { before: 0, after: 120 }, children: [] })];
}

let title = '', authors = [], i = 0;
for (; i < lines.length; i++) if (lines[i].startsWith('# ')) { title = lines[i].slice(2); i++; break; }
for (; i < lines.length && lines[i].trim(); i++) authors.push(lines[i].trim());
const head = [new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 0, after: 200 },
                children: [new TextRun({ text: title, size: 44, font: FONT })] }),
              ...authors.map((a, k) => new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 0, after: k === authors.length - 1 ? 240 : 40 },
                children: [new TextRun({ text: a, size: k === 0 ? 22 : 18, italics: k > 0, font: FONT })] }))];
const segs = []; let body = []; let fig = 0, tab = 0, pendingCap = null, numbered = 0;
for (; i < lines.length; i++) {
  const l = lines[i];
  if (!l.trim()) continue;
  if (l.startsWith('## ')) {
    const t = l.slice(3);
    if (t === 'Abstract') { i++; while (!lines[i].trim()) i++;
      body.push(new Paragraph({ alignment: AlignmentType.JUSTIFIED, spacing: { after: 100, line: 228 },
        children: [new TextRun({ text: 'Abstract—', bold: true, italics: true, size: 18, font: FONT }), ...runs(lines[i], { size: 18, bold: true })] })); continue; }
    body.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 200, after: 80 }, keepNext: true,
      children: [new TextRun({ text: t.toUpperCase().replace(/^([IVX]+)\. /, '$1. '), size: 20, font: FONT, smallCaps: false })] }));
    numbered = 0; continue;
  }
  if (l.startsWith('### ')) { body.push(new Paragraph({ spacing: { before: 100, after: 40 }, keepNext: true,
      children: [new TextRun({ text: l.slice(4), italics: true, size: 20, font: FONT })] })); continue; }
  if (l.startsWith('Index Terms:')) { body.push(new Paragraph({ alignment: AlignmentType.JUSTIFIED, spacing: { after: 120 },
      children: [new TextRun({ text: 'Index Terms—', bold: true, italics: true, size: 18, font: FONT }), ...runs(l.slice(12).trim(), { size: 18, bold: true })] })); continue; }
  if (l.startsWith('Table: ')) { pendingCap = l.slice(7); continue; }
  const m = l.match(/^!\[(.*)\]\((.*)\)$/);
  if (m && m[1].startsWith('wide|')) { segs.push(body); segs.push({ wide: figure(m[2], m[1].slice(5), ++fig, 470) }); body = []; continue; }
  if (m) { body.push(...figure(m[2], m[1], ++fig)); continue; }
  if (l.startsWith('|')) { const rows = []; while (i < lines.length && lines[i].startsWith('|')) {
      if (!/^\|[\s:-]+\|/.test(lines[i]) || /[A-Za-z0-9]/.test(lines[i])) rows.push(lines[i].split('|').slice(1, -1)); i++; }
    i--; body.push(...table(rows, pendingCap || '', ++tab)); pendingCap = null; continue; }
  const nm = l.match(/^(\d+)\. (.*)$/);
  if (nm) { body.push(para(`${nm[1]}) ${nm[2]}`, { run: { size: 20 }, indent: { left: 240, hanging: 240 } })); continue; }
  if (/^\[\d+\]/.test(l)) { body.push(para(l, { run: { size: 16 }, align: AlignmentType.LEFT, indent: { left: 360, hanging: 360 } })); continue; }
  body.push(para(l, { run: { size: 20 }, indent: { firstLine: 202 } }));
}
const page = { size: { width: 12240, height: 15840 }, margin: { top: 1080, bottom: 1080, left: 1080, right: 1080 } };
const doc = new Document({ creator: 'lakeaudit', title,
  styles: { default: { document: { run: { font: FONT, size: 20 } } } },
  sections: [{ properties: { page, type: SectionType.CONTINUOUS }, children: head },
             ...segs.concat([body]).filter(x => x.wide || x.length).map(x => x.wide
               ? { properties: { page, type: SectionType.CONTINUOUS, column: { count: 1 } }, children: x.wide }
               : { properties: { page, type: SectionType.CONTINUOUS, column: { count: 2, space: 288 } }, children: x })] });
Packer.toBuffer(doc).then(b => { fs.writeFileSync(out, b); console.log('wrote', out, b.length, 'bytes', fig, 'figures', tab, 'tables'); });
