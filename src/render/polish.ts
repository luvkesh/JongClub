// What polished things on the table mirror: the room, but not the lamp above them.

/** How strongly flat polished things mirror what is straight above them (about 40% of glass); at a slant they still shine. */
export const FLAT_IOR = 1.28;

/**
 * Goes in place of `lights_fragment_maps`. A flat top mirrors one spot of the room all over. Seen steeply, as on a
 * phone held upright, that spot is the lamp, and dark polish would turn grey from end to end: there it mirrors next
 * to nothing. `metal` is how much of a metal the surface is (brass is as bright as what it mirrors, and stays so);
 * `dark`, how much the grey would show on it.
 */
export const noLampInTops = (metal: string, dark = '1.0') => /* glsl */ `#include <lights_fragment_maps>
#if defined(USE_ENVMAP) && defined(RE_IndirectSpecular)
{
  vec3 up = normalize((viewMatrix * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
  float lamp = 0.94 * (${dark}) * smoothstep(0.82, 0.92, dot(reflect(-geometryViewDir, geometryNormal), up)) * smoothstep(0.93, 0.98, dot(geometryNormal, up));
  radiance *= 1.0 - lamp * (1.0 - ${metal});
  #ifdef USE_CLEARCOAT
  clearcoatRadiance *= 1.0 - lamp;
  #endif
}
#endif`;

/** `dark` for things of any colour: white hides the lamp's mirror image; dark stone, lacquer and glaze would be bleached by it. */
export const BY_COLOUR = '1.0 - smoothstep(0.35, 0.75, dot(diffuseColor.rgb, vec3(0.2126, 0.7152, 0.0722)))';
