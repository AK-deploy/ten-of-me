import { build } from 'esbuild'; import { cpSync, mkdirSync, rmSync, existsSync } from 'fs';
const dev = process.argv.includes('--dev'), out = dev ? 'game/out' : 'dist'; rmSync(out, { recursive: true, force: true }); mkdirSync(out, { recursive: true });
const pages = dev ? ['main', 'look', 'rough'].filter(p => existsSync(`game/src/${p}.js`)) : ['main'];
await build({ entryPoints: pages.map(p => `game/src/${p}.js`), bundle: true, format: 'esm', outdir: out, minify: !dev, logLevel: 'warning', target: 'es2022', loader: { '.woff2': 'file' } });
cpSync('game/index.html', out + '/index.html'); if (existsSync('game/assets')) cpSync('game/assets', out + '/assets', { recursive: true });
if (dev) for (const p of ['look', 'rough']) { const { readFileSync, writeFileSync } = await import('fs'); writeFileSync(`${out}/${p}.html`, `<!doctype html><meta name=viewport content="width=device-width,initial-scale=1"><link rel=icon href="data:,"><style>html,body{margin:0;height:100%;background:#0b0807;overflow:hidden}</style><body><script type=module src=${p}.js></script>`); }
