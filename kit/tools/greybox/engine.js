// greybox engine: runs in the page. A shot list spec (see SPEC.md) becomes a scene that is a pure function of the
// frame number: window.gb.renderFrame(f) poses everything for frame f, renders, and returns a JPEG data URL.
import * as THREE from './node_modules/three/build/three.module.js';
import { POSES } from './poses.js';

const DEG = Math.PI / 180;
const EASE = {
  linear: (t) => t,
  smooth: (t) => t * t * (3 - 2 * t),
  in: (t) => t * t,
  out: (t) => 1 - (1 - t) * (1 - t),
  inOut: (t) => (t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2),
  outExpo: (t) => (t >= 1 ? 1 : 1 - Math.pow(2, -10 * t)),
};
const lerp = (a, b, t) => a + (b - a) * t;

// ---------- keyframe tracks ----------
// A track is a list of keys {t, ...props}. Each numeric (or numeric array) prop is interpolated between the keys
// that set it; a key's "ease" names the curve INTO that key (default smooth). "pose" expands into joint values first.
function expandKey(k) {
  const out = { t: k.t, ease: k.ease || 'smooth' };
  if (k.pose) {
    const p = POSES[k.pose];
    if (!p) throw new Error(`unknown pose "${k.pose}" (see poses.js)`);
    Object.assign(out, p);
  }
  for (const [name, v] of Object.entries(k)) {
    if (name === 'pose' || name === 't' || name === 'ease') continue;
    if (name === 'joints') Object.assign(out, v);
    else out[name] = v;
  }
  return out;
}
function buildTrack(keys) {
  const ks = keys.map(expandKey).sort((a, b) => a.t - b.t);
  const props = {};
  for (const k of ks) for (const [n, v] of Object.entries(k)) {
    if (n === 't' || n === 'ease') continue;
    (props[n] ||= []).push({ t: k.t, v, ease: k.ease });
  }
  return (t) => {
    const s = {};
    for (const [n, list] of Object.entries(props)) {
      if (t <= list[0].t) { s[n] = list[0].v; continue; }
      const last = list[list.length - 1];
      if (t >= last.t) { s[n] = last.v; continue; }
      let i = 0; while (list[i + 1].t < t) i++;
      const a = list[i], b = list[i + 1];
      const u = (EASE[b.ease] || EASE.smooth)((t - a.t) / (b.t - a.t));
      if (typeof a.v === 'number' && typeof b.v === 'number') s[n] = lerp(a.v, b.v, u);
      else if (Array.isArray(a.v) && Array.isArray(b.v)) s[n] = a.v.map((x, j) => lerp(x, b.v[j] ?? x, u));
      else s[n] = u < 1 ? a.v : b.v; // strings: step
    }
    return s;
  };
}

// ---------- materials ----------
function makeLook(look) {
  if (look === 'toon') {
    const data = new Uint8Array([90, 90, 90, 255, 170, 170, 170, 255, 255, 255, 255, 255]);
    const grad = new THREE.DataTexture(data, 3, 1, THREE.RGBAFormat);
    grad.minFilter = grad.magFilter = THREE.NearestFilter; grad.needsUpdate = true;
    return { mat: (c) => new THREE.MeshToonMaterial({ color: c, gradientMap: grad }), outline: true };
  }
  return { mat: (c) => new THREE.MeshLambertMaterial({ color: c }), outline: false };
}
const OUTLINE_MAT = new THREE.MeshBasicMaterial({ color: 0x15151a, side: THREE.BackSide });
function addMesh(parent, geo, mat, look, outlineScale = 1.06) {
  const m = new THREE.Mesh(geo, mat); m.castShadow = true; m.receiveShadow = true; parent.add(m);
  if (look.outline) { const o = new THREE.Mesh(geo, OUTLINE_MAT); o.scale.setScalar(outlineScale); m.add(o); }
  return m;
}
// A limb segment hanging from its joint along -Y, length L.
function segment(parent, L, r, mat, look) {
  const g = new THREE.Group(); parent.add(g);
  const geo = new THREE.CapsuleGeometry(r, Math.max(L - 2 * r, 0.01), 4, 8);
  const m = addMesh(g, geo, mat, look); m.position.y = -L / 2;
  const end = new THREE.Group(); end.position.y = -L; g.add(end);
  return { g, end };
}
const DOWN = new THREE.Vector3(0, -1, 0);
function aim(group, from, to) { // point a -Y segment from 'from' to 'to' (both in group's parent space)
  group.position.copy(from);
  const d = to.clone().sub(from).normalize();
  group.quaternion.setFromUnitVectors(DOWN, d);
}

