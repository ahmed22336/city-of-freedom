// One invalid pixel (0/0 in a reflection or a normal) is enough for the glow effect to spread it over the whole picture and turn the screen black.
// Every material cleans its own output here, and the glow cleans what it reads. Import this before any material is compiled.
import * as THREE from 'three';
/** NaN fails every comparison, so it falls to the right side of each step */ export const CLEAN = 'vec3 cleanRGB(vec3 c){return vec3(c.r>0.?min(c.r,64.):0.,c.g>0.?min(c.g,64.):0.,c.b>0.?min(c.b,64.):0.);}';
const C = THREE.ShaderChunk as Record<string, string>; const fix = 'gl_FragColor=vec4(gl_FragColor.r>0.?min(gl_FragColor.r,64.):0.,gl_FragColor.g>0.?min(gl_FragColor.g,64.):0.,gl_FragColor.b>0.?min(gl_FragColor.b,64.):0.,gl_FragColor.a>0.?min(gl_FragColor.a,1.):0.);';
// Air between you and the distance: it thickens slowly, and glows towards the sun.
C.fog_fragment = `#ifdef USE_FOG
 float fogFactor = smoothstep( fogNear, fogFar, vFogDepth ); vec3 airC = fogColor;
 #if defined( STANDARD ) && NUM_DIR_LIGHTS > 0
  { float sd = max( dot( normalize( -vViewPosition ), directionalLights[ 0 ].direction ), 0. ); fogFactor = max( fogFactor, .62 * ( 1. - exp( -vFogDepth * .0011 ) ) ); airC += directionalLights[ 0 ].color * ( .035 * pow( sd, 5. ) + .11 * pow( sd, 40. ) ); fogFactor = min( 1., fogFactor * ( 1. + .7 * pow( sd, 6. ) ) ); }
 #endif
 gl_FragColor.rgb = mix( gl_FragColor.rgb, airC, fogFactor );
#endif`;
C.dithering_fragment += '\n' + fix; C.fog_fragment = C.fog_fragment + '\n' + fix;
/** cleans what the glow samples */ export function safeBloom(b: any) { const m = b.luminancePass?.fullscreenMaterial as THREE.ShaderMaterial | undefined; if (!m || m.fragmentShader.includes('cleanRGB')) return; m.fragmentShader = m.fragmentShader.replace('varying vec2 vUv;', 'varying vec2 vUv;' + CLEAN).replace('vec4 texel=texture2D(inputBuffer,vUv);', 'vec4 texel=texture2D(inputBuffer,vUv);texel=vec4(cleanRGB(texel.rgb),1.);'); m.needsUpdate = true; }
/** Pictures that exist only on the graphics card are drawn again after Windows resets it. */
export const mend: (() => void)[] = [];
export function guard(cv: HTMLCanvasElement) { let el: HTMLElement | null = null; cv.addEventListener('webglcontextlost', e => { e.preventDefault(); if (el) return; el = document.createElement('div'); el.className = 'gpureset'; el.innerHTML = '<b>One moment</b><span>Your graphics card is catching its breath</span>'; document.body.append(el); }); cv.addEventListener('webglcontextrestored', () => { setTimeout(() => { for (const f of mend) try { f(); } catch (e) { console.warn('redraw', e); } const d = el; el = null; d?.classList.add('out'); setTimeout(() => d?.remove(), 900); }, 60); }); }
/** Faces get their moving shapes a moment after the body appears. A mesh drawn in between had no amounts for them, which stopped the whole frame. */
Object.defineProperty(THREE.Mesh.prototype, 'morphTargetInfluences', { configurable: true, get(this: any) { return this._mi ??= [0, 0, 0, 0, 0, 0]; }, set(this: any, v) { this._mi = v; } });
