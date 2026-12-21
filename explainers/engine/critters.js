// Story characters for the fable videos: soft, rounded, big eyes. Our own designs.
import { THREE, mat, mesh, lerp, clamp } from './stage.js';

function eye(r = .12, iris = 0x2b1b12) {
  const g = new THREE.Group();
  g.add(mesh(new THREE.SphereGeometry(r, 24, 18), mat(0xffffff, { roughness: .15 }), { shadow: false }));
  const pupil = mesh(new THREE.SphereGeometry(r * .62, 20, 14), mat(iris, { roughness: .2 }), { pos: [0, 0, r * .5], shadow: false }); g.add(pupil);
  g.add(mesh(new THREE.SphereGeometry(r * .2, 10, 8), new THREE.MeshBasicMaterial({ color: 0xffffff }), { pos: [r * .22, r * .28, r * 1.02], shadow: false }));
  const lid = mesh(new THREE.SphereGeometry(r * 1.06, 24, 12, 0, Math.PI * 2, 0, Math.PI / 2), mat(0xffffff), { shadow: false }); lid.visible = false; g.add(lid);
  return { g, pupil, lid };
}

// ---- a rabbit, about 1.9 tall with the ears. Faces +z. look(x, y) turns the pupils, blink(k), sad(k), ears(k).
export function makeRabbit({ fur = 0xf2e6d8, inner = 0xf7a8b8, scarf = 0xe5484d } = {}) {
  const group = new THREE.Group(), F = mat(fur, { roughness: .75 }), P = mat(inner, { roughness: .6 }), W = mat(0xffffff, { roughness: .8 });
  const body = mesh(new THREE.SphereGeometry(.42, 36, 28), F, { pos: [0, .5, 0] }); body.scale.set(1, 1.15, .95); group.add(body);
  group.add(mesh(new THREE.SphereGeometry(.27, 28, 20), W, { pos: [0, .44, .2] }));                                   // the belly
  const head = new THREE.Group(); head.position.set(0, 1.12, .04); group.add(head);
  head.add(mesh(new THREE.SphereGeometry(.4, 40, 30), F));
  const cheeks = [-1, 1].map(s => { const c = mesh(new THREE.SphereGeometry(.105, 24, 18), mat(0xffffff, { roughness: .8 }), { pos: [s * .075, -.13, .32] }); head.add(c); return c; });
  head.add(mesh(new THREE.SphereGeometry(.05, 16, 12), P, { pos: [0, -.06, .44], shadow: false }));                      // the nose
  for (const s of [-1, 1]) head.add(mesh(new THREE.SphereGeometry(.07, 16, 12), mat(0xf9b9c4, { roughness: .9, transparent: true, opacity: .75 }), { pos: [s * .29, -.1, .25], shadow: false }));
  const mouth = mesh(new THREE.TorusGeometry(.05, .012, 8, 16, Math.PI), mat(0x5a3a2e), { pos: [0, -.2, .4], rot: [0, 0, Math.PI], shadow: false }); head.add(mouth);
  const eyes = [-1, 1].map(s => { const e = eye(.1); e.g.position.set(s * .16, .08, .31); e.lid.material = F; head.add(e.g); return e; });
  const brows = [-1, 1].map(s => { const b = mesh(new THREE.CapsuleGeometry(.014, .1, 4, 8), mat(0x8a6f5c), { pos: [s * .17, .27, .33], rot: [0, 0, Math.PI / 2], shadow: false }); head.add(b); return b; });
  const ears = [-1, 1].map(s => { const e = new THREE.Group(); e.position.set(s * .16, .33, -.02); head.add(e);
    const o = mesh(new THREE.CapsuleGeometry(.085, .5, 10, 20), F, { pos: [0, .32, 0] }); o.scale.z = .6; e.add(o);
    const i = mesh(new THREE.CapsuleGeometry(.05, .42, 8, 16), P, { pos: [0, .32, .035], shadow: false }); i.scale.z = .5; e.add(i); e.rotation.z = -s * .12; return e; });
  const arms = [-1, 1].map(s => { const a = new THREE.Group(); a.position.set(s * .36, .72, .06); group.add(a); a.add(mesh(new THREE.CapsuleGeometry(.075, .24, 8, 16), F, { pos: [0, -.16, 0] })); a.rotation.z = s * .25; return a; });
  for (const s of [-1, 1]) { const f = mesh(new THREE.SphereGeometry(.14, 20, 14), F, { pos: [s * .2, .09, .16] }); f.scale.set(1, .6, 1.5); group.add(f); }
  group.add(mesh(new THREE.SphereGeometry(.12, 16, 12), W, { pos: [0, .34, -.4] }));                                     // the tail
  const sc = mesh(new THREE.TorusGeometry(.26, .07, 12, 32), mat(scarf, { roughness: .9 }), { pos: [0, .86, .03], rot: [Math.PI / 2, 0, 0] }); group.add(sc);
  group.add(mesh(new THREE.CapsuleGeometry(.06, .22, 6, 12), mat(scarf, { roughness: .9 }), { pos: [.14, .7, .3], rot: [.2, 0, -.2] }));
  const tear = mesh(new THREE.SphereGeometry(.035, 12, 10), new THREE.MeshStandardMaterial({ color: 0x8fd4ff, roughness: .05, transparent: true, opacity: .9 }), { shadow: false }); tear.visible = false; head.add(tear);
  return { group, head, arms, ears,
    look(x = 0, y = 0) { eyes.forEach(e => e.pupil.position.set(x * .035, y * .035, .1 * .5)); },
    blink(k) { eyes.forEach(e => { e.g.scale.y = lerp(1, .12, clamp(k)); }); },
    sad(k) { brows.forEach((b, i) => { b.rotation.z = Math.PI / 2 + (i ? 1 : -1) * .45 * k; b.position.y = .27 + .02 * k; }); mouth.rotation.z = lerp(Math.PI, 0, clamp(k)); mouth.position.y = lerp(-.2, -.25, clamp(k)); ears.forEach((e, i) => e.rotation.z = (i ? -1 : 1) * lerp(.12, 1.25, clamp(k))); },
    cry(t, on) { tear.visible = on; if (on) { const u = (t * .9) % 1; tear.position.set(-.19, -.04 - u * .3, .4); tear.scale.setScalar(1 - u * .4); } } };
}