// ---------- mannequin ----------
// Proportions as fractions of height (standard anthropometric table). Local frame: +Z forward, +Y up, +X = left.
function makeMannequin(spec, look, scene) {
  const H = spec.height || 1.85;
  const P = {
    pelvisY: 0.53 * H, thigh: 0.245 * H, shin: 0.246 * H, ankleY: 0.039 * H, footL: 0.152 * H,
    hipW: 0.19 * H, torso: 0.29 * H, shoulderW: 0.259 * H, neck: 0.05 * H, head: 0.13 * H,
    upperArm: 0.186 * H, forearm: 0.146 * H, hand: 0.108 * H,
  };
  const base = new THREE.Color(spec.color || '#cfcfcf');
  const C = {
    body: look.mat(base), shirt: look.mat(new THREE.Color(spec.shirt || spec.color || '#cfcfcf')),
    left: look.mat(new THREE.Color(spec.left || '#3d6fd8')), right: look.mat(new THREE.Color(spec.right || '#e8742a')),
    head: look.mat(new THREE.Color(spec.skin || spec.color || '#bdbdbd')), dark: look.mat(new THREE.Color('#2a2a30')),
  };
  // styled character (e.g. a cartoon of the real player): hands and shoes can differ from the left/right markers
  const hands = spec.hands ? look.mat(new THREE.Color(spec.hands)) : null;
  const shoes = spec.shoes ? look.mat(new THREE.Color(spec.shoes)) : null;
  const root = new THREE.Group(); scene.add(root);
  const pelvis = new THREE.Group(); root.add(pelvis);
  addMesh(pelvis, new THREE.BoxGeometry(P.hipW + 0.06 * H, 0.09 * H, 0.11 * H), C.shirt, look);
  const spine = new THREE.Group(); pelvis.add(spine);
  const chest = new THREE.Group(); chest.position.y = P.torso; spine.add(chest);
  const torsoMesh = addMesh(spine, new THREE.BoxGeometry(P.shoulderW * 0.82, P.torso, 0.13 * H), C.shirt, look);
  torsoMesh.position.y = P.torso / 2;
  if (spec.number) torsoMesh.userData.number = spec.number;
  const neck = new THREE.Group(); neck.position.y = P.neck; chest.add(neck);
  const head = new THREE.Group(); head.position.y = P.head * 0.5; neck.add(head);
  addMesh(head, new THREE.SphereGeometry(P.head * 0.48, 16, 12), C.head, look);
  if (spec.hair) { // short hair: a cap over the top and back of the head
    const cap = addMesh(head, new THREE.SphereGeometry(P.head * 0.5, 16, 8, 0, Math.PI * 2, 0, Math.PI * 0.42), look.mat(new THREE.Color(spec.hair)), look, 1.03);
    cap.rotation.x = -0.35;
  }
  const nose = addMesh(head, new THREE.BoxGeometry(0.03 * H, 0.02 * H, 0.05 * H), C.dark, look); // facing marker
  nose.position.set(0, 0, P.head * 0.45);
  const arms = {};
  for (const side of ['l', 'r']) {
    const sx = side === 'l' ? 1 : -1;
    const sh = new THREE.Group(); sh.position.set(sx * P.shoulderW / 2, -0.02 * H, 0); chest.add(sh);
    const ua = segment(sh, P.upperArm, 0.028 * H, C.body, look);
    const fa = segment(ua.end, P.forearm, 0.024 * H, C.body, look);
    const hd = new THREE.Group(); fa.end.add(hd);
    addMesh(hd, new THREE.BoxGeometry(0.05 * H, P.hand * 0.8, 0.025 * H), hands || (side === 'l' ? C.left : C.right), look).position.y = -P.hand * 0.4;
    const tip = new THREE.Group(); tip.position.y = -P.hand * 0.55; hd.add(tip);
    arms[side] = { sh, ua: ua.g, fa: fa.g, hand: hd, tip };
  }
  const legs = {};
  for (const side of ['l', 'r']) {
    const th = segment(root, P.thigh, 0.045 * H, C.body, look);
    const sn = segment(root, P.shin, 0.035 * H, C.body, look);
    const ft = new THREE.Group(); root.add(ft);
    const fm = addMesh(ft, new THREE.BoxGeometry(0.06 * H, 0.045 * H, P.footL), shoes || (side === 'l' ? C.left : C.right), look);
    fm.position.set(0, 0.0225 * H, P.footL * 0.3);
    legs[side] = { th: th.g, sn: sn.g, ft };
  }
  const track = buildTrack(spec.track);
  const v = new THREE.Vector3(), hipPos = new THREE.Vector3(), footPos = new THREE.Vector3(), knee = new THREE.Vector3();

  function pose(t) {
    const s = track(t);
    let yaw = (s.face ?? 0) * DEG;
    if (s.face_to) { const c = s.pos || s.stance || s.foot_l || [0, 0]; yaw = Math.atan2(s.face_to[0] - c[0], s.face_to[1] - c[1]); }
    let fl = s.foot_l, fr = s.foot_r;
    if (s.stance && (!fl || !fr)) { // stance: [x, z, width, stagger] -> both feet from the body's facing (+stagger = left foot ahead)
      const [sx0, sz0, w = 0.45, st = 0] = s.stance, fx = Math.sin(yaw), fz = Math.cos(yaw), lx = Math.cos(yaw), lz = -Math.sin(yaw);
      fl ||= [sx0 + lx * w / 2 + fx * st / 2, sz0 + lz * w / 2 + fz * st / 2];
      fr ||= [sx0 - lx * w / 2 - fx * st / 2, sz0 - lz * w / 2 - fz * st / 2];
    }
    fl ||= [P.hipW / 2, 0]; fr ||= [-P.hipW / 2, 0];
    const mid = s.pos || [(fl[0] + fr[0]) / 2, (fl[fl.length - 1] + fr[fr.length - 1]) / 2];
    const jump = s.jump || 0;
    root.position.set(mid[0], 0, mid[1]);
    root.rotation.set(0, yaw, 0);
    root.updateMatrixWorld(true);
    // pelvis: crouch 0..1 lowers it; lean/twist tilt it
    const pelvisY = P.pelvisY * (1 - 0.22 * (s.crouch || 0)) + jump;
    pelvis.position.set(0, pelvisY, (s.hip_shift || 0) * H);
    pelvis.rotation.set((s.pelvis_pitch || 0) * DEG, (s.pelvis_yaw || 0) * DEG, (s.pelvis_roll || 0) * DEG, 'YXZ');
    spine.rotation.set((s.spine_pitch || 0) * DEG, (s.spine_yaw || 0) * DEG, (s.spine_roll || 0) * DEG, 'YXZ');
    neck.rotation.set((s.head_pitch || 0) * DEG, (s.head_yaw || 0) * DEG, 0, 'YXZ');
    for (const side of ['l', 'r']) {
      const a = arms[side], sx = side === 'l' ? 1 : -1;
      // shoulder: fwd = forward raise (0 = hanging, 90 = pointing forward, 180 = straight up), out = sideways raise
      a.ua.rotation.set(-(s[`sh_fwd_${side}`] || 0) * DEG, sx * (s[`sh_twist_${side}`] || 0) * DEG, sx * (s[`sh_out_${side}`] || 0) * DEG, 'ZXY');
      a.fa.rotation.set(-(s[`elbow_${side}`] || 0) * DEG, 0, 0);
      a.hand.rotation.set(-(s[`wrist_${side}`] || 0) * DEG, 0, 0);
    }
    // legs: two-bone IK from hip to the planted foot, knee toward the foot's facing
    pelvis.updateMatrixWorld(true);
    for (const side of ['l', 'r']) {
      const L = legs[side], sx = side === 'l' ? 1 : -1;
      const f = side === 'l' ? fl : fr;
      const fy = (f.length === 3 ? f[1] : 0) + jump;
      const fz = f[f.length - 1];
      hipPos.set(sx * P.hipW / 2, -0.03 * H, 0).applyMatrix4(pelvis.matrixWorld); root.worldToLocal(hipPos);
      footPos.set(f[0], fy + P.ankleY, fz); root.worldToLocal(footPos);
      const toe = (s[`toe_${side}`] ?? 0) * DEG; // foot yaw relative to body
      const d = Math.min(hipPos.distanceTo(footPos), P.thigh + P.shin - 1e-3);
      const dir = footPos.clone().sub(hipPos).normalize();
      footPos.copy(hipPos).addScaledVector(dir, d);
      const a = (P.thigh * P.thigh - P.shin * P.shin + d * d) / (2 * d);
      const h = Math.sqrt(Math.max(P.thigh * P.thigh - a * a, 0));
      const pole = new THREE.Vector3(Math.sin(toe + sx * 0.12), 0, Math.cos(toe + sx * 0.12));
      pole.addScaledVector(dir, -pole.dot(dir)).normalize();
      knee.copy(hipPos).addScaledVector(dir, a).addScaledVector(pole, h);
      aim(L.th, hipPos, knee); aim(L.sn, knee, footPos);
      L.ft.position.set(footPos.x, footPos.y - P.ankleY, footPos.z);
      L.ft.rotation.set(-(s[`heel_${side}`] || 0) * DEG, toe, 0);
    }
    root.updateMatrixWorld(true);
  }
  const point = (name) => { // world position of a named point
    const out = new THREE.Vector3();
    if (name === 'hand_l') arms.l.tip.getWorldPosition(out);
    else if (name === 'hand_r') arms.r.tip.getWorldPosition(out);
    else if (name === 'hands') { const b = new THREE.Vector3(); arms.l.tip.getWorldPosition(out); arms.r.tip.getWorldPosition(b); out.add(b).multiplyScalar(0.5); }
    else if (name === 'head') head.getWorldPosition(out);
    else if (name === 'chest') chest.getWorldPosition(out);
    else root.getWorldPosition(out).setY(P.pelvisY);
    return out;
  };
  return { pose, point, root, H };
}

