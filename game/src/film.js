// The photograph. Every step the lamp-lit picture is added to a float buffer, exactly as light adds up on a plate.
import * as THREE from 'three';
const quad = new THREE.PlaneGeometry(2, 2), cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
const VS = 'varying vec2 v; void main(){ v=uv; gl_Position=vec4(position.xy,0.,1.); }';
export function createFilm(renderer, w = 540, h = 960) {
  const rt = (W, H, o = {}) => new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, ...o });
  const lit = rt(w, h, { samples: 4 }), moon = rt(w, h, { samples: 2 }), film = rt(w, h, { depthBuffer: false });
  const pass = (fs, uniforms, extra = {}) => { const m = new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: fs, uniforms, depthTest: false, depthWrite: false, ...extra }); const s = new THREE.Scene(); s.add(new THREE.Mesh(quad, m)); return { s, m, u: uniforms }; };
  const add = pass(`varying vec2 v; uniform sampler2D lit; uniform float dt; uniform vec4 spot; uniform float asp;
    void main(){ vec4 c=texture2D(lit,v); vec2 d=(v-spot.xy)*vec2(asp,1.); float s=mix(1.-smoothstep(spot.z*.55,spot.z*1.15,length(d)), min(1.,dot(c.rgb,vec3(1.))*.5), spot.w); gl_FragColor=vec4(c.rgb*dt, c.a*s*dt); }`,
    { lit: { value: lit.texture }, dt: { value: 0 }, spot: { value: new THREE.Vector4(.5, .5, .1, 0) }, asp: { value: w / h } },
    { blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, blendSrcAlpha: THREE.OneFactor, blendDstAlpha: THREE.OneFactor });
  const show = pass(`varying vec2 v; uniform sampler2D lit,moon,film,backdrop,brush,mount; uniform float on,t,k,paint,expose,latent,flash,card,vh; uniform vec2 px; uniform vec4 spot;
    float h(vec2 p){ return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453); }
    float n(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y); }
    vec3 dens(vec3 e){ return 1.-exp(-e*k); }
    float ortho(vec3 c){ return dot(c,vec3(.24,.52,.24)); }
    vec4 plate(vec2 q){ vec4 f=texture2D(film,q); vec3 g=vec3(0.); for(int i=0;i<8;i++){ float a=float(i)*.785; g+=max(texture2D(film,q+vec2(cos(a),sin(a))*px*8.).rgb-1.25,0.); } f.rgb+=g*.06; return f; }
    void main(){
      // safe-area pixels, y down; at card=1 the plate sits in the window of the mount
      vec2 P=vec2(v.x*720.,(1.-v.y)*vh-(vh-1280.)*.5); float S=mix(1.,.74,card); vec2 C=mix(vec2(360.,690.),vec2(360.,576.),card), F=vec2(360.,690.);
      vec2 Q=(P-C)/S+F; vec2 q=vec2(Q.x/720.,1.-(Q.y+(vh-1280.)*.5)/vh); vec2 bq=vec2(Q.x/720.,1.-Q.y/1280.);
      vec4 f=plate(q); vec3 e=f.rgb; float s=ortho(dens(e)); s=pow(smoothstep(0.,1.02,s),.86);
      vec3 silver=mix(vec3(.0045,.0032,.0036),vec3(1.,.95,.86),s);
      vec3 L=texture2D(lit,q).rgb*on, live=1.-exp(-L*1.35), m=texture2D(moon,q).rgb;
      vec3 room=silver*latent*(1.-live*.5)+live*vec3(1.,.9,.72)+m*vec3(.46,.6,.95)*(1.-clamp(s*1.6,0.,1.));
      vec2 sd=(q-spot.xy)*vec2(720./vh,1.); float sg=1.-smoothstep(spot.z*.2,spot.z*1.25,length(sd)); float mote=smoothstep(.93,1.,n(q*vec2(46.,46.*vh/720.)+vec2(t*.35,-t*.5)))*1.2+smoothstep(.95,1.,n(q*vec2(90.,90.*vh/720.)+vec2(-t*.5,-t*.8)));
      room+=vec3(1.,.72,.36)*on*sg*(.022+.16*mote);
      float a=1.-exp(-f.a*3.6); float sh=1.-exp(-texture2D(film,q+vec2(-.022,.014)).a*2.); vec3 bd=texture2D(backdrop,clamp(bq,0.,1.)).rgb; bd=pow(bd,vec3(2.2)); bd*=1.-.42*sh*(1.-a);
      vec3 col=dens(e*1.2); col=mix(vec3(ortho(col)),col,1.22); vec3 painted=mix(bd,col*1.05,a); painted+=col*(1.-a)*.8;
      vec3 paper=mix(vec3(.30,.235,.165),vec3(1.,.95,.84),n(q*vec2(6.,9.))*.06); paper=mix(paper*.62,silver*vec3(1.02,.98,.9),a); paper+=silver*(1.-a)*.6;
      float b=texture2D(brush,clamp(bq,0.,1.)).r; float p=smoothstep(b-.035,b+.035,paint*1.1-.05); vec3 print=mix(paper,painted,p);
      vec3 c=mix(room,print,expose); float gr=h(v*vec2(911.,1523.)+fract(t)*17.)-.5; c+=gr*(.006+.05*ortho(c))*(1.-expose*.4); vec2 w=v-.5; c*=1.-dot(w,w)*.7*(1.-expose);
      if(card>0.){ vec2 M=vec2(360.,576.)+(P-C)*(.74/S); vec4 mt=texture2D(mount,vec2(M.x/720.,1.-M.y/1280.)); if(M.y<0.||M.y>1280.||M.x<0.||M.x>720.) mt=vec4(.012,.006,.005,1.); else mt.rgb=pow(mt.rgb,vec3(2.2)); vec2 ew=(P-C)/vec2(250.,400.); c=mix(c*(1.-expose*.18*smoothstep(.75,1.05,max(abs(ew.x),abs(ew.y)))),mt.rgb,mt.a*smoothstep(0.,.55,card)); }
      c+=flash*vec3(1.,.93,.8); gl_FragColor=vec4(pow(clamp(c,0.,1.),vec3(1./2.2)),1.); }`,
    { lit: { value: lit.texture }, moon: { value: moon.texture }, film: { value: film.texture }, backdrop: { value: null }, brush: { value: null }, mount: { value: null }, on: { value: 0 }, t: { value: 0 }, k: { value: 1.35 }, paint: { value: 0 }, expose: { value: 0 }, latent: { value: .6 }, flash: { value: 0 }, card: { value: 0 }, vh: { value: 1280 }, spot: add.u.spot, px: { value: new THREE.Vector2(1 / w, 1 / h) } });
  const clear = new THREE.Color(0);
  let H = h, printRT = null;
  return { lit, moon, film, show: show.u, lighter(q) { for (const t of [lit, moon]) { t.samples = q > 1 ? 0 : 2; t.dispose(); t.setSize(Math.round(w * (q > 1 ? .7 : 1)), Math.round(H * (q > 1 ? .7 : 1))); } }, spot: add.u.spot.value,
    resize(vh) { const nh = Math.round(w * vh / 720); show.u.vh.value = vh; if (nh === H) return; H = nh; for (const t of [lit, moon, film]) t.setSize(w, nh); show.u.px.value.set(1 / w, 1 / nh); add.u.asp.value = w / nh; },
    clear() { renderer.setRenderTarget(film); renderer.setClearColor(clear, 0); renderer.clear(); renderer.setRenderTarget(null); },
    // the scene lit by the lamp only, then by the moon only
    capture(scene, camera, lamp, moonLight, on, { spark, dark = [] } = {}) {
      renderer.setClearColor(clear, 0); const sp = spark || [];
      if (on || spark) { if (lamp) lamp.visible = true; for (const o of sp) o.visible = true; moonLight.visible = false; renderer.shadowMap.autoUpdate = !!lamp; renderer.setRenderTarget(lit); renderer.clear(); renderer.render(scene, camera); }
      if (lamp) lamp.visible = false; for (const o of sp) o.visible = false; for (const o of dark) o.visible = false; moonLight.visible = true; renderer.shadowMap.autoUpdate = false; renderer.setRenderTarget(moon); renderer.clear(); renderer.render(scene, camera); renderer.setRenderTarget(null); for (const o of dark) o.visible = true;
    },
    expose(dt, all) { add.u.dt.value = dt; add.u.spot.value.w = all ? 1 : 0; const ac = renderer.autoClear; renderer.autoClear = false; renderer.setRenderTarget(film); renderer.render(add.s, cam); renderer.setRenderTarget(null); renderer.autoClear = ac; },
    draw() { renderer.setRenderTarget(null); renderer.render(show.s, cam); },
    // where the dolls stand right now, as a black and white picture (tools/marks.mjs turns it into chalk outlines)
    shape() { const W = moon.width, HH = moon.height, b = new Uint16Array(W * HH * 4); renderer.readRenderTargetPixels(moon, 0, 0, W, HH, b); const c = document.createElement('canvas'); c.width = W; c.height = HH; const g = c.getContext('2d'), im = g.createImageData(W, HH); for (let y = 0; y < HH; y++) for (let x = 0; x < W; x++) { const v = b[((HH - 1 - y) * W + x) * 4 + 3] > 0x3400 ? 255 : 0, k = (y * W + x) * 4; im.data[k] = im.data[k + 1] = im.data[k + 2] = v; im.data[k + 3] = 255; } g.putImageData(im, 0, 0); return c; },
    // the finished card as a canvas
    print(W = 720, HH = 1280) { const u = show.u, keep = [u.card.value, u.paint.value, u.expose.value, u.vh.value, u.flash.value, u.px.value.y]; const t = new THREE.WebGLRenderTarget(W, HH); const full = u.vh.value; u.flash.value = 0; renderer.setRenderTarget(t); renderer.render(show.s, cam); const b = new Uint8Array(W * HH * 4); renderer.readRenderTargetPixels(t, 0, 0, W, HH, b); renderer.setRenderTarget(null); t.dispose(); u.flash.value = keep[4]; const c = document.createElement('canvas'); c.width = W; c.height = HH; const g = c.getContext('2d'), im = g.createImageData(W, HH); for (let y = 0; y < HH; y++) im.data.set(b.subarray((HH - 1 - y) * W * 4, (HH - y) * W * 4), y * W * 4); g.putImageData(im, 0, 0); return c; } };
}
