// The dolls: loads the sculpts, paints them, and gives each a heavy base and a loose head.
import * as THREE from 'three'; import { face, robes, flats } from './paint.js';
const M = (color, roughness = .36, metalness = 0, o = {}) => new THREE.MeshStandardMaterial({ color, roughness, metalness, ...o });
const base = { gold: M(0xe3a83a, .27, .35), pearl: M(0xfff1da, .22), red: M(0xc3142a, .14), hair: M(0x150e0e, .3), wood: M(0x7a4526, .5), green: M(0x2f7a34, .5), dark: M(0x3a1a18, .4), ivory: M(0xfff0d2, .3), pink: M(0xe8788a, .3), horn: M(0x5a4634, .4), white: M(0xfff6e6, .6), wheel: M(0xd23b2a, .4), roof: M(0xc3142a, .4), hat: M(0x2b4c7e, .6), plume: M(0xfff6e6, .7), veil: M(0xc2184a, .5), pin: M(0xe2562b, .5), choli: M(0x0d6b63, .4) };
const S = { raja: '#dd9560', rani: '#e8ab78', chintu: '#d58a55', dadi: '#c9c4bd', dancer: '#dc9a66', ravan: '#cf8350', you: '#c98050' };
let geo = null, man = null; const LO = {}; const texCache = {}, matCache = {};
const get = async u => { const [j, b] = await Promise.all([fetch(u + '.json').then(r => r.json()), fetch(u + '.bin').then(r => r.arrayBuffer())]); return { man: j, geo: b }; };
export async function loadCast(url = 'assets/cast') { const [h, l] = await Promise.all([get(url), get(url + '-lo')]); man = h.man; geo = h.geo; for (const p of man) p.b = geo; for (const p of l.man) { p.b = l.geo; p.lo2 = 1; } LO.man = l.man; }
const painted = (key, f) => texCache[key] ||= f();
const FACE = {
  raja: { skin: S.raja, tilak: 1, browTilt: .3 }, rani: { skin: S.rani, bindi: 1, lid: '#c97f8a', lip: '#c1123a', eye: 1.12 }, chintu: { skin: S.chintu, teeth: 1, eye: 1.25, cheek: .6 }, dancer: { skin: S.dancer, bindi: 1, lid: '#3f8f86', lip: '#c1123a', eye: 1.15 },
  ravan: { skin: S.ravan, tilak: 1, browTilt: 1.6, brow: 1.7, smile: -.6, eye: 1.15, lip: '#7e1420', cheek: .3 }, dadi: { skin: S.dadi, wrinkles: 1, cheek: .15, lip: '#b98f8a', lid: '#cdbfae', eye: .7, brow: .6, line: '#6d625a' }, dadiSleep: { skin: S.dadi, wrinkles: 1, cheek: .15, lip: '#b98f8a', closed: 1, brow: .6, line: '#6d625a' }, you: { skin: S.you, eye: 1.1, smile: 1.6 } };
