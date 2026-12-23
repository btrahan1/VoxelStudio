/**
 * VoxelStudio Procedural 3D Object & Vehicle Library (kits.js)
 *
 * Uses Three.js parametric primitives (box, sphere, cylinder, cone, torus, capsule)
 * to build vehicles, space stations, architecture, and AI-forged custom blueprints.
 */
import * as THREE from '/lib/three.module.min.js';

export function makePart(p) {
  const shape = (p.shape || 'box').toLowerCase();
  const s = p.size || [1, 1, 1];
  let geo;
  if (shape === 'sphere') {
    geo = new THREE.SphereGeometry(s[0] || 0.5, 16, 12);
  } else if (shape === 'cylinder') {
    geo = new THREE.CylinderGeometry(s[0] || 0.5, s[1] != null ? s[1] : (s[0] || 0.5), s[2] || 1, 16);
  } else if (shape === 'cone') {
    geo = new THREE.ConeGeometry(s[0] || 0.5, s[1] || 1, 16);
  } else if (shape === 'torus') {
    geo = new THREE.TorusGeometry(s[0] || 1.0, s[1] || 0.2, 12, 28);
  } else if (shape === 'capsule') {
    geo = new THREE.CapsuleGeometry(s[0] || 0.35, s[1] || 0.8, 8, 12);
  } else {
    geo = new THREE.BoxGeometry(s[0] || 1, s[1] || 1, s[2] || 1);
  }
  const mat = new THREE.MeshStandardMaterial({
    color: p.color || '#94a3b8',
    emissive: p.emissive || '#000000',
    roughness: p.rough != null ? p.rough : 0.45,
    metalness: p.metal != null ? p.metal : 0.35,
  });
  const m = new THREE.Mesh(geo, mat);
  if (p.pos) m.position.set(p.pos[0] || 0, p.pos[1] || 0, p.pos[2] || 0);
  if (p.rot) m.rotation.set(p.rot[0] || 0, p.rot[1] || 0, p.rot[2] || 0);
  m.castShadow = true;
  m.receiveShadow = true;
  return m;
}

/** Build any custom AI-forged object from a declarative parts array. */
export function buildFromParts(parts = []) {
  const g = new THREE.Group();
  for (const p of parts) {
    try { g.add(makePart(p)); } catch (e) {}
  }
  return g;
}

