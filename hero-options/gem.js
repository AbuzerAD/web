/* Cut rubies for hero option 1, rendered the way a real gem works.
   Each gem is a convex solid: the intersection of its facet planes, built from a
   real cut's proportions (table, crown, girdle, pavilion, culet). A shader traces
   every pixel's ray into the stone: it refracts at the entry facet, bounces off
   the inside facets (total internal reflection), and leaves through whichever
   facet lets it out, splitting slightly by colour (dispersion). Along the way the
   ruby absorbs green and blue (Beer-Lambert), so long paths glow deep red. What
   each ray finally sees is a dark studio with softboxes, which is what makes the
   facets flash as the gem turns. */
import * as THREE from "three";
import { ConvexGeometry } from "three/addons/geometries/ConvexGeometry.js";

const V = (x, y, z) => new THREE.Vector3(x, y, z);
const ring = (pts, n, r, y, off = 0, map) => {
  for (let i = 0; i < n; i++) {
    const a = ((i + off) / n) * Math.PI * 2;
    let x = Math.cos(a) * r, z = Math.sin(a) * r;
    if (map) [x, z] = map(x, z);
    pts.push(V(x, y, z));
  }
};

/* Round brilliant, close to ideal proportions (radius 1):
   table 53%, crown height 0.3, pavilion depth 0.86 */
function brilliant(map) {
  const p = [];
  ring(p, 8, 0.53, 0.3, 0, map);        // table
  ring(p, 8, 0.85, 0.135, 0, map);      // bezel (kite) points
  ring(p, 16, 1, 0.025, 0, map);        // girdle top
  ring(p, 16, 1, -0.025, 0, map);       // girdle bottom
  ring(p, 8, 0.6, -0.33, 0.5, map);     // lower-girdle points
  ring(p, 8, 0.36, -0.55, 0, map);      // pavilion mains
  p.push(V(0, -0.86, 0));               // culet
  return p;
}

/* Emerald (step) cut: a rectangle with clipped corners, in stepped rings */
function emerald() {
  const p = [];
  const step = (w, d, c, y) => {
    [[w, d - c], [w - c, d], [-(w - c), d], [-w, d - c], [-w, -(d - c)], [-(w - c), -d], [w - c, -d], [w, -(d - c)]]
      .forEach(([x, z]) => p.push(V(x, y, z)));
  };
  step(0.8, 0.5, 0.14, 0.3);
  step(1.0, 0.68, 0.2, 0.2);
  step(1.14, 0.8, 0.24, 0.08);
  step(1.2, 0.85, 0.26, 0.02);
  step(1.2, 0.85, 0.26, -0.03);
  step(1.0, 0.68, 0.21, -0.3);
  step(0.72, 0.42, 0.15, -0.55);
  step(0.36, 0.1, 0.06, -0.74);
  return p;
}

const CUTS = {
  round: () => brilliant(),
  oval: () => brilliant((x, z) => [x * 1.34, z * 0.94]),
  pear: () => brilliant((x, z) => (x > 0 ? [x * 1.55, z * (1 - x * 0.45)] : [x, z])),
  emerald,
};

/* Hull geometry plus its facet planes (normal, distance) in object space */
function build(cut) {
  const g = new ConvexGeometry(CUTS[cut]()).toNonIndexed();
  g.center();
  g.computeBoundingBox();
  const { min, max } = g.boundingBox;
  const k = 2 / Math.max(max.x - min.x, max.y - min.y, max.z - min.z);
  g.scale(k, k, k);
  g.computeVertexNormals();
  const pos = g.attributes.position, nor = g.attributes.normal;
  const planes = new Map();
  for (let i = 0; i < pos.count; i += 3) {
    const n = V(nor.getX(i), nor.getY(i), nor.getZ(i)).normalize();
    const key = [n.x, n.y, n.z].map((v) => Math.round(v * 400)).join();
    if (!planes.has(key)) planes.set(key, new THREE.Vector4(n.x, n.y, n.z, n.dot(V(pos.getX(i), pos.getY(i), pos.getZ(i)))));
  }
  return { geometry: g, planes: [...planes.values()] };
}

const vert = /* glsl */ `
varying vec3 vPos;
varying vec3 vN;
void main() {
  vPos = position;
  vN = normal;
  gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
}`;

