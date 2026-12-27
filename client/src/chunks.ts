// Changes to three.js' shaders that every material picks up. Imported before any material is compiled.
import { ShaderChunk } from 'three';
// A lamp that is off or out of reach still went through the whole reflection formula for every pixel. Skip it instead.
const f = ShaderChunk.lights_fragment_begin, call = 'RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );';
const out = f.split(call).join('if ( directLight.visible ) { ' + call + ' }'); if (out === f) console.warn('three.js changed: unlit lamps are not skipped'); ShaderChunk.lights_fragment_begin = out;
// Haze glows towards the sun or the moon, as real air does, and thickens near the ground.
const gf = ShaderChunk.fog_fragment, mix = 'gl_FragColor.rgb = mix( gl_FragColor.rgb, fogColor, fogFactor );';
ShaderChunk.fog_fragment = gf.replace(mix, `vec3 hazeC = fogColor;
#if defined( STANDARD ) && NUM_DIR_LIGHTS > 0
	float hz = max( dot( normalize( - vViewPosition ), directionalLights[ 0 ].direction ), 0. ); hazeC += directionalLights[ 0 ].color * ( pow( hz, 24. ) * .16 + pow( hz, 5. ) * .05 ); fogFactor = max( fogFactor, smoothstep( 20., 620., vFogDepth ) * ( .1 + .34 * pow( hz, 6. ) ) );
#endif
	gl_FragColor.rgb = mix( gl_FragColor.rgb, hazeC, fogFactor );`);
