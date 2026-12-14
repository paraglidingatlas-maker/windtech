// Icaro concept v4: clean 3D "product render" of a hang glider (three.js). One instance per host element.
import * as THREE from 'three';

export const MODELS = {
  laminar: { span: 10.43, sweep: 2.35, root: 2.05, tip: 0.55, billow: 0.1 },
  alto:    { span: 9.9,  sweep: 2.9, root: 2.35, tip: 0.78, billow: 0.17 },
  piuma:   { span: 9.3,  sweep: 3.1, root: 2.6,  tip: 1.0,  billow: 0.24 },
};

function surface(m, u, v) {
  const s = Math.abs(u);
  const chord = m.root * (1 - s) + m.tip * s - 0.25 * Math.sin(Math.PI * s) * (1 - s);
  const z = 0.15 - s * m.sweep - v * chord;
  let y = s * 0.18 + m.billow * Math.sin(Math.PI * Math.min(1, v * 1.15)) * (1 - 0.55 * s) - s * s * v * 0.35;
  return new THREE.Vector3(u * m.span / 2, y, z);
}
function zoneOf(u, v) {
  const s = Math.abs(u);
  if (v < 0.17 || s > 0.965) return 'le';
  if (Math.abs(s - 0.5) < 0.016) return 'seam';
  return s < 0.5 ? 'inner' : 'outer';
}

