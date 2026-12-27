// Parties: up to eight players who share missions, chat, voice and map markers and cannot shoot each other. Everyone always has a party number; alone it holds only them.
import type { Ply } from './sim.ts';
export const PARTY_MAX = 8; const INVITE = 60, BACK = 300;
type Info = { lead: number; open: boolean; slot: Map<number, number>; mark: Map<number, [number, number]>; call: number };
type Dep = { players: Map<number, Ply>; now: () => number; emit: (to: number, m: any) => void; toast: (p: Ply, m: string, k?: string) => void; endMission: (p: Ply, win: boolean, why?: string) => void; no: (m: string) => never; ok: (c: any, m: string) => void };
export function createParties({ players, now, emit, toast, endMission, no, ok }: Dep) {
  let next = 1; const info = new Map<number, Info>(), invites = new Map<number, { from: number; party: number; at: number }>(), back = new Map<number, { party: number; at: number }>();
  const of = (id: number) => [...players.values()].filter(q => q.party === id), dirty = (id: number) => of(id).forEach(q => (q.dirty = true));
  const slotFor = (i: Info, id: number) => { if (!i.slot.has(id)) { const used = new Set(i.slot.values()); let n = 0; while (used.has(n)) n++; i.slot.set(id, n); } };
  const get = (p: Ply): Info => { let i = info.get(p.party); if (!i) info.set(p.party, i = { lead: p.s.id, open: false, slot: new Map(), mark: new Map(), call: -99 }); slotFor(i, p.s.id); return i; };
  const fresh = () => next++;
  /** takes a player out; the party lives on with a new leader if needed */
  const drop = (p: Ply, said = (q: Ply) => toast(q, `${p.s.name} left the party`)) => {
    if (p.mission) { if (p.mission.lead === p.s.id) endMission(p, false, 'The leader left'); else p.mission = null; }
    const id = p.party, i = get(p), rest = of(id).filter(q => q !== p); i.slot.delete(p.s.id); i.mark.delete(p.s.id); p.party = fresh(); p.dirty = true; if (!rest.length) { info.delete(id); return; }
    const was = i.lead === p.s.id; if (was) i.lead = rest.reduce((a, b) => (i.slot.get(a.s.id) ?? 99) <= (i.slot.get(b.s.id) ?? 99) ? a : b).s.id; for (const q of rest) { q.dirty = true; said(q); if (was && q.s.id === i.lead) toast(q, 'You lead the party now', 'good'); } };
  const add = (p: Ply, id: number, team: Ply[], said: string) => { p.party = id; invites.delete(p.s.id); back.delete(p.s.id); slotFor(get(team[0]), p.s.id); const m = team.find(q => q.mission)?.mission; if (m) p.mission = m; for (const q of team) toast(q, said, 'good'); dirty(id); };
  const mate = (p: Ply, id: any) => { const q = players.get(Number(id)); return q && q !== p && q.party === p.party ? q : no('They are not in your party'); }, lead = (p: Ply) => { const i = get(p); ok(i.lead === p.s.id, 'Only the party leader can do that'); return i; };
  const acts = {
    invite(p: Ply, a: any) { const n = String(a.name ?? '').trim().toLowerCase(), q = [...players.values()].find(q => q.s.name.toLowerCase() === n) ?? no('That player is not online'); ok(q !== p, 'That is you'); ok(q.party !== p.party, 'Already in your party'); ok(!q.story, `${q.s.name} is playing Story mode`); get(p); ok(of(p.party).length < PARTY_MAX, 'Your party is full'); const o = invites.get(q.s.id); ok(!o || o.party !== p.party || now() - o.at > 10, `${q.s.name} already has your invite`); invites.set(q.s.id, { from: p.s.id, party: p.party, at: now() }); emit(q.s.id, { t: 'invite', from: p.s.name, n: of(p.party).length, secs: INVITE }); return { msg: `Invite sent to ${q.s.name}` }; },
    joinParty(p: Ply, a: any) { let id: number; if (a?.id != null) { id = Number(a.id); ok(info.get(id)?.open, 'That party is not open any more'); } else { const i = invites.get(p.s.id); if (!i || now() - i.at > INVITE) { invites.delete(p.s.id); return no('No open invite'); } id = i.party; }
      ok(id !== p.party, 'You are already in this party'); const team = of(id); ok(team.length, 'That party is gone'); ok(team.length < PARTY_MAX, 'The party is full'); const l = players.get(info.get(id)!.lead) ?? team[0]; drop(p); add(p, id, team, `${p.s.name} joined the party`); return { msg: `You joined ${l.s.name}'s party` }; },
    declineParty(p: Ply) { const i = invites.get(p.s.id); if (!i) return {}; invites.delete(p.s.id); const q = players.get(i.from); if (q) toast(q, `${p.s.name} declined your invite`); return {}; },
    leaveParty(p: Ply) { ok(of(p.party).length > 1, 'You are not in a party'); drop(p); return { msg: 'You left the party' }; },
    partyKick(p: Ply, a: any) { lead(p); const q = mate(p, a.id); drop(q, o => toast(o, `${q.s.name} was removed from the party`)); toast(q, 'You were removed from the party', 'bad'); return {}; },
    partyLead(p: Ply, a: any) { const i = lead(p), q = mate(p, a.id); i.lead = q.s.id; for (const o of of(p.party)) toast(o, o === q ? 'You lead the party now' : `${q.s.name} leads the party now`, 'good'); dirty(p.party); return {}; },
    partyOpen(p: Ply, a: any) { lead(p).open = !!a.on; dirty(p.party); return {}; },
    partyMark(p: Ply, a: any) { const i = get(p), x = Number(a.x), z = Number(a.z); if (a.x == null) i.mark.delete(p.s.id); else { ok(Math.abs(x) < 4000 && Math.abs(z) < 4000, 'That is off the map'); i.mark.set(p.s.id, [Math.round(x), Math.round(z)]); } dirty(p.party); return {}; },
    partyCall(p: Ply) { const i = get(p), o = of(p.party).filter(q => q !== p); ok(o.length, 'You are not in a party'); ok(!p.custody && !p.run, 'Not right now'); ok(now() - i.call > 20, 'You just called everyone. Wait a moment.'); i.call = now(); for (const q of o) emit(q.s.id, { t: 'pcall', id: p.s.id, from: p.s.name, secs: 30 }); return { msg: 'Your party was asked to come to you' }; },
    parties(p: Ply) { return { rows: [...info].filter(([id, i]) => i.open && id !== p.party).map(([id, i]) => ({ id, n: of(id).length, max: PARTY_MAX, lead: players.get(i.lead)?.s.name })).filter(r => r.n && r.lead) }; },
  };
  return { acts, fresh,
    /** what a player's screen needs to know */
    view(p: Ply) { const i = get(p); return { party: of(p.party).map(q => { slotFor(i, q.s.id); return { id: q.s.id, name: q.s.name, lead: q.s.id === i.lead, c: i.slot.get(q.s.id)! }; }).sort((a, b) => a.c - b.c), popen: i.open, marks: [...i.mark].map(([id, m]) => [id, ...m]) }; },
    /** connection lost: keep the seat for a few minutes */
    gone(p: Ply) { const id = p.party, had = of(id).length > 1; drop(p, q => toast(q, `${p.s.name} went offline`)); info.delete(p.party); invites.delete(p.s.id); if (had) back.set(p.s.id, { party: id, at: now() }); },
    returned(p: Ply) { const b = back.get(p.s.id); back.delete(p.s.id); if (!b || now() - b.at > BACK) return; const team = of(b.party); if (!team.length || team.length >= PARTY_MAX) return; info.delete(p.party); add(p, b.party, team, `${p.s.name} is back in the party`); toast(p, 'You are back in your party', 'good'); } };
}
