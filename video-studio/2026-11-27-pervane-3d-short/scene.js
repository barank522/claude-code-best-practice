// 3D scenes for "Pervane" (series 9/30). Deterministic: window.renderAt(t) draws the frame at video time t (s).
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { BokehPass } from 'three/addons/postprocessing/BokehPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { OutlineEffect } from 'three/addons/effects/OutlineEffect.js';

const full = ['#hook', '#cut'].includes(location.hash);
const cut = location.hash === '#cut';
if (full) document.body.classList.add('full');
const W = full ? 1080 : 1032, H = full ? 1920 : 700;
const panel = document.getElementById('panel');
const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1);
renderer.setSize(W, H);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.outputColorSpace = THREE.SRGBColorSpace;
panel.prepend(renderer.domElement);

const scene = new THREE.Scene();
const WATER = new THREE.Color('#0b3550');
scene.background = WATER;
scene.fog = new THREE.FogExp2(WATER, 0.03);
scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture;
scene.add(new THREE.HemisphereLight('#9fd8ff', '#06121f', 1.2));
const sun = new THREE.DirectionalLight('#ffffff', 2.2);
sun.position.set(4, 12, 6);
scene.add(sun);
const camera = new THREE.PerspectiveCamera(full ? 50 : 38, W / H, 0.1, 200);

let seed = 7;
const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const clamp01 = (x) => Math.min(1, Math.max(0, x));
const ease = (x) => { x = clamp01(x); return x * x * (3 - 2 * x); };
const frac = (x) => x - Math.floor(x);
const TAU = Math.PI * 2;

function spriteTex(stops) {
  const c = document.createElement('canvas'); c.width = c.height = 64;
  const x = c.getContext('2d'), g = x.createRadialGradient(32, 32, 0, 32, 32, 32);
  stops.forEach(([o, col]) => g.addColorStop(o, col));
  x.fillStyle = g; x.fillRect(0, 0, 64, 64);
  return new THREE.CanvasTexture(c);
}
const dotTex = spriteTex([[0, 'rgba(255,255,255,1)'], [0.5, 'rgba(255,255,255,.55)'], [1, 'rgba(255,255,255,0)']]);

// ---------- materials ----------
const bronze = new THREE.MeshStandardMaterial({ color: '#f2a623', metalness: 0.85, roughness: 0.28 });
const blueMat = new THREE.MeshStandardMaterial({ color: '#3b82f6', metalness: 0.5, roughness: 0.3 });
const redMat = new THREE.MeshStandardMaterial({ color: '#ef4444', metalness: 0.5, roughness: 0.3 });
const steel = new THREE.MeshStandardMaterial({ color: '#9aa7b8', metalness: 0.9, roughness: 0.35 });
const hullMat = new THREE.MeshStandardMaterial({ color: '#33445e', metalness: 0.3, roughness: 0.6, transparent: true });
const engineMat = new THREE.MeshStandardMaterial({ color: '#4b5870', metalness: 0.6, roughness: 0.45 });
const bearingMat = new THREE.MeshStandardMaterial({ color: '#6b7488', metalness: 0.6, roughness: 0.4, emissive: '#ffb020', emissiveIntensity: 0 });
const glowMat = new THREE.MeshStandardMaterial({ color: '#ffd24a', emissive: '#ffb020', emissiveIntensity: 1.6 });

// ---------- propeller ----------
const bladeShape = new THREE.Shape();
bladeShape.moveTo(-0.28, 0.25);
bladeShape.bezierCurveTo(-0.55, 0.9, -0.35, 1.55, 0.02, 1.75);
bladeShape.bezierCurveTo(0.38, 1.6, 0.5, 0.9, 0.3, 0.25);
bladeShape.lineTo(-0.28, 0.25);
const bladeGeo = new THREE.ExtrudeGeometry(bladeShape, { depth: 0.05, bevelEnabled: true, bevelThickness: 0.03, bevelSize: 0.03, bevelSegments: 2, curveSegments: 24 });
bladeGeo.translate(0, 0, -0.025);

function makeProp(mat, blades = 4) {
  const g = new THREE.Group();
  const hub = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.34, 0.9, 32), mat);
  hub.rotation.z = Math.PI / 2; g.add(hub);
  const cap = new THREE.Mesh(new THREE.ConeGeometry(0.34, 0.5, 32), mat);
  cap.rotation.z = -Math.PI / 2; cap.position.x = 0.7; g.add(cap);
  g.userData.blades = [];
  for (let k = 0; k < blades; k++) {
    const arm = new THREE.Group(); arm.rotation.x = (k * TAU) / blades;
    const b = new THREE.Mesh(bladeGeo, mat); b.rotation.y = Math.PI / 2 - 0.7; // ~40 deg pitch
    arm.add(b); g.add(arm); g.userData.blades.push(b);
  }
  return g;
}

