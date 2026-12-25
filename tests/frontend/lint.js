// Finds undefined names and other sure mistakes in every script, including the
// scripts written inside the HTML pages.
import { ESLint } from 'eslint';
import { readdirSync, readFileSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..');

const BROWSER_NAMES = `window document navigator location history screen performance crypto console
  localStorage sessionStorage indexedDB IDBKeyRange caches clients self globalThis matchMedia getComputedStyle
  fetch Request Response Headers URL URLSearchParams FormData Blob File FileReader AbortController AbortSignal
  setTimeout clearTimeout setInterval clearInterval requestAnimationFrame cancelAnimationFrame queueMicrotask
  alert confirm prompt atob btoa structuredClone TextEncoder TextDecoder CSS DOMParser Node NodeFilter Element
  HTMLElement HTMLCanvasElement HTMLImageElement HTMLVideoElement Event CustomEvent KeyboardEvent MouseEvent
  PointerEvent MutationObserver IntersectionObserver ResizeObserver Image Audio AudioContext MediaRecorder
  speechSynthesis SpeechSynthesisUtterance Notification Path2D OffscreenCanvas createImageBitmap L`
  .split(/\s+/);

const rules = Object.fromEntries([
  'no-undef', 'no-dupe-keys', 'no-dupe-args', 'no-dupe-else-if', 'no-duplicate-case', 'no-unreachable',
  'no-const-assign', 'no-import-assign', 'no-func-assign', 'no-class-assign', 'no-self-assign',
  'no-this-before-super', 'no-unsafe-negation', 'valid-typeof',
].map((name) => [name, 'error']));

function linter(sourceType, extraNames = []) {
  const globals = Object.fromEntries([...BROWSER_NAMES, ...extraNames].map((name) => [name, 'readonly']));
  return new ESLint({
    cwd: ROOT,
    overrideConfigFile: true,
    overrideConfig: [{ files: ['**/*.js'], languageOptions: { ecmaVersion: 2024, sourceType, globals }, rules }],
  });
}

const list = (dir, ext) => readdirSync(path.join(ROOT, dir), { recursive: true })
  .filter((name) => name.endsWith(ext)).map((name) => path.join(dir, name));

const problems = [];
async function check(label, code, sourceType, extraNames) {
  const [result] = await linter(sourceType, extraNames).lintText(code, { filePath: path.join(ROOT, 'inline.js') });
  for (const m of result.messages) problems.push(`${label}:${m.line}  ${m.message}`);
}

for (const file of list('js', '.js')) await check(file, readFileSync(path.join(ROOT, file), 'utf8'), 'module');
await check('sw.js', readFileSync(path.join(ROOT, 'sw.js'), 'utf8'), 'script');

for (const file of ['index.html', 'offline.html', ...list('pages', '.html')]) {
  const html = readFileSync(path.join(ROOT, file), 'utf8');
  // Pages share functions with their buttons as `window.name = …`, then call them by name.
  const shared = [...html.matchAll(/window\.(\w+)\s*=[^=]/g)].map((m) => m[1]);
  for (const m of html.matchAll(/<script(?![^>]*\bsrc=)([^>]*)>([\s\S]*?)<\/script>/g)) {
    if (/type="(?!module|text\/javascript)/.test(m[1])) continue;
    const linesBefore = html.slice(0, m.index + m[0].indexOf('>') + 1).split('\n').length - 1;
    await check(file, '\n'.repeat(linesBefore) + m[2], /type="module"/.test(m[1]) ? 'module' : 'script', shared);
  }
}

if (problems.length) {
  console.error(problems.join('\n'));
  console.error(`\n${problems.length} problem(s) found.`);
  process.exit(1);
}
console.log('Scripts: no problems found.');
