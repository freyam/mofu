// The planet of Mofu: seven lands on one small ball, and a moon for everybody who was drawn with /mofu draw.
// It is painted by hand into a small canvas, pixel by pixel, and the browser makes it large. The eye never moves up or down,
// so what each pixel of the ball sees is worked out once: a row of the ground, a place in it, and the light. Turning the ball
// is then only another place in the row.
function makePlanet(canvas, media, onPick) {
  const R = 130, FAR = 455, TILT = (20 * Math.PI) / 180, STAND = 40, STEP = 360 / 7, HERO = 5, RAD = Math.PI / 180;
  const g = canvas.getContext("2d"), CT = Math.cos(TILT), ST = Math.sin(TILT);
  const still = matchMedia("(prefers-reduced-motion: reduce)");
  let W = 0, H = 0, L = 0, B = 0, ball = null, air = null;
  let ground = null, things = null, info = null, cast = [], chosen = null, isAway = false;
  let lon = 0, goal = 0, speed = 0, held = null, focus = 0, last = 0, started = 0, greeted = 0, asked = 0;
  const strips = new Map(), hits = [];

  // ---- where a place of the ball is on the canvas
  const eye = { cx: 0, cy: 0, f: 0 };
  function see(l, lat, high = 0, at = lon) {
    const a = (l - at) * RAD, b = lat * RAD, r = R + high;
    const x = r * Math.cos(b) * Math.sin(a), y0 = r * Math.sin(b), z0 = r * Math.cos(b) * Math.cos(a);
    const y = y0 * CT + z0 * ST, z = z0 * CT - y0 * ST, s = eye.f / (FAR - z);
    return { x: eye.cx + x * s, y: eye.cy - y * s, z, s, lean: Math.atan2(x, y + 0.55 * R), front: (z * FAR - r * r) / r / Math.hypot(x, y, FAR - z), lit: (x * -0.46 + y * 0.62 + z * 0.64) / R };
  }

  // ---- once for each size of the canvas
  function measure() {
    const box = canvas.getBoundingClientRect(), dots = box.width * devicePixelRatio;
    if (!dots) return false;
    const k = Math.max(1, Math.round(dots / 250)), w = Math.max(200, Math.round(dots / k)), h = Math.round(w * box.height / box.width);
    if (w === W && h === H) return true;
    W = canvas.width = w; H = canvas.height = h;
    const feet = Math.round(H * 0.52), b = STAND * RAD, z = R * Math.cos(b) * CT - R * Math.sin(b) * ST, y = R * Math.sin(b) * CT + R * Math.cos(b) * ST;
    eye.f = FAR - z; eye.cy = feet + (eye.f * y) / (FAR - z);
    // The planet has a picture of its own, L x B, and all of it is in there: it can go away.
    L = Math.max(W, 350); B = Math.round(eye.cy + 165); eye.cx = L / 2;
    const n = L * B, row = new Int16Array(n).fill(-1), place = new Int16Array(n), tone = new Uint8Array(n), haze = new Uint8Array(n);
    const sky = g.createImageData(W, H), ring = g.createImageData(L, B), BAYER = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5];
    let seed = 7;
    const dice = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
    for (let i = 0, j = 0; j < B; j++) {
      for (let c = 0; c < L; c++, i++) {
        const u = (c + 0.5 - eye.cx) / eye.f, v = (eye.cy - j - 0.5) / eye.f, a = u * u + v * v + 1, inside = FAR * FAR - a * (FAR * FAR - R * R), d = BAYER[(j % 4) * 4 + (c % 4)] / 16 - 0.47;
        if (inside > 0) {
          const s = (FAR - Math.sqrt(inside)) / a, x = (u * s) / R, yy = (v * s) / R, zz = (FAR - s) / R;
          const up = yy * CT - zz * ST, front = zz * CT + yy * ST, lit = x * -0.46 + yy * 0.62 + zz * 0.64 + d * 0.13;
          row[i] = Math.min(359, Math.floor((90 - Math.asin(Math.max(-1, Math.min(1, up))) / RAD) * 2));
          place[i] = Math.round((Math.atan2(x, front) / RAD) * 2);
          tone[i] = lit > 0.8 ? 141 : lit > 0.5 ? 128 : lit > 0.24 ? 108 : lit > 0 ? 86 : 66;
          const rim = 1 - (zz * FAR - R) / Math.hypot(x * R, yy * R, FAR - zz * R);
          haze[i] = Math.max(0, Math.min(1, (rim - 0.72 + d * 0.1) / 0.28)) * 130;
        } else {
          const near = Math.sqrt(FAR * FAR * (1 - 1 / a)) - R + d * 6, k = near < 4 ? 0.9 : near < 14 ? 0.62 : near < 30 ? 0.34 : near < 46 ? 0.14 : 0, top = near < 4 ? [214, 238, 250] : near < 14 ? [126, 192, 236] : [70, 128, 205];
          for (let q = 0; q < 3; q++) ring.data[i * 4 + q] = top[q];
          ring.data[i * 4 + 3] = k * 255;
        }
      }
    }
    for (let i = 0; i < W * H; i++) { const k = Math.floor(i / W) / H; sky.data.set([11 + k * 14, 16 + k * 18, 41 + k * 38, 255], i * 4); }
    const back = document.createElement("canvas"); back.width = W; back.height = H;
    const bg = back.getContext("2d"); bg.putImageData(sky, 0, 0);
    for (let i = 0; i < (W * H) / 700; i++) {
      const x = Math.floor(dice() * W), y = Math.floor(dice() * H * 0.6), big = dice() > 0.85;
      bg.fillStyle = ["#fff4dc", "#8fa2d8", "#4a5a94"][Math.floor(dice() * 3)];
      bg.fillRect(x, y, 1, 1);
      if (big) { bg.fillRect(x - 1, y, 3, 1); bg.fillRect(x, y - 1, 1, 3); }
    }
    const front = document.createElement("canvas"); front.width = L; front.height = B;
    ball = { row, place, tone, haze, canvas: front, g: front.getContext("2d"), data: g.createImageData(L, B) };
    air = back;
    const halo = document.createElement("canvas"); halo.width = L; halo.height = B; halo.getContext("2d").putImageData(ring, 0, 0);
    ball.halo = halo;
    return true;
  }

  // ---- the ball, with the land that is in front now
  function paintBall(t, rows) {
    const { row, place, tone, haze, data } = ball, out = data.data, turn = Math.round(lon * 2) + 7200, slow = Math.floor(t * 5);
    for (let i = 0, n = Math.min(row.length, rows * L); i < n; i++) {
      const r = row[i];
      if (r < 0) continue;
      const c = (turn + place[i]) % 720, at = (r * 720 + c) * 4, o = i * 4;
      let k = tone[i];
      // water has an even red. Small lines go over it, and now and then one of them shines.
      if (!(ground[at] & 1) && r % 3 === 0) {
        const w = (c + ((r * 37) % 41) + (slow >> (r % 2))) % 41;
        if (w < 5) k = Math.min(168, k + 26);
        else if (w > 20 && w < 25) k -= 12;
      }
      const m = haze[i];
      out[o] = ((ground[at] * k) >> 7) + ((143 - ((ground[at] * k) >> 7)) * m >> 8);
      out[o + 1] = ((ground[at + 1] * k) >> 7) + ((202 - ((ground[at + 1] * k) >> 7)) * m >> 8);
      out[o + 2] = ((ground[at + 2] * k) >> 7) + ((240 - ((ground[at + 2] * k) >> 7)) * m >> 8);
      out[o + 3] = 255;
    }
    ball.g.putImageData(data, 0, 0);
  }

  // ---- flat drawings that stand on something
  function stamp(c, img, sx, sy, w, h, ax, ay, x, y, s, lean, flip) {
    c.setTransform(Math.cos(lean) * s * (flip ? -1 : 1), Math.sin(lean) * s * (flip ? -1 : 1), -Math.sin(lean) * s, Math.cos(lean) * s, x, y);
    c.drawImage(img, sx, sy, w, h, -ax - 0.5, -ay - 1, w, h);
    c.setTransform(1, 0, 0, 1, 0, 0);
  }
  function shadow(c, x, y, rx, ry) {
    c.fillStyle = "rgba(10,14,40,.26)";
    c.beginPath(); c.ellipse(x, y, rx, Math.max(1, ry), 0, 0, 7); c.fill();
  }
  // Somebody's picture at this moment. Who has just been picked says hello, and is glad for a while.
  function pose(c, t) {
    const own = strips.get(c.id);
    if (!own) return null;
    const v = t - greeted, long = (n) => (own[n] ? own[n].frames / own[n].fps : 0);
    let name = "idle", at = t + c.id.length;
    if (c.id === chosen && v >= 0 && v < long("greet")) [name, at] = ["greet", v];
    else if (c.id === chosen && v >= 0 && v < long("greet") + 4 && own.glad) [name, at] = ["glad", v];
    const k = own[name] || own.idle;
    if (!k || !k.img.complete || !k.img.naturalWidth) return null;
    return { ...k, x: (still.matches ? 0 : Math.floor(at * k.fps) % k.frames) * k.w };
  }

  // ---- a moon: a small ball in the colours of its own world
  function moonOf(c) {
    if (c.moon) return c.moon;
    const r = 74, n = 2 * r + 2, m = document.createElement("canvas"); m.width = m.height = n;
    const q = m.getContext("2d"), d = q.createImageData(n, n), cols = c.ground || [[120, 128, 170], [150, 158, 200], [186, 194, 228]];
    let seed = [...c.id].reduce((a, ch) => a * 31 + ch.charCodeAt(0), 7) % 2147483647;
    const dice = () => (seed = (seed * 16807) % 2147483647) / 2147483647, spots = Array.from({ length: 26 }, () => [dice() * 2 - 1, dice() * 2 - 1, 0.05 + dice() * 0.16, dice() > 0.5 ? 2 : 0]);
    for (let y = 0; y < n; y++) {
      for (let x = 0; x < n; x++) {
        const u = (x - r - 0.5) / r, v = (r + 0.5 - y) / r, e = u * u + v * v;
        if (e > 1) continue;
        const z = Math.sqrt(1 - e), lit = u * -0.46 + v * 0.62 + z * 0.64 + (((x * 7 + y * 13) % 16) / 16 - 0.5) * 0.12, px = u / (0.55 + z * 0.45), py = v / (0.55 + z * 0.45);
        let col = cols[1];
        for (const [a, b, w, i] of spots) if ((px - a) ** 2 + ((py - b) * 1.5) ** 2 < w * w) col = cols[i];
        const k = lit > 0.8 ? 1.1 : lit > 0.45 ? 1 : lit > 0.15 ? 0.82 : lit > -0.15 ? 0.64 : 0.5, i = (y * n + x) * 4, h = Math.max(0, 0.35 - z) * 1.3;
        for (let j = 0; j < 3; j++) d.data[i + j] = col[j] * k * (1 - h) + [143, 202, 240][j] * h;
        d.data[i + 3] = 255;
      }
    }
    q.putImageData(d, 0, 0);
    return (c.moon = m);
  }
  function drawMoon(c, x, y, r, t, isNear) {
    g.imageSmoothingEnabled = !isNear;
    if (c.isDraft) { // it is only a line until it is done
      g.strokeStyle = "#ffd35c"; g.setLineDash([4, 3]); g.lineDashOffset = -t * 6; g.beginPath(); g.arc(x, y, r, 0, 7); g.stroke(); g.setLineDash([]);
    } else g.drawImage(moonOf(c), x - r, y - r, 2 * r, 2 * r);
    g.imageSmoothingEnabled = false;
    const k = r / 74, feet = y - r * 0.9;
    for (const p of isNear ? c.props || [] : (c.props || []).slice(0, 1)) if (p.img.complete && p.img.naturalWidth) stamp(g, p.img, 0, 0, p.w, p.h, p.ax, p.ay, x + p.at * k, y - Math.sqrt(Math.max(0, r * r - (p.at * k) ** 2)) + 2 * k, k * p.size, (p.at / 74) * 0.8, false);
    const a = pose(c, t), s = isNear ? 1 : Math.max(0.42, k * 1.5);
    if (a) { if (isNear) shadow(g, x, feet + 2, 20, 4); stamp(g, a.img, a.x, 0, a.w, a.h, a.ax, a.ay, x, feet + (isNear ? 3 : 1), s, 0, false); }
    hits.push({ id: c.id, x, y: y - r * 0.5, r: Math.max(16, r * (isNear ? 1 : 1.7)) });
  }

  // ---- one picture
  function paint(now) {
    if (!ground || !things || !info || !measure()) return;
    const t = now / 1000, seven = info.lands.map((id) => cast.find((c) => c.id === id)), own = cast.filter((c) => c.isOwn), mine = own.find((c) => c.id === chosen);
    hits.length = 0;
    g.setTransform(1, 0, 0, 1, 0, 0); g.imageSmoothingEnabled = false; g.globalAlpha = 1;
    g.drawImage(air, 0, 0);
    // the others go round. Who is behind the planet comes first.
    const orbit = own.filter((c) => c !== mine || focus < 0.5).slice(-6).map((c, i, all) => {
      const a = (i / all.length) * 6.283 + t * 0.16 + 0.9, z = Math.sin(a);
      return { c, z, x: W / 2 + Math.cos(a) * (W / 2 - 24), y: H * 0.235 + z * H * 0.055, r: 12 + z * 2.5 };
    });
    const e = focus * focus * (3 - 2 * focus);
    for (const o of orbit) if (o.z < 0) drawMoon(o.c, o.x, o.y, o.r, t, false);
    const world = (paint.layer ||= document.createElement("canvas")), c = world.getContext("2d");
    if (world.width !== L || world.height !== B) { world.width = L; world.height = B; }
    c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, L, B); c.imageSmoothingEnabled = false;
    c.drawImage(ball.halo, 0, 0);
    paintBall(t, e > 0 ? B : H); // what is under the edge needs no work
    const seen = [];
    for (const [l, lat, i, ax, ay, size] of info.things) { const p = see(l, lat); if (p.z > -0.62 * R) seen.push({ p, size, at: info.at[i], ax, ay }); }
    seven.forEach((c, k) => { if (!c) return; const p = see(k * STEP + HERO, STAND), a = pose(c, t); if (a && p.z > -0.62 * R) seen.push({ p, size: 1, hero: c, a, flip: false }); });
    info.clouds.forEach((at, i) => { for (const [l, lat] of [[20 + i * 117, 62], [75 + i * 121, 8 - i * 9]]) { const p = see(l + t * 1.1, lat, lat > 20 ? 62 : 22); if (p.z > -0.5 * R) seen.push({ p, size: lat > 20 ? 0.8 : 0.7, at, ax: at[2] / 2, ay: at[3] / 2, isCloud: true, front: see(l + t * 1.1, lat).front }); } });
    seen.sort((a, b) => a.p.z - b.p.z);
    const one = (q) => (q.hero ? stamp(c, q.a.img, q.a.x, 0, q.a.w, q.a.h, q.a.ax, q.a.ay, q.p.x, q.p.y, q.p.s, q.p.lean, false) : stamp(c, things, ...q.at, q.ax, q.ay, q.p.x, q.p.y, q.p.s * q.size, q.p.lean, false));
    const hidden = (q) => (q.isCloud ? q.front : q.p.front) <= 0.02;
    seen.filter(hidden).forEach(one);
    c.drawImage(ball.canvas, 0, 0);
    for (const q of seen) if (!hidden(q) && !q.isCloud) shadow(c, q.p.x + 2, q.p.y + 1, (q.hero ? 20 : q.at[2] * 0.42) * q.p.s * q.size, (q.hero ? 20 : q.at[2] * 0.42) * q.p.s * q.size * 0.4 * Math.max(0.3, q.p.front));
    for (const q of seen) {
      if (hidden(q)) continue;
      one(q);
      if (q.hero && !e) hits.push({ id: q.hero.id, x: q.p.x - (L - W) / 2, y: q.p.y - 22 * q.p.s, r: 24 * q.p.s });
      // the cursor of Mofu is over the one who is chosen
      if (q.hero && q.hero.id === chosen) mark(c, q.p.x + Math.sin(q.p.lean) * 58, q.p.y - Math.cos(q.p.lean) * 58 * q.p.s, t);
    }
    // the planet goes back when a moon comes near
    const small = 1 - 0.64 * e, mx = W / 2 + W * 0.26 * e, my = eye.cy + (H * 0.27 - eye.cy) * e;
    g.imageSmoothingEnabled = e > 0;
    g.drawImage(world, Math.round(mx - (L / 2) * small), Math.round(my - eye.cy * small), L * small, B * small);
    g.imageSmoothingEnabled = false;
    for (const o of orbit) if (o.z >= 0) drawMoon(o.c, o.x, o.y, o.r, t, false);
    if (mine && e > 0) {
      const r = 14 + 60 * e, x = W / 2 - W * 0.02 * e, y = H * (0.3 + 0.56 * e);
      drawMoon(mine, x, y, r, t, e > 0.6);
      if (e > 0.9) mark(g, x, y - r * 0.9 - 60, t);
    }
  }
  function mark(c, x, y, t) {
    const up = still.matches ? 0 : Math.round(Math.abs(Math.sin(t * 2.6)) * 3);
    c.fillStyle = "#3b3340"; c.fillRect(Math.round(x) - 3, Math.round(y) - 7 - up, 6, 13);
    c.fillStyle = "#ffc94a"; c.fillRect(Math.round(x) - 2, Math.round(y) - 6 - up, 4, 11);
  }

  // ---- time. It moves only while somebody can see it, and 30 times a second is enough.
  function tick(now) {
    requestAnimationFrame(tick);
    // Fast while it turns, and else as fast as the animals move.
    if (document.hidden || now - last < (isTurning ? 31 : 62)) return;
    const dt = Math.min(0.1, (now - last) / 1000); last = now;
    const isMine = cast.some((c) => c.isOwn && c.id === chosen);
    if (still.matches) { focus = isMine ? 1 : 0; lon = goal; if (asked === 0) return; asked = 0; return paint(0); }
    focus = Math.max(0, Math.min(1, focus + (isMine ? dt : -dt) * 1.7));
    if (!held) {
      if (Math.abs(speed) > 4) { lon += speed * dt; speed *= Math.exp(-dt * 2.4); goal = lon; idle = now; }
      else if (now - idle > 6000 || goal !== lon) {
        if (now - idle > 6000) goal = home();
        const d = ((((goal - lon) % 360) + 540) % 360) - 180;
        lon += d * Math.min(1, dt * 3.4);
      }
    }
    isTurning = Boolean(held) || Math.abs(speed) > 4 || Math.abs((((goal - lon) % 360) + 540) % 360 - 180) > 1.5 || (focus > 0 && focus < 1);
    paint(now);
  }
  let isTurning = true, idle = -1e9;
  // The land of the chosen one, and a slow look to the left and to the right.
  const home = () => { const i = info ? info.lands.indexOf(chosen) : -1; return (i < 0 ? lon + 4 : i * STEP + 2) + Math.sin(last / 4200) * 3.5; };

  // ---- hands
  const where = (e) => { const b = canvas.getBoundingClientRect(); return [((e.clientX - b.left) / b.width) * W, ((e.clientY - b.top) / b.height) * H]; };
  function hit(e) {
    const [x, y] = where(e);
    for (const h of [...hits].reverse()) if ((x - h.x) ** 2 + (y - h.y) ** 2 < h.r * h.r) return h.id;
    if (!ball || !info || focus) return null;
    const at = Math.floor(y) * L + Math.floor(x + (L - W) / 2), i = ball.row[at] ?? -1;
    if (i >= 0 && i < 170) return info.lands[Math.round(((((lon + ball.place[at] / 2) % 360) + 360) % 360) / STEP) % 7];
    return null;
  }
  canvas.addEventListener("pointerdown", (e) => { held = { x: e.clientX, from: lon, at: performance.now(), moved: 0 }; speed = 0; canvas.setPointerCapture(e.pointerId); });
  canvas.addEventListener("pointermove", (e) => {
    if (!held) { canvas.style.cursor = hit(e) ? "pointer" : "grab"; return; }
    const d = e.clientX - held.x, next = held.from - (d / canvas.clientWidth) * 150;
    held.moved = Math.max(held.moved, Math.abs(d));
    if (held.moved < 5) return;
    canvas.style.cursor = "grabbing";
    const now = performance.now();
    speed = 0.6 * speed + (0.4 * (next - lon)) / Math.max(0.008, (now - held.at) / 1000); held.at = now; lon = goal = next; idle = now; asked = 1;
  });
  const let_go = (e) => { if (!held) return; const was = held; held = null; idle = performance.now(); if (was.moved < 5) { speed = 0; const id = hit(e); if (id) onPick(id); } else speed = Math.max(-260, Math.min(260, speed)); };
  canvas.addEventListener("pointerup", let_go);
  canvas.addEventListener("pointercancel", () => (held = null));
  addEventListener("resize", () => (asked = 1));

  // ---- what it needs
  const load = (src) => { const i = new Image(); i.src = src; return i; };
  function strip(c) {
    if (strips.has(c.id) || !c.clips) return;
    strips.set(c.id, Object.fromEntries(Object.entries(c.clips).map(([n, k]) => [n, { ...k, img: load(k.src) }])));
  }
  // The colour that is there the most, a darker one and a lighter one.
  function tones(img) {
    const c = document.createElement("canvas"); c.width = img.naturalWidth; c.height = img.naturalHeight;
    const q = c.getContext("2d"); q.drawImage(img, 0, 0);
    const d = q.getImageData(0, 0, c.width, c.height).data, n = new Map();
    for (let i = 0; i < d.length; i += 4) if (d[i + 3]) { const k = (d[i] << 16) | (d[i + 1] << 8) | d[i + 2]; n.set(k, (n.get(k) || 0) + 1); }
    const [most] = [...n].sort((a, b) => b[1] - a[1])[0] || [0x8c96c8], rgb = [most >> 16, (most >> 8) & 255, most & 255];
    return [rgb.map((v) => v * 0.8), rgb, rgb.map((v) => Math.min(255, v * 1.1 + 16))];
  }
  const groundImg = load(media + "planet-ground.png"), thingsImg = load(media + "planet-things.png");
  groundImg.onload = () => { const c = document.createElement("canvas"); c.width = 720; c.height = 360; const q = c.getContext("2d", { willReadFrequently: true }); q.drawImage(groundImg, 0, 0); ground = q.getImageData(0, 0, 720, 360).data; asked = 1; };
  thingsImg.onload = () => { things = thingsImg; asked = 1; };
  requestAnimationFrame(tick);

  return {
    // who there is
    people(list, map) {
      info = map;
      for (const c of list) {
        const had = cast.find((o) => o.id === c.id);
        if (had && had.film !== c.film) strips.delete(c.id);
        else if (had) { c.moon = had.moon; c.props = had.props; c.ground = had.ground; }
        if (c.isOwn && c.field && !c.ground) { const f = load(c.field); f.onload = () => { c.ground = tones(f); c.moon = null; asked = 1; }; }
        if (c.isOwn && !c.props) c.props = (c.stand || []).map((p) => ({ ...p, img: load(p.src) }));
        strip(c);
      }
      cast = list; asked = 1;
    },
    // who is above the prompt
    choose(id) {
      if (id === chosen) return;
      const isFirst = chosen === null;
      chosen = id; idle = -1e9; speed = 0; greeted = (performance.now() / 1000) + (isFirst ? 0.2 : 0.7); asked = 1;
      if (isFirst || still.matches) lon = goal = home();
    },
    sleep(isOff) { isAway = isOff; canvas.style.filter = isAway ? "grayscale(1) brightness(.6)" : ""; asked = 1; },
  };
}
