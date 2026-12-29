/* Hero options: four 3D scenes for the home page hero.
   Two transparent WebGL layers share one camera: the back layer sits behind the
   giant word, the front layer in front of it, so objects pass through the type.
   Objects answer the pointer with a small, smoothed turn and drift slowly; under
   prefers-reduced-motion each scene renders once and stays still. */
import * as THREE from "three";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";
import { SVGLoader } from "three/addons/loaders/SVGLoader.js";
import { MARK_RED, MARK_NAVY } from "./mark-paths.js";
import { ruby } from "./gem.js";

const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
const NOTES = {
  1: "Ruby: cut rubies, round, oval, pear and emerald cut, catching the light as they turn",
  2: "Screens: your real product screens as floating 3D panes",
  3: "Mark: your own logo mark, extruded in 3D",
  4: "Tools: a cursor, a pen-tool path and an artboard, for what you do",
};

/* ---------- Mark in the panel's nav ---------- */
document.getElementById("mark-red").setAttribute("d", MARK_RED);
document.getElementById("mark-navy").setAttribute("d", MARK_NAVY);

/* ---------- Renderers and camera ---------- */
const camera = new THREE.PerspectiveCamera(30, 1, 0.1, 100);
camera.position.set(0, 0, 14);

const layers = ["back", "front"].map((id) => {
  const canvas = document.getElementById(id);
  const renderer = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.NeutralToneMapping; // keeps reds red
  renderer.toneMappingExposure = 1;
  const scene = new THREE.Scene();
  const pmrem = new THREE.PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
  return { id, renderer, scene };
});
const layer = (id) => layers.find((l) => l.id === id);

let items = [];   // { obj, layer, f: {x,y,z,s}, rot, spin, bob, phase }
let lights = [];
let view = { w: 1, h: 1 };

function viewSize() {
  const h = 2 * camera.position.z * Math.tan(THREE.MathUtils.degToRad(camera.fov / 2));
  return { h, w: h * camera.aspect };
}

/* Place an object by fractions of the view: x, y in -1..1, s relative to view height */
function place(item) {
  const { w, h } = view;
  const narrow = camera.aspect < 0.9;
  const s = item.f.s * h * (narrow ? 0.62 : 1);
  item.obj.scale.setScalar(s * (item.flipY ? 1 : 1));
  if (item.flipY) item.obj.scale.y = -s;
  item.obj.position.set(item.f.x * w / 2, item.f.y * h / 2, item.f.z || 0);
}

function add(obj, layerId, f, opts = {}) {
  const item = {
    obj, layer: layerId, f,
    rot: new THREE.Euler(...(opts.rot || [0, 0, 0])),
    spin: new THREE.Vector3(...(opts.spin || [0, 0.08, 0])),
    bob: opts.bob ?? 0.05,
    phase: Math.random() * Math.PI * 2,
    flipY: opts.flipY || false,
    tilt: opts.tilt ?? 1,
  };
  item.obj.rotation.copy(item.rot);
  layer(layerId).scene.add(obj);
  items.push(item);
  place(item);
  return item;
}

function at(obj, x, y, z) { obj.position.set(x, y, z); return obj; }

function light(layerIds, make) {
  layerIds.forEach((id) => { const l = make(); layer(id).scene.add(l); lights.push(l); });
}

function clear() {
  items.forEach(({ obj }) => {
    obj.removeFromParent();
    obj.traverse((o) => {
      if (o.geometry) o.geometry.dispose();
      const mats = o.material ? (Array.isArray(o.material) ? o.material : [o.material]) : [];
      mats.forEach((m) => { if (m.map) m.map.dispose(); m.dispose(); });
    });
  });
  lights.forEach((l) => l.removeFromParent());
  items = [];
  lights = [];
}

/* Seeded random, so each option looks the same on every load */
function rng(seed) {
  let s = seed >>> 0;
  return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
}

/* ---------- 1. Ruby ---------- */
function buildRuby() {
  // Ray-traced cut rubies (see gem.js); they carry their own studio light, so no scene lights
  const gem = (cut) => {
    const pivot = new THREE.Group();
    const mesh = ruby(cut);
    mesh.scale.setScalar(0.5);
    pivot.add(mesh);
    return pivot;
  };
  add(gem("round"), "back", { x: 0.47, y: 0.48, s: 0.28 }, { rot: [0.5, 0.3, 0.25], spin: [0.03, 0.12, 0.01] });
  add(gem("oval"), "front", { x: 0.22, y: -0.04, s: 0.38 }, { rot: [0.9, -0.4, -0.5], spin: [0.02, 0.09, 0.015] });
  add(gem("pear"), "front", { x: 0.64, y: -0.16, s: 0.15 }, { rot: [0.6, 0.2, 0.9], spin: [0.05, 0.14, 0.02] });
  add(gem("emerald"), "front", { x: 0.12, y: -0.8, s: 0.28 }, { rot: [-0.6, 0.6, 0.3], spin: [0.02, 0.07, 0.02] });
  add(gem("round"), "back", { x: -0.62, y: 0.6, s: 0.13 }, { rot: [0.4, 0.8, 0.2], spin: [0.04, 0.16, 0.02] });
}

