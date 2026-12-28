// Portrait stage for any small canvas or WebGL game. World is 720 wide and 1280 to 1600 tall:
// everything that matters stays inside the 1280 "safe" box, taller phones simply see more.
export const W = 720, SAFE_H = 1280, MAX_H = 1600;
export function createShell(root = document.body, { maxDpr = 2, step = 1 / 60 } = {}) {
  const box = Object.assign(document.createElement('div'), { id: 'stage' });
  root.append(box);
  const view = { w: W, h: SAFE_H, scale: 1, x: 0, y: 0, dpr: 1, top: 0, cssW: W, cssH: SAFE_H };
  const resizers = [], updaters = [], renderers = [], pausers = [];
  function layout() {
    const vw = innerWidth || W, vh = innerHeight || SAFE_H;
    const h = Math.max(SAFE_H, Math.min(MAX_H, W * vh / vw));
    const s = Math.min(vw / W, vh / h);
    Object.assign(view, { h, scale: s, cssW: W * s, cssH: h * s, x: (vw - W * s) / 2, y: (vh - h * s) / 2,
      dpr: Math.min(devicePixelRatio || 1, maxDpr), top: (h - SAFE_H) / 2 });
    box.style.cssText = `position:absolute;left:${view.x}px;top:${view.y}px;width:${view.cssW}px;height:${view.cssH}px;overflow:hidden`;
    for (const f of resizers) f(view);
  }
  const clock = { t: 0, scale: 1, freeze: 0, slow: 0, slowTo: 1, paused: false, manual: false, frame: 0 };
  let last = 0, acc = 0;
  function tick(dtReal) {
    if (clock.paused) { for (const r of renderers) r(0); return; }
    acc += Math.min(dtReal, .1);
    while (acc >= step) {
      acc -= step;
      if (clock.freeze > 0) { clock.freeze -= step; for (const u of updaters) u(0, step); continue; }
      let k = clock.scale;
      if (clock.slow > 0) { clock.slow -= step; k *= clock.slowTo; }
      clock.t += step * k; clock.frame++;
      for (const u of updaters) u(step * k, step);
    }
    for (const r of renderers) r(acc / step);
  }
  function raf(now) { if (!clock.manual) tick((now - last) / 1000 || 0); last = now; requestAnimationFrame(raf); }
  const setPaused = p => { if (p === clock.paused) return; clock.paused = p; for (const f of pausers) f(p); };
  addEventListener('resize', layout); addEventListener('orientationchange', layout);
  document.addEventListener('visibilitychange', () => { if (document.hidden) setPaused(true); });
  layout();
  return { box, view, clock, layout,
    onResize(f) { resizers.push(f); f(view); }, onUpdate: f => updaters.push(f), onRender: f => renderers.push(f), onPause: f => pausers.push(f),
    pause: () => setPaused(true), resume: () => setPaused(false),
    hitstop(s = .06) { clock.freeze = Math.max(clock.freeze, s); }, slowmo(to = .3, s = .4) { clock.slow = s; clock.slowTo = to; },
    start() { requestAnimationFrame(n => { last = n; raf(n); }); },
    // tests: run the game faster than real time, deterministically
    advance(seconds) { clock.manual = true; for (let i = 0, n = Math.round(seconds / step); i < n; i++) tick(step + 1e-9); }, live() { clock.manual = false; } };
}
export function canvas2d(shell, z = 0) {
  const c = document.createElement('canvas'), g = c.getContext('2d'); c.style.cssText = `position:absolute;inset:0;width:100%;height:100%;z-index:${z}`; shell.box.append(c);
  shell.onResize(v => { c.width = Math.round(v.cssW * v.dpr); c.height = Math.round(v.cssH * v.dpr); });
  return { c, g, begin() { const k = c.width / shell.view.w; g.setTransform(k, 0, 0, k, 0, 0); g.clearRect(0, 0, shell.view.w, shell.view.h); return g; } };
}
