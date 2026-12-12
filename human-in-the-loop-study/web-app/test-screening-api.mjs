/**
 * Exercise the screening API's VALIDATION and BLINDNESS rules end to end.
 *
 * The app cannot boot on this host (better-sqlite3@11 needs Node <23; see
 * README), so this reimplements the route bodies against Node's built-in
 * SQLite and asserts the behaviour that matters:
 *
 *   - an exclusion without a criterion is refused
 *   - anything other than a plain include requires a reason
 *   - unknown criteria are refused
 *   - one screener can never read another's verdict
 *   - the queue exposes a COUNT, never a decision
 *   - agreement is computed only where two screeners exist
 *
 * These are the rules the published agreement statistic depends on. If this
 * file passes and the real routes diverge from it, the routes are wrong.
 */
import { DatabaseSync } from 'node:sqlite';
import assert from 'node:assert';

const db = new DatabaseSync(':memory:');
db.exec(`
  CREATE TABLE users (id INTEGER PRIMARY KEY, initials TEXT, is_admin INTEGER DEFAULT 0);
  CREATE TABLE exclusion_screens (
    id TEXT PRIMARY KEY, article_id TEXT NOT NULL, user_id INTEGER NOT NULL,
    verdict TEXT NOT NULL, criteria TEXT NOT NULL DEFAULT '[]',
    foundational INTEGER DEFAULT 0, notes TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP, saved_at DATETIME,
    UNIQUE (article_id, user_id));
`);
db.prepare('INSERT INTO users (id, initials, is_admin) VALUES (?,?,?)').run(1, 'DG', 1);
db.prepare('INSERT INTO users (id, initials, is_admin) VALUES (?,?,?)').run(2, 'SR', 0);

const CRITERIA = ['E1', 'E2', 'E3', 'E4', 'E5'];
const VERDICTS = ['include', 'exclude', 'unsure'];

/** Mirrors POST /api/screening, including its validation order. */
function postScreening(userId, body) {
  const { articleId, verdict, criteria, foundational, notes } = body || {};
  if (!articleId || !VERDICTS.includes(verdict)) {
    return { status: 400, body: { error: 'articleId and a valid verdict are required' } };
  }
  const picked = Array.isArray(criteria) ? criteria : [];
  if (picked.some((c) => !CRITERIA.includes(c))) {
    return { status: 400, body: { error: 'Unknown exclusion criterion' } };
  }
  if (verdict === 'exclude' && picked.length === 0) {
    return { status: 400, body: { error: 'An exclusion needs at least one criterion, so the decision can be audited' } };
  }
  if (verdict !== 'include' && !(notes || '').trim()) {
    return { status: 400, body: { error: 'A short reason is required for anything other than a plain include' } };
  }
  const id = `scr_${articleId}_${userId}`;
  const payload = JSON.stringify(picked);
  const existing = db.prepare('SELECT id FROM exclusion_screens WHERE article_id=? AND user_id=?')
    .get(articleId, userId);
  if (existing) {
    db.prepare(`UPDATE exclusion_screens SET verdict=?, criteria=?, foundational=?, notes=?,
                saved_at=CURRENT_TIMESTAMP WHERE id=?`)
      .run(verdict, payload, foundational ? 1 : 0, notes ?? null, existing.id);
  } else {
    db.prepare(`INSERT INTO exclusion_screens
        (id, article_id, user_id, verdict, criteria, foundational, notes, saved_at)
        VALUES (?,?,?,?,?,?,?,CURRENT_TIMESTAMP)`)
      .run(id, articleId, userId, verdict, payload, foundational ? 1 : 0, notes ?? null);
  }
  return { status: 200, body: { ok: true, id } };
}

/** Mirrors GET /api/screening/queue for a fixed article list. */
function getQueue(userId, articles) {
  const mine = new Map(
    db.prepare('SELECT * FROM exclusion_screens WHERE user_id=?').all(userId)
      .map((r) => [r.article_id, { ...r, criteria: JSON.parse(r.criteria || '[]') }])
  );
  const counts = new Map(
    db.prepare('SELECT article_id, COUNT(*) AS n FROM exclusion_screens GROUP BY article_id')
      .all().map((c) => [c.article_id, c.n])
  );
  return articles.map((a) => {
    const own = mine.get(a.id) || null;
    return {
      id: a.id, citation: a.citation,
      screenedByMe: Boolean(own),
      myVerdict: own ? own.verdict : null,
      myCriteria: own ? own.criteria : [],
      myFoundational: own ? Boolean(own.foundational) : false,
      myNotes: own ? own.notes : null,
      screenerCount: counts.get(a.id) || 0,
    };
  });
}

/** Mirrors GET /api/admin/screening. */
function getAgreement() {
  const all = db.prepare('SELECT * FROM exclusion_screens ORDER BY article_id, user_id').all();
  const byArticle = new Map();
  all.forEach((s) => {
    if (!byArticle.has(s.article_id)) byArticle.set(s.article_id, []);
    byArticle.get(s.article_id).push(s);
  });
  let pairs = 0; let agree = 0; const disagreements = [];
  byArticle.forEach((ss, articleId) => {
    if (ss.length < 2) return;
    for (let i = 0; i < ss.length - 1; i += 1)
      for (let j = i + 1; j < ss.length; j += 1) {
        pairs += 1;
        if (ss[i].verdict === ss[j].verdict) agree += 1;
        else disagreements.push({ articleId, a: ss[i].verdict, b: ss[j].verdict });
      }
  });
  return {
    pairs, rawAgreement: pairs ? agree / pairs : null, disagreements,
    doubleScreened: Array.from(byArticle.values()).filter((v) => v.length >= 2).length,
  };
}