/* ---------- 2. Screens ---------- */
function buildScreens() {
  const loader = new THREE.TextureLoader();
  const screen = (file) => {
    const tex = loader.load(`../assets/hero/${file}`, () => {}, undefined, () => {});
    tex.colorSpace = THREE.SRGBColorSpace;
    tex.anisotropy = 8;
    const face = new THREE.MeshPhysicalMaterial({ map: tex, roughness: 0.32, clearcoat: 1, clearcoatRoughness: 0.08, envMapIntensity: 0.6 });
    const g = new RoundedBoxGeometry(1.28, 1, 0.035, 4, 0.025);
    return new THREE.Mesh(g, face);
  };
  light(["back", "front"], () => new THREE.HemisphereLight("#ffffff", "#0b2a66", 1.4));
  light(["back", "front"], () => at(new THREE.DirectionalLight("#ffffff", 1.6), 2, 4, 8));
  add(screen("hyke-distributor.jpg"), "front", { x: 0.26, y: -0.02, s: 0.32 }, { rot: [0.12, -0.42, 0.05], spin: [0, 0, 0], bob: 0.06 });
  add(screen("roundmenu-ios.jpg"), "back", { x: 0.52, y: 0.52, s: 0.22 }, { rot: [0.25, -0.6, -0.08], spin: [0, 0, 0], bob: 0.05 });
  add(screen("careem-now-merchant.jpg"), "front", { x: 0.08, y: -0.8, s: 0.24 }, { rot: [-0.3, 0.35, 0.06], spin: [0, 0, 0], bob: 0.05 });
  add(screen("elgrocer.jpg"), "back", { x: 0.7, y: -0.42, s: 0.16 }, { rot: [0.1, -0.75, 0.1], spin: [0, 0, 0], bob: 0.04 });
  add(screen("space-corp-okr.jpg"), "back", { x: -0.66, y: 0.7, s: 0.12 }, { rot: [0.3, 0.6, -0.05], spin: [0, 0, 0], bob: 0.04 });
}

/* ---------- 3. Mark ---------- */
function markObject(scale = 1) {
  const data = new SVGLoader().parse(`<svg xmlns="http://www.w3.org/2000/svg"><path d="${MARK_RED}"/><path d="${MARK_NAVY}"/></svg>`);
  const group = new THREE.Group();
  const mats = [
    new THREE.MeshPhysicalMaterial({ color: "#d62828", roughness: 0.22, metalness: 0.15, clearcoat: 1, clearcoatRoughness: 0.06, envMapIntensity: 1.3, side: THREE.DoubleSide }),
    new THREE.MeshPhysicalMaterial({ color: "#cfe3f5", transmission: 0.92, thickness: 3, roughness: 0.18, ior: 1.45, attenuationColor: "#7fb2dc", attenuationDistance: 2.5, clearcoat: 1, envMapIntensity: 1.5, side: THREE.DoubleSide }),
  ];
  data.paths.forEach((p, i) => {
    SVGLoader.createShapes(p).forEach((shape) => {
      const g = new THREE.ExtrudeGeometry(shape, { depth: 2.4, bevelEnabled: true, bevelThickness: 0.35, bevelSize: 0.22, bevelSegments: 6, curveSegments: 24 });
      group.add(new THREE.Mesh(g, mats[i]));
    });
  });
  const box = new THREE.Box3().setFromObject(group);
  const c = box.getCenter(new THREE.Vector3());
  const size = box.getSize(new THREE.Vector3());
  group.children.forEach((m) => m.geometry.translate(-c.x, -c.y, -c.z));
  const pivot = new THREE.Group();
  pivot.add(group);
  group.scale.setScalar(scale / size.y);
  return pivot;
}
function buildMark() {
  light(["back", "front"], () => at(new THREE.DirectionalLight("#ffffff", 2.2), 4, 6, 8));
  light(["back", "front"], () => at(new THREE.PointLight("#ff6a6a", 40, 30), -5, -3, 2));
  add(markObject(1), "front", { x: 0.3, y: -0.06, s: 0.54 }, { rot: [0.1, -0.5, 0.08], spin: [0, 0.16, 0], flipY: true, bob: 0.04 });
  add(markObject(1), "back", { x: -0.68, y: 0.66, s: 0.16 }, { rot: [0.3, 0.6, -0.2], spin: [0, -0.1, 0], flipY: true, bob: 0.05 });
  add(markObject(1), "back", { x: 0.72, y: -0.62, s: 0.13 }, { rot: [-0.2, 1.1, 0.3], spin: [0, 0.12, 0], flipY: true, bob: 0.05 });
}

