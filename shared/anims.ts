export const ANIMS = ['idle', 'walk', 'run', 'sprint', 'jog', 'idle2', 'talkA', 'talkB', 'argue', 'wave', 'shrug', 'shake', 'phone', 'laugh', 'sweep', 'drink', 'dance', 'macarena', 'sneak', 'carry', 'push', 'jump', 'vault', 'roll', 'stepup', 'climb', 'swim', 'fall', 'getup', 'fight', 'punch', 'kick', 'drive', 'ride', 'sit', 'handsup', 'cuffed', 'lean', 'opendoor', 'fallair', 'aim', 'dead'] as const;
export type Anim = (typeof ANIMS)[number];
export const A = Object.fromEntries(ANIMS.map((a, i) => [a, i])) as Record<Anim, number>;
