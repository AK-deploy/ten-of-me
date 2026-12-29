# Ten of Me

A photograph takes ten seconds. The Raja would like to be in it more than once.

![Ten of Me](art/cover.png)

Touch to shine a lamp in a dark photo studio. Whatever you light in ten seconds stays in the picture. So light the Raja, wait for him to waddle across the room, and light him again: now there are two.

Made for [Slapjam #4](https://itch.io/jam/slapjam-ai-4), theme **10 Seconds**, by **Asish Kumar** and **Akash Kumar**, with Claude Code.

## The thirteen pictures

Every picture is one ten-second exposure. He holds his own head, flies without his goat, stands on his wife's tray, grows ten heads and climbs on his own shoulders. In the last one you are in the picture too.

- Before you touch, the lights are up and the dolls run through their ten seconds once, fast.
- Chalk outlines show what to light. An outline glows while the doll is standing in it.
- Touch, and the lights go down. Colour is where the lamp is now, silver is what the plate already holds, and the big number on the wall is the time left.
- Three marigolds: the picture is right, it is sharp, it is complete.

## How it works

- **The plate** (`game/src/film.js`) is a half-float buffer that only ever adds light, as film does. The scene is drawn twice each frame: once by the lamp alone, which goes onto the plate, and once by moonlight, which you only see.
- **The print** is composed in one shader: backdrop, brush strokes, arched mount, shadow.
- **The dolls** are sculpted as signed distance fields in Python (`tools/sculpt.py`, `tools/cast.py`) and turned into meshes at two levels of detail.
- **The paint, backdrops and marigolds** are drawn in code on canvas.
- **The music** (`tools/music.py`) is thirteen pieces of exactly ten seconds, four rounds of five beats, each landing on the shutter.
- **The marks** (`game/src/score.js`) count the light that fell on points of each doll, pose by pose.

The look comes from two real things: Thanjavur dolls, whose heavy round bases make them rock and nod, and Indian studio photographs painted over by hand.

## Run it

```
npm install
node tools/build.mjs --dev && node tools/serve.mjs game/out   # http://127.0.0.1:8174
node tools/build.mjs && node tools/pack.mjs dist ten-of-me.zip # the itch.io build
```

`tools/clumsy.mjs` plays every picture with a steady hand and with a late, shaky one, to see how hard it is. The test tools need `playwright-core` and its Chromium. The music tool needs macOS and the Logic Pro instruments; the finished pieces are in `game/assets/snd`.

`kit/` (screen fitting, touch input, sound unlocking) and the serving, browser and zip tools were written before the jam. The game was made during it.

## Credits

[three.js](https://threejs.org) (MIT). [Rozha One](https://fonts.google.com/specimen/Rozha+One) by Indian Type Foundry (SIL Open Font License, copy in `game/assets`). The wind, brass and bass notes are Logic Pro instruments playing our own music; drums, bells and plucked strings are synthesised.
