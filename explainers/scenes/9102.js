// 9102, square root as chocolate. The picture is rendered in Blender (explainers/blender/story9102.py); this scene only
// carries what must stay crisp: the captions and the handle. Render with --overlay <the Blender mp4> --fps 24.
export default {
  palette: { top: '#10173a', bottom: '#39407e', floor: 0xdde7f5, fog: [14, 40] },
  build(S) { S.setShots([{ t: 0, pos: [0, 2, 8], look: [0, 1, 0], fov: 30 }]); },
  update() { const c = document.querySelector('.cap'); if (c) c.style.top = '1424px'; },   // under the chocolate, above Instagram's own line
};