// ---- a snake: a tube along a path that the scene gives every frame. path(u) -> Vector3, u from the tail 0 to the head 1.
export function makeSnake({ skin = 0x3aa655, belly = 0xf2c14e, len = 48 } = {}) {
  const group = new THREE.Group(), S = mat(skin, { roughness: .4 }), radial = 12;
  const geo = new THREE.BufferGeometry(), n = (len + 1) * (radial + 1), pos = new Float32Array(n * 3), col = new Float32Array(n * 3), idx = [];
  for (let i = 0; i < len; i++) for (let j = 0; j < radial; j++) { const a = i * (radial + 1) + j, b = a + radial + 1; idx.push(a, b, a + 1, b, b + 1, a + 1); }
  geo.setAttribute('position', new THREE.BufferAttribute(pos, 3)); geo.setAttribute('color', new THREE.BufferAttribute(col, 3)); geo.setIndex(idx);
  const body = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .4 })); body.castShadow = true; body.receiveShadow = true; body.frustumCulled = false; group.add(body);
  const head = new THREE.Group(); group.add(head);
  const skull = mesh(new THREE.SphereGeometry(.17, 32, 22), S); skull.scale.set(1, .72, 1.35); head.add(skull);
  head.add(mesh(new THREE.SphereGeometry(.12, 24, 16), mat(belly, { roughness: .5 }), { pos: [0, -.05, .06] }));
  const eyes = [-1, 1].map(s => { const e = eye(.062, 0x1a1a1a); e.g.children[0].material = mat(0xffe066, { roughness: .2 }); e.pupil.scale.set(.35, 1, 1); e.g.position.set(s * .1, .06, .1); e.g.rotation.y = s * .5; e.lid.material = S; head.add(e.g); return e; });
  const tongue = mesh(new THREE.CapsuleGeometry(.012, .16, 4, 8), mat(0xe5484d), { pos: [0, -.04, .3], rot: [Math.PI / 2, 0, 0], shadow: false }); head.add(tongue);
  const fangs = [-1, 1].map(s => { const f = mesh(new THREE.ConeGeometry(.018, .09, 8), mat(0xffffff), { pos: [s * .05, -.1, .17], rot: [Math.PI, 0, 0], shadow: false }); f.visible = false; head.add(f); return f; });
  const cs = new THREE.Color(skin), cb = new THREE.Color(belly), cd = new THREE.Color(skin).multiplyScalar(.62), tmp = new THREE.Color();
  const T = new THREE.Vector3(), N = new THREE.Vector3(), B = new THREE.Vector3(), up = new THREE.Vector3(0, 1, 0), p0 = new THREE.Vector3(), p1 = new THREE.Vector3();
  return { group, head,
    pose(path, { r = .11, tongueOut = 0, fang = false, lidK = 0, pale = 0 } = {}) {
      for (let i = 0; i <= len; i++) { const u = i / len; p0.copy(path(u)); p1.copy(path(Math.min(1, u + .01))); T.copy(p1).sub(path(Math.max(0, u - .01))).normalize();
        N.copy(up).cross(T); if (N.lengthSq() < 1e-4) N.set(1, 0, 0); N.normalize(); B.copy(T).cross(N).normalize();
        const rr = r * (u < .12 ? .25 + u / .12 * .75 : u > .94 ? 1.05 : 1);
        for (let j = 0; j <= radial; j++) { const a = j / radial * Math.PI * 2, k = (i * (radial + 1) + j) * 3, cx = Math.cos(a), sy = Math.sin(a);
          pos[k] = p0.x + (N.x * cx + B.x * sy) * rr; pos[k + 1] = p0.y + (N.y * cx + B.y * sy) * rr; pos[k + 2] = p0.z + (N.z * cx + B.z * sy) * rr;
          const under = sy < -.35, band = Math.floor(u * 22) % 3 === 0; tmp.copy(under ? cb : band ? cd : cs); if (pale) tmp.lerp(new THREE.Color(0x9fc0d8), pale);
          col[k] = tmp.r; col[k + 1] = tmp.g; col[k + 2] = tmp.b; } }
      geo.attributes.position.needsUpdate = true; geo.attributes.color.needsUpdate = true; geo.computeVertexNormals();
      const h = path(1), d = h.clone().sub(path(.97)).normalize(); head.position.copy(h).addScaledVector(d, .08); head.lookAt(head.position.clone().add(d));
      S.color.copy(cs); if (pale) S.color.lerp(new THREE.Color(0x9fc0d8), pale);
      tongue.visible = tongueOut > 0; tongue.position.z = .2 + tongueOut * .12; fangs.forEach(f => f.visible = fang); eyes.forEach(e => e.g.scale.y = lerp(1, .15, clamp(lidK))); } };
}

