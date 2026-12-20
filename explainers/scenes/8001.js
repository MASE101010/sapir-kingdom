// 8001, טעויות שכולם עושים: the phone fell into water? not into rice.
// Zones on one long floor: the water glass (x -40), the rice bowl (x 0), the charging port in macro (x 40), the fix (x 80).
import { THREE, mat, mesh, seg, ease, easeOut, easeIn, bounce, pulse, lerp, clamp, rand } from '../engine/stage.js';
import { makePhone, makeBowl, makeRice, drops, stampSVG, slab } from '../engine/kit.js';

const ZA = -40, ZB = 0, ZC = 40, ZF = 80;
const WATER = 0x4db8ff;

export default {
  build(S) {
    const { scene, L, Wd } = S, R = rand(8001), g = this.g = {};
    scene.add(S.key.target);

    // ---- A: a glass of water, the phone falls in
    const A = g.A = new THREE.Group(); A.position.x = ZA; scene.add(A);
    const glass = mesh(new THREE.CylinderGeometry(.95, .86, 2.1, 48, 1, true), new THREE.MeshStandardMaterial({ color: 0xffffff, transparent: true, opacity: .16, roughness: .03, metalness: .1, side: THREE.DoubleSide, depthWrite: false }), { pos: [0, 1.05, 0], shadow: false });
    const lip = mesh(new THREE.TorusGeometry(.95, .018, 8, 64), new THREE.MeshStandardMaterial({ color: 0xffffff, transparent: true, opacity: .7, roughness: .05 }), { pos: [0, 2.1, 0], rot: [Math.PI / 2, 0, 0], shadow: false });
    const glassBase = mesh(new THREE.CylinderGeometry(.86, .86, .08, 48), new THREE.MeshStandardMaterial({ color: 0xdfefff, transparent: true, opacity: .45, roughness: .05 }), { pos: [0, .04, 0] });
    g.water = mesh(new THREE.CylinderGeometry(.92, .845, 1.5, 48), new THREE.MeshStandardMaterial({ color: 0x38b6ff, transparent: true, opacity: .6, roughness: .08, metalness: .1, depthWrite: false }), { pos: [0, .83, 0], shadow: false });
    g.surf = mesh(new THREE.CircleGeometry(.92, 48), new THREE.MeshStandardMaterial({ color: 0xa6dcff, transparent: true, opacity: .55, roughness: .02, metalness: .3, depthWrite: false }), { pos: [0, 1.585, 0], rot: [-Math.PI / 2, 0, 0], shadow: false });
    g.ring = mesh(new THREE.TorusGeometry(.3, .025, 8, 48), new THREE.MeshStandardMaterial({ color: 0xffffff, transparent: true, opacity: .8 }), { pos: [0, 1.6, 0], rot: [Math.PI / 2, 0, 0], shadow: false });
    g.phoneA = makePhone(); g.splash = drops(80, R, 0xc9ecff, { r: .03 });
    A.add(g.water, g.surf, g.phoneA.group, g.ring, g.splash.mesh, glassBase, glass, lip);
    g.bubbles = drops(18, R, 0xe6f6ff, { r: .028 }); A.add(g.bubbles.mesh);

    // ---- B: the bowl of rice
    const B = g.B = new THREE.Group(); B.position.x = ZB; scene.add(B);
    B.add(makeBowl(), makeRice(R));
    g.phoneB = makePhone(); g.phoneX = makePhone({ xray: true, R });
    for (const p of [g.phoneB, g.phoneX]) { p.group.position.set(.06, 1.02, .05); p.group.rotation.set(-.3, .25, .2); B.add(p.group); }
    g.wetB = drops(14, R, WATER, { opacity: .8 }); g.phoneB.group.add(g.wetB.mesh);
    g.outer = drops(12, R, WATER, { opacity: .85 }); g.phoneX.group.add(g.outer.mesh);

    // ---- C: the charging port, very close (the bottom edge of the phone, seen from below)
    const C = g.C = new THREE.Group(); C.position.set(ZC, 0, 0); scene.add(C);
    const edge = g.edge = new THREE.Group(); edge.position.y = 1.5; C.add(edge);
    edge.add(mesh(new THREE.BoxGeometry(5.2, 1.6, .9), mat(0x8a93a3, { metalness: .65, roughness: .45 })));
    { const pl = new THREE.PointLight(0xfff2d6, 1.2, 3); pl.position.set(0, -1.1, .5); edge.add(pl); }
    edge.add(mesh(new THREE.BoxGeometry(5.0, 1.6, .04), mat(0x0c0d10, { roughness: .45, metalness: .2, envMapIntensity: .25 }), { pos: [0, .05, .455] }));
    const pill = (w, h) => { const s = new THREE.Shape(); s.moveTo(-w + h, -h); s.lineTo(w - h, -h); s.absarc(w - h, 0, h, -Math.PI / 2, Math.PI / 2); s.lineTo(-w + h, h); s.absarc(-w + h, 0, h, Math.PI / 2, Math.PI * 1.5); return s; };
    const slot = pill(.78, .2), rimS = pill(.85, .27); rimS.holes.push(slot);
    edge.add(mesh(new THREE.ExtrudeGeometry(slot, { depth: .5, bevelEnabled: false }), new THREE.MeshBasicMaterial({ color: 0x14161b, side: THREE.BackSide }), { pos: [0, -.3, 0], rot: [Math.PI / 2, 0, 0], shadow: false }));
    edge.add(mesh(new THREE.ShapeGeometry(slot), new THREE.MeshBasicMaterial({ color: 0x07080a, side: THREE.DoubleSide }), { pos: [0, -.802, 0], rot: [Math.PI / 2, 0, 0], shadow: false }));
    edge.add(mesh(new THREE.ShapeGeometry(rimS), mat(0x3f4550, { metalness: .8, roughness: .35 }), { pos: [0, -.804, 0], rot: [Math.PI / 2, 0, 0], shadow: false }));
    edge.add(mesh(new THREE.BoxGeometry(1.1, .02, .1), mat(0x596172, { metalness: .5, roughness: .45 }), { pos: [0, -.806, 0], shadow: false }));          // the tongue
    for (let i = 0; i < 8; i++) edge.add(mesh(new THREE.BoxGeometry(.075, .02, .07), mat(0xf2c14e, { metalness: .9, roughness: .3, emissive: 0x9a6c00, emissiveIntensity: 1 }), { pos: [-.42 + i * .12, -.812, 0], shadow: false }));
    for (const sx of [-1, 1]) for (let i = 0; i < 4; i++) edge.add(mesh(new THREE.CylinderGeometry(.065, .065, .02, 20), mat(0x050506), { pos: [sx * (1.35 + i * .28), -.802, 0], shadow: false }));
    for (const sx of [-1, 1]) edge.add(mesh(new THREE.CylinderGeometry(.05, .05, .02, 6), mat(0x8d95a3, { metalness: 1, roughness: .3 }), { pos: [sx * 1.05, -.802, 0], shadow: false }));
    g.dust = drops(90, R, 0xd9cdb0, { r: .008, opacity: 1 }); C.add(g.dust.mesh);
    g.grains = [0, 1, 2].map(() => { const m = mesh(new THREE.CapsuleGeometry(.075, .2, 6, 14), mat(0xf6f1e4, { roughness: .6 })); C.add(m); return m; });
    g.lblPort = S.label('שקע הטעינה', { dx: 120, dy: -300 });

    // ---- F: the right way
    const F = g.F = new THREE.Group(); F.position.x = ZF; scene.add(F);
    F.add(mesh(slab(3.0, 3.6, .08, .22, .03), mat(0x2fb7a6, { roughness: 1 }), { pos: [0, .04, 0], rot: [-Math.PI / 2, 0, 0] }));          // a towel
    for (let i = -6; i <= 6; i++) F.add(mesh(new THREE.BoxGeometry(2.86, .012, .035), mat(0x27a092, { roughness: 1 }), { pos: [0, .084, i * .26], shadow: false }));
    g.phoneF = makePhone(); F.add(g.phoneF.group);
    g.wetF = drops(20, R, WATER, { opacity: .8 }); g.phoneF.group.add(g.wetF.mesh);
    g.cloth = new THREE.Group(); g.cloth.add(mesh(slab(1.0, .56, .1, .1, .03), mat(0xffd166, { roughness: 1 }), { rot: [-Math.PI / 2, 0, 0] })); F.add(g.cloth);
    g.fall = drops(18, R, WATER, { r: .04, opacity: .9 }); F.add(g.fall.mesh);
    g.arcs = [-1, 1].map(sx => { const m = mesh(new THREE.TorusGeometry(.62, .022, 8, 24, 1.1), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0 }), { shadow: false, receive: false }); m.rotation.z = sx > 0 ? -.55 : Math.PI - .55; F.add(m); return m; });
    // a small stand the phone rests on while it dries
    const stand = g.stand = new THREE.Group(); F.add(stand); const sm = mat(0xf4f5f7, { roughness: .4 });
    stand.add(mesh(slab(.8, .7, .07, .1, .02), sm, { pos: [0, .12, .05], rot: [-Math.PI / 2, 0, 0] }), mesh(slab(.5, 1.0, .06, .08, .02), sm, { pos: [0, .58, -.2], rot: [-.32, 0, 0] }), mesh(new THREE.BoxGeometry(.6, .1, .08), sm, { pos: [0, .2, .36] }));
    // air: ribbons that slide past the phone
    g.air = [0, 1, 2, 3, 4].map(i => { const c = new THREE.CatmullRomCurve3([new THREE.Vector3(-1.5, 0, 0), new THREE.Vector3(-.55, .13, .1), new THREE.Vector3(.4, -.1, -.1), new THREE.Vector3(1.5, .06, 0)]);
      const m = mesh(new THREE.TubeGeometry(c, 40, .02, 6), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0 }), { shadow: false, receive: false }); F.add(m); return m; });
    // the hair dryer
    const dryer = g.dryer = new THREE.Group(); F.add(dryer);
    const pink = mat(0xff5d8f, { roughness: .35 }), dark = mat(0x2b2f38, { roughness: .4, metalness: .5 });
    dryer.add(mesh(new THREE.CylinderGeometry(.34, .34, .95, 32), pink, { rot: [0, 0, Math.PI / 2] }), mesh(new THREE.SphereGeometry(.34, 32, 16), pink, { pos: [.47, 0, 0] }),
      mesh(new THREE.CylinderGeometry(.27, .33, .36, 32), dark, { pos: [-.62, 0, 0], rot: [0, 0, Math.PI / 2] }), mesh(new THREE.CylinderGeometry(.13, .11, .95, 20), pink, { pos: [.2, -.68, 0], rot: [0, 0, -.22] }));
    g.heat = [0, 1, 2].map(() => { const m = mesh(new THREE.TorusGeometry(.2, .024, 8, 32), new THREE.MeshBasicMaterial({ color: 0xffa64d, transparent: true, opacity: 0 }), { rot: [0, Math.PI / 2, 0], shadow: false, receive: false }); dryer.add(m); return m; });
    // the charger
    const cable = g.cable = new THREE.Group(); F.add(cable);
    cable.add(mesh(new THREE.BoxGeometry(.2, .1, .05), mat(0xc9ced6, { metalness: 1, roughness: .25 }), { pos: [0, .2, 0] }), mesh(slab(.3, .32, .12, .05, .015), mat(0xf4f5f7, { roughness: .4 }), { pos: [0, -.02, 0] }),
      mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([new THREE.Vector3(0, -.18, 0), new THREE.Vector3(0, -.6, 0), new THREE.Vector3(.5, -1.0, .2), new THREE.Vector3(1.8, -1.1, .6), new THREE.Vector3(4, -1.1, 1)]), 40, .045, 8), mat(0xf4f5f7, { roughness: .5 })));

    // ---- overlays (every text inside the safe zone, the subject stays between the top cards and the captions)
    g.X = S.el('stamp', stampSVG('x')); g.V = S.el('stamp', stampSVG('v'));
    const chip = (html, css) => { const d = S.el('chip', html, `left:50%;${css}`); d.dataset.base = 'translateX(-50%)'; return d; };
    g.c1 = chip('אורז לא מייבש', `background:${S.P.bad};top:330px`);
    g.lblIn = S.label('המים שבפנים נשארים', { dx: -120, dy: -330 }); g.lblOut = S.label('סופג רק מבחוץ', { dx: 150, dy: 250 });
    g.card = S.el('card', `<div style="font-weight:700;font-size:38px;color:#5b6577">הנחיה רשמית של יצרנית הטלפונים</div><div style="font-weight:800;font-size:76px;line-height:1.1;margin-top:14px">לא לשים את הטלפון <span style="color:${S.P.bad}">בשקית אורז</span></div><div style="font-weight:500;font-size:36px;color:#5b6577;margin-top:16px">חלקיקים קטנים של אורז עלולים להזיק לו</div>`, 'top:300px');
    g.steps = ['<b style="color:#4ade80">1</b>&nbsp; מכבים', '<b style="color:#4ade80">2</b>&nbsp; מנגבים', '<b style="color:#4ade80">3</b>&nbsp; מנערים בעדינות'].map(h => chip(h, `background:#0b1220;top:310px;border:5px solid ${S.P.good}`));
    g.down = chip('השקע כלפי מטה ⬇', `background:${S.P.good};top:430px;font-size:44px`);
    g.c7 = chip('מייבשים באוויר', `background:${S.P.good};top:320px`); g.c7b = chip('בלי מייבש שיער', `background:${S.P.bad};top:320px`);
    g.timer = S.el('', `<svg width="300" height="300" viewBox="0 0 360 360"><circle cx="180" cy="180" r="150" fill="#0b1220" stroke="#27324a" stroke-width="22"/><circle id="arc" cx="180" cy="180" r="150" fill="none" stroke="${S.P.accent}" stroke-width="22" stroke-linecap="round" stroke-dasharray="942" stroke-dashoffset="942" transform="rotate(-90 180 180)"/><text id="tm" x="180" y="208" text-anchor="middle" font-family="Rubik" font-weight="800" font-size="88" fill="#fff" direction="ltr">30:00</text></svg>`, 'left:390px;top:280px;width:300px;height:300px');
    g.c8 = chip('לא מטעינים חצי שעה', `background:${S.P.bad};top:600px;font-size:46px`);
    g.share = S.el('card', `<div style="display:flex;align-items:center;gap:30px"><svg width="120" height="120" viewBox="0 0 24 24" style="flex:none"><path d="M22 2 11 13M22 2l-7 20-4-9-9-4 20-7z" fill="none" stroke="#2b7fff" stroke-width="2.2" stroke-linejoin="round" stroke-linecap="round"/></svg><div style="font-weight:800;font-size:60px;line-height:1.12">שלחו למי ששם<br>טלפון באורז</div></div>`, 'top:300px');
    g.follow = S.el('card', `<div style="text-align:center"><div style="font-weight:800;font-size:64px;line-height:1.1">עוד טעויות שכולם עושים</div><div style="margin:26px auto 0;display:inline-block;background:#2b7fff;color:#fff;font-weight:800;font-size:54px;padding:14px 60px 18px;border-radius:26px">לעקוב +</div><div style="direction:ltr;font-weight:700;font-size:40px;color:#5b6577;margin-top:18px">@sapirkingdom</div></div>`, 'top:290px');

    // ---- the times
    const T = g.T = { hit: L(0, .42), rice: Wd(0, 'רק'), l1: L(1), l2: L(2), in2: Wd(2, 'והמים'), l3: L(3), jam: Wd(3, 'נכנסים'), l4: L(4), l5: L(5), l6: L(6), wipe: Wd(6, 'מנגבים'), shakeT: Wd(6, 'ומנערים'), portDown: Wd(6, 'עם'),
      l7: L(7), dry: Wd(7, 'בלי'), l8: L(8), l9: L(9), l10: L(10), end: S.duration + .6 };
    S.setShots([
      { t: 0, pos: [ZA + .6, 3.4, 9.6], look: [ZA, 1.15, 0], cut: true, push: .1, up: 60 },
      { t: T.hit + .05, pos: [ZA - .5, 2.5, 8.2], look: [ZA, 1.05, 0], ease: .5, up: 60 },
      { t: T.rice, pos: [ZB + .3, 4.8, 7.6], look: [ZB, .85, 0], cut: true, push: .1 },
      { t: T.l1, pos: [ZB - 1.6, 3.8, 6.8], look: [ZB, .95, 0], ease: .9, orbit: 2.5, up: 150 },
      { t: T.l2, pos: [ZB + .9, 2.9, 5.2], look: [ZB + .05, 1.05, 0], ease: .8, orbit: -2, up: 170 },
      { t: T.l3, pos: [ZC + .5, .2, 5.6], look: [ZC, .95, 0], cut: true, push: .16, up: 40 },
      { t: T.l4, pos: [ZB + .2, 4.6, 9.4], look: [ZB, .9, 0], cut: true, up: -170 },
      { t: T.l5, pos: [ZF + .2, 5.6, 6.2], look: [ZF, .3, 0], cut: true, push: .09, up: 60 },
      { t: T.l6, pos: [ZF - .5, 4.6, 5.2], look: [ZF, .3, 0], ease: .6, up: 40 },
      { t: T.shakeT - .12, pos: [ZF + 1.5, 2.3, 8.6], look: [ZF, 1.6, 0], ease: .4, up: -90 },
      { t: T.l7, pos: [ZF - 1.3, 2.6, 8.0], look: [ZF + .25, 1.1, 0], ease: .7, up: 90 },
      { t: T.l8, pos: [ZF + 1.0, 1.9, 8.6], look: [ZF, .95, 0], ease: .7, up: -90 },
      { t: T.l9, pos: [ZB - .5, 4.5, 9.0], look: [ZB, .9, 0], cut: true, orbit: 3, up: -150 },
      { t: T.l10, pos: [ZF + .5, 2.6, 9.6], look: [ZF, 1.2, 0], cut: true, orbit: -3, up: -120 },
    ]);
  },

  update(S, t) {
    const g = this.g, T = g.T, { show } = S, V3 = (x, y, z) => new THREE.Vector3(x, y, z);
    const zone = t < T.rice ? ZA : t < T.l3 ? ZB : t < T.l4 ? ZC : t < T.l5 ? ZB : t < T.l9 ? ZF : t < T.l10 ? ZB : ZF;
    S.key.position.set(zone + 3.2, 6, 4.2); S.key.target.position.set(zone, .8, 0);
    g.A.visible = zone === ZA; g.B.visible = zone === ZB; g.C.visible = zone === ZC; g.F.visible = zone === ZF;
    let xk = 0, xp = [540, 960];                                                     // the red X: how much, and where on the screen

    // A: the fall, the splash
    { const p = g.phoneA.group, k = seg(t, T.hit - .42, T.hit), under = seg(t, T.hit, T.hit + .7);
      const y = t < T.hit ? lerp(5.2, 1.9, easeIn(k)) : lerp(1.9, .95, easeOut(under)) + Math.sin(t * 3) * .02;
      p.position.set(Math.sin(t * 2.2) * .03 * under, y, 0); p.rotation.set(.12 * Math.sin(t * 1.7) * under, .5 + t * .25, lerp(.5, .16, k) + .05 * Math.sin(t * 2.3));
      g.splash.fly(t - T.hit, (i, r, tt, o) => { const a = r[0] * 6.283, sp = .7 + r[1] * 1.5, up = 2.4 + r[2] * 3.0; o.pos.set(Math.cos(a) * sp * tt * .9, 1.6 + up * tt - 6.2 * tt * tt, Math.sin(a) * sp * tt * .9); o.s = tt > 0 && o.pos.y > .05 ? (.5 + r[3] * 1.1) * (1 - seg(tt, .75, 1.15)) : 0; });
      g.bubbles.fly(t - T.hit, (i, r, tt, o) => { const tb = tt - r[0] * .5; o.pos.set((r[1] - .5) * .8, clamp(.9 + tb * (1 + r[2]), 0, 1.55), (r[3] - .5) * .5); o.s = tb > 0 && tb < .7 / (1 + r[2]) + .35 ? .5 + r[2] * .5 : 0; });
      const rk = seg(t, T.hit, T.hit + .9); g.ring.scale.setScalar(.4 + rk * 2.6); g.ring.material.opacity = t > T.hit ? .8 * (1 - rk) : 0;
      g.surf.position.y = 1.585 + Math.sin(t * 9) * .02 * pulse(t, T.hit, T.hit + 1.2, .1);
      if (t > T.hit) S.shake(t, T.hit, .3, .05); }

    // B: the rice
    const inB1 = t >= T.rice && t < T.l2, inB2 = t >= T.l2 && t < T.l3;
    g.phoneB.group.visible = !inB2; g.phoneX.group.visible = inB2;
    { g.phoneB.group.position.y = inB1 ? lerp(2.4, 1.02, bounce(seg(t, T.rice, T.rice + .45))) : 1.02;
      g.wetB.fly(1, (i, r, tt, o) => { o.pos.set((r[0] - .5) * .56, (r[1] - .2) * .9, .048); o.s = .5 + r[2] * .7; o.flat = .3; });
      if (t >= T.rice && t < T.l1 + .1) { xk = pulse(t, T.rice + .3, T.l1 + .1, .16); xp = [745, 1010]; }
      if (t >= T.l9 && t < T.l10) { xk = pulse(t, T.l9 + .25, T.l10, .16); const q = S.project(V3(ZB + .5, 1.25, .3)); xp = [q[0], q[1]]; }
      show(g.c1, pulse(t, T.l1 + .1, T.l2, .2), { y: -30 }); }
    if (inB2) { g.phoneX.setInner(t, seg(t, T.in2 - .2, T.in2 + .4));
      g.outer.fly(t - T.l2, (i, r, tt, o) => { const side = i % 2 ? 1 : -1; o.pos.set(side * (.375 + r[0] * .01), -.2 - r[1] * .3 - tt * .04, (r[2] - .5) * .05); o.s = (.8 + r[3] * .6) * (1 - seg(tt, .5 + r[1], 1.6 + r[1])); });
      g.lblOut.at(g.phoneX.group.localToWorld(V3(.4, -.35, 0)), pulse(t, T.l2 + .5, T.in2 + .1, .3));
      g.lblIn.at(g.phoneX.group.localToWorld(V3(-.1, .08, 0)), pulse(t, T.in2 + .1, T.l3, .3)); } else { g.lblOut.at([0, 0, 0], 0); g.lblIn.at([0, 0, 0], 0); }
    show(g.card, pulse(t, T.l4 + .15, T.l5, .22), { y: 60, s0: .85 });
    show(g.share, pulse(t, T.l9 + .1, T.l10, .22), { y: 60, s0: .85 });

    // C: dust and grains go into the port
    if (zone === ZC) { const tt = t - T.l3; g.edge.rotation.x = -1.05 + Math.sin(t * .8) * .02; g.edge.updateMatrixWorld(true);
      const port = g.C.worldToLocal(g.edge.localToWorld(V3(0, -.8, 0)));
      g.dust.fly(tt, (i, r, u, o) => { const life = (u * (.22 + r[3] * .22) + r[0]) % 1, k = easeIn(life);
        o.pos.set(lerp((r[1] - .5) * 3.6, (r[1] - .5) * 1.2, k), lerp(port.y - 2.2, port.y + .1, k), lerp(port.z + 1.6 + (r[2] - .5) * 1.2, port.z + (r[2] - .5) * .2, k)); o.s = (.7 + r[3] * 1.4) * (1 - seg(life, .9, 1)); });
      g.grains.forEach((m, i) => { const t0 = T.jam - T.l3 - .25 + i * .34, k = seg(tt, t0, t0 + .45), kk = easeOut(k), tx = [-.4, .32, -.02][i], rz = [.5, -.7, 1.45][i];
        const jig = k >= 1 ? Math.sin((tt - t0) * 34) * .012 * (1 - seg(tt, t0 + .45, t0 + .85)) : 0;
        m.position.set(lerp(tx * 3 + (i - 1), tx, kk), lerp(port.y - 2.4, port.y - .06, kk) + jig, lerp(port.z + 1.8, port.z, kk)); m.rotation.set(-1.05 + .3 * i, lerp(2, 0, kk), lerp(rz + 2, rz, kk)); m.visible = tt > t0; });
      g.lblPort.at(g.edge.localToWorld(V3(.62, -.8, .1)), pulse(t, T.l3 + .35, T.jam + .1, .3)); }
    else g.lblPort.at([0, 0, 0], 0);

    // F: off, wipe, shake, air, no charger
    { const p = g.phoneF, grp = p.group, endk = t >= T.l10 ? 1 : 0;
      const up = ease(seg(t, T.shakeT - .12, T.shakeT + .28)), prop = ease(seg(t, T.l7 - .3, T.l7 + .4));     // lying on the towel -> held upright -> on the stand
      const sh = pulse(t, T.shakeT + .1, T.l7 - .25, .15), shakeY = Math.sin((t - T.shakeT) * 26) * .07 * sh;
      let y = lerp(.14, 1.75 + shakeY, up), rx = lerp(-Math.PI / 2, 0, up), rz = lerp(.12, 0, up), ry = lerp(0, -.3, up), z = 0;
      y = lerp(y, 1.07, prop); rx = lerp(rx, -.32, prop); ry = lerp(ry, 0, prop); z = lerp(0, -.02, prop);
      if (endk) { y = 1.45 + Math.sin(t * 1.6) * .04; rx = -.08; ry = .3 + Math.sin(t * .9) * .12; rz = 0; z = 0; }
      grp.position.set(0, y, z); grp.rotation.set(rx, ry, rz);
      g.stand.visible = t > T.l7 - .3 && !endk; g.stand.scale.setScalar(ease(seg(t, T.l7 - .3, T.l7 + .1)));
      p.setScreen(endk || t < T.l5 + .3 ? 'on' : 'slider', endk ? 0 : seg(t, T.l6 + .25, T.l6 + .55));
      const wk = seg(t, T.wipe - .2, T.shakeT - .15);                                                              // the cloth goes down the glass and back
      g.cloth.visible = t > T.wipe - .5 && t < T.shakeT + .1; const cin = ease(seg(t, T.wipe - .5, T.wipe - .2)), cout = ease(seg(t, T.shakeT - .15, T.shakeT + .1));
      g.cloth.position.set(lerp(2.2, 0, cin) - cout * 2.4, .27, -lerp(.6, -.6, (Math.sin(wk * Math.PI * 3 - Math.PI / 2) + 1) / 2)); g.cloth.rotation.set(0, .15 * Math.sin(wk * 9), 0);
      g.wetF.fly(1, (i, r, tt, o) => { o.pos.set((r[0] - .5) * .58, (r[1] - .5) * 1.3, .048); o.s = (.5 + r[2] * .8) * (1 - seg(wk, r[1] * .5, r[1] * .5 + .25)) * (endk ? 0 : 1); o.flat = .3; });
      g.fall.fly(t - T.shakeT - .15, (i, r, tt, o) => { const tb = tt - r[0] * 1.6, u = tb % .8; o.pos.set((r[1] - .5) * .16, y - .78 - 3.2 * u * u, (r[2] - .5) * .05); o.s = tb > 0 && t < T.l7 - .2 && o.pos.y > .12 ? .6 + r[3] * .6 : 0; });
      g.arcs.forEach((m, i) => { m.position.set(0, 1.75, 0); m.material.opacity = sh * (.45 + .45 * Math.sin(t * 26 + i)); m.scale.setScalar(1 + .06 * Math.sin(t * 26)); });
      g.steps.forEach((d, i) => { const a = [T.l6 + .02, T.wipe - .05, T.shakeT - .05][i], b = [T.wipe - .1, T.shakeT - .1, T.l7 - .1][i]; show(d, pulse(t, a, b, .16), { y: -30 }); });
      show(g.down, pulse(t, T.portDown - .05, T.l7 - .1, .18), { y: 30 });
      const airK = pulse(t, T.l7 + .15, T.dry - .05, .3);
      g.air.forEach((m, i) => { m.material.opacity = airK * .8; m.position.set((((t * .55 + i * .23) % 1) - .5) * 1.4, .55 + i * .3, .3 + (i % 2) * .45); });
      show(g.c7, pulse(t, T.l7 + .15, T.dry - .05, .2), { y: -30 }); show(g.c7b, pulse(t, T.dry, T.l8 - .05, .2), { y: -30 });
      const dk = pulse(t, T.dry - .1, T.l8 - .1, .3); g.dryer.visible = dk > 0; g.dryer.position.set(lerp(4.5, 1.4, easeOut(dk)), 1.35 + Math.sin(t * 3) * .03, .6); g.dryer.rotation.set(0, .3, .1);
      g.heat.forEach((m, i) => { const u = (t * 1.4 + i / 3) % 1; m.position.set(-.85 - u * .8, 0, 0); m.scale.setScalar(.8 + u * 1.1); m.material.opacity = dk * (1 - u) * .9; });
      if (zone === ZF && t >= T.dry && t < T.l8) { xk = pulse(t, T.dry + .3, T.l8 - .1, .16); const q = S.project(V3(ZF + 1.4, 1.4, .6)); xp = [clamp(q[0], 250, 780), q[1]]; }
      // the charger comes up to the port and is turned away
      const ck = seg(t, T.l8 + .1, T.l8 + .8), away = ease(seg(t, T.l8 + .95, T.l8 + 1.4)); g.cable.visible = t >= T.l8 && t < T.l9;
      g.cable.position.set(lerp(2.6, .62, easeOut(ck)) + away * .5 + (ck >= 1 ? Math.abs(Math.sin((t - T.l8 - .8) * 16)) * .05 * (1 - away) : 0), .62 + away * .1, .45); g.cable.rotation.set(0, 0, Math.PI / 2 - away * .3);
      if (zone === ZF && t >= T.l8 + .9 && t < T.l9) { xk = pulse(t, T.l8 + .95, T.l9 - .05, .16); const q = S.project(V3(ZF + .95, .62, .45)); xp = [clamp(q[0], 250, 800), q[1]]; }
      show(g.timer, pulse(t, T.l8 + .2, T.l9 - .05, .2), { s0: .7 }); show(g.c8, pulse(t, T.l8 + .5, T.l9 - .05, .2), { y: 30 });
      const run = seg(t, T.l8 + .4, T.l9), left = Math.round(1800 * (1 - run)); g.timer.querySelector('#arc').setAttribute('stroke-dashoffset', 942 * (1 - run)); g.timer.querySelector('#tm').textContent = `${String(Math.floor(left / 60)).padStart(2, '0')}:${String(left % 60).padStart(2, '0')}`;
      show(g.follow, pulse(t, T.l10 + .15, T.end + 1, .25), { y: 60, s0: .85 });
      const vk = Math.max(pulse(t, T.l5 + .1, T.l6 - .05, .16), endk ? seg(t, T.l10 + .5, T.l10 + .75) : 0); show(g.V, vk, { s0: 2 });
      if (vk > 0) { const q = endk ? [800, 1010] : [540, 520]; g.V.style.left = q[0] + 'px'; g.V.style.top = q[1] + 'px'; } }
    show(g.X, xk, { s0: 2.2 }); g.X.style.left = xp[0] + 'px'; g.X.style.top = xp[1] + 'px';
  },
};