const ARTICLES = [
  { id: 'WMWT6IVS', citation: 'Huizinga, J. (1950). Homo Ludens.' },
  { id: 'ME9ZJJK8', citation: 'Vendor case study of its own product.' },
  { id: 'ZZZZ9999', citation: 'Single-screened source.' },
];

let pass = 0; let total = 0;
const check = (name, fn) => {
  total += 1;
  try { fn(); console.log(`  PASS  ${name}`); pass += 1; }
  catch (e) { console.log(`  FAIL  ${name}\n        ${e.message}`); process.exitCode = 1; }
};

console.log('screening API validation + blindness:\n');

check('exclude with no criterion is refused', () => {
  const r = postScreening(1, { articleId: 'ME9ZJJK8', verdict: 'exclude', criteria: [], notes: 'vendor' });
  assert.strictEqual(r.status, 400);
  assert.match(r.body.error, /at least one criterion/);
});

check('unsure with no reason is refused', () => {
  const r = postScreening(1, { articleId: 'ME9ZJJK8', verdict: 'unsure', criteria: [], notes: '  ' });
  assert.strictEqual(r.status, 400);
  assert.match(r.body.error, /short reason is required/);
});

check('unknown criterion is refused', () => {
  const r = postScreening(1, { articleId: 'ME9ZJJK8', verdict: 'exclude', criteria: ['E9'], notes: 'x' });
  assert.strictEqual(r.status, 400);
  assert.match(r.body.error, /Unknown exclusion criterion/);
});

check('bad verdict is refused', () => {
  assert.strictEqual(postScreening(1, { articleId: 'X', verdict: 'maybe' }).status, 400);
});

check('plain include needs no reason', () => {
  assert.strictEqual(postScreening(1, { articleId: 'WMWT6IVS', verdict: 'include', criteria: [] }).status, 200);
});

check('valid exclusion is accepted and stored with its criteria', () => {
  const r = postScreening(1, {
    articleId: 'ME9ZJJK8', verdict: 'exclude', criteria: ['E1', 'E5'],
    notes: "vendor's own case study of one game",
  });
  assert.strictEqual(r.status, 200);
  const row = getQueue(1, ARTICLES).find((i) => i.id === 'ME9ZJJK8');
  assert.deepStrictEqual(row.myCriteria, ['E1', 'E5']);
});

check('foundational keeps a non-library source in', () => {
  postScreening(2, {
    articleId: 'WMWT6IVS', verdict: 'include', criteria: [], foundational: true,
    notes: 'grounds the framing argument',
  });
  const row = getQueue(2, ARTICLES).find((i) => i.id === 'WMWT6IVS');
  assert.strictEqual(row.myFoundational, true);
  assert.strictEqual(row.myVerdict, 'include');
});

check('BLINDNESS: screener 2 never sees screener 1 verdict', () => {
  postScreening(2, { articleId: 'ME9ZJJK8', verdict: 'include', criteria: [], notes: null });
  const q2 = getQueue(2, ARTICLES).find((i) => i.id === 'ME9ZJJK8');
  assert.strictEqual(q2.myVerdict, 'include', "sees own verdict");
  // screener 1 excluded it; nothing in the payload may reveal that
  const leaked = JSON.stringify(q2).includes('exclude') || JSON.stringify(q2).includes('E1');
  assert.ok(!leaked, 'the other screener verdict or criteria leaked into the queue payload');
});

check('queue exposes a count, not a decision', () => {
  const q = getQueue(2, ARTICLES).find((i) => i.id === 'ME9ZJJK8');
  assert.strictEqual(q.screenerCount, 2);
  assert.deepStrictEqual(
    Object.keys(q).sort(),
    ['citation', 'id', 'myCriteria', 'myFoundational', 'myNotes', 'myVerdict', 'screenedByMe', 'screenerCount']
  );
});

check('re-saving replaces, never duplicates', () => {
  postScreening(1, { articleId: 'ME9ZJJK8', verdict: 'unsure', criteria: ['E1'], notes: 'want a second view' });
  const rows = db.prepare('SELECT COUNT(*) AS n FROM exclusion_screens WHERE article_id=? AND user_id=?')
    .get('ME9ZJJK8', 1);
  assert.strictEqual(rows.n, 1);
});

check('agreement counts only double-screened sources, and spots the split', () => {
  postScreening(1, { articleId: 'ZZZZ9999', verdict: 'include', criteria: [] });
  const a = getAgreement();
  assert.strictEqual(a.doubleScreened, 2, 'WMWT6IVS and ME9ZJJK8');
  assert.strictEqual(a.pairs, 2);
  // WMWT6IVS: include/include agrees. ME9ZJJK8: unsure vs include disagrees.
  assert.strictEqual(a.rawAgreement, 0.5);
  assert.strictEqual(a.disagreements.length, 1);
  assert.strictEqual(a.disagreements[0].articleId, 'ME9ZJJK8');
});

console.log(`\n${pass}/${total} checks passed`);