// ---------- ball ----------
// keys: {t, attach:"p1.hands"} | {t, at:[x,y,z]} | {t, bounce:"p1.hand_r"} (floor under that point) | {t, shot:{to:[x,y,z], apex:y}}
function makeBall(spec, look, scene, actors) {
  const R = spec.radius || 0.12;
  const m = addMesh(scene, new THREE.SphereGeometry(R, 16, 12), look.mat(new THREE.Color(spec.color || '#e0762b')), look, 1.08);
  const keys = [...spec.track].sort((a, b) => a.t - b.t);
  const posAt = (k, t) => {
    if (k.attach) { const [id, pt] = k.attach.split('.'); actors[id].pose(t); const p = actors[id].point(pt); if (pt === 'hands') p.y += R * 0.6; return p; }
    if (k.bounce) { const [id, pt] = k.bounce.split('.'); actors[id].pose(t); const p = actors[id].point(pt); p.y = R; return p; }
    if (k.at) return new THREE.Vector3(...k.at);
    if (k.shot) return new THREE.Vector3(...k.shot.to);
    return new THREE.Vector3();
  };
  return (t) => {
    let i = 0; while (i + 1 < keys.length && keys[i + 1].t <= t) i++;
    const a = keys[i], b = keys[i + 1];
    let p;
    if (!b || t <= a.t) p = posAt(a, Math.max(t, a.t));
    else if (a.attach && b.attach === a.attach) p = posAt(a, t);
    else {
      const u = (t - a.t) / (b.t - a.t);
      const pa = posAt(a, a.t), pb = posAt(b, b.t);
      if (b.shot) { // parabola from the release point through the apex to the target
        const apex = b.shot.apex ?? Math.max(pa.y, pb.y) + 1.2;
        p = pa.clone().lerp(pb, u);
        const y0 = pa.y, y1 = pb.y; // quadratic through (0,y0), (1,y1) with max ~apex
        const k = 2 * (apex - y0) - (y1 - y0) + 2 * Math.sqrt(Math.max((apex - y0) * (apex - y1), 0)); // vertex height = apex
        p.y = y0 + (y1 - y0 - (-k)) * u + (-k) * u * u;
      } else if (b.bounce) { p = pa.clone().lerp(pb, EASE.in(u)); }
      else if (a.bounce) { p = pa.clone().lerp(posAt(b, t), EASE.out(u)); }
      else { p = pa.clone().lerp(posAt(b, t), EASE.smooth(u)); }
    }
    m.position.copy(p);
  };
}

