// Renders GS_Paper2_Notes_Bilingual.html to PDF with the preinstalled Playwright Chromium.
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const dir = __dirname;
  const b = await chromium.launch(); const pg = await b.newPage();
  await pg.goto('file://' + path.join(dir, 'GS_Paper2_Notes_Bilingual.html'));
  await pg.evaluate(() => document.fonts.ready);
  await pg.pdf({ path: path.join(dir, 'GS_Paper2_Notes_Bilingual.pdf'), format: 'A4', printBackground: true,
    displayHeaderFooter: true, headerTemplate: '<span></span>',
    footerTemplate: '<div style="font-size:8px;width:100%;text-align:center;color:#8a93a6;font-family:Poppins">GS Paper II · Part A · Bilingual Notes · द्विभाषी नोट्स — <span class="pageNumber"></span>/<span class="totalPages"></span></div>',
    margin: { top: '14mm', bottom: '16mm', left: '13mm', right: '13mm' } });
  await b.close();
})();