// ---------- ship (hull, shaft, bearing, engine, propeller) ----------
const ship = new THREE.Group(); scene.add(ship);
const hp = new THREE.Shape();
[[-26, 6], [2, 6], [2, 3.4], [1.0, 2.0], [-1.6, 1.3], [-3.4, 0.3], [-5.2, -1.7], [-26, -2.4]]
  .forEach(([x, y], i) => (i ? hp.lineTo(x, y) : hp.moveTo(x, y)));
const hullGeo = new THREE.ExtrudeGeometry(hp, { depth: 6, bevelEnabled: true, bevelThickness: 0.6, bevelSize: 0.5, bevelSegments: 4 });
hullGeo.translate(0, 0, -3);
const hull = new THREE.Mesh(hullGeo, hullMat); ship.add(hull);
const hullEdges = new THREE.LineSegments(new THREE.EdgesGeometry(hullGeo, 25), new THREE.LineBasicMaterial({ color: '#8fb3d9', transparent: true, opacity: 0 }));
ship.add(hullEdges);

const shaft = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.22, 15.5, 24), steel);
shaft.rotation.z = Math.PI / 2; shaft.position.x = -7.4; ship.add(shaft);
const prop = makeProp(bronze); prop.position.x = 0.75; ship.add(prop);

const BEARING_X = -13.2;
const bearing = new THREE.Mesh(new THREE.CylinderGeometry(0.7, 0.7, 0.9, 32), bearingMat);
bearing.rotation.z = Math.PI / 2; bearing.position.x = BEARING_X; ship.add(bearing);
const foot = new THREE.Mesh(new THREE.BoxGeometry(1.4, 1.6, 1.6), engineMat);
foot.position.set(BEARING_X, -1.2, 0); ship.add(foot);
const engine = new THREE.Mesh(new THREE.BoxGeometry(5, 3.6, 3.4), engineMat);
engine.position.set(-18, 1.0, 0); ship.add(engine);
for (let i = 0; i < 6; i++) {
  const c = new THREE.Mesh(new THREE.CylinderGeometry(0.35, 0.35, 1, 16), engineMat);
  c.position.set(-20.2 + i * 0.85, 3.3, 0); ship.add(c);
}

// screw helix behind the propeller (scene 1)
class Helix extends THREE.Curve {
  getPoint(u, v = new THREE.Vector3()) { const a = u * TAU * 3; return v.set(1.3 + u * 6.5, Math.cos(a) * 1.25, Math.sin(a) * 1.25); }
}
const helixGeo = new THREE.TubeGeometry(new Helix(), 400, 0.05, 8, false);
const helix = new THREE.Mesh(helixGeo, new THREE.MeshBasicMaterial({ color: '#ffd24a', transparent: true, opacity: 0.85 }));
ship.add(helix);

// shaft pulse rings (scenes 3-4)
const rings = [0, 1, 2].map(() => { const r = new THREE.Mesh(new THREE.TorusGeometry(0.5, 0.13, 16, 40), glowMat); r.rotation.y = Math.PI / 2; ship.add(r); return r; });

// helical wake particles
const FLOW = 900;
const flowGeo = new THREE.BufferGeometry();
flowGeo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(FLOW * 3), 3));
flowGeo.setAttribute('color', new THREE.BufferAttribute(new Float32Array(FLOW * 3), 3));
const flowSeed = Array.from({ length: FLOW }, () => [rnd(), rnd() * TAU, 0.4 + rnd() * 1.3]);
const flow = new THREE.Points(flowGeo, new THREE.PointsMaterial({ size: 0.11, map: dotTex, vertexColors: true, transparent: true, depthWrite: false }));
ship.add(flow);
const cA = new THREE.Color('#d9f6ff'), cTmp = new THREE.Color();
function updateFlow(t, omega, speed) {
  const p3 = flowGeo.attributes.position.array, c3 = flowGeo.attributes.color.array;
  flowSeed.forEach(([u, th, r0], i) => {
    const p = frac(u + t * speed), a = th + p * TAU * 1.6 - omega * t, r = r0 * (1 - 0.25 * p);
    p3.set([1.2 + p * 9, r * Math.cos(a), r * Math.sin(a)], i * 3);
    cTmp.copy(cA).lerp(WATER, p); c3.set([cTmp.r, cTmp.g, cTmp.b], i * 3);
  });
  flowGeo.attributes.position.needsUpdate = flowGeo.attributes.color.needsUpdate = true;
}

// cavitation bubbles (scene 6): tip-vortex trails, grow then pop
const BUB = 420;
const bubbles = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 12, 8), new THREE.MeshStandardMaterial({ color: '#ffffff', roughness: 0.1, transparent: true, opacity: 0.6 }), BUB);
ship.add(bubbles);
const bubSeed = Array.from({ length: BUB }, (_, i) => [rnd(), i % 4, 1.5 + rnd() * 0.3, rnd() * 0.25, 0.012 + rnd() * 0.025]);
const dummy = new THREE.Object3D();
function updateBubbles(t, omega, rate) {
  bubSeed.forEach(([b, k, r, off, sz], i) => {
    const LIFE = 0.9, f = frac(t / LIFE + b), a = f * LIFE, phi = -omega * (t - a) + (k * Math.PI) / 2 + off;
    let s = i / BUB < rate ? sz * (0.4 + 1.6 * f) : 0;
    if (f > 0.85) s *= (1 - f) / 0.15;
    dummy.position.set(prop.position.x + 0.15 + a * 2.6, r * Math.cos(phi), r * Math.sin(phi));
    dummy.scale.setScalar(Math.max(s, 1e-4)); dummy.updateMatrix(); bubbles.setMatrixAt(i, dummy.matrix);
  });
  bubbles.instanceMatrix.needsUpdate = true;
}

