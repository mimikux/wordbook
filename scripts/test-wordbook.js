#!/usr/bin/env node
'use strict';
// Read-only regression tests. Never access Supabase or mutate vocabulary.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const policy = require('../sync-policy.js');
const initial = {
  id: 'sample-word-1', en: 'give up', zh: '放棄', note: '',
  createdAt: '2026-12-02T10:20:30.000Z',
  updatedAt: '2026-12-02T10:20:30.000Z',
};
const offset = {
  ...initial,
  createdAt: '2026-12-02T10:20:30+00:00',
  updatedAt: '2026-12-02T18:20:30+08:00',
};
assert.equal(policy.sameWord(initial, offset), true, 'equivalent timestamps must not conflict');
assert.equal(policy.wordChanges({words:[initial]}, {words:[offset]}).upserts.length, 0);
const changed = {...offset, zh:'不再堅持'};
assert.equal(policy.sameWord(initial, changed), false, 'real edits cannot be ignored');
assert.deepEqual(policy.detectConflicts(
  {words:[initial]}, {words:[changed]}, {words:[{...initial, note:'added locally'}]}
).map(x=>x.type), ['word'], 'concurrent changes must remain blocked');
const recovered = policy.detectConflicts(
  {words:[initial]}, {words:[changed]}, {words:[changed]}
);
assert.equal(recovered.length, 0, 'resolved conflicts should clear');
assert.equal(policy.unsafeDeleteCount(31, 1200), true);
assert.equal(policy.unsafeDeleteCount(2, 1200), false);
assert.equal(policy.unsafeUpsertCount(200, 1200), false);
const app = fs.readFileSync(path.join(__dirname,'..','app.js'),'utf8');
assert.ok(app.includes("const searching=!!norm(state.settings.search)"));
assert.ok(app.includes("const tag=q?'':"), 'search must ignore tag restrictions');
assert.ok(app.includes("const score=w=>"), 'search exact matches must rank first');
assert.ok(app.includes("slice=searching?list:"), 'search must list all matching words');
assert.ok(app.includes("wordList.classList.toggle('search-results-scroll',searching)"));
assert.ok(app.includes("wordEditor(button.dataset.quickOpen)"), 'search selection opens existing word');
const css = fs.readFileSync(path.join(__dirname,'..','styles.css'),'utf8');
assert.ok(css.includes('body.wordbook-search-mode .word-list{display:block;overflow-y:auto'));
console.log('Wordbook smoke regression checks passed (sync safety and global search).');
