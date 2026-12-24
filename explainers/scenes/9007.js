// 9007, the donkey in the well. The picture is rendered in Blender (explainers/blender/story9007.py); this scene only
// carries what must stay crisp: the captions and the handle. Render with --overlay <the Blender mp4> --fps 24.
export default {
  palette: { top: '#10173a', bottom: '#39407e', floor: 0xdde7f5, fog: [14, 40] },
  build(S) { S.setShots([{ t: 0, pos: [0, 2, 8], look: [0, 1, 0], fov: 30 }]); },
  update(S, t) {                                                       // the caption steps aside: up while the donkey sinks past it, down under his hooves
    const cap = document.querySelector('.cap'); if (!cap) return; const q = Math.min(1, Math.max(0, (t - 4.15) / .55)), u = q * q * (3 - 2 * q);
    cap.style.top = (t >= 3.92 && t < 5.14 ? 500 + 260 * u : t >= 45.95 && t < 50.96 ? 1448 : 1330) + 'px';
  },
};