// pitting marks on blade faces (scene 6)
const pits = [];
const pitMat = new THREE.MeshBasicMaterial({ color: '#3a2508' });
prop.userData.blades.forEach((b) => {
  for (let j = 0; j < 14; j++) {
    const y = 0.7 + rnd() * 0.9, w = 1 - 0.8 * ((y - 0.25) / 1.5) ** 3, x = (-0.22 + rnd() * 0.48) * w, rad = 0.025 + rnd() * 0.035;
    [0.062, -0.062].forEach((z) => {
      const m = new THREE.Mesh(new THREE.CircleGeometry(rad, 12), pitMat);
      m.position.set(x, y, z); if (z < 0) m.rotation.y = Math.PI; b.add(m); pits.push(m);
    });
  }
});

// arrows
function makeArrow(len, color) {
  const g = new THREE.Group(), m = new THREE.MeshStandardMaterial({ color, emissive: color, emissiveIntensity: 0.6 });
  const body = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.12, len - 0.6, 16), m);
  body.rotation.z = -Math.PI / 2; body.position.x = (len - 0.6) / 2; g.add(body);
  const head = new THREE.Mesh(new THREE.ConeGeometry(0.32, 0.6, 24), m);
  head.rotation.z = -Math.PI / 2; head.position.x = len - 0.3; g.add(head);
  scene.add(g); return g;
}
const waterArrow = makeArrow(4.5, '#38bdf8'); waterArrow.position.set(2.2, -2.6, 0);
const shipArrow = makeArrow(5, '#22c55e'); shipArrow.position.set(-2.5, 3.2, 3.8); shipArrow.rotation.y = Math.PI;
const upArrows = [-0.5, 0, 0.5].map((dx) => { const a = makeArrow(2.2, '#ffc22e'); a.scale.setScalar(0.6); a.rotation.z = Math.PI / 2; ship.remove(a); scene.add(a); a.position.set(BEARING_X + dx, 0.8, 0); return a; });

// scene 5: three propellers facing the camera
const trio = new THREE.Group(); scene.add(trio);
const trioProps = [[bronze, -3.3, 1.1], [blueMat, 0.6, 0.62], [redMat, 3.6, 0.36]].map(([m, x, s]) => {
  const p = makeProp(m, 3); const holder = new THREE.Group(); holder.add(p);
  holder.rotation.y = -Math.PI / 2; holder.position.set(x, 0.4, 0); holder.scale.setScalar(s); trio.add(holder); return p;
});

// environment
const surface = new THREE.Mesh(new THREE.PlaneGeometry(300, 300), new THREE.MeshBasicMaterial({ color: '#5fb6d9', transparent: true, opacity: 0.35, side: THREE.DoubleSide }));
surface.rotation.x = -Math.PI / 2; surface.position.y = 5.2; scene.add(surface);
const plGeo = new THREE.BufferGeometry();
plGeo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(Array.from({ length: 1800 }, (_, i) => [-30 + rnd() * 50, -8 + rnd() * 13, -12 + rnd() * 20][i % 3])), 3));
scene.add(new THREE.Points(plGeo, new THREE.PointsMaterial({ size: 0.07, map: dotTex, color: '#7fc8e8', transparent: true, opacity: 0.55, depthWrite: false })));

// ---------- labels ----------
const L = {};
function label(id, cls, html) { const d = document.createElement('div'); d.className = 'lbl ' + cls; d.innerHTML = html; document.getElementById('labels').appendChild(d); L[id] = d; }
function show(id, xy, a) { const d = L[id]; d.style.left = xy[0] + 'px'; d.style.top = xy[1] + 'px'; d.style.opacity = a; }
function proj(x, y, z, obj) { const v = new THREE.Vector3(x, y, z); if (obj) obj.localToWorld(v); v.project(camera); return [((v.x + 1) / 2) * W, ((1 - v.y) / 2) * H]; }
const BOTTOM = [W / 2, H - 70];
label('vida', 'pill', 'Eğik kanat = vida gibi');
label('etki', 'pill', 'Etki = tepki');
label('suGeri', 'tag blue', 'Su geri');
label('gemiIleri', 'tag green', 'Gemi ileri');
label('saft', 'pill', 'İtme şaft boyunca içeri taşınıyor');
label('baski', 'tag', 'Baskı yatağı');
label('nokta', 'pill', 'Gemiyi asıl iten nokta burası');
label('n0', 'num', '90 <span>d/d</span><small>Büyük gemi</small>');
label('n1', 'num', '250 <span>d/d</span><small>Römorkör</small>');
label('n2', 'num', '2.500 <span>d/d</span><small>Sürat teknesi</small>');
label('kav', 'pill red', 'Kavitasyon!');
label('asin', 'pill', 'Kanat yüzeyi aşınıyor');

