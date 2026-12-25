// Cloud saves: three files per Websim account. Websim itself says who is calling (x-websim-user-id), a page cannot fake that.
export const schema = `
  CREATE TABLE IF NOT EXISTS cloud_saves (
    user_id TEXT NOT NULL,
    slot INTEGER NOT NULL,
    data TEXT NOT NULL,
    saved_at INTEGER NOT NULL,
    PRIMARY KEY (user_id, slot)
  );
`;
const reply = (o, status = 200) => Response.json(o, { status, headers: { 'cache-control': 'no-store' } });
export default {
  async fetch(request, env) {
    const path = new URL(request.url).pathname, slot = /^\/api\/saves\/([123])$/.exec(path)?.[1];
    if (path !== '/api/saves' && !slot) return reply({ error: 'Not found' }, 404);
    const user = request.headers.get('x-websim-user-id');
    if (!user || request.headers.get('x-websim-user-is-anonymous') === 'true') return reply({ error: 'sign in' }, 401);
    if (!slot && request.method === 'GET') {
      const { results } = await env.DB.prepare('SELECT slot, data FROM cloud_saves WHERE user_id = ? ORDER BY slot').bind(user).all();
      return reply({ user: request.headers.get('x-websim-username') ?? '', files: Object.fromEntries(results.map(r => [r.slot, r.data])) });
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
