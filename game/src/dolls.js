// Thanjavur dolls: a heavy round base that always rights itself, and a head that sits loose on its neck.
import * as THREE from 'three';
const TAU = Math.PI * 2;
export const paintTex = (w, h, f) => { const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'); f(g, w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; t.wrapS = THREE.RepeatWrapping; return t; };
const mat = o => new THREE.MeshStandardMaterial({ roughness: .38, metalness: 0, ...o });
const gold = () => mat({ color: 0xe0a83a, metalness: .55, roughness: .3 });
const lathe = (pts, seg = 48) => new THREE.LatheGeometry(pts.map(p => new THREE.Vector2(...p)), seg);
const smooth = (pts, n = 40) => new THREE.CatmullRomCurve3(pts.map(p => new THREE.Vector3(p[0], p[1], 0))).getPoints(n).map(p => [Math.max(0, p.x), p.y]);
export function face({ skin = '#e9a777', brow = '#1a1010', lip = '#b3202a', moustache = 0, bindi = 0, tilak = 0, hair = '#120c0c', beard = 0, eye = 1, cheeks = .35 } = {}) {
  return paintTex(1024, 512, (g, w, h) => { g.fillStyle = skin; g.fillRect(0, 0, w, h); const cx = w * .25, cy = h * .53;   // u=.25 faces +z on a three.js sphere
    g.fillStyle = hair; g.fillRect(0, 0, w, h * .27); g.fillRect(w * .52, 0, w * .46, h * .66);
    g.beginPath(); g.ellipse(cx, h * .3, 128, 40, 0, Math.PI, 0); g.fillStyle = skin; g.fill();
    if (beard) { g.fillStyle = hair; g.beginPath(); g.ellipse(cx, cy + 118, 120, 72, 0, 0, TAU); g.fill(); g.fillStyle = skin; g.beginPath(); g.ellipse(cx, cy + 58, 78, 44, 0, 0, TAU); g.fill(); }
    for (const s of [-1, 1]) { const ex = cx + s * 50, ey = cy - 4;
      const ck = g.createRadialGradient(cx + s * 78, cy + 48, 2, cx + s * 78, cy + 48, 40); ck.addColorStop(0, `rgba(214,60,50,${cheeks})`); ck.addColorStop(1, 'rgba(214,60,50,0)'); g.fillStyle = ck; g.fillRect(cx + s * 78 - 40, cy + 8, 80, 80);
      g.fillStyle = '#fffaf0'; g.beginPath(); g.moveTo(ex - 34, ey + 2); g.quadraticCurveTo(ex, ey - 27 * eye, ex + 34, ey + 2); g.quadraticCurveTo(ex, ey + 21 * eye, ex - 34, ey + 2); g.fill();
      g.fillStyle = '#1b0f0b'; g.beginPath(); g.arc(ex, ey - 2, 13, 0, TAU); g.fill(); g.fillStyle = '#fff'; g.beginPath(); g.arc(ex + 4, ey - 6, 3.6, 0, TAU); g.fill();
      g.strokeStyle = brow; g.lineWidth = 6; g.lineCap = 'round'; g.beginPath(); g.moveTo(ex - 36 , ey + 3); g.quadraticCurveTo(ex, ey - 30 * eye, ex + 36, ey + 2); if (s > 0) g.lineTo(ex + 48, ey - 5); g.stroke(); if (s < 0) { g.beginPath(); g.moveTo(ex - 36, ey + 3); g.lineTo(ex - 48, ey - 5); g.stroke(); }
      g.lineWidth = 9; g.beginPath(); g.moveTo(ex - s * 28, ey - 34); g.quadraticCurveTo(ex + s * 6, ey - 56, ex + s * 40, ey - 32); g.stroke(); }
    g.strokeStyle = 'rgba(110,40,20,.55)'; g.lineWidth = 4; g.beginPath(); g.moveTo(cx - 13, cy + 42); g.quadraticCurveTo(cx, cy + 52, cx + 13, cy + 42); g.stroke();
    g.fillStyle = lip; g.beginPath(); g.moveTo(cx - 30, cy + 77); g.quadraticCurveTo(cx - 10, cy + 66, cx, cy + 72); g.quadraticCurveTo(cx + 10, cy + 66, cx + 30, cy + 77); g.quadraticCurveTo(cx, cy + 100, cx - 30, cy + 77); g.fill();
    if (moustache) { g.strokeStyle = hair; g.lineCap = 'round'; for (const s of [-1, 1]) { g.lineWidth = 17; g.beginPath(); g.moveTo(cx + s * 5, cy + 60); g.quadraticCurveTo(cx + s * 36, cy + 70, cx + s * 58, cy + 48); g.stroke(); g.lineWidth = 9; g.beginPath(); g.moveTo(cx + s * 56, cy + 50); g.quadraticCurveTo(cx + s * 78, cy + 38, cx + s * 70, cy + 18); g.stroke(); } }
    if (bindi) { g.fillStyle = '#c1121f'; g.beginPath(); g.arc(cx, cy - 46, 9, 0, TAU); g.fill(); }
    if (tilak) { g.fillStyle = '#c1121f'; g.beginPath(); g.moveTo(cx - 6, cy - 78); g.lineTo(cx + 6, cy - 78); g.lineTo(cx + 3, cy - 34); g.lineTo(cx - 3, cy - 34); g.fill(); }
  }); }
export function robe({ base = '#b3141f', trim = '#e7b23c', under = '#0f6b4a', skin = '#e9a777', dots = '#f3cf6a', choli = null } = {}) {
  return paintTex(1024, 1024, (g, w, h) => { const cx = w * .25; g.fillStyle = base; g.fillRect(0, 0, w, h); g.fillStyle = under; g.fillRect(0, h * .74, w, h * .26); if (choli) { g.fillStyle = choli; g.fillRect(0, 0, w, h * .36); }
    const band = (y, t) => { g.fillStyle = trim; g.fillRect(0, y, w, t); g.fillStyle = base; for (let x = 0; x < w; x += 32) { g.beginPath(); g.moveTo(x + 16, y + 5); g.lineTo(x + 27, y + t / 2); g.lineTo(x + 16, y + t - 5); g.lineTo(x + 5, y + t / 2); g.fill(); } };
    g.fillStyle = dots; for (let j = 0, y = h * .4; y < h * .7; y += 38, j++) for (let x = (j % 2) * 24; x < w; x += 48) { g.beginPath(); g.arc(x, y, 5, 0, TAU); g.fill(); for (let a = 0; a < 5; a++) { g.beginPath(); g.arc(x + Math.cos(a * TAU / 5) * 9, y + Math.sin(a * TAU / 5) * 9, 2.4, 0, TAU); g.fill(); } }
    band(h * .7, 48); g.fillStyle = trim; for (let x = 0; x < w; x += 24) { g.beginPath(); g.moveTo(x, h * .7 + 48); g.lineTo(x + 12, h * .7 + 72); g.lineTo(x + 24, h * .7 + 48); g.fill(); }
    // arms and hands painted on the clay, as on the real ones
    for (const s of [-1, 1]) { g.lineCap = 'round'; g.lineJoin = 'round'; g.strokeStyle = choli || base; g.lineWidth = 92; g.beginPath(); g.moveTo(cx + s * 175, h * .2); g.quadraticCurveTo(cx + s * 200, h * .42, cx + s * 110, h * .45); g.stroke(); g.strokeStyle = 'rgba(0,0,0,.22)'; g.lineWidth = 5; g.beginPath(); g.moveTo(cx + s * 128, h * .26); g.quadraticCurveTo(cx + s * 140, h * .38, cx + s * 96, h * .4); g.stroke();
      g.strokeStyle = trim; g.lineWidth = 16; g.beginPath(); g.moveTo(cx + s * 118, h * .405); g.lineTo(cx + s * 112, h * .49); g.stroke(); g.strokeStyle = skin; g.lineWidth = 50; g.beginPath(); g.moveTo(cx + s * 88, h * .447); g.lineTo(cx + s * 34, h * .43 + (s > 0 ? 18 : -6)); g.stroke(); }
    g.fillStyle = skin; g.beginPath(); g.ellipse(cx, h * .03, 120, 90, 0, 0, TAU); g.fill();
    for (let r = 0; r < 3; r++) { g.strokeStyle = trim; g.lineWidth = 9; g.beginPath(); g.ellipse(cx, h * .02, 118 - r * 4, 70 + r * 36, 0, 0, Math.PI); g.stroke(); for (let a = .12; a < 3.05; a += .19) { g.fillStyle = r === 1 ? '#0f6b4a' : '#c1121f'; g.beginPath(); g.arc(cx + Math.cos(a) * (118 - r * 4), h * .02 + Math.sin(a) * (70 + r * 36), 6, 0, TAU); g.fill(); } }
    g.fillStyle = trim; g.beginPath(); g.arc(cx, h * .02 + 162, 20, 0, TAU); g.fill(); g.fillStyle = '#c1121f'; g.beginPath(); g.arc(cx, h * .02 + 162, 11, 0, TAU); g.fill();
  }); }
const PEAR = smooth([[0, -.02], [.3, .0], [.58, .16], [.66, .4], [.6, .68], [.44, .95], [.31, 1.14], [.2, 1.24], [.13, 1.3], [0, 1.31]], 56).reverse();
export function pearDoll({ s = 1, f = {}, r = {}, hat = 'crown', ears = 1 } = {}) {
  const root = new THREE.Group(), tilt = new THREE.Group(), neck = new THREE.Group(); root.add(tilt); tilt.add(neck); neck.position.y = 1.24;
  const bodyG = lathe(PEAR.map(p => p), 56); bodyG.scale(-1, 1, 1); bodyG.index.array.reverse?.(); bodyG.computeVertexNormals();
  const body = new THREE.Mesh(lathe(PEAR.slice().reverse(), 56), mat({ map: robe(r) })); const uv = body.geometry.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setX(i, (uv.getX(i) + .25) % 1.0001); body.rotation.y = 0; tilt.add(body);
  const head = new THREE.Mesh(new THREE.SphereGeometry(.36, 48, 32), mat({ map: face(f), roughness: .34 })); head.scale.set(.94, 1.06, .95); head.position.y = .33; neck.add(head);
  const nose = new THREE.Mesh(new THREE.ConeGeometry(.045, .15, 12), mat({ color: f.skin || '#e9a777' })); nose.position.set(0, .31, .355); nose.rotation.x = -.35; nose.scale.z = .8; neck.add(nose);
  if (ears) for (const x of [-1, 1]) { const e = new THREE.Mesh(new THREE.SphereGeometry(.07, 12, 10), mat({ color: f.skin || '#e9a777' })); e.scale.set(.5, 1, .8); e.position.set(x * .345, .32, 0); neck.add(e); const d = new THREE.Mesh(new THREE.SphereGeometry(.038, 10, 8), gold()); d.position.set(x * .36, .22, .02); neck.add(d); }
  if (hat === 'crown') { const c = new THREE.Mesh(lathe(smooth([[.35, 0], [.365, .06], [.3, .16], [.25, .3], [.17, .42], [.08, .53], [.03, .6], [0, .66]], 30), 40), gold()); c.position.y = .48; neck.add(c); for (let i = 0; i < 9; i++) { const b = new THREE.Mesh(new THREE.SphereGeometry(.035, 10, 8), mat({ color: i % 2 ? 0x0f7a55 : 0xc1121f, roughness: .15 })); const a = (i / 8 - .5) * 2.6; b.position.set(Math.sin(a) * .36, .54, Math.cos(a) * .355); neck.add(b); } const j = new THREE.Mesh(new THREE.SphereGeometry(.07, 14, 10), mat({ color: 0xc1121f, roughness: .15 })); j.position.set(0, .72, .27); neck.add(j); }
  if (hat === 'turban') { const m = mat({ color: r.turban || 0xe38a1d, roughness: .6 }); for (let i = 0; i < 5; i++) { const t = new THREE.Mesh(new THREE.TorusGeometry(.3 - i * .035, .1, 12, 40), m); t.rotation.x = Math.PI / 2 + (i % 2 ? .14 : -.12); t.rotation.y = (i % 2 ? .1 : -.1); t.position.y = .55 + i * .065; neck.add(t); } const k = new THREE.Mesh(new THREE.SphereGeometry(.16, 16, 12), m); k.position.y = .84; neck.add(k); }
  if (hat === 'bun') { const m = mat({ color: 0x120c0c, roughness: .3 }); const k = new THREE.Mesh(new THREE.SphereGeometry(.15, 16, 12), m); k.position.set(0, .74, -.06); neck.add(k); for (let i = 0; i < 9; i++) { const a = i / 9 * TAU; const b = new THREE.Mesh(new THREE.SphereGeometry(.04, 8, 6), mat({ color: 0xfff3d8, roughness: .8 })); b.position.set(Math.cos(a) * .15, .68, Math.sin(a) * .15 - .06); neck.add(b); } }
  root.scale.setScalar(s); root.traverse(o => { if (o.isMesh) { o.castShadow = o.receiveShadow = true; } });
  // springs: lean is the body rocking on its round base, nod the loose head
  const d = { root, tilt, neck, s, x: 0, z: 0, lean: 0, leanV: 0, leanTo: 0, nod: 0, nodV: 0, yaw: 0, yawTo: 0, hop: 0, walkTo: null, speed: 1.2, stepT: 0,
    push(v) { d.leanV += v; }, get still() { return Math.abs(d.leanV) + Math.abs(d.nodV) < .25 && d.walkTo === null; },
    parts: { head: { o: neck, p: new THREE.Vector3(0, .34, .2), r: .36 * s }, body: { o: tilt, p: new THREE.Vector3(0, .62, .4), r: .55 * s } },
    step(dt) {
      if (d.walkTo !== null) { const dx = d.walkTo - d.x, m = Math.min(Math.abs(dx), d.speed * dt); d.x += Math.sign(dx) * m; d.stepT += dt * 9; d.leanTo = Math.sin(d.stepT) * .2; d.yawTo = Math.sign(dx) * .5; d.hop = Math.abs(Math.cos(d.stepT)) * .05; if (Math.abs(dx) < .01) { d.x = d.walkTo; d.walkTo = null; d.leanTo = 0; d.hop = 0; d.yawTo = 0; } }
      const a = (d.leanTo - d.lean) * 90 - d.leanV * 7; d.leanV += a * dt; d.lean += d.leanV * dt;
      const b = -d.nod * 160 - d.nodV * 4.2 - a * .55; d.nodV += b * dt; d.nod += d.nodV * dt; d.yaw += (d.yawTo - d.yaw) * Math.min(1, dt * 8);
      root.position.set(d.x - d.lean * .5 * s, d.hop, d.z); tilt.rotation.z = d.lean; neck.rotation.z = Math.max(-.5, Math.min(.5, d.nod)); root.rotation.y = d.yaw; } };
  return d;
}
