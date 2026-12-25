// Opens every screen in a simulated browser and fails if a script throws.
// jsdom runs the scripts but draws nothing, so this can't catch layout problems.
import assert from 'node:assert/strict';
import { createServer } from 'node:http';
import { existsSync, readdirSync, readFileSync, statSync } from 'node:fs';
import { webcrypto } from 'node:crypto';
import path from 'node:path';
import { after, before, test } from 'node:test';
import { fileURLToPath } from 'node:url';
import esbuild from 'esbuild';
import { IDBFactory, IDBKeyRange } from 'fake-indexeddb';
import { JSDOM, VirtualConsole } from 'jsdom';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..');
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json' };
const FARMER = { id: 'me', name: 'Test Farmer', phone: '9000000000', phoneVerified: true, lang: 'hi', state: 'Bihar', district: 'Patna' };

let server;
let base;

before(async () => {
  // Static files only. Every API call fails, so the pages are also tested without their server.
  server = createServer((req, res) => {
    const file = path.join(ROOT, decodeURIComponent(new URL(req.url, 'http://x').pathname));
    if (req.url.startsWith('/api/') || !file.startsWith(ROOT) || !existsSync(file) || statSync(file).isDirectory()) {
      res.writeHead(503).end();
      return;
    }
    res.writeHead(200, { 'Content-Type': TYPES[path.extname(file)] || 'application/octet-stream' }).end(readFileSync(file));
  });
  await new Promise((resolve) => { server.listen(0, '127.0.0.1', resolve); });
  base = `http://127.0.0.1:${server.address().port}`;
});
after(() => server.close());

const wait = (ms) => new Promise((resolve) => { setTimeout(resolve, ms); });

function fakeCanvas() {
  const special = {
    measureText: () => ({ width: 10 }),
    getImageData: (x, y, w = 1, h = 1) => ({ data: new Uint8ClampedArray(4 * w * h), width: w, height: h }),
    createImageData: (w = 1, h = 1) => ({ data: new Uint8ClampedArray(4 * w * h), width: w, height: h }),
    createLinearGradient: () => ({ addColorStop() {} }),
    createRadialGradient: () => ({ addColorStop() {} }),
  };
  return new Proxy({}, { get: (t, k) => t[k] ?? special[k] ?? (() => {}), set: (t, k, v) => { t[k] = v; return true; } });
}

