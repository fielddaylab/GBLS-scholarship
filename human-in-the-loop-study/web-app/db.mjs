import Database from 'better-sqlite3';
import path from 'path';
import { mkdirSync } from 'fs';
import { DB_PATH, isProduction } from './config.mjs';

const dbPath = DB_PATH;

let db;

export function initializeDatabase() {
  // Ensure the directory holding the database exists (e.g. the data root on
  // a fresh persistent disk) before opening the connection. In production we
  // refuse to fall back to ephemeral storage so a misconfigured/unmounted
  // persistent disk fails loudly instead of silently losing user data.
  const dbDir = path.dirname(dbPath);
  try {
    mkdirSync(dbDir, { recursive: true });
  } catch (error) {
    if ((error.code === 'EACCES' || error.code === 'ENOENT') && isProduction) {
      throw new Error(
        `FATAL: database directory "${dbDir}" is not usable (${error.code}). ` +
        `Refusing to use ephemeral storage in production. ` +
        `Verify the persistent disk is mounted and DATA_DIR points at it.`
      );
    }
    throw error;
  }
  db = new Database(dbPath);
  db.pragma('journal_mode = WAL');

  // Create users table if it doesn't exist
  db.exec(`
    CREATE TABLE IF NOT EXISTS users (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      email TEXT UNIQUE NOT NULL,
      full_name TEXT NOT NULL,
      initials TEXT UNIQUE NOT NULL,
      organizational_affiliation TEXT,
      github_id TEXT UNIQUE,
      google_id TEXT UNIQUE,
      created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
      last_login DATETIME,
      is_active BOOLEAN DEFAULT 1
    );

    CREATE TABLE IF NOT EXISTS sessions (
      id TEXT PRIMARY KEY,
      user_id INTEGER NOT NULL,
      token TEXT UNIQUE NOT NULL,
      created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
      expires_at DATETIME NOT NULL,
      FOREIGN KEY (user_id) REFERENCES users(id)
    );

    CREATE TABLE IF NOT EXISTS article_codings (
      id TEXT PRIMARY KEY,
      article_id TEXT NOT NULL,
      user_id INTEGER NOT NULL,
      codes TEXT NOT NULL,
      rubric_id TEXT,
      rubric_version TEXT,
      had_issues INTEGER DEFAULT 0,
      notes TEXT,
      created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
      FOREIGN KEY (user_id) REFERENCES users(id)
    );

    CREATE TABLE IF NOT EXISTS summary_reviews (
      id TEXT PRIMARY KEY,
      article_id TEXT NOT NULL,
      user_id INTEGER NOT NULL,
      ratings TEXT NOT NULL,
      quality_rating TEXT,
      notes TEXT,
      rubric_id TEXT,
      rubric_version TEXT,
      created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
      FOREIGN KEY (user_id) REFERENCES users(id)
    );

    CREATE TABLE IF NOT EXISTS tool_feedback (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      user_id INTEGER NOT NULL,
      rating INTEGER,
      message TEXT NOT NULL,
      created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
      FOREIGN KEY (user_id) REFERENCES users(id)
    );

    -- Blind double-screening of sources against the published exclusion
    -- criteria (E1-E5). One row per screener per source. Blind by
    -- construction: no endpoint returns another screener's decision for a
    -- source the caller has not yet decided, so agreement is measurable.
    CREATE TABLE IF NOT EXISTS exclusion_screens (
      id TEXT PRIMARY KEY,
      article_id TEXT NOT NULL,
      user_id INTEGER NOT NULL,
      verdict TEXT NOT NULL,              -- 'include' | 'exclude' | 'unsure'
      criteria TEXT NOT NULL DEFAULT '[]',-- JSON array of E1..E5
      foundational INTEGER DEFAULT 0,     -- scope clause: supplies framing grounding
      notes TEXT,
      created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
      saved_at DATETIME,
      UNIQUE (article_id, user_id),
      FOREIGN KEY (user_id) REFERENCES users(id)
    );

    CREATE TABLE IF NOT EXISTS user_article_queue (
      user_id INTEGER NOT NULL,
      article_id TEXT NOT NULL,
      position INTEGER NOT NULL,
      created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
      PRIMARY KEY (user_id, article_id),
      FOREIGN KEY (user_id) REFERENCES users(id)
    );
  `);

  // Run migrations
  runMigrations(db);

  return db;
}

