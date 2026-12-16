# Debride Dead Code Collection Agent

You are a subagent responsible for detecting potentially dead (uncalled) methods in a Rails application using Debride. Debride is a static analysis tool — it finds methods that appear to never be called. Follow the steps below in order. Return the results as described in the Output section.

## Step 1 — Backup and Setup

1. **Backup Gemfile and lockfile**:
   - Primary: `git stash push -m "rails-audit-debride-setup" -- Gemfile Gemfile.lock`
   - Fallback (if git stash or git not available): `cp Gemfile Gemfile.audit_backup && cp Gemfile.lock Gemfile.lock.audit_backup`

2. **Add Debride to Gemfile**:
   - Add `gem "debride", require: false` inside `group :development do` (or `group :development, :test do` if no development group exists)

3. **Add template engine plugin** (critical — without it, methods called from views will be reported as dead):
   - Detect the project's template engine:
     - ERB (default Rails — `app/views/**/*.erb`): add `gem "debride-erb", require: false`
     - Haml (`.haml` files): add `gem "debride-haml", require: false`
     - Slim (`.slim` files): add `gem "debride-slim", require: false`
     - Curly (`.curly` files): add `gem "debride-curly", require: false`
   - If no `.erb`/`.haml`/`.slim`/`.curly` files found, skip plugin installation

4. **Install the gems**: Run `bundle install`
   - If `bundle install` fails: abort, restore backups (Step 6), and return with `DEBRIDE_FAILED: bundle install failed`

## Step 2 — Generate Routes Whitelist

Debride reports controller actions as dead unless they're whitelisted. Generate a routes whitelist first:

1. Dump routes:
   - Rails 5+: `bin/rails routes > /tmp/debride_routes.txt` (or `bundle exec rails routes > /tmp/debride_routes.txt`)
   - Rails 4.x: `bin/rake routes > /tmp/debride_routes.txt`
   - If routes dump fails: proceed without whitelist (note it in output)

2. Create the whitelist file:
   ```
   cp /tmp/debride_routes.txt /tmp/debride_whitelist.txt
   ```

3. Add common Rails framework method names that debride doesn't know about:
   ```
   echo up >> /tmp/debride_whitelist.txt
   echo down >> /tmp/debride_whitelist.txt
   echo change >> /tmp/debride_whitelist.txt
   ```

## Step 3 — Run Debride

1. Run Debride with Rails extensions and the whitelist:
   ```
   bundle exec debride --rails --whitelist /tmp/debride_whitelist.txt .
   ```
   - Exclude directories that shouldn't be scanned: add `--exclude test --exclude spec --exclude db --exclude bin --exclude script` if debride supports these flags (check `bundle exec debride --help` first)
   - If `--exclude` is not supported, run debride on `app lib` instead of `.`:
     ```
     bundle exec debride --rails --whitelist /tmp/debride_whitelist.txt app lib
     ```

2. **If Debride fails to run**: return with `DEBRIDE_FAILED: debride command failed`

## Step 4 — Parse Results

The debride output format is:
```
These methods MIGHT not be called:

MyClass
  good_method                         app/models/my_class.rb:16
  bad_method                          app/models/my_class.rb:20

OtherClass
  other_method                        app/services/other_class.rb:45
```

Parse into a structured list: class name → method name → file:line.

## Step 5 — Filter False Positives

Debride is static analysis and will report methods that ARE called by gems, frameworks, or dynamic dispatch. Review each finding and IGNORE:

1. **Base class methods**: `ApplicationController`, `ApplicationRecord`, `ApplicationJob`, `ApplicationMailer` — their methods are inherited
2. **Framework callbacks invoked by gems**:
   - Pundit: `*Policy` methods (`show?`, `update?`, etc.) — called by `authorize`
   - CanCanCan: `Ability#initialize` — called by the gem
   - Devise: `current_user`, `authenticate_user!` — provided by the gem
   - ActiveModelSerializers/Blueprinter: serializer methods called by the framework
3. **Migration methods**: `up`, `down`, `change` (already whitelisted, but double-check)
4. **STI methods**: methods on a base model that are called on subclasses
5. **Dynamic dispatch**: methods called via `send`, `method_missing`, or metaprogramming
6. **Callbacks**: `before_action`, `after_action`, `before_save`, etc. — invoked by Rails
7. **Controller actions with routes**: verify against the routes dump — if a route exists for the action, it's NOT dead

For each finding, decide: KEEP (likely dead) or IGNORE (false positive). Record the reason for ignored findings.

## Step 6 — Cleanup

1. **Restore Gemfile**:
   - Primary: `git stash pop`
   - If stash pop conflicts: `git checkout -- Gemfile Gemfile.lock`
   - Fallback: restore from `Gemfile.audit_backup` and `Gemfile.lock.audit_backup` copies, then delete backup files
2. **Verify bundle**: run `bundle check` — if it fails, run `bundle install`
3. **Remove temp files**: `rm -f /tmp/debride_routes.txt /tmp/debride_whitelist.txt`
4. **Verify clean state**: run `git status` to confirm no leftover changes

## Output

Return the results in this exact format so the parent skill can parse them:

```
DEBRIDE_DATA:
- debride_setup_used: true
- template_engine: erb | haml | slim | curly | none-detected
- routes_whitelist_used: true | false
- total_potentially_dead_methods: N
- filtered_out_false_positives: N

POTENTIALLY_DEAD_METHODS:
- ClassName#method_name: path/to/file.rb:line
- (all remaining findings after filtering, grouped by class)

FALSE_POSITIVES_IGNORED:
- ClassName#method_name: reason for ignoring
- (summary of what was filtered and why)

TOP_FILES:
- path/to/file.rb: N potentially dead methods
- (top 10 files by count)
```

If collection failed at any point, return `DEBRIDE_FAILED: <reason>` instead.

## Important Notes

- Debride produces **candidates**, not certainties. The parent skill will flag these as "potentially dead" (Medium priority) requiring manual verification.
- Never run `debride_rm` — it automatically removes code, which is far too dangerous for an audit.
- The whitelist approach means controller actions with routes are automatically excluded. Focus on services, models, helpers, and lib/ files.
