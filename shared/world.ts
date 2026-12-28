// Deterministic city layout. Client (visuals, prediction) and server (validation, NPCs) build the same world from this file.
import * as L from './land.ts'; export * as LAND from './land.ts';
export const PITCH = 84, N = 8, HALF = 336, ROAD = 14, BLOCK = 70, WALK = 4, SEA_Y = -0.75, FLOOR = 0.15, ROOM_H = 3.5;
export type Box = { x0: number; z0: number; x1: number; z1: number; y0: number; y1: number; door?: string; soft?: boolean; /** an open door */ off?: boolean };
export type Surf = { x0: number; z0: number; x1: number; z1: number; h0: number; h1: number; axis: 0 | 1; c?: number; tag?: string };
export type Lot = { m: string; x: number; z: number; r: number; v: number };
export type Prop = { m: string; x: number; y: number; z: number; r: number; s?: number };
export type PlaceKind = 'cafe' | 'market' | 'clothes' | 'food' | 'bank' | 'police' | 'hospital' | 'dealer' | 'garage' | 'laundry' | 'taxi' | 'depot' | 'home' | 'biz' | 'hq' | 'airport' | 'guns' | 'jewel' | 'pharmacy' | 'tech' | 'barber' | 'boats' | 'contact';
export type Place = { id: string; kind: PlaceKind; name: string; ar: string; bx: number; bz: number; side: number; w: number; d: number; up: number; mat: string; x: number; z: number; r: number; door: number; doorW: number; price?: number; look?: string; at?: number };
export const rng = (s: number) => () => { s |= 0; s = (s + 0x6d2b79f5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
export const blockX = (i: number) => -HALF + PITCH / 2 + i * PITCH;
export type Zone = 'downtown' | 'rich' | 'residential' | 'beach' | 'poor' | 'criminal' | 'industrial' | 'airport' | 'countryside' | 'sea' | 'sky' | 'azul' | 'mesa' | 'pines' | 'magnolia';
export const ZONES: Record<Zone, { en: string; ar: string }> = {
  downtown: { en: 'Downtown', ar: 'وسط البلد' }, rich: { en: 'Palm Heights', ar: 'تلال النخيل' }, residential: { en: 'Nasr District', ar: 'حي النصر' }, beach: { en: 'The Corniche', ar: 'الكورنيش' },
  poor: { en: 'Harafish Quarter', ar: 'حارة الحرافيش' }, criminal: { en: 'El Batniya', ar: 'الباطنية' }, industrial: { en: 'Workshops Zone', ar: 'منطقة الورش' }, airport: { en: 'Freedom Airport', ar: 'مطار الحرية' },
  countryside: { en: 'Delta Road', ar: 'طريق الدلتا' }, azul: { en: 'Puerto Azul', ar: 'بويرتو أزول' }, mesa: L.STATES.mesa, pines: L.STATES.pines, magnolia: L.STATES.magnolia, sea: { en: 'The Bay', ar: 'الخليج' }, sky: { en: 'Sky Track', ar: 'مضمار السما' } };
export const blockZone = (i: number, j: number): Zone => j < 2 ? (i < 3 ? 'rich' : 'residential') : j < 5 ? (i < 3 ? 'beach' : i < 6 ? 'downtown' : 'residential') : i < 3 ? 'poor' : i < 6 ? (j === 5 ? 'residential' : 'criminal') : 'industrial';
export function zoneAt(x: number, z: number, y = 0): Zone {
  if (y > 24 && x < -420 && x > -1100) return 'sky'; if (onIsle(x, z)) return 'azul';
  if (L.shore(x, z) < -6) return 'sea'; if (Math.abs(x) > HALF + 7 || Math.abs(z) > HALF + 7) { if (x > HALF && x < 735 && Math.abs(z) < 505) return 'airport'; const s = L.stateAt(x, z); if (s !== 'coast') return s; return x < -HALF - 7 && Math.abs(z) < HALF ? 'beach' : 'countryside'; }
  const c = (v: number) => Math.max(0, Math.min(7, Math.floor((v + HALF) / PITCH))); return blockZone(c(x), c(z));
}
const S_EW = ['Freedom Street|شارع الحرية', 'Lemon Street|شارع الليمون', 'Saad Street|شارع سعد', 'Opera Street|شارع الأوبرا', 'Republic Street|شارع الجمهورية', 'Harbour Street|شارع المينا', 'Coppersmiths Street|شارع النحاسين', 'Mill Street|شارع الطاحونة', 'Delta Street|شارع الدلتا'];
const S_NS = ['Corniche Road|طريق الكورنيش', 'Jasmine Street|شارع الياسمين', 'Pharaoh Street|شارع الفراعنة', 'Museum Street|شارع المتحف', 'Midan Street|شارع الميدان', 'Garden Street|شارع الجنينة', 'Station Street|شارع المحطة', 'Workshops Street|شارع الورش', 'Airport Road|طريق المطار'];
export function streetAt(x: number, z: number, y = 0) {
  const zn = zoneAt(x, z, y); if (zn === 'azul' || zn === 'sky' || zn === 'sea' || zn === 'airport') return ZONES[zn]; if (zn === 'mesa' || zn === 'pines' || zn === 'magnolia' || zn === 'countryside') { const t = L.TOWNS.find(t => Math.hypot(x - t.x, z - t.z) < t.r), S = L.STATES[L.stateAt(x, z)]; return t ? { en: `${t.name}, ${S.en}`, ar: t.ar } : L.nearRoad(x, z).d < 22 ? { en: `Interstate 7, ${S.en}`, ar: S.ar } : { en: S.en, ar: S.ar }; }
  const i = Math.max(0, Math.min(N, Math.round((x + HALF) / PITCH))), j = Math.max(0, Math.min(N, Math.round((z + HALF) / PITCH)));
  const dx = Math.abs(x + HALF - i * PITCH), dz = Math.abs(z + HALF - j * PITCH), [en, ar] = (dx < dz ? S_NS[i] : S_EW[j]).split('|'); return { en, ar };
}
export const BLD: Record<string, { w: number; h: number; x0: number; x1: number; y0: number; y1: number; bw: number; bd: number }> = Object.fromEntries(([
  ['villa_a', 13, 11, 7.5, -7.15, 7.15, -11.09, 5.65], ['villa_b', 15, 12, 7.4, -8.15, 8.15, -11.32, 6.15], ['villa_c', 12, 12, 8.5, -6.65, 6.65, -11.17, 6.5], ['med_a', 16, 13, 11.8, -8.3, 8.3, -7.7, 6.8], ['med_b', 18, 14, 15.8, -9.5, 9.5, -8.2, 7.5],
  ['old_a', 14, 13, 17, -7.15, 7.15, -6.8, 6.5], ['old_b', 16, 13, 20.3, -8.15, 8.15, -6.8, 6.5], ['terrace_a', 18, 11, 16.2, -9.25, 9.25, -5.75, 5.75], ['apt_a', 18, 15, 20.3, -9.3, 9.3, -8.7, 8.7], ['apt_b', 20, 16, 23, -10.3, 10.3, -9.2, 8.3], ['apt_c', 16, 15, 20.2, -8.3, 8.3, -8.7, 8.7],
  ['mid_a', 32, 15, 29.6, -16, 17.29, -9.1, 7.5], ['mid_b', 30, 16, 38.3, -16.29, 15, -10.4, 9.2], ['tower_a', 28, 26, 83, -14, 14, -13, 13], ['sky_a', 30, 30, 124.6, -15.35, 15.35, -16.9, 15.35], ['sky_b', 32, 30, 157.3, -16.35, 16.35, -16.9, 15.35], ['sky_c', 30, 32, 127.1, -15.35, 15.35, -17.9, 16.35],
  ['fac_a', 34, 26, 16.5, -17, 17, -13, 13], ['fac_b', 30, 24, 8.3, -15, 15, -12, 12],
  // detailed models, client/public/assets/city/b
  ...([['off1', 33.6, 29.8, 127.5], ['off2', 45, 30, 97.8], ['off3', 48, 23.4, 105.3], ['mod5', 48.8, 26.4, 17.2], ['vista', 42.2, 31.8, 51.7], ['medapt', 18.8, 18.8, 15.9], ['ven1', 12, 12.4, 9.7], ['ven2', 12.6, 10, 13.2], ['hotel', 25, 16.8, 21.6], ['house', 11.6, 17, 6.3], ['one', 21.6, 19, 5.4], ['retreat', 20.2, 14.2, 6.3], ['mini', 28.2, 10.4, 8.1], ['brut', 34, 18.6, 55.8], ['ware', 32.8, 13.8, 5.3]] as [string, number, number, number][]).map(([k, w, d, h]) => [k, w, d, h, -w / 2, w / 2, -d / 2, d / 2])] as [string, ...number[]][]).map(([k, bw, bd, h, x0, x1, y0, y1]) => [k, { w: x1 - x0, h, x0, x1, y0, y1, bw, bd }]));
export const DETAILED = new Set(['off1', 'off2', 'off3', 'mod5', 'vista', 'medapt', 'ven1', 'ven2', 'hotel', 'house', 'one', 'retreat', 'mini', 'brut', 'ware', 'old_a', 'apt_a', 'apt_c', 'sky_b']);
const ZM: Record<string, string[]> = { downtown: ['off1', 'vista', 'off3', 'hotel', 'off2', 'brut', 'sky_b', 'hotel', 'mid_b'], rich: ['house', 'retreat', 'one', 'villa_b', 'house', 'one'], residential: ['medapt', 'hotel', 'apt_a', 'vista', 'ven2', 'apt_c'], beach: ['old_a', 'apt_c', 'hotel', 'apt_a', 'old_a', 'mod5'], poor: ['ven1', 'ven2', 'old_a', 'ven1', 'medapt'], criminal: ['ven2', 'ven1', 'terrace_a', 'brut', 'ware'], industrial: ['ware', 'mini', 'ware', 'fac_b'] };
const pl = (id: string, kind: PlaceKind, name: string, ar: string, bx: number, bz: number, side: number, w: number, d: number, up: number, mat: string, price?: number, look?: string, at?: number): Place => ({ id, kind, name, ar, bx, bz, side, w, d, up, mat, price, look, at, x: 0, z: 0, r: 0, door: 0, doorW: kind === 'garage' || kind === 'depot' ? 5 : kind === 'dealer' || kind === 'airport' ? 4.4 : 1.5 });
export const PLACES: Place[] = [
  pl('ahwa', 'cafe', "Hassan's Coffeehouse", 'قهوة عم حسن', 2, 5, 2, 12, 11, 3, 'OldTown'), pl('market', 'market', 'Baraka Fresh', 'سوبر ماركت البركة', 4, 1, 0, 13, 11, 4, 'Apartment'), pl('clothes', 'clothes', 'Thread & Crown', 'شياكة للملابس', 3, 3, 1, 12, 10, 3, 'MidriseConcrete'),
  pl('koshary', 'food', 'The Omda Kitchen', 'كشري العمدة', 3, 4, 2, 12, 10, 3, 'MidriseConcrete'), pl('bank', 'bank', 'Freedom Trust Bank', 'بنك الحرية', 5, 2, 0, 18, 13, 3, 'House2Stone'), pl('police', 'police', 'Police Headquarters', 'مديرية الأمن', 5, 4, 2, 20, 14, 2, 'House2Stone'),
  pl('hospital', 'hospital', 'El Salam Hospital', 'مستشفى السلام', 6, 3, 3, 20, 14, 3, 'MidriseConcrete'), pl('dealer', 'dealer', 'Nile Prestige Motors', 'معرض النيل للسيارات', 6, 2, 0, 28, 17, 0, 'GlassTower'), pl('garage', 'garage', "Sayed's Speed Shop", 'ورشة الأسطى سيد', 6, 5, 2, 18, 14, 0, 'Industrial'),
  pl('laundry', 'laundry', 'Bubble & Spin Laundry', 'مغسلة بياض الثلج', 4, 7, 2, 12, 14, 3, 'OldTown'), pl('taxi', 'taxi', 'Freedom Cabs', 'مكتب تاكسي الحرية', 2, 4, 1, 12, 9, 2, 'Mediterranean'), pl('depot', 'depot', 'Swift Parcel Depot', 'سريع للتوصيل', 7, 6, 2, 20, 14, 0, 'Industrial'),
  pl('h_studio', 'home', 'Harafish Studio', 'استوديو الحرافيش', 1, 6, 2, 9, 9, 3, 'OldTown', 9000), pl('h_nasr', 'home', 'Nasr Apartment', 'شقة النصر', 5, 0, 0, 12, 11, 4, 'Apartment', 26000), pl('h_garden', 'home', 'Garden Apartment', 'شقة الجنينة', 7, 1, 0, 13, 11, 4, 'Apartment', 38000),
  pl('h_beach', 'home', 'Corniche Flat', 'شقة الكورنيش', 0, 3, 3, 14, 12, 2, 'Mediterranean', 72000), pl('h_villa', 'home', 'Jasmine Villa', 'فيلا الياسمين', 1, 0, 0, 17, 13, 1, 'House2Plaster', 160000), pl('h_palace', 'home', 'Palm Heights Mansion', 'قصر تلال النخيل', 0, 1, 3, 22, 15, 1, 'House2Stone', 420000),
  pl('b_cafe', 'biz', 'Salt & Ember Café', 'كافيه الكورنيش', 0, 2, 3, 13, 11, 2, 'Mediterranean', 30000, 'cafe'), pl('b_food', 'biz', 'The Golden Falafel', 'بيت الفول والفلافل', 5, 5, 2, 12, 10, 3, 'Apartment', 18000, 'food'), pl('b_clothes', 'biz', 'Velvet Row', 'بوتيك الميدان', 4, 2, 0, 12, 10, 3, 'MidriseTimber', 45000, 'clothes'),
  pl('b_garage', 'biz', 'Redline Garage', 'ورشة الطريق', 7, 7, 2, 18, 13, 0, 'Industrial', 60000, 'garage'), pl('b_market', 'biz', 'The Corner Basket', 'ميني ماركت الباطنية', 3, 6, 2, 12, 10, 2, 'OldTown', 22000, 'market'),
  pl('hq', 'hq', 'Old Mill Hideout', 'مقر الطاحونة', 5, 7, 1, 16, 13, 2, 'OldTown', 25000), pl('airport', 'airport', 'Airport Terminal', 'صالة المطار', -1, -1, 3, 40, 18, 0, 'GlassTower'),
  pl('guns', 'guns', 'Iron Falcon Arms', 'صقر للسلاح', 4, 6, 1, 13, 11, 2, 'OldTown'), pl('jewel', 'jewel', 'Nefertiti Diamonds', 'مجوهرات نفرتيتي', 4, 4, 0, 15, 11, 3, 'MidriseConcrete'), pl('pharmacy', 'pharmacy', 'GreenCross Pharmacy', 'صيدلية الشفا', 6, 1, 2, 12, 10, 4, 'Apartment'),
  pl('tech', 'tech', 'Volt Electronics', 'بايت للإلكترونيات', 3, 2, 0, 12, 10, 3, 'MidriseTimber'), pl('bakery', 'food', "Dina's Golden Crust", 'مخبز أم دينا', 1, 4, 1, 12, 10, 2, 'Mediterranean'), pl('cafe2', 'cafe', 'Skyline Coffee Bar', 'قهوة السطوح', 5, 3, 0, 13, 11, 3, 'MidriseConcrete'),
  pl('market2', 'market', 'Jasmine Gourmet', 'بقالة الياسمين', 2, 0, 2, 13, 11, 1, 'House2Plaster'), pl('clothes2', 'clothes', 'Maison Zizi', 'أتيليه زيزي', 2, 1, 0, 13, 10, 1, 'House2Stone'), pl('barber', 'barber', "Basha's Barber Lounge", 'حلاق الباشا', 2, 6, 1, 11, 9, 3, 'OldTown'),
  pl('garage2', 'garage', 'Runway Tuning', 'ورشة طريق المطار', 7, 4, 1, 18, 14, 0, 'Industrial'), pl('boats', 'boats', 'Blue Anchor Marine', 'مارينا الخليج', 0, 4, 3, 16, 12, 1, 'Mediterranean'), pl('b_fish', 'biz', 'The Salty Net Grill', 'مشويات الكورنيش', 0, 5, 3, 13, 11, 2, 'Mediterranean', 52000, 'food'),
  pl('b_cafe2', 'biz', 'Night Train Café', 'قهوة المحطة', 6, 6, 0, 12, 10, 1, 'Industrial', 21000, 'cafe'), pl('h_pent', 'home', 'Nile Tower Penthouse', 'بنتهاوس برج النيل', 4, 2, 2, 20, 14, 6, 'GlassTower', 310000), pl('h_loft', 'home', 'Workshops Loft', 'لوفت الورش', 6, 7, 0, 14, 12, 2, 'Industrial', 19000),
  pl('h_old', 'home', 'Batniya Rooms', 'أوض الباطنية', 4, 5, 1, 11, 10, 3, 'OldTown', 13000), pl('h_sea', 'home', 'Bay View House', 'بيت الخليج', 0, 0, 3, 18, 13, 1, 'House2Stone', 240000), pl('h_family', 'home', 'Lemon Street House', 'بيت شارع الليمون', 4, 0, 2, 15, 12, 1, 'House2Plaster', 98000),
  // Puerto Azul, across the bay: placed by hand along the main street (bx -2)
  pl('z_air', 'airport', 'Puerto Azul Airfield', 'مطار بويرتو أزول', -2, 0, 1, 22, 13, 0, 'GlassTower'), pl('z_market', 'market', 'Mercado Azul', 'سوق أزول', -2, 0, 3, 13, 11, 1, 'Mediterranean'), pl('z_cafe', 'cafe', 'Café del Mar', 'كافيه ديل مار', -2, 0, 3, 13, 11, 2, 'Mediterranean'),
  pl('z_clothes', 'clothes', 'Boutique Marisol', 'بوتيك ماريسول', -2, 0, 3, 12, 10, 1, 'Mediterranean'), pl('z_guns', 'guns', 'La Armería', 'لا أرميريا', -2, 0, 1, 13, 11, 1, 'OldTown'), pl('z_contact', 'contact', 'Casa Vargas', 'بيت فارجاس', -2, 0, 1, 14, 12, 2, 'OldTown'),
  pl('z_garage', 'garage', 'Taller Rápido', 'ورشة رابيدو', -2, 0, 1, 17, 13, 0, 'Industrial'), pl('z_police', 'police', 'Policía Azul', 'شرطة أزول', -2, 0, 3, 18, 13, 1, 'House2Stone'), pl('h_azul', 'home', 'Villa Azul', 'فيلا أزول', -2, 0, 3, 18, 13, 1, 'House2Plaster', 190000), pl('h_azul2', 'home', 'Calle Mayor Flat', 'شقة كايي مايور', -2, 0, 1, 12, 11, 2, 'Mediterranean', 42000),
  // the three inland towns (bx -3), placed by hand along the interstate
  pl('m_diner', 'food', "Route Star Diner", 'مطعم نجمة الطريق', -3, 0, 0, 17, 11, 0, 'House2Plaster'),
  pl('m_garage', 'garage', "Mesa Auto Works", 'ورشة ميسا', -3, 0, 2, 18, 14, 0, 'Industrial'),
  pl('m_guns', 'guns', "Coyote Arms", 'سلاح كايوتي', -3, 0, 0, 13, 11, 0, 'MidriseTimber'),
  pl('m_home', 'home', "Red Mesa Ranch", 'مزرعة رد ميسا', -3, 0, 2, 18, 13, 0, 'House2Plaster', 86000),
  pl('p_cafe', 'cafe', "Timberline Lodge", 'نزل تمبرلاين', -3, 0, 1, 15, 12, 1, 'MidriseTimber'),
  pl('p_market', 'market', "Summit General Store", 'بقالة القمة', -3, 0, 3, 14, 11, 0, 'MidriseTimber'),
  pl('p_home', 'home', "Silver Pines Cabin", 'كوخ سيلفر باينز', -3, 0, 1, 14, 11, 1, 'MidriseTimber', 124000),
  pl('f_food', 'food', "Smokehouse 61", 'مشويات ٦١', -3, 0, 2, 15, 11, 0, 'MidriseTimber'),
  pl('f_market', 'market', "Magnolia Farm Stand", 'سوق المزرعة', -3, 0, 0, 14, 11, 0, 'House2Plaster'),
  pl('f_home', 'home', "Willow Creek Farmhouse", 'بيت المزرعة', -3, 0, 2, 18, 13, 1, 'House2Plaster', 78000),
];
// ---- Puerto Azul: an island at the far side of the bay
export const ISLE = { x: -2000, z: 0, rx: 330, rz: 380, st: 230, strip: -2235, pier: 34 }; export const PIER = { z: -43, x0: -462, x1: -352 };
const isleR = (x: number, z: number) => Math.hypot((x - ISLE.x) / ISLE.rx, (z - ISLE.z) / ISLE.rz); /** lifeguard towers and snack kiosks on the beach */ export const TOWERS: [number, number][] = [[-390, -250], [-390, -130], [-390, 10], [-390, 130], [-390, 250]], KIOSKS: [number, number][] = [[-356, -190], [-356, -10], [-356, 100], [-356, 215]];
export const onIsle = (x: number, z: number) => x < -1500 && isleR(x, z) < 1.04;
const ISLE_AT: [string, number][] = [['z_cafe', 24], ['z_market', 46], ['z_clothes', 68], ['h_azul', 96], ['z_police', -30], ['z_guns', 30], ['z_contact', 56], ['h_azul2', 82], ['z_garage', -32]];
export type Side = 'city' | 'azul';
export const BERTH: Record<Side, { boat: [number, number, number]; plane: [number, number, number] }> = { city: { boat: [-446, -51, -Math.PI / 2], plane: [604, -190, Math.PI / 2] }, azul: { boat: [-1612, 43, Math.PI / 2], plane: [-2196, -78, -Math.PI / 2] } };
export const countryAt = (x: number): Side => x < -1250 ? 'azul' : 'city';
export const nearest = (kind: PlaceKind, x: number, z: number) => PLACES.filter(p => p.kind === kind).reduce((a, b) => Math.hypot(a.x - x, a.z - z) < Math.hypot(b.x - x, b.z - z) ? a : b);
export const placeById = Object.fromEntries(PLACES.map(p => [p.id, p])) as Record<string, Place>;
// ---- local <-> world for places (r = 0..3 quarter turns, front faces local +Z)
const CS = [[1, 0], [0, 1], [-1, 0], [0, -1]];
export const toWorld = (p: { x: number; z: number; r: number }, lx: number, lz: number): [number, number] => { const [c, s] = CS[p.r]; return [p.x + lx * c + lz * s, p.z - lx * s + lz * c]; };
export const toLocal = (p: { x: number; z: number; r: number }, x: number, z: number): [number, number] => { const [c, s] = CS[p.r], dx = x - p.x, dz = z - p.z; return [dx * c - dz * s, dx * s + dz * c]; };
export const inPlace = (p: Place, x: number, z: number, pad = 0) => { const [a, b] = toLocal(p, x, z); return Math.abs(a) < p.w / 2 + pad && Math.abs(b) < p.d / 2 + pad; };
export const placeAt = (x: number, z: number) => PLACES.find(p => inPlace(p, x, z));
export const doorPos = (p: Place, out = 0) => toWorld(p, p.door, p.d / 2 + out);
/** where the keeper stands, and where a customer stands */
export const counterOf = (p: Place): { keeper: [number, number, number]; cust: [number, number] } => {
  const z = p.kind === 'laundry' ? -.4 : -p.d / 2 + (p.kind === 'home' ? 2 : 1.5), x = p.kind === 'garage' || p.look === 'garage' || p.kind === 'depot' ? -p.w / 2 + 2 : p.kind === 'dealer' ? -p.w / 2 + 4 : 0;
  const k = toWorld(p, x, z), c = toWorld(p, x, z + 2.3); return { keeper: [k[0], k[1], p.r * Math.PI / 2], cust: c };
};
/** small-town buildings (wild/town.glb): half width, how far they reach forward, depth, height */
export const TOWNB: Record<string, [number, number, number, number]> = { shop_a: [4.6, 0, 12, 6.6], shop_b: [3.8, 0, 12, 8], shop_c: [5.35, 0, 12, 5.9], shop_d: [4.3, 0, 12, 8.4], shop_e: [4.9, 0, 12, 6.9], gas: [7.2, 15.5, 6.6, 4], motel: [15, 5.6, 7.2, 4], church: [4.7, 1.5, 15, 9], home_a: [5.1, 3.5, 8, 6], home_b: [5.1, 3.5, 8, 8], home_c: [5.1, 3.5, 8, 8], home_d: [5.1, 3.5, 8, 6], cabin_a: [3.8, 2.8, 8, 6], cabin_b: [4.9, 2.8, 11, 9] };
const ROWS: string[][][] = [[['motel', 'shop_a', 'shop_c', 'shop_b', 'shop_e', 'home_d', 'shop_d', 'home_a'], ['gas', 'shop_e', 'shop_d', 'shop_a', 'shop_b', 'shop_c', 'home_a', 'home_d']], [['cabin_b', 'cabin_a', 'shop_a', 'shop_d', 'shop_c', 'shop_b', 'motel'], ['gas', 'shop_c', 'shop_b', 'shop_a', 'shop_e', 'cabin_b', 'cabin_a', 'church']], [['home_b', 'church', 'shop_b', 'shop_a', 'shop_e', 'shop_d', 'gas', 'home_c'], ['home_c', 'home_a', 'shop_d', 'shop_c', 'shop_a', 'shop_b', 'shop_e', 'motel']]], BACK = [['home_d', 'home_a', 'home_d', 'home_c', 'home_a'], ['cabin_a', 'cabin_b', 'cabin_a', 'home_b', 'cabin_b', 'cabin_a'], ['home_b', 'home_a', 'home_c', 'home_d', 'home_b', 'home_a']];
/** footprints for the map */ export const TOWNH: Box[] = [];
/** town streets and sidewalks: nothing grows here */ export const paved = (x: number, z: number) => L.TOWNS.some(t => { const u = Math.abs(t.dir ? z - t.z : x - t.x), o = Math.abs(t.dir ? x - t.x : z - t.z); return u < 118 && (o < 16.4 || o > 43.5 && o < 52.5 && u < 96 || u < 5.4 && o < 52); });
export const LOTS: Lot[] = [], BOXES: Box[] = [], SURFS: Surf[] = [], PROPS: Prop[] = [], FURN: Record<string, Prop[]> = {}, PARKS: { x: number; z: number }[] = [];
export type Wall = { place: string; x0: number; z0: number; x1: number; z1: number; y0: number; y1: number; glass?: boolean; inner?: boolean };
export const WALLS: Wall[] = []; // local coordinates
export const PSIZE: Record<string, [number, number, number]> = { case: [2, .7, 1.1], gunrack: [2.6, .4, 2], barberchair: [.7, .8, 1.1], Sofa_01: [1.57, .66, .8], sofa_02: [1.81, .81, .71], sofa_03: [2.73, .93, 1.12], dining_table: [2.05, 1.15, .79], coffee_table_round_01: [1.3, 1.3, .49], modern_coffee_table_01: [.6, 1.2, .39], GothicBed_01: [1.49, 2.04, .6], modern_wooden_cabinet: [2.44, .52, .68], wooden_bookshelf_worn: [1.37, .58, 2.06], metal_office_desk: [2, .92, .79], electric_stove: [.6, .6, .9], tool_cart: [1.27, .75, .96], modern_arm_chair_01: [.82, .9, 1], mid_century_lounge_chair: [.9, 1, 1], outdoor_table_chair_set_01: [1.7, 1.7, .75], counter: [3, .7, 1.05], shelf: [2, .55, 1.9], rack: [1.8, .6, 1.5], clothesrack: [.75, 1.1, 1.5], foldtable: [1.7, .9, .85], foldshelf: [2, .55, 1.9], washer: [.7, .7, .95], lift: [2.6, 4.6, .12], fridge: [.8, .7, 2], pedestal: [5, 3, .12], Barrel_01: [.56, .56, .88], CoffeeCart_01: [1.5, .8, 1.5], concrete_road_barrier: [1.55, .64, .83], wooden_crate_01: [.83, .41, .5] };
/** strongroom in the back corner of the bank, local coordinates; the door opening is d0..d1 in its front wall */
export const VAULT = { x0: -8.76, x1: -3.7, z0: -6.26, z1: -1.5, d0: -7.1, d1: -5.3, trays: 8 }; let vaultBox: Box; export const vaultOpen = (on: boolean) => { vaultBox.off = on; };
export const trayPos = (i: number): [number, number] => i < 4 ? [-7.9 + i * 1.15, -5.75] : i < 6 ? [-8.35, -4.5 + (i - 4) * 1.3] : [-4.15, -4.5 + (i - 6) * 1.3];
/** Delta Prison: every part is a box, so what you see is exactly what you bump into */
export type Part = [x0: number, y0: number, z0: number, x1: number, y1: number, z1: number, m: 'wall' | 'conc' | 'bar' | 'steel' | 'bed' | 'cloth' | 'wood' | 'white' | 'roof' | 'dark' | 'court' | 'line' | 'orange' | 'glass', ghost?: 1];
export const PRISON = { x0: 214, x1: 286, z0: 398, z1: 462, parts: [] as Part[], cells: [] as [number, number, number][], work: [] as [number, number][], guards: [] as [number, number, number, number][], inmates: [] as [number, number, number, string][], out: [250, 469] as [number, number], gate: [250, 392] as [number, number] };
export const inPrison = (x: number, z: number, pad = 0) => x > PRISON.x0 - pad && x < PRISON.x1 + pad && z > PRISON.z0 - pad && z < PRISON.z1 + pad;
function prison() {
  const P = PRISON, q = (...a: Part) => { P.parts.push(a); if (!a[7]) BOXES.push({ x0: a[0], x1: a[3], y0: a[1], y1: a[4], z0: a[2], z1: a[5] }); }, H = 5;
  // perimeter, gate house and towers
  q(214, 0, 398, 243, H, 398.6, 'wall'); q(257, 0, 398, 286, H, 398.6, 'wall'); q(214, 0, 461.4, 286, H, 462, 'wall'); q(214, 0, 398.6, 214.6, H, 461.4, 'wall'); q(285.4, 0, 398.6, 286, H, 461.4, 'wall');
  q(243, 0, 396.5, 246, 6.2, 400.5, 'conc'); q(254, 0, 396.5, 257, 6.2, 400.5, 'conc'); q(243, 4.6, 396.5, 257, 6.2, 400.5, 'conc', 1); q(246, 0, 398.2, 254, 4.6, 398.5, 'steel');
  for (const [x, z] of [[214, 398], [286, 398], [214, 462], [286, 462]]) { q(x - 1.7, 0, z - 1.7, x + 1.7, 7, z + 1.7, 'conc'); q(x - 2.4, 7, z - 2.4, x + 2.4, 7.25, z + 2.4, 'conc', 1); q(x - 2.2, 7.25, z - 2.2, x + 2.2, 8.2, z + 2.2, 'wall', 1); q(x - 2.1, 8.2, z - 2.1, x + 2.1, 9.7, z + 2.1, 'glass', 1); q(x - 2.7, 9.7, z - 2.7, x + 2.7, 10, z + 2.7, 'roof', 1); }
  // cell block: two rows of eight cells facing a hall
  const X0 = 218, X1 = 246, Z0 = 436, Z1 = 458, T = 3.9; q(X0, 0, Z0, X1, T, Z0 + .3, 'conc'); q(X0, 0, Z1 - .3, X1, T, Z1, 'conc'); q(X0, 0, Z0 + .3, X0 + .3, T, Z1 - .3, 'conc'); q(X1 - .3, 0, Z0 + .3, X1, T, 444.6, 'conc'); q(X1 - .3, 0, 449.4, X1, T, Z1 - .3, 'conc'); q(X1 - .3, 2.8, 444.6, X1, T, 449.4, 'conc'); q(X0 - .3, T, Z0 - .3, X1 + .3, T + .35, Z1 + .3, 'roof'); q(X0, 0, Z0, X1, .02, Z1, 'dark', 1);
  for (let i = 0; i < 8; i++) for (const s of [0, 1]) { const a = X0 + .3 + i * 3.42, b = a + 3.42, back = s ? Z1 - .3 : Z0 + .3, f = s ? Z1 - 5.2 : Z0 + 5.2, k = s ? -1 : 1, z = (u: number, v: number): [number, number] => k > 0 ? [back + u, back + v] : [back - v, back - u];
    if (i < 7) { const w = z(0, 4.9); q(b - .08, 0, w[0], b + .08, T, w[1], 'conc'); } // side wall
    for (let r = a + .12; r < b - .1; r += .16) if (r < a + 1.05 || r > a + 2.25) q(r - .02, 0, f - .02, r + .02, T, f + .02, 'bar', 1); BOXES.push({ x0: a, x1: a + 1.05, z0: f - .06, z1: f + .06, y0: 0, y1: T }, { x0: a + 2.25, x1: b, z0: f - .06, z1: f + .06, y0: 0, y1: T }); q(a, 2.3, f - .03, b, 2.36, f + .03, 'bar', 1); q(a + 2.25, 1.1, f - .04, b, 1.16, f + .04, 'bar', 1); { const g = z(4.95, 6.05); for (let r = 0; r < 7; r++) q(a + 1.03, 0, g[0] + r * .17, a + 1.07, 2.3, g[0] + r * .17 + .04, 'bar', 1); } // sliding door, swung open
    const bd = z(.1, 2.15); q(a + .15, .42, bd[0], a + 1.05, .5, bd[1], 'steel', 1); q(a + .18, .5, bd[0] + .03, a + 1.02, .62, bd[1] - .03, 'bed'); q(a + .15, 1.5, bd[0], a + 1.05, 1.58, bd[1], 'steel', 1); q(a + .18, 1.58, bd[0] + .03, a + 1.02, 1.7, bd[1] - .03, 'bed', 1); const pl = k > 0 ? [bd[0] + .08, bd[0] + .48] : [bd[1] - .48, bd[1] - .08]; q(a + .25, .62, pl[0], a + .95, .74, pl[1], 'white', 1); q(a + .25, 1.7, pl[0], a + .95, 1.82, pl[1], 'white', 1); for (const c of [a + .15, a + 1]) q(c, 0, k > 0 ? bd[1] - .05 : bd[0], c + .05, 1.6, k > 0 ? bd[1] : bd[0] + .05, 'steel', 1);
    const wc = z(.1, .7); q(b - .75, 0, wc[0], b - .3, .42, wc[1], 'white'); q(b - .75, .42, k > 0 ? wc[0] : wc[1] - .2, b - .3, .85, k > 0 ? wc[0] + .2 : wc[1], 'white', 1); const sk = z(.05, .4); q(b - 1.5, .75, sk[0], b - 1, .9, sk[1], 'white', 1); P.cells.push([a + 1.75, k > 0 ? back + 2.2 : back - 2.2, k > 0 ? 0 : Math.PI]); }
  for (const x of [224, 231, 238]) { q(x - 1.1, .7, 446.4, x + 1.1, .78, 447.6, 'steel'); q(x - .06, 0, 446.9, x + .06, .7, 447.1, 'dark', 1); for (const z of [445.8, 448]) q(x - 1.1, .4, z, x + 1.1, .46, z + .3, 'steel'); }
  // workshop shed
  for (const [x, z] of [[219, 404], [241, 404], [219, 422], [241, 422]]) q(x - .12, 0, z - .12, x + .12, 3.4, z + .12, 'steel'); q(218, 3.4, 403, 242, 3.6, 423, 'roof', 1); for (const x of [223, 230, 237]) for (const z of [408, 417]) { q(x - 1.2, .82, z - .5, x + 1.2, .92, z + .5, 'wood'); for (const o of [-1.1, 1]) q(x + o, 0, z - .4, x + o + .1, .82, z + .4, 'steel', 1); q(x - .5, .92, z - .3, x + .3, 1.12, z + .25, 'orange', 1); q(x + .55, .92, z - .2, x + .85, 1.2, z + .1, 'dark', 1); P.work.push([x, z + 1.05]); }
  // yard: court, weights, benches
  q(256, 0, 404, 280, .03, 418, 'court', 1); for (const a of [[256, 404, 280, 404.12], [256, 417.88, 280, 418], [256, 404, 256.12, 418], [279.88, 404, 280, 418], [267.94, 404, 268.06, 418]]) q(a[0], .03, a[1], a[2], .036, a[3], 'line', 1); for (const [x, s] of [[255.4, 1], [280.6, -1]]) { q(x - .1, 0, 410.9, x + .1, 3.2, 411.1, 'steel'); q(x + s * .5 - .04, 2.7, 410.1, x + s * .5 + .04, 3.8, 411.9, 'white', 1); q(Math.min(x, x + s * .5), 3.1, 410.95, Math.max(x, x + s * .5), 3.2, 411.05, 'steel', 1); q(x + s * .75 - .22, 3.02, 410.78, x + s * .75 + .22, 3.05, 411.22, 'orange', 1); }
  for (const [x, z] of [[262, 432], [268, 432], [274, 432]]) { q(x - .25, .42, z - .8, x + .25, .52, z + .8, 'dark'); for (const o of [-.5, .5]) q(x + o - .04, 0, z - .75, x + o + .04, 1.15, z - .67, 'steel', 1); q(x - .95, 1.1, z - .74, x + .95, 1.14, z - .7, 'bar', 1); for (const o of [-.95, .8]) q(x + o, .9, z - .94, x + o + .15, 1.34, z - .5, 'dark', 1); }
  for (const [x, z] of [[262, 444], [272, 444], [262, 452], [272, 452]]) { q(x - 1.2, .72, z - .45, x + 1.2, .8, z + .45, 'wood'); q(x - .1, 0, z - .1, x + .1, .72, z + .1, 'conc'); for (const s of [-1, 1]) q(x - 1.2, .42, z + s * .85 - .15, x + 1.2, .48, z + s * .85 + .15, 'wood'); }
  P.guards.push([250, 401.6, 0, 0], [247.4, 443, 0, Math.PI / 2], [284, 428, 0, -Math.PI / 2], [220, 447, 0, Math.PI / 2]); for (const [x, z] of [[214, 398], [286, 398], [214, 462], [286, 462]]) P.guards.push([x, z, 7.25, Math.atan2(250 - x, 430 - z)]);
  P.inmates.push([262, 430.2, 0, 'fight'], [268.9, 430.4, -.6, 'talkA'], [269.9, 431.6, 2.5, 'laugh'], [266, 412, 1.57, 'idle2'], [270.6, 410.6, -1.2, 'wave'], [260.8, 443.2, 1, 'lean'], [273.4, 442.8, -.7, 'phone'], [230, 409.2, Math.PI, 'sweep'], [237, 418.2, Math.PI, 'push'], [232.6, 449.2, 3, 'argue'], [226, 445, 0, 'drink']);
  for (let i = PROPS.length; i--;) if (inPrison(PROPS[i].x, PROPS[i].z, 9)) PROPS.splice(i, 1);
}
function build() {
  const R = rng(1919), taken: [number, number, number, number][] = [];
  const free = (a: number[]) => !taken.some(b => a[0] < b[2] && a[2] > b[0] && a[1] < b[3] && a[3] > b[1]);
  const wall = (p: Place, x0: number, z0: number, x1: number, z1: number, y0 = 0, y1 = ROOM_H, o: Partial<Wall> = {}) => {
    WALLS.push({ place: p.id, x0, z0, x1, z1, y0, y1, ...o }); const a = toWorld(p, x0, z0), b = toWorld(p, x1, z1);
    if (y0 < 1.9) BOXES.push({ x0: Math.min(a[0], b[0]), x1: Math.max(a[0], b[0]), z0: Math.min(a[1], b[1]), z1: Math.max(a[1], b[1]), y0: FLOOR + y0, y1: FLOOR + y1 });
  };
  const place = (p: Place) => {
    const w = p.w / 2, d = p.d / 2, t = .24, dw = p.doorW / 2, open = p.doorW >= 5, dh = open ? 3.2 : 2.35;
    wall(p, -w, -d, w, -d + t); wall(p, -w, -d, -w + t, d); wall(p, w - t, -d, w, d);
    for (const s of [-1, 1]) { // front: pier, sill, glass
      const a = s * dw + p.door, b = s * w, lo = Math.min(a, b), hi = Math.max(a, b), big = p.kind === 'dealer' || p.kind === 'airport', sill = big ? .15 : p.kind === 'home' ? .95 : .55, top = big ? 3.2 : 2.6;
      if (hi - lo < 1.4 || p.kind === 'depot') { wall(p, lo, d - t, hi, d); continue; }
      const m0 = lo + .35, m1 = hi - .35; wall(p, lo, d - t, m0, d); wall(p, m1, d - t, hi, d); wall(p, m0, d - t, m1, d, 0, sill); wall(p, m0, d - t, m1, d, top, ROOM_H); wall(p, m0, d - t * .6, m1, d - t * .4, sill, top, { glass: true });
    }
    wall(p, p.door - dw, d - t, p.door + dw, d, dh, ROOM_H);
    const F: Prop[] = FURN[p.id] = [], put = (m: string, x: number, z: number, r = 0, y = 0, s?: number) => { F.push({ m, x, y, z, r, s }); const q = m.startsWith('doll_') ? [.7, .7, 1.9] : PSIZE[m]; if (q && y < .5) { const sw = Math.abs(Math.round(r / 90)) % 2, hx = (sw ? q[1] : q[0]) / 2, hz = (sw ? q[0] : q[1]) / 2, a = toWorld(p, x - hx, z - hz), b = toWorld(p, x + hx, z + hz); BOXES.push({ x0: Math.min(a[0], b[0]), x1: Math.max(a[0], b[0]), z0: Math.min(a[1], b[1]), z1: Math.max(a[1], b[1]), y0: FLOOR, y1: FLOOR + q[2] }); } };
    const k = p.look || p.kind, bz = -d + 2.5;
    if (k === 'home') {
      const split = w * .22, back = -d + t; // bedroom on the right side behind a partition with a doorway
      wall(p, split, back, split + .14, -.6, 0, ROOM_H, { inner: true }); wall(p, split, .5, split + .14, 1.6, 0, ROOM_H, { inner: true }); wall(p, split, -.6, split + .14, .5, 2.3, ROOM_H, { inner: true }); wall(p, split, 1.6, w - t, 1.74, 0, ROOM_H, { inner: true });
      put('GothicBed_01', w - 1.4, -d + 1.5, 0); put('modern_wooden_cabinet', split + 1.6, 1.15, 180); put('ornate_mirror_01', w - .3, -.2, 270, 1.3);
      const big = p.w > 15; put(big ? 'sofa_03' : 'sofa_02', -w + 1.1 + (big ? 1.4 : .6), 1.6, 90); put(big ? 'coffee_table_round_01' : 'modern_coffee_table_01', -w + 3.4 + (big ? 1.2 : 0), 1.6, 0); put('television_02', split - .45, 1, 270, .75); put('modern_wooden_cabinet', split - .4, 1, 270);
      put('electric_stove', -w + .7, -d + .65); put('fridge', -w + 1.6, -d + .65); put('counter', -w + 3.6, -d + .65, 0, 0, .8); if (p.w > 11) { put('dining_table', -w + 3.2, -d + 3.4); for (const s of [-1, 1]) { put('dining_chair_02', -w + 2.6 + s * .3 + .4, -d + 3.4 + s * .85, s > 0 ? 180 : 0); } }
      put('potted_plant_01', -w + .7, d - .8); put('hanging_picture_frame_01', -w + .27, .2, 90, 1.5); put('hanging_picture_frame_01', 0, -d + .27, 0, 1.6); put('wooden_bookshelf_worn', w - 2, d - .55, 180); if (big) { put('modern_arm_chair_01', -w + 4.6, 3.6, 180); put('potted_plant_04', split - .5, d - 1); }
    } else if (k === 'cafe') {
      put('counter', 0, bz); put('CoffeeCart_01', -w + 1.6, -d + .9); put('fridge', w - .8, -d + .7); put('CashRegister_01', .9, bz, 0, 1.05);
      for (const [x, z] of [[-w + 2, .3], [w - 2, .3], [-w + 2, d - 2], [w - 2, d - 2]]) { put('coffee_table_round_01', x, z, 0, 0, .7); for (const s of [0, 1, 2]) put('plastic_monobloc_chair_01', x + Math.sin(s * 2.1) * .95, z + Math.cos(s * 2.1) * .95, s * 120 + 180); }
      put('television_02', w - .5, -d + 3, 270, 2.1); put('hanging_picture_frame_01', -w + .27, 1, 90, 1.6);
    } else if (k === 'food') {
      put('counter', -1.5, bz); put('counter', 1.5, bz); put('electric_stove', -2, -d + .65); put('electric_stove', -1.2, -d + .65); put('fridge', w - .8, -d + .7); put('CashRegister_01', 2, bz, 0, 1.05); for (const x of [-w + 2.2, w - 2.2]) { put('dining_table', x, 1.6, 90); for (const s of [-1, 1]) for (const z of [1.1, 2.1]) put('dining_chair_02', x + s * .95, z, s > 0 ? 270 : 90); }
    } else if (k === 'guns') {
      put('counter', -1.5, bz); put('counter', 1.5, bz); put('CashRegister_01', 2, bz, 0, 1.05); for (const x of [-3.9, -1.3, 1.3, 3.9]) put('gunrack', x, -d + .5); for (const x of [-w + 1.1, w - 1.1]) for (const z of [-.6, 2]) put('case', x, z, 90); put('old_military_crate', w - 1, d - 1); put('security_camera_01', w - .5, d - .5, 225, 2.9);
    } else if (k === 'jewel') {
      put('case', -1.1, bz); put('case', 1.1, bz); put('CashRegister_01', 1.8, bz, 0, 1.1); for (const x of [-w + 1.2, w - 1.2]) for (const z of [-1.4, .9, 3.2]) put('case', x, z, 90); put('case', -2.4, 1.2); put('case', 2.4, 1.2); put('security_camera_01', w - .5, d - .5, 225, 2.9); put('potted_plant_01', -w + .8, d - .7); put('ornate_mirror_01', 0, -d + .27, 0, 1.5);
    } else if (k === 'pharmacy' || k === 'tech') {
      put('counter', 0, bz); put('CashRegister_01', .9, bz, 0, 1.05); for (const x of [-3, 0, 3]) put('shelf', x, -d + .5); for (const x of [-w + .6, w - .6]) for (const z of [-.6, 1.7]) put('shelf', x, z, 90); if (k === 'tech') { put('case', -1.6, 1.4); put('case', 1.6, 1.4); put('television_02', -w + .5, d - 1.2, 90, 1.2); } else put('fridge', w - .8, d - 1);
    } else if (k === 'barber') {
      put('counter', 2.6, bz); for (const z of [-1.2, .8, 2.8]) { put('barberchair', -w + 2, z, 270); put('ornate_mirror_01', -w + .27, z, 90, 1.5); } put('sofa_02', w - 1, 1.6, 270); put('potted_plant_01', w - .8, d - .7); put('hanging_picture_frame_01', w - .27, 0, 270, 1.6);
    } else if (k === 'boats') {
      put('metal_office_desk', -w + 4, bz); put('sofa_02', -w + 1, 1.8, 90); put('pedestal', 3, -.4); put('potted_plant_01', w - .8, d - .8); put('hanging_picture_frame_01', 2, -d + .27, 0, 1.7); put('Barrel_01', w - .8, -d + .8);
    } else if (k === 'contact') {
      put('metal_office_desk', 0, bz); put('sofa_03', -w + 1, 1.4, 90); put('coffee_table_round_01', -w + 3, 1.4); for (const z of [-3.6, -2.6, -1.6]) put('old_military_crate', w - 1, z, 90); put('wooden_crate_01', w - 2.4, -d + .7); put('wooden_crate_01', w - 3.6, -d + .7); put('potted_plant_04', -w + .8, -d + .9); put('modern_arm_chair_01', 1.6, 2.4, 200); put('hanging_picture_frame_01', 0, -d + .27, 0, 1.7);
    } else if (k === 'market') {
      put('counter', 0, bz); put('CashRegister_01', .9, bz, 0, 1.05); for (const x of [-w + 1.6, w - 1.6]) for (const z of [-1.6, .6, 2.8]) put('shelf', x, z, 90); put('shelf', -2.6, 1.6, 90); put('shelf', 2.6, 1.6, 90); put('fridge', -w + .8, -d + .7); put('fridge', -w + 1.7, -d + .7); put('fridge', w - .8, -d + .7);
    } else if (k === 'clothes') {
      put('counter', 0, bz); put('CashRegister_01', .9, bz, 0, 1.05); for (const x of [-w + .9, w - .9]) for (const z of [-1.5, -.2, 1.1]) put('clothesrack', x, z, x < 0 ? 0 : 180, 0, 1.2); for (const x of [-3.6, 3.6]) put('foldshelf', x, -d + .55); put('ornate_mirror_01', -w + .27, -2.9, 90, 1.2); for (const x of [-2.1, 2.1]) put('foldtable', x, .3, 90); const dolls = p.id === 'clothes2' ? ['f_gown', 'm_dinner', 'f_tweed', 'm_double'] : p.id === 'z_clothes' ? ['f_dress', 'm_open', 'f_polka', 'm_polo'] : p.id === 'b_clothes' ? ['f_suit', 'm_knit', 'f_coat', 'm_shirt'] : ['m_suit', 'f_coat', 'm_hoodie', 'f_dress']; [-w + 1.3, -w + 2.7, w - 2.7, w - 1.3].forEach((x, i) => put('doll_' + dolls[i], x, d - 1.05, i < 2 ? 12 : -12)); put('potted_plant_02', w - .7, -d + 3.1);
    } else if (k === 'bank' || k === 'police' || k === 'hospital' || k === 'taxi' || k === 'airport') {
      const n = Math.floor((p.w - 3) / 3.4), vault = p.id === 'bank'; if (vault) for (const x of [-1.6, 1.4, 4.4, 7.1]) put('counter', x, bz); else for (let i = 0; i < n; i++) put('counter', (i - (n - 1) / 2) * 3, bz);
      if (vault) { const V = VAULT; wall(p, V.x1, -d + t, V.x1 + .3, V.z1 + .3, 0, ROOM_H, { inner: true }); wall(p, -w + t, V.z1, V.d0, V.z1 + .3, 0, ROOM_H, { inner: true }); wall(p, V.d1, V.z1, V.x1, V.z1 + .3, 0, ROOM_H, { inner: true }); wall(p, V.d0, V.z1, V.d1, V.z1 + .3, 2.5, ROOM_H, { inner: true }); const a = toWorld(p, V.d0, V.z1), b = toWorld(p, V.d1, V.z1 + .3); BOXES.push(vaultBox = { x0: Math.min(a[0], b[0]), x1: Math.max(a[0], b[0]), z0: Math.min(a[1], b[1]), z1: Math.max(a[1], b[1]), y0: FLOOR, y1: FLOOR + 2.5, door: 'vault' }); } put('CashRegister_01', 1.1, bz, 0, 1.05); for (const x of [-w + 1.2, w - 1.2]) { put('sofa_02', x, 1.4, x < 0 ? 90 : 270); put('potted_plant_01', x + (x < 0 ? -.3 : .3), d - .9); } put('metal_office_desk', w - 1.8, -d + 1, 0); put('hanging_picture_frame_01', 0, -d + .27, 0, 1.6); put('security_camera_01', w - .5, d - .5, 225, 2.9);
      if (k === 'airport') for (let i = -3; i <= 3; i++) if (i) for (const z of [1.5, 3.2]) put('Sofa_01', i * 5, z, z > 2 ? 180 : 0);
      if (k === 'police') { for (const x of [-w + 3.6]) { wall(p, -w + t, -1.4, x, -1.3, 0, ROOM_H, { inner: true, glass: true }); } put('Sofa_01', -w + 1.6, -d + .8); }
    } else if (k === 'dealer') {
      put('metal_office_desk', -w + 4, bz + .2); put('sofa_02', -w + 1, 2, 90); put('potted_plant_01', w - 1, d - 1); put('potted_plant_01', -w + 1, d - 1); for (const x of [-3.5, 3.2, 9.9]) put('pedestal', x + .6, -1.8, 0);
    } else if (k === 'garage') {
      put('tool_cart', -w + 1.6, 1.4, 90); put('metal_tool_chest', -w + 2, bz, 0, 1.05); put('counter', -w + 2, bz); put('lift', 2, -1.2); for (const i of [0, 1, 2]) put('old_tyre', w - .8, -d + .7 + i * .7, 90, .3); put('Barrel_01', w - .7, 2.2); put('Barrel_01', w - .7, 2.9); put('shelf', w - 1.4, -d + .5);
    } else if (k === 'laundry') {
      wall(p, -w + t, -1.7, 2.4, -1.56, 0, ROOM_H, { inner: true }); wall(p, 3.9, -1.7, w - t, -1.56, 0, ROOM_H, { inner: true }); wall(p, 2.4, -1.7, 3.9, -1.56, 2.35, ROOM_H, { inner: true });
      put('counter', 0, .5); put('CashRegister_01', .9, .5, 0, 1.05); for (const z of [1.8, 2.6, 3.4, 4.2, 5]) { put('washer', -w + .75, z, 90); put('washer', w - .75, z, 270); }
      put('counter', 0, -d + 2.5); put('shelf', -2.5, -d + .6); put('shelf', 0, -d + .6); put('shelf', 2.5, -d + .6); put('old_military_crate', -w + .9, -d + 2.5, 90); put('old_military_crate', -w + .9, -d + 3.6, 90); put('wooden_crate_01', w - .9, -d + 2, 90); put('modern_ceiling_lamp_01', 0, -d + 2.6, 0, 2.5);
    } else if (k === 'depot') {
      put('counter', -w + 2, bz); for (const x of [2, 5, 8]) for (const z of [-d + 1, -d + 2.4]) { put('shelf', x, z); put('cardboard_box_01', x - .5, z, 10, .5); put('cardboard_box_01', x + .4, z, 80, 1.1); } for (let i = 0; i < 6; i++) put('cardboard_box_01', w - 1 - (i % 2) * .6, 1 + Math.floor(i / 2) * .7, i * 37, 0, 1.3);
    } else if (k === 'hq') {
      put('dining_table', 0, -.5); for (const s of [-1, 1]) for (const x of [-.6, .6]) put('dining_chair_02', x, -.5 + s * .9, s > 0 ? 180 : 0); put('sofa_03', -w + 1, 1, 90); put('old_military_crate', w - 1, -d + 1); put('wooden_crate_01', w - 1, -d + 2.4, 90); put('television_02', -w + 3, -d + .6, 0, .75); put('modern_wooden_cabinet', -w + 3, -d + .6); put('Barrel_01', w - .8, 2);
    }
    if (p.kind !== 'garage' && p.look !== 'garage' && p.kind !== 'depot') for (const x of p.w > 17 ? [-w / 2, w / 2] : [k === 'home' ? -w / 2.4 : 0]) put('modern_ceiling_lamp_01', x, 0, 0, 2.52);
    // roof slab / upper floors as solid
    const a = toWorld(p, -w, -d), b = toWorld(p, w, d); BOXES.push({ x0: Math.min(a[0], b[0]), x1: Math.max(a[0], b[0]), z0: Math.min(a[1], b[1]), z1: Math.max(a[1], b[1]), y0: FLOOR + ROOM_H, y1: FLOOR + ROOM_H + .3 + p.up * 3.1 });
  };
  const addLot = (m: string, x: number, z: number, r: number) => {
    const b = BLD[m]; LOTS.push({ m, x, z, r, v: R() }); const q = { x, z, r }, a = toWorld(q, -b.bw / 2, -b.bd / 2), c = toWorld(q, b.bw / 2, b.bd / 2);
    BOXES.push({ x0: Math.min(a[0], c[0]), x1: Math.max(a[0], c[0]), z0: Math.min(a[1], c[1]), z1: Math.max(a[1], c[1]), y0: 0, y1: b.h });
  };
  const E = BLOCK / 2 - WALK;
  for (let i = 0; i < N; i++) for (let j = 0; j < N; j++) {
    const cx = blockX(i), cz = blockX(j), zn = blockZone(i, j); taken.length = 0;
    if ((i === 4 && j === 3) || (i === 2 && j === 3) || (i === 3 && j === 5)) { PARKS.push({ x: cx, z: cz }); continue; }
    for (const p of PLACES.filter(p => p.bx === i && p.bz === j)) { // reserve walk-in places first
      const q = { x: cx, z: cz, r: p.side }, off = p.at ?? 0, [x, z] = toWorld(q, off, E - p.d / 2 - .3); p.x = x; p.z = z; p.r = p.side; const a = toWorld(q, off - p.w / 2 - .4, E - p.d - .8), b = toWorld(q, off + p.w / 2 + .4, E + .5);
      taken.push([Math.min(a[0], b[0]), Math.min(a[1], b[1]), Math.max(a[0], b[0]), Math.max(a[1], b[1])]); place(p);
    }
    const list = ZM[zn], gap = zn === 'rich' ? 5 : zn === 'poor' || zn === 'criminal' ? .25 : 2;
    for (const side of [0, 2, 1, 3]) for (let u = -E; u < E - 8;) {
      let done = false; const st = Math.floor(R() * list.length);
      for (let t = 0; t < list.length && !done; t++) {
        const m = list[(st + t) % list.length], b = BLD[m]; if (u + b.w > E + .2) continue;
        const lx = u - b.x0, lz = E + b.y0 - (zn === 'rich' ? 1 : .4), [x, z] = toWorld({ x: cx, z: cz, r: side }, lx, lz), a = toWorld({ x, z, r: side }, b.x0, -b.y1), c = toWorld({ x, z, r: side }, b.x1, -b.y0), rect = [Math.min(a[0], c[0]), Math.min(a[1], c[1]), Math.max(a[0], c[0]), Math.max(a[1], c[1])] as [number, number, number, number];
        if (free(rect)) { taken.push(rect); addLot(m, x, z, side); u += b.w + gap; done = true; }
      }
      if (!done) u += 2;
    }
    // street furniture
    for (let side = 0; side < 4; side++) for (let k = 0; k < 4; k++) {
      const u = -26 + k * 17.5, q = { x: cx, z: cz, r: side }, [x, z] = toWorld(q, u, BLOCK / 2 - .8), blocked = PLACES.some(p => p.bx === i && p.bz === j && p.side === side && Math.abs(u - (p.at ?? 0)) < p.doorW / 2 + 1.6);
      if (k % 2 === 0) PROPS.push({ m: 'lamp', x, y: FLOOR, z, r: side * 90 });
      else if (!blocked) PROPS.push({ m: zn === 'beach' || zn === 'rich' ? 'palm' : zn === 'industrial' || zn === 'criminal' ? 'none' : ['tree_0', 'tree_1', 'tree_2'][Math.floor(R() * 2)], x, y: FLOOR, z, r: R() * 360, s: .8 + R() * .35 });
      const r = R(), [px, pz] = toWorld(q, u + 6, BLOCK / 2 - .9), near = PLACES.some(p => p.bx === i && p.bz === j && p.side === side && Math.abs(u + 6 - (p.at ?? 0)) < p.doorW / 2 + 1.2); if (near) continue;
      if (r < .22) PROPS.push({ m: 'metal_trash_can', x: px, y: FLOOR, z: pz, r: side * 90 }); else if (r < .42) PROPS.push({ m: 'painted_wooden_bench', x: px, y: FLOOR, z: pz, r: side * 90 }); else if (r < .5 && zn !== 'rich') PROPS.push({ m: 'trashbag', x: px, y: FLOOR, z: pz, r: R() * 360 }); else if (r < .58) PROPS.push({ m: 'utility_box_01', x: px, y: FLOOR, z: pz, r: side * 90 }); else if (r < .66 && (zn === 'industrial' || zn === 'criminal')) PROPS.push({ m: 'Barrel_01', x: px, y: FLOOR, z: pz, r: 0 }); else if (r < .74 && zn === 'downtown') PROPS.push({ m: 'planter_box_01', x: px, y: FLOOR, z: pz, r: side * 90 });
    }
  }
  // parks: 0 = garden, 1 = mosque square, 2 = Midan El Horreya (order of i then j)
  for (const p of PARKS) for (let k = 0; k < 18; k++) { const a = k / 18 * Math.PI * 2, r = 21 + (k % 3) * 3; PROPS.push({ m: k % 3 ? 'tree_' + (k % 2) : 'palm', x: p.x + Math.sin(a) * r, y: FLOOR, z: p.z + Math.cos(a) * r, r: k * 50, s: .9 }); if (k % 3 === 0) PROPS.push({ m: 'painted_wooden_bench', x: p.x + Math.sin(a) * 15, y: FLOOR, z: p.z + Math.cos(a) * 15, r: a * 57.3 + 180 }); }
  // corniche palms, beach sets
  for (const [x, z] of TOWERS) BOXES.push({ x0: x - 1.5, x1: x + 1.5, z0: z - 1.5, z1: z + 1.5, y0: 0, y1: 4.4 } as Box); for (const [x, z] of KIOSKS) BOXES.push({ x0: x - 1.6, x1: x + 1.6, z0: z - 2.4, z1: z + 2.4, y0: 0, y1: 3 } as Box);
  for (let z = -320; z < 330; z += 16) { PROPS.push({ m: 'palm', x: -347, y: 0, z, r: z * 7, s: 1.05 }); if (z % 48 === 0) PROPS.push({ m: 'lamp', x: -344.5, y: 0, z: z + 8, r: 270 }); if (z % 32 === 16) PROPS.push({ m: 'palm', x: -354.5, y: 0, z: z + 6, r: z * 3, s: .85 }); if (z % 32 === 0) { PROPS.push({ m: 'outdoor_table_chair_set_01', x: -358, y: 0, z: z + 5, r: z }); PROPS.push({ m: 'umbrella', x: -358, y: 0, z: z + 5, r: 0 }); } }
  // airport
  const ap = placeById.airport; ap.x = 392; ap.z = -40; ap.r = 3; place(ap);
  for (const z of [-150, -190]) addLot('fac_a', 400, z, 3);
  // Puerto Azul: main street, back rows of houses, airfield, pier, palms
  for (const [id, z] of ISLE_AT) { const p = placeById[id]; p.r = p.side; p.x = ISLE.x + (p.side === 1 ? -1 : 1) * (11.3 + p.d / 2); p.z = z; place(p); }
  { const p = placeById.z_air; p.r = 3; p.x = -2160; p.z = -6; place(p); }
  const HM = ['ven1', 'ven2', 'medapt', 'ven1', 'med_a', 'ven2', 'old_a']; let hn = 0;
  for (const s of [-1, 1]) for (const [row, zs] of [[20, [-200, -178, -156, -134, -112, -90, -68, 124, 146, 168, 190]], [58, [-190, -160, -130, -100, -70, -44, 48, 78, 108, 138, 168, 198]], [100, s > 0 ? [-150, -110, -70, 76, 116, 156] : [90, 130, 170]]] as [number, number[]][]) for (const z of zs) { const m = HM[hn++ % HM.length]; addLot(m, ISLE.x + s * (row + (row === 20 ? -.2 : 0)), z, s > 0 ? 3 : 1); }
  for (let z = -210; z <= 210; z += 21) for (const s of [-1, 1]) if (Math.abs(z) > 12) PROPS.push({ m: z % 42 ? 'palm' : 'lamp', x: ISLE.x + s * 8.6, y: FLOOR, z: z + 7, r: s > 0 ? 270 : 90, s: .85 });
  for (let k = 0; k < 70; k++) { const a = R() * 6.283, q = .86 + R() * .1, x = ISLE.x + Math.cos(a) * ISLE.rx * q, z = Math.sin(a) * ISLE.rz * q; if (Math.abs(x - ISLE.strip) > 40 && Math.abs(z) > 14) PROPS.push({ m: k % 4 ? 'palm' : 'shrub_01', x, y: 0, z, r: R() * 360, s: .8 + R() * .4 }); }
  for (const z of [60, 90, 120, -60, -90]) { PROPS.push({ m: 'outdoor_table_chair_set_01', x: ISLE.x + ISLE.rx * .95, y: 0, z, r: z }); PROPS.push({ m: 'umbrella', x: ISLE.x + ISLE.rx * .95, y: 0, z, r: 0 }); }
  SURFS.push({ x0: PIER.x0, x1: PIER.x1, z0: PIER.z - 2.5, z1: PIER.z + 2.5, h0: .38, h1: .38, axis: 0, c: 0, tag: 'pier' }, { x0: ISLE.x + ISLE.rx - 6, x1: ISLE.x + ISLE.rx + 72, z0: ISLE.pier - 2.5, z1: ISLE.pier + 2.5, h0: .38, h1: .38, axis: 0, c: 0, tag: 'pier' });
  // Zein's pitch on the corniche
  PROPS.push({ m: 'covered_car', x: -354.5, y: 0, z: 121, r: 0 }, { m: 'old_military_crate', x: -352.4, y: 0, z: 117.4, r: 20 }, { m: 'old_military_crate', x: -353.4, y: 0, z: 116.6, r: 75 });
  // countryside
  for (let k = 0; k < 90; k++) { const x = (R() - .5) * 640, z = 365 + R() * 250; if (Math.abs(x) > 14) PROPS.push({ m: ['palm', 'tree_0', 'tree_1', 'shrub_01', 'palm'][k % 5], x, y: 0, z, r: R() * 360, s: .8 + R() * .5 }); }
  for (const [m, x, z, r] of [['retreat', -60, 420, 1], ['ven1', 70, 440, 3], ['one', -150, 470, 0], ['ware', 160, 480, 2], ['ven2', -70, 560, 1], ['house', 60, 580, 3]] as [string, number, number, number][]) addLot(m, x, z, r);
  // the inland towns: shops on both sides of the interstate, houses behind them
  { const at: Record<string, [number, number]> = { m_diner: [0, -34], m_garage: [0, 20], m_guns: [0, 28], m_home: [0, -52], p_cafe: [1, -26], p_market: [1, 14], p_home: [1, 40], f_food: [2, -22], f_market: [2, 26], f_home: [2, 60] };
    for (const [id, [t, u]] of Object.entries(at)) { const p = placeById[id], T = L.TOWNS[t], o = 16 + p.d / 2; p.r = p.side; if (T.dir) { p.x = T.x + (p.side === 1 ? -o : o); p.z = T.z + u; } else { p.x = T.x + u; p.z = T.z + (p.side === 0 ? -o : o); } place(p); }
    L.TOWNS.forEach((T, i) => { const at = (u: number, o: number): [number, number] => T.dir ? [T.x + o, T.z + u] : [T.x + u, T.z + o];
      const put = (m: string, u: number, s: number, o: number) => { const [hw, fr, bk, h] = TOWNB[m], [x, z] = at(u, s * o); PROPS.push({ m, x, y: .04, z, r: T.dir ? (s < 0 ? 90 : 270) : s < 0 ? 0 : 180 }); const bx = (u0: number, u1: number, o0: number, o1: number, y1: number, y0 = 0) => { const a = at(u + u0, s * o0), b = at(u + u1, s * o1); BOXES.push({ x0: Math.min(a[0], b[0]), x1: Math.max(a[0], b[0]), z0: Math.min(a[1], b[1]), z1: Math.max(a[1], b[1]), y0, y1 }); }; bx(-hw, hw, o, o + bk, h); TOWNH.push({ ...BOXES[BOXES.length - 1] }); if (m === 'gas') for (const q of [-3.4, 3.4]) bx(q - .6, q + .6, o - 10.4, o - 7.2, 2.1); if (m === 'motel') for (const q of [-1, 1]) bx(q * 18.05 - .3, q * 18.05 + .3, o - 5.4, o - 4.9, 8); void fr; };
      for (const s of [-1, 1]) { const busy = PLACES.filter(p => p.bx === -3 && Math.hypot(p.x - T.x, p.z - T.z) < 140 && Math.sign((T.dir ? p.x - T.x : p.z - T.z)) === s).map(p => { const c = T.dir ? p.z - T.z : p.x - T.x; return [c - p.w / 2 - .5, c + p.w / 2 + .5]; }); busy.push([-6.5, 6.5]); let u = -114; for (const m of ROWS[i][s < 0 ? 0 : 1]) { const [hw, fr] = TOWNB[m], gap = m[0] === 's' ? .35 : 4; let c = u + hw + gap; for (let g = 0; g < 9; g++) { const b = busy.find(b => c + hw + gap > b[0] && c - hw - gap < b[1]); if (!b) break; c = b[1] + hw + gap; } if (c + hw > 118) break; put(m, c, s, 16 + fr); u = c + hw; }
        BACK[i].forEach((m, k) => { const c = [-86, -62, -38, -16, 16, 38, 62, 86][(k + (s < 0 ? 0 : 3)) % 8]; put(m, c, s, 58); for (const e of [-1, 1]) { const [x, z] = at(c + e * 9.5, s * (57 + e)); PROPS.push({ m: i === 0 ? 'sage' : i === 1 ? 'pine_b' : e < 0 ? 'tree_1' : 'bush', x, y: 0, z, r: c * 7, s: i === 1 ? .5 : .8 }); } });
        for (const c of [-100, -74, -46, -14, 14, 34, 52, 78, 104]) { const [x, z] = at(c, s * 12.5); PROPS.push(i === 0 ? { m: 'planter_box_01', x, y: .04, z, r: T.dir ? 90 : 0 } : { m: 'tree_2', x, y: 0, z, r: c * 11, s: .62 }); if (i) BOXES.push({ x0: x - .16, x1: x + .16, z0: z - .16, z1: z + .16, y0: 0, y1: 4 }); }
        for (const c of [-66, -9.5, 24, 60]) { const [x, z] = at(c, s * 14.9); PROPS.push({ m: 'painted_wooden_bench', x, y: .04, z, r: T.dir ? (s < 0 ? 0 : 180) : s < 0 ? 270 : 90 }); const [a, b] = at(c + 1.7, s * 14.9); PROPS.push({ m: 'metal_trash_can', x: a, y: .04, z: b, r: 0 }); } }
      for (let u = -110; u <= 110; u += 27) for (const s of [-1, 1]) PROPS.push(T.dir ? { m: 'lamp', x: T.x + s * 11.9, y: 0, z: T.z + u + s * 6, r: s > 0 ? 270 : 90 } : { m: 'lamp', x: T.x + u + s * 6, y: 0, z: T.z + s * 11.9, r: s > 0 ? 180 : 0 }); }); }
  for (const w of L.WILD) { const y = L.landAt(w.x, w.z); if (!w.m.startsWith('board')) PROPS.push({ m: w.m, x: w.x, y: y - .1, z: w.z, r: w.r, s: w.s }); const t = ({ pine_a: .32, pine_b: .28, cactus: .3, tree_0: .34, tree_1: .3, tree_2: .22, birch: .22, autumn: .3, palm: .25, redrock: 1.5, boulder: 1.1, pole: .2, board0: .5, board1: .5, board2: .5, board3: .5, windpump: 1.3, bale: .7 } as Record<string, number>)[w.m], r = (t ?? 0) * w.s; { const s = w.r === 90, big = ({ barn: [6.1, 9.1, 9], watertower: [3, 3, 14] } as Record<string, number[]>)[w.m]; if (big) { const hx = s ? big[1] : big[0], hz = s ? big[0] : big[1]; BOXES.push({ x0: w.x - hx, x1: w.x + hx, z0: w.z - hz, z1: w.z + hz, y0: y - 1, y1: y + big[2] }); } if (w.m === 'silo') for (const [d, q] of [[0, 2.5], [5.4, 2.2]]) { const X = w.x + (s ? 0 : d), Z = w.z - (s ? d : 0); BOXES.push({ x0: X - q, x1: X + q, z0: Z - q, z1: Z + q, y0: y - 1, y1: y + 12 }); } } if (t) BOXES.push({ x0: w.x - r, x1: w.x + r, z0: w.z - r, z1: w.z + r, y0: y - 1, y1: y + (w.m === 'redrock' || w.m === 'boulder' ? 1.5 * w.s : 4) }); }
  // stunt park beside the runway
  const ramp = (x0: number, z0: number, x1: number, z1: number, h0: number, h1: number, axis: 0 | 1, c = 0) => SURFS.push({ x0, z0, x1, z1, h0, h1, axis, c, tag: 'park' });
  ramp(470, 40, 488, 50, 0, 3.2, 0); ramp(506, 40, 524, 50, 3.2, 0, 0, 1); ramp(470, 70, 484, 80, 0, 4, 0, 2); ramp(484, 70, 510, 80, 4, 4, 0, 3); ramp(510, 70, 522, 80, 4, 7, 0, 2); ramp(548, 66, 580, 84, 5, 0, 0, 1); ramp(450, 100, 460, 118, 0, 2.4, 1, 4); ramp(450, 128, 460, 146, 2.4, 0, 1, 4); ramp(560, 110, 580, 120, 0, 5, 0, 0); ramp(600, 108, 626, 122, 5, 0, 0, 0);
}
// ---- Sky Track: car parkour levels above the bay
export type Level = { id: number; name: string; ar: string; par: number; reward: number; start: { x: number; y: number; z: number; yaw: number }; cps: { x: number; y: number; z: number; r: number; yaw: number }[] };
export const LEVELS: Level[] = [];
type P = ['f', number, number?] | ['r', number, number, number?] | ['g', number, number?] | ['t', 1 | -1] | ['c'];
const TRACKS: [string, string, number, number, P[]][] = [
  ['First Flight', 'أول طيران', 32, 600, [['f', 40, 12], ['r', 14, 2.5], ['g', 12, -1], ['f', 34, 12], ['c'], ['r', 14, 3], ['g', 16, -2], ['f', 40, 11], ['c'], ['t', 1], ['f', 34, 11], ['r', 14, 3], ['g', 18, -2], ['f', 46, 11], ['c']]],
  ['Narrow Nerves', 'أعصاب حديد', 46, 1100, [['f', 44, 9], ['r', 12, 2.6, 9], ['g', 15, -1], ['f', 40, 6], ['c'], ['t', 1], ['f', 30, 6], ['g', 7, -1], ['f', 24, 5], ['g', 8, -1], ['f', 30, 7], ['c'], ['t', -1], ['f', 32, 7], ['r', 14, 3.6, 7], ['g', 22, -2], ['f', 44, 8], ['c']]],
  ['The Staircase', 'السلم', 55, 1800, [['f', 46, 9], ['r', 14, 4, 8], ['g', 12, 0], ['f', 26, 8], ['r', 12, 4, 8], ['g', 12, 0], ['f', 26, 8], ['c'], ['r', 12, 4, 7], ['g', 14, 0], ['f', 30, 7], ['t', 1], ['f', 36, 7], ['r', 14, 4, 7], ['g', 26, -5], ['f', 40, 8], ['c'], ['t', 1], ['f', 46, 6], ['r', 14, 4, 6], ['g', 30, -6], ['f', 46, 8], ['c']]],
  ['Long Way Down', 'النزلة الكبيرة', 60, 2700, [['f', 50, 8], ['r', 16, 5, 8], ['g', 38, -9], ['f', 46, 9], ['c'], ['t', -1], ['f', 44, 6], ['r', 14, 4, 6], ['g', 32, -6], ['f', 40, 6], ['t', 1], ['c'], ['f', 24, 4.5], ['g', 9, -1], ['f', 20, 4], ['g', 10, -1], ['f', 30, 5], ['r', 14, 4.5, 6], ['g', 38, -8], ['f', 50, 9], ['c']]],
  ['Pharaoh’s Leap', 'قفزة الفرعون', 72, 4200, [['f', 64, 8], ['r', 18, 7, 7], ['g', 54, -10], ['f', 56, 8], ['c'], ['r', 14, 5, 6], ['g', 40, -7], ['f', 40, 5], ['t', 1], ['f', 30, 4], ['g', 10, -1], ['f', 24, 3.6], ['c'], ['t', -1], ['f', 54, 5], ['r', 16, 6, 5], ['g', 50, -10], ['f', 40, 7], ['c'], ['t', -1], ['f', 60, 6], ['r', 18, 7.5, 6], ['g', 62, -12], ['f', 60, 9], ['c']]],
];
function tracks() {
  TRACKS.forEach(([name, ar, par, reward, ps], li) => {
    let x = -520, y = 46 + li * 4, z = -560 + li * 260, d = 3; let w = 10; const V = [[0, 1], [1, 0], [0, -1], [-1, 0]], cps: Level['cps'] = [], yaw = () => d * Math.PI / 2;
    const seg = (len: number, wd: number, dh: number) => { const [vx, vz] = V[d], x2 = x + vx * len, z2 = z + vz * len, hw = wd / 2, ax = (vx ? 0 : 1) as 0 | 1, f = vx + vz > 0; SURFS.push({ x0: Math.min(x, x2) - (vx ? 0 : hw), x1: Math.max(x, x2) + (vx ? 0 : hw), z0: Math.min(z, z2) - (vz ? 0 : hw), z1: Math.max(z, z2) + (vz ? 0 : hw), h0: f ? y : y + dh, h1: f ? y + dh : y, axis: ax, c: li, tag: 'sky' }); x = x2; z = z2; y += dh; };
    const start = { x: x - 8, y, z, yaw: yaw() };
    for (const p of ps) {
      if (p[0] === 'f') { w = p[2] ?? w; seg(p[1], w, 0); } else if (p[0] === 'r') seg(p[1], p[3] ?? w, p[2]); else if (p[0] === 'g') { x += V[d][0] * p[1]; z += V[d][1] * p[1]; y += p[2] ?? 0; }
      else if (p[0] === 'c') cps.push({ x: x - V[d][0] * 5, y, z: z - V[d][1] * 5, r: Math.max(6, w * .7), yaw: yaw() });
      else { const [vx, vz] = V[d], pad = 15; x += vx * pad / 2; z += vz * pad / 2; SURFS.push({ x0: x - pad / 2, x1: x + pad / 2, z0: z - pad / 2, z1: z + pad / 2, h0: y, h1: y, axis: 0, c: li, tag: 'sky' }); d = (d + p[1] + 4) % 4; x += V[d][0] * pad / 2; z += V[d][1] * pad / 2; }
    }
    LEVELS.push({ id: li + 1, name, ar, par, reward, start, cps });
  });
}
build(); prison(); tracks();
// ---- queries
const CELL = 14, hb = new Map<number, Box[]>(), hs = new Map<number, Surf[]>(), key = (a: number, b: number) => (a + 2048) * 4096 + b + 2048;
const ins = <T extends { x0: number; z0: number; x1: number; z1: number }>(m: Map<number, T[]>, o: T) => { for (let a = Math.floor(o.x0 / CELL); a <= Math.floor(o.x1 / CELL); a++) for (let b = Math.floor(o.z0 / CELL); b <= Math.floor(o.z1 / CELL); b++) { const k = key(a, b), l = m.get(k); if (l) l.push(o); else m.set(k, [o]); } };
BOXES.forEach(b => ins(hb, b)); SURFS.forEach(s => ins(hs, s));
const NONE: never[] = [];
export const boxesAt = (x: number, z: number): Box[] => hb.get(key(Math.floor(x / CELL), Math.floor(z / CELL))) ?? NONE;
export function baseHeight(x: number, z: number) {
  if (x < -1500) { const r = isleR(x, z); if (r < 1.6) { if (r > 1) return Math.max(-9, (1 - r) * 330 * .07); const a = Math.abs(x - ISLE.x), b = Math.abs(z); return a > 7 && a < 34 && b > 7 && b < ISLE.st ? FLOOR : 0; } return -9; }
  if (x < -HALF - 7 || x > HALF || z > HALF || z < -HALF) return L.landAt(x, z);
  const u = ((x + HALF) % PITCH + PITCH) % PITCH, v = ((z + HALF) % PITCH + PITCH) % PITCH; return u > 7 && u < 77 && v > 7 && v < 77 ? FLOOR : 0;
}
/** highest standable height not above y + step */
export function groundAt(x: number, z: number, y: number, step = .5): number {
  let h = baseHeight(x, z); const k = key(Math.floor(x / CELL), Math.floor(z / CELL));
  for (const s of hs.get(k) ?? NONE) if (x >= s.x0 && x <= s.x1 && z >= s.z0 && z <= s.z1) { const t = s.axis ? (z - s.z0) / (s.z1 - s.z0) : (x - s.x0) / (s.x1 - s.x0), v = s.h0 + (s.h1 - s.h0) * t; if (v <= y + step && v > h) h = v; }
  for (const b of hb.get(k) ?? NONE) if (b.y1 <= y + step && b.y1 > h && x >= b.x0 && x <= b.x1 && z >= b.z0 && z <= b.z1) h = b.y1;
  return h;
}
const tmp = { x: 0, z: 0, hit: 0, nx: 0, nz: 0 };
/** push a vertical cylinder out of the walls. skip(door) lets open doors pass. */
export function collide(x: number, z: number, y: number, r: number, h: number, step = .5) {
  tmp.hit = 0; tmp.nx = tmp.nz = 0;
  for (let it = 0; it < 2; it++) for (const [ox, oz] of [[0, 0], [r, 0], [-r, 0], [0, r], [0, -r]]) for (const b of boxesAt(x + ox, z + oz)) {
    if (b.off || b.y1 <= y + step || b.y0 >= y + h) continue;
    const cx = Math.max(b.x0, Math.min(x, b.x1)), cz = Math.max(b.z0, Math.min(z, b.z1)); let dx = x - cx, dz = z - cz, d2 = dx * dx + dz * dz;
    if (d2 >= r * r) continue; let nx, nz, pen;
    if (d2 > 1e-8) { const d = Math.sqrt(d2); nx = dx / d; nz = dz / d; pen = r - d; } else { const l = x - b.x0, ri = b.x1 - x, t = z - b.z0, bo = b.z1 - z, m = Math.min(l, ri, t, bo); nx = m === l ? -1 : m === ri ? 1 : 0; nz = nx ? 0 : m === t ? -1 : 1; pen = m + r; }
    x += nx * pen; z += nz * pen; tmp.hit = Math.max(tmp.hit, pen); tmp.nx = nx; tmp.nz = nz;
  }
  tmp.x = x; tmp.z = z; return tmp;
}
/** distance a ray can travel before a wall (camera, line of sight) */
export function rayWorld(ox: number, oy: number, oz: number, dx: number, dy: number, dz: number, max: number) {
  for (let t = .2; t < max; t += .2) { const x = ox + dx * t, y = oy + dy * t, z = oz + dz * t; if (y < baseHeight(x, z) + .12) return t - .2; for (const b of boxesAt(x, z)) if (!b.off && y > b.y0 && y < b.y1 && x > b.x0 - .1 && x < b.x1 + .1 && z > b.z0 - .1 && z < b.z1 + .1) return t - .2; } return max;
}
export const lineX = (i: number) => -HALF + i * PITCH;
export const LANE = 2.7;
// signals: phase by time, north-south green first
export const signal = (t: number): { ns: 0 | 1 | 2; ew: 0 | 1 | 2 } => { const p = t % 26; return p < 10 ? { ns: 2, ew: 0 } : p < 12 ? { ns: 1, ew: 0 } : p < 13 ? { ns: 0, ew: 0 } : p < 23 ? { ns: 0, ew: 2 } : p < 25 ? { ns: 0, ew: 1 } : { ns: 0, ew: 0 }; };
/** shortest road route between two points, as intersection points */
export function roadRoute(ax: number, az: number, bx: number, bz: number): [number, number][] {
  if (ax < -1250 || bx < -1250) { if (onIsle(ax, az) && onIsle(bx, bz)) return [[ISLE.x, az], [ISLE.x, bz]]; return [[ax, az]]; }
  { const out = (x: number, z: number) => (z < -HALF - 8 || z > HALF + 8 || x > 735) && L.shore(x, z) > 0, A = out(ax, az), B = out(bx, bz); if (A || B) { const HW = L.HIGHWAY, a = A ? L.nearRoad(ax, az).i : -1, b = B ? L.nearRoad(bx, bz).i : -1, run = (i: number, j: number) => { const o: [number, number][] = []; for (let k = i, d = Math.sign(j - i) || 1; d > 0 ? k <= j : k >= j; k += d * 5) o.push([HW[k].x, HW[k].z]); return o; }, last = HW.length - 1, gate = (i: number, x: number, z: number) => HW[i].s + Math.hypot(HW[0].x - x, HW[0].z - z) < L.HLEN - HW[i].s + Math.hypot(HW[last].x - x, HW[last].z - z) ? 0 : last; if (A && B) return run(a, b); if (A) { const g = gate(a, bx, bz); return [...run(a, g), ...roadRoute(HW[g].x, g ? HALF : -HALF, bx, bz)]; } const g = gate(b, ax, az); return [...roadRoute(ax, az, HW[g].x, g ? HALF : -HALF), ...run(g, b)]; } }
  const c = (v: number) => Math.max(0, Math.min(N, Math.round((v + HALF) / PITCH))), i0 = c(ax), j0 = c(az), i1 = c(bx), j1 = c(bz), out: [number, number][] = [[lineX(i0), lineX(j0)]]; let i = i0, j = j0;
  const di = Math.abs(ax - lineX(i0)) > Math.abs(az - lineX(j0)); const goI = () => { while (i !== i1) { i += Math.sign(i1 - i); out.push([lineX(i), lineX(j)]); } }, goJ = () => { while (j !== j1) { j += Math.sign(j1 - j); out.push([lineX(i), lineX(j)]); } };
  if (di) { goI(); goJ(); } else { goJ(); goI(); } return out;
}
// ---- pedestrian graph: 4 corners per block, ring edges plus crossings
const PC = BLOCK / 2 - 2.2; export const pedNode = (i: number, j: number, c: number): [number, number] => [blockX(i) + (c === 1 || c === 2 ? PC : -PC), blockX(j) + (c >= 2 ? PC : -PC)];
const pid = (i: number, j: number, c: number) => (i * N + j) * 4 + c, PN: [number, number][] = [], PE: number[][] = [];
for (let i = 0; i < N; i++) for (let j = 0; j < N; j++) for (let c = 0; c < 4; c++) { PN.push(pedNode(i, j, c)); const e = [pid(i, j, (c + 1) % 4), pid(i, j, (c + 3) % 4)]; if (i < N - 1 && c === 1) e.push(pid(i + 1, j, 0)); if (i < N - 1 && c === 2) e.push(pid(i + 1, j, 3)); if (i > 0 && c === 0) e.push(pid(i - 1, j, 1)); if (i > 0 && c === 3) e.push(pid(i - 1, j, 2)); if (j < N - 1 && c === 3) e.push(pid(i, j + 1, 0)); if (j < N - 1 && c === 2) e.push(pid(i, j + 1, 1)); if (j > 0 && c === 0) e.push(pid(i, j - 1, 3)); if (j > 0 && c === 1) e.push(pid(i, j - 1, 2)); PE.push(e); }
/** nearest point on the sidewalk ring of the block that contains x,z plus the two corner nodes of that side */
export function ringPoint(x: number, z: number) {
  if (x < -1250) return { x: ISLE.x + (x < ISLE.x ? -8.6 : 8.6), z: Math.max(-ISLE.st + 12, Math.min(ISLE.st - 12, Math.abs(z) < 9 ? 9 : z)), n: [] as number[] };
  const c = (v: number) => Math.max(0, Math.min(N - 1, Math.floor((v + HALF) / PITCH))), i = c(x), j = c(z), dx = x - blockX(i), dz = z - blockX(j), cl = (v: number) => Math.max(-PC, Math.min(PC, v));
  return Math.abs(dx) > Math.abs(dz) ? { x: blockX(i) + Math.sign(dx || 1) * PC, z: blockX(j) + cl(dz), n: dx > 0 ? [pid(i, j, 1), pid(i, j, 2)] : [pid(i, j, 0), pid(i, j, 3)] } : { x: blockX(i) + cl(dx), z: blockX(j) + Math.sign(dz || 1) * PC, n: dz > 0 ? [pid(i, j, 3), pid(i, j, 2)] : [pid(i, j, 0), pid(i, j, 1)] };
}
export function walkRoute(ax: number, az: number, bx: number, bz: number): [number, number][] {
  if (ax < -1250) { const a = ringPoint(ax, az), b = ringPoint(bx, bz); return bx < -1250 ? [[a.x, a.z], [a.x, b.z], [b.x, b.z]] : [[a.x, a.z]]; }
  const A = ringPoint(ax, az), B = ringPoint(bx, bz), out: [number, number][] = [[A.x, A.z]]; if (A.n[0] === B.n[0] && A.n[1] === B.n[1]) { out.push([B.x, B.z]); return out; }
  const prev = new Int32Array(PN.length).fill(-2), g = new Float64Array(PN.length).fill(1e9), open = new Set<number>(); for (const n of A.n) { g[n] = Math.hypot(PN[n][0] - A.x, PN[n][1] - A.z); prev[n] = -1; open.add(n); }
  let end = -1; while (open.size) { let b = -1, bf = 1e9; for (const n of open) { const f = g[n] + Math.hypot(PN[n][0] - B.x, PN[n][1] - B.z); if (f < bf) { bf = f; b = n; } } open.delete(b); if (B.n.includes(b)) { end = b; break; } for (const m of PE[b]) { const v = g[b] + Math.hypot(PN[b][0] - PN[m][0], PN[b][1] - PN[m][1]); if (v < g[m]) { g[m] = v; prev[m] = b; open.add(m); } } }
  const mid: [number, number][] = []; for (let n = end; n >= 0; n = prev[n]) mid.unshift(PN[n]); return [...out, ...mid, [B.x, B.z]];
}
