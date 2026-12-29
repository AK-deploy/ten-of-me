// plays a level of the rough version with a scripted finger, in fast time, and takes pictures
import { open } from './pw.mjs';
const run = async (name, l, path, when = [2, 5, 8, 10.4, 13]) => { const { b, p, errs } = await open({ size: 'itch', dpr: 1, url: 'http://127.0.0.1:8174/?l=' + l }); await p.waitForFunction(() => window.G); await p.waitForTimeout(400); await p.evaluate(() => G.shell.clock.manual = true);
  let t = 0; const step = .1; for (const w of when) { while (t < w - 1e-6) { const q = path(t); await p.evaluate(([q, s]) => { if (q) { G.aim.on = true; G.aim.x = q[0]; G.aim.y = q[1]; if (!G.go) { G.go = 1; const e = new PointerEvent('pointerdown', { pointerId: 9, clientX: q[0], clientY: q[1] }); dispatchEvent(e); } } else G.aim.on = false; G.shell.advance(s); }, [q, step]); t += step; } await p.waitForTimeout(60); await p.screenshot({ path: `shots/${name}-${w}.png` }); } console.log(name, errs); await b.close(); };
const sweep = (cx, y0, y1, dur, t) => [cx + Math.sin(t * 5) * 85, y0 + (y1 - y0) * (t / dur)];
await Promise.all([
  run('pair', 'pair', t => t < 4.6 ? sweep(200, 560, 960, 4.6, t) : t < 9.6 ? sweep(520, 560, 960, 5, t - 4.6) : null),
  run('twins', 'twins', t => t < 4 ? sweep(200, 560, 960, 4, t) : t < 6 ? null : t < 9.9 ? sweep(520, 560, 960, 3.9, t - 6) : null),
]);
