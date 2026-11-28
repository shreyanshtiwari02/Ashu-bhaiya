// Usage: node render.js <in.html> <out.pdf> "<footer text>"
// Renders with the preinstalled Playwright Chromium; internal #links stay clickable in the PDF.
const { chromium } = require('playwright');
(async () => {
  const [, , inHtml, outPdf, foot] = process.argv;
  const b = await chromium.launch(); const pg = await b.newPage();
  await pg.goto('file://' + require('path').resolve(inHtml));
  await pg.evaluate(() => document.fonts.ready);
  await pg.pdf({ path: outPdf, format: 'A4', printBackground: true, displayHeaderFooter: true,
    headerTemplate: '<span></span>',
    footerTemplate: `<div style="font-size:8px;width:100%;text-align:center;color:#8a93a6;font-family:Poppins">${foot} — <span class="pageNumber"></span>/<span class="totalPages"></span></div>`,
    margin: { top: '14mm', bottom: '16mm', left: '13mm', right: '13mm' } });
  await b.close();
})();
