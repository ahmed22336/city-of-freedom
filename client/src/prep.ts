// Gets an object ready for the graphics card before it is shown, so nothing has to be compiled or uploaded in the middle of play.
import * as THREE from 'three';
let R: THREE.WebGLRenderer | null = null, S: THREE.Scene, C: THREE.Camera, T: () => THREE.WebGLRenderTarget | null; const up = new WeakSet<THREE.Texture>(); let chain: Promise<unknown> = Promise.resolve();
export const setPrep = (r: THREE.WebGLRenderer, s: THREE.Scene, c: THREE.Camera, t: typeof T) => { R = r; S = s; C = c; T = t; };
const breathe = () => new Promise<void>(r => setTimeout(r, 0));
async function run(o: THREE.Object3D) { if (!R) return; const tx = new Set<THREE.Texture>(); o.traverse(q => { const m = (q as THREE.Mesh).material; for (const k of Array.isArray(m) ? m : m ? [m] : []) for (const v of Object.values(k)) if ((v as THREE.Texture)?.isTexture && !up.has(v as THREE.Texture) && (v as THREE.Texture).image) tx.add(v as THREE.Texture); });
  for (const t of tx) { up.add(t); if (!(t as any).isRenderTargetTexture) R.initTexture(t); await breathe(); }
  const old = R.getRenderTarget(); R.setRenderTarget(T()); let p: Promise<unknown>; try { p = R.compileAsync(o, C, S); } finally { R.setRenderTarget(old); } await Promise.race([p, new Promise(r => setTimeout(r, 4000))]); }
/** Compiles the shaders and uploads the textures of o without blocking a frame. One object at a time. */
export const prep = (o: THREE.Object3D) => { const p = chain.then(() => run(o)).catch(e => console.warn('prep', e)); chain = p; return p; };
