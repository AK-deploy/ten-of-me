// An actor is a doll that moves: it rocks, waddles, rolls or floats, and its loose head follows late.
import * as THREE from 'three'; import { doll } from './cast.js';
const PTS = { // where the light is measured: node, position, weight group
  pear: [['neck', 0, .33, .3, 'face'], ['neck', 0, .72, .1, 'hat'], ['tilt', 0, .82, .5, 'chest'], ['tilt', -.4, .5, .45, 'body'], ['tilt', .4, .5, .45, 'body'], ['tilt', 0, .3, .6, 'body']],
  cat: [['neck', 0, .2, .2, 'face'], ['tilt', 0, .5, .2, 'chest'], ['tilt', -.16, .14, .2, 'body'], ['tilt', .16, .14, .2, 'body']],
  goat: [['neck', .1, .05, .1, 'face'], ['tilt', 0, .78, .2, 'body'], ['tilt', -.35, .5, .2, 'body'], ['tilt', .35, .5, .2, 'body']],
  elephant: [['neck', .15, .1, .4, 'face'], ['trunk', .3, -.75, .1, 'body'], ['trunk', .6, -1.2, .1, 'body'], ['tilt', 0, 2.0, .6, 'body'], ['tilt', -.75, 1.7, .5, 'body'], ['tilt', .55, 1.5, .5, 'body'], ['tilt', -.72, .8, .5, 'body'], ['tilt', .72, .8, .5, 'body'], ['howdah', 0, .15, .3, 'body'], ['howdah', 0, 1.0, .4, 'hat']],
  dadi: [['neck', 0, .33, .3, 'face'], ['tilt', 0, .8, .5, 'chest'], ['tilt', 0, .3, .5, 'body'], ['tilt', .1, -.4, .1, 'body']],
  dancer: [['neck', 0, .33, .3, 'face'], ['neck', 0, .8, .1, 'hat'], ['tilt', 0, 1.35, .2, 'chest'], ['tilt', -.25, .7, .3, 'body'], ['tilt', .25, .7, .3, 'body']] };
const v = new THREE.Vector3();
export function actor(name, o = {}) {
  const d = doll(name, o), n = { neck: d.neck, tilt: d.tilt, trunk: d.g.trunk, howdah: d.g.howdah }; const wheels = [d.g.wheel0, d.g.wheel1].filter(Boolean);
  const a = { ...d, x: 0, y: 0, z: 0, lift: 0, lean: 0, leanV: 0, leanTo: 0, nod: 0, nodV: 0, pitch: 0, pitchV: 0, yaw: 0, yawTo: 0, hop: 0, roll: 0, walkTo: null, walkZ: null, speed: 1.2, gait: 0, k: 90, c: 7, floaty: 0, t: Math.random() * 9, noddy: 0, pose: 0, ...o,
    points: (PTS[name] || PTS.pear).map(([g, x, y, z, k]) => ({ o: n[g], p: new THREE.Vector3(x, y, z), k, w: new THREE.Vector3() })),
    push(f) { a.leanV += f; a.nodV -= f * .6; return a; }, walk(x, speed = 1.3, z = null) { a.walkTo = x; a.walkZ = z; a.speed = speed; return a; }, bow() { a.pitchV += 5; return a; },
    yes() { a.noddy = 1; a.noddyT = 1.6; }, no() { a.noddy = -1; a.noddyT = 1.6; },
    get moving() { return a.walkTo !== null || Math.abs(a.leanV) > .5 || Math.abs(a.nodV) > 1.1; },
    // the pose that a figure on the plate is made of
    sig() { return [a.x - a.lean * .5 * a.s, a.y + a.lift + a.hop, a.z * .25, (a.lean + a.nod * .4) * 1.2, a.pose * 9, a.headAng ? a.headAng * 1.6 : 0]; },
    step(dt) { if (!dt) return; a.t += dt;
      if (a.walkTo !== null) { const dx = a.walkTo - a.x, dz = a.walkZ === null ? 0 : a.walkZ - a.z, L = Math.hypot(dx, dz), m = Math.min(L, a.speed * dt); if (L > 1e-4) { a.x += dx / L * m; a.z += dz / L * m; }
        if (wheels.length) { a.roll -= Math.sign(dx) * m / .15; a.leanTo = 0; } else { a.gait += dt * (7 + a.speed * 1.6); a.leanTo = Math.sin(a.gait) * .17; a.hop = Math.abs(Math.cos(a.gait)) * .06; a.yawTo = L > .05 ? Math.max(-1, Math.min(1, dx / Math.max(.4, L))) * .75 * (Math.abs(dz) > Math.abs(dx) ? 0 : 1) : 0; }
        if (L < .012) { a.x = a.walkTo; if (a.walkZ !== null) a.z = a.walkZ; a.walkTo = a.walkZ = null; a.leanTo = 0; a.yawTo = 0; a.land = 1; } }
      else a.hop += (0 - a.hop) * Math.min(1, dt * 14);
      const f = (a.leanTo - a.lean) * a.k - a.leanV * a.c; a.leanV += f * dt; a.lean += a.leanV * dt;
      const g = -a.nod * 150 - a.nodV * 5.2 - f * .5; a.nodV += g * dt; a.nod += a.nodV * dt; const h = -a.pitch * 120 - a.pitchV * 4; a.pitchV += h * dt; a.pitch += a.pitchV * dt;
      a.yaw += (a.yawTo - a.yaw) * Math.min(1, dt * 9); let py = 0, pp = 0; if (a.noddyT > 0) { a.noddyT -= dt; const e = Math.min(1, a.noddyT * 2); if (a.noddy > 0) pp = Math.sin(a.t * 17) * .2 * e; else py = Math.sin(a.t * 15) * .42 * e; }
      const fl = a.floaty ? Math.sin(a.t * 1.7) * .08 * a.floaty : 0;
      d.root.position.set(a.x - a.lean * .5 * a.s * (wheels.length ? 0 : 1), a.y + a.lift + a.hop + fl, a.z); d.root.rotation.y = a.yaw + (o.face || 0); d.tilt.rotation.z = a.lean;
      d.neck.rotation.set(Math.max(-.4, Math.min(.5, a.pitch + pp)), py + (a.look || 0), Math.max(-.45, Math.min(.45, a.nod)) + (a.neckTilt || 0)); for (const w of wheels) w.rotation.z = a.roll;
      if (d.g.tail) d.g.tail.rotation.z = Math.sin(a.t * 2.2) * .22; if (d.g.trunk) d.g.trunk.rotation.z = Math.sin(a.t * .9) * .07 + (a.trunkUp || 0); if (d.g.earF) { d.g.earF.rotation.y = -.35 + Math.sin(a.t * 1.6) * .16; d.g.earB.rotation.y = .35 - Math.sin(a.t * 1.6) * .16; } },
    settle() { a.lean = a.leanV = a.leanTo = a.nod = a.nodV = a.hop = a.yaw = a.yawTo = a.pitch = a.pitchV = 0; a.walkTo = a.walkZ = null; a.step(1e-4); return a; } };
  a.settle(); return a;
}
// arms of the dancer: three poses, each mirrored
export const ARMS = [[2.5, .3], [1.62, .18], [.8, .2]];
export function pose(a, i, k = 1) { a.arms.forEach((m, j) => { const [u, f] = ARMS[i]; m.up.rotation.z += ((j ? u : -u) - m.up.rotation.z) * k; m.fo.rotation.z += (f - m.fo.rotation.z) * k; }); }
