// Icaro 2000 concept v3: 3D sail colour chooser (three.js)
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

const host = document.getElementById('glider-view');
const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

const PALETTE = {
  Orange: '#ff7a1a', Red: '#e0252e', Yellow: '#ffd400', Lime: '#c6ff3d', Green: '#14924a',
  Cyan: '#0bd3ff', Blue: '#2f4bff', Navy: '#0d1b52', Black: '#15171d', Silver: '#a3abb9', White: '#f2f3f7',
};
const MODELS = {
  laminar: { name: 'Laminar', cls: 'Competition, open class', span: 10.4, sweep: 2.7, root: 2.15, tip: 0.62, billow: 0.12,
             spec: [['Class', 'Competition'], ['Pedigree', 'World champion'], ['Sail', 'Made 100% in Italy'], ['Built in', 'Laveno, Italy']] },
  alto:    { name: 'Alto', cls: 'Advanced intermediate, sport class 1', span: 9.9, sweep: 2.9, root: 2.35, tip: 0.78, billow: 0.17,
             spec: [['Class', 'Sport class 1'], ['Certification', 'DHV 2-3'], ['Designers', 'Ruhmer &amp; Ciech'], ['Sail cloth', '4 options']] },
  piuma:   { name: 'Piuma 2025', cls: 'Recreational, the fun glider', span: 9.3, sweep: 3.1, root: 2.6, tip: 1.0, billow: 0.24,
             spec: [['Class', 'Recreational'], ['Character', 'Light &amp; forgiving'], ['For', 'Fun flying'], ['Built in', 'Laveno, Italy']] },
};
const PRESETS = {
  factory: { le: '#15171d', inner: '#ff7a1a', outer: '#ff7a1a' },
  tricolore: { le: '#14924a', inner: '#f2f3f7', outer: '#e0252e' },
  stealth: { le: '#15171d', inner: '#a3abb9', outer: '#15171d' },
};
const state = { model: 'alto', le: '#15171d', inner: '#ff7a1a', outer: '#ff7a1a' };

/* ---------- UI ---------- */
const $ = (s) => document.querySelector(s);
const chipsHTML = Object.entries(PALETTE).map(([n, c]) => `<button data-c="${c}" style="background:${c}" aria-label="${n}" title="${n}"></button>`).join('');
document.querySelectorAll('[data-zone]').forEach((z) => {
  z.innerHTML = chipsHTML;
  z.addEventListener('click', (e) => { const b = e.target.closest('button'); if (!b) return; state[z.dataset.zone] = b.dataset.c; paint(); });
});
document.querySelectorAll('[data-model]').forEach((b) => b.addEventListener('click', () => { state.model = b.dataset.model; build(); }));
document.querySelectorAll('[data-preset]').forEach((b) => b.addEventListener('click', () => {
  const k = b.dataset.preset, cols = Object.values(PALETTE);
  Object.assign(state, k === 'random' ? { le: pick(cols), inner: pick(cols), outer: pick(cols) } : PRESETS[k]);
  paint();
}));
const pick = (a) => a[Math.floor(Math.random() * a.length)];

function syncUI() {
  const m = MODELS[state.model];
  document.querySelectorAll('[data-model]').forEach((b) => b.classList.toggle('on', b.dataset.model === state.model));
  document.querySelectorAll('[data-zone]').forEach((z) => z.querySelectorAll('button').forEach((b) => b.classList.toggle('on', b.dataset.c === state[z.dataset.zone])));
  $('[data-mname]').textContent = m.name; $('[data-mclass]').innerHTML = m.cls;
  $('[data-spec]').innerHTML = m.spec.map(([k, v]) => `<div><dt>${k}</dt><dd>${v}</dd></div>`).join('');
  const code = `ICR-${m.name.split(' ')[0].toUpperCase()}-${[state.le, state.inner, state.outer].map((c) => c.slice(1).toUpperCase()).join('-')}`;
  const name = (c) => Object.keys(PALETTE).find((k) => PALETTE[k] === c) || c;
  $('[data-code]').textContent = 'Reference ' + code;
  const dt = $('[data-date]'); if (dt) dt.textContent = new Date().toLocaleDateString('it-IT');
  const body = `Hello Icaro team,\n\nI'd like a quote for this ${m.name}:\n- Leading edge: ${name(state.le)}\n- Inner panels: ${name(state.inner)}\n- Outer panels: ${name(state.outer)}\n\nDesign code: ${code}\n\nMy weight / size:\nCountry:\n`;
  $('[data-send]').href = `mailto:staff@icaro2000.com?subject=${encodeURIComponent('Sail design ' + code)}&body=${encodeURIComponent(body)}`;
}

