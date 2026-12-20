// Props the explainer scenes share. Sizes in "hand" units: a phone is 0.72 wide and 1.5 tall.
import { THREE, mat, mesh, canvasTex, lerp, clamp, rand } from './stage.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

const rrect = (w, h, r) => { const s = new THREE.Shape(), x = -w / 2, y = -h / 2; s.moveTo(x + r, y); s.lineTo(x + w - r, y); s.absarc(x + w - r, y + r, r, -Math.PI / 2, 0); s.lineTo(x + w, y + h - r); s.absarc(x + w - r, y + h - r, r, 0, Math.PI / 2);
  s.lineTo(x + r, y + h); s.absarc(x + r, y + h - r, r, Math.PI / 2, Math.PI); s.lineTo(x, y + r); s.absarc(x + r, y + r, r, Math.PI, Math.PI * 1.5); return s; };
export const slab = (w, h, d, r, bevel = .012) => { const g = new THREE.ExtrudeGeometry(rrect(w - bevel * 2, h - bevel * 2, r), { depth: d - bevel * 2, bevelEnabled: true, bevelThickness: bevel, bevelSize: bevel, bevelSegments: 4, curveSegments: 20 }); g.translate(0, 0, -(d - bevel * 2) / 2); return g; };

// ---- a phone. Screen toward +z, charging port at the bottom edge (-y).
const screens = {};
function screenTex(kind) {
  return screens[kind] ??= canvasTex(432, 912, (g, w, h) => {
    if (kind === 'off') { g.fillStyle = '#050608'; g.fillRect(0, 0, w, h); return; }
    const gr = g.createLinearGradient(0, 0, w, h); gr.addColorStop(0, '#5b3fd6'); gr.addColorStop(.5, '#e0457b'); gr.addColorStop(1, '#ffb347'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    g.fillStyle = 'rgba(255,255,255,.14)'; g.beginPath(); g.arc(w * .2, h * .78, 230, 0, 7); g.fill(); g.beginPath(); g.arc(w * .95, h * .3, 180, 0, 7); g.fill();
    g.fillStyle = '#fff'; g.textAlign = 'center'; g.direction = 'ltr';
    if (kind === 'on') { g.font = '800 124px Rubik, sans-serif'; g.fillText('12:07', w / 2, 270); g.font = '500 34px Rubik, sans-serif'; g.fillText('20.12', w / 2, 150);
      g.fillStyle = 'rgba(255,255,255,.85)'; g.beginPath(); g.roundRect(w / 2 - 70, h - 40, 140, 10, 5); g.fill(); }
    else { g.fillStyle = 'rgba(5,6,10,.55)'; g.fillRect(0, 0, w, h); g.fillStyle = 'rgba(255,255,255,.22)'; g.beginPath(); g.roundRect(46, 330, w - 92, 120, 60); g.fill();
      g.fillStyle = '#fff'; g.beginPath(); g.arc(46 + 60, 390, 50, 0, 7); g.fill(); g.strokeStyle = '#e5484d'; g.lineWidth = 9; g.lineCap = 'round'; g.beginPath(); g.arc(106, 392, 22, -1.05, Math.PI + 1.05); g.stroke(); g.beginPath(); g.moveTo(106, 362); g.lineTo(106, 390); g.stroke();
      g.fillStyle = 'rgba(255,255,255,.9)'; g.font = '700 40px Rubik, sans-serif'; g.direction = 'rtl'; g.fillText('החליקו לכיבוי', w / 2 + 40, 404); }
  });
}
export function makePhone({ xray = false, R = rand(1) } = {}) {
  const group = new THREE.Group(), Wd = .72, Hd = 1.5, D = .085;
  const bodyM = xray ? new THREE.MeshStandardMaterial({ color: 0xbfd9ff, transparent: true, opacity: .2, roughness: .1, metalness: .2, depthWrite: false, side: THREE.DoubleSide })
    : mat(0x23262e, { metalness: .9, roughness: .3 });
  const body = mesh(slab(Wd, Hd, D, .115), bodyM, { shadow: !xray }); group.add(body);
  let screen, inner;
  if (!xray) {
    const sm = new THREE.MeshBasicMaterial({ map: screenTex('on') });            // a screen lights itself: unlit, faded to black when off
    screen = mesh(new THREE.ShapeGeometry(rrect(Wd - .05, Hd - .05, .095), 20), sm, { pos: [0, 0, D / 2 + .001], shadow: false });
    { const uv = screen.geometry.attributes.uv, p = screen.geometry.attributes.position; for (let i = 0; i < uv.count; i++) uv.setXY(i, p.getX(i) / (Wd - .05) + .5, p.getY(i) / (Hd - .05) + .5); }
    group.add(screen);
    group.add(mesh(new THREE.CapsuleGeometry(.018, .08, 4, 10), mat(0x050506), { pos: [0, Hd / 2 - .075, D / 2 + .002], rot: [0, 0, Math.PI / 2], shadow: false }));
    const bump = mesh(slab(.3, .3, .03, .07, .008), mat(0x2d313a, { metalness: .9, roughness: .25 }), { pos: [-.16, Hd / 2 - .22, -D / 2 - .012] }); group.add(bump);
    for (const [x, y] of [[-.22, .56], [-.1, .56], [-.16, .47]]) group.add(mesh(new THREE.CylinderGeometry(.045, .045, .02, 24), mat(0x0a0b0e, { metalness: .6, roughness: .1 }), { pos: [x, y + .0, -D / 2 - .03], rot: [Math.PI / 2, 0, 0] }));
  } else {
    inner = new THREE.Group(); group.add(inner);
    inner.add(mesh(slab(.5, .78, .045, .04, .006), mat(0x3b4252, { roughness: .5, metalness: .4 }), { pos: [.05, -.2, 0], shadow: false }));                         // the battery
    inner.add(mesh(new THREE.BoxGeometry(.4, .04, .05), mat(0xf2c14e, { metalness: .8, roughness: .3 }), { pos: [.05, .14, 0], shadow: false }));
    inner.add(mesh(slab(.56, .42, .03, .03, .004), mat(0x167a55, { roughness: .6 }), { pos: [.02, .46, 0], shadow: false }));                                       // the board
    for (const [x, y, s] of [[-.12, .5, .13], [.12, .42, .1], [.14, .56, .07], [-.1, .34, .07]]) inner.add(mesh(new THREE.BoxGeometry(s, s, .045), mat(0x15181e, { metalness: .5, roughness: .4 }), { pos: [x, y, 0], shadow: false }));
    inner.add(mesh(new THREE.CylinderGeometry(.07, .07, .05, 24), mat(0x15181e, { metalness: .6 }), { pos: [-.2, .62, 0], rot: [Math.PI / 2, 0, 0], shadow: false }));
    inner.add(mesh(new THREE.BoxGeometry(.2, .05, .05), mat(0xc9ced6, { metalness: 1, roughness: .3 }), { pos: [0, -.7, 0], shadow: false }));                    // the port, from inside
    const edgeL = new THREE.LineSegments(new THREE.EdgesGeometry(slab(Wd, Hd, D, .115), 30), new THREE.LineBasicMaterial({ color: 0xffffff, transparent: true, opacity: .55 })); group.add(edgeL);
  }
  group.add(mesh(new THREE.BoxGeometry(.2, .02, .04), mat(0x050506), { pos: [0, -Hd / 2 + .004, 0], shadow: false }));                                              // the port
  group.add(mesh(new THREE.BoxGeometry(.02, .2, .04), mat(0x3a3f4a, { metalness: .9, roughness: .3 }), { pos: [Wd / 2 + .004, .25, 0], shadow: false }));
  // water that got inside (x-ray only): it stays, and trembles
  const wet = xray ? drops(24, R, 0x38b6ff, { r: .06, opacity: .95 }) : null; if (wet) group.add(wet.mesh);
  return { group, body,
    setScreen(kind, offK = 0) { if (!screen) return; const k = kind === 'off' ? 'slider' : kind; if (screen.material.map !== screenTex(k)) { screen.material.map = screenTex(k); screen.material.needsUpdate = true; } screen.material.color.setScalar(lerp(1, .035, offK)); },
    setInner(t, glow) { wet.fly(t, (i, r, tt, o) => { o.pos.set((r[0] - .5) * .5, (r[1] - .55) * 1.15 + Math.sin(tt * 3 + i) * .012, (r[2] - .5) * .03); o.s = (.55 + r[3] * .8) * (1 + .22 * glow * Math.sin(tt * 7 + i * 2)); o.flat = .55; }); wet.mesh.material.emissiveIntensity = .25 + glow * .9; } };
}

// ---- drops, dust, bubbles: n small balls placed every frame by a function of time (no state)
export function drops(n, R, color, { r = .035, opacity = .88, geo = null, glow = .25, rough = .08 } = {}) {
  const m = new THREE.InstancedMesh(geo ?? new THREE.SphereGeometry(r, 14, 10), new THREE.MeshStandardMaterial({ color, roughness: rough, metalness: .15, transparent: opacity < 1, opacity, emissive: color, emissiveIntensity: glow }), n);
  m.castShadow = false; m.frustumCulled = false;
  const seeds = Array.from({ length: n }, () => [R(), R(), R(), R()]), o = { pos: new THREE.Vector3(), s: 1, flat: 1 }, M = new THREE.Matrix4(), q = new THREE.Quaternion(), sc = new THREE.Vector3();
  return { mesh: m, fly(tt, fn) { for (let i = 0; i < n; i++) { o.pos.set(0, 0, 0); o.s = 1; o.flat = 1; fn(i, seeds[i], tt, o); const s = Math.max(0, o.s); sc.set(s, s, s * o.flat); M.compose(o.pos, q, sc); m.setMatrixAt(i, M); } m.instanceMatrix.needsUpdate = true; } };
}

// ---- a ceramic bowl full of rice
export function makeBowl() {
  const pts = []; for (let i = 0; i <= 24; i++) { const a = i / 24 * Math.PI / 2; pts.push(new THREE.Vector2(.35 + Math.sin(a) * .95, .06 + (1 - Math.cos(a)) * .72)); }
  const inner = pts.slice().reverse().map(p => new THREE.Vector2(p.x - .05, p.y + .03));
  const prof = [new THREE.Vector2(0, 0), new THREE.Vector2(.36, 0), ...pts, new THREE.Vector2(1.29, .8), ...inner, new THREE.Vector2(0, .1)];
  const g = new THREE.Group(); g.add(mesh(new THREE.LatheGeometry(prof, 64), mat(0xf5f7fb, { roughness: .22, side: THREE.DoubleSide })));
  g.add(mesh(new THREE.TorusGeometry(1.27, .02, 8, 64), mat(0x2b7fff, { roughness: .3 }), { pos: [0, .72, 0], rot: [Math.PI / 2, 0, 0], shadow: false }));
  return g;
}
export function makeRice(R, n = 2600) {
  const g = new THREE.Group();
  const dome = []; for (let i = 0; i <= 16; i++) { const r = i / 16 * 1.22; dome.push(new THREE.Vector2(r, .62 + .2 * (1 - (r / 1.22) ** 2))); }
  g.add(mesh(new THREE.LatheGeometry(dome, 48), mat(0xebe4d3, { roughness: .9, side: THREE.DoubleSide }), { shadow: false }));
  const im = new THREE.InstancedMesh(new THREE.CapsuleGeometry(.017, .06, 3, 8), mat(0xf7f3e8, { roughness: .55 }), n); im.castShadow = true; im.receiveShadow = true;
  const M = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), p = new THREE.Vector3(), s = new THREE.Vector3(), col = new THREE.Color();
  for (let i = 0; i < n; i++) { const r = Math.sqrt(R()) * 1.2, a = R() * 6.283; p.set(Math.cos(a) * r, .64 + .2 * (1 - (r / 1.22) ** 2) + R() * .035, Math.sin(a) * r);
    e.set(R() * .5 - .25, R() * 6.283, Math.PI / 2 + R() * .5 - .25); q.setFromEuler(e); const k = .85 + R() * .4; s.set(k, k, k); M.compose(p, q, s); im.setMatrixAt(i, M); col.setHSL(.12, .3, .88 + R() * .08); im.setColorAt(i, col); }
  g.add(im); return g;
}

