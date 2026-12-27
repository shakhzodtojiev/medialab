/**
 * Inside the ureter, as the ureteroscope goes: a soft wet tunnel lit from the scope itself, water running past, and at the
 * end of the way the stone that closes it. Calm: one slow glide that settles in front of the stone.
 */
import { ThreeCanvas } from "@remotion/three";
import React, { useMemo } from "react";
import { AbsoluteFill, Easing, interpolate, random, useCurrentFrame, useVideoConfig } from "remotion";
import * as THREE from "three";

const ARRIVE = 6.2; // seconds until the camera stands before the stone
const WAY = new THREE.CatmullRomCurve3([[0, 0, 4], [0, 0, 0], [0.5, 0.25, -6], [1.7, -0.2, -12], [1.9, -1.3, -18], [0.6, -1.9, -24], [-0.5, -1.5, -30], [-0.6, -1.1, -36], [-0.6, -1.1, -42]].map(([x, y, z]) => new THREE.Vector3(x, y, z)), false, "centripetal");
const STONE = 0.86, FROM = 0.1, TO = 0.782; // shares of the way
const RINGS = 520, SIDES = 144;

/** Frames along the way that do not twist. */
const WALL = (() => {
  const f = WAY.computeFrenetFrames(RINGS, false);
  return Array.from({ length: RINGS + 1 }, (_, i) => ({ c: WAY.getPointAt(i / RINGS), n: f.normals[i], b: f.binormals[i] }));
})();
const noise = (a: number, z: number) => Math.sin(a * 2 + z * 0.31) * 0.5 + Math.sin(a * 5 - z * 0.83 + 1.7) * 0.3 + Math.sin(a * 9 + z * 1.9 + 0.6) * 0.2;
/** How far the wall is from the middle: long soft folds, shallow rings, wider where the stone has held the water back. */
const radius = (a: number, u: number, t: number) => {
  const z = u * 60, near = Math.exp(-(((u - STONE) / 0.055) ** 2));
  const folds = 0.24 * Math.pow(0.5 + 0.5 * Math.cos(5 * a + Math.sin(z * 0.16) * 1.6), 2.2) * (1 - 0.7 * near);
  const rings = 0.05 * Math.sin(z * 1.7 + Math.sin(a * 2) * 0.7);
  const wave = 0.05 * Math.sin(z * 0.22 - t * 0.9); // the wall itself breathes
  return 1.14 + 0.12 * near - folds + rings + wave + 0.025 * noise(a, z);
};

/** Mucosa: salmon pink with fine branching vessels. */
const mucosa = () => {
  const S = 2048, c = document.createElement("canvas");
  c.width = c.height = S;
  const g = c.getContext("2d")!;
  g.fillStyle = "#f0a698";
  g.fillRect(0, 0, S, S);
  for (let i = 0; i < 260; i++) {
    const x = random(`bx${i}`) * S, y = random(`by${i}`) * S, r = 60 + random(`br${i}`) * 190, pale = random(`bp${i}`) > 0.5;
    for (const ox of [-S, 0, S]) for (const oy of [-S, 0, S]) {
      const d = g.createRadialGradient(x + ox, y + oy, 0, x + ox, y + oy, r);
      d.addColorStop(0, pale ? "rgba(255,206,190,0.22)" : "rgba(214,110,98,0.16)");
      d.addColorStop(1, "rgba(240,166,152,0)");
      g.fillStyle = d;
      g.fillRect(x + ox - r, y + oy - r, 2 * r, 2 * r);
    }
  }
  const vessel = (x: number, y: number, dir: number, w: number, id: string, deep: number) => {
    const n = 30 + Math.floor(random(`${id}n`) * 30), pts = [[x, y]], next: [number, number, number, string][] = [];
    for (let i = 0; i < n; i++) {
      x += Math.cos(dir) * 16;
      y += Math.sin(dir) * 16;
      pts.push([x, y]);
      dir += (random(`${id}d${i}`) - 0.5) * 0.42;
      if (deep < 2 && i > 4 && random(`${id}s${i}`) > 0.93) next.push([x, y, dir + (random(`${id}t${i}`) > 0.5 ? 0.6 : -0.6), `${id}.${i}`]);
    }
    g.strokeStyle = `rgba(172,52,54,${[0.3, 0.24, 0.18][deep]})`;
    g.lineCap = g.lineJoin = "round";
    g.lineWidth = w;
    for (const ox of [-S, 0, S]) for (const oy of [-S, 0, S]) { g.beginPath(); pts.forEach(([px, py], i) => (i ? g.lineTo(px + ox, py + oy) : g.moveTo(px + ox, py + oy))); g.stroke(); }
    next.forEach(([nx, ny, nd, nid]) => vessel(nx, ny, nd, w * 0.62, nid, deep + 1));
  };
  for (let i = 0; i < 16; i++) vessel(random(`vx${i}`) * S, random(`vy${i}`) * S, random(`va${i}`) * Math.PI * 2, 3.4 + random(`vw${i}`) * 2.6, `v${i}`, 0);
  const tex = new THREE.CanvasTexture(c);
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(5, 1);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 8;
  return tex;
};

