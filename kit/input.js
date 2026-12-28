// One set of events for finger, mouse and keyboard, in world units.
export function createInput(shell, { hold = .18, tapMove = 26, swipe = 70, keys = { Space: 'main', Enter: 'main', KeyP: 'pause', Escape: 'pause', KeyM: 'mute' } } = {}) {
  const on = { down: [], move: [], up: [], tap: [], hold: [], swipe: [], key: [], first: [] }, pts = new Map(); let first = true;
  const emit = (k, e) => { for (const f of on[k]) if (f(e) === false) break; };
  const at = e => { const r = shell.box.getBoundingClientRect(); return { x: (e.clientX - r.left) / r.width * shell.view.w, y: (e.clientY - r.top) / r.height * shell.view.h }; };
  const wake = () => { if (first) { first = false; emit('first', {}); } };
  shell.box.style.touchAction = 'none'; document.documentElement.style.touchAction = 'none';
  addEventListener('pointerdown', e => { if (e.button > 0) return; const p = at(e); const o = { id: e.pointerId, sx: p.x, sy: p.y, x: p.x, y: p.y, dx: 0, dy: 0, t0: performance.now(), held: false, moved: 0 };
    pts.set(e.pointerId, o); o.timer = setTimeout(() => { if (o.moved < tapMove) { o.held = true; emit('hold', o); } }, hold * 1000); emit('down', o); }, { passive: true });
  addEventListener('pointermove', e => { const o = pts.get(e.pointerId); if (!o) return; const p = at(e); o.dx = p.x - o.x; o.dy = p.y - o.y; o.x = p.x; o.y = p.y; o.moved = Math.max(o.moved, Math.hypot(p.x - o.sx, p.y - o.sy)); emit('move', o); }, { passive: true });
  const end = cancelled => e => { wake(); const o = pts.get(e.pointerId); if (!o) return; pts.delete(e.pointerId); clearTimeout(o.timer); o.cancelled = cancelled; o.time = (performance.now() - o.t0) / 1000; emit('up', o);
    if (cancelled) return; const ax = o.x - o.sx, ay = o.y - o.sy;
    if (o.moved < tapMove && !o.held) emit('tap', o);
    else if (Math.hypot(ax, ay) > swipe && o.time < .5) emit('swipe', { ...o, ax, ay, dir: Math.abs(ax) > Math.abs(ay) ? (ax > 0 ? 'right' : 'left') : (ay > 0 ? 'down' : 'up') }); };
  addEventListener('pointerup', end(false)); addEventListener('pointercancel', end(true));
  const kd = new Set();
  addEventListener('keydown', e => { if (/^(Space|Arrow|Tab)/.test(e.code)) e.preventDefault(); if (e.repeat) return; wake(); kd.add(e.code); emit('key', { code: e.code, action: keys[e.code], down: true }); });
  addEventListener('keyup', e => { kd.delete(e.code); emit('key', { code: e.code, action: keys[e.code], down: false }); });
  addEventListener('blur', () => { kd.clear(); for (const id of [...pts.keys()]) end(true)({ pointerId: id }); });
  addEventListener('contextmenu', e => e.preventDefault());
  return { on(k, f) { on[k].push(f); return () => on[k].splice(on[k].indexOf(f), 1); }, points: pts, isDown: c => kd.has(c), get touching() { return pts.size > 0; } };
}
