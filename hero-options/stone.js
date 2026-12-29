/* Procedural stone: fractured granite rocks, built in the browser.
   Shape: a dense sphere, eroded with layered 3D noise, then cut by a few planes so
   it has the flat broken faces of split rock. Surface: per-vertex granite colour
   (a grey-brown base, darker and lighter mineral flecks, a faint iron stain), and
   fine noise in the displacement so light rakes across a grainy surface. */
import * as THREE from "three";
import { mergeVertices } from "three/addons/utils/BufferGeometryUtils.js";

/* ---------- 3D simplex noise (Stefan Gustavson's algorithm, public domain) ---------- */
function makeNoise(seed) {
  const p = new Uint8Array(256);
  let s = seed >>> 0;
  const r = () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
  for (let i = 0; i < 256; i++) p[i] = i;
  for (let i = 255; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [p[i], p[j]] = [p[j], p[i]]; }
  const perm = new Uint8Array(512);
  for (let i = 0; i < 512; i++) perm[i] = p[i & 255];
  const g = [[1,1,0],[-1,1,0],[1,-1,0],[-1,-1,0],[1,0,1],[-1,0,1],[1,0,-1],[-1,0,-1],[0,1,1],[0,-1,1],[0,1,-1],[0,-1,-1]];
  const F3 = 1 / 3, G3 = 1 / 6;
  return function (x, y, z) {
    const t = (x + y + z) * F3;
    const i = Math.floor(x + t), j = Math.floor(y + t), k = Math.floor(z + t);
    const t0 = (i + j + k) * G3;
    const x0 = x - (i - t0), y0 = y - (j - t0), z0 = z - (k - t0);
    let i1, j1, k1, i2, j2, k2;
    if (x0 >= y0) {
      if (y0 >= z0) { i1 = 1; j1 = 0; k1 = 0; i2 = 1; j2 = 1; k2 = 0; }
      else if (x0 >= z0) { i1 = 1; j1 = 0; k1 = 0; i2 = 1; j2 = 0; k2 = 1; }
      else { i1 = 0; j1 = 0; k1 = 1; i2 = 1; j2 = 0; k2 = 1; }
    } else {
      if (y0 < z0) { i1 = 0; j1 = 0; k1 = 1; i2 = 0; j2 = 1; k2 = 1; }
      else if (x0 < z0) { i1 = 0; j1 = 1; k1 = 0; i2 = 0; j2 = 1; k2 = 1; }
      else { i1 = 0; j1 = 1; k1 = 0; i2 = 1; j2 = 1; k2 = 0; }
    }
    const x1 = x0 - i1 + G3, y1 = y0 - j1 + G3, z1 = z0 - k1 + G3;
    const x2 = x0 - i2 + 2 * G3, y2 = y0 - j2 + 2 * G3, z2 = z0 - k2 + 2 * G3;
    const x3 = x0 - 1 + 3 * G3, y3 = y0 - 1 + 3 * G3, z3 = z0 - 1 + 3 * G3;
    const ii = i & 255, jj = j & 255, kk = k & 255;
    const corner = (gi, cx, cy, cz) => {
      let tt = 0.6 - cx * cx - cy * cy - cz * cz;
      if (tt < 0) return 0;
      const gr = g[gi % 12];
      tt *= tt;
      return tt * tt * (gr[0] * cx + gr[1] * cy + gr[2] * cz);
    };
    return 32 * (
      corner(perm[ii + perm[jj + perm[kk]]], x0, y0, z0) +
      corner(perm[ii + i1 + perm[jj + j1 + perm[kk + k1]]], x1, y1, z1) +
      corner(perm[ii + i2 + perm[jj + j2 + perm[kk + k2]]], x2, y2, z2) +
      corner(perm[ii + 1 + perm[jj + 1 + perm[kk + 1]]], x3, y3, z3)
    );
  };
}