const Wall: React.FC<{ t: number }> = ({ t }) => {
  const map = useMemo(mucosa, []);
  const geo = useMemo(() => {
    const g = new THREE.BufferGeometry(), idx: number[] = [], uv: number[] = [];
    for (let i = 0; i <= RINGS; i++) for (let j = 0; j <= SIDES; j++) uv.push(i / RINGS, j / SIDES);
    for (let i = 0; i < RINGS; i++) for (let j = 0; j < SIDES; j++) { const a = i * (SIDES + 1) + j, b = a + SIDES + 1; idx.push(a, a + 1, b, b, a + 1, b + 1); }
    g.setIndex(idx);
    g.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2));
    g.setAttribute("position", new THREE.Float32BufferAttribute(new Float32Array((RINGS + 1) * (SIDES + 1) * 3), 3));
    return g;
  }, []);
  const pos = geo.attributes.position as THREE.BufferAttribute;
  for (let i = 0, k = 0; i <= RINGS; i++) {
    const { c, n, b } = WALL[i];
    for (let j = 0; j <= SIDES; j++, k++) {
      const a = (j / SIDES) * Math.PI * 2, r = radius(a, i / RINGS, t), x = Math.cos(a) * r, y = Math.sin(a) * r;
      pos.setXYZ(k, c.x + n.x * x + b.x * y, c.y + n.y * x + b.y * y, c.z + n.z * x + b.z * y);
    }
  }
  pos.needsUpdate = true;
  geo.computeVertexNormals();
  const nor = geo.attributes.normal as THREE.BufferAttribute; // the wall closes on itself: no seam in the light
  for (let i = 0; i <= RINGS; i++) {
    const a = i * (SIDES + 1), z = a + SIDES, v = new THREE.Vector3(nor.getX(a) + nor.getX(z), nor.getY(a) + nor.getY(z), nor.getZ(a) + nor.getZ(z)).normalize();
    nor.setXYZ(a, v.x, v.y, v.z);
    nor.setXYZ(z, v.x, v.y, v.z);
  }
  return (
    <mesh geometry={geo} frustumCulled={false}>
      <meshPhysicalMaterial map={map} side={THREE.DoubleSide} roughness={0.52} clearcoat={0.55} clearcoatRoughness={0.32} sheen={0.4} sheenColor="#ffb7a6" />
    </mesh>
  );
};

