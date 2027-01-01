// What the club's members look like: one look each, which stays theirs. Everyone is somebody: a figure, a face, hair, clothes
// that suit where they live, and something that they always wear. Their frames come from their ratings (roster.ts), and their
// pictures are in public/models/people/members.json (perf/members.cjs draws them; do so again after a change here).

import type { AvatarSpec } from '../cosmetics/catalog';

export type Look = Omit<AvatarSpec, 'frame'>;
type More = Partial<Look>;
const of = (build: 'she' | 'he') => (skin: number, hair: AvatarSpec['hair'], hairColor: string, outfit: AvatarSpec['outfit'], outfitColor: string, face: string, more: More = {}): Look => {
  const [shape, eyes, eyeColor, brows, nose, lips] = face.split(' ');
  return { build, skin, hair, hairColor, outfit, outfitColor, accessory: 'none', face: shape, eyes, eyeColor: IRIS[eyeColor], brows, nose, lips, ...more } as Look;
};
const she = of('she'), he = of('he');
const IRIS: Record<string, string> = { dark: '#2a1a12', brown: '#4a2c1a', amber: '#6b4a24', olive: '#5a6b3a', green: '#3d6a5a', blue: '#3a5a8a', grey: '#6a7480' };
const BLACK = '#1b1715', DARK = '#3b2a20', BROWN = '#6b4a2f', TAWNY = '#a37b4c', FAIR = '#d6b98a', GREY = '#9a9a9a', AUBURN = '#8a3a1c', COPPER = '#c46a2a', PALE = '#e8dcc6', WHITE = '#f2f0ec';

