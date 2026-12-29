import { createAudio } from '../../kit/audio.js';
export function createSound() { const A = createAudio(); const n = () => { }; return { A, unlock: () => A.unlock(), ready: n, begin: n, lamp: n, shutter: n, brush: n, result: n, click: n, tick: n, whoosh: n, mute: m => A.mute(m) }; }