let lookAt = new THREE.Vector3();
function look(from, to, at) { camera.position.copy(from); camera.lookAt(at); lookAt.copy(at); }
const V = (x, y, z) => new THREE.Vector3(x, y, z);
const lerpV = (a, b, k) => a.clone().lerp(b, ease(k));

// ---------- scenes (u = seconds since scene start) ----------
function hookScene(t) {
  const k = t / 4;
  look(lerpV(V(4.6, -3.6, 6.2), V(3.0, -2.6, 4.4), k), null, V(0.3, -1.2, 0));
  prop.rotation.x = -TAU * 1.3 * t; updateFlow(t, TAU * 1.3, 0.45);
}
function s1(u) {
  const ang = 0.9 - 0.4 * ease(u / 6.2), R = 9.5, tg = V(3, 0, 0);
  look(V(1.5 + Math.sin(ang) * R, 1.2, Math.cos(ang) * R), null, tg);
  helix.visible = true; helixGeo.setDrawRange(0, Math.floor((helixGeo.index.count * ease((u - 0.3) / 3.2)) / 6) * 6);
  helix.rotation.x = -TAU * 1.1 * u;
  prop.rotation.x = -TAU * 1.1 * u; updateFlow(u, TAU * 1.1, 0.35);
  show('vida', BOTTOM, ease((u - 0.4) / 0.4));
}
function s2(u) {
  look(V(-1.5, 0.5, 17), null, V(-1.5, 0.6, 0));
  ship.position.x = -0.55 * u;
  prop.rotation.x = -TAU * 1.1 * u; updateFlow(u, TAU * 1.1, 0.5);
  const a1 = ease((u - 0.6) / 0.6), a2 = ease((u - 1.2) / 0.6);
  waterArrow.visible = a1 > 0; waterArrow.scale.set(Math.max(a1, 1e-3), 1, 1);
  shipArrow.visible = a2 > 0; shipArrow.scale.set(Math.max(a2, 1e-3), 1, 1);
  show('suGeri', proj(4.4, -3.5, 0), a1); show('gemiIleri', proj(-5, 4.1, 3.8), a2);
  show('etki', BOTTOM, ease((u - 2.0) / 0.4));
}
function ghostHull() { hullMat.opacity = 0.18; hullMat.depthWrite = false; hullEdges.material.opacity = 0.6; }
function pulses(u) {
  rings.forEach((r, k) => { r.visible = true; r.position.x = 0.3 + frac(u * 0.35 + k / 3) * (BEARING_X - 0.3); });
}
function s3(u) {
  ghostHull(); flow.visible = false;
  const k = u / 6.2; look(lerpV(V(-1, 3, 12), V(-9, 3, 12), k), null, lerpV(V(-4, 0, 0), V(-10, 0, 0), k));
  prop.rotation.x = -TAU * 1.1 * u; pulses(u);
  bearingMat.emissiveIntensity = 0.4 * ease((u - 2) / 2);
  show('saft', BOTTOM, ease((u - 0.4) / 0.4));
}
function s4(u) {
  ghostHull(); flow.visible = false;
  look(lerpV(V(-8.5, 2.2, 7.5), V(-10, 1.8, 5.5), u / 6), null, V(BEARING_X, 0.6, 0));
  prop.rotation.x = -TAU * 1.1 * u; pulses(u + 6.2);
  bearingMat.emissiveIntensity = u > 0.5 ? 0.9 + 0.5 * Math.sin(u * 6) : 0.4;
  upArrows.forEach((a, k) => { const s = ease((u - 1.0 - k * 0.2) / 0.5); a.visible = s > 0; a.scale.set(Math.max(s, 1e-3) * 0.6, 0.6, 0.6); });
  show('baski', proj(BEARING_X, -2.3, 0), ease((u - 0.3) / 0.4));
  show('nokta', BOTTOM, ease((u - 0.6) / 0.4));
}
function s5(u) {
  ship.visible = false; trio.visible = true;
  look(V(0.2 + 0.4 * Math.sin(u * 0.5), 0.2, 13), null, V(0.2, -0.1, 0));
  [0.35, 1.0, 4.4].forEach((rev, i) => (trioProps[i].rotation.x = -TAU * rev * u));
  [-3.3, 0.6, 3.6].forEach((x, i) => show('n' + i, proj(x, -2.5, 0), ease((u - 0.3 - i * 0.35) / 0.4)));
}
function s6(u) {
  look(lerpV(V(4.2, -0.6, 4.4), V(3.4, -0.5, 3.6), u / 6.4), null, V(0.9, 0.2, 0));
  const om = TAU * 2.6; prop.rotation.x = -om * u; updateFlow(u, om, 0.8);
  bubbles.visible = true; updateBubbles(u, om, 0.75 * ease(u / 1.2));
  const n = Math.floor(ease((u - 2.5) / 3) * pits.length); pits.forEach((p, i) => (p.visible = i < n));
  show('kav', [W / 2, 70], ease((u - 0.4) / 0.4));
  show('asin', BOTTOM, ease((u - 2.6) / 0.4));
}


