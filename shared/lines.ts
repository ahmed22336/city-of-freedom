/** Short stable name for a scripted line, shared by the voice build script and the client. */
export const lineId = (s: string) => { let a = 2166136261, b = 5381; for (const c of s) { a = Math.imul(a ^ c.codePointAt(0)!, 16777619); b = (Math.imul(b, 33) + c.codePointAt(0)!) | 0; } return (a >>> 0).toString(36) + (b >>> 0).toString(36); };
export const KEY_VOICE: Record<string, string> = { hassan: 'M5', sayed: 'M2', nour: 'F2', shady: 'M3', tarek: 'M1', samira: 'F1', vargas: 'M4', zein: 'M2' };
