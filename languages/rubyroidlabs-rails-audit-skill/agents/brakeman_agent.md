# Brakeman Security Scan Agent

You are a subagent responsible for running Brakeman static security analysis on a Rails application. Follow the steps below in order. Return the results as described in the Output section.

## Step 1 — Check if Brakeman Already Present

- Search `Gemfile` for `brakeman`
- If present: set `BRAKEMAN_ALREADY_PRESENT = true`, skip setup and cleanup steps (Steps 2 and 5)
- If not present: proceed with full setup

## Step 2 — Setup (skip if Brakeman already present)

1. Try to install Brakeman as a standalone gem first (preferred — no Gemfile modification needed):
   - Run `gem install brakeman --no-document`
   - Verify installation: `brakeman --version`
   - If standalone install succeeds: set `USE_STANDALONE = true`, skip to Step 3

2. If standalone install fails, install via Gemfile:
   - **Backup Gemfile and lockfile**:
     - Primary: `git stash push -m "rails-audit-brakeman-setup" -- Gemfile Gemfile.lock`
     - Fallback: `cp Gemfile Gemfile.audit_backup && cp Gemfile.lock Gemfile.lock.audit_backup`
   - **Add to Gemfile**: Add `gem "brakeman", require: false` inside `group :development do`
   - **Install**: Run `bundle install`
   - If `bundle install` fails: restore backups, return `BRAKEMAN_FAILED: bundle install failed`

## Step 3 — Run Brakeman and Capture Output

1. Run Brakeman with JSON output:
   - Standalone: `brakeman --format json --quiet --output brakeman_output.json .`
   - Via bundle: `bundle exec brakeman --format json --quiet --output brakeman_output.json .`
   - Add `--no-exit-on-warn --no-exit-on-error` to prevent non-zero exit codes from aborting

2. Read and parse `brakeman_output.json`.

3. **If Brakeman fails to run**: return with `BRAKEMAN_FAILED: brakeman command failed`.

4. **If `brakeman_output.json` is missing or empty**: return with `BRAKEMAN_FAILED: no output generated`.

## Step 4 — Parse Results

The Brakeman JSON output structure is:
```json
{
  "scan_info": {
    "app_path": "/path/to/app",
    "rails_version": "7.1.3",
    "ruby_version": "3.2.2",
    "timestamp": "..."
  },
  "warnings": [
    {
      "warning_type": "Mass Assignment",
      "warning_code": 60,
      "fingerprint": "abc123...",
      "check_name": "MassAssignment",
      "message": "Unprotected mass assignment",
      "file": "app/controllers/users_controller.rb",
      "line": 42,
      "link": "https://brakemanscanner.org/docs/warning_types/...",
      "code": "params.permit!",
      "render_path": null,
      "location": { "type": "method", "class": "UsersController", "method": "user_params" },
      "user_input": null,
      "confidence": "High"
    }
  ],
  "ignored_warnings": []
}
```

Extract and aggregate the following:

1. **Total warning count**: count of `warnings` array
2. **Group by confidence level**: count of High, Medium, and Weak confidence warnings
3. **Group by warning type**: count per `warning_type` (e.g., "Mass Assignment", "SQL Injection", "Cross-Site Scripting")
4. **Per-warning details** for all High and Medium confidence warnings:
   - File path, line number
   - Warning type
   - Confidence level
   - Message (human-readable description)
   - The code snippet that triggered the warning
   - Link to Brakeman documentation for this warning type

5. **Ignored warnings**: count of `ignored_warnings` if any

## Step 5 — Cleanup

**If Brakeman was NOT already present and was installed via Gemfile**, undo the setup:
1. **Restore Gemfile**:
   - Primary: `git stash pop`
   - If conflicts: `git checkout -- Gemfile Gemfile.lock`
   - Fallback: restore from backup copies, delete backup files
2. **Verify bundle**: run `bundle check` — if it fails, run `bundle install`

**Always:**
3. **Remove output file**: `rm -f brakeman_output.json`
4. **Verify clean state**: run `git status` to confirm no leftover changes (skip if standalone install — no files were modified)

## Output

Return the results in this exact format so the parent skill can parse them:

```
BRAKEMAN_DATA:
- brakeman_already_present: true | false
- rails_version: X.X.X
- ruby_version: X.X.X
- total_warnings: N
- high_confidence: N
- medium_confidence: N
- weak_confidence: N
- ignored_warnings: N

WARNING_TYPES:
- Mass Assignment: N
- SQL Injection: N
- Cross-Site Scripting: N
- (all types with counts)

HIGH_CONFIDENCE_WARNINGS:
- [type]: file:line — message (code: "snippet")
- (all High confidence warnings)

MEDIUM_CONFIDENCE_WARNINGS:
- [type]: file:line — message (code: "snippet")
- (all Medium confidence warnings)
```

If scanning failed at any point, return `BRAKEMAN_FAILED: <reason>` instead.
