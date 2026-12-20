// 8002, טעויות שכולם עושים: washing raw chicken sprays the germs around the kitchen.
// Zones: the kitchen counter with the sink (x 0), the chicken's skin in macro (x 40), the stove (x 80).
import { THREE, mat, mesh, canvasTex, seg, ease, easeOut, easeIn, bounce, pulse, lerp, clamp, rand } from '../engine/stage.js';
import { makeChicken, makeSponge, makeSalad, makePan, drops, germGeo, stampSVG, slab } from '../engine/kit.js';

const ZK = 0, ZM = 40, ZS = 80, TOP = 1;      // the counter top is at y = 1
const WATER = 0x4db8ff, GERM = 0x7ed321;
const SPONGE = [-1.55, TOP, .95], SALAD = [2.9, TOP, .1], SPOT = [1.5, TOP, .75];

function kitchen(x, withSink) {                // a counter in front of a tiled wall
  const g = new THREE.Group(); g.position.x = x;
  const stone = mat(0xc98f55, { roughness: .55 }), white = mat(0xfafafa, { roughness: .5 });
  const tiles = canvasTex(512, 512, (c, w) => { c.fillStyle = '#7fc4e8'; c.fillRect(0, 0, w, w); c.strokeStyle = '#eaf7ff'; c.lineWidth = 10; for (let i = 0; i <= 4; i++) { c.beginPath(); c.moveTo(i * 128, 0); c.lineTo(i * 128, w); c.moveTo(0, i * 128); c.lineTo(w, i * 128); c.stroke(); } });
  tiles.wrapS = tiles.wrapT = THREE.RepeatWrapping; tiles.repeat.set(7, 3);
  g.add(mesh(new THREE.PlaneGeometry(22, 9), new THREE.MeshStandardMaterial({ map: tiles, roughness: .3 }), { pos: [0, 4.5, -1.5], shadow: false }));
  const top = (w, d, px, pz) => g.add(mesh(new THREE.BoxGeometry(w, .12, d), stone, { pos: [px, TOP - .06, pz] }));
  if (withSink) { top(10, 3, -6, 0); top(10, 3, 6, 0); top(2, .75, 0, 1.125); top(2, .75, 0, -1.125);
    const steel = mat(0xc9d0d8, { metalness: .85, roughness: .3, side: THREE.DoubleSide });
    g.add(mesh(new THREE.BoxGeometry(2, .04, 1.5), steel, { pos: [0, TOP - .62, 0] }));
    for (const [w, d, px, pz] of [[2, .04, 0, .75], [2, .04, 0, -.75], [.04, 1.5, 1, 0], [.04, 1.5, -1, 0]]) g.add(mesh(new THREE.BoxGeometry(w, .6, d), steel, { pos: [px, TOP - .32, pz] }));
    g.add(mesh(new THREE.CylinderGeometry(.12, .12, .02, 24), mat(0x6b7280, { metalness: .8 }), { pos: [0, TOP - .59, 0], shadow: false }));
    const chrome = mat(0xdfe5ec, { metalness: 1, roughness: .15 });
    g.add(mesh(new THREE.CylinderGeometry(.13, .15, .16, 24), chrome, { pos: [0, TOP + .08, -1.05] }));
    g.add(mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([[0, TOP, -1.05], [0, TOP + 1.2, -1.05], [0, TOP + 1.55, -.8], [0, TOP + 1.45, -.4], [0, TOP + 1.2, -.3]].map(p => new THREE.Vector3(...p))), 40, .07, 12), chrome));
    g.add(mesh(new THREE.CapsuleGeometry(.04, .3, 6, 12), chrome, { pos: [.3, TOP + .22, -1.05], rot: [0, 0, -.9] })); }
  else top(22, 3, 0, 0);
  g.add(mesh(new THREE.BoxGeometry(22, TOP - .12, .1), white, { pos: [0, (TOP - .12) / 2, 1.42] }));
  return g;
}