/** Built-in parametric vehicle & architecture kits. */
export const BUILTIN_KITS = {
  starship(opts = {}) {
    const g = new THREE.Group();
    const hull = opts.color || '#cbd5e1';
    const trim = opts.trimColor || '#b45309';
    const glow = opts.glowColor || '#38bdf8';

    // Tapered fuselage (aligned along +Z forward)
    g.add(makePart({ shape: 'cylinder', size: [0.55, 0.95, 3.6], rot: [Math.PI / 2, 0, 0], color: hull, metal: 0.6, rough: 0.35 }));
    g.add(makePart({ shape: 'cone', size: [0.55, 1.3], pos: [0, 0, 2.4], rot: [Math.PI / 2, 0, 0], color: trim, metal: 0.5 }));
    // Cockpit canopy
    g.add(makePart({ shape: 'sphere', size: [0.52], pos: [0, 0.48, 0.9], color: '#38bdf8', emissive: '#0369a1', rough: 0.15, metal: 0.8 }));
    // Armored wings + side nacelles
    g.add(makePart({ shape: 'box', size: [4.6, 0.22, 1.4], pos: [0, -0.05, -0.4], color: hull, metal: 0.55 }));
    g.add(makePart({ shape: 'box', size: [4.8, 0.26, 0.35], pos: [0, -0.05, -0.95], color: trim, metal: 0.5 }));
    g.add(makePart({ shape: 'cylinder', size: [0.36, 0.42, 2.1], pos: [-2.1, -0.05, -0.4], rot: [Math.PI / 2, 0, 0], color: '#475569', metal: 0.7 }));
    g.add(makePart({ shape: 'cylinder', size: [0.36, 0.42, 2.1], pos: [2.1, -0.05, -0.4], rot: [Math.PI / 2, 0, 0], color: '#475569', metal: 0.7 }));
    // Twin ion thruster rings + animated plumes
    const plumes = [];
    for (const sx of [-2.1, 2.1, -0.45, 0.45]) {
      const r = Math.abs(sx) > 1 ? 0.34 : 0.28;
      g.add(makePart({ shape: 'torus', size: [r, 0.07], pos: [sx, -0.05, -1.55], color: '#334155', metal: 0.8 }));
      const pl = makePart({ shape: 'cone', size: [r * 0.85, 1.4], pos: [sx, -0.05, -2.25], rot: [-Math.PI / 2, 0, 0], color: glow, emissive: glow, rough: 0.1 });
      g.add(pl);
      plumes.push(pl);
    }
    g.userData.plumes = plumes;
    return g;
  },

  cargo_hauler(opts = {}) {
    const g = new THREE.Group();
    const hull = opts.color || '#64748b';
    // Massive industrial barge
    g.add(makePart({ shape: 'box', size: [2.8, 2.2, 10.5], color: hull, metal: 0.5, rough: 0.65 }));
    const podCols = ['#9a3412', '#1e40af', '#b45309', '#3f6212'];
    for (let i = 0; i < 4; i++) {
      const z = -3.4 + i * 2.2;
      g.add(makePart({ shape: 'box', size: [3.2, 1.8, 1.8], pos: [0, 0.4, z], color: podCols[i % podCols.length], metal: 0.3, rough: 0.7 }));
    }
    // Bridge tower + blinking amber beacon
    g.add(makePart({ shape: 'box', size: [1.6, 1.4, 1.6], pos: [0, 1.9, -4.0], color: '#334155', metal: 0.6 }));
    g.add(makePart({ shape: 'sphere', size: [0.22], pos: [0, 2.8, -4.0], color: '#f59e0b', emissive: '#d97706' }));
    // Heavy orange rear thrusters
    for (const sx of [-0.9, 0.9]) {
      g.add(makePart({ shape: 'cylinder', size: [0.45, 0.55, 0.9], pos: [sx, 0, -5.5], rot: [Math.PI / 2, 0, 0], color: '#1e293b', metal: 0.8 }));
      g.add(makePart({ shape: 'cone', size: [0.4, 1.3], pos: [sx, 0, -6.5], rot: [-Math.PI / 2, 0, 0], color: '#fb923c', emissive: '#ea580c' }));
    }
    return g;
  },

  space_station(opts = {}) {
    const g = new THREE.Group();
    const rust = opts.color || '#7c2d12';
    const metal = '#475569';
    // Rotating giant orbital ring + radial truss spokes + central docking hub
    const ringGrp = new THREE.Group();
    ringGrp.add(makePart({ shape: 'torus', size: [7.5, 0.95], color: rust, metal: 0.6, rough: 0.65 }));
    for (let i = 0; i < 4; i++) {
      const sp = makePart({ shape: 'cylinder', size: [0.28, 0.28, 14.8], rot: [0, 0, (i * Math.PI) / 4], color: metal, metal: 0.7 });
      ringGrp.add(sp);
    }
    // Glowing station windows around ring
    for (let i = 0; i < 12; i++) {
      const a = (i / 12) * Math.PI * 2;
      ringGrp.add(makePart({ shape: 'box', size: [0.5, 0.35, 0.35], pos: [Math.cos(a) * 7.5, Math.sin(a) * 7.5, 0.9], color: '#fef08a', emissive: '#ca8a04' }));
    }
    g.add(ringGrp);
    g.userData.spinGroup = ringGrp;

    // Central Docking Hub + Glowing Green/Cyan Docking Target Ring
    g.add(makePart({ shape: 'cylinder', size: [2.2, 2.2, 5.2], rot: [Math.PI / 2, 0, 0], color: metal, metal: 0.65 }));
    g.add(makePart({ shape: 'torus', size: [1.75, 0.16], pos: [0, 0, 2.7], color: '#22d3ee', emissive: '#06b6d4' }));
    return g;
  },

  fighter_jet(opts = {}) {
    const g = new THREE.Group();
    const col = opts.color || '#64748b';
    g.add(makePart({ shape: 'cylinder', size: [0.28, 0.45, 3.6], rot: [Math.PI / 2, 0, 0], color: col, metal: 0.7 }));
    g.add(makePart({ shape: 'cone', size: [0.28, 1.2], pos: [0, 0, 2.4], rot: [Math.PI / 2, 0, 0], color: '#334155', metal: 0.8 }));
    g.add(makePart({ shape: 'box', size: [3.8, 0.1, 1.3], pos: [0, -0.05, -0.4], color: col, metal: 0.65 }));
    g.add(makePart({ shape: 'box', size: [0.1, 0.9, 0.9], pos: [0, 0.55, -1.4], color: '#dc2626' }));
    g.add(makePart({ shape: 'capsule', size: [0.22, 0.6], pos: [0, 0.32, 0.6], rot: [Math.PI / 2, 0, 0], color: '#38bdf8', emissive: '#0284c7' }));
    const pl = makePart({ shape: 'cone', size: [0.26, 1.3], pos: [0, 0, -2.4], rot: [-Math.PI / 2, 0, 0], color: '#fb923c', emissive: '#f97316' });
    g.add(pl); g.userData.plumes = [pl];
    return g;
  },

  car(opts = {}) {
    const g = new THREE.Group();
    const col = opts.color || '#dc2626';
    g.add(makePart({ shape: 'box', size: [1.8, 0.65, 3.6], pos: [0, 0.55, 0], color: col, metal: 0.5, rough: 0.3 }));
    g.add(makePart({ shape: 'box', size: [1.5, 0.55, 1.7], pos: [0, 1.12, -0.15], color: '#bae6fd', metal: 0.6, rough: 0.15 }));
    for (const [wx, wz] of [[-0.95, 1.1], [0.95, 1.1], [-0.95, -1.1], [0.95, -1.1]]) {
      g.add(makePart({ shape: 'cylinder', size: [0.36, 0.36, 0.28], pos: [wx, 0.36, wz], rot: [0, 0, Math.PI / 2], color: '#111827', rough: 0.85 }));
    }
    g.add(makePart({ shape: 'box', size: [0.35, 0.2, 0.1], pos: [-0.55, 0.58, 1.82], color: '#fef08a', emissive: '#facc15' }));
    g.add(makePart({ shape: 'box', size: [0.35, 0.2, 0.1], pos: [0.55, 0.58, 1.82], color: '#fef08a', emissive: '#facc15' }));
    return g;
  },

  battleship(opts = {}) {
    const g = new THREE.Group();
    const hull = opts.color || '#475569';
    g.add(makePart({ shape: 'box', size: [2.6, 1.1, 10.0], pos: [0, 0.55, 0], color: hull, metal: 0.6 }));
    g.add(makePart({ shape: 'cone', size: [1.3, 2.4], pos: [0, 0.55, 6.2], rot: [Math.PI / 2, 0, 0], color: hull, metal: 0.6 }));
    g.add(makePart({ shape: 'box', size: [1.5, 2.2, 2.6], pos: [0, 2.1, -0.5], color: '#64748b', metal: 0.5 }));
    // Twin gun turrets
    for (const tz of [2.8, -3.2]) {
      g.add(makePart({ shape: 'cylinder', size: [0.65, 0.65, 0.5], pos: [0, 1.35, tz], color: '#334155', metal: 0.7 }));
      g.add(makePart({ shape: 'cylinder', size: [0.08, 0.08, 1.8], pos: [-0.2, 1.45, tz + 1.0], rot: [Math.PI / 2, 0, 0], color: '#1e293b', metal: 0.8 }));
      g.add(makePart({ shape: 'cylinder', size: [0.08, 0.08, 1.8], pos: [0.2, 1.45, tz + 1.0], rot: [Math.PI / 2, 0, 0], color: '#1e293b', metal: 0.8 }));
    }
    return g;
  },

  flying_sword(opts = {}) {
    const g = new THREE.Group();
    const glow = opts.glowColor || '#38bdf8';
    g.add(makePart({ shape: 'box', size: [0.35, 0.08, 3.4], color: '#e0f2fe', emissive: glow, metal: 0.8, rough: 0.15 }));
    g.add(makePart({ shape: 'cone', size: [0.22, 0.7], pos: [0, 0, 2.05], rot: [Math.PI / 2, 0, 0], color: '#e0f2fe', emissive: glow }));
    g.add(makePart({ shape: 'box', size: [0.9, 0.16, 0.2], pos: [0, 0, -1.7], color: '#facc15', metal: 0.7 }));
    g.add(makePart({ shape: 'cylinder', size: [0.1, 0.1, 0.7], pos: [0, 0, -2.1], rot: [Math.PI / 2, 0, 0], color: '#78350f' }));
    return g;
  },

  pagoda(opts = {}) {
    const g = new THREE.Group();
    for (let i = 0; i < 3; i++) {
      const s = 3.6 - i * 0.7;
      g.add(makePart({ shape: 'box', size: [s * 0.75, 1.6, s * 0.75], pos: [0, 0.8 + i * 2.1, 0], color: '#991b1b' }));
      g.add(makePart({ shape: 'cone', size: [s * 0.85, 0.8], pos: [0, 1.9 + i * 2.1, 0], rot: [0, Math.PI / 4, 0], color: '#0f766e' }));
    }
    return g;
  }
};

export function buildKitObject(spec, customLibrary = {}) {
  const kind = (spec.kit || spec.kind || '').toLowerCase();
  let grp;
  if (spec.parts && spec.parts.length) {
    grp = buildFromParts(spec.parts);
  } else if (BUILTIN_KITS[kind]) {
    grp = BUILTIN_KITS[kind](spec);
  } else if (customLibrary[kind] && customLibrary[kind].parts) {
    grp = buildFromParts(customLibrary[kind].parts);
  } else {
    grp = buildFromParts([{ shape: 'box', size: [1.2, 1.2, 1.2], color: spec.color || '#94a3b8' }]);
  }
  const sc = spec.scale || 1.0;
  grp.scale.set(sc, sc, sc);
  grp.position.set(spec.x || 0, spec.y || 0, spec.z || 0);
  grp.rotation.set(spec.rotX || 0, spec.rotY || 0, spec.rotZ || 0);
  return grp;
}
