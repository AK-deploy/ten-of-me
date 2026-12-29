import * as THREE from 'three';
import { createShell } from '../../kit/shell.js'; import { createInput } from '../../kit/input.js';
import { createFilm } from './film.js'; import { pearDoll, paintTex } from './dolls.js';
const shell = createShell(), input = createInput(shell);
const R = new THREE.WebGLRenderer({ antialias: false, powerPreference: 'high-performance' }); R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFShadowMap; R.domElement.style.cssText = 'position:absolute;inset:0;width:100%;height:100%'; shell.box.append(R.domElement); R.outputColorSpace = THREE.LinearSRGBColorSpace;
shell.onResize(v => { R.setPixelRatio(v.dpr); R.setSize(v.cssW, v.cssH, false); });
const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(30, 720 / 1280, .1, 60); camera.position.set(0, 1.55, 10.2); camera.lookAt(0, 1.35, 0);
const film = createFilm(R);
const lamp = new THREE.SpotLight(0xfff1d6, 260, 0, .072, .5, 2); lamp.castShadow = true; lamp.shadow.mapSize.set(1024, 1024); lamp.shadow.bias = -.0006; lamp.shadow.radius = 3; lamp.position.set(1.5, 3.6, 8.6); scene.add(lamp, lamp.target);
const moon = new THREE.Group(); const m1 = new THREE.DirectionalLight(0xaec4ff, .1); m1.position.set(-3, 5, -1.5); const m2 = new THREE.DirectionalLight(0xaec4ff, .05); m2.position.set(3, 4, 5); moon.add(m1, m2); scene.add(moon);
const floor = new THREE.Mesh(new THREE.PlaneGeometry(14, 8), new THREE.MeshStandardMaterial({ roughness: .5, map: paintTex(512, 512, (g, w, h) => { for (let i = 0; i < 8; i++) for (let j = 0; j < 8; j++) { g.fillStyle = (i + j) % 2 ? '#4a4038' : '#16120f'; g.fillRect(i * 64, j * 64, 64, 64); } }) })); floor.material.map.repeat.set(2, 2); floor.material.map.wrapT = THREE.RepeatWrapping; floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);
film.show.backdrop.value = paintTex(540, 960, (g, w, h) => { const G = g.createLinearGradient(0, 0, 0, h); G.addColorStop(0, '#5b7f86'); G.addColorStop(.6, '#c9b48a'); G.addColorStop(.62, '#7c3a2a'); G.addColorStop(1, '#3a1d18'); g.fillStyle = G; g.fillRect(0, 0, w, h); }); film.show.backdrop.value.colorSpace = THREE.LinearSRGBColorSpace;
film.show.brush.value = paintTex(270, 480, (g, w, h) => { const im = g.createImageData(w, h); for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const row = Math.floor(y / 40), k = (row + (row % 2 ? 1 - x / w : x / w) + Math.sin(x * .3) * .03) / 12 * 255, i = (y * w + x) * 4; im.data[i] = im.data[i + 1] = im.data[i + 2] = k; im.data[i + 3] = 255; } g.putImageData(im, 0, 0); }); film.show.brush.value.colorSpace = THREE.LinearSRGBColorSpace;
const raja = pearDoll({ f: { moustache: 1, tilak: 1 }, r: { base: '#0f6b4a', under: '#b3141f', skin: '#e9a777' } }), rani = pearDoll({ f: { bindi: 1, skin: '#f0b98c' }, r: { base: '#b3141f', under: '#123a7a', skin: '#f0b98c' }, hat: 'bun' });
const all = [raja, rani]; for (const d of all) scene.add(d.root);
const levels = {
  pair: { on: [raja, rani], init() { raja.x = -.72; rani.x = .72; }, at: {} },
  twins: { on: [raja], init() { raja.x = -.75; }, at: { 4.2: () => { raja.walkTo = .75; raja.speed = 1.3; } } },
  fidget: { on: [rani], init() { rani.x = 0; }, at: { 1.5: () => rani.push(5), 4.5: () => rani.push(-6), 7.5: () => rani.push(5) } },
};
let L, t = 0, going = false, done = false, fired;
const aim = { x: 360, y: 640, on: false }, ray = new THREE.Raycaster(), plane = new THREE.Plane(new THREE.Vector3(0, 0, 1), -.3), hit = new THREE.Vector3();
function load(k) { L = levels[k]; t = 0; going = done = false; fired = new Set(); for (const d of all) { d.root.visible = L.on.includes(d); Object.assign(d, { lean: 0, leanV: 0, leanTo: 0, nod: 0, nodV: 0, walkTo: null, yaw: 0, yawTo: 0, hop: 0 }); } L.init(); film.clear(); film.show.expose.value = 0; film.show.paint.value = 0; }
input.on('down', o => { aim.x = o.x; aim.y = o.y; aim.on = true; if (!done) going = true; }); input.on('move', o => { aim.x = o.x; aim.y = o.y; }); input.on('up', () => aim.on = false);
shell.onUpdate(dt => { if (going && !done) { t += dt; for (const k in L.at) if (t >= +k && !fired.has(k)) { fired.add(k); L.at[k](); } if (t >= 10) { done = true; aim.on = false; } } for (const d of L.on) d.step(dt);
  film.show.t.value += dt; if (done) { film.show.expose.value = Math.min(1, film.show.expose.value + dt * 1.5); film.show.paint.value = Math.min(1, film.show.paint.value + dt * .5); }
  const on = aim.on && !done; ray.setFromCamera({ x: aim.x / shell.view.w * 2 - 1, y: 1 - aim.y / shell.view.h * 2 }, camera); if (ray.ray.intersectPlane(plane, hit)) lamp.target.position.copy(hit);
  film.show.on.value += ((on ? 1 : 0) - film.show.on.value) * .5; film.spot.set(aim.x / shell.view.w, 1 - aim.y / shell.view.h, .085, 0); 
  film.capture(scene, camera, lamp, moon, on); if (on) film.expose(dt); });
shell.onRender(() => film.draw());
window.G = { load, get t() { return t; }, shell, film, aim }; load(new URLSearchParams(location.search).get('l') || 'pair'); shell.start();
