// Opens a page in Chrome at a phone or desktop size and collects every error.
import { createRequire } from 'module'; import { readdirSync } from 'fs'; import { homedir } from 'os';
const require = createRequire(process.env.PW || new URL('../../three-yawns/package.json', import.meta.url)); const { chromium } = require('playwright-core');
const root = homedir() + '/Library/Caches/ms-playwright/', ver = readdirSync(root).filter(x => /^chromium-\d+$/.test(x)).sort().pop(), base = root + ver + '/', d = readdirSync(base).find(x => x.startsWith('chrome-')), app = readdirSync(base + d).find(x => x.endsWith('.app'));
export const SIZES = { itch: [720, 1280], phone: [390, 844], small: [360, 640], tall: [412, 915], desk: [1280, 800] };
export async function open({ size = 'phone', url = 'http://127.0.0.1:8174/', touch = size !== 'desk', dpr = 2, slow = 1, save, key, ua, args = [] } = {}) {
  const [w, h] = SIZES[size] || size, b = await chromium.launch({ executablePath: `${base}${d}/${app}/Contents/MacOS/${app.replace('.app', '')}`, headless: true, args: ['--headless=new', '--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist', '--mute-audio', ...args] });
  const c = await b.newContext({ viewport: { width: w, height: h }, hasTouch: touch, isMobile: touch, deviceScaleFactor: dpr, ...(ua ? { userAgent: ua } : {}) }), p = await c.newPage(), errs = [], cdp = await c.newCDPSession(p);
  p.on('pageerror', e => errs.push('PAGEERR ' + e.message + ' ' + (e.stack || '').split('\n')[1])); p.on('console', m => { if (['error', 'warning'].includes(m.type()) && !/GPU stall|GL Driver/.test(m.text())) errs.push(m.type() + ' ' + m.text()); }); p.on('requestfailed', r => errs.push('REQFAIL ' + r.url())); p.on('response', r => { if (r.status() >= 400) errs.push(r.status() + ' ' + r.url()); });
  if (save) await p.addInitScript(([k, s]) => localStorage.setItem(k, s), [key, JSON.stringify(save)]); if (slow > 1) await cdp.send('Emulation.setCPUThrottlingRate', { rate: slow });
  await p.goto(url); const T = (type, q) => cdp.send('Input.dispatchTouchEvent', { type, touchPoints: q ? [q] : [] });
  const finger = { down: q => T('touchStart', q), move: q => T('touchMove', q), up: () => T('touchEnd'), async drag(a, z, ms = 200) { await T('touchStart', a); const n = Math.max(2, ms / 16 | 0); for (let i = 1; i <= n; i++) { await T('touchMove', { x: a.x + (z.x - a.x) * i / n, y: a.y + (z.y - a.y) * i / n }); await p.waitForTimeout(16); } await T('touchEnd'); } };
  return { b, p, c, cdp, errs, w, h, finger };
}
