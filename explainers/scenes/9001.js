// 9001, סיפור עם מוסר: the rabbit who saved the snake (after Aesop's farmer and the viper), told our way.
// LOOK-DEV: two still setups (the snowy night at x 0, the burrow at x 40). The animation comes after Michael approves.
import { THREE, mat, mesh, canvasTex, seg, ease, easeOut, pulse, lerp, clamp, rand } from '../engine/stage.js';
import { makeRabbit, makeSnake } from '../engine/critters.js';
import { drops, slab } from '../engine/kit.js';

const ZN = 0, ZB = 40;

export default {
  palette: { top: '#10173a', bottom: '#39407e', floor: 0xdde7f5, fog: [14, 40] },
  build(S) {
    const { scene, L } = S, R = rand(9001), g = this.g = {}, V = (x, y, z) => new THREE.Vector3(x, y, z);
    scene.add(S.key.target);

    // ---- N: the snowy night
    const N = g.N = new THREE.Group(); N.position.x = ZN; scene.add(N);
    N.add(mesh(new THREE.SphereGeometry(1.5, 40, 30), new THREE.MeshBasicMaterial({ color: 0xfff6d8, fog: false }), { pos: [-5, 11.5, -26], shadow: false, receive: false }));
    N.add(mesh(new THREE.SphereGeometry(2.3, 40, 30), new THREE.MeshBasicMaterial({ color: 0xfff6d8, transparent: true, opacity: .13, fog: false }), { pos: [-5, 11.5, -26.2], shadow: false, receive: false }));
    const snowM = mat(0xf4f8ff, { roughness: .9 }), pineM = mat(0x1f5a4a, { roughness: .8 }), barkM = mat(0x5a3d2b, { roughness: .9 });
    for (const [x, z, s] of [[-2.6, -2.2, 1.25], [2.7, -3.0, 1.5], [-1.2, -5.5, 1.1], [1.0, -7, 1.7], [-4.2, -6.5, 1.5], [4.2, -6, 1.2]]) { const t = new THREE.Group(); t.position.set(x, 0, z); t.scale.setScalar(s); N.add(t);
      t.add(mesh(new THREE.CylinderGeometry(.1, .13, .5, 10), barkM, { pos: [0, .25, 0] }));
      for (let i = 0; i < 3; i++) { t.add(mesh(new THREE.ConeGeometry(.75 - i * .18, .95, 18), pineM, { pos: [0, .85 + i * .55, 0] })); t.add(mesh(new THREE.ConeGeometry(.5 - i * .12, .34, 18), snowM, { pos: [0, 1.19 + i * .55, 0], shadow: false })); } }
    for (const [x, z, r] of [[-1.9, .6, .7], [2.2, .2, .9], [.4, -1.6, 1.1], [-3.4, -1, 1.2], [3.6, -2, 1.3]]) { const m = mesh(new THREE.SphereGeometry(r, 28, 18), snowM, { pos: [x, -r * .55, z] }); m.scale.y = .7; N.add(m); }   // drifts
    g.flakes = drops(140, R, 0xffffff, { r: .022, opacity: .9, glow: .6 }); N.add(g.flakes.mesh);
    g.rabbitN = makeRabbit(); N.add(g.rabbitN.group);
    g.snakeN = makeSnake(); N.add(g.snakeN.group);

    // ---- B: the burrow, warm
    const B = g.B = new THREE.Group(); B.position.x = ZB; scene.add(B);
    const earth = mat(0x7a4f35, { roughness: 1 }), wood = mat(0xb8793f, { roughness: .7 });
    B.add(mesh(new THREE.PlaneGeometry(20, 12), earth, { pos: [0, 6, -2.6], shadow: false }));
    B.add(mesh(new THREE.PlaneGeometry(20, 14), wood, { pos: [0, .01, 0], rot: [-Math.PI / 2, 0, 0], shadow: false }));
    for (let i = -6; i <= 6; i++) B.add(mesh(new THREE.BoxGeometry(.03, .012, 14), mat(0x8f5a2c), { pos: [i * .9, .02, 0], shadow: false }));
    B.add(mesh(new THREE.CircleGeometry(1.5, 40), mat(0xc94f4f, { roughness: 1 }), { pos: [.2, .03, .9], rot: [-Math.PI / 2, 0, 0], shadow: false }));    // a rug
    B.add(mesh(new THREE.RingGeometry(1.15, 1.3, 40), mat(0xf2c14e, { roughness: 1 }), { pos: [.2, .035, .9], rot: [-Math.PI / 2, 0, 0], shadow: false }));
    // the fireplace
    const stone = mat(0x8d8f98, { roughness: .9 }), fp = new THREE.Group(); fp.position.set(-1.9, 0, -2.2); B.add(fp);
    fp.add(mesh(new THREE.BoxGeometry(2.2, 2.3, .7), stone, { pos: [0, 1.15, 0] }), mesh(new THREE.BoxGeometry(2.5, .16, .9), mat(0x6b4a33, { roughness: .8 }), { pos: [0, 2.36, .05] }), mesh(new THREE.BoxGeometry(1.3, 1.25, .5), mat(0x191312, { roughness: 1 }), { pos: [0, .68, .15] }));
    for (let i = 0; i < 3; i++) fp.add(mesh(new THREE.CylinderGeometry(.09, .09, 1.0, 10), mat(0x5a3d2b), { pos: [0, .16 + (i % 2) * .08, .42], rot: [0, i * .5 - .5, Math.PI / 2] }));
    g.flames = Array.from({ length: 9 }, (_, i) => { const m = mesh(new THREE.ConeGeometry(.16, .6, 12), new THREE.MeshBasicMaterial({ color: [0xffb03a, 0xff7a2e, 0xffe07a][i % 3], transparent: true, opacity: .92 }), { shadow: false, receive: false }); fp.add(m); return m; });
    g.fire = new THREE.PointLight(0xff9a3c, 14, 9, 1.6); g.fire.position.set(-1.9, .9, -1.4); B.add(g.fire);
    // a round window with the night outside, a shelf with jars
    const win = new THREE.Group(); win.position.set(1.7, 2.5, -2.55); B.add(win);
    win.add(mesh(new THREE.CircleGeometry(.75, 40), new THREE.MeshBasicMaterial({ color: 0x27306a }), { shadow: false }), mesh(new THREE.TorusGeometry(.75, .09, 10, 40), wood, { shadow: false }), mesh(new THREE.BoxGeometry(1.5, .07, .05), wood, { shadow: false }), mesh(new THREE.BoxGeometry(.07, 1.5, .05), wood, { shadow: false }),
      mesh(new THREE.CircleGeometry(.2, 24), new THREE.MeshBasicMaterial({ color: 0xfff6d8 }), { pos: [.3, .3, .005], shadow: false }));
    // the bed: a basket of straw with a blanket
    const bed = g.bed = new THREE.Group(); bed.position.set(.75, 0, .1); B.add(bed);
    bed.add(mesh(new THREE.CylinderGeometry(1.0, .85, .42, 36), mat(0xd9a441, { roughness: .9 }), { pos: [0, .21, 0] }), mesh(new THREE.TorusGeometry(1.0, .09, 10, 36), mat(0xc48a2c, { roughness: .9 }), { pos: [0, .42, 0], rot: [Math.PI / 2, 0, 0] }),
      mesh(new THREE.CylinderGeometry(.9, .9, .06, 36), mat(0xf0d58a, { roughness: 1 }), { pos: [0, .43, 0], shadow: false }));
    g.blanket = mesh(new THREE.SphereGeometry(.78, 36, 20, 0, Math.PI * 2, 0, Math.PI / 2), mat(0x4f7fd6, { roughness: 1 }), { pos: [.05, .44, .12] }); g.blanket.scale.set(1, .38, .8); bed.add(g.blanket);
    g.rabbitB = makeRabbit(); B.add(g.rabbitB.group);
    g.snakeB = makeSnake(); B.add(g.snakeB.group);
    g.bowl = mesh(new THREE.CylinderGeometry(.22, .15, .14, 24), mat(0xf5f7fb, { roughness: .3 }), { pos: [-.25, .1, 1.3] }); B.add(g.bowl);

    S.setShots([
      { t: 0, pos: [ZN + .6, 2.9, 9.4], look: [ZN, .75, 0], cut: true, push: .05, up: 200 },
      { t: L(4), pos: [ZB + .5, 3.4, 9.6], look: [ZB + .1, .9, 0], cut: true, push: .05, up: 200 },
    ]);
  },

  update(S, t) {
    const g = this.g, night = t < S.L(4), V = (x, y, z) => new THREE.Vector3(x, y, z);
    g.N.visible = night; g.B.visible = !night;
    const zone = night ? ZN : ZB;
    S.key.position.set(zone - 4, 8, 5); S.key.target.position.set(zone, .6, 0);
    S.key.color.set(night ? 0xbfd0ff : 0xffd9a8); S.key.intensity = night ? 1.7 : 1.3; S.fill.intensity = night ? .9 : .35; S.rim.intensity = night ? 1.4 : .5;
    S.scene.environmentIntensity = night ? .35 : .3;
    if (night) {
      g.flakes.fly(t, (i, r, tt, o) => { const u = (tt * (.08 + r[3] * .08) + r[0]) % 1; o.pos.set((r[1] - .5) * 9 + Math.sin(tt * .8 + i) * .2, 6.5 - u * 6.8, (r[2] - .5) * 8 - 1); o.s = .6 + r[3] * 1.2; });
      const rb = g.rabbitN; rb.group.position.set(-.75, 0, .1); rb.group.rotation.y = .5; rb.look(.9, -.9); rb.sad(.55); rb.blink(Math.sin(t * 1.3) > .97 ? 1 : 0); rb.head.rotation.set(.22, .1, 0); rb.arms[1].rotation.set(-.9, 0, .5);
      g.snakeN.pose(u => V(-.55 + u * 1.25 + Math.sin(u * 7) * .14, .1 + Math.sin(u * 3.1) * .015, 1.15 + Math.sin(u * 5.2 + 1) * .22), { pale: .5, lidK: .85 });
    } else {
      g.flames.forEach((m, i) => { m.position.set((i - 4) * .1, .55 + Math.sin(t * 9 + i * 2) * .05, .3); m.scale.set(1, .7 + .45 * Math.abs(Math.sin(t * 7 + i * 1.3)), 1); });
      g.fire.intensity = 13 + Math.sin(t * 11) * 2 + Math.sin(t * 17) * 1.2;
      const rb = g.rabbitB; rb.group.position.set(-.8, 0, .9); rb.group.rotation.y = .8; rb.look(.8, -.3); rb.sad(0); rb.blink(Math.sin(t * 1.3) > .97 ? 1 : 0); rb.head.rotation.set(.1, .1, 0); rb.arms[1].rotation.set(-1.1, 0, .4);
      const c = V(.75, .5, .1);                                                                   // the snake coiled in the bed, head on the rim, looking at her
      g.snakeB.pose(u => { const a = u * Math.PI * 3.2, rad = .62 - u * .32; return u < .86 ? V(c.x + Math.cos(a) * rad, .52 + u * .16, c.z + Math.sin(a) * rad * .8) : V(c.x - .25 - (u - .86) * 2.2, .66 + Math.sin((u - .86) / .14 * 1.4) * .32, c.z + .45 + (u - .86) * 1.6); }, { tongueOut: (Math.sin(t * 5) > .6) ? 1 : 0 });
    }
  },
};
