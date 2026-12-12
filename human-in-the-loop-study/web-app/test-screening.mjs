/**
 * Exercise the exclusion-screening schema and its blindness guarantee.
 *
 * better-sqlite3@11 cannot build on Node 26 (it calls V8 APIs removed in that
 * version: Object::GetPrototype, Context::GetIsolate, PropertyCallbackInfo::This).
 * Production runs Node 20, so this is a local-only blocker -- but it means the
 * app's own DB layer cannot be loaded here to test the new table.
 *
 * Node 26 ships a built-in SQLite, so the schema and queries are exercised
 * against that instead. This tests the SQL and the blindness property, which is
 * what could actually be wrong; it does not test the better-sqlite3 bindings,
 * which are unchanged.
 */
import { DatabaseSync } from 'node:sqlite';
import assert from 'node:assert';

const db = new DatabaseSync(':memory:');

db.exec(`
  CREATE TABLE users (id INTEGER PRIMARY KEY, initials TEXT, full_name TEXT, is_admin INTEGER DEFAULT 0);
  CREATE TABLE exclusion_screens (
    id TEXT PRIMARY KEY,
    article_id TEXT NOT NULL,
    user_id INTEGER NOT NULL,
    verdict TEXT NOT NULL,
    criteria TEXT NOT NULL DEFAULT '[]',
    foundational INTEGER DEFAULT 0,
    notes TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    saved_at DATETIME,
    UNIQUE (article_id, user_id),
    FOREIGN KEY (user_id) REFERENCES users(id)
  );
`);
db.prepare('INSERT INTO users (id, initials, full_name, is_admin) VALUES (?,?,?,?)').run(1, 'DG', 'David Gagnon', 1);
db.prepare('INSERT INTO users (id, initials, full_name, is_admin) VALUES (?,?,?,?)').run(2, 'SR', 'Second Rater', 0);

function save(id, articleId, userId, verdict, criteria, foundational, notes) {
  const payload = JSON.stringify(criteria || []);
  const existing = db.prepare('SELECT id FROM exclusion_screens WHERE article_id = ? AND user_id = ?')
    .get(articleId, userId);
  if (existing) {
    db.prepare(`UPDATE exclusion_screens SET verdict=?, criteria=?, foundational=?, notes=?,
                saved_at=CURRENT_TIMESTAMP WHERE id=?`)
      .run(verdict, payload, foundational ? 1 : 0, notes ?? null, existing.id);
    return existing.id;
  }
  db.prepare(`INSERT INTO exclusion_screens
      (id, article_id, user_id, verdict, criteria, foundational, notes, saved_at)
      VALUES (?,?,?,?,?,?,?,CURRENT_TIMESTAMP)`)
    .run(id, articleId, userId, verdict, payload, foundational ? 1 : 0, notes ?? null);
  return id;
}

const byUser = (userId) =>
  db.prepare('SELECT * FROM exclusion_screens WHERE user_id = ?').all(userId)
    .map((r) => ({ ...r, criteria: JSON.parse(r.criteria || '[]') }));
const counts = () =>
  db.prepare('SELECT article_id, COUNT(*) AS n FROM exclusion_screens GROUP BY article_id').all();

let pass = 0;
const check = (name, fn) => {
  try { fn(); console.log(`  PASS  ${name}`); pass += 1; }
  catch (e) { console.log(`  FAIL  ${name}\n        ${e.message}`); process.exitCode = 1; }
};

console.log('exclusion_screens schema + blindness:');

check('two screeners can each record a verdict on the same source', () => {
  save('s1', 'WMWT6IVS', 1, 'include', [], 1, 'Homo Ludens: foundational, no library content');
  save('s2', 'WMWT6IVS', 2, 'include', [], 1, 'keep, grounds the framing');
  assert.strictEqual(counts().find((c) => c.article_id === 'WMWT6IVS').n, 2);
});

check('re-saving replaces a screener own verdict, never duplicates', () => {
  save('s1b', 'WMWT6IVS', 1, 'unsure', ['E4'], 1, 'changed my mind, want a second opinion');
  const mine = byUser(1).filter((r) => r.article_id === 'WMWT6IVS');
  assert.strictEqual(mine.length, 1, 'one row per screener per source');
  assert.strictEqual(mine[0].verdict, 'unsure');
  assert.deepStrictEqual(mine[0].criteria, ['E4']);
});

check('the UNIQUE constraint blocks a duplicate insert outright', () => {
  assert.throws(() => {
    db.prepare(`INSERT INTO exclusion_screens (id, article_id, user_id, verdict, criteria)
                VALUES (?,?,?,?,?)`).run('dupe', 'WMWT6IVS', 1, 'exclude', '["E1"]');
  }, /UNIQUE/);
});

check('a screener queue shows only that screener own verdicts', () => {
  const one = byUser(1).map((r) => r.article_id);
  const two = byUser(2).map((r) => r.article_id);
  assert.ok(one.length && two.length);
  // the per-user query can never surface the other screener's decision
  assert.ok(byUser(1).every((r) => r.user_id === 1));
  assert.ok(byUser(2).every((r) => r.user_id === 2));
});

check('progress counts reveal HOW MANY screened, never WHAT they said', () => {
  const row = counts().find((c) => c.article_id === 'WMWT6IVS');
  assert.deepStrictEqual(Object.keys(row).sort(), ['article_id', 'n']);
});

check('criteria round-trip as JSON', () => {
  save('s3', 'ABCD1234', 2, 'exclude', ['E1', 'E5'], 0, 'vendor product page about one game');
  const r = byUser(2).find((x) => x.article_id === 'ABCD1234');
  assert.deepStrictEqual(r.criteria, ['E1', 'E5']);
  assert.strictEqual(r.verdict, 'exclude');
});

check('foundational flag is stored apart from the verdict', () => {
  const r = byUser(1).find((x) => x.article_id === 'WMWT6IVS');
  assert.strictEqual(r.foundational, 1);
  assert.strictEqual(r.verdict, 'unsure', 'scope clause and verdict are independent');
});

check('pairwise agreement computes over double-screened sources only', () => {
  save('s4', 'ZZZZ9999', 1, 'include', [], 0, null);   // single-screened
  const all = db.prepare('SELECT * FROM exclusion_screens ORDER BY article_id, user_id').all();
  const byArticle = new Map();
  all.forEach((s) => {
    if (!byArticle.has(s.article_id)) byArticle.set(s.article_id, []);
    byArticle.get(s.article_id).push(s);
  });
  let pairs = 0; let agree = 0;
  byArticle.forEach((ss) => {
    if (ss.length < 2) return;
    for (let i = 0; i < ss.length - 1; i += 1)
      for (let j = i + 1; j < ss.length; j += 1) {
        pairs += 1;
        if (ss[i].verdict === ss[j].verdict) agree += 1;
      }
  });
  assert.strictEqual(pairs, 1, 'only WMWT6IVS has two screens');
  assert.strictEqual(agree, 0, 'include vs unsure is a disagreement');
  assert.strictEqual(byArticle.get('ZZZZ9999').length, 1, 'single-screened excluded from pairs');
});

console.log(`\n${pass}/8 checks passed`);