const frag = (NP) => /* glsl */ `
#define NP ${NP}
#define BOUNCES 7
uniform vec4 uPlanes[NP];
uniform vec3 uCam;
uniform mat3 uRot;
uniform float uIor;
uniform float uDisp;
uniform vec3 uAbsorb;
varying vec3 vPos;
varying vec3 vN;

float hash(vec3 p) { return fract(sin(dot(p, vec3(127.1, 311.7, 74.7))) * 43758.5453); }

// A dark photo studio: overhead box, key box, a fill, two strip lights and pinpoint glints
vec3 env(vec3 d, float glints) {
  d = normalize(uRot * d);
  vec3 c = mix(vec3(0.06, 0.05, 0.05), vec3(0.32, 0.3, 0.3), smoothstep(-0.7, 0.9, d.y));
  float top = smoothstep(0.7, 0.76, d.y);
  c += vec3(4.0) * top * smoothstep(0.1, 0.08, abs(abs(d.x) - 0.28));
  vec3 k = normalize(vec3(0.55, 0.5, 0.67));
  vec3 kx = normalize(cross(k, vec3(0.0, 1.0, 0.0))), ky = cross(kx, k);
  vec2 q = vec2(dot(d, kx), dot(d, ky)) / max(dot(d, k), 0.001);
  c += vec3(7.0, 6.8, 6.5) * step(0.0, dot(d, k)) * smoothstep(0.24, 0.22, abs(q.x)) * smoothstep(0.34, 0.32, abs(q.y));
  vec3 f = normalize(vec3(-0.8, 0.25, 0.55));
  c += vec3(2.4) * smoothstep(0.94, 0.955, dot(d, f));
  float az = atan(d.x, d.z);
  c += vec3(3.0) * smoothstep(0.05, 0.03, abs(az - 1.9)) * smoothstep(0.55, 0.45, abs(d.y));
  c += vec3(2.2) * smoothstep(0.05, 0.03, abs(az + 2.3)) * smoothstep(0.55, 0.45, abs(d.y));
  vec3 g = d * 12.0, cell = floor(g);
  float h = hash(cell);
  c += glints * vec3(10.0) * step(0.86, h) * smoothstep(0.22, 0.08, length(fract(g) - 0.5));
  return c;
}

float fres(float cosi, float f0) { return f0 + (1.0 - f0) * pow(1.0 - cosi, 5.0); }

void main() {
  vec3 rd = normalize(vPos - uCam);
  vec3 n = normalize(vN);
  float f0 = pow((uIor - 1.0) / (uIor + 1.0), 2.0);
  float F = fres(clamp(dot(-rd, n), 0.0, 1.0), f0);

  vec3 sr = env(reflect(rd, n), 0.0);
  vec3 col = sr * smoothstep(1.5, 4.0, sr.g) * F * 1.6;   // only crisp highlights reflect off the surface
  vec3 d = refract(rd, n, 1.0 / uIor);
  vec3 p = vPos;
  float len = 0.0;
  vec3 thr = vec3(1.0 - F);

  for (int b = 0; b < BOUNCES; b++) {
    float tmin = 1e5;
    vec3 N = vec3(0.0, 1.0, 0.0);
    for (int i = 0; i < NP; i++) {
      vec3 pn = uPlanes[i].xyz;
      float dn = dot(d, pn);
      if (dn > 1e-4) {
        float t = (uPlanes[i].w - dot(p, pn)) / dn;
        if (t > 1e-4 && t < tmin) { tmin = t; N = pn; }
      }
    }
    p += d * tmin;
    len += tmin;
    vec3 att = exp(-uAbsorb * len);
    vec3 o = refract(d, -N, uIor);
    if (dot(o, o) > 0.0) {
      vec3 oR = refract(d, -N, uIor - uDisp);
      vec3 oB = refract(d, -N, uIor + uDisp);
      vec3 e = vec3(
        dot(oR, oR) > 0.0 ? env(oR, 1.0).r : 0.0,
        env(o, 1.0).g,
        dot(oB, oB) > 0.0 ? env(oB, 1.0).b : 0.0);
      float Fe = fres(clamp(dot(o, N), 0.0, 1.0), f0);
      col += e * (1.0 - Fe) * thr * att;
      thr *= Fe;
    }
    d = reflect(d, -N);
  }
  col += vec3(0.07, 0.0, 0.008);              // rubies fluoresce red
  gl_FragColor = vec4(col, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;

const q = new THREE.Quaternion(), m4 = new THREE.Matrix4(), cam = new THREE.Vector3();

/* A ruby mesh, radius about 1 in its own space */
export function ruby(cut = "round") {
  const { geometry, planes } = build(cut);
  const material = new THREE.ShaderMaterial({
    vertexShader: vert,
    fragmentShader: frag(planes.length),
    uniforms: {
      uPlanes: { value: planes },
      uCam: { value: new THREE.Vector3() },
      uRot: { value: new THREE.Matrix3() },
      uIor: { value: 1.77 },          // corundum
      uDisp: { value: 0.008 },         // a little more than real, for visible fire
      uAbsorb: { value: new THREE.Vector3(0.12, 2.2, 2.4) },
    },
  });
  const mesh = new THREE.Mesh(geometry, material);
  mesh.onBeforeRender = (_r, _s, camera) => {
    material.uniforms.uCam.value.copy(mesh.worldToLocal(cam.copy(camera.position)));
    mesh.getWorldQuaternion(q);
    material.uniforms.uRot.value.setFromMatrix4(m4.makeRotationFromQuaternion(q));
  };
  return mesh;
}
