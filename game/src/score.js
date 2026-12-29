// What is on the plate, counted. A figure is one pose of one doll that caught light.
import * as THREE from 'three';
const q = new THREE.Vector3(), ss = (a, b, x) => { x = Math.max(0, Math.min(1, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
export const GOOD = .26, BURN = 2.6, NEAR = .17;
export function createScore(camera) {
  const S = { figs: [], burn: 0, smear: 0,
    clear() { S.figs.length = 0; S.burn = 0; },
    // spot: centre in 0..1 screen units, r as a share of the height, asp = w/h
    light(actors, spot, r, asp, dt) { let any = 0;
      for (const a of actors) { if (a.off) continue; let fig = null; const E = a.points.map(p => { p.o.localToWorld(p.w.copy(p.p)); q.copy(p.w).project(camera); const sx = (q.x + 1) / 2, sy = (1 - q.y) / 2, d = Math.hypot((sx - spot.x) * asp, sy - spot.y); p.sx = sx; p.sy = sy; return 1 - ss(r * .5, r * 1.15, d); });
        for (let i = 0; i < E.length; i++) if (E[i] > 0) for (const b of actors) if (b !== a && !b.off && b.z > a.z + .3) for (const k of b.points) if (Math.hypot((k.sx - a.points[i].sx) * asp, k.sy - a.points[i].sy) < .05 * b.s) E[i] *= .1;
        if (!E.some(e => e > .02)) continue; any = 1; const s = a.sig(); for (const f of S.figs) if (f.a === a && Math.hypot(...f.s.map((x, i) => x - s[i])) < NEAR) { fig = f; break; }
        if (!fig) S.figs.push(fig = { a, s, x: a.x, e: a.points.map(() => 0), t: 0 }); fig.t += dt; for (let i = 0; i < E.length; i++) { const was = fig.e[i]; fig.e[i] += E[i] * dt; if (was < GOOD && fig.e[i] >= GOOD) S.onPoint?.(a, fig, i); if (was < BURN && fig.e[i] >= BURN) { S.burn++; S.onBurn?.(a); } } }
      return any; },
    of(n) { const L = S.figs.filter(f => f.a.name === n || f.a === n); return L; },
    get(f, k) { const I = f.a.points.map((p, i) => p.k === k ? f.e[i] : null).filter(x => x !== null); return I.length ? I.reduce((a, b) => a + b) / I.length : 0; },
    face: f => S.get(f, 'face') >= GOOD, chest: f => S.get(f, 'chest') >= GOOD, share: f => f.e.filter(e => e >= GOOD * .8).length / f.e.length,
    // complete figures of a doll, best first
    whole(n, min = .6) { return S.of(n).filter(f => S.face(f) && S.share(f) >= min).sort((a, b) => S.share(b) - S.share(a)); },
    faces(n) { return S.of(n).filter(S.face); }, total(n) { return S.of(n).reduce((t, f) => t + Math.max(...f.e), 0); },
    // light that fell while a doll was moving, as a share of all light on dolls
    blur(n) { let good = 0, weak = 0; for (const f of n ? S.of(n) : S.figs) { const m = Math.max(...f.e), sum = f.e.reduce((a, b) => a + b); if (m >= GOOD * .8) good += sum; else weak += sum; } return good + weak ? weak / (good + weak) : 0; } };
  return S;
}