// ---------- sets ----------
function makeSet(spec, look, scene) {
  const kind = spec.set || 'court';
  const floorC = kind === 'court' ? (look.outline ? '#e7b77a' : '#b9b9b9') : '#9a9a9a';
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(60, 60), look.mat(new THREE.Color(floorC)));
  floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);
  // 1 m grid so distances read in the greybox
  if (!look.outline) { const grid = new THREE.GridHelper(60, 60, 0xa0a0a4, 0xb0b0b4); grid.position.y = 0.002; scene.add(grid); }
  if (kind !== 'court') return;
  if (spec.arena ?? look.outline) { // stands + instanced crowd (the toon finish): low-detail copies, like the Bagel crowds
    const standMat = look.mat(new THREE.Color('#2b3550'));
    const seat = new THREE.BoxGeometry(0.42, 0.62, 0.36);
    const people = new THREE.InstancedMesh(seat, look.mat(new THREE.Color('#ffffff')), 6000);
    const pal = ['#d94848', '#3b6fd6', '#f2c14e', '#ededed', '#2f2f36', '#4fae6a', '#e07b39'].map((c) => new THREE.Color(c));
    let n = 0, seed = 7; const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
    const m4 = new THREE.Matrix4();
    const side = (x0, x1, z0, z1, outX, outZ) => { // a tiered stand along a line, rising away from the court
      for (let row = 0; row < 8; row++) {
        const ox = outX * (row * 0.9), oz = outZ * (row * 0.9), y = 0.6 + row * 0.55;
        const L = Math.hypot(x1 - x0, z1 - z0), steps = Math.floor(L / 0.55);
        const tier = new THREE.Mesh(new THREE.BoxGeometry(Math.abs(x1 - x0) + Math.abs(outX) * 0.9 || 0.9, y, Math.abs(z1 - z0) + Math.abs(outZ) * 0.9 || 0.9), standMat);
        tier.position.set((x0 + x1) / 2 + ox, y / 2, (z0 + z1) / 2 + oz); tier.receiveShadow = true; scene.add(tier);
        for (let i = 0; i < steps && n < 6000; i++) {
          if (rnd() < 0.12) continue;
          const u = (i + 0.5) / steps;
          m4.makeTranslation(x0 + (x1 - x0) * u + ox, y + 0.31, z0 + (z1 - z0) * u + oz);
          people.setMatrixAt(n, m4); people.setColorAt(n, pal[Math.floor(rnd() * pal.length)]); n++;
        }
      }
    };
    side(-14, 14, -4.2, -4.2, 0, -1);  // behind the baseline
    side(11.5, 11.5, -4, 16, 1, 0); side(-11.5, -11.5, -4, 16, -1, 0);  // both sidelines
    people.count = n; scene.add(people);
  }
  // NBA court, metres. Rim centre at (0, 3.05, 0); backboard face 0.38 m behind it; baseline 1.22 m behind that.
  const lineMat = new THREE.MeshBasicMaterial({ color: look.outline ? 0xffffff : 0x303036 });
  const line = (x1, z1, x2, z2) => {
    const L = Math.hypot(x2 - x1, z2 - z1);
    const m = new THREE.Mesh(new THREE.PlaneGeometry(0.05, L), lineMat);
    m.rotation.x = -Math.PI / 2; m.rotation.z = Math.atan2(x2 - x1, z2 - z1);
    m.position.set((x1 + x2) / 2, 0.004, (z1 + z2) / 2); scene.add(m);
  };
  const base = -1.6, ft = base + 5.79, half = 2.44;
  line(-7.6, base, 7.6, base); line(-half, base, -half, ft); line(half, base, half, ft); line(-half, ft, half, ft);
  const arc = (r, a0, a1, cx, cz, n = 48) => { let px, pz; for (let i = 0; i <= n; i++) { const a = a0 + (a1 - a0) * i / n; const x = cx + r * Math.sin(a), z = cz + r * Math.cos(a); if (i) line(px, pz, x, z); px = x; pz = z; } };
  arc(1.8, -Math.PI / 2, Math.PI / 2, 0, ft); // free-throw circle (front half)
  const r3 = 7.24, cornerX = 6.71, zJoin = Math.sqrt(r3 * r3 - cornerX * cornerX);
  line(cornerX, base, cornerX, zJoin); line(-cornerX, base, -cornerX, zJoin);
  arc(r3, -Math.asin(cornerX / r3), Math.asin(cornerX / r3), 0, 0, 64);
  // hoop
  const pole = new THREE.Mesh(new THREE.BoxGeometry(0.2, 3.4, 0.2), look.mat(new THREE.Color('#55555c')));
  pole.position.set(0, 1.7, base - 1.0); scene.add(pole);
  const arm = new THREE.Mesh(new THREE.BoxGeometry(0.15, 0.15, 1.05), look.mat(new THREE.Color('#55555c')));
  arm.position.set(0, 3.3, base - 0.45); scene.add(arm);
  const board = new THREE.Mesh(new THREE.BoxGeometry(1.83, 1.07, 0.05), new THREE.MeshLambertMaterial({ color: 0xf2f2f2, transparent: true, opacity: 0.85 }));
  board.position.set(0, 3.05 + 0.5, -0.38); scene.add(board);
  const sq = new THREE.Mesh(new THREE.PlaneGeometry(0.59, 0.45), new THREE.MeshBasicMaterial({ color: 0x222222, wireframe: true }));
  sq.position.set(0, 3.05 + 0.25, -0.35); scene.add(sq);
  const rim = new THREE.Mesh(new THREE.TorusGeometry(0.2286, 0.012, 8, 32), new THREE.MeshLambertMaterial({ color: 0xff5a1f }));
  rim.rotation.x = Math.PI / 2; rim.position.set(0, 3.05, 0); scene.add(rim);
  const net = new THREE.Mesh(new THREE.CylinderGeometry(0.2286, 0.13, 0.42, 16, 1, true), new THREE.MeshBasicMaterial({ color: 0xffffff, wireframe: true }));
  net.position.set(0, 3.05 - 0.21, 0); scene.add(net);
}

