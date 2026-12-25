// Work that three.js's shaders do and nobody sees, left out for every material of the game: a lamp that is switched
// off, a surface outside the lamp's cone or turned away from it, and most of the sixteen shadow lookups of a pixel
// that is lit, or in shade, all round. Together they were over a quarter of a frame's shading. Imported once, before
// any material is compiled. If a later three.js words its shaders differently, nothing is changed and it only draws
// as much as before.

import { ShaderChunk } from 'three';

type Chunk = 'lights_fragment_begin' | 'shadowmap_pars_fragment';

function swap(name: Chunk, from: string | RegExp, to: string) {
  ShaderChunk[name] = ShaderChunk[name].replace(from, to);
}

const DIRECT = 'RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );';

/** Wraps the body of one kind of light's loop, from `open` to its RE_Direct, in `test`. */
function onlyIf(open: string, test: string) {
  const s = ShaderChunk.lights_fragment_begin;
  const a = s.indexOf(open);
  const b = s.indexOf(DIRECT, a);
  if (a < 0 || b < 0) return;
  ShaderChunk.lights_fragment_begin = `${s.slice(0, a)}${open}\n\t\tif ( ${test} ) {
${s.slice(a + open.length, b)}${DIRECT}\n\t\t}${s.slice(b + DIRECT.length)}`;
}

if (!ShaderChunk.lights_fragment_begin.includes('// thrift')) {
  onlyIf('pointLight = pointLights[ i ];', 'pointLight.color.r + pointLight.color.g + pointLight.color.b > 0.0');
  // Its own shadow map follows, so a pixel the lamp cannot reach does not look anything up in it.
  onlyIf('#undef SPOT_LIGHT_MAP_INDEX\n', 'directLight.visible && dot( geometryNormal, directLight.direction ) > 0.0');
  ShaderChunk.lights_fragment_begin += '\n// thrift\n';

  // The soft filter weighs 4 x 4 points of the shadow map. Its corners and two in the middle settle most pixels.
  const at = (x: string, y: string) => `texture2DCompare( shadowMap, uv + vec2( ${x}, ${y} ), shadowCoord.z )`;
  swap(
    'shadowmap_pars_fragment',
    /shadow = \(\s*texture2DCompare\( shadowMap, uv, shadowCoord\.z \)[\s\S]*?\) \* \( 1\.0 \/ 9\.0 \);/,
    /* glsl */ `float nw = ${at('-dx', '-dy')}, ne = ${at('2.0 * dx', '-dy')}, sw = ${at('-dx', '2.0 * dy')}, se = ${at('2.0 * dx', '2.0 * dy')};
			float a = ${at('0.0', '0.0')}, d = ${at('dx', 'dy')};
			float seen = nw + ne + sw + se + a + d;
			if ( seen == 0.0 || seen == 6.0 ) shadow = seen / 6.0;
			else shadow = (
				a + ${at('dx', '0.0')} + ${at('0.0', 'dy')} + d +
				mix( ${at('-dx', '0.0')}, ${at('2.0 * dx', '0.0')}, f.x ) +
				mix( ${at('-dx', 'dy')}, ${at('2.0 * dx', 'dy')}, f.x ) +
				mix( ${at('0.0', '-dy')}, ${at('0.0', '2.0 * dy')}, f.y ) +
				mix( ${at('dx', '-dy')}, ${at('dx', '2.0 * dy')}, f.y ) +
				mix( mix( nw, ne, f.x ), mix( sw, se, f.x ), f.y )
			) * ( 1.0 / 9.0 );`,
  );
}
