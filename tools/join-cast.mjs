// joins the separately sculpted dolls into one file for the game
import { readFileSync, writeFileSync } from 'fs';
const names = 'raja rani chintu cat goat elephant dadi dancer ravan you'.split(' '), bins = [], man = []; let at = 0;
for (const n of names) { const b = readFileSync(`shots/c_${n}.bin`), m = JSON.parse(readFileSync(`shots/c_${n}.json`)); for (const p of m) man.push({ ...p, at: p.at + at, ti: p.ti + at }); bins.push(b); at += b.length; }
writeFileSync('game/assets/cast.bin', Buffer.concat(bins)); writeFileSync('game/assets/cast.json', JSON.stringify(man)); console.log(man.length, 'parts', (at / 1e6).toFixed(2), 'MB');
