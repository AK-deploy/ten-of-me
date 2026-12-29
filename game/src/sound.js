// Each plate has its own ten-second piece. If sound is only allowed after the finger lifts, the piece joins in at the right place.
import { createAudio } from '../../kit/audio.js';
const MO = [0, 2, 4, 7, 9, 12, 14, 16, 19, 21, 24], SFX = ['shutter', 'brush', 'ping', 'whoosh', 'thud', 'click', 'burn', 'tick', 'drone', 'sting0', 'sting1', 'sting2', 'sting3'];
export function createSound(ids) {
  const A = createAudio(); let want = null, cur = null, hiss = null, drone = null, k = 0, lampOn = false;
  A.load(Object.fromEntries([...SFX, ...ids].map(n => [n, `assets/snd/${n}.mp3`])));
  const fade = (h, s = .12) => { if (!h) return; try { h.g.gain.setTargetAtTime(0, A.now, s / 3); h.s.stop(A.now + s * 2); } catch { } };
  const stop = s => { fade(cur, s); cur = null; want = null; };
  function drones(v) { if (!A.running) return; if (!drone && A.has('drone')) { drone = A.play('drone', { loop: true, gain: 0, vary: 0, bus: A.music }); } drone?.g.gain.setTargetAtTime(v, A.now, .35); }
  function lamp(on, spark) { if (!A.ac) return; if (!hiss) { const n = A.ac.createBuffer(1, A.ac.sampleRate * 2, A.ac.sampleRate), d = n.getChannelData(0); let b = 0; for (let i = 0; i < d.length; i++) { const w = Math.random() * 2 - 1; b = b * .92 + w * .08; d[i] = w * .35 + b * 1.4 + (Math.random() < .0016 ? (Math.random() - .5) * 3 : 0); } const s = A.ac.createBufferSource(), f = A.ac.createBiquadFilter(), g = A.ac.createGain(); s.buffer = n; s.loop = true; f.type = 'bandpass'; f.Q.value = .5; g.gain.value = 0; s.connect(f).connect(g).connect(A.sfx); s.start(); hiss = { f, g }; }
    if (on !== lampOn) { lampOn = on; hiss.f.frequency.value = spark ? 5200 : 2600; hiss.g.gain.setTargetAtTime(on ? (spark ? .16 : .075) : 0, A.now, on ? .02 : .05); } }
  return { A, unlock: () => A.unlock(), stop, lamp,
    ready(p) { stop(.25); k = 0; drones(.34); want = null; }, begin(p) { k = 0; want = { id: p.id, t0: performance.now() }; drones(.0); },
    // called every frame with the seconds gone by on the plate
    follow(t) { if (want && !cur && A.running && A.has(want.id)) cur = A.play(want.id, { gain: .8, vary: 0, bus: A.music, offset: Math.max(0, t) }); },
    lit() { A.play('ping', { gain: .34, vary: 0, rate: 2 ** (MO[Math.min(k++, MO.length - 1)] / 12), gap: .04, wet: .3 }); }, burn() { A.play('burn', { gain: .5 }); }, shutter() { A.play('shutter', { gain: .8, vary: 0 }); }, brush() { A.play('brush', { gain: .5 }); },
    result(r) { A.play('sting' + r.n, { gain: .7, vary: 0 }); setTimeout(() => drones(.26), 1400); }, click() { A.play('click', { gain: .5 }); }, tick() { }, whoosh() { A.play('whoosh', { gain: .55 }); }, thud() { A.play('thud', { gain: .5 }); }, mute: m => A.mute(m), hush(p) { if (!A.ac) return; p ? A.suspend() : A.resume(); } };
}