// ---------- camera ----------
function camAt(shot, t, actors, clock) {
  const c = shot.cam, u0 = (clock - shot.t0) / Math.max(shot.t1 - shot.t0, 1e-6); // camera moves run on screen time
  const resolve = (v, tt) => {
    if (typeof v === 'string') { const [id, pt] = v.split('.'); actors[id].pose(tt); return actors[id].point(pt || 'chest'); }
    return new THREE.Vector3(...v);
  };
  let pos = resolve(c.pos, t), look = resolve(c.look, t), lens = c.lens || 35;
  if (c.to) {
    const u = (EASE[c.to.ease] || EASE.inOut)(Math.min(Math.max(u0, 0), 1));
    if (c.to.pos) pos = pos.lerp(resolve(c.to.pos, t), u);
    if (c.to.look) look = look.lerp(resolve(c.to.look, t), u);
    if (c.to.lens) lens = lerp(lens, c.to.lens, u);
  }
  if (c.follow) { const [id, pt] = c.follow.split('.'); actors[id].pose(t); const p = actors[id].point(pt || 'chest'); pos.add(p); look.add(p); }
  return { pos, look, lens };
}

// ---------- main ----------
export function build(spec) {
  const W = spec.width || 854, Hh = spec.height || 480, fps = spec.fps || 24;
  const look = makeLook(spec.look || 'greybox');
  const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
  renderer.setSize(W, Hh); renderer.setPixelRatio(1);
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap;
  document.body.appendChild(renderer.domElement);
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(spec.background || (look.outline ? '#20232b' : '#d4d4d8'));
  scene.add(new THREE.HemisphereLight(0xffffff, 0x8a8070, look.outline ? 1.4 : 1.8));
  const sun = new THREE.DirectionalLight(0xffffff, look.outline ? 2.2 : 1.6);
  sun.position.set(4, 10, 6); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048);
  Object.assign(sun.shadow.camera, { left: -10, right: 10, top: 10, bottom: -10, near: 1, far: 40 });
  scene.add(sun);
  makeSet(spec, look, scene);
  const actors = {}; const balls = [];
  for (const [id, a] of Object.entries(spec.actors || {})) if (a.type !== 'ball' && a.type !== 'box') actors[id] = makeMannequin(a, look, scene);
  for (const [id, a] of Object.entries(spec.actors || {})) {
    if (a.type === 'ball') balls.push(makeBall(a, look, scene, actors));
    if (a.type === 'box') { // plain block with its own position track (defender, prop, marker)
      const m = addMesh(scene, new THREE.BoxGeometry(...(a.size || [0.5, 1.9, 0.4])), look.mat(new THREE.Color(a.color || '#8f8f99')), look);
      const tr = buildTrack(a.track || [{ t: 0, pos: a.pos || [0, 0] }]);
      actors[id] = { pose: (t) => { const s = tr(t); m.position.set(s.pos[0], (a.size || [0, 1.9])[1] / 2 + (s.lift || 0), s.pos[1]); m.rotation.y = (s.face || 0) * DEG; }, point: () => m.position.clone() };
    }
  }
  // shots: frames are whole numbers, contiguous, [start, end) in frames
  const shots = spec.shots.map((s) => ({ ...s, t0: s.start / fps, t1: s.end / fps }));
  const total = shots[shots.length - 1].end;
  const camera = new THREE.PerspectiveCamera(40, W / Hh, 0.05, 200);
  camera.filmGauge = 36;
  // HUD composite: the WebGL frame plus a small burned-in label (shot, frame, lens) when spec.hud is true
  const comp = document.createElement('canvas'); comp.width = W; comp.height = Hh; const ctx = comp.getContext('2d');
  // depth pass (spec.pass = 'depth'): near = white, far = black, linear between spec.depth_range [near, far] metres,
  // or, without depth_range, a range that follows the camera's distance to its look-at point (players keep contrast).
  // This is the control video for an open video model (Wan VACE depth control): the greybox gives the motion and the
  // camera, the reference image gives the look.
  let depthMat = null;
  if (spec.pass === 'depth') {
    const [dn, df] = spec.depth_range || [1, 30];
    depthMat = new THREE.ShaderMaterial({
      uniforms: { dn: { value: dn }, df: { value: df } },
      vertexShader: `varying float vZ; void main() { vec4 p = vec4(position, 1.0);
        #ifdef USE_INSTANCING
          p = instanceMatrix * p;
        #endif
        vec4 mv = modelViewMatrix * p; vZ = -mv.z; gl_Position = projectionMatrix * mv; }`,
      fragmentShader: `uniform float dn; uniform float df; varying float vZ;
        void main() { float d = 1.0 - clamp((vZ - dn) / (df - dn), 0.0, 1.0); gl_FragColor = vec4(vec3(d), 1.0); }`,
    });
    scene.traverse((o) => { if (o.isLine || o.isLineSegments) o.visible = false; else if (o.isMesh) o.material = depthMat; });
    scene.background = new THREE.Color('#000000'); spec.hud = false;
  }
  function renderFrame(f) {
    const shot = shots.find((s) => f >= s.start && f < s.end) || shots[shots.length - 1];
    // action time: f / fps, or the shot's src [from, to] window spread over its frames (slow motion, replays)
    const t = shot.src ? shot.src[0] + (f - shot.start) / (shot.end - shot.start) * (shot.src[1] - shot.src[0]) : f / fps;
    for (const a of Object.values(actors)) a.pose(t);
    for (const b of balls) b(t);
    for (const a of Object.values(actors)) a.pose(t); // re-pose: the ball sampler may have posed at other times
    const c = camAt(shot, t, actors, f / fps);
    camera.position.copy(c.pos); camera.setFocalLength(c.lens); camera.lookAt(c.look); camera.updateProjectionMatrix();
    if (depthMat && !spec.depth_range) { const d = c.pos.distanceTo(c.look); depthMat.uniforms.dn.value = Math.max(0.3, d - 4); depthMat.uniforms.df.value = d + 10; }
    renderer.render(scene, camera);
    ctx.drawImage(renderer.domElement, 0, 0);
    if (spec.hud) {
      const s = Math.round(Hh / 30);
      ctx.font = `600 ${s}px monospace`; ctx.fillStyle = 'rgba(0,0,0,0.55)'; ctx.fillRect(0, 0, W, s * 1.6);
      ctx.fillStyle = '#fff';
      ctx.fillText(`SHOT ${shot.id}  f${f}/${total}  ${(f / fps).toFixed(2)}s${shot.src ? ' (action ' + t.toFixed(2) + 's)' : ''}  ${Math.round(c.lens)}mm  ${shot.label || ''}`, s * 0.5, s * 1.15);
    }
    return comp.toDataURL('image/jpeg', spec.quality || 0.9);
  }
  return { renderFrame, total, fps, shots: shots.map((s) => ({ id: s.id, start: s.start, end: s.end })) };
}
