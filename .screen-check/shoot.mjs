import { chromium } from 'playwright-core';
import { mkdirSync, writeFileSync } from 'node:fs';
const [name, base] = process.argv.slice(2);
const out = `../out/${name}`; mkdirSync(out, { recursive: true });
const farmer = { id: 'me', name: 'Gita Devi', phone: '9000000000', phoneVerified: true, lang: 'hi', state: 'Bihar', district: 'Patna', crops: 'wheat' };
const pages = ['index', 'login', 'dashboard', 'chat', 'scan-crop', 'expert', 'market', 'disease-db', 'field', 'farm', 'insurance-claim', 'drone-machinery', 'scan-livestock', 'learn', 'community', 'notifications', 'alert-detail', 'profile', 'more', 'admin', 'onboarding'];
const sizes = { phone: { viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, deviceScaleFactor: 1.5 }, desktop: { viewport: { width: 1280, height: 800 } } };
for (let i = 0; i < 40; i += 1) { try { if ((await fetch(`${base}/api/health`)).ok) break; } catch {} await new Promise((r) => setTimeout(r, 500)); }
const browser = await chromium.launch({ channel: 'chrome' });
const report = {};
async function context(size) {
  const c = await browser.newContext({ ...sizes[size], locale: 'hi-IN', timezoneId: 'Asia/Kolkata', serviceWorkers: 'block' });
  await c.addInitScript((f) => { if (location.pathname.endsWith('login.html') || location.pathname.endsWith('onboarding.html')) return; localStorage.setItem('agro_auth_version', 'v2_fresh_login'); localStorage.setItem('agro_profile_mirror', JSON.stringify(f)); }, farmer);
  return c;
}
async function measure(p) {
  return p.evaluate(() => {
    const w = document.documentElement.clientWidth, wide = [], clipped = [];
    for (const el of document.querySelectorAll('body *')) {
      const r = el.getBoundingClientRect(); if (!r.width || !r.height) continue;
      const cs = getComputedStyle(el); if (cs.visibility === 'hidden' || cs.position === 'fixed') continue;
      let scroller = false; for (let q = el.parentElement; q; q = q.parentElement) { const o = getComputedStyle(q).overflowX; if (o !== 'visible') { scroller = true; break; } }
      if (!scroller && r.right > w + 2) wide.push(`${el.tagName}.${String(el.className).slice(0, 40)} ${Math.round(r.right)}`);
      if (/BUTTON|H1|H2|H3/.test(el.tagName) && cs.overflow === 'hidden' && el.scrollWidth > el.clientWidth + 4) clipped.push(`${el.tagName}: ${el.textContent.trim().slice(0, 40)}`);
    }
    return { pageWidth: document.documentElement.scrollWidth, height: document.documentElement.scrollHeight, wide: wide.slice(0, 6), clipped: clipped.slice(0, 6) };
  });
}
async function open(c, page, size) {
  const p = await c.newPage(); const errors = [];
  p.on('pageerror', (e) => errors.push(e.message.slice(0, 200)));
  p.on('console', (m) => { if (/ReferenceError|TypeError/.test(m.text())) errors.push(m.text().slice(0, 200)); });
  p.on('dialog', (d) => d.dismiss().catch(() => {}));
  await p.goto(`${base}/${page === 'index' ? 'index.html' : `pages/${page}.html`}`, { waitUntil: 'load', timeout: 25000 }).catch((e) => errors.push(e.message.slice(0, 120)));
  await p.waitForTimeout(3000);
  return { p, errors };
}
const shot = (p, file, full = false) => p.screenshot({ path: `${out}/${file}.jpg`, type: 'jpeg', quality: 72, fullPage: full }).catch((e) => console.log('shot', file, e.message.slice(0, 100)));
async function pool(items, n, fn) { const q = [...items]; await Promise.all(Array.from({ length: n }, async () => { while (q.length) await fn(q.shift()); })); }
for (const size of ['phone', 'desktop']) {
  const c = await context(size);
  await pool(pages, 4, async (page) => {
    const { p, errors } = await open(c, page, size);
    report[`${size}/${page}`] = { errors, ...(await measure(p).catch(() => ({}))) };
    await shot(p, `${size}__${page}`); if (size === 'phone') await shot(p, `full__${page}`, true);
    await p.close();
  });
  await c.close();
}
const c = await context('phone');
const steps = {
  chat: async (p) => { await p.evaluate(() => window.handleSend('गेहूं में पीला रतुआ का इलाज क्या है?')); await p.waitForTimeout(4000); await shot(p, 'do__chat-answer'); },
  expert: async (p) => { await p.locator('.btnBookDoctorVisit').first().click({ timeout: 4000 }); await p.waitForTimeout(700); await shot(p, 'do__booking'); await p.locator('#btnConfirmDoctorBooking').click({ timeout: 4000 }); await p.waitForTimeout(700); await shot(p, 'do__booking-done'); },
  market: async (p) => { await p.locator('#tabSell').click({ timeout: 4000 }); await p.waitForTimeout(500); await shot(p, 'do__sell'); },
  'scan-livestock': async (p) => { await p.locator('#tabMuzzle, [id*=Muzzle]').first().click({ timeout: 4000 }); await p.locator('#btnScanMuzzle').click({ timeout: 4000 }); await p.waitForTimeout(1800); await shot(p, 'do__muzzle', true); },
  'scan-crop': async (p) => {
    await p.locator('#galleryInput').setInputFiles('leaf.jpg'); await p.waitForTimeout(1500); await shot(p, 'do__scan-photo');
    await p.evaluate(() => window.startAIDiagnosisPipeline()); await p.waitForTimeout(9000); await shot(p, 'do__scan-result'); await shot(p, 'do__scan-result-full', true);
    await p.evaluate(() => window.openIcarCertModal()); await p.waitForTimeout(800); await shot(p, 'do__scan-report');
  },
};
await pool(Object.keys(steps), 3, async (page) => {
  const { p, errors } = await open(c, page, 'phone');
  try { await steps[page](p); } catch (e) { errors.push(`step: ${e.message.slice(0, 160)}`); }
  report[`do/${page}`] = { errors }; await p.close();
});
writeFileSync(`${out}/report.json`, JSON.stringify(report, null, 1)); await browser.close();