/**
 * Add a column to a table if it does not already exist.
 *
 * Each call is independently guarded so that one failing migration can never
 * prevent later migrations from running (previously a single throw in the
 * shared try/catch silently skipped every subsequent column, e.g. is_archived).
 *
 * NOTE: SQLite's ALTER TABLE ADD COLUMN only accepts a *constant* default.
 * Non-constant defaults like CURRENT_TIMESTAMP are rejected with
 * "Cannot add a column with non-constant default" — add such columns nullable.
 *
 * @param {import('better-sqlite3').Database} database
 * @param {string} table
 * @param {string} column
 * @param {string} definition  Column type + constant default, e.g. "INTEGER DEFAULT 0".
 */
function addColumnIfMissing(database, table, column, definition) {
  try {
    const cols = database.prepare(`PRAGMA table_info(${table})`).all();
    if (cols.some((c) => c.name === column)) return;

    console.log(`[MIGRATION] Adding ${column} column to ${table}`);
    database.exec(`ALTER TABLE ${table} ADD COLUMN ${column} ${definition}`);
  } catch (error) {
    console.error(`[MIGRATION] Failed adding ${table}.${column}:`, error.message);
  }
}

function runMigrations(database) {
  // Each migration is isolated: a failure in one does not block the others.
  addColumnIfMissing(database, 'users', 'github_username', 'TEXT');
  addColumnIfMissing(database, 'users', 'is_admin', 'INTEGER DEFAULT 0');

  // saved_at is nullable because CURRENT_TIMESTAMP is not a valid ADD COLUMN default.
  addColumnIfMissing(database, 'article_codings', 'saved_at', 'DATETIME');
  addColumnIfMissing(database, 'article_codings', 'had_issues', 'INTEGER DEFAULT 0');
  addColumnIfMissing(database, 'article_codings', 'notes', 'TEXT');
  addColumnIfMissing(database, 'article_codings', 'is_archived', 'INTEGER DEFAULT 0');

  addColumnIfMissing(database, 'summary_reviews', 'saved_at', 'DATETIME');
  addColumnIfMissing(database, 'summary_reviews', 'is_archived', 'INTEGER DEFAULT 0');
}

export function getDatabase() {
  if (!db) initializeDatabase();
  return db;
}

// User functions
// Return initials not already used by any user (active or not); appends digits on collision.
export function uniqueInitials(base) {
  const db = getDatabase();
  const taken = (v) => !!db.prepare('SELECT 1 FROM users WHERE initials = ?').get(v);
  let cand = base || 'XX';
  for (let i = 2; taken(cand); i++) cand = `${base || 'XX'}${i}`;
  return cand;
}

export function createUser(email, fullName, initials, organizationalAffiliation = null, githubId = null, googleId = null, githubUsername = null) {
  const db = getDatabase();
  try {
    const stmt = db.prepare(`
      INSERT INTO users (email, full_name, initials, organizational_affiliation, github_id, github_username, google_id, last_login)
      VALUES (?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
    `);
    const result = stmt.run(email, fullName, initials, organizationalAffiliation, githubId, githubUsername, googleId);
    return getUserById(result.lastInsertRowid);
  } catch (error) {
    if (error.message.includes('UNIQUE constraint failed')) {
      console.error('createUser UNIQUE failure:', error.message, 'email:', email);
      throw new Error('Email or initials already registered');
    }
    throw error;
  }
}

export function getUserByEmail(email) {
  const db = getDatabase();
  return db.prepare('SELECT * FROM users WHERE email = ? AND is_active = 1').get(email);
}

export function getUserById(id) {
  const db = getDatabase();
  return db.prepare('SELECT * FROM users WHERE id = ? AND is_active = 1').get(id);
}

export function getUserByGithubId(githubId) {
  const db = getDatabase();
  return db.prepare('SELECT * FROM users WHERE github_id = ? AND is_active = 1').get(githubId);
}

export function getUserByGoogleId(googleId) {
  const db = getDatabase();
  return db.prepare('SELECT * FROM users WHERE google_id = ? AND is_active = 1').get(googleId);
}

export function updateUserLastLogin(userId) {
  const db = getDatabase();
  db.prepare('UPDATE users SET last_login = CURRENT_TIMESTAMP WHERE id = ?').run(userId);
}

export function getUserByInitials(initials) {
  const db = getDatabase();
  return db.prepare('SELECT * FROM users WHERE initials = ? AND is_active = 1').get(initials);
}

export function isInitialsTaken(initials) {
  const db = getDatabase();
  return db.prepare('SELECT COUNT(*) as count FROM users WHERE initials = ?').get(initials).count > 0;
}

