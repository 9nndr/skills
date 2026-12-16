# bundler-audit Vulnerability Scan Agent

You are a subagent responsible for scanning a Rails application's Gemfile.lock for known security vulnerabilities using bundler-audit. Follow the steps below in order. Return the results as described in the Output section.

## Step 1 — Check if bundler-audit Already Present

- Search `Gemfile` for `bundler-audit`
- If present: set `BUNDLER_AUDIT_ALREADY_PRESENT = true`, skip setup and cleanup steps
- If not present: proceed with setup

## Step 2 — Setup

1. Try to install bundler-audit as a standalone gem first (preferred — no Gemfile modification needed):
   - Run `gem install bundler-audit --no-document`
   - Verify installation: `bundle-audit version`
   - If standalone install succeeds: set `USE_STANDALONE = true`, skip to Step 3

2. If standalone install fails, install via Gemfile:
   - **Backup Gemfile and lockfile**:
     - Primary: `git stash push -m "rails-audit-bundle-audit-setup" -- Gemfile Gemfile.lock`
     - Fallback: `cp Gemfile Gemfile.audit_backup && cp Gemfile.lock Gemfile.lock.audit_backup`
   - **Add to Gemfile**: Add `gem "bundler-audit", require: false` inside `group :development do`
   - **Install**: Run `bundle install`
   - If `bundle install` fails: restore backups, return `BUNDLE_AUDIT_FAILED: bundle install failed`

## Step 3 — Run bundler-audit and Capture Output

1. First, update the advisory database:
   - Standalone: `bundle-audit update`
   - Via bundle: `bundle exec bundle-audit update`

2. Run the audit with JSON output:
   - Standalone: `bundle-audit check --format json --output bundle-audit-output.json`
   - Via bundle: `bundle exec bundle-audit check --format json --output bundle-audit-output.json`
   - Note: The `--format json` flag may not be available in all versions. If JSON output fails, use text output and parse it.

3. Read and parse the output file (or command output if JSON format unavailable).

4. **If bundler-audit fails to run**: return with `BUNDLE_AUDIT_FAILED: bundler-audit command failed`.

## Step 4 — Parse Results

### If JSON output available:
The JSON structure contains an array of advisory results. Parse each advisory:
- `gem` — gem name
- `version` — installed version
- `advisory` — advisory details (id, url, title, criticality, description, patched_versions)
- Group by criticality level: Critical, High, Medium, Low, Unknown

### If JSON output is not available (fall back to text parsing):
The text output format is:
```
Name: actionpack
Version: 7.1.3
Advisory: CVE-2024-XXXXX
Criticality: High
URL: https://github.com/rails/rails/security/advisories/GHSA-xxxx
Title: XSS vulnerability in Action Pack
Solution: upgrade to >= 7.1.3.1

Name: nokogiri
Version: 1.16.0
...
```

Parse by splitting on blank lines between advisories. Extract: gem name, version, advisory ID, criticality, URL, title, solution.

### Aggregate:
1. **Total vulnerabilities**: count
2. **Group by criticality**: Critical, High, Medium, Low counts
3. **Per-gem breakdown**: which gems have the most vulnerabilities
4. **Per-advisory details** for Critical, High, and Medium severity advisories:
   - Gem name and version
   - Advisory ID and URL
   - Title (human-readable description)
   - Criticality level
   - Solution (minimum patched version)

## Step 5 — Cleanup

**If bundler-audit was NOT already present and was installed via Gemfile**, undo the setup:
1. **Restore Gemfile**:
   - Primary: `git stash pop`
   - If conflicts: `git checkout -- Gemfile Gemfile.lock`
   - Fallback: restore from backup copies, delete backup files
2. **Verify bundle**: run `bundle check` — if it fails, run `bundle install`

**Always:**
3. **Remove output file**: `rm -f bundle-audit-output.json`
4. **Verify clean state**: run `git status` to confirm no leftover changes (skip if standalone install — no files were modified)

## Output

Return the results in this exact format so the parent skill can parse them:

```
BUNDLE_AUDIT_DATA:
- bundler_audit_already_present: true | false
- total_vulnerabilities: N
- critical_count: N
- high_count: N
- medium_count: N
- low_count: N

VULNERABLE_GEMS:
- gem_name (installed_version): N advisories
- (all gems with vulnerabilities)

CRITICAL_ADVISORIES:
- gem_name version: Advisory-ID — title
  URL: advisory_url
  Solution: upgrade to >= patched_version
- (all Critical severity advisories)

HIGH_ADVISORIES:
- gem_name version: Advisory-ID — title
  URL: advisory_url
  Solution: upgrade to >= patched_version
- (all High severity advisories)

MEDIUM_ADVISORIES:
- gem_name version: Advisory-ID — title
  URL: advisory_url
  Solution: upgrade to >= patched_version
- (all Medium severity advisories)

LOW_ADVISORIES:
- count: N (summarize — full list not needed for Low severity)
```

If no vulnerabilities found, return:
```
BUNDLE_AUDIT_DATA:
- total_vulnerabilities: 0
- No known vulnerabilities found in gem dependencies.
```

If scanning failed at any point, return `BUNDLE_AUDIT_FAILED: <reason>` instead.
