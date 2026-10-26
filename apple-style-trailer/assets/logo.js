// 暮色湖畔 logo：一枚“应用图标”（暮色天空、粉色雪山、湖面倒影、一盏孔明灯）+ 字标。
// DuskLogo.draw(ctx, layout, cx, cy, scale, {dark, p})
//   layout 'A' 图标在左、字在右；'B' 图标在上、字在下；'C' 圆形徽记在左
//   p 0..1 入场进度（图标先出、字随后模糊淡入），默认 1
window.DuskLogo = (() => {
  const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
  const outCubic = x => 1 - Math.pow(1 - clamp(x), 3);

  function icon(ctx, x, y, S, shape = 'squircle') {
    ctx.save();
    ctx.beginPath();
    if (shape === 'circle') ctx.arc(x + S / 2, y + S / 2, S / 2, 0, Math.PI * 2);
    else ctx.roundRect(x, y, S, S, S * 0.225);
    ctx.save(); ctx.shadowColor = 'rgba(20,20,60,0.28)'; ctx.shadowBlur = S * 0.16; ctx.shadowOffsetY = S * 0.06; ctx.fillStyle = '#1e2259'; ctx.fill(); ctx.restore();
    ctx.clip();
    const H = y + S * 0.62;                                        // horizon
    const sky = ctx.createLinearGradient(0, y, 0, H);
    sky.addColorStop(0, '#1b1f55'); sky.addColorStop(0.55, '#5a4a8e'); sky.addColorStop(1, '#ec9d8e');
    ctx.fillStyle = sky; ctx.fillRect(x, y, S, H - y);
    ctx.fillStyle = 'rgba(255,255,255,0.85)';
    for (const [u, v, r] of [[0.18, 0.14, 0.012], [0.3, 0.27, 0.008], [0.78, 0.12, 0.01], [0.88, 0.3, 0.007], [0.62, 0.08, 0.007], [0.45, 0.16, 0.006]]) {
      ctx.beginPath(); ctx.arc(x + u * S, y + v * S, r * S, 0, 7); ctx.fill();
    }
    // mountain: shaded right face, lit left face
    const pk = [x + 0.6 * S, y + 0.2 * S], bl = [x + 0.08 * S, H], br = [x + 1.08 * S, H], mid = [x + 0.5 * S, H];
    ctx.fillStyle = '#8b84bd'; ctx.beginPath(); ctx.moveTo(...pk); ctx.lineTo(...br); ctx.lineTo(...bl); ctx.closePath(); ctx.fill();
    const lit = ctx.createLinearGradient(0, pk[1], 0, H); lit.addColorStop(0, '#fbe3e2'); lit.addColorStop(1, '#e7a9b4');
    ctx.fillStyle = lit; ctx.beginPath(); ctx.moveTo(...pk); ctx.lineTo(...mid); ctx.lineTo(...bl); ctx.closePath(); ctx.fill();
    // tree line: slim pines of varied height on a low bank
    ctx.fillStyle = '#22275c';
    ctx.fillRect(x, H - 0.022 * S, S, 0.03 * S);
    for (let i = 0; i < 22; i++) {
      const r1 = Math.abs(Math.sin(i * 12.9898) * 43758.5453) % 1, r2 = Math.abs(Math.sin(i * 78.233) * 12345.678) % 1;
      const u = x + (i / 21 + (r1 - 0.5) * 0.03) * S, h = (0.05 + 0.08 * r2) * S * (i < 6 || i > 15 ? 1.15 : 0.75), w = 0.045 * S;
      ctx.beginPath(); ctx.moveTo(u - w / 2, H); ctx.lineTo(u, H - h); ctx.lineTo(u + w / 2, H); ctx.closePath(); ctx.fill();
    }
    // lake
    const lake = ctx.createLinearGradient(0, H, 0, y + S); lake.addColorStop(0, '#3a3d7c'); lake.addColorStop(1, '#151838');
    ctx.fillStyle = lake; ctx.fillRect(x, H, S, y + S - H);
    ctx.save(); ctx.globalAlpha = 0.28; ctx.fillStyle = '#e7a9b4';
    ctx.beginPath(); ctx.moveTo(pk[0], H + (H - pk[1]) * 0.55); ctx.lineTo(mid[0], H); ctx.lineTo(bl[0], H); ctx.closePath(); ctx.fill(); ctx.restore();
    ctx.fillStyle = 'rgba(255,255,255,0.18)'; ctx.fillRect(x + 0.2 * S, H + 0.08 * S, 0.22 * S, 0.012 * S); ctx.fillRect(x + 0.55 * S, H + 0.16 * S, 0.16 * S, 0.01 * S);
    // lantern + its glow + reflection
    const lx = x + 0.22 * S, ly = y + 0.36 * S, lw = 0.085 * S, lh = 0.11 * S;
    const g = ctx.createRadialGradient(lx, ly, 0, lx, ly, 0.2 * S); g.addColorStop(0, 'rgba(255,190,110,0.55)'); g.addColorStop(1, 'rgba(255,170,90,0)');
    ctx.fillStyle = g; ctx.fillRect(lx - 0.2 * S, ly - 0.2 * S, 0.4 * S, 0.4 * S);
    const lg = ctx.createLinearGradient(0, ly - lh / 2, 0, ly + lh / 2); lg.addColorStop(0, '#ffe2a0'); lg.addColorStop(1, '#ff8d3f');
    ctx.fillStyle = lg; ctx.beginPath();
    ctx.moveTo(lx - lw / 2, ly - lh / 2); ctx.lineTo(lx + lw / 2, ly - lh / 2); ctx.lineTo(lx + lw * 0.36, ly + lh / 2); ctx.lineTo(lx - lw * 0.36, ly + lh / 2); ctx.closePath(); ctx.fill();
    const rg = ctx.createLinearGradient(0, H, 0, y + S * 0.95); rg.addColorStop(0, 'rgba(255,170,90,0.55)'); rg.addColorStop(1, 'rgba(255,170,90,0)');
    ctx.fillStyle = rg; ctx.fillRect(lx - 0.012 * S, H + 0.02 * S, 0.024 * S, 0.3 * S);
    ctx.restore();
    // hairline edge
    ctx.save(); ctx.beginPath();
    if (shape === 'circle') ctx.arc(x + S / 2, y + S / 2, S / 2 - 0.5, 0, Math.PI * 2); else ctx.roundRect(x + 0.5, y + 0.5, S - 1, S - 1, S * 0.225);
    ctx.strokeStyle = 'rgba(255,255,255,0.14)'; ctx.lineWidth = 1; ctx.stroke(); ctx.restore();
  }

  function text(ctx, s, x, y, px, wt, color, ls, align, al, blur) {
    ctx.save(); ctx.globalAlpha *= al; ctx.fillStyle = color; ctx.font = `${wt} ${px}px NS`; ctx.letterSpacing = ls;
    ctx.textAlign = align; ctx.textBaseline = 'middle'; if (blur > 0.3) ctx.filter = `blur(${blur.toFixed(1)}px)`;
    ctx.fillText(s, x, y); ctx.restore();
  }

  function draw(ctx, layout, cx, cy, k = 1, o = {}) {
    const p = o.p == null ? 1 : o.p;
    const ink = o.dark ? '#f5f5f7' : '#1d1d1f', sub = o.dark ? '#a1a1a6' : '#6e6e73';
    const pi = outCubic(p / 0.6), pt = outCubic((p - 0.25) / 0.75);
    if (layout === 'B') {
      const S = 190 * k, sc = 0.9 + 0.1 * pi;
      ctx.save(); ctx.globalAlpha *= pi; ctx.translate(cx, cy - 95 * k); ctx.scale(sc, sc); icon(ctx, -S / 2, -S / 2, S); ctx.restore();
      text(ctx, '暮色湖畔', cx, cy + 70 * k + 14 * (1 - pt), 80 * k, 600, ink, '0.08em', 'center', pt, 12 * (1 - pt));
      text(ctx, 'Dusk Lake', cx, cy + 140 * k + 10 * (1 - pt), 30 * k, 500, sub, '0.06em', 'center', pt, 10 * (1 - pt));
      return;
    }
    const S = 150 * k, gap = 40 * k;
    ctx.save(); ctx.font = `600 ${96 * k}px NS`; ctx.letterSpacing = '0.08em'; const tw = ctx.measureText('暮色湖畔').width; ctx.restore();
    const x0 = cx - (S + gap + tw) / 2, sc = 0.9 + 0.1 * pi;
    ctx.save(); ctx.globalAlpha *= pi; ctx.translate(x0 + S / 2, cy); ctx.scale(sc, sc); icon(ctx, -S / 2, -S / 2, S, layout === 'C' ? 'circle' : 'squircle'); ctx.restore();
    const tx = x0 + S + gap;
    text(ctx, '暮色湖畔', tx, cy - 22 * k + 12 * (1 - pt), 96 * k, 600, ink, '0.08em', 'left', pt, 12 * (1 - pt));
    text(ctx, 'Dusk Lake', tx + 4 * k, cy + 52 * k + 10 * (1 - pt), 34 * k, 500, sub, '0.08em', 'left', pt, 10 * (1 - pt));
  }
  return {draw, icon};
})();
