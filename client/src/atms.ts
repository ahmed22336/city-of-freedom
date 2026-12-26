import * as W from '../../shared/world.ts';
export const ATMS_LOCAL: [number, number, number][] = W.PLACES.filter(p => ['market', 'koshary', 'taxi', 'bank', 'b_cafe', 'ahwa', 'dealer'].includes(p.id)).map(p => { const [x, z] = W.toWorld(p, p.w / 2 - .9, p.d / 2 + .45); return [x, z, p.r * 90]; });