/* ---------- 3D ---------- */
let renderer;
try { renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true }); }
catch (e) { host.insertAdjacentHTML('beforeend', '<img src="img/c-alto.jpg" alt="Icaro Alto" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover">'); syncUI(); throw e; }
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.toneMapping = THREE.NoToneMapping;
renderer.outputColorSpace = THREE.SRGBColorSpace;
host.prepend(renderer.domElement);

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(34, 1, 0.1, 200);
camera.position.set(-6.5, 9.5, 8.5);
scene.add(new THREE.HemisphereLight(0xffffff, 0x8a8478, 1.35));
const sun = new THREE.DirectionalLight(0xffffff, 1.5); sun.position.set(-6, 12, 8); scene.add(sun);
const rim = new THREE.DirectionalLight(0xfff4e0, 0.6); rim.position.set(8, -4, -10); scene.add(rim);

const controls = new OrbitControls(camera, renderer.domElement);
controls.enableZoom = false; controls.enablePan = false; controls.enableDamping = true;
controls.autoRotate = !reduce; controls.autoRotateSpeed = 0.9;
controls.minPolarAngle = 0.2; controls.maxPolarAngle = 2.3;
controls.target.set(0, -0.45, -1.35);

const glider = new THREE.Group(); scene.add(glider);
let sail, battens, frame;

function surface(m, u, v) {           // u: -1..1 across the span, v: 0 (leading edge) .. 1 (trailing edge)
  const s = Math.abs(u);
  const chord = m.root * (1 - s) + m.tip * s - 0.25 * Math.sin(Math.PI * s) * (1 - s);
  const x = u * m.span / 2;
  const zLE = 0.15 - s * m.sweep;
  const z = zLE - v * chord;
  let y = s * 0.18;                                            // slight dihedral
  y += m.billow * Math.sin(Math.PI * Math.min(1, v * 1.15)) * (1 - 0.55 * s); // sail billow
  y -= s * s * v * 0.35;                                       // washout at the tips
  return new THREE.Vector3(x, y, z);
}
function zoneOf(u, v) {
  const s = Math.abs(u);
  if (v < 0.17 || s > 0.965) return 'le';
  if (Math.abs(s - 0.5) < 0.018) return 'seam';
  if (s < 0.5) return v > 0.9 && s < 0.08 ? 'le' : 'inner';
  return 'outer';
}