export default {
  palette: { top: '#7fb6e6', bottom: '#3b76b8', floor: 0x3f7dc0 },
  build(S) {
    const { scene, L, Wd } = S, R = rand(8002), g = this.g = {}, V = (a) => new THREE.Vector3(...a);
    scene.add(S.key.target);

    // ---- K: the counter, the sink, the chicken under the tap
    const K = g.K = kitchen(ZK, true); scene.add(K);
    g.chick = makeChicken(); g.chick.group.scale.setScalar(.74); K.add(g.chick.group);
    g.stream = mesh(new THREE.CylinderGeometry(.045, .06, 1, 12, 1, true), new THREE.MeshStandardMaterial({ color: 0x9fdcff, transparent: true, opacity: .75, roughness: .05, emissive: 0x2f9bff, emissiveIntensity: .25 }), { shadow: false }); K.add(g.stream);
    g.spray = drops(90, R, 0xbfe6ff, { r: .028 }); K.add(g.spray.mesh);                 // the splash, right at the chicken
    g.fly = drops(26, R, WATER, { r: .05, opacity: .9 }); K.add(g.fly.mesh);              // the drops that leave the sink...
    g.flyG = drops(26, R, GERM, { geo: germGeo(.034), opacity: 1, glow: .7, rough: .5 }); K.add(g.flyG.mesh);   // ...each with a germ in it
    g.sponge = makeSponge(); g.sponge.position.set(...SPONGE); g.sponge.rotation.y = .3; K.add(g.sponge);
    g.salad = makeSalad(R); g.salad.position.set(...SALAD); K.add(g.salad);
    g.landed = drops(36, R, GERM, { geo: germGeo(.05), opacity: 1, glow: .8, rough: .5 }); K.add(g.landed.mesh);
    g.puddle = drops(36, R, WATER, { r: .09, opacity: .55 }); K.add(g.puddle.mesh);
    // a tape measure along the counter, from the sink to the salad
    g.tape = mesh(new THREE.BoxGeometry(1, .02, .09), mat(0xffd23f, { roughness: .5, emissive: 0x7a5c00, emissiveIntensity: .5 }), { shadow: false }); K.add(g.tape);
    g.ticks = Array.from({ length: 10 }, () => { const m = mesh(new THREE.BoxGeometry(.02, .025, .09), mat(0x0b1220), { shadow: false }); K.add(m); return m; });
    // soap, for the end
    const soap = g.soap = new THREE.Group(); soap.position.set(-1.45, TOP, -.75); K.add(soap);
    soap.add(mesh(new THREE.CylinderGeometry(.2, .22, .6, 28), new THREE.MeshStandardMaterial({ color: 0x8be0c1, transparent: true, opacity: .85, roughness: .1 }), { pos: [0, .3, 0] }), mesh(new THREE.CylinderGeometry(.07, .07, .22, 16), mat(0xf4f5f7), { pos: [0, .7, 0] }), mesh(new THREE.BoxGeometry(.34, .06, .1), mat(0xf4f5f7), { pos: [.1, .82, 0] }));
    g.bubbles = drops(40, R, 0xffffff, { r: .07, opacity: .7, glow: .15 }); K.add(g.bubbles.mesh);

    // ---- M: the skin of the chicken, very close: germs sit on it, the water throws them off
    const M = g.M = new THREE.Group(); M.position.x = ZM; scene.add(M);
    M.add(mesh(new THREE.SphereGeometry(6, 64, 48), mat(0xf3cdb6, { roughness: .5 }), { pos: [0, -4.6, 0] }));
    for (let i = 0; i < 60; i++) { const a = R() * 6.283, r = R() * 2.4; M.add(mesh(new THREE.SphereGeometry(.035, 8, 6), mat(0xe2b49b, { roughness: .7 }), { pos: [Math.cos(a) * r, 1.4 - r * r / 12 + .0, Math.sin(a) * r], shadow: false })); }   // pores
    g.germs = drops(34, R, GERM, { geo: germGeo(.13), opacity: 1, glow: .55, rough: .5 }); M.add(g.germs.mesh);
    g.mstream = mesh(new THREE.CylinderGeometry(.16, .2, 6, 16, 1, true), new THREE.MeshStandardMaterial({ color: 0x9fdcff, transparent: true, opacity: .55, roughness: .05, emissive: 0x2f9bff, emissiveIntensity: .25 }), { pos: [0, 4.4, 0], shadow: false }); M.add(g.mstream);
    g.mdrops = drops(34, R, WATER, { r: .2, opacity: .5 }); M.add(g.mdrops.mesh);
    g.mspray = drops(70, R, 0xbfe6ff, { r: .05 }); M.add(g.mspray.mesh);
    g.lblGerm = S.label('חיידקים', { dx: -170, dy: -250 });

    // ---- S: the stove
    const St = g.S = kitchen(ZS, false); scene.add(St);
    St.add(mesh(slab(3.2, 2.4, .08, .12, .02), mat(0x15171c, { roughness: .25, metalness: .3 }), { pos: [0, TOP + .04, 0], rot: [-Math.PI / 2, 0, 0] }));
    St.add(mesh(new THREE.TorusGeometry(.75, .05, 10, 48), mat(0x3a3f4a, { metalness: .7, roughness: .4 }), { pos: [0, TOP + .1, 0], rot: [Math.PI / 2, 0, 0] }));
    g.flames = Array.from({ length: 22 }, (_, i) => { const m = mesh(new THREE.ConeGeometry(.07, .26, 10), new THREE.MeshBasicMaterial({ color: i % 2 ? 0x4aa8ff : 0xffa64d, transparent: true, opacity: .9 }), { shadow: false, receive: false }); St.add(m); return m; });
    g.pan = makePan(); g.pan.position.set(0, TOP + .32, 0); g.pan.rotation.y = -.5; St.add(g.pan);
    g.cook = makeChicken(); g.cook.group.scale.setScalar(.72); St.add(g.cook.group);
    g.cgerms = drops(22, R, GERM, { geo: germGeo(.055), opacity: 1, glow: .8, rough: .5 }); St.add(g.cgerms.mesh);
    g.steam = drops(16, R, 0xffffff, { r: .12, opacity: .28, glow: .1 }); St.add(g.steam.mesh);
    const tray = g.tray = new THREE.Group(); St.add(tray);
    tray.add(mesh(slab(1.5, 1.1, .16, .12, .03), mat(0xf7f3ea, { roughness: .9 }), { rot: [-Math.PI / 2, 0, 0], pos: [0, .08, 0] }), mesh(slab(1.38, .98, .3, .12, .04), new THREE.MeshStandardMaterial({ color: 0xffffff, transparent: true, opacity: .22, roughness: .05, depthWrite: false }), { rot: [-Math.PI / 2, 0, 0], pos: [0, .28, 0], shadow: false }),
      mesh(slab(.5, .3, .02, .04, .005), mat(0xe5484d, { roughness: .6 }), { rot: [-Math.PI / 2, 0, 0], pos: [.35, .44, .3], shadow: false }));

    // ---- overlays
    g.X = S.el('stamp', stampSVG('x')); g.V = S.el('stamp', stampSVG('v'));
    const chip = (html, css) => { const d = S.el('chip', html, `left:50%;${css}`); d.dataset.base = 'translateX(-50%)'; return d; };
    g.c1 = chip('השטיפה מתיזה אותם', `background:${S.P.bad};top:320px`);
    g.lblM = S.label('כמעט מטר', { dx: 0, dy: -210 });
    g.where = ['על השיש', 'על הספוג', 'על הסלט'].map(t => chip(t, `background:${S.P.bad};top:320px`));
    g.c4 = chip('הבישול הורג אותם 🔥', `background:#0b1220;top:320px;border:5px solid ${S.P.accent}`);
    g.c5 = chip('מבושל עד הסוף = בטוח', `background:${S.P.good};top:320px;font-size:48px`);
    g.c6 = chip('מהאריזה ישר למחבת', `background:${S.P.good};top:320px`);
    g.c7 = chip('שוטפים ידיים עם סבון', `background:${S.P.good};top:320px;font-size:48px`);
    g.share = S.el('card', `<div style="display:flex;align-items:center;gap:30px"><svg width="120" height="120" viewBox="0 0 24 24" style="flex:none"><path d="M22 2 11 13M22 2l-7 20-4-9-9-4 20-7z" fill="none" stroke="#2b7fff" stroke-width="2.2" stroke-linejoin="round" stroke-linecap="round"/></svg><div style="font-weight:800;font-size:60px;line-height:1.12">שלחו למי ששוטף<br>עוף בכיור</div></div>`, 'top:290px');
    g.follow = S.el('card', `<div style="text-align:center"><div style="font-weight:800;font-size:60px;line-height:1.1">עוד טעויות שכולם עושים במטבח</div><div style="margin:26px auto 0;display:inline-block;background:#2b7fff;color:#fff;font-weight:800;font-size:54px;padding:14px 60px 18px;border-radius:26px">לעקוב +</div><div style="direction:ltr;font-weight:700;font-size:40px;color:#5b6577;margin-top:18px">@sapirkingdom</div></div>`, 'top:280px');

    const T = g.T = { stop: Wd(0, 'תפסיקו'), l1: L(1), spray: Wd(1, 'מתיזה'), l2: L(2), meter: Wd(2, 'כמעט'), l3: L(3), w1: Wd(3, 'השיש'), w2: Wd(3, 'הספוג'), w3: Wd(3, 'הירקות'), l4: L(4), kill: Wd(4, 'הבישול'),
      l5: L(5), safe: Wd(5, 'בטוח'), l6: L(6), toPan: Wd(6, 'ישר'), l7: L(7), l8: L(8), l9: L(9), end: S.duration + .6 };
    S.setShots([
      { t: 0, pos: [1.4, 5.4, 6.6], look: [0, 1.25, -.1], cut: true, push: .12, up: 80 },
      { t: T.stop, pos: [.9, 4.8, 5.0], look: [0, 1.15, 0], ease: .35, up: 80 },
      { t: T.l1, pos: [ZM + 1.2, 3.4, 6.4], look: [ZM, 1.6, 0], cut: true, push: .1, orbit: 2, up: 80 },
      { t: T.l2, pos: [-4.6, 4.3, 5.4], look: [1.0, .9, .1], cut: true, push: .06, up: 100 },
      { t: T.w1 - .12, pos: [SPOT[0] + .6, 3.0, 3.4], look: [SPOT[0], TOP, SPOT[2] - .1], cut: true, up: 120, push: .12 },
      { t: T.w2 - .12, pos: [SPONGE[0] - .8, 2.9, 3.3], look: [SPONGE[0], TOP + .15, SPONGE[2]], cut: true, up: 120, push: .12 },
      { t: T.w3 - .12, pos: [SALAD[0] + 1.4, 4.6, 5.4], look: [SALAD[0], TOP + .3, SALAD[2]], cut: true, up: 120, push: .12 },
      { t: T.l4, pos: [ZS + 1.4, 4.2, 6.4], look: [ZS, 1.7, 0], cut: true, orbit: 3, up: 110 },
      { t: T.l5, pos: [ZS - 1.2, 3.6, 5.6], look: [ZS, 1.75, 0], ease: .8, orbit: -3, up: 110 },
      { t: T.l6, pos: [ZS - .2, 6.4, 9.6], look: [ZS - .2, 1.2, .1], cut: true, up: 90 },
      { t: T.l7, pos: [-1.4, 3.6, 6.2], look: [-.6, 1.5, -.3], cut: true, push: .08, up: 100 },
      { t: T.l8, pos: [1.6, 4.9, 8.2], look: [0, 1.1, -.2], cut: true, orbit: 2, up: -120 },
      { t: T.l9, pos: [ZS + 1.3, 4.4, 7.6], look: [ZS, 1.5, 0], cut: true, orbit: -3, up: -170 },
    ]);
  },

  update(S, t) {
    const g = this.g, T = g.T, { show } = S, V3 = (x, y, z) => new THREE.Vector3(x, y, z);
    const zone = t < T.l1 ? ZK : t < T.l2 ? ZM : t < T.l4 ? ZK : t < T.l7 ? ZS : t < T.l9 ? ZK : ZS;
    S.key.position.set(zone + 3.2, 7, 4.6); S.key.target.position.set(zone, 1, 0);
    g.K.visible = zone === ZK; g.M.visible = zone === ZM; g.S.visible = zone === ZS;
    let xk = 0, xp = [540, 960];

    // ---- K
    const washing = t < T.l1 || (t >= T.l2 && t < T.l3) || (t >= T.l8 && t < T.l9), hands = t >= T.l7 && t < T.l8;
    g.chick.group.visible = !hands; g.chick.group.position.set(0, TOP - .2, .08); g.chick.group.rotation.set(0, .5 + Math.sin(t * 1.3) * .04, 0);
    const on = washing || hands; g.stream.visible = on; const top = TOP + 1.2, bot = hands ? TOP - .58 : TOP + .12;
    g.stream.position.set(0, (top + bot) / 2, -.3); g.stream.scale.set(1 + Math.sin(t * 31) * .08, top - bot, 1 + Math.cos(t * 27) * .08);
    g.spray.fly(t, (i, r, tt, o) => { const u = (tt * (1.3 + r[3]) + r[0]) % 1, a = r[1] * 6.283, sp = .35 + r[2] * .55; o.pos.set(Math.cos(a) * sp * u, bot + .02 + (1.1 + r[3]) * u - 2.6 * u * u, -.3 + Math.sin(a) * sp * u); o.s = on && !hands ? (.5 + r[2]) * (1 - u) : hands ? (.3 + r[2] * .4) * (1 - u) : 0; });
    // the drops that fly out of the sink, each carrying a germ, and where they land
    const targets = (i) => i % 3 === 0 ? SPOT : i % 3 === 1 ? SPONGE : SALAD, flyOn = (t >= T.l2 - .1 && t < T.l3) || (t >= T.l8 && t < T.l9), t0 = t >= T.l8 ? T.l8 : T.l2 - .1;
    const arc = (i, r, tt, o, germ) => { const dur = .8 + r[0] * .3, u = ((tt - t0) / dur + r[1]) % 1, tg = targets(i), jx = (r[2] - .5) * .5, jz = (r[3] - .5) * .4, h = 1.0 + r[0] * .8;
      o.pos.set(lerp(0, tg[0] + jx, u), TOP - .1 + lerp(0, tg[1] - TOP + .15, u) + h * 4 * u * (1 - u), lerp(-.2, tg[2] + jz, u)); o.s = flyOn ? (germ ? .9 : 1) * Math.min(1, u * 8) * Math.min(1, (1 - u) * 10) : 0; };
    g.fly.fly(t, (i, r, tt, o) => arc(i, r, tt, o, false)); g.flyG.fly(t, (i, r, tt, o) => arc(i, r, tt, o, true));
    const landedK = t < T.l2 ? 0 : t < T.l4 ? 1 : 0;
    g.landed.fly(t, (i, r, tt, o) => { const tg = targets(i), up = i % 3 === 1 ? .34 : i % 3 === 2 ? .52 + r[0] * .1 : .03; o.pos.set(tg[0] + (r[2] - .5) * (i % 3 === 0 ? 1.0 : .6), TOP + up, tg[2] + (r[3] - .5) * (i % 3 === 0 ? .7 : .4)); const born = T.l2 + .5 + r[1] * 1.6; o.s = landedK * easeOut(seg(tt, born, born + .25)) * (1 + .12 * Math.sin(tt * 6 + i)); });
    g.puddle.fly(t, (i, r, tt, o) => { const tg = targets(i); o.pos.set(tg[0] + (r[2] - .5) * 1.0, TOP - .05, tg[2] + (r[3] - .5) * .7); const born = T.l2 + .5 + r[1] * 1.6; o.s = i % 3 === 0 ? landedK * easeOut(seg(tt, born, born + .25)) * (.6 + r[0]) : 0; });
    // the tape: from the sink to the salad
    const tk = t >= T.l2 && t < T.l3 ? ease(seg(t, T.meter - .25, T.meter + .35)) : 0, x0 = 1.0, x1 = SALAD[0] - .15;
    g.tape.visible = tk > 0; g.tape.scale.x = Math.max(.001, (x1 - x0) * tk); g.tape.position.set(x0 + (x1 - x0) * tk / 2, TOP + .02, 1.15);
    g.ticks.forEach((m, i) => { const x = x0 + (x1 - x0) * (i + .5) / 10; m.visible = tk > (i + .5) / 10; m.position.set(x, TOP + .025, 1.15); });
    g.lblM.at(V3(x0 + (x1 - x0) * .55, TOP + .03, 1.15), t >= T.l2 && t < T.l3 ? pulse(t, T.meter, T.l3 - .05, .25) : 0);
    g.where.forEach((d, i) => { const a = [T.w1, T.w2, T.w3][i] - .1, b = [T.w2, T.w3, T.l4][i] - .12; show(d, pulse(t, a, b, .14), { y: -30 }); });
    if (t < T.l1) { xk = pulse(t, T.stop + .05, T.l1, .14); const q = S.project(V3(.75, TOP + .55, .3)); xp = [clamp(q[0], 250, 800), q[1]]; if (t > T.stop) S.shake(t, T.stop, .3, .04); }
    if (t >= T.l8 && t < T.l9) { xk = pulse(t, T.l8 + .25, T.l9, .14); const q = S.project(V3(.7, TOP + .5, .3)); xp = [clamp(q[0], 250, 800), q[1]]; }
    show(g.share, pulse(t, T.l8 + .1, T.l9, .22), { y: 60, s0: .85 });
    // hands: soap and bubbles
    g.soap.visible = true; show(g.c7, pulse(t, T.l7 + .1, T.l8 - .05, .2), { y: -30 });
    g.bubbles.fly(t - T.l7, (i, r, tt, o) => { const born = r[0] * 1.6, u = (tt - born) / 2.2; o.pos.set((r[1] - .5) * 1.5, TOP - .5 + r[2] * .25 + Math.max(0, u) * (.9 + r[3]), (r[3] - .5) * 1.0 - .05); o.s = hands && u > 0 && u < 1 ? (.5 + r[2] * .9) * Math.min(1, u * 6) * (1 - u * u) : 0; });

    // ---- M: germs on the skin, then thrown off by the water
    if (zone === ZM) { const tt = t - T.l1, sp = seg(t, T.spray - .15, T.spray + .9);
      g.germs.fly(tt, (i, r, u, o) => { const a = r[0] * 6.283, rad = .3 + Math.sqrt(r[1]) * 2.1, x = Math.cos(a) * rad, z = Math.sin(a) * rad * .8, y0 = 1.4 - (x * x + z * z) / 12 + .1;
        const go = seg(sp, r[2] * .55, r[2] * .55 + .35), d = 1 + go * 2.2; o.pos.set(x * d, y0 + Math.sin(go * Math.PI) * (1.2 + r[3] * 1.6) + go * 1.2, z * d + go * 1.5 * (r[3] - .2)); o.s = (.75 + r[3] * .6) * (1 + .1 * Math.sin(u * 7 + i)) * (1 - seg(go, .85, 1) * .2); });
      g.mdrops.fly(tt, (i, r, u, o) => { const a = r[0] * 6.283, rad = .3 + Math.sqrt(r[1]) * 2.1, x = Math.cos(a) * rad, z = Math.sin(a) * rad * .8, y0 = 1.4 - (x * x + z * z) / 12 + .1;
        const go = seg(sp, r[2] * .55, r[2] * .55 + .35), d = 1 + go * 2.2; o.pos.set(x * d, y0 + Math.sin(go * Math.PI) * (1.2 + r[3] * 1.6) + go * 1.2, z * d + go * 1.5 * (r[3] - .2)); o.s = go > .02 ? .55 + r[3] * .25 : 0; });
      g.mstream.scale.set(1 + Math.sin(t * 29) * .06, 1, 1 + Math.cos(t * 23) * .06);
      g.mspray.fly(tt, (i, r, u, o) => { const k = (u * (1.2 + r[3]) + r[0]) % 1, a = r[1] * 6.283, v = .8 + r[2] * 1.6; o.pos.set(Math.cos(a) * v * k, 1.5 + (2.2 + r[3] * 2) * k - 5 * k * k, Math.sin(a) * v * k); o.s = (.6 + r[2]) * (1 - k); });
      g.lblGerm.at(g.M.localToWorld(V3(-1.1, 1.45, .9)), pulse(t, T.l1 + .5, T.spray - .1, .25));
      show(g.c1, pulse(t, T.spray - .05, T.l2, .18), { y: -30 }); }
    else { g.lblGerm.at([0, 0, 0], 0); show(g.c1, 0); }

    // ---- S: the pan
    { const inPan = t >= T.l4 && t < T.l6 || t >= T.l9, k6 = t >= T.l6 && t < T.l7;
      const cooked = t >= T.l9 ? 1 : t < T.l5 ? ease(seg(t, T.kill, T.l5)) * .55 : lerp(.55, 1, ease(seg(t, T.l5, T.safe)));
      g.pan.position.x = k6 ? .75 : 0; g.flames.forEach((m, i) => { const a = i / 22 * 6.283, px = k6 ? .75 : 0; m.position.set(px + Math.cos(a) * .75, TOP + .14 + Math.sin(t * 17 + i * 2) * .015, Math.sin(a) * .75); m.scale.set(1.5, .85 + .3 * Math.sin(t * 23 + i * 1.7), 1.5); });
      // line 6: the tray on the left, the chicken goes straight from it into the pan
      g.tray.visible = k6; g.tray.position.set(-1.15, TOP, .35); g.tray.rotation.y = .25;
      const hop = k6 ? ease(seg(t, T.toPan - .1, T.toPan + .55)) : 1, cg = g.cook.group;
      const cx = k6 ? lerp(-1.15, .75, hop) : 0, cy = TOP + lerp(.28, .62, hop) + (k6 ? Math.sin(hop * Math.PI) * 1.1 : 0) + (inPan ? Math.sin(t * 30) * .006 : 0);
      cg.position.set(cx, cy, k6 ? lerp(.35, 0, hop) : 0); cg.rotation.set(0, .5 + (k6 ? hop * 1.2 : 0), 0); cg.scale.setScalar(k6 ? lerp(.58, .72, hop) : .72); g.cook.cook(k6 ? 0 : cooked);
      g.cgerms.fly(t, (i, r, tt, o) => { const a = r[0] * 6.283, b = .5 + r[1] * 1.0; o.pos.set(Math.cos(a) * Math.sin(b) * .55, TOP + .7 + Math.cos(b) * .34, Math.sin(a) * Math.sin(b) * .42);
        const die = T.kill - .1 + r[2] * (T.l5 - T.kill), pop = seg(tt, die, die + .22); o.s = t >= T.l4 && t < T.l5 + .3 ? (1 + pop * .9) * (1 - easeIn(pop)) * (.8 + r[3] * .5) : 0; });
      g.steam.fly(t, (i, r, tt, o) => { const u = (tt * (.35 + r[0] * .3) + r[1]) % 1; o.pos.set((k6 ? .75 : 0) + (r[2] - .5) * 1.2 + Math.sin(tt * 2 + i) * .1, TOP + .8 + u * 2.4, (r[3] - .5) * .8); o.s = (inPan || (k6 && hop >= 1)) ? (.6 + u * 1.6) * (1 - u) : 0; });
      show(g.c4, pulse(t, T.kill - .1, T.l5 - .05, .18), { y: -30 }); show(g.c5, pulse(t, T.l5 + .15, T.l6 - .05, .18), { y: -30 }); show(g.c6, pulse(t, T.l6 + .1, T.l7 - .05, .18), { y: -30 });
      const vk = Math.max(pulse(t, T.safe - .05, T.l6 - .05, .14), t >= T.l9 ? seg(t, T.l9 + .5, T.l9 + .7) : 0); show(g.V, vk, { s0: 2 });
      if (vk > 0) { const q = S.project(V3(ZS + .85, TOP + .9, .3)); g.V.style.left = clamp(q[0], 250, 820) + 'px'; g.V.style.top = q[1] + 'px'; }
      show(g.follow, pulse(t, T.l9 + .15, T.end + 1, .25), { y: 60, s0: .85 }); }
    show(g.X, xk, { s0: 2.2 }); g.X.style.left = xp[0] + 'px'; g.X.style.top = xp[1] + 'px';
  },
};