// ---------- cutaway extras (full-screen interstitial shots) ----------
const dark = new THREE.MeshStandardMaterial({ color: '#0b1120', roughness: 0.8 });
const human = new THREE.Group(); scene.add(human);
[[new THREE.CapsuleGeometry(0.09, 0.32, 4, 12), 0, 0.27, 0, 0], [new THREE.SphereGeometry(0.075, 16, 12), 0, 0.58, 0, 0],
 [new THREE.CapsuleGeometry(0.04, 0.2, 4, 8), 0, 0.03, -0.05, 0], [new THREE.CapsuleGeometry(0.04, 0.2, 4, 8), 0, 0.03, 0.05, 0],
 [new THREE.CapsuleGeometry(0.035, 0.22, 4, 8), 0, 0.33, -0.13, -0.3], [new THREE.CapsuleGeometry(0.035, 0.22, 4, 8), 0, 0.33, 0.13, 0.3]]
  .forEach(([g, x, y, z, rx]) => { const m = new THREE.Mesh(g, dark); m.position.set(x, y, z); m.rotation.x = rx; human.add(m); });
human.position.set(1.3, -0.6, 1.6);

const cutRings = Array.from({ length: 9 }, (_, i) => { const r = new THREE.Mesh(rings[0].geometry, glowMat); r.rotation.y = Math.PI / 2; r.position.x = -0.8 - 1.35 * i; ship.add(r); return r; });
const shockMat = new THREE.MeshBasicMaterial({ color: '#ffd24a', transparent: true });
const shock = new THREE.Mesh(new THREE.TorusGeometry(0.8, 0.05, 12, 64), shockMat); shock.rotation.y = Math.PI / 2; shock.position.x = BEARING_X; ship.add(shock);

const boat = new THREE.Group(); scene.add(boat);
const boatProp = makeProp(redMat, 3); boatProp.rotation.y = -0.5; boat.add(boatProp); boat.scale.setScalar(1.6);
const speed = new THREE.Group(); scene.add(speed);
const lineMat = new THREE.MeshBasicMaterial({ color: '#dff6ff', transparent: true, opacity: 0.45 });
const lines = Array.from({ length: 40 }, () => { const m = new THREE.Mesh(new THREE.BoxGeometry(2 + rnd() * 4, 0.025, 0.025), lineMat); m.position.set(0, -3.5 + rnd() * 7, -4 + rnd() * 5); m.userData.s = rnd(); speed.add(m); return m; });

const MACRO = V0 => V0.add(new THREE.Vector3(0, -60, 0));
const macro = new THREE.Group(); macro.position.set(0, -60, 0); scene.add(macro);
const plate = new THREE.Mesh(new THREE.BoxGeometry(8, 0.2, 8), bronze); plate.position.y = -0.1; macro.add(plate);
const bubble = new THREE.Mesh(new THREE.SphereGeometry(1, 48, 32), new THREE.MeshStandardMaterial({ color: '#e6f7ff', metalness: 0.2, roughness: 0.04, transparent: true, opacity: 0.5, envMapIntensity: 2.5 }));
macro.add(bubble);
const jet = new THREE.Mesh(new THREE.SphereGeometry(1, 24, 16), new THREE.MeshBasicMaterial({ color: '#ffffff', transparent: true })); macro.add(jet);
const pit = new THREE.Mesh(new THREE.CircleGeometry(0.22, 32), new THREE.MeshBasicMaterial({ color: '#2a1a05' })); pit.rotation.x = -Math.PI / 2; pit.position.y = 0.003; macro.add(pit);
const minis = Array.from({ length: 10 }, () => { const m = new THREE.Mesh(bubble.geometry, bubble.material); m.userData.p = [(rnd() - 0.5) * 3, (rnd() - 0.5) * 2, 0.03 + rnd() * 0.08]; macro.add(m); return m; });