/** Loads a page as a signed-in farmer. `api` answers /api calls by path, with `httpStatus` for a refusal. */
async function open(page, { api = {} } = {}) {
  const file = path.join(ROOT, page);
  const errors = [];
  const calls = [];
  const queries = [];
  const modules = [];
  let html = readFileSync(file, 'utf8').replace(/<script\s+type="module"[^>]*>([\s\S]*?)<\/script>/g, (_, code) => {
    modules.push(code);
    return '';
  });
  // jsdom can't run JavaScript modules, so each one is bundled into a plain script. They go
  // at the end of the page, where a browser would run them: after parsing, before DOMContentLoaded.
  for (const code of modules) {
    const bundle = await esbuild.build({
      stdin: { contents: code, resolveDir: path.dirname(file) },
      bundle: true, write: false, format: 'iife', logLevel: 'silent',
    });
    const script = `<script>${bundle.outputFiles[0].text.replaceAll('</script', '<\\/script')}</script>`;
    html = html.replace('</body>', () => `${script}</body>`);
  }

  const virtualConsole = new VirtualConsole();
  virtualConsole.on('jsdomError', (e) => {
    const text = String(e.detail?.stack || e.cause?.stack || e.stack || e);
    if (!/Not implemented|Could not load/.test(text)) errors.push(text.split('\n').slice(0, 3).join('\n'));
  });
  virtualConsole.on('warn', (...args) => {
    const text = args.map(String).join(' ');
    if (/ReferenceError|TypeError|SyntaxError/.test(text)) errors.push(text);
  });
  const onRejection = (reason) => errors.push(`Unhandled rejection: ${reason?.stack || reason}`);
  process.on('unhandledRejection', onRejection);

  const { window } = new JSDOM(html, {
    url: `${base}/${page}`,
    runScripts: 'dangerously',
    resources: 'usable',
    pretendToBeVisual: true,
    virtualConsole,
    beforeParse(w) {
      Object.assign(w, {
        indexedDB: new IDBFactory(), IDBKeyRange, Response, Request, Headers, AbortController, structuredClone, TextEncoder, TextDecoder,
        fetch: async (input, options) => {
          const url = new URL(input, w.location.href);
          if (url.origin !== base) throw new TypeError('Outside sites are off in tests');
          calls.push(url.pathname);
          queries.push(url.pathname + decodeURIComponent(url.search));
          const { httpStatus = 200, ...answer } = api[url.pathname] || {};
          if (api[url.pathname]) return new Response(JSON.stringify(answer), { status: httpStatus });
          return fetch(url, { ...options, signal: undefined });
        },
        matchMedia: (media) => ({ matches: false, media, addEventListener() {}, removeEventListener() {}, addListener() {} }),
        IntersectionObserver: class { observe() {} unobserve() {} disconnect() {} },
        ResizeObserver: class { observe() {} unobserve() {} disconnect() {} },
        speechSynthesis: { getVoices: () => [], speak() {}, cancel() {}, addEventListener() {} },
        SpeechSynthesisUtterance: class {},
        scrollTo() {},
      });
      Object.defineProperty(w, 'crypto', { value: webcrypto });
      Object.assign(w.HTMLCanvasElement.prototype, { getContext: fakeCanvas, toDataURL: () => 'data:,' });
      Object.assign(w.HTMLMediaElement.prototype, { play: async () => {}, pause() {}, load() {} });
      Object.assign(w.Element.prototype, { scrollIntoView() {}, scrollTo() {} });
      const auth = readFileSync(path.join(ROOT, 'js/core/store.js'), 'utf8');
      const constant = (name) => new RegExp(`${name} = '([^']+)'`).exec(auth)[1];
      w.localStorage.setItem(constant('AUTH_VERSION_KEY'), constant('CURRENT_AUTH_VERSION'));
      w.localStorage.setItem(constant('MIRROR_KEY'), JSON.stringify(FARMER));
    },
  });

  // boot() adds this class when a screen is ready. The few screens without boot() get a short wait.
  const boots = modules.some((code) => /\bboot\(/.test(code));
  for (let i = 0; boots && i < 80 && !window.document.body?.classList.contains('page-ready'); i += 1) await wait(100);
  if (boots && !window.document.body?.classList.contains('page-ready')) errors.push('The screen never became ready');
  await wait(500);
  return {
    window, errors, calls, queries,
    text() { // what a farmer can read, without the scripts and styles
      const body = window.document.body.cloneNode(true);
      body.querySelectorAll('script, style').forEach((el) => el.remove());
      return body.textContent;
    },
    close() { process.off('unhandledRejection', onRejection); window.close(); },
  };
}

const pages = ['index.html', 'offline.html', ...readdirSync(path.join(ROOT, 'pages')).filter((f) => f.endsWith('.html')).map((f) => `pages/${f}`)];

for (const page of pages) {
  test(`${page} opens without a script error`, async () => {
    const view = await open(page);
    const title = view.window.document.getElementById('pageTitle')?.textContent || '';
    view.close();
    assert.deepEqual(view.errors, []);
    assert.doesNotMatch(title, /^[a-z]+\.[a-zA-Z.]+$/, 'the title is missing from the language file');
  });
}

test('a question in the chat reaches the server and its answer is shown', async () => {
  const answer = 'जवाब सर्वर से आया';
  const view = await open('pages/chat.html', { api: { '/api/ai/chat': { status: 'success', solution_markdown: answer, audio_text: answer, detected_lang: 'hi' } } });
  await view.window.handleSend('गेहूं में पीला रतुआ का इलाज क्या है?');
  await wait(300);
  const shown = view.text();
  view.close();
  assert.ok(view.calls.includes('/api/ai/chat'), 'the chat never called the server');
  assert.match(shown, new RegExp(answer));
});

test('the chat still answers when the server is down', async () => {
  const view = await open('pages/chat.html');
  const lengthBefore = view.text().length;
  await view.window.handleSend('गेहूं में पीला रतुआ का इलाज क्या है?');
  await wait(300);
  const lengthAfter = view.text().length;
  view.close();
  assert.ok(lengthAfter > lengthBefore + 100, 'no answer was shown');
});

test('alerts are asked for the district in the profile', async () => {
  const view = await open('pages/notifications.html');
  view.close();
  const asked = view.queries.find((q) => q.startsWith('/api/agro/critical-alert')) || '';
  assert.match(asked, new RegExp(`district=${FARMER.district}`));
});

test('a farmer whose login the server does not know keeps the dashboard and the profile', async () => {
  const sync = '/api/auth/sync-profile';
  const view = await open('pages/dashboard.html', { api: { [sync]: { httpStatus: 401, status: 'locked' } } });
  const { localStorage, sessionStorage } = view.window;
  const asked = view.calls.filter((c) => c === sync).length;
  const synced = localStorage.getItem('agro_profile_synced_v');
  const stopped = sessionStorage.getItem('agro_profile_sync_refused');
  const shown = view.text();
  view.close();
  assert.deepEqual(view.errors, []);
  assert.equal(asked, 1);
  assert.equal(synced, null, 'a refused profile counted as saved');
  assert.ok(stopped, 'the refused profile would be sent again on every visit');
  assert.match(shown, new RegExp(FARMER.name));
});

test('a login that only the phone checked is not sent to the server as a verified one', async () => {
  const view = await open('pages/login.html');
  const { document, localStorage } = view.window;
  localStorage.setItem('agro_profile_synced_v', 'v3.9.40');
  const fields = { inputFullName: 'Offline Farmer', inputPhone: '9000000001', inputDistrict: 'Patna', inputState: 'Bihar', inputCrop: 'wheat', inputLand: '2' };
  for (const [id, value] of Object.entries(fields)) document.getElementById(id).value = value;
  await view.window.requestOtp();
  document.querySelectorAll('.otp-digit-box').forEach((box, i) => { box.value = '123456'[i]; });
  await view.window.verifyOtp();
  await wait(300);
  const phone = localStorage.getItem('agro_user_phone');
  const synced = localStorage.getItem('agro_profile_synced_v');
  view.close();
  assert.equal(phone, fields.inputPhone, 'the farmer could not log in while the server was down');
  assert.ok(!view.calls.includes('/api/auth/sync-profile'));
  assert.equal(synced, null);
});

const simulated = {
  'pages/community.html': ['community'],
  'pages/market.html': ['prices', 'sell', 'outbreaks'],
  'pages/expert.html': ['doctor', 'experts'],
  'pages/scan-crop.html': ['shop', 'certificate'],
  'pages/drone-machinery.html': ['machinery'],
  'pages/field.html': ['satellite', 'forecast'],
  'pages/insurance-claim.html': ['insurance'],
  'pages/scan-livestock.html': ['muzzle'],
  'pages/dashboard.html': ['outbreaks'],
};

for (const [page, kinds] of Object.entries(simulated)) {
  test(`${page} marks its simulated services as a demo`, async () => {
    const view = await open(page);
    for (const kind of kinds) {
      const notices = [...view.window.document.querySelectorAll(`[data-demo="${kind}"]`)];
      assert.ok(notices.length > 0, `${kind}: notice is missing`);
      for (const notice of notices) {
        assert.ok(notice.textContent.length > 30, `${kind}: notice is empty`);
        assert.doesNotMatch(notice.textContent, /demo\./, `${kind}: text is missing from the language file`);
      }
    }
    view.close();
  });
}
