// Paste into the built-in browser's javascript_tool on a youtube.com/watch?v=<id> page
// (YouTube blocks eval via Trusted Types, so paste the whole thing each time).
// It seeks the <video> every `st` seconds (no download, normal playback page), measures visual cuts
// (frame difference on the real picture area, pillarbox bars cropped), and builds one contact-sheet
// canvas with a tile every `tile` seconds. Run it WITHOUT awaiting (javascript_tool times out at 45 s):
//   window.__R=null; window.__anat(); await new Promise(r=>setTimeout(r,40000)); window.__R||'running'
// then poll, and show the sheet with window.__show(0) + a screenshot at scale 0.5-0.6.
window.__anat = async (st = 0.25, tile = 1, mx = 180) => {
  const v = document.querySelector('video'); v.muted = true; v.pause();
  const W = v.videoWidth, H = v.videoHeight, du = Math.min(v.duration, mx);
  // crop pillarbox: if a 16:9 frame holds vertical content, keep the centre 9:16 strip
  const vertInWide = W > H; const cw = vertInWide ? Math.round(H * 9 / 16) : W; const cx = Math.round((W - cw) / 2);
  const s = document.createElement('canvas'); s.width = 36; s.height = Math.round(36 * H / cw);
  const x = s.getContext('2d', { willReadFrequently: true });
  const tw = 100, th = Math.round(100 * H / cw); const T = []; let p = null; const C = [];
  const sk = t => new Promise(r => { const d = () => { v.removeEventListener('seeked', d); r(); }; v.addEventListener('seeked', d); v.currentTime = t; setTimeout(r, 3000); });
  for (let t = 0; t < du; t += st) {
    await sk(t); await new Promise(r => setTimeout(r, 60));
    x.drawImage(v, cx, 0, cw, H, 0, 0, s.width, s.height);
    const q = x.getImageData(0, 0, s.width, s.height).data;
    if (p) { let z = 0; for (let i = 0; i < q.length; i += 4) z += Math.abs(q[i] - p[i]) + Math.abs(q[i + 1] - p[i + 1]) + Math.abs(q[i + 2] - p[i + 2]); if (z / (q.length / 4) / 3 > 38) C.push(+t.toFixed(2)); }
    p = q.slice();
    if (Math.abs(t / tile - Math.round(t / tile)) < 1e-6) { const c = document.createElement('canvas'); c.width = tw; c.height = th; c.getContext('2d').drawImage(v, cx, 0, cw, H, 0, 0, tw, th); T.push([t, c]); }
  }
  const S = []; const cols = 14, per = cols * 6;
  for (let k = 0; k < T.length; k += per) {
    const P = T.slice(k, k + per), R = Math.ceil(P.length / cols);
    const g = document.createElement('canvas'); g.width = cols * tw; g.height = R * (th + 14);
    const gx = g.getContext('2d'); gx.fillStyle = '#000'; gx.fillRect(0, 0, g.width, g.height);
    P.forEach(([t, c], i) => { const a = (i % cols) * tw, b = Math.floor(i / cols) * (th + 14); gx.drawImage(c, a, b + 14); gx.fillStyle = '#ff0'; gx.font = 'bold 12px sans-serif'; gx.fillText(t + 's', a + 3, b + 12); });
    S.push(g);
  }
  window.__S = S;
  window.__R = { W, H, uploadedAs: vertInWide ? '16:9 with vertical content (pillarbox) - NOT a Short' : (H > W ? '9:16' : '16:9'), dur: +v.duration.toFixed(1), cuts: C.length, cutsPerMin: +(C.length / (du / 60)).toFixed(1), cutsAt: C, sheets: S.length };
  return window.__R;
};
window.__show = i => { document.getElementById('__ov')?.remove(); window.scrollTo(0, 0); const o = document.createElement('div'); o.id = '__ov'; o.style.cssText = 'position:fixed;left:0;top:0;z-index:999999;background:#000'; const g = window.__S[i]; g.style.cssText = 'display:block;max-width:100vw'; o.appendChild(g); document.body.appendChild(o); return [g.width, g.height]; };
'anatomy loaded';
