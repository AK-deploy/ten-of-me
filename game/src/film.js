// The photograph. Every step the lamp-lit picture is added to a float buffer, exactly as light adds up on a plate.
import * as THREE from 'three';
const quad = new THREE.PlaneGeometry(2, 2), cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
const VS = 'varying vec2 v; void main(){ v=uv; gl_Position=vec4(position.xy,0.,1.); }';
export function createFilm(renderer, w = 540, h = 960) {
  const rt = (W, H, o = {}) => new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, ...o });
  const lit = rt(w, h, { samples: 4 }), moon = rt(w, h, { samples: 2 }), film = rt(w, h, { depthBuffer: false });
  const pass = (fs, uniforms, extra = {}) => { const m = new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: fs, uniforms, depthTest: false, depthWrite: false, ...extra }); const s = new THREE.Scene(); s.add(new THREE.Mesh(quad, m)); return { s, m, u: uniforms }; };
  const add = pass(`varying vec2 v; uniform sampler2D lit; uniform float dt; uniform vec4 spot; uniform float asp;
    void main(){ vec4 c=texture2D(lit,v); vec2 d=(v-spot.xy)*vec2(asp,1.); float s=1.-smoothstep(spot.z*.55,spot.z*1.15,length(d)); gl_FragColor=vec4(c.rgb*dt, c.a*s*dt); }`,
    { lit: { value: lit.texture }, dt: { value: 0 }, spot: { value: new THREE.Vector4(.5, .5, .1, 0) }, asp: { value: w / h } },
    { blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, blendSrcAlpha: THREE.OneFactor, blendDstAlpha: THREE.OneFactor });
  const show = pass(`varying vec2 v; uniform sampler2D lit,moon,film,backdrop,brush; uniform float on,t,k,paint,expose,latent,flash; uniform vec2 px;
    float h(vec2 p){ return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453); }
    float n(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y); }
    vec3 dens(vec3 e){ return 1.-exp(-e*k); }
    float ortho(vec3 c){ return dot(c,vec3(.24,.52,.24)); }
    void main(){
      vec4 f=texture2D(film,v); vec3 e=f.rgb;
      vec3 glow=vec3(0.); for(int i=0;i<8;i++){ float a=float(i)*.785; glow+=max(texture2D(film,v+vec2(cos(a),sin(a))*px*9.).rgb-1.1,0.); } e+=glow*.05;
      float s=ortho(dens(e)); s=smoothstep(.0,1.02,s); s=pow(s,.92);
      vec3 silver=mix(vec3(.035,.026,.022),vec3(1.,.955,.87),s);
      float g=h(v*vec2(911.,1523.)+fract(t)*17.)-.5; 
      // live room: what is on the plate so far, the lamp now, and a little moonlight
      vec3 L=texture2D(lit,v).rgb*on; vec3 live=1.-exp(-L*1.5);
      vec3 m=texture2D(moon,v).rgb; vec3 room=silver*latent*(1.-live*.55)+live*vec3(1.,.9,.72)+m*vec3(.36,.5,.8)*(1.-s*.8);
      // the print: paper, silver, then colour brushed on
      vec3 col=dens(e*1.12); float a=1.-exp(-f.a*3.2); vec3 bd=texture2D(backdrop,v).rgb; 
      col=mix(vec3(ortho(col)),col,1.28); vec3 painted=mix(bd,col*1.04,a); painted=mix(painted,col+bd*.12,clamp(ortho(col)*1.2-a,0.,1.));
      vec3 paper=silver*vec3(1.02,.98,.9)+(1.-a)*vec3(.09,.07,.055);
      float b=texture2D(brush,v).r; float p=smoothstep(b-.05,b+.05,paint*1.12-.05);
      vec3 print=mix(paper,painted,p);
      vec3 c=mix(room,print,expose); c+=g*.035*(1.-expose*.4); vec2 q=v-.5; c*=1.-dot(q,q)*.75*(1.-expose*.5); c+=flash;
      gl_FragColor=vec4(pow(clamp(c,0.,1.),vec3(1./2.2)),1.); }`,
    { lit: { value: lit.texture }, moon: { value: moon.texture }, film: { value: film.texture }, backdrop: { value: null }, brush: { value: null }, on: { value: 0 }, t: { value: 0 }, k: { value: 1.35 }, paint: { value: 0 }, expose: { value: 0 }, latent: { value: .55 }, flash: { value: 0 }, px: { value: new THREE.Vector2(1 / w, 1 / h) } });
  const clear = new THREE.Color(0);
  return { w, h, lit, moon, film, show: show.u, spot: add.u.spot.value,
    clear() { renderer.setRenderTarget(film); renderer.setClearColor(clear, 0); renderer.clear(); renderer.setRenderTarget(null); },
    // draw the scene lit by the lamp only, then by the moon only
    capture(scene, camera, lamp, moonLight, on) {
      renderer.setClearColor(clear, 0);
      if (on) { lamp.visible = true; moonLight.visible = false; renderer.shadowMap.autoUpdate = true; renderer.setRenderTarget(lit); renderer.clear(); renderer.render(scene, camera); }
      lamp.visible = false; moonLight.visible = true; renderer.shadowMap.autoUpdate = false; renderer.setRenderTarget(moon); renderer.clear(); renderer.render(scene, camera); renderer.setRenderTarget(null);
    },
    expose(dt) { add.u.dt.value = dt; const ac = renderer.autoClear; renderer.autoClear = false; renderer.setRenderTarget(film); renderer.render(add.s, cam); renderer.setRenderTarget(null); renderer.autoClear = ac; },
    draw() { renderer.setRenderTarget(null); renderer.render(show.s, cam); } };
}