export class Glider {
  constructor(host, { model = 'alto', colors = { le: '#1d1d1f', inner: '#ff6a13', outer: '#ff6a13' }, spin = 0.25, sway = 0, yaw0 = -0.7, distance = 17, view = [-0.55, 0.62, 0.56] } = {}) {
    this.sway = sway; this.t = 0; this.yaw0 = yaw0;
    this.host = host; this.model = model; this.colors = { ...colors }; this.spin = spin; this.distance = distance; this.yaw = 0; this.manual = null;
    this.r = new THREE.WebGLRenderer({ antialias: true, alpha: true });
    this.r.setPixelRatio(Math.min(devicePixelRatio, 2));
    this.r.outputColorSpace = THREE.SRGBColorSpace;
    host.appendChild(this.r.domElement);
    this.scene = new THREE.Scene();
    this.cam = new THREE.PerspectiveCamera(30, 1, 0.1, 200);
    this.view = new THREE.Vector3(...view).normalize();
    this.scene.add(new THREE.HemisphereLight(0xffffff, 0x9a9aa2, 1.45));
    const key = new THREE.DirectionalLight(0xffffff, 1.35); key.position.set(-5, 12, 7); this.scene.add(key);
    const fill = new THREE.DirectionalLight(0xffffff, 0.45); fill.position.set(6, -3, -8); this.scene.add(fill);
    this.pivot = new THREE.Group(); this.scene.add(this.pivot);
    this.g = new THREE.Group(); this.g.position.z = 1.3; this.pivot.add(this.g);
    this.build();
    new ResizeObserver(() => this.resize()).observe(host); this.resize();
    this.visible = true;
    new IntersectionObserver(([e]) => { this.visible = e.isIntersecting; }, { rootMargin: '100px' }).observe(host);
    this.reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
    let last = performance.now();
    this.r.setAnimationLoop((now) => {
      const dt = Math.min(0.05, (now - last) / 1000); last = now;
      if (!this.visible) return;
      if (this.manual !== null) this.yaw += (this.manual - this.yaw) * 0.12;
      else if (!this.reduce && this.sway) { this.t += dt; this.yaw = this.yaw0 + Math.sin(this.t * 0.35) * this.sway; }
      else if (!this.reduce) this.yaw += dt * this.spin;
      this.pivot.rotation.y = this.yaw;
      if (!this.reduce) this.g.position.y = Math.sin(now / 1400) * 0.06;
      this.r.render(this.scene, this.cam);
    });
    this.enableDrag();
  }
  enableDrag() {
    const el = this.r.domElement; let x0 = null, y0 = 0;
    el.style.touchAction = 'pan-y'; el.style.cursor = 'grab';
    el.addEventListener('pointerdown', (e) => { x0 = e.clientX; y0 = this.yaw; this.manual = this.yaw; el.setPointerCapture(e.pointerId); el.style.cursor = 'grabbing'; });
    el.addEventListener('pointermove', (e) => { if (x0 !== null) this.manual = y0 + (e.clientX - x0) * 0.01; });
    const up = () => { x0 = null; el.style.cursor = 'grab'; setTimeout(() => { if (x0 === null && !this.locked) { this.yaw = this.manual ?? this.yaw; this.manual = null; } }, 1200); };
    el.addEventListener('pointerup', up); el.addEventListener('pointercancel', up);
  }
  setYaw(rad) { this.locked = true; this.manual = rad; }
  resize() {
    const w = this.host.clientWidth, h = this.host.clientHeight; if (!w || !h) return;
    this.r.setSize(w, h, false); this.cam.aspect = w / h;
    const d = this.distance * (w < 600 ? Math.max(1.2, 1.75 / Math.min(1.6, w / h)) : Math.max(1, 1.15 / Math.min(1.6, w / h)));
    this.cam.position.copy(this.view).multiplyScalar(d); this.cam.lookAt(0, -0.5, 0);
    this.cam.updateProjectionMatrix();
  }
  setModel(m) { this.model = m; this.build(); }
  setColors(c) { Object.assign(this.colors, c); this.paint(); }
  build() {
    const m = MODELS[this.model]; this.g.clear();
    const NU = 120, NV = 30, pos = [], zones = [];
    for (let i = 0; i < NU; i++) for (let j = 0; j < NV; j++) {
      const u0 = -1 + 2 * i / NU, u1 = -1 + 2 * (i + 1) / NU, v0 = j / NV, v1 = (j + 1) / NV;
      const a = surface(m, u0, v0), b = surface(m, u1, v0), c = surface(m, u1, v1), d = surface(m, u0, v1);
      const z = zoneOf((u0 + u1) / 2, (v0 + v1) / 2); pos.push(a, b, c, a, c, d); zones.push(z, z);
    }
    const geo = new THREE.BufferGeometry().setFromPoints(pos);
    geo.setAttribute('color', new THREE.Float32BufferAttribute(new Float32Array(pos.length * 3), 3));
    geo.computeVertexNormals(); geo.userData.zones = zones;
    this.sail = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ vertexColors: true, side: THREE.DoubleSide, roughness: 0.55, metalness: 0.04 }));
    this.g.add(this.sail);
    const bp = [];
    for (let k = 1; k < 14; k++) { const u = (k / 14) * 0.94; for (const sg of [-1, 1]) for (let j = 0; j < 12; j++) { const p0 = surface(m, sg * u, 0.05 + j * 0.075), p1 = surface(m, sg * u, 0.05 + (j + 1) * 0.075); p0.y += 0.012; p1.y += 0.012; bp.push(p0, p1); } }
    this.g.add(new THREE.LineSegments(new THREE.BufferGeometry().setFromPoints(bp), new THREE.LineBasicMaterial({ color: 0x000000, transparent: true, opacity: 0.16 })));
    const metal = new THREE.MeshStandardMaterial({ color: 0xd8dbe0, metalness: 0.9, roughness: 0.25 });
    const dark = new THREE.MeshStandardMaterial({ color: 0x1d1d1f, roughness: 0.5 });
    const tube = (a, b, r = 0.035, mat = metal) => { const d = new THREE.Vector3().subVectors(b, a), l = d.length(); const t = new THREE.Mesh(new THREE.CylinderGeometry(r, r, l, 12), mat); t.position.copy(a).addScaledVector(d, 0.5); t.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize()); this.g.add(t); };
    const keelEnd = new THREE.Vector3(0, -0.05, 0.15 - m.root - 0.35);
    tube(new THREE.Vector3(0, 0.02, 0.25), keelEnd, 0.04);
    const apex = new THREE.Vector3(0, -0.08, -0.85), bl = new THREE.Vector3(-0.78, -1.85, -0.35), br = new THREE.Vector3(0.78, -1.85, -0.35);
    tube(apex, bl, 0.03); tube(apex, br, 0.03); tube(bl, br, 0.028, dark);
    const wire = new THREE.LineBasicMaterial({ color: 0x1d1d1f, transparent: true, opacity: 0.3 });
    const lt = surface(m, -0.55, 0.02), rt = surface(m, 0.55, 0.02), nose = new THREE.Vector3(0, 0, 0.2);
    this.g.add(new THREE.LineSegments(new THREE.BufferGeometry().setFromPoints([bl, lt, br, rt, bl, nose, br, nose, bl, keelEnd, br, keelEnd]), wire));
    const pod = new THREE.Mesh(new THREE.CapsuleGeometry(0.23, 1.35, 8, 16), dark); pod.rotation.x = Math.PI / 2 - 0.08; pod.position.set(0, -1.32, -1.25); this.g.add(pod);
    const head = new THREE.Mesh(new THREE.SphereGeometry(0.17, 24, 16), new THREE.MeshStandardMaterial({ color: 0xf5f5f7, metalness: 0.5, roughness: 0.2 })); head.position.set(0, -1.26, -0.38); this.g.add(head);
    this.paint();
  }
  paint() {
    const zs = this.sail.geometry.userData.zones, col = this.sail.geometry.attributes.color, c = new THREE.Color();
    const map = { ...this.colors, seam: '#f5f5f7' };
    for (let t = 0; t < zs.length; t++) { c.set(map[zs[t]]).convertSRGBToLinear(); for (let k = 0; k < 3; k++) col.setXYZ(t * 3 + k, c.r, c.g, c.b); }
    col.needsUpdate = true;
  }
}
