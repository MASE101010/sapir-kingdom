// The explainer stage (v2, 20.12): real lit 3D (three.js, soft shadows, studio reflections), a camera that moves
// between keyed shots, captions cut from the dub's word timings, and DOM overlays (stamps, labels, cards) that stay
// crisp. Everything is a pure function of the time t, so any frame can be rendered alone.
//   const S = await createStage(voice, opts);  scene module: export default { palette, build(S), update(S, t) }
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
export { THREE, RoundedBoxGeometry };

export const W = 1080, H = 1920;
// what Instagram, TikTok and Shorts cover: text stays inside this box
export const SAFE = { l: 70, r: 950, t: 260, b: 1500 };

export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const lerp = (a, b, k) => a + (b - a) * k;
export const seg = (t, a, b) => clamp((t - a) / (b - a));              // 0 before a, 1 after b
export const ease = k => k * k * (3 - 2 * k);
export const easeOut = k => 1 - Math.pow(1 - k, 3);
export const easeIn = k => k * k * k;
export const back = k => { const c = 1.70158; return 1 + (c + 1) * Math.pow(k - 1, 3) + c * Math.pow(k - 1, 2); };
export const bounce = k => { const n = 7.5625, d = 2.75; if (k < 1 / d) return n * k * k; if (k < 2 / d) return n * (k -= 1.5 / d) * k + .75; if (k < 2.5 / d) return n * (k -= 2.25 / d) * k + .9375; return n * (k -= 2.625 / d) * k + .984375; };
export const pulse = (t, a, b, fade = .25) => seg(t, a, a + fade) * (1 - seg(t, b - fade, b));   // 1 between a and b
export function rand(seed) { let s = seed >>> 0; return () => { s = (s + 0x6D2B79F5) | 0; let x = Math.imul(s ^ (s >>> 15), 1 | s); x = (x + Math.imul(x ^ (x >>> 7), 61 | x)) ^ x; return ((x ^ (x >>> 14)) >>> 0) / 4294967296; }; }
const NIKUD = /[\u0591-\u05C7]/g;
export const plain = s => s.replace(NIKUD, '');