const bigShip = new THREE.Group(); scene.add(bigShip);
const bp = new THREE.Shape();
[[-116, 10], [2, 10], [2, 3.4], [1.0, 2.0], [-1.6, 1.3], [-3.4, 0.3], [-5.2, -1.7], [-98, -2.4], [-106, -1], [-112, 4]].forEach(([x, y], i) => (i ? bp.lineTo(x, y) : bp.moveTo(x, y)));
const bigGeo = new THREE.ExtrudeGeometry(bp, { depth: 14, bevelEnabled: true, bevelThickness: 0.8, bevelSize: 0.6, bevelSegments: 3 }); bigGeo.translate(0, 0, -7);
bigShip.add(new THREE.Mesh(bigGeo, new THREE.MeshStandardMaterial({ color: '#22324d', metalness: 0.3, roughness: 0.6 })));
const PAL = ['#c0392b', '#2e86c1', '#f39c12', '#27ae60', '#7f8c8d', '#d35400'].map((c) => new THREE.Color(c));
const slots = [];
for (let x = -98; x <= -16; x += 2.7) for (let z = -5.4; z <= 5.4; z += 2.7) { const h = 1 + Math.floor(rnd() * 3); for (let y = 0; y < h; y++) slots.push([x, 11.3 + y * 2.5, z]); }
const boxes = new THREE.InstancedMesh(new THREE.BoxGeometry(2.5, 2.4, 2.5), new THREE.MeshStandardMaterial({ roughness: 0.7 }), slots.length);
slots.forEach((p, i) => { dummy.position.set(...p); dummy.scale.setScalar(1); dummy.updateMatrix(); boxes.setMatrixAt(i, dummy.matrix); boxes.setColorAt(i, PAL[Math.floor(rnd() * PAL.length)]); });
bigShip.add(boxes);
const bridge = new THREE.Mesh(new THREE.BoxGeometry(6, 9, 13), new THREE.MeshStandardMaterial({ color: '#e5e7eb', roughness: 0.6 })); bridge.position.set(-9, 14.5, 0); bigShip.add(bridge);
const funnel = new THREE.Mesh(new THREE.CylinderGeometry(1.3, 1.5, 6, 24), new THREE.MeshStandardMaterial({ color: '#b91c1c' })); funnel.position.set(-3.5, 15, 0); bigShip.add(funnel);
const SKY = new THREE.Color('#8ecae6');

const easeOut = (x) => 1 - (1 - clamp01(x)) ** 3;
const fly = (a, b, k) => a.clone().lerp(b, clamp01(k));
function c1(u) { // scale shock: fly along hull to a tiny diver beside the propeller
  const k = easeOut(u / 1.4); human.visible = true;
  look(fly(V(-22, 1.5, 10), V(2.8, -0.7, 4.8), k), null, fly(V(-15, 0, 0), V(0.9, -0.1, 0), k));
  prop.rotation.x = -TAU * 1.2 * u; updateFlow(u, TAU * 1.2, 0.45);
}
function c2(u) { // ride through the wake vortex, rolling
  const k = u / 1.4; camera.up.set(0, Math.cos(u * 2.4), Math.sin(u * 2.4));
  look(V(10 - 6 * easeOut(k), 0.15, 0.25), null, V(0, 0, 0));
  prop.rotation.x = -TAU * 1.6 * u; updateFlow(u, TAU * 1.6, 0.7);
}
function c3(u) { // x-ray dive into the hull
  const k = easeOut(u / 1.4), g = ease((u - 0.15) / 0.6);
  hullMat.opacity = 1 - 0.85 * g; hullMat.depthWrite = g < 0.5; hullEdges.material.opacity = 0.6 * g; flow.visible = false;
  look(fly(V(-3, 7, 15), V(-4, 0.9, 2.2), k), null, fly(V(-4, 1, 0), V(-10, 0.3, 0), k));
  prop.rotation.x = -TAU * 1.1 * u;
}
function c4(u) { // tunnel run along the shaft to the glowing bearing
  ghostHull(); flow.visible = false; cutRings.forEach((r) => (r.visible = true));
  look(V(-0.5 - 11 * ease(u / 1.4), 1.35, 1.1), null, V(-15, 0.35, 0));  // pass beside the rings, never through them
  bearingMat.emissiveIntensity = 1.6 * ease((u - 0.8) / 0.4); prop.rotation.x = -TAU * 1.1 * u;
}
function c5(u) { // impact on the thrust bearing: shake + shockwave
  ghostHull(); flow.visible = false; const hit = 0.35, s = u > hit ? Math.exp(-(u - hit) * 6) : 0, sh = 0.3 * s;
  look(V(-9.5 + sh * Math.sin(u * 90), 1.6 + sh * Math.cos(u * 77), 5.2), null, V(BEARING_X, 0.5, 0));
  rings[0].visible = u < hit; rings[0].position.x = -5 + (BEARING_X + 5) * (u / hit);
  bearingMat.emissiveIntensity = u < hit ? 0.5 : 0.6 + 3 * s;
  shock.visible = u > hit; shock.scale.setScalar(1 + (u - hit) * 9); shockMat.opacity = Math.max(0, 1 - (u - hit) / 0.8);
  upArrows.forEach((a) => { a.visible = u > hit; a.scale.set(0.6, 0.6, 0.6); });
  prop.rotation.x = -TAU * 1.1 * u;
}
function c6(u) { // speedboat propeller whips across
  ship.visible = false; boat.visible = speed.visible = true;
  boat.position.set(-12 + 24 * ease(u / 1.4), 0, 0); boatProp.rotation.x = -TAU * 2.7 * u;
  lines.forEach((m) => (m.position.x = 15 - frac(m.userData.s + u * 2.2) * 30));
  look(V(0, 0.5, 9), null, V(0, 0, 0));
}
function c7(u) { // macro: one cavitation bubble grows, collapses, leaves a pit
  ship.visible = false; macro.visible = true; const grow = 0.85;
  const r = u < grow ? 0.06 + 0.55 * easeOut(u / grow) : 0.61 * Math.max(0, 1 - (u - grow) / 0.07);
  bubble.scale.setScalar(Math.max(r, 1e-3)); bubble.position.y = Math.max(r, 0) * 0.85;
  minis.forEach((m) => { const [x, z, s] = m.userData.p; m.position.set(x, s, z); m.scale.setScalar(u < grow ? s * easeOut(u / 0.5) : 1e-3); });
  const j = (u - grow) / 0.25; jet.visible = j > 0 && j < 1; jet.scale.setScalar(0.05 + 0.5 * j); jet.material.opacity = 1 - j; jet.position.y = 0.05;
  pit.visible = u > grow + 0.04;
  look(MACRO(V(0.3 * Math.sin(u), 1.0 - 0.1 * u, 2.6 - 0.5 * u)), null, MACRO(V(0, 0.3, 0)));
}
function c8(u) { // pull back and up: the whole ship sails away
  const k = ease(u / 1.4); hull.visible = false; bigShip.visible = true;
  bigShip.position.x = ship.position.x = -2.5 * u;
  look(fly(V(5, -1.5, 8), V(32, 30, 78), k), null, fly(V(0, 0, 0), V(-45, 4, 0), k));
  prop.rotation.x = -TAU * 1.1 * u; updateFlow(u, TAU * 1.1, 0.45);
}
const CUT_T = [5, 10, 15, 20, 25, 30, 35, 40], CUT_D = 1.4, CUTS = [c1, c2, c3, c4, c5, c6, c7, c8];