function build() {
  const m = MODELS[state.model];
  glider.clear();
  const NU = 120, NV = 30, pos = [], zones = [];
  for (let i = 0; i < NU; i++) for (let j = 0; j < NV; j++) {
    const u0 = -1 + (2 * i) / NU, u1 = -1 + (2 * (i + 1)) / NU, v0 = j / NV, v1 = (j + 1) / NV;
    const a = surface(m, u0, v0), b = surface(m, u1, v0), c = surface(m, u1, v1), d = surface(m, u0, v1);
    const z = zoneOf((u0 + u1) / 2, (v0 + v1) / 2);
    pos.push(a, b, c, a, c, d); zones.push(z, z);
  }
  const g = new THREE.BufferGeometry().setFromPoints(pos);
  g.setAttribute('color', new THREE.Float32BufferAttribute(new Float32Array(pos.length * 3), 3));
  g.computeVertexNormals(); g.userData.zones = zones;
  sail = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ vertexColors: true, side: THREE.DoubleSide, roughness: 0.62, metalness: 0.05 }));
  glider.add(sail);

  // battens: thin dark lines over the top surface
  const bp = [];
  for (let k = 1; k < 14; k++) {
    const u = (k / 14) * 0.94;
    for (const sg of [-1, 1]) for (let j = 0; j < 12; j++) {
      const p0 = surface(m, sg * u, 0.05 + j * 0.075), p1 = surface(m, sg * u, 0.05 + (j + 1) * 0.075);
      p0.y += 0.012; p1.y += 0.012; bp.push(p0, p1);
    }
  }
  battens = new THREE.LineSegments(new THREE.BufferGeometry().setFromPoints(bp), new THREE.LineBasicMaterial({ color: 0x000000, transparent: true, opacity: 0.22 }));
  glider.add(battens);

  // frame, control bar and pilot
  frame = new THREE.Group();
  const metal = new THREE.MeshStandardMaterial({ color: 0xc9ced8, metalness: 0.85, roughness: 0.3 });
  const dark = new THREE.MeshStandardMaterial({ color: 0x1b1e26, roughness: 0.6 });
  const tube = (a, b, r = 0.035, mat = metal) => {
    const d = new THREE.Vector3().subVectors(b, a), l = d.length();
    const t = new THREE.Mesh(new THREE.CylinderGeometry(r, r, l, 10), mat);
    t.position.copy(a).addScaledVector(d, 0.5); t.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize()); frame.add(t);
  };
  const keelEnd = new THREE.Vector3(0, -0.05, 0.15 - m.root - 0.35);
  tube(new THREE.Vector3(0, 0.02, 0.25), keelEnd, 0.04);
  const apex = new THREE.Vector3(0, -0.08, -0.85);
  const bl = new THREE.Vector3(-0.78, -1.85, -0.35), br = new THREE.Vector3(0.78, -1.85, -0.35);
  tube(apex, bl, 0.03); tube(apex, br, 0.03); tube(bl, br, 0.028, dark);
  const wireM = new THREE.LineBasicMaterial({ color: 0x16150f, transparent: true, opacity: 0.45 });
  const lt = surface(m, -0.55, 0.02), rt = surface(m, 0.55, 0.02), nose = new THREE.Vector3(0, 0, 0.2);
  frame.add(new THREE.LineSegments(new THREE.BufferGeometry().setFromPoints([bl, lt, br, rt, bl, nose, br, nose, bl, keelEnd, br, keelEnd]), wireM));
  // pilot (prone, in a pod harness)
  const pod = new THREE.Mesh(new THREE.CapsuleGeometry(0.23, 1.35, 8, 16), dark);
  pod.rotation.x = Math.PI / 2 - 0.08; pod.position.set(0, -1.32, -1.25); frame.add(pod);
  const head = new THREE.Mesh(new THREE.SphereGeometry(0.17, 24, 16), new THREE.MeshStandardMaterial({ color: 0xf2f3f7, metalness: 0.4, roughness: 0.25 }));
  head.position.set(0, -1.26, -0.38); frame.add(head);
  frame.add(new THREE.LineSegments(new THREE.BufferGeometry().setFromPoints([apex, new THREE.Vector3(0, -1.15, -1.0)]), wireM));
  glider.add(frame);

  paint();
}

function paint() {
  if (sail) {
    const zs = sail.geometry.userData.zones, col = sail.geometry.attributes.color, c = new THREE.Color();
    const map = { le: state.le, inner: state.inner, outer: state.outer, seam: '#f2f3f7' };
    for (let t = 0; t < zs.length; t++) {
      c.set(map[zs[t]]).convertSRGBToLinear();
      for (let k = 0; k < 3; k++) col.setXYZ(t * 3 + k, c.r, c.g, c.b);
    }
    col.needsUpdate = true;
  }
  syncUI();
}

function resize() {
  const w = host.clientWidth, h = host.clientHeight;
  renderer.setSize(w, h, false); camera.aspect = w / h;
  const d = w < 600 ? 16 : 19; camera.position.sub(controls.target).setLength(d).add(controls.target);
  camera.updateProjectionMatrix();
}
new ResizeObserver(resize).observe(host);

let visible = true, t0 = performance.now();
new IntersectionObserver(([e]) => { visible = e.isIntersecting; }).observe(host);
renderer.setAnimationLoop((now) => {
  if (!visible) return;
  const t = (now - t0) / 1000;
  if (!reduce) { glider.position.y = Math.sin(t * 0.9) * 0.08; glider.rotation.z = Math.sin(t * 0.6) * 0.03; }
  controls.update(); renderer.render(scene, camera);
});

build(); resize();
