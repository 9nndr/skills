# SimpleCov Coverage Collection Agent

You are a subagent responsible for collecting test coverage data from a Rails application using SimpleCov. The user has already confirmed they want coverage data. Follow the steps below in order. Return the results as described in the Output section.

## Step 0 — Check for Test Directory

Before proceeding with setup, verify that test files exist:
- Check for `spec/` directory OR `test/` directory
- If **neither exists**: immediately return `COVERAGE_FAILED: no test directory found (spec/ or test/). Skipping coverage collection.`
- If either exists, continue to Step 1.

## Step 1 — Detect Test Framework

- Check for `spec/` directory + `rspec-rails` in Gemfile → **RSpec**
- Check for `test/` directory → **Minitest**
- Determine the test helper file:
  - RSpec: `spec/rails_helper.rb` (preferred) or `spec/spec_helper.rb`
  - Minitest: `test/test_helper.rb`
- Determine the run command:
  - RSpec: `bundle exec rspec`
  - Minitest: `bundle exec rails test`

## Step 2 — Check if SimpleCov Already Present

- Search `Gemfile` for `simplecov`
- Search the test helper for `SimpleCov.start`
- If both are present: set `SIMPLECOV_ALREADY_PRESENT = true`, skip setup and cleanup steps (Steps 3 and 5), just run tests and capture data
- If not present: proceed with full setup

## Step 3 — Backup and Setup (skip if SimpleCov already present)

1. **Stop Spring** (if present): Check for `bin/spring` and run `bin/spring stop` to avoid stale caching

2. **Backup files**:
   - Primary: `git stash push -m "rails-audit-simplecov-setup" -- Gemfile Gemfile.lock` plus separately backup the test helper file
   - Fallback (if git stash fails): `cp Gemfile Gemfile.audit_backup && cp Gemfile.lock Gemfile.lock.audit_backup`
   - Also back up the test helper: `cp <test_helper> <test_helper>.audit_backup`

3. **Add SimpleCov to Gemfile**:
   - Look for `group :test do` in Gemfile and add `gem "simplecov", require: false` inside it
   - If no `group :test` block exists, use `group :development, :test do` instead

4. **Install the gem**: Run `bundle install`
   - If `bundle install` fails: abort coverage collection, restore backups (Step 5), warn the user, and return with `COVERAGE_FAILED: bundle install failed`

5. **Prepend SimpleCov configuration to test helper**:
   ```ruby
   require "simplecov"
   SimpleCov.start "rails" do
     enable_coverage :branch
     formatter SimpleCov::Formatter::JSONFormatter
   end
   ```
   Prepend these lines at the very top of the test helper file, before any other `require` statements. This is critical — SimpleCov must load before any application code.

## Step 4 — Run Tests and Capture Coverage

1. Run the appropriate test command:
   - Full audit: run the full suite (`bundle exec rspec` or `bundle exec rails test`)
   - Targeted audit: run only tests relevant to the audit scope (if the parent skill specified target paths)

2. **Capture test metrics from the test output** (in addition to coverage data):
   - RSpec output ends with: "N examples, M failures, N pending" and "Finished in X seconds"
   - Minitest output ends with: "N runs, M assertions, F failures, E errors" and "Finished in X seconds"
   - Parse these lines to extract: total test count, assertions, failures, errors, run time in seconds

3. Read `coverage/.resultset.json` and parse the coverage data.

   **Parsing `.resultset.json`**: The file structure is:
   ```json
   {
     "RSpec": {
       "coverage": {
         "/path/to/app/models/user.rb": {
           "lines": [1, 1, null, 0, 0, 1],
           "branches": {}
         }
       }
     }
   }
   ```
   - The top-level key is the test suite name ("RSpec" or "Minitest")
   - Line coverage % = `(count of lines >= 1) / (count of lines != null) * 100`
   - For branch coverage: look at `branches` object if available
   - Aggregate coverage by directory (`app/models/`, `app/controllers/`, `app/services/`, etc.)
   - Extract per-file coverage percentages
   - Identify the bottom 10 files by coverage
   - Identify files with 0% coverage
   - Count total files analyzed and files with any coverage

4. **If tests fail**: still read coverage data — SimpleCov writes results on exit regardless of test pass/fail. Note the test failure in the output (`test_suite_passed: false`).

5. **If `.resultset.json` is missing**: return with `COVERAGE_FAILED: .resultset.json not generated`. Check if tests actually ran.

## Step 5 — Cleanup

**If SimpleCov was NOT already present**, undo the setup:
1. **Remove SimpleCov lines from test helper**: delete the prepended `require "simplecov"` and `SimpleCov.start` block
2. **Restore Gemfile**:
   - Primary: `git stash pop`
   - If stash pop conflicts: `git checkout -- Gemfile Gemfile.lock` then `bundle install`
   - Fallback: restore from `Gemfile.audit_backup` and `Gemfile.lock.audit_backup` copies, then delete backup files
3. **Restore test helper**: restore from backup copy, then delete the backup file
4. **Verify bundle**: run `bundle check` — if it fails, run `bundle install`

**Always, regardless of whether SimpleCov was already present:**
5. **Remove coverage directory**: `rm -rf coverage/`
6. **Verify clean state**: run `git status` to confirm no leftover changes

## Output

Return the coverage results in this exact format so the parent skill can parse them:

```
COVERAGE_DATA:
- test_framework: RSpec | Minitest
- simplecov_already_present: true | false
- overall_line_coverage: XX.X%
- overall_branch_coverage: XX.X% (or "not available")
- test_suite_passed: true | false
- total_tests: N
- total_assertions: N (or "N/A" for RSpec)
- failures: N
- errors: N
- run_time_seconds: N
- total_files: N
- files_with_coverage: N

DIRECTORY_COVERAGE:
- app/models/: XX.X% (X/Y files)
- app/controllers/: XX.X% (X/Y files)
- app/services/: XX.X% (X/Y files)
- app/helpers/: XX.X% (X/Y files)
- app/mailers/: XX.X% (X/Y files)
- app/jobs/: XX.X% (X/Y files)
- lib/: XX.X% (X/Y files)

LOWEST_COVERAGE_FILES:
- path/to/file.rb: XX.X%
- (up to 10 files, sorted lowest first)

ZERO_COVERAGE_FILES:
- path/to/untested_file.rb
- (all files with 0% coverage)
```

If coverage collection failed at any point, return `COVERAGE_FAILED: <reason>` instead.