// ---------- visual styles: ?style=real | toon | blueprint (default: original look) ----------
const STYLE = new URLSearchParams(location.search).get('style') || 'base';
let composer = null, outline = null, bokeh = null, shafts = [];
function swapMaterials(make) {
  const memo = new Map();
  scene.traverse((o) => {
    if (!(o.isMesh || o.isInstancedMesh) || o.isLineSegments) return;
    if (!memo.has(o.material)) memo.set(o.material, make(o.material, o));
    o.material = memo.get(o.material);
  });
}
function noiseTex(size, lo, hi) {
  const c = document.createElement('canvas'); c.width = c.height = size; const x = c.getContext('2d'), img = x.createImageData(size, size);
  for (let i = 0; i < size * size; i++) { const v = lo + (hi - lo) * rnd(); img.data.set([v, v, v, 255], i * 4); }
  x.putImageData(img, 0, 0); const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(6, 6); return t;
}
if (STYLE === 'real') {
  const deep = new THREE.Color('#04202f'); WATER.copy(deep); scene.background = deep; scene.fog.color.copy(deep); scene.fog.density = 0.042;
  hullMat.color.set('#2b3340'); hullMat.roughnessMap = noiseTex(256, 120, 255); hullMat.roughness = 0.85; hullMat.metalness = 0.25;
  bronze.roughness = 0.2; bronze.metalness = 1.0; bronze.color.set('#d99a2b'); steel.roughness = 0.25;
  sun.intensity = 3.2; sun.color.set('#cfefff');
  const shaftMat = new THREE.MeshBasicMaterial({ color: '#9fe3ff', transparent: true, opacity: 0.06, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide });
  for (let i = 0; i < 9; i++) { const m = new THREE.Mesh(new THREE.ConeGeometry(1.2 + rnd() * 1.6, 26, 24, 1, true), shaftMat); m.position.set(-24 + i * 5.5, -7.5, -6 + rnd() * 10); m.rotation.z = 0.18; m.userData.p = rnd() * 6; scene.add(m); shafts.push(m); }
  composer = new EffectComposer(renderer); composer.addPass(new RenderPass(scene, camera));
  bokeh = new BokehPass(scene, camera, { focus: 8, aperture: 0.0012, maxblur: 0.006 }); composer.addPass(bokeh);
  composer.addPass(new UnrealBloomPass(new THREE.Vector2(W, H), 0.35, 0.6, 0.85)); composer.addPass(new OutputPass());
} else if (STYLE === 'toon') {
  const g = new Uint8Array([70, 150, 255]); const grad = new THREE.DataTexture(g, 3, 1, THREE.RedFormat); grad.needsUpdate = true;
  const palette = { '#f2a623': '#ffbe0b', '#33445e': '#3a6ff7', '#9aa7b8': '#e9ecef', '#4b5870': '#8338ec', '#6b7488': '#fb5607', '#22324d': '#3a6ff7' };
  swapMaterials((m) => {
    if (!m.isMeshStandardMaterial) return m;
    const hex = '#' + m.color.getHexString(); const t = new THREE.MeshToonMaterial({ color: palette[hex] || m.color, gradientMap: grad, transparent: m.transparent, opacity: m.opacity, emissive: m.emissive, emissiveIntensity: m.emissiveIntensity });
    Object.defineProperty(m, 'opacity', { set: (v) => (t.opacity = v), get: () => t.opacity }); // keep scene code that fades the old material working
    Object.defineProperty(m, 'emissiveIntensity', { set: (v) => (t.emissiveIntensity = v), get: () => t.emissiveIntensity });
    return t;
  });
  WATER.set('#1ea7d6'); scene.background = WATER; scene.fog.color.copy(WATER); scene.fog.density = 0.016;
  outline = new OutlineEffect(renderer, { defaultThickness: 0.014, defaultColor: [0, 0, 0] });
} else if (STYLE === 'blueprint') {
  glowMat.emissiveIntensity = 0.7;  // bloom already adds glow; full intensity blows out the frame
  const ringWire = new THREE.MeshBasicMaterial({ color: '#fde047', wireframe: true, transparent: true, opacity: 0.8 });
  cutRings.forEach((r) => (r.material = ringWire));  // stacked glowing rings bloom into a white-out in the tunnel shot
  WATER.set('#071a33'); scene.background = WATER; scene.fog.color.copy(WATER); scene.fog.density = 0.012;
  const fill = new THREE.MeshBasicMaterial({ color: '#0d2b52', transparent: true, opacity: 0.35, depthWrite: false });
  const cyan = new THREE.LineBasicMaterial({ color: '#7dd3fc' }), gold = new THREE.LineBasicMaterial({ color: '#fde047' });
  const keep = new Set([glowMat, shockMat, jet.material, lineMat]);
  scene.traverse((o) => {
    if (!o.isMesh || o.isInstancedMesh || keep.has(o.material) || o.material.isMeshBasicMaterial && o.material.blending === THREE.AdditiveBlending) return;
    const hot = o.material === bronze || o.material === redMat || o.material === blueMat;
    o.add(new THREE.LineSegments(new THREE.EdgesGeometry(o.geometry, o.geometry.type === 'CylinderGeometry' ? 1 : 22), hot ? gold : cyan));
    if (!o.userData.keepMat) o.material = fill;
  });
  [bubbles, boxes].forEach((m) => (m.material = new THREE.MeshBasicMaterial({ color: '#7dd3fc', wireframe: true, transparent: true, opacity: 0.6 })));
  const grid = new THREE.GridHelper(200, 100, '#1e6fb8', '#123f6e'); grid.position.y = -6; scene.add(grid);
  const back = new THREE.GridHelper(200, 100, '#1e6fb8', '#0f355e'); back.rotation.x = Math.PI / 2; back.position.z = -12; scene.add(back);
  composer = new EffectComposer(renderer); composer.addPass(new RenderPass(scene, camera));
  composer.addPass(new UnrealBloomPass(new THREE.Vector2(W, H), 0.9, 0.5, 0.1)); composer.addPass(new OutputPass());
}
function renderFrame(t) {
  shafts.forEach((m) => { m.rotation.z = 0.18 + 0.05 * Math.sin(t * 0.7 + m.userData.p); m.visible = camera.position.y < surface.position.y; });
  if (bokeh) bokeh.uniforms.focus.value = camera.position.distanceTo(lookAt);
  if (composer) composer.render(); else if (outline) outline.render(scene, camera); else renderer.render(scene, camera);
}