const MAP = { cat: { 'body.fur': 'catBody', 'head.fur': 'catHead' }, goat: { 'body.fur': 'goatBody', 'head.fur': 'goatHead', 'body.cloth': 'goatCloth' }, elephant: { 'body.hide': 'eleBody', 'head.hide': 'eleHead', 'trunk.hide': 'eleTrunk', 'earF.hide': 'eleEar', 'earB.hide': 'eleEar', 'body.cloth': 'eleCloth' } };
const TINT = { raja: { robe2: M(0x0c6b4c), turban: M(0xf0872a, .55) }, chintu: { robe2: M(0xf0b321) }, cat: { fur3: M(0xe8892b, .5) }, goat: {}, elephant: { cap: M(0xb3141f, .45) }, dadi: { ghost: M(0x8fa3b4, .8), ghostskin: M(S.dadi), ghosthair: M(0xa9adb2, .5) }, dancer: { fan: M(0xd9541f, .45), choli: M(0x7a1240) }, rani: {}, ravan: {}, you: { robe: null } };
function material(doll, part, mat) {
  const k = doll + part; if (matCache[k]) return matCache[k]; let sh = null;
  if (part === 'head.face') sh = painted('face' + doll, () => face(FACE[doll])); else if (part === 'body.robe' && robes[doll]) sh = painted('robe' + doll, robes[doll]); else if (part === 'body.skirt') sh = painted('skirt', robes.skirt); else if (MAP[doll]?.[part]) sh = painted(MAP[doll][part], flats[MAP[doll][part]]);
  let m; if (sh) { m = M(0xffffff, part.includes('fur') || part.includes('hide') ? .5 : .34); m.map = sh.map; m.userData.box = sh.box; } else m = TINT[doll]?.[mat] || (mat === 'skin' ? M(S[doll] || S.raja) : base[mat]) || M(0xdddddd); if (doll === 'you' && mat === 'robe') m = matCache[k] || (sh ? m : M(0x2b4c7e)); return matCache[k] = m;
}
const geoCache = {};
function geometry(p, box) { const geo = p.b, key = p.doll + p.name + (p.lo2 || ''); if (geoCache[key]) return geoCache[key]; const g = new THREE.BufferGeometry(), q = new Uint16Array(geo, p.at, p.nv * 3), n = new Int8Array(geo, p.at + p.nv * 6, p.nv * 3), t = new Uint16Array(geo, p.ti, p.nt * 3), pos = new Float32Array(p.nv * 3);
  for (let i = 0; i < q.length; i++) pos[i] = p.lo[i % 3] + q[i] / 65535 * p.size[i % 3]; g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.BufferAttribute(new Int8Array(n), 3, true)); g.setIndex(new THREE.BufferAttribute(new Uint16Array(t), 1));
  if (box) { const uv = new Float32Array(p.nv * 2); for (let i = 0; i < p.nv; i++) { const x = p.uv === 'cyl' ? Math.atan2(pos[i * 3], pos[i * 3 + 2]) : pos[i * 3]; uv[i * 2] = (x - box[0]) / box[2]; uv[i * 2 + 1] = (pos[i * 3 + 1] - box[1]) / box[3]; } g.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); } return geoCache[key] = g; }
const NECK = { cat: [0, .74, .06], goat: [.56, 1.24, 0], elephant: [1.02, 2.02, 0], dancer: [0, 1.62, 0] }, AT = { cat: { tail: [.16, .1, -.2] }, elephant: { trunk: [.32, -.02, 0], earF: [-.12, .16, .43], earB: [-.12, .16, -.43], howdah: [-.12, 2.42, 0] } };
export function doll(name, { s = 1, lite = 0 } = {}) {
  const root = new THREE.Group(), tilt = new THREE.Group(), neck = new THREE.Group(), g = { body: tilt, head: neck }; root.add(tilt); tilt.add(neck); neck.position.set(...(NECK[name] || [0, 1.235, 0]));
  const G = k => { if (g[k]) return g[k]; const n = new THREE.Group(); n.position.set(...(AT[name]?.[k] || [0, 0, 0])); (['trunk', 'earF', 'earB'].includes(k) ? neck : tilt).add(n); return g[k] = n; };
  const arms = []; if (name === 'dancer') for (const x of [-1, 1]) { const up = new THREE.Group(), fo = new THREE.Group(); up.position.set(x * .215, 1.53, .02); fo.position.set(0, -.33, 0); up.add(fo); up.scale.x = x; tilt.add(up); arms.push({ up, fo }); }
  for (const p of lite ? LO.man : man) { if (p.doll !== name) continue; const [grp] = p.name.split('.'), m = material(name, p.name, p.mat); const mk = () => { const o = new THREE.Mesh(geometry(p, m.userData.box), m); o.castShadow = o.receiveShadow = true; o.name = p.name; return o; };
    if (grp === 'uparm') arms.forEach(a => a.up.add(mk())); else if (grp === 'forearm') arms.forEach(a => a.fo.add(mk())); else { const o = G(grp); if (p.off?.some?.(v => v)) o.position.set(...p.off); o.add(mk()); } }
  root.scale.setScalar(s); return { name, root, tilt, neck, g, arms, s };
}
export { FACE, painted, matCache, M };
