# Wordbook deployment SOP — GitHub Actions + Cloudflare Pages
Verified migration: 2026-12-20

## Source of truth and boundaries
- Repository: `mimikux/wordbook`, production branch `main`.
- **The verified current frontend source is GitHub main**, synchronized from the original Cloudflare production site on 2026-12-20 before first CI production release. Historical October GitHub backup was NOT deployed over the newer site.
- Existing Cloudflare Pages Direct Upload project: `tvocab`.
- Production URL **unchanged**: https://tvocab.pages.dev/
- Supabase backend project **unchanged**: `trkzxallyzaaoaexltwy`. Database, authentication, user vocabulary, offline per-user IndexedDB, and backup runs are not deployment inputs.
- Cloudflare Pages is deployed with **GitHub Actions + pinned Wrangler**. Do not use Supabase Edge Functions as Pages deployment relays or rely on the old Cloudflare Connector for routine frontend releases.
- GitHub repository is public: never commit service-role keys, private vocabulary, database dumps, account tokens, backup archives, or personal data. `site-config.js` contains only a public browser publishable key and public Supabase project URL.

## Canonical release workflow
- Workflow: `.github/workflows/cloudflare-pages.yml`.
- Stager: `scripts/stage-wordbook.py`.
- File allowlist / syntax / byte verifier: `scripts/validate-wordbook.py`.
- Read-only regression tests: `scripts/test-wordbook.js` (UTC timestamps, genuine conflict preservation, search behavior).
- Project-scoped GitHub Actions secrets in **THIS repository**: `CLOUDFLARE_API_TOKEN`, `CLOUDFLARE_ACCOUNT_ID`. Verified present on 2026-12-20 without exposing their values.
- The Cloudflare token must have the minimum available account scope with Pages:Edit. Rotate secrets **in GitHub Settings**, never paste values into chat or source control.
- Wrangler is pinned at `4.176.0` in the workflow. Review release dependencies before bumping the version.

## Exact production asset allowlist
The runner stages **only** these 15 public files into `dist/`:
1. `index.html`
2. `app.js`
3. `styles.css`
4. `cloud.js`
5. `sync-policy.js`
6. `site-config.js`
7. `catalog.js`
8. `audio-pack.js`
9. `sw.js`
10. `manifest.webmanifest`
11. `robots.txt`
12. `voice-test.html`
13. `icons/icon-192.png`
14. `icons/icon-512.png`
15. `assets/voice-test.mp3`

The staging allowlist fails closed if assets are missing or unexpected. Docs, scripts, .github/, `supabase/`, `google-translate.gs`, historical backups, and repository metadata are not deployed as public website files. Expand the allowlist only after inspecting an intended production change.

## Normal frontend release
1. Inspect newest `main`, run history, verified production version, and the live website. Before changing code, compare the current live assets against the **prior known GitHub release**. If there is unexpected divergence, **stop and reconcile** with the live site; never overwrite newer live code with a stale GitHub snapshot.
2. Make small, reviewed source changes on a dedicated branch. Preserve Supabase auth, per-user offline cache, PWA paths, sync safeguards, and browser config. Do not write real vocabulary merely for a deployment test.
3. Validate locally: `python3 scripts/stage-wordbook.py . dist`, `node scripts/test-wordbook.js`. The staging script runs JavaScript syntax and asset/feature checks.
4. Push the branch. For migration branch `migration-github-actions-20261220`, the workflow runs Preview without Production. The initial migration preview is documented below. Future non-main branches need to be explicitly added to the workflow's allowed preview-branch policy, or use a reviewed `workflow_dispatch` on an allowed branch; do not loosen the workflow to deploy untrusted external PR code.
5. Merge the reviewed changes to `main` after safe baseline reconciliation. The push runs `Wordbook - Cloudflare Pages (GitHub Actions)`: stage 15 files; static and behavioral tests; check existing repo secrets; deploy unique Preview with `wrangler pages deploy dist --project-name=tvocab --branch=ci-<commit>`; verify each Preview file **byte-for-byte**; deploy Production via `--branch=main`; independently fetch and verify **all 15** files at https://tvocab.pages.dev/.
6. Verify GitHub Actions **completed/success** and each Preview, Preview verification, Production and Production verification step separately. Keep the reported Wrangler deployment URL and release commit. A committed file or queued Action is not a verified release.
7. Ask the user to reopen/refresh the PWA if needed; do not sign out, clear IndexedDB, reset user data or re-create the Pages project. Authenticated end-to-end UI/sync testing must be reported separately from static byte validation.

## Failure and rollback
- Missing/expired repo secrets: GitHub repository `Settings → Secrets and variables → Actions`. Create or rotate `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID` directly there; never reveal them. A token valid for Travel OS does **not** automatically exist in Wordbook repo.
- Preview upload or mismatched Preview asset: stop, inspect the exact failed job and logs; **do not** publish Production. Never fall back to Supabase Edge Function upload or a denied Cloudflare Connector operation.
- A workflow error or timeout is not proof a site was altered; inspect the actual run and deployment URL first, then fix and rerun only the needed operation.
- For a production regression, restore an audited Git commit/snapshot via the **same GitHub Actions workflow**, with a new tested Preview; verify after rollback. Do not roll back Supabase vocabulary.
- Historical pre-migration site sources are available in Git history and original Cloudflare deployments; avoid force-push or rewriting history.
- GitHub Pages' legacy `pages build and deployment` check is **not** the Cloudflare production release. Only the `Wordbook - Cloudflare Pages (GitHub Actions)` workflow controls the original live URL.

## Proven 2026-12-20 migration evidence
- Original GitHub snapshot: `514a0eb773c73a64afb6236447cc3342b571a314` (2026-10-24), a backup, not live production.
- Safely captured original production with `scripts/capture-production.py` on `migration-github-actions-20261220`; both capture runs completed successfully and compared all 15 public files.
- Initial baseline production (immediately before migration): Cloudflare Pages deployment `3af1dab8-13ff-45ba-a72b-2a14b7e09735` (verified earlier). The live asset capture was freshly read for this migration; no stale GitHub source was used.
- Migration Preview + all 15 bytes verified: https://github.com/mimikux/wordbook/actions/runs/50619180567 (including sync/search regression tests).
- GitHub merge release commit: `1558390c201eb948e2b6a2228616ee9baae57d9f`.
- **Verified Production GitHub Actions run**: https://github.com/mimikux/wordbook/actions/runs/50619274305 (completed SUCCESS, all steps).
- Production unique deployment URL reported by Wrangler: https://0b5d8e92.tvocab.pages.dev
- Original domain checked by the runner: https://tvocab.pages.dev/
- Preview + Production checks: **15/15 asset bytes verified** against the exact checked-out main release, with read-only search/sync tests passed. Wrangler reported zero new uploads because every asset was already present in Cloudflare; a new Production deployment was still created.
- No Supabase vocabulary writes or schema changes; authenticated user sign-in and live sync were not exercised as part of CI.
- The full Cloudflare control-plane manifest was **not** independently read via the old Connector; reported deployment and per-file live HTTP byte verification are the verified evidence.

## Migration-only backup workflow
`.github/workflows/capture-production.yml` and `scripts/capture-production.py` preserve the safe initial live-source capture procedure. This is **not** the routine release workflow. No old Supabase upload helper is needed.