export const LOOKS: Record<string, Look> = {
  'Haruki Tanabe': he(7, 'short', BLACK, 'suit', '#1b2233', 'long narrow dark straight straight medium', { eyewear: 'round' }),
  'Aiko Morimoto': she(6, 'bob', BLACK, 'kimono', '#7a2f4a', 'oval almond dark straight button medium', { hairPart: 'centre', accessory: 'fan' }),
  'Ren Ishikawa': he(0, 'topknot', BLACK, 'kimono', '#28304a', 'long narrow dark thick straight thin', { facialHair: 'stubble' }),
  'Yuna Kurosawa': she(6, 'bun', BLACK, 'kimono', '#2f5a4a', 'heart almond dark soft button thin', { eyewear: 'round' }),
  'Chen Wei-Lun': he(1, 'sidepart', BLACK, 'blazer', '#1f3b33', 'oval almond dark straight straight medium', { eyewear: 'glasses' }),
  'Lin Yu-Ting': she(0, 'long', DARK, 'qipao', '#1d4a63', 'oval round brown soft button medium', { hairPart: 'centre', accessory: 'earrings' }),
  'Hsu Ming-Hao': he(2, 'buzz', BLACK, 'sweater', '#8a4a2a', 'round narrow dark thick broad medium', { headwear: 'cap', wearColor: '#1a2440' }),
  'Grace Leung': she(7, 'wavy', DARK, 'qipao', '#7a1f1b', 'oval upturned brown arched straight full', { accessory: 'pearls' }),
  'Kelvin Tsang': he(1, 'slicked', BLACK, 'suit', '#141414', 'square narrow dark straight straight thin', { accessory: 'glasses' }),
  'Wong Ka-Yan': she(0, 'ponytail', BLACK, 'qipao', '#1f4a3c', 'round almond dark soft button full', { accessory: 'earrings' }),
  'Zhou Lanying': she(7, 'bun', GREY, 'qipao', '#3a2a4a', 'round hooded brown soft straight thin', { accessory: 'pearls', eyewear: 'glasses' }),
  'Li Jiahao': he(0, 'short', BLACK, 'blazer', '#4a2a1e', 'oval almond dark soft straight medium', { accessory: 'hat' }),
  'Song Meixin': she(6, 'braids', BLACK, 'qipao', '#9a2f48', 'heart round dark soft button medium', { accessory: 'earrings' }),
  'Park Ji-woo': he(6, 'sidepart', DARK, 'blazer', '#cfc8b8', 'oval almond brown straight straight full', { hairPart: 'centre', eyewear: 'round' }),
  'Kang Min-seo': she(6, 'long', DARK, 'suit', '#22262e', 'oval upturned brown straight straight medium', { accessory: 'earrings' }),
  'Ivy Lo': she(1, 'bob', BLACK, 'suit', '#5a1f2c', 'heart narrow dark arched straight full', { accessory: 'glasses' }),
  'Huang Zihan': he(1, 'curly', BLACK, 'sweater', '#3d5a48', 'round round dark thick button medium', { eyewear: 'glasses' }),
  'Rachel Tan': she(1, 'wavy', DARK, 'blazer', '#1d3f8a', 'oval almond brown soft straight medium', { hairPart: 'centre', accessory: 'pearls' }),
  'Darren Goh': he(2, 'short', BLACK, 'blazer', '#7a6a4a', 'square almond dark thick broad medium', { accessory: 'aviators' }),
  'Nur Aisyah Rahman': she(2, 'long', BLACK, 'blazer', '#0f4a46', 'oval round dark arched button full', { hairPart: 'centre', accessory: 'earrings' }),
  'Benjamin Ong': he(1, 'sidepart', GREY, 'suit', '#2e3440', 'long hooded dark thick straight thin', { accessory: 'glasses' }),
  'Ploy Srisuk': she(2, 'topknot', BLACK, 'sweater', '#b9782a', 'heart upturned dark soft button full', { accessory: 'earrings' }),
  'Miguel Santos': he(3, 'slicked', BLACK, 'blazer', '#e9e4d8', 'square almond dark thick broad full', { facialHair: 'stubble', eyewear: 'sunglasses' }),
  'Andrea Villanueva': she(2, 'wavy', DARK, 'sweater', '#a8423a', 'round round brown soft button full', { headwear: 'beret', wearColor: '#2a1f1c' }),
  'Putri Wijaya': she(3, 'bun', BLACK, 'blazer', '#5a2d5c', 'oval almond dark arched straight full', { accessory: 'earrings' }),
  'Nguyen Thao Linh': she(1, 'long', BLACK, 'qipao', '#e6dcc4', 'oval almond dark soft straight medium', { hairPart: 'centre', accessory: 'pearls' }),
  'Omar Al Mansouri': he(3, 'short', BLACK, 'kandura', '#f5f3ee', 'square almond dark thick aquiline medium', { facialHair: 'beard', accessory: 'aviators' }),
  'Layla Haddad': she(2, 'wavy', DARK, 'suit', '#1a1a1e', 'oval upturned brown arched aquiline full', { accessory: 'earrings' }),
  'Rashid Al Nuaimi': he(8, 'buzz', BLACK, 'kandura', '#f5f3ee', 'long hooded dark thick aquiline medium', { facialHair: 'goatee', accessory: 'glasses' }),
  'Fatima Al Suwaidi': she(1, 'long', BLACK, 'blazer', '#17171b', 'oval almond dark thick straight full', { accessory: 'pearls' }),
  'Yousef Karam': he(2, 'curly', BLACK, 'blazer', '#1a2440', 'oval round brown thick aquiline full', { facialHair: 'beard', eyewear: 'round' }),
  'Noor Al Harthy': she(3, 'ponytail', BLACK, 'sweater', '#7a6a8a', 'heart round dark arched straight full', { hairPart: 'centre', accessory: 'earrings' }),
  'Karim Nassar': he(2, 'sidepart', DARK, 'suit', '#3a3f4a', 'square hooded olive thick aquiline medium', { facialHair: 'stubble', accessory: 'hat' }),
  'Sara Al Qahtani': she(2, 'bob', BLACK, 'blazer', '#8a3f2c', 'round almond dark thick aquiline full', { hairPart: 'centre', eyewear: 'glasses' }),
  'Priya Raman': she(3, 'braids', BLACK, 'qipao', '#8a2146', 'oval round dark arched straight full', { accessory: 'earrings' }),
  'Arjun Mehta': he(8, 'short', BLACK, 'blazer', '#1f2a44', 'oval almond brown thick straight medium', { facialHair: 'stubble', eyewear: 'glasses' }),
  'Kavya Iyer': she(4, 'curly', BLACK, 'sweater', '#c08c30', 'heart round dark soft button full', { eyewear: 'round' }),
  'Rohan Kapoor': he(2, 'sidepart', BLACK, 'qipao', '#5a1f2c', 'square almond amber thick straight medium', { facialHair: 'beard' }),
  'Anjali Perera': she(9, 'long', BLACK, 'blazer', '#2f6a5a', 'oval almond dark soft broad full', { hairPart: 'centre', accessory: 'pearls' }),
  'Zara Qureshi': she(1, 'wavy', DARK, 'qipao', '#1f6a6a', 'heart upturned amber arched aquiline medium', { hairPart: 'centre', accessory: 'earrings' }),
  'Tanvir Hossain': he(9, 'curly', BLACK, 'sweater', '#4a5a3a', 'long round dark thick straight full', { facialHair: 'moustache', accessory: 'glasses' }),
  'Eleanor Whitcombe': she(6, 'bob', WHITE, 'blazer', '#2a3350', 'long hooded blue soft aquiline thin', { accessory: 'pearls' }),
  'James Okafor': he(5, 'buzz', BLACK, 'suit', '#26304a', 'square almond dark straight broad full', { facialHair: 'goatee', accessory: 'glasses' }),
  'Camille Durand': she(0, 'bob', AUBURN, 'sweater', '#1a1a1c', 'oval almond olive arched straight medium', { hairPart: 'centre', headwear: 'beret', wearColor: '#7a1f1b' }),
  'Lukas Brenner': he(6, 'short', TAWNY, 'sweater', '#3b3d42', 'square hooded blue thick straight thin', { facialHair: 'beard', headwear: 'beanie', wearColor: '#a8552b' }),
  'Sofie van Dijk': she(6, 'long', FAIR, 'sweater', '#4f6f8c', 'oval round blue soft button medium', { eyewear: 'round' }),
  'Giulia Ferraro': she(0, 'wavy', BROWN, 'suit', '#e2dccd', 'oval upturned brown arched aquiline full', { eyewear: 'sunglasses' }),
  'Mateo Ruiz': he(7, 'wavy', DARK, 'blazer', '#5a4321', 'long almond brown thick aquiline medium', { facialHair: 'stubble', accessory: 'hat' }),
  'Annika Lindqvist': she(6, 'ponytail', PALE, 'sweater', '#d9ccb2', 'heart almond grey soft straight thin', { hairPart: 'centre', accessory: 'earrings' }),
  'Inês Carvalho': she(1, 'curly', DARK, 'blazer', '#1d5f80', 'round almond amber thick straight medium', { accessory: 'earrings' }),
  'Elif Demir': she(0, 'long', BROWN, 'suit', '#4a1f3a', 'oval upturned olive arched aquiline full', { hairPart: 'centre', accessory: 'pearls' }),
  'Felix Ammann': he(0, 'slicked', GREY, 'suit', '#2b2f36', 'long hooded blue straight straight thin', { accessory: 'glasses' }),
  'Ruth Goldberg': she(0, 'curly', WHITE, 'blazer', '#7a2a5a', 'round hooded brown soft aquiline thin', { accessory: 'pearls', eyewear: 'glasses' }),
  'Marcus Bell': he(5, 'shaved', BLACK, 'suit', '#1a1a1e', 'oval almond dark thick broad full', { facialHair: 'beard', eyewear: 'round' }),
  'Diane Feldman': she(1, 'short', PALE, 'sweater', '#d98a70', 'heart almond green soft straight thin', { headwear: 'visor', wearColor: '#24506a' }),
  'Sophie Chen-Martin': she(0, 'sidepart', DARK, 'blazer', '#3a5a4a', 'oval almond brown soft straight medium', { eyewear: 'glasses' }),
  'Daniel Kwan': he(1, 'short', BLACK, 'sweater', '#7a1f1b', 'oval almond dark straight button medium', { headwear: 'beanie', wearColor: '#3b3b3b' }),
  'Theo Lambert': he(6, 'curly', COPPER, 'blazer', '#2a4a6a', 'oval round green thick straight medium', { facialHair: 'stubble', eyewear: 'round' }),
  'Bernadette Kaplan': she(0, 'bun', GREY, 'suit', '#123a5a', 'square hooded grey arched aquiline thin', { accessory: 'glasses' }),
  'Isabela Moreira': she(9, 'afro', BLACK, 'blazer', '#c99a2e', 'round almond amber arched broad full', { accessory: 'earrings' }),
  'Valeria Ortega': she(8, 'braids', DARK, 'blazer', '#9a2a2a', 'oval almond dark thick straight full', { accessory: 'earrings' }),
  'Olivia Hartley': she(6, 'wavy', FAIR, 'blazer', '#e6e0d4', 'oval round blue soft button medium', { hairPart: 'centre', eyewear: 'sunglasses' }),
  'Jack Nguyen': he(1, 'topknot', BLACK, 'sweater', '#55563a', 'oval almond dark straight straight full', { facialHair: 'stubble', eyewear: 'round' }),
  'Mere Te Rangi': she(3, 'long', BLACK, 'sweater', '#1f5a4a', 'round almond dark thick broad full', { accessory: 'earrings' }),
};