/** The stone: rough, yellow-brown, sitting across the way. */
const Stone: React.FC = () => {
  const geo = useMemo(() => {
    const g = new THREE.IcosahedronGeometry(1, 24), p = g.attributes.position as THREE.BufferAttribute, v = new THREE.Vector3(), col: number[] = [], c = new THREE.Color();
    const lump = (q: THREE.Vector3, f: number, s: number) => Math.sin(q.x * f + s) * Math.sin(q.y * f * 1.13 + s * 2.1) * Math.sin(q.z * f * 0.91 + s * 0.7);
    for (let i = 0; i < p.count; i++) {
      v.fromBufferAttribute(p, i).normalize();
      const big = lump(v, 2.7, 0.8), mid = lump(v, 6.3, 2.2), fine = lump(v, 15, 4.1), grain = lump(v, 34, 1.3);
      const r = 0.95 + 0.2 * big + 0.05 * mid + 0.035 * Math.abs(fine) + 0.012 * grain;
      c.set("#a8763a").lerp(new THREE.Color("#6d4a22"), Math.min(0.8, Math.max(0, 0.3 - mid * 1.1 - fine * 0.4))).lerp(new THREE.Color("#d8b47a"), Math.min(0.7, Math.max(0, fine * 0.45 + grain * 0.35 + big * 0.5)));
      col.push(c.r, c.g, c.b);
      v.multiplyScalar(r);
      p.setXYZ(i, v.x, v.y, v.z);
    }
    g.setAttribute("color", new THREE.Float32BufferAttribute(col, 3));
    g.computeVertexNormals();
    return g;
  }, []);
  const at = WAY.getPointAt(STONE);
  return (
    <mesh geometry={geo} position={[at.x + 0.05, at.y - 0.12, at.z]} rotation={[0.5, 0.9, 0.2]} scale={[1.14, 0.98, 1.0]}>
      <meshStandardMaterial vertexColors roughness={0.9} />
    </mesh>
  );
};

/** Water carries small bubbles and motes past the lens. */
const Water: React.FC<{ t: number; cam: number }> = ({ t, cam }) => (
  <>
    {Array.from({ length: 46 }, (_, i) => {
      const r = random(`wr${i}`), a = random(`wa${i}`) * Math.PI * 2, u = 0.12 + ((random(`wu${i}`) + t * (0.012 + 0.01 * random(`ws${i}`))) % 1) * (STONE - 0.17);
      const { c, n, b } = WALL[Math.round(u * RINGS)], d = 0.18 + 0.5 * r, size = 0.008 + 0.016 * random(`wz${i}`);
      const x = Math.cos(a + t * 0.15) * d, y = Math.sin(a + t * 0.15) * d;
      if (u < cam + 0.02) return null;
      return <mesh key={i} position={[c.x + n.x * x + b.x * y, c.y + n.y * x + b.y * y, c.z + n.z * x + b.z * y]}><sphereGeometry args={[size, 14, 14]} /><meshStandardMaterial color="#fff4ea" roughness={0.15} transparent opacity={0.6} /></mesh>;
    })}
  </>
);

export const UreterFlight: React.FC = () => {
  const frame = useCurrentFrame();
  const { width, height, fps } = useVideoConfig();
  const t = frame / fps;
  const k = interpolate(t, [0, ARRIVE], [0, 1], { extrapolateRight: "clamp", easing: Easing.bezier(0.35, 0.1, 0.25, 1) });
  const u = FROM + (TO - FROM) * k;
  // a hand holds it: the tip sways a little, less and less as it arrives
  const sway = 0.09 * (1 - 0.6 * k), sx = Math.sin(t * 0.9) * sway, sy = Math.sin(t * 1.27 + 1) * sway;
  const eye = WAY.getPointAt(u), look = WAY.getPointAt(Math.min(1, u + 0.06));
  const camera = useMemo(() => new THREE.PerspectiveCamera(72, width / height, 0.02, 80), [width, height]);
  camera.position.set(eye.x + sx, eye.y + sy, eye.z);
  camera.up.set(Math.sin(0.12 * Math.sin(t * 0.5)), 1, 0);
  camera.lookAt(look.x + sx * 0.4, look.y + sy * 0.4, look.z);
  camera.updateMatrixWorld();
  return (
    <AbsoluteFill style={{ background: "#2a0f0d" }}>
      <ThreeCanvas width={width} height={height} camera={camera} gl={{ antialias: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.15 }}>
        <fog attach="fog" args={["#3a1512", 3.5, 15]} />
        <ambientLight intensity={0.16} color="#ffd9cc" />
        <pointLight position={[camera.position.x + 0.12, camera.position.y + 0.18, camera.position.z]} intensity={9.5} distance={18} decay={1.3} color="#fff3e6" />
        <Wall t={t} />
        <Stone />
        <Water t={t} cam={u} />
      </ThreeCanvas>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 72% 78% at 50% 50%, rgba(0,0,0,0) 55%, rgba(20,5,4,0.55) 100%)" }} />
    </AbsoluteFill>
  );
};
