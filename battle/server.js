// Cloud saves: three files per Websim account. Websim itself says who is calling (x-websim-user-id), a page cannot fake that.
export const schema = `
  CREATE TABLE IF NOT EXISTS cloud_saves (
    user_id TEXT NOT NULL,
    slot INTEGER NOT NULL,
    data TEXT NOT NULL,
    saved_at INTEGER NOT NULL,
    PRIMARY KEY (user_id, slot)
  );
  CREATE TABLE IF NOT EXISTS link_codes (
    code TEXT PRIMARY KEY,
    secret TEXT,
    user_id TEXT,
    name TEXT,
    until_at INTEGER NOT NULL
  );
  CREATE TABLE IF NOT EXISTS link_devices (
    token TEXT PRIMARY KEY,
    user_id TEXT NOT NULL,
    name TEXT NOT NULL,
    made_at INTEGER NOT NULL
  );
`;
const reply = (o, status = 200) => Response.json(o, { status, headers: { 'cache-control': 'no-store' } });
// The game's own page (bestrpg.on.websim.com) gets no Websim login. So the page on websim.com, where Websim does say who is there, vouches for it:
//  give + use: "Play full screen" takes a code along that works once, for ten minutes
//  start + approve + poll: the other page shows a short code, the player types it on websim.com
// What the page gets is a key that opens this player's cloud saves and nothing else. Only hashes of codes and keys are stored.
const TEN = 600000, HALF_YEAR = 180 * 86400000, ABC = 'ABCDEFGHJKMNPQRSTUVWXYZ23456789';
const hash = async s => [...new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s)))].map(b => b.toString(16).padStart(2, '0')).join('');
const secret = () => [...crypto.getRandomValues(new Uint8Array(32))].map(b => b.toString(16).padStart(2, '0')).join('');
const short = () => { let s = ''; while (s.length < 8) for (const b of crypto.getRandomValues(new Uint8Array(16))) if (b < 248 && s.length < 8) s += ABC[b % 31]; return s; };
const who = r => { const id = r.headers.get('x-websim-user-id'); return id && r.headers.get('x-websim-user-is-anonymous') !== 'true' ? { id, name: r.headers.get('x-websim-username') ?? '' } : null; };
async function device(DB, u) {
  const token = secret();
  await DB.prepare('INSERT INTO link_devices (token, user_id, name, made_at) VALUES (?, ?, ?, ?)').bind(await hash(token), u.user_id, u.name ?? '', Date.now()).run();
  await DB.prepare('DELETE FROM link_devices WHERE user_id = ? AND token NOT IN (SELECT token FROM link_devices WHERE user_id = ? ORDER BY made_at DESC LIMIT 20)').bind(u.user_id, u.user_id).run();
  return reply({ token, user: u.name ?? '' });
}
async function link(what, request, DB) {
  // a page on another site cannot send this header, so it cannot do any of this in the player's name
  if (request.method !== 'POST' || request.headers.get('x-game') !== '1') return reply({ error: 'Method not allowed' }, 405);
  const now = Date.now(), body = await request.json().catch(() => ({})), text = k => typeof body?.[k] === 'string' ? body[k].slice(0, 100) : '';
  if (what === 'out') { await DB.prepare('DELETE FROM link_devices WHERE token = ?').bind(await hash(request.headers.get('x-game-key') ?? '')).run(); return reply({ ok: true }); }
  if (what === 'give' || what === 'start') await DB.prepare('DELETE FROM link_codes WHERE until_at < ?').bind(now).run();
  if (what === 'give') {
    const u = who(request), code = secret(); if (!u) return reply({ error: 'sign in' }, 401);
    await DB.prepare('INSERT INTO link_codes (code, secret, user_id, name, until_at) VALUES (?, NULL, ?, ?, ?)').bind(await hash(code), u.id, u.name, now + TEN).run();
    return reply({ code });
  }
  if (what === 'use') {
    const u = await DB.prepare('DELETE FROM link_codes WHERE code = ? AND secret IS NULL AND until_at >= ? RETURNING user_id, name').bind(await hash(text('code')), now).first();
    return u ? device(DB, u) : reply({ error: 'code is used or too old' }, 410);
  }
  if (what === 'start') {
    const code = short(), s = secret();
    await DB.prepare('INSERT INTO link_codes (code, secret, user_id, name, until_at) VALUES (?, ?, NULL, NULL, ?)').bind(await hash(code), await hash(s), now + TEN).run();
    return reply({ code, secret: s });
  }
  if (what === 'approve') {
    const u = who(request); if (!u) return reply({ error: 'sign in' }, 401);
    const q = await DB.prepare('UPDATE link_codes SET user_id = ?, name = ? WHERE code = ? AND secret IS NOT NULL AND user_id IS NULL AND until_at >= ? RETURNING code').bind(u.id, u.name, await hash(text('code').toUpperCase().replace(/[^A-Z0-9]/g, '')), now).first();
    return q ? reply({ ok: true, user: u.name }) : reply({ error: 'wrong code' }, 404);
  }
  if (what === 'poll') {
    const s = await hash(text('secret')), u = await DB.prepare('DELETE FROM link_codes WHERE secret = ? AND user_id IS NOT NULL AND until_at >= ? RETURNING user_id, name').bind(s, now).first();
    if (u) return device(DB, u);
    return await DB.prepare('SELECT 1 AS y FROM link_codes WHERE secret = ? AND until_at >= ?').bind(s, now).first() ? reply({ wait: true }) : reply({ error: 'code is too old' }, 410);
  }
  return reply({ error: 'Not found' }, 404);
}
export default {
  async fetch(request, env) {
    const path = new URL(request.url).pathname, slot = /^\/api\/saves\/([123])$/.exec(path)?.[1];
    const l = /^\/api\/link\/([a-z]+)$/.exec(path)?.[1];
    if (l) return link(l, request, env.DB);
    if (path !== '/api/saves' && !slot) return reply({ error: 'Not found' }, 404);
    const me = who(request), k = request.headers.get('x-game-key');
    const d = !me && k ? await env.DB.prepare('SELECT user_id, name FROM link_devices WHERE token = ? AND made_at > ?').bind(await hash(k), Date.now() - HALF_YEAR).first() : null;
    const user = me?.id ?? d?.user_id, name = me?.name ?? d?.name ?? '';
    if (!user) return reply({ error: 'sign in' }, 401);
    if (!slot && request.method === 'GET') {
      const { results } = await env.DB.prepare('SELECT slot, data FROM cloud_saves WHERE user_id = ? ORDER BY slot').bind(user).all();
      return reply({ user: name, files: Object.fromEntries(results.map(r => [r.slot, r.data])) });
    }
    if (slot && request.method === 'PUT') {
      const data = await request.text();
      if (data.length > 60000) return reply({ error: 'too big' }, 413);
      try { const q = JSON.parse(data); if (!q || typeof q.F !== 'object' || !Array.isArray(q.at)) throw 0; } catch { return reply({ error: 'not a save' }, 400); }
      await env.DB.prepare('INSERT INTO cloud_saves (user_id, slot, data, saved_at) VALUES (?, ?, ?, ?) ON CONFLICT (user_id, slot) DO UPDATE SET data = excluded.data, saved_at = excluded.saved_at')
        .bind(user, +slot, data, Date.now()).run();
      return reply({ ok: true });
    }
    return reply({ error: 'Method not allowed' }, 405);
  },
};