// ---- the red X and the green check, as crisp SVG
export const stampSVG = kind => kind === 'x'
  ? `<svg viewBox="0 0 300 300" width="300" height="300"><circle cx="150" cy="150" r="128" fill="#e5484d" stroke="#fff" stroke-width="16"/><path d="M98 98 202 202M202 98 98 202" stroke="#fff" stroke-width="34" stroke-linecap="round"/></svg>`
  : `<svg viewBox="0 0 300 300" width="300" height="300"><circle cx="150" cy="150" r="128" fill="#2fbf71" stroke="#fff" stroke-width="16"/><path d="M88 156 132 200 214 108" fill="none" stroke="#fff" stroke-width="34" stroke-linecap="round" stroke-linejoin="round"/></svg>`;

// ---- kitchen props (8002 and the other kitchen mistakes)
// a germ: a ball with bumps, one geometry for drops(..., { geo: germGeo() })
export function germGeo(r = .05) {
  const parts = [new THREE.IcosahedronGeometry(r, 2)], R = rand(7);
  for (let i = 0; i < 12; i++) { const g = new THREE.IcosahedronGeometry(r * .34, 1), a = R() * 6.283, b = Math.acos(2 * R() - 1); g.translate(Math.sin(b) * Math.cos(a) * r * .95, Math.cos(b) * r * .95, Math.sin(b) * Math.sin(a) * r * .95); parts.push(g); }
  return mergeGeometries(parts.map(g => g.toNonIndexed()));
}
// a whole chicken, raw (k = 0) to roasted golden (k = 1). About 1.5 long, breast up, legs toward +x.
export function makeChicken() {
  const group = new THREE.Group(), skin = mat(0xf4b9a3, { roughness: .42 }), raw = new THREE.Color(0xf4b9a3), done = new THREE.Color(0xc77a2e);
  const body = mesh(new THREE.SphereGeometry(.5, 40, 28), skin); body.scale.set(1.35, .82, 1); group.add(body);
  const breast = mesh(new THREE.SphereGeometry(.34, 32, 20), skin, { pos: [-.12, .2, 0] }); breast.scale.set(1.5, .7, 1.15); group.add(breast);
  for (const sz of [-1, 1]) {
    const thigh = mesh(new THREE.SphereGeometry(.24, 24, 16), skin, { pos: [.42, .08, sz * .36] }); thigh.scale.set(1.25, .95, .9); group.add(thigh);
    group.add(mesh(new THREE.CapsuleGeometry(.1, .34, 8, 16), skin, { pos: [.74, .2, sz * .4], rot: [0, 0, -1.0] }));
    group.add(mesh(new THREE.SphereGeometry(.075, 16, 12), mat(0xf7efe2, { roughness: .5 }), { pos: [.93, .32, sz * .4] }));
    const wing = mesh(new THREE.CapsuleGeometry(.09, .3, 8, 16), skin, { pos: [-.3, .1, sz * .52], rot: [0, sz * .5, 1.25] }); group.add(wing);
  }
  return { group, cook(k) { skin.color.copy(raw).lerp(done, k); skin.roughness = lerp(.45, .32, k); } };
}
export function makeSponge() {
  const g = new THREE.Group(); g.add(mesh(slab(.9, .55, .22, .08, .03), mat(0xffd23f, { roughness: 1 }), { rot: [-Math.PI / 2, 0, 0], pos: [0, .11, 0] }), mesh(slab(.9, .55, .09, .08, .02), mat(0x3fa34d, { roughness: 1 }), { rot: [-Math.PI / 2, 0, 0], pos: [0, .27, 0] })); return g;
}
export function makeSalad(R) {
  const g = new THREE.Group(), bowl = makeBowl(); bowl.scale.setScalar(.62); bowl.children[0].material = mat(0x2b7fff, { roughness: .25, side: THREE.DoubleSide }); bowl.children[1].visible = false; g.add(bowl);
  for (let i = 0; i < 34; i++) { const a = R() * 6.283, r = Math.sqrt(R()) * .62, leaf = mesh(new THREE.IcosahedronGeometry(.16 + R() * .08, 1), mat([0x6cc24a, 0x8fd65c, 0x4aa63a][i % 3], { roughness: .8, flatShading: true }), { pos: [Math.cos(a) * r, .42 + R() * .12 - r * .12, Math.sin(a) * r], rot: [R() * 3, R() * 3, R() * 3] }); leaf.scale.set(1.3, .45, 1); g.add(leaf); }
  for (let i = 0; i < 6; i++) { const a = i * 1.1 + .3, r = .22 + (i % 3) * .14; g.add(mesh(new THREE.SphereGeometry(.105, 20, 14), mat(0xe5362d, { roughness: .25 }), { pos: [Math.cos(a) * r, .56, Math.sin(a) * r] })); }
  for (let i = 0; i < 5; i++) { const a = i * 1.3 + 1, r = .3 + (i % 2) * .16; g.add(mesh(new THREE.CylinderGeometry(.1, .1, .03, 20), mat(0xcfe8a6, { roughness: .5 }), { pos: [Math.cos(a) * r, .58, Math.sin(a) * r], rot: [.5, a, .4] })); }
  return g;
}
export function makePan() {
  const g = new THREE.Group(), iron = mat(0x23262e, { roughness: .5, metalness: .7 });
  const pts = [[0, 0], [.95, 0], [1.08, .22], [1.12, .22], [.98, -.04], [0, -.04]].map(p => new THREE.Vector2(...p));
  g.add(mesh(new THREE.LatheGeometry(pts, 48), iron), mesh(new THREE.CapsuleGeometry(.07, 1.1, 8, 16), mat(0x15171c, { roughness: .6 }), { pos: [1.75, .2, 0], rot: [0, 0, Math.PI / 2 - .12] })); return g;
}
