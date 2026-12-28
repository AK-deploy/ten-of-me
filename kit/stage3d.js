// three.js in the portrait stage: filmic light, soft shadows, and a resolution that drops by itself on slow phones.
import * as THREE from 'three';
export function createStage3d(shell, { fov = 38, bg = 0x000000, shadows = true, z = 0 } = {}) {
  const r = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' }); r.toneMapping = THREE.ACESFilmicToneMapping; r.shadowMap.enabled = shadows; r.shadowMap.type = THREE.PCFShadowMap;
  r.domElement.style.cssText = `position:absolute;inset:0;width:100%;height:100%;z-index:${z}`; shell.box.append(r.domElement);
  const scene = new THREE.Scene(); scene.background = new THREE.Color(bg); const camera = new THREE.PerspectiveCamera(fov, 720 / 1280, .1, 200);
  const base = Math.tan(fov * Math.PI / 360) / 1280; let q = 1, slow = 0, fast = 0, last = 0;
  const size = v => { r.setPixelRatio(v.dpr * q); r.setSize(v.cssW, v.cssH, false); camera.aspect = v.w / v.h; camera.fov = Math.atan(base * v.h) * 360 / Math.PI; camera.updateProjectionMatrix(); };
  shell.onResize(size);
  return { THREE, renderer: r, scene, camera, get quality() { return q; }, render() { const n = performance.now(), ms = n - last; last = n; if (ms < 200) { if (ms > 24) { slow++; fast = 0; } else if (++fast > 30) slow = Math.max(0, slow - 1); if (slow > 40 && q > .5) { q = Math.max(.5, q - .2); slow = 0; size(shell.view); } } r.render(scene, camera); },
    project(v) { const p = v.clone().project(camera); return { x: (p.x + 1) / 2 * shell.view.w, y: (1 - p.y) / 2 * shell.view.h }; } };
}