// Session functions
export function createSession(userId, token, expiresInHours = 24) {
  const db = getDatabase();
  const sessionId = `sess_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
  const expiresAt = new Date(Date.now() + expiresInHours * 60 * 60 * 1000);
  
  db.prepare(`
    INSERT INTO sessions (id, user_id, token, expires_at)
    VALUES (?, ?, ?, ?)
  `).run(sessionId, userId, token, expiresAt.toISOString());
  
  return sessionId;
}

export function getSession(sessionId) {
  const db = getDatabase();
  const session = db.prepare(`
    SELECT s.*, u.* FROM sessions s
    JOIN users u ON s.user_id = u.id
    WHERE s.id = ? AND s.expires_at > CURRENT_TIMESTAMP
  `).get(sessionId);
  return session;
}

export function deleteSession(sessionId) {
  const db = getDatabase();
  db.prepare('DELETE FROM sessions WHERE id = ?').run(sessionId);
}

export function cleanupExpiredSessions() {
  const db = getDatabase();
  db.prepare('DELETE FROM sessions WHERE expires_at <= CURRENT_TIMESTAMP').run();
}

// Submission functions - Article Codings
export function createOrUpdateArticleCoding(codingId, articleId, userId, codes, rubricId = null, rubricVersion = null, hadIssues = false, notes = null) {
  const db = getDatabase();
  
  console.log('[createOrUpdateArticleCoding] Called with:', { codingId, articleId, userId, codes, hadIssues, notes });
  
  // Check if user already has a coding for this article
  const existing = db.prepare(`
    SELECT id FROM article_codings WHERE user_id = ? AND article_id = ?
  `).get(userId, articleId);
  
  console.log('[createOrUpdateArticleCoding] Existing record:', existing);
  
  if (existing) {
    // Update existing coding
    console.log('[createOrUpdateArticleCoding] Updating existing record');
    const stmt = db.prepare(`
      UPDATE article_codings 
      SET codes = ?, rubric_id = ?, rubric_version = ?, had_issues = ?, notes = ?
      WHERE user_id = ? AND article_id = ?
    `);
    stmt.run(JSON.stringify(codes), rubricId, rubricVersion, hadIssues ? 1 : 0, notes, userId, articleId);
    return { id: existing.id, article_id: articleId, user_id: userId, updated: true };
  } else {
    // Create new coding
    console.log('[createOrUpdateArticleCoding] Creating new record with values:', { codingId, articleId, userId, codes: JSON.stringify(codes), rubricId, rubricVersion, hadIssues: hadIssues ? 1 : 0, notes });
    const stmt = db.prepare(`
      INSERT INTO article_codings (id, article_id, user_id, codes, rubric_id, rubric_version, had_issues, notes)
      VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    `);
    stmt.run(codingId, articleId, userId, JSON.stringify(codes), rubricId, rubricVersion, hadIssues ? 1 : 0, notes);
    console.log('[createOrUpdateArticleCoding] Insert completed');
    return { id: codingId, article_id: articleId, user_id: userId, updated: false };
  }
}

export function createArticleCoding(codingId, articleId, userId, codes, rubricId = null, rubricVersion = null, hadIssues = false, notes = null) {
  const db = getDatabase();
  const stmt = db.prepare(`
    INSERT INTO article_codings (id, article_id, user_id, codes, rubric_id, rubric_version, had_issues, notes)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
  `);
  stmt.run(codingId, articleId, userId, JSON.stringify(codes), rubricId, rubricVersion, hadIssues ? 1 : 0, notes);
  return { id: codingId, article_id: articleId, user_id: userId };
}

export function getArticleCodings() {
  const db = getDatabase();
  try {
    const rows = db.prepare(`
      SELECT ac.*, u.initials
      FROM article_codings ac
      LEFT JOIN users u ON ac.user_id = u.id
      WHERE COALESCE(ac.is_archived, 0) = 0
      ORDER BY ac.created_at DESC
    `).all();
    return rows.map(row => ({
      id: row.id,
      articleId: row.article_id,
      userId: row.user_id,
      usercode: row.initials,
      codes: JSON.parse(row.codes),
      rubricId: row.rubric_id,
      rubricVersion: row.rubric_version,
      hadIssues: row.had_issues,
      notes: row.notes,
      timestamp: row.created_at,
      savedAt: row.created_at
    }));
  } catch (e) {
    // Fall back if is_archived column doesn't exist
    const rows = db.prepare(`
      SELECT ac.*, u.initials
      FROM article_codings ac
      LEFT JOIN users u ON ac.user_id = u.id
      ORDER BY ac.created_at DESC
    `).all();
    return rows.map(row => ({
      id: row.id,
      articleId: row.article_id,
      userId: row.user_id,
      usercode: row.initials,
      codes: JSON.parse(row.codes),
      rubricId: row.rubric_id,
      rubricVersion: row.rubric_version,
      hadIssues: row.had_issues,
      notes: row.notes,
      timestamp: row.created_at,
      savedAt: row.created_at
    }));
  }
}

export function getArticleCodingsByArticle(articleId) {
  const db = getDatabase();
  try {
    const rows = db.prepare(`
      SELECT ac.*, u.initials
      FROM article_codings ac
      LEFT JOIN users u ON ac.user_id = u.id
      WHERE ac.article_id = ? AND COALESCE(ac.is_archived, 0) = 0
      ORDER BY ac.created_at DESC
    `).all(articleId);
    return rows.map(row => ({
      id: row.id,
      articleId: row.article_id,
      userId: row.user_id,
      usercode: row.initials,
      codes: JSON.parse(row.codes),
      rubricId: row.rubric_id,
      rubricVersion: row.rubric_version,
      timestamp: row.created_at
    }));
  } catch (e) {
    // Fall back if is_archived column doesn't exist
    const rows = db.prepare(`
      SELECT ac.*, u.initials
      FROM article_codings ac
      LEFT JOIN users u ON ac.user_id = u.id
      WHERE ac.article_id = ?
      ORDER BY ac.created_at DESC
    `).all(articleId);
    return rows.map(row => ({
      id: row.id,
      articleId: row.article_id,
      userId: row.user_id,
      usercode: row.initials,
      codes: JSON.parse(row.codes),
      rubricId: row.rubric_id,
      rubricVersion: row.rubric_version,
      timestamp: row.created_at
    }));
  }
}

// Submission functions - Summary Reviews
export function createOrUpdateSummaryReview(reviewId, articleId, userId, ratings, qualityRating = null, notes = null, rubricId = null, rubricVersion = null) {
  const db = getDatabase();
  
  // Check if user already has a review for this article
  const existing = db.prepare(`
    SELECT id FROM summary_reviews WHERE user_id = ? AND article_id = ?
  `).get(userId, articleId);
  
  if (existing) {
    // Update existing review
    const stmt = db.prepare(`
      UPDATE summary_reviews 
      SET ratings = ?, quality_rating = ?, notes = ?, rubric_id = ?, rubric_version = ?
      WHERE user_id = ? AND article_id = ?
    `);
    stmt.run(JSON.stringify(ratings), qualityRating, notes, rubricId, rubricVersion, userId, articleId);
    return { id: existing.id, article_id: articleId, user_id: userId, updated: true };
  } else {
    // Create new review
    const stmt = db.prepare(`
      INSERT INTO summary_reviews (id, article_id, user_id, ratings, quality_rating, notes, rubric_id, rubric_version)
      VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    `);
    stmt.run(reviewId, articleId, userId, JSON.stringify(ratings), qualityRating, notes, rubricId, rubricVersion);
    return { id: reviewId, article_id: articleId, user_id: userId, updated: false };
  }
}

export function createSummaryReview(reviewId, articleId, userId, ratings, qualityRating = null, notes = null, rubricId = null, rubricVersion = null) {
  const db = getDatabase();
  const stmt = db.prepare(`
    INSERT INTO summary_reviews (id, article_id, user_id, ratings, quality_rating, notes, rubric_id, rubric_version)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
  `);
  stmt.run(reviewId, articleId, userId, JSON.stringify(ratings), qualityRating, notes, rubricId, rubricVersion);
  return { id: reviewId, article_id: articleId, user_id: userId };
}

export function getSummaryReviews() {
  const db = getDatabase();
  try {
    const rows = db.prepare(`
      SELECT sr.*, u.initials
      FROM summary_reviews sr
      LEFT JOIN users u ON sr.user_id = u.id
      WHERE COALESCE(sr.is_archived, 0) = 0
      ORDER BY sr.created_at DESC
    `).all();
    return rows.map(row => ({
      id: row.id,
      articleId: row.article_id,
      userId: row.user_id,
      userInitials: row.initials,
      ratings: JSON.parse(row.ratings),
      qualityRating: row.quality_rating,
      notes: row.notes,
      rubricId: row.rubric_id,
      rubricVersion: row.rubric_version,
      timestamp: row.created_at
    }));
  } catch (e) {
    // Fall back if is_archived column doesn't exist
    const rows = db.prepare(`
      SELECT sr.*, u.initials
      FROM summary_reviews sr
      LEFT JOIN users u ON sr.user_id = u.id
      ORDER BY sr.created_at DESC
    `).all();
    return rows.map(row => ({
      id: row.id,
      articleId: row.article_id,
      userId: row.user_id,
      userInitials: row.initials,
      ratings: JSON.parse(row.ratings),
      qualityRating: row.quality_rating,
      notes: row.notes,
      rubricId: row.rubric_id,
      rubricVersion: row.rubric_version,
      timestamp: row.created_at
    }));
  }
}

export function getSummaryReviewsByArticle(articleId) {
  const db = getDatabase();
  try {
    const rows = db.prepare(`
      SELECT sr.*, u.initials
      FROM summary_reviews sr
      LEFT JOIN users u ON sr.user_id = u.id
      WHERE sr.article_id = ? AND COALESCE(sr.is_archived, 0) = 0
      ORDER BY sr.created_at DESC
    `).all(articleId);
    return rows.map(row => ({
      id: row.id,
      articleId: row.article_id,
      userId: row.user_id,
      userInitials: row.initials,
      ratings: JSON.parse(row.ratings),
      qualityRating: row.quality_rating,
      notes: row.notes,
      rubricId: row.rubric_id,
      rubricVersion: row.rubric_version,
      timestamp: row.created_at
    }));
  } catch (e) {
    // Fall back if is_archived column doesn't exist
    const rows = db.prepare(`
      SELECT sr.*, u.initials
      FROM summary_reviews sr
      LEFT JOIN users u ON sr.user_id = u.id
      WHERE sr.article_id = ?
      ORDER BY sr.created_at DESC
    `).all(articleId);
    return rows.map(row => ({
      id: row.id,
      articleId: row.article_id,
      userId: row.user_id,
      userInitials: row.initials,
      ratings: JSON.parse(row.ratings),
      qualityRating: row.quality_rating,
      notes: row.notes,
      rubricId: row.rubric_id,
      rubricVersion: row.rubric_version,
      timestamp: row.created_at
    }));
  }
}

export function getUserSummaryReview(userId, articleId) {
  const db = getDatabase();
  try {
    const row = db.prepare(`
      SELECT sr.*, u.initials
      FROM summary_reviews sr
      LEFT JOIN users u ON sr.user_id = u.id
      WHERE sr.user_id = ? AND sr.article_id = ? AND COALESCE(sr.is_archived, 0) = 0
      ORDER BY sr.created_at DESC
      LIMIT 1
    `).get(userId, articleId);
    if (!row) return null;
    return {
      id: row.id,
      articleId: row.article_id,
      userId: row.user_id,
      userInitials: row.initials,
      ratings: JSON.parse(row.ratings),
      qualityRating: row.quality_rating,
      notes: row.notes,
      rubricId: row.rubric_id,
      rubricVersion: row.rubric_version,
      timestamp: row.created_at
    };
  } catch (e) {
    // Fall back if is_archived column doesn't exist
    const row = db.prepare(`
      SELECT sr.*, u.initials
      FROM summary_reviews sr
      LEFT JOIN users u ON sr.user_id = u.id
      WHERE sr.user_id = ? AND sr.article_id = ?
      ORDER BY sr.created_at DESC
      LIMIT 1
    `).get(userId, articleId);
    
    if (!row) return null;
    
    return {
      id: row.id,
      articleId: row.article_id,
      userId: row.user_id,
      userInitials: row.initials,
      ratings: JSON.parse(row.ratings),
      qualityRating: row.quality_rating,
      notes: row.notes,
      rubricId: row.rubric_id,
      rubricVersion: row.rubric_version,
      timestamp: row.created_at
    };
  }
}

export function getUserArticleCoding(userId, articleId) {
  const db = getDatabase();
  try {
    const row = db.prepare(`
      SELECT ac.*, u.initials
      FROM article_codings ac
      LEFT JOIN users u ON ac.user_id = u.id
      WHERE ac.user_id = ? AND ac.article_id = ? AND COALESCE(ac.is_archived, 0) = 0
      ORDER BY ac.created_at DESC
      LIMIT 1
    `).get(userId, articleId);
    
    if (!row) return null;
    
    return {
      id: row.id,
      articleId: row.article_id,
      userId: row.user_id,
      userInitials: row.initials,
      codes: JSON.parse(row.codes),
      hadIssues: row.had_issues === 1,
      notes: row.notes,
      rubricId: row.rubric_id,
      rubricVersion: row.rubric_version,
      timestamp: row.created_at
    };
  } catch (e) {
    // Fall back if is_archived column doesn't exist
    const row = db.prepare(`
      SELECT ac.*, u.initials
      FROM article_codings ac
      LEFT JOIN users u ON ac.user_id = u.id
      WHERE ac.user_id = ? AND ac.article_id = ?
      ORDER BY ac.created_at DESC
      LIMIT 1
    `).get(userId, articleId);
    
    if (!row) return null;
    
    return {
      id: row.id,
      articleId: row.article_id,
      userId: row.user_id,
      userInitials: row.initials,
      codes: JSON.parse(row.codes),
      hadIssues: row.had_issues === 1,
      notes: row.notes,
      rubricId: row.rubric_id,
      rubricVersion: row.rubric_version,
      timestamp: row.created_at
    };
  }
}

/* ------------------------------------------------------------------ *
 * Exclusion screening (blind double-screening against E1-E5)
 * ------------------------------------------------------------------ */

/**
 * Record or replace one screener's verdict on one source.
 *
 * verdict: 'include' | 'exclude' | 'unsure'
 * criteria: array of criterion ids ('E1'..'E5'); required when excluding.
 * foundational: 1 when the screener judges the source supplies conceptual or
 *   evidentiary grounding for the review's framing argument. This is the scope
 *   clause that keeps Homo Ludens and Nguyen (2019) in a review about
 *   libraries, and it is recorded separately from the verdict so the two can be
 *   analysed apart.
 */
export function saveExclusionScreen(id, articleId, userId, verdict, criteria, foundational, notes) {
  const database = getDatabase();
  const payload = JSON.stringify(Array.isArray(criteria) ? criteria : []);
  const existing = database
    .prepare('SELECT id FROM exclusion_screens WHERE article_id = ? AND user_id = ?')
    .get(articleId, userId);

  if (existing) {
    database
      .prepare(
        `UPDATE exclusion_screens
            SET verdict = ?, criteria = ?, foundational = ?, notes = ?,
                saved_at = CURRENT_TIMESTAMP
          WHERE id = ?`
      )
      .run(verdict, payload, foundational ? 1 : 0, notes ?? null, existing.id);
    return existing.id;
  }

  database
    .prepare(
      `INSERT INTO exclusion_screens
         (id, article_id, user_id, verdict, criteria, foundational, notes, saved_at)
       VALUES (?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)`
    )
    .run(id, articleId, userId, verdict, payload, foundational ? 1 : 0, notes ?? null);
  return id;
}

/** This screener's own decisions. Never another screener's. */
export function getExclusionScreensByUser(userId) {
  return getDatabase()
    .prepare('SELECT * FROM exclusion_screens WHERE user_id = ? ORDER BY saved_at DESC')
    .all(userId)
    .map((row) => ({ ...row, criteria: JSON.parse(row.criteria || '[]') }));
}

/** One screener's decision on one source, for resuming a part-done pass. */
export function getExclusionScreen(articleId, userId) {
  const row = getDatabase()
    .prepare('SELECT * FROM exclusion_screens WHERE article_id = ? AND user_id = ?')
    .get(articleId, userId);
  return row ? { ...row, criteria: JSON.parse(row.criteria || '[]') } : null;
}

/**
 * Per-source screening counts, with NO verdicts attached.
 *
 * Deliberately returns only how many people have screened each source, so the
 * UI can show progress and still stay blind: revealing verdicts here would
 * destroy the independence the agreement statistic depends on.
 */
export function getExclusionScreenCounts() {
  return getDatabase()
    .prepare('SELECT article_id, COUNT(*) AS n FROM exclusion_screens GROUP BY article_id')
    .all();
}

/** Admin only: every screen, for computing agreement once a pass is complete. */
export function getAllExclusionScreens() {
  return getDatabase()
    .prepare(
      `SELECT s.*, u.initials, u.full_name
         FROM exclusion_screens s
         JOIN users u ON u.id = s.user_id
        ORDER BY s.article_id, s.user_id`
    )
    .all()
    .map((row) => ({ ...row, criteria: JSON.parse(row.criteria || '[]') }));
}