// ---- a hen, about 1.55 tall. Faces +z. Same handles as the rabbit: look, blink, sad, cry; wings instead of arms.
export function makeHen({ feather = 0xd9894a, light = 0xf6e3c5, scarf = 0x2f7fd6 } = {}) {
  const group = new THREE.Group(), F = mat(feather, { roughness: .8 }), Lm = mat(light, { roughness: .85 }), red = mat(0xe23b3b, { roughness: .55 }), yel = mat(0xf5a623, { roughness: .5 });
  const body = mesh(new THREE.SphereGeometry(.48, 40, 30), F, { pos: [0, .62, -.04] }); body.scale.set(1, .95, 1.15); group.add(body);
  const chest = mesh(new THREE.SphereGeometry(.34, 32, 22), Lm, { pos: [0, .56, .22] }); chest.scale.set(1, 1, .8); group.add(chest);
  for (let i = -1; i <= 1; i++) { const tf = mesh(new THREE.SphereGeometry(.2, 20, 14), mat(feather, { roughness: .8 }), { pos: [i * .13, .86 + (i ? 0 : .08), -.52], rot: [-.7, 0, i * .35] }); tf.scale.set(.5, 1.5, .35); group.add(tf); }   // the tail
  const head = new THREE.Group(); head.position.set(0, 1.18, .12); group.add(head);
  head.add(mesh(new THREE.SphereGeometry(.31, 36, 28), F));
  [[0, .33, .08, .1], [0, .36, -.02, .115], [0, .31, -.12, .09]].forEach(([x, y, z, r]) => head.add(mesh(new THREE.SphereGeometry(r, 18, 14), red, { pos: [x, y, z] })));                    // the comb
  const beak = mesh(new THREE.ConeGeometry(.09, .2, 16), yel, { pos: [0, -.04, .36], rot: [Math.PI / 2, 0, 0] }); beak.scale.set(1.15, 1, .8); head.add(beak);
  const wattle = mesh(new THREE.SphereGeometry(.07, 16, 12), red, { pos: [0, -.19, .27] }); wattle.scale.set(.9, 1.4, .8); head.add(wattle);
  for (const s of [-1, 1]) head.add(mesh(new THREE.SphereGeometry(.06, 16, 12), mat(0xf7a59a, { roughness: .9, transparent: true, opacity: .8 }), { pos: [s * .22, -.07, .2], shadow: false }));
  const eyes = [-1, 1].map(s => { const e = eye(.085); e.g.position.set(s * .135, .07, .25); e.lid.material = F; head.add(e.g); return e; });
  const brows = [-1, 1].map(s => { const b = mesh(new THREE.CapsuleGeometry(.013, .09, 4, 8), mat(0x6b3f1f), { pos: [s * .135, .2, .27], rot: [0, 0, Math.PI / 2], shadow: false }); head.add(b); return b; });
  const arms = [-1, 1].map(s => { const w = new THREE.Group(); w.position.set(s * .44, .78, 0); group.add(w); const m = mesh(new THREE.SphereGeometry(.26, 24, 18), mat(feather, { roughness: .8 }), { pos: [0, -.2, 0] }); m.scale.set(.32, 1, .85); w.add(m);
    for (let i = 0; i < 3; i++) { const t = mesh(new THREE.SphereGeometry(.09, 12, 10), mat(0xb86c33, { roughness: .8 }), { pos: [0, -.42, -.12 + i * .12] }); t.scale.set(.3, 1, .8); w.add(t); } w.rotation.z = s * .12; return w; });
  for (const s of [-1, 1]) { group.add(mesh(new THREE.CylinderGeometry(.03, .03, .28, 10), yel, { pos: [s * .16, .14, .02] }));
    for (let i = -1; i <= 1; i++) group.add(mesh(new THREE.CapsuleGeometry(.024, .14, 4, 8), yel, { pos: [s * .16 + i * .06, .025, .1], rot: [Math.PI / 2, 0, -i * .45] })); }
  group.add(mesh(new THREE.TorusGeometry(.25, .06, 12, 32), mat(scarf, { roughness: .9 }), { pos: [0, .98, .06], rot: [Math.PI / 2 - .15, 0, 0] }));
  group.add(mesh(new THREE.CapsuleGeometry(.055, .2, 6, 12), mat(scarf, { roughness: .9 }), { pos: [.15, .84, .3], rot: [.25, 0, -.2] }));
  const tear = mesh(new THREE.SphereGeometry(.03, 12, 10), new THREE.MeshStandardMaterial({ color: 0x8fd4ff, roughness: .05, transparent: true, opacity: .9 }), { shadow: false }); tear.visible = false; head.add(tear);
  return { group, head, arms, beak,
    look(x = 0, y = 0) { eyes.forEach(e => e.pupil.position.set(x * .03, y * .03, .085 * .5)); },
    blink(k) { eyes.forEach(e => { e.g.scale.y = lerp(1, .12, clamp(k)); }); },
    sad(k) { brows.forEach((b, i) => { b.rotation.z = Math.PI / 2 + (i ? 1 : -1) * .5 * k; b.position.y = .2 + .02 * k; }); head.rotation.x = .12 * k; },
    talk(t, on) { beak.rotation.x = Math.PI / 2 + (on ? Math.abs(Math.sin(t * 14)) * .22 : 0); },
    cry(t, on) { tear.visible = on; if (on) { const u = (t * .9) % 1; tear.position.set(-.15, -.02 - u * .28, .3); tear.scale.setScalar(1 - u * .4); } } };
}
