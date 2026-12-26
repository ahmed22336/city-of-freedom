import { readFileSync, mkdirSync } from 'node:fs';
import { randomBytes, scryptSync, timingSafeEqual } from 'node:crypto';
export type Rel = { v: number; met: number; contact: boolean; facts: string[] };
export type Car = { id: number; model: string; color: string; rim: string; up: Record<string, number>; fuel: number; hp: number; insured: boolean };
export type Staff = { npc: number; name: string; role: string; salary: number; mood: number };
export type Biz = { place: string; type: string; name: string; logo: string; color: string; price: number; stock: number; open_h: number; close_h: number; up: Record<string, boolean>; staff: Staff[]; balance: number; revenue: number; expenses: number; rep: number; hist: { d: number; r: number; e: number }[] };
export type Member = { npc: number; name: string; rank: number; loyalty: number };
export type Gang = { name: string; logo: string; color: string; members: Member[] };
export type Save = { id: number; name: string; look: string; looks: string[]; x: number; y: number; z: number; yaw: number; health: number; armor: number; hunger: number; thirst: number; cash: number; bank: number; loan: number; rep: number; crep: number; brep: number; drive_xp: number; taxi_xp: number; deliv_xp: number; wanted: number; jail: number; items: Record<string, number>; done: string[]; flags: Record<string, any>; track: Record<string, number>; stats: Record<string, number>; cars: Car[]; homes: { place: string; rented: boolean; style: number }[]; biz: Biz[]; gang: Gang | null; rel: Map<number, Rel>; friends: { id: number; name: string }[] };
type Q = (sql: string, a?: any[]) => Promise<any[]>;
export async function openDb(dir: string | null) {
  const schema = readFileSync(new URL('./schema.sql', import.meta.url), 'utf8'); let q: Q, tx: (f: (q: Q) => Promise<void>) => Promise<void>, close: () => Promise<void>;
  if (process.env.DATABASE_URL && dir !== null) {
    const { default: pg } = await import('pg'); pg.types.setTypeParser(20, Number); const pool = new pg.Pool({ connectionString: process.env.DATABASE_URL }); await pool.query(schema);
    q = async (s, a) => (await pool.query(s, a)).rows; tx = async f => { const c = await pool.connect(); try { await c.query('begin'); await f(async (s, a) => (await c.query(s, a)).rows); await c.query('commit'); } catch (e) { await c.query('rollback'); throw e; } finally { c.release(); } }; close = () => pool.end();
  } else {
    const { PGlite } = await import('@electric-sql/pglite'); if (dir) mkdirSync(dir, { recursive: true }); const db = new PGlite(dir ?? undefined, { parsers: { 20: Number } }); await db.exec(schema);
    q = async (s, a) => (await db.query(s, a)).rows as any[]; tx = async f => { await db.transaction(async t => { await f(async (s, a) => (await t.query(s, a)).rows as any[]); }); }; close = () => db.close();
  }
  const hash = (p: string) => { const s = randomBytes(12).toString('hex'); return s + ':' + scryptSync(p, s, 32).toString('hex'); };
  const check = (p: string, h: string) => { const [s, k] = h.split(':'); return timingSafeEqual(Buffer.from(k, 'hex'), scryptSync(p, s, 32)); };
  const J = JSON.stringify;
  const SC = ['look', 'x', 'y', 'z', 'yaw', 'health', 'armor', 'hunger', 'thirst', 'cash', 'bank', 'loan', 'rep', 'crep', 'brep', 'drive_xp', 'taxi_xp', 'deliv_xp', 'wanted', 'jail'] as const, JS = ['looks', 'items', 'done', 'flags', 'track', 'stats'] as const;
  async function load(row: any): Promise<Save> {
    const id = row.id, [cars, homes, biz, gang, rel, fr] = await Promise.all([q('select id,model,color,rim,up,fuel,hp,insured from vehicles where owner=$1 order by id', [id]), q('select place,rented,style from homes where owner=$1', [id]), q('select * from businesses where owner=$1', [id]), q('select name,logo,color,members from gangs where owner=$1', [id]), q('select * from relations where player=$1', [id]), q('select p.id,p.name from friends f join players p on p.id=f.b where f.a=$1', [id])]);
    const { pass, token, created, seen, ...s } = row; return { ...s, cars, homes, biz: biz.map(({ owner, ...b }: any) => b), gang: gang[0] ?? null, rel: new Map(rel.map((r: any) => [r.npc, { v: r.v, met: r.met, contact: r.contact, facts: r.facts }])), friends: fr };
  }
  return {
    q, close, load,
    async register(name: string, pass: string, look: string, start: { x: number; y: number; z: number; cash: number }) {
      const token = randomBytes(24).toString('hex'); const r = await q('insert into players(name,pass,token,look,looks,x,y,z,cash) values($1,$2,$3,$4,$5,$6,$7,$8,$9) on conflict (name) do nothing returning *', [name, hash(pass), token, look, J([look]), start.x, start.y, start.z, start.cash]); return r[0] ? { save: await load(r[0]), token } : null;
    },
    async login(name: string, pass: string) { const r = await q('select * from players where lower(name)=lower($1)', [name]); if (!r[0] || !check(pass, r[0].pass)) return null; const token = r[0].token ?? randomBytes(24).toString('hex'); await q('update players set token=$2,seen=now() where id=$1', [r[0].id, token]); return { save: await load(r[0]), token }; },
    async resume(token: string) { const r = await q('select * from players where token=$1', [token]); return r[0] ? { save: await load(r[0]), token } : null; },
    async save(s: Save, log: { amount: number; bank: boolean; note: string }[] = []) {
      await tx(async q => {
        const cols = [...SC, ...JS]; await q(`update players set ${cols.map((c, i) => `${c}=$${i + 2}`).join(',')},seen=now() where id=$1`, [s.id, ...SC.map(c => c === 'cash' || c === 'bank' || c === 'loan' ? Math.round(s[c]) : s[c]), ...JS.map(c => J(s[c]))]);
        await q('delete from vehicles where owner=$1 and not (id = any($2::int[]))', [s.id, s.cars.map(c => c.id)]); for (const c of s.cars) await q('update vehicles set color=$2,rim=$3,up=$4,fuel=$5,hp=$6,insured=$7,owner=$8 where id=$1', [c.id, c.color, c.rim, J(c.up), c.fuel, c.hp, c.insured, s.id]);
        await q('delete from homes where owner=$1', [s.id]); for (const h of s.homes) await q('insert into homes values($1,$2,$3,$4)', [s.id, h.place, h.rented, h.style]);
        await q('delete from businesses where owner=$1', [s.id]); for (const b of s.biz) await q('insert into businesses(owner,place,type,name,logo,color,price,stock,open_h,close_h,up,staff,balance,revenue,expenses,rep,hist) values($1,$2,$3,$4,$5,$6,$7,$8,$9,$10,$11,$12,$13,$14,$15,$16,$17)', [s.id, b.place, b.type, b.name, b.logo, b.color, b.price, b.stock, b.open_h, b.close_h, J(b.up), J(b.staff), Math.round(b.balance), Math.round(b.revenue), Math.round(b.expenses), b.rep, J(b.hist)]);
        await q('delete from gangs where owner=$1', [s.id]); if (s.gang) await q('insert into gangs values($1,$2,$3,$4,$5)', [s.id, s.gang.name, s.gang.logo, s.gang.color, J(s.gang.members)]);
        for (const [n, r] of s.rel) await q('insert into relations values($1,$2,$3,$4,$5,$6) on conflict (player,npc) do update set v=$3,met=$4,contact=$5,facts=$6', [s.id, n, r.v, r.met, r.contact, J(r.facts)]);
        for (const l of log) await q('insert into ledger(player,amount,bank,note) values($1,$2,$3,$4)', [s.id, Math.round(l.amount), l.bank, l.note]);
      });
    },
    async newCar(owner: number, model: string, color: string, fuel: number, hp: number): Promise<Car> { const r = await q('insert into vehicles(owner,model,color,rim,fuel,hp) values($1,$2,$3,$4,$5,$6) returning id', [owner, model, color, '#c8ccd0', fuel, hp]); return { id: r[0].id, model, color, rim: '#c8ccd0', up: {}, fuel, hp, insured: false }; },
  };
}
export type Db = Awaited<ReturnType<typeof openDb>>;
