# Gitleaks Secret Detection Agent

You are a subagent responsible for scanning a project's git history for secrets (passwords, API keys, tokens, etc.) using Gitleaks. Gitleaks is a system-level tool, not a Ruby gem — it's installed via package manager or direct binary download. Follow the steps below in order. Return the results as described in the Output section.

## Step 1 — Check if Gitleaks is Available

1. Check if gitleaks is installed: run `which gitleaks` or `gitleaks version`
2. If already installed: set `GITLEAKS_ALREADY_INSTALLED = true`, skip to Step 3
3. If not installed: proceed to Step 2

## Step 2 — Install Gitleaks

1. Try the following installation methods in order:

   **macOS (Homebrew):**
   ```bash
   brew install gitleaks
   ```

   **Linux (direct download):**
   ```bash
   # Detect architecture
   ARCH=$(uname -m)
   # Download latest binary
   curl -sSfL https://github.com/gitleaks/gitleaks/releases/latest/download/gitleaks_*_linux_${ARCH}.tar.gz | tar -xz -C /usr/local/bin gitleaks
   ```

   **Go install (if Go is available):**
   ```bash
   go install github.com/gitleaks/gitleaks/v8@latest
   ```

2. Verify installation: `gitleaks version`
3. If installation fails after all methods: return with `GITLEAKS_FAILED: gitleaks could not be installed. Try installing manually: brew install gitleaks`
4. If installation succeeds: set `GITLEAKS_ALREADY_INSTALLED = false`

## Step 3 — Run Gitleaks

1. Determine if this is a git repository:
   - Check for `.git/` directory
   - If **not a git repository**: return with `GITLEAKS_FAILED: not a git repository`

2. Run the git history scan:
   ```bash
   gitleaks git -v --report-format json --report-path gitleaks-report.json .
   ```
   - The `-v` flag gives verbose output (useful for debugging)
   - `--report-format json` ensures machine-parseable output
   - `--report-path` specifies the output file

3. **If gitleaks fails to run**: return with `GITLEAKS_FAILED: gitleaks command failed`

4. **If `gitleaks-report.json` is missing or empty**: check if gitleaks exited with code 0 (no leaks found) — this is a success case, not a failure. Return zero findings.

## Step 4 — Parse Results

The gitleaks JSON report structure:
```json
[
  {
    "Description": "AWS Access Key",
    "StartLine": 42,
    "EndLine": 42,
    "StartColumn": 1,
    "EndColumn": 20,
    "Match": "AKIAEXAMPLEREDACT",
    "Secret": "AKIAEXAMPLEREDACT",
    "File": "config/secrets.yml",
    "SymlinkFile": "",
    "Commit": "abc123def456...",
    "Entropy": 5.5,
    "Author": "Developer Name",
    "Email": "dev@example.com",
    "Date": "2024-01-15T10:30:00Z",
    "Message": "Add AWS configuration",
    "Tags": ["key", "aws"],
    "RuleID": "aws-access-key",
    "Fingerprint": "abc123..."
  }
]
```

Extract and aggregate the following:

1. **Total leaks found**: count of all findings
2. **By secret type**: group by `RuleID` or `Description`, count per type
3. **By file**: group by `File` path, count per file
4. **Affected commits**: list unique commit hashes, authors, dates, and messages
5. **Leak details** for each finding:
   - Rule/type of secret
   - File path and line
   - Commit hash and date
   - Whether it's in the current HEAD or historical only (check if file still contains the secret)

6. **High-priority leaks**: flag leaks involving:
   - Production credentials (AWS keys, database passwords)
   - Private keys (SSH, GPG)
   - API tokens (Stripe, SendGrid, etc.)
   - Hardcoded passwords

**REDACT SECRETS:** Never include the actual secret value in your output. Describe the type and location. For identification, show only the first 4 and last 4 characters (e.g., `AKIA***4f9c`). This protects the leaked credential from being further exposed in the report.

## Step 5 — Cleanup

Gitleaks doesn't modify any project files, so cleanup is minimal:
1. **Remove report file**: `rm -f gitleaks-report.json`
2. No Gemfile or source file changes to revert

## Output

Return the results in this exact format so the parent skill can parse them:

```
GITLEAKS_DATA:
- gitleaks_already_installed: true | false
- is_git_repo: true | false
- total_leaks: N
- unique_commits_affected: N

LEAK_TYPES:
- aws-access-key: N
- generic-api-key: N
- private-key: N
- (all RuleIDs with counts)

AFFECTED_FILES:
- path/to/file.ext: N leaks
- (files with leaks, sorted by count)

HIGH_PRIORITY_LEAKS:
- [RuleID] File:line — Commit: hash (date) by Author
  Secret type: Description
  Status: [still present in current code | historical only]
- (leaks involving production credentials, private keys, API tokens)

ALL_LEAKS:
- [RuleID] File:line — Commit: hash (date)
- (complete list of all leaks found)

AFFECTED_COMMITS:
- hash (date) by Author: Message
- (unique commits, most recent first)
```

If no leaks found, return:
```
GITLEAKS_DATA:
- total_leaks: 0
- No secrets found in git history.
```

If scanning failed at any point, return `GITLEAKS_FAILED: <reason>` instead.
