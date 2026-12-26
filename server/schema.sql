-- City of Freedom, PostgreSQL schema. Runs unchanged on embedded PGlite and on a PostgreSQL server.
create table if not exists world (k text primary key, v jsonb not null);
create table if not exists players (
  id serial primary key, name text not null unique, pass text not null, token text, created timestamptz not null default now(), seen timestamptz not null default now(),
  look text not null, looks jsonb not null default '[]', x real not null, y real not null, z real not null, yaw real not null default 0,
  health real not null default 100, armor real not null default 0, hunger real not null default 90, thirst real not null default 90,
  cash bigint not null check (cash >= 0), bank bigint not null default 0 check (bank >= 0), loan bigint not null default 0 check (loan >= 0),
  rep int not null default 0, crep int not null default 0, brep int not null default 0, drive_xp real not null default 0, taxi_xp real not null default 0, deliv_xp real not null default 0, wanted int not null default 0, jail real not null default 0,
  items jsonb not null default '{}', done jsonb not null default '[]', flags jsonb not null default '{}', track jsonb not null default '{}', stats jsonb not null default '{}');
create table if not exists vehicles (id serial primary key, owner int not null references players(id) on delete cascade, model text not null, color text not null, rim text not null, up jsonb not null default '{}', fuel real not null, hp real not null, insured boolean not null default false);
create table if not exists homes (owner int not null references players(id) on delete cascade, place text not null, rented boolean not null default false, style int not null default 0, primary key (owner, place));
create table if not exists businesses (owner int not null references players(id) on delete cascade, place text primary key, type text not null, name text not null, logo text not null, color text not null, price int not null, stock int not null default 0, open_h int not null default 8, close_h int not null default 23, up jsonb not null default '{}', staff jsonb not null default '[]', balance bigint not null default 0, revenue bigint not null default 0, expenses bigint not null default 0, rep real not null default 50, hist jsonb not null default '[]');
create table if not exists gangs (owner int primary key references players(id) on delete cascade, name text not null, logo text not null, color text not null, members jsonb not null default '[]');
create table if not exists relations (player int not null references players(id) on delete cascade, npc int not null, v real not null, met int not null, contact boolean not null default false, facts jsonb not null default '[]', primary key (player, npc));
create table if not exists friends (a int not null references players(id) on delete cascade, b int not null references players(id) on delete cascade, primary key (a, b));
create table if not exists ledger (id bigserial primary key, player int not null references players(id) on delete cascade, at timestamptz not null default now(), amount bigint not null, bank boolean not null default false, note text not null);
create table if not exists posts (id serial primary key, author text not null, body text not null, likes jsonb not null default '[]', at timestamptz not null default now());
create table if not exists messages (id serial primary key, a int not null references players(id) on delete cascade, b int not null references players(id) on delete cascade, body text not null, at timestamptz not null default now());
create table if not exists market (id serial primary key, seller int not null references players(id) on delete cascade, seller_name text not null, kind text not null, ref jsonb not null, price bigint not null check (price > 0), at timestamptz not null default now());
create table if not exists scores (player int not null references players(id) on delete cascade, name text not null, level int not null, ms int not null, primary key (player, level));
create index if not exists ledger_player on ledger (player, id desc);
create index if not exists messages_pair on messages (a, b, id desc);