export async function createStage(voice, { palette = {}, shadows = true } = {}) {
  const P = { top: '#5aa2e6', bottom: '#2c66ad', floor: 0x2f6db8, accent: '#e8b323', bad: '#e5484d', good: '#2fbf71', ...palette };

  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true });
  renderer.setSize(W, H); renderer.setPixelRatio(1);
  renderer.outputColorSpace = THREE.SRGBColorSpace; renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.08;
  renderer.shadowMap.enabled = shadows; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  document.getElementById('gl').appendChild(renderer.domElement);

  const scene = new THREE.Scene();
  const pm = new THREE.PMREMGenerator(renderer); scene.environment = pm.fromScene(new RoomEnvironment(), .04).texture; scene.environmentIntensity = .55;
  const camera = new THREE.PerspectiveCamera(30, W / H, .05, 200);
  scene.fog = new THREE.Fog(P.bottom, P.fog?.[0] ?? 11, P.fog?.[1] ?? 30);
  { // the studio: a sky dome whose horizon is the fog colour, and a floor that fades into it, so there is no edge anywhere
    const c = document.createElement('canvas'); c.width = 4; c.height = 256; const g = c.getContext('2d'), gr = g.createLinearGradient(0, 0, 0, 256);
    gr.addColorStop(0, P.top); gr.addColorStop(.42, P.top); gr.addColorStop(.5, P.bottom); gr.addColorStop(1, P.bottom); g.fillStyle = gr; g.fillRect(0, 0, 4, 256);
    const tx = new THREE.CanvasTexture(c); tx.colorSpace = THREE.SRGBColorSpace;
    const dome = new THREE.Mesh(new THREE.SphereGeometry(150, 32, 32), new THREE.MeshBasicMaterial({ map: tx, side: THREE.BackSide, fog: false, toneMapped: false })); scene.add(dome);
    const floor = new THREE.Mesh(new THREE.PlaneGeometry(600, 600), new THREE.MeshStandardMaterial({ color: P.floor, roughness: .82 })); floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);
    renderer.domElement.__dome = dome; }

  const key = new THREE.DirectionalLight(0xfff1dc, 2.6); key.position.set(3.2, 6, 4.2); key.castShadow = shadows;
  key.shadow.mapSize.set(2048, 2048); key.shadow.bias = -.0004; key.shadow.normalBias = .02; key.shadow.radius = 5;
  Object.assign(key.shadow.camera, { left: -4, right: 4, top: 4, bottom: -4, near: .5, far: 20 });
  const fill = new THREE.DirectionalLight(0x9fc4ff, .7); fill.position.set(-4, 2.5, 2);
  const rim = new THREE.DirectionalLight(0xffffff, 1.1); rim.position.set(-2, 3, -5);
  scene.add(key, fill, rim, new THREE.HemisphereLight(0xdfe9ff, 0x3a2f28, .55));

  // ---- time: lines and words of the dub
  const lines = voice.lines, duration = voice.duration;
  const L = (i, dt = 0) => lines[clamp(i, 0, lines.length - 1)].start + dt;
  const E = (i, dt = 0) => lines[clamp(i, 0, lines.length - 1)].end + dt;
  // the moment a word is said: Wd(6, 'מנגבים') or Wd(6, 2)
  const Wd = (i, w, dt = 0) => { const ws = lines[i].words; const k = typeof w === 'number' ? ws[w] : ws.find(x => plain(x.w).includes(w)); return (k ? k.s : lines[i].start) + dt; };

  // ---- camera: keyed shots { t, pos, look, fov }, eased, with a slow breathing drift
  let shots = [];
  const v = (a) => new THREE.Vector3(...a);
  function setShots(list) { shots = list.map(s => ({ ease: 1.1, fov: 30, up: 110, ...s })).sort((a, b) => a.t - b.t); }
  function poseCamera(t) {
    let i = 0; while (i + 1 < shots.length && shots[i + 1].t <= t) i++;
    const b = shots[i], a = shots[Math.max(0, i - 1)];
    const k = b.cut || i === 0 ? 1 : ease(seg(t, b.t, b.t + b.ease));
    const pos = v(a.pos).lerp(v(b.pos), k), look = v(a.look).lerp(v(b.look), k);
    const age = t - b.t;                                               // a slow push in and a small drift keep every shot alive
    const push = 1 - (b.push ?? .035) * (1 - Math.exp(-age / 3));
    pos.sub(look).multiplyScalar(push).add(look);
    if (b.orbit) pos.sub(look).applyAxisAngle(new THREE.Vector3(0, 1, 0), THREE.MathUtils.degToRad(b.orbit * age)).add(look);
    pos.x += Math.sin(t * .6) * .012; pos.y += Math.sin(t * .47 + 1) * .01;
    camera.position.copy(pos); camera.fov = lerp(a.fov, b.fov, k); camera.setViewOffset(W, H, 0, lerp(a.up, b.up, k), W, H); camera.updateProjectionMatrix(); camera.lookAt(look); renderer.domElement.__dome.position.copy(pos).setY(0); camera.updateMatrixWorld(true);
  }
  const shake = (t, t0, dur = .35, amp = .03) => { const k = 1 - seg(t, t0, t0 + dur); if (t < t0 || k <= 0) return; camera.position.x += Math.sin(t * 90) * amp * k; camera.position.y += Math.cos(t * 77) * amp * k; };

  // ---- overlays
  const ui = document.getElementById('ui');
  const el = (cls, html = '', css = '') => { const d = document.createElement('div'); d.className = cls; d.innerHTML = html; d.style.cssText = css; ui.appendChild(d); return d; };
  const show = (d, k, { y = 0, s0 = .6, pop = true } = {}) => { d.style.opacity = clamp(k * 2); const s = pop ? lerp(s0, 1, back(clamp(k))) : 1; d.style.transform = `${d.dataset.base ?? ''} translateY(${(1 - ease(clamp(k))) * y}px) scale(${s})`; };
  const project = (p) => { const q = (p.isVector3 ? p.clone() : v(p)).project(camera); return [(q.x * .5 + .5) * W, (-q.y * .5 + .5) * H]; };

  // captions: at most three words, cut at the script's commas, the spoken word lights up
  const cap = el('cap'); const chunks = [];
  lines.forEach((ln, li) => { let cur = []; const flush = () => { if (cur.length) { chunks.push({ li, words: cur }); cur = []; } };
    ln.words.forEach(w => { cur.push(w); const txt = cur.map(x => plain(x.d ?? x.w)).join(' '); if (/[,.:?!…]$/.test(w.w) || cur.length >= 3 || txt.length > 15) { const no = cur.length > 1 && plain(w.d ?? w.w) === 'לא' ? cur.pop() : null; flush(); if (no) cur = [no]; } }); flush(); });   // לא stays with its verb: "תצליח!" alone says the opposite
  chunks.forEach(c => c.s = c.words[0].s);
  chunks.forEach((c, i) => { c.e = i + 1 < chunks.length ? Math.min(chunks[i + 1].s, c.words.at(-1).e + .5) : c.words.at(-1).e + .4; });
  const clean = w => plain(w).replace(/[,.:…]/g, '');
  let capOff = () => false;
  function poseCaption(t) {
    const c = chunks.find(c => t >= c.s && t < c.e);
    if (!c || capOff(t)) { cap.style.opacity = 0; return; }
    const sig = chunks.indexOf(c); if (cap.dataset.sig != sig) { cap.dataset.sig = sig; cap.innerHTML = c.words.map(w => `<span>${clean(w.d ?? w.w)}</span>`).join(''); }
    [...cap.children].forEach((sp, i) => sp.className = t >= c.words[i].s ? (t < c.words[i].e + .08 ? 'on' : 'said') : '');
    cap.style.opacity = 1; cap.style.transform = `translateX(-50%) scale(${lerp(.82, 1, back(seg(t, c.s, c.s + .14)))})`;
  }

  // a label tied to a point of the scene, with a leader line
  const svg = document.getElementById('lines');
  function label(text, { dx = 0, dy = -170, color = '#fff' } = {}) {
    const d = el('label', text), ln = document.createElementNS('http://www.w3.org/2000/svg', 'path'), dot = document.createElementNS('http://www.w3.org/2000/svg', 'circle');
    ln.setAttribute('fill', 'none'); ln.setAttribute('stroke', color); ln.setAttribute('stroke-width', 5); ln.setAttribute('stroke-linecap', 'round'); dot.setAttribute('r', 11); dot.setAttribute('fill', color); svg.append(ln, dot);
    return { at(p, k) { const [x, y] = project(p); const lx = clamp(x + dx, SAFE.l + 170, SAFE.r - 170), ly = clamp(y + dy, SAFE.t + 40, SAFE.b - 300); const kk = clamp(k);
      d.style.left = lx + 'px'; d.style.top = ly + 'px'; d.style.opacity = clamp(kk * 3 - 1.2); d.style.transform = `translate(-50%,-50%) scale(${lerp(.7, 1, back(clamp(kk * 1.6 - .6)))})`;
      const g = ease(clamp(kk * 2)), ex = lerp(x, lx, g), ey = lerp(y, ly + (dy < 0 ? 38 : -38), g);
      ln.setAttribute('d', `M${x} ${y} L${ex} ${ey}`); ln.style.opacity = dot.style.opacity = kk > 0 ? 1 : 0; dot.setAttribute('cx', x); dot.setAttribute('cy', y); dot.setAttribute('r', 11 * clamp(kk * 4)); } };
  }

  function render(t, update) { poseCamera(t); update?.(t); poseCaption(t); renderer.render(scene, camera); }
  return { THREE, scene, camera, renderer, P, lines, duration, L, E, Wd, setShots, shake, ui, el, show, project, label, render, key, fill, rim, setCapOff: f => capOff = f };
}

// ---- small builders shared by the scenes
export const mat = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: .55, metalness: 0, ...o });
export function mesh(geo, material, { pos = [0, 0, 0], rot = [0, 0, 0], shadow = true, receive = true } = {}) {
  const m = new THREE.Mesh(geo, material); m.position.set(...pos); m.rotation.set(...rot); m.castShadow = shadow; m.receiveShadow = receive; return m;
}
export function table(scene, color = 0xd9c4a3, y = 0) {
  const g = new THREE.CircleGeometry(30, 64); const m = mesh(g, mat(color, { roughness: .85 }), { rot: [-Math.PI / 2, 0, 0], pos: [0, y, 0], shadow: false }); scene.add(m); return m;
}
export function canvasTex(w, h, draw) { const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'); draw(g, w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; }