/* ---------- 4. Tools ---------- */
function buildTools() {
  const clay = (color, rough = 0.5) => new THREE.MeshPhysicalMaterial({ color, roughness: rough, clearcoat: 0.4, clearcoatRoughness: 0.35, envMapIntensity: 0.9 });
  light(["back", "front"], () => new THREE.HemisphereLight("#fff6e6", "#3a2400", 1.2));
  light(["back", "front"], () => at(new THREE.DirectionalLight("#ffffff", 2.2), 3, 6, 8));

  // Cursor
  const arrow = new THREE.Shape();
  [[0, 0], [0, -4.2], [1.05, -3.15], [1.85, -5], [2.6, -4.68], [1.82, -2.85], [3.3, -2.85]].forEach(([x, y], i) => (i ? arrow.lineTo(x, y) : arrow.moveTo(x, y)));
  arrow.closePath();
  const cg = new THREE.ExtrudeGeometry(arrow, { depth: 0.7, bevelEnabled: true, bevelThickness: 0.18, bevelSize: 0.14, bevelSegments: 5 });
  cg.center();
  const cursor = new THREE.Mesh(cg, clay("#f6f2ea", 0.42));
  const cursorPivot = new THREE.Group(); cursorPivot.add(cursor); cursor.scale.setScalar(1 / 5);
  add(cursorPivot, "front", { x: 0.3, y: -0.08, s: 0.3 }, { rot: [0.2, -0.35, 0.25], spin: [0, 0.05, 0], bob: 0.06 });

  // Pen-tool path: a bezier with its anchors and handles
  const p0 = new THREE.Vector3(-2.2, -0.6, 0), c1 = new THREE.Vector3(-1.2, 1.9, 0.4), c2 = new THREE.Vector3(1.0, -2.0, -0.4), p3 = new THREE.Vector3(2.2, 0.8, 0);
  const pen = new THREE.Group();
  pen.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CubicBezierCurve3(p0, c1, c2, p3), 160, 0.1, 20), clay("#ffb020", 0.35)));
  const stick = (a, b) => new THREE.Mesh(new THREE.TubeGeometry(new THREE.LineCurve3(a, b), 1, 0.03, 10), clay("#f6f2ea"));
  pen.add(stick(p0, c1), stick(p3, c2));
  [p0, p3].forEach((p) => { const m = new THREE.Mesh(new RoundedBoxGeometry(0.42, 0.42, 0.42, 3, 0.06), clay("#f6f2ea", 0.4)); m.position.copy(p); pen.add(m); });
  [c1, c2].forEach((p) => { const m = new THREE.Mesh(new THREE.SphereGeometry(0.17, 32, 16), clay("#ffb020", 0.3)); m.position.copy(p); pen.add(m); });
  const penPivot = new THREE.Group(); penPivot.add(pen); pen.scale.setScalar(1 / 4.6);
  add(penPivot, "back", { x: 0.5, y: 0.5, s: 0.32 }, { rot: [0.25, -0.3, 0.1], spin: [0, 0.07, 0], bob: 0.05 });

  // Artboard frame with selection handles
  const frame = new THREE.Group();
  const W = 3.2, H = 2.2, T = 0.1;
  const bar = (w, h, x, y) => { const m = new THREE.Mesh(new RoundedBoxGeometry(w, h, T, 2, 0.03), clay("#3f86ff", 0.4)); m.position.set(x, y, 0); frame.add(m); };
  bar(W, T, 0, H / 2); bar(W, T, 0, -H / 2); bar(T, H, -W / 2, 0); bar(T, H, W / 2, 0);
  [[-1, -1], [-1, 1], [1, -1], [1, 1], [0, 1], [0, -1], [-1, 0], [1, 0]].forEach(([sx, sy]) => {
    const h = new THREE.Mesh(new RoundedBoxGeometry(0.3, 0.3, 0.2, 2, 0.04), clay("#f6f2ea", 0.4));
    h.position.set(sx * W / 2, sy * H / 2, 0.06); frame.add(h);
  });
  const framePivot = new THREE.Group(); framePivot.add(frame); frame.scale.setScalar(1 / 3.2);
  add(framePivot, "front", { x: 0.08, y: -0.8, s: 0.28 }, { rot: [-0.45, 0.35, -0.08], spin: [0, 0.04, 0], bob: 0.05 });

  // Colour wheel
  const torus = new THREE.TorusGeometry(1, 0.34, 32, 128);
  const colors = [], col = new THREE.Color(), pos = torus.attributes.position;
  for (let i = 0; i < pos.count; i++) {
    col.setHSL((Math.atan2(pos.getY(i), pos.getX(i)) / (Math.PI * 2) + 1) % 1, 0.72, 0.56);
    colors.push(col.r, col.g, col.b);
  }
  torus.setAttribute("color", new THREE.Float32BufferAttribute(colors, 3));
  const wheel = new THREE.Mesh(torus, new THREE.MeshPhysicalMaterial({ vertexColors: true, roughness: 0.4, clearcoat: 0.5 }));
  const wheelPivot = new THREE.Group(); wheelPivot.add(wheel); wheel.scale.setScalar(1 / 2.7);
  add(wheelPivot, "back", { x: 0.72, y: -0.6, s: 0.16 }, { rot: [0.8, 0.3, 0], spin: [0, 0, 0.12], bob: 0.04 });
}

