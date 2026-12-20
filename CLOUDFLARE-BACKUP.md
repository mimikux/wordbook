# Wordbook Cloudflare backup history — archived

> **Historical record only.** As of 2026-12-20, the authoritative Wordbook frontend source is GitHub `mimikux/wordbook` `main`, with **GitHub Actions + Wrangler** publishing to the unchanged Cloudflare Pages `tvocab` project.

**For all current and future changes, read [DEPLOYMENT.md](DEPLOYMENT.md).** Do not follow this document's old Cloudflare-first / GitHub-backup update process or use Supabase as a frontend release relay.

## Original 2026-10-24 backup
- At that time GitHub was a backup, not a live deployment source.
- Historical Cloudflare deployment: `fbf8ffa3-eeca-4dc5-b422-ae0a8b0cece4` (2026-10-21).
- Fifteen deployed assets were synchronized to the then-current GitHub `main` snapshot.
- Pre-synchronization history is preserved in `backup/pre-cloudflare-sync-20261024`.

## 2026-12-20 successful migration
- The **newer current production assets**, including the latest global search and safe synchronization fixes, were fetched and fully checked by GitHub Actions before updating the repository. Historical GitHub files did not overwrite the live website.
- Migration preview and production release succeeded on the existing `tvocab` project with 15/15 asset byte verification.
- Verified production workflow run: https://github.com/mimikux/wordbook/actions/runs/50619274305
- New authoritative deployment instructions: [DEPLOYMENT.md](DEPLOYMENT.md).
- Personal vocabulary, authentication, database, backups and per-user IndexedDB data remain in Supabase and users' browsers, **not** in the public GitHub source.