function fbm(noise, x, y, z, octaves, lacunarity = 2, gain = 0.5) {
  let sum = 0, amp = 1, freq = 1, norm = 0;
  for (let o = 0; o < octaves; o++) {
    sum += amp * noise(x * freq, y * freq, z * freq);
    norm += amp; amp *= gain; freq *= lacunarity;
  }
  return sum / norm;
}

/* ---------- One rock ---------- */
export function stoneGeometry(seed, { detail = 56, squash = [1, 0.82, 0.55], cuts = 5 } = {}) {
  const noise = makeNoise(seed);
  const grain = makeNoise(seed * 7 + 3);
  let s = (seed * 9301 + 49297) >>> 0;
  const rand = () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);

  let geo = new THREE.IcosahedronGeometry(1, detail);
  geo.deleteAttribute("normal");
  geo.deleteAttribute("uv");
  geo = mergeVertices(geo, 1e-5);

  // Break planes: random directions, each slicing off a cap of the rock
  const planes = Array.from({ length: cuts }, () => {
    const n = new THREE.Vector3(rand() * 2 - 1, rand() * 2 - 1, rand() * 2 - 1).normalize();
    return { n, d: 0.5 + rand() * 0.28 };
  });

  const pos = geo.attributes.position;
  const colors = new Float32Array(pos.count * 3);
  const v = new THREE.Vector3();
  const base = new THREE.Color(), dark = new THREE.Color("#2a2724"), light = new THREE.Color("#d9d3c8"), iron = new THREE.Color("#8a4a32");
  const grey1 = new THREE.Color("#3e3a37"), grey2 = new THREE.Color("#77706a");

  for (let i = 0; i < pos.count; i++) {
    v.fromBufferAttribute(pos, i).normalize();
    // Erosion: broad lumps, then pitting, then grain
    const lumps = fbm(noise, v.x * 1.1, v.y * 1.1, v.z * 1.1, 4);
    const pits = fbm(noise, v.x * 4.2 + 9, v.y * 4.2, v.z * 4.2, 3);
    const fine = grain(v.x * 22, v.y * 22, v.z * 22);
    let r = 1 + lumps * 0.17 + pits * 0.022 + fine * 0.0035;
    v.multiplyScalar(r);
    v.set(v.x * squash[0], v.y * squash[1], v.z * squash[2]);

    // Fracture: anything past a plane is pressed onto it, with a little roughness
    let onFace = false;
    for (const { n, d } of planes) {
      const dist = v.dot(n) - d;
      if (dist > 0) {
        v.addScaledVector(n, -dist + fine * 0.002 + pits * 0.006);
        onFace = true;
      }
    }
    pos.setXYZ(i, v.x, v.y, v.z);

    // Granite colour: mottled base, flecks of dark and light mineral, faint iron stain
    const mottle = fbm(grain, v.x * 2.5, v.y * 2.5, v.z * 2.5, 3) * 0.5 + 0.5;
    base.copy(grey1).lerp(grey2, mottle);
    const fleck = grain(v.x * 46 + 5, v.y * 46, v.z * 46);
    if (fleck > 0.6) base.lerp(dark, Math.min(0.8, (fleck - 0.6) * 2.4));
    else if (fleck < -0.7) base.lerp(light, Math.min(0.55, (-fleck - 0.7) * 2.2));
    const stain = fbm(noise, v.x * 1.7 + 30, v.y * 1.7, v.z * 1.7, 2);
    if (stain > 0.3) base.lerp(iron, Math.min(0.22, (stain - 0.3) * 0.7));
    if (onFace) base.multiplyScalar(1.12); // fresh break faces are a touch lighter
    colors.set([base.r, base.g, base.b], i * 3);
  }
  geo.setAttribute("color", new THREE.BufferAttribute(colors, 3));
  geo.computeVertexNormals();
  return geo;
}

export function stoneMaterial() {
  return new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.88, metalness: 0, envMapIntensity: 0.45 });
}