const BUILD = { 1: buildRuby, 2: buildScreens, 3: buildMark, 4: buildTools };

/* ---------- Giant word: fit it to the panel's width ---------- */
const word = document.getElementById("word");
const wordBox = document.querySelector(".panel__word");
function fitWord() {
  const panel = document.querySelector(".panel");
  wordBox.style.fontSize = "100px";
  const ratio = (panel.clientWidth * 0.94) / word.getBoundingClientRect().width;
  wordBox.style.fontSize = `${Math.min(100 * ratio, panel.clientHeight * 0.55)}px`;
}

/* ---------- Size, pointer, loop ---------- */
function resize() {
  const w = window.innerWidth, h = window.innerHeight;
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
  layers.forEach(({ renderer }) => renderer.setSize(w, h, false));
  view = viewSize();
  items.forEach(place);
  fitWord();
  if (reduce) render(0);
}

const pointer = { x: 0, y: 0, tx: 0, ty: 0 };
window.addEventListener("pointermove", (e) => {
  pointer.tx = (e.clientX / window.innerWidth) * 2 - 1;
  pointer.ty = (e.clientY / window.innerHeight) * 2 - 1;
});

function render(t) {
  pointer.x += (pointer.tx - pointer.x) * 0.06;
  pointer.y += (pointer.ty - pointer.y) * 0.06;
  items.forEach((it) => {
    const time = reduce ? 0 : t;
    it.obj.rotation.set(
      it.rot.x + it.spin.x * time + pointer.y * 0.18 * it.tilt,
      it.rot.y + it.spin.y * time + pointer.x * 0.28 * it.tilt,
      it.rot.z + it.spin.z * time,
    );
    const baseY = it.f.y * view.h / 2;
    it.obj.position.y = baseY + (reduce ? 0 : Math.sin(time * 0.6 + it.phase) * it.bob);
  });
  layers.forEach(({ renderer, scene }) => renderer.render(scene, camera));
}

const clock = new THREE.Clock();
function loop() {
  render(clock.getElapsedTime());
  if (!document.hidden) requestAnimationFrame(loop);
}
document.addEventListener("visibilitychange", () => { if (!document.hidden && !reduce) requestAnimationFrame(loop); });

/* ---------- Picker ---------- */
function pick(n) {
  document.body.dataset.option = n;
  document.querySelectorAll("[data-pick]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.pick === String(n))));
  document.getElementById("picker-note").textContent = NOTES[n];
  clear();
  BUILD[n]();
  history.replaceState(null, "", `#${n}`);
  if (reduce) render(0);
}
document.querySelectorAll("[data-pick]").forEach((b) => b.addEventListener("click", () => pick(Number(b.dataset.pick))));

window.addEventListener("resize", resize);
window.addEventListener("hashchange", () => { const n = Number(location.hash.slice(1)); if (BUILD[n] && String(n) !== document.body.dataset.option) pick(n); });
document.fonts.ready.then(fitWord);
resize();
pick(Number(location.hash.slice(1)) || 1);
if (!reduce) requestAnimationFrame(loop);