const B = [4.0, 10.25, 16.55, 22.75, 28.85, 33.9, 40.35];
const SCENES = [s1, s2, s3, s4, s5, s6];
window.renderAt = (t) => {
  for (const k in L) L[k].style.opacity = 0;
  ship.visible = true; ship.position.set(0, 0, 0); trio.visible = false;
  hullMat.opacity = 1; hullMat.depthWrite = true; hullEdges.material.opacity = 0;
  [helix, waterArrow, shipArrow, bubbles, ...rings, ...upArrows].forEach((o) => (o.visible = false));
  pits.forEach((p) => (p.visible = false)); flow.visible = true; bearingMat.emissiveIntensity = 0;
  [human, boat, speed, macro, bigShip, shock, ...cutRings].forEach((o) => (o.visible = false)); hull.visible = true;
  camera.up.set(0, 1, 0); bigShip.position.x = 0;
  if (cut) {
    const k = CUT_T.findIndex((c) => t >= c && t < c + CUT_D), u = t - CUT_T[Math.max(k, 0)];
    CUTS[Math.max(k, 0)](u);
    document.getElementById('fade').style.opacity = 1 - clamp01(Math.min(u, CUT_D - u) / 0.12);
    const above = camera.position.y > surface.position.y;
    scene.background = above ? SKY : WATER; scene.fog.color.copy(above ? SKY : WATER); scene.fog.density = above ? 0.004 : 0.03;
    surface.material.color.set(above ? '#0f4c6e' : '#5fb6d9'); surface.material.opacity = above ? 0.93 : 0.35;
    if (STYLE === 'blueprint') { scene.background = WATER; scene.fog.color.copy(WATER); surface.material.color.set('#1e6fb8'); surface.material.opacity = 0.25; }
    renderer.toneMappingExposure = STYLE === 'real' && above ? 0.7 : 1;
  } else if (full) hookScene(t);
  else {
    const i = Math.max(0, Math.min(5, B.findIndex((b, j) => t >= b && t < B[j + 1])));
    SCENES[i](t - B[i]);
    document.getElementById('fade').style.opacity = 1 - clamp01(Math.min(...B.map((b) => Math.abs(t - b))) / 0.22);
  }
  renderFrame(t);
};
