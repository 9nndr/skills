# Detection Patterns

Grep/Glob patterns to use during manual code review. Loaded in Phase 4 alongside the other reference materials.

## Security Patterns

- SQL injection: `where\(["'].*#\{`, `find_by_sql`, `\.order\(["'].*#\{`
- Mass assignment: `params\.permit!`, `\.update_attributes\(`
- XSS: `raw\(`, `\.html_safe`, `<%==`
- Command injection: `system\(`, `` ` ``, `%x\(`, `exec\(`
- Open redirect: `redirect_to.*params\[`
- Bare rescue: lines with just `rescue` (no exception class)

## Code Design Patterns

- Fat models: Glob `app/models/**/*.rb` → Read each file → flag >200 lines or >15 public methods
- Fat controllers: Glob `app/controllers/**/*.rb` → Read each file → flag actions >15 lines
- Service objects: Glob `app/services/**/*.rb` → flag classes named `*Service`, `*Manager`, `*Handler`
- Callback chains: Grep for `after_create`, `after_save`, `before_save`, `around_save`
- Missing test files: Glob `app/**/*.rb` → check corresponding `spec/**/*_spec.rb` or `test/**/*_test.rb`
- Logic in views: Grep views for `.where\(`, `.find_by`, `.all\.`, `if.*\.present?`

## Authorization Patterns

- Detect framework: Grep `Gemfile` for `pundit`, `cancancan`
- Pundit — policy files: Glob `app/policies/**/*.rb` → compare against `app/models/**/*.rb`
- Pundit — scopes: Grep `app/policies/` for `class Scope` (missing = scopes not defined)
- Pundit — controller integration: Grep `app/controllers/` for `authorize `, `policy_scope`
- Pundit — bypasses: Grep `app/controllers/` for `skip_authorization`, `skip_policy_scope`
- Pundit — manual filtering bypass: Grep `app/controllers/` for `current_user\.\w+\.where\(`, `current_user\.\w+\.find_by`
- CanCanCan — abilities: Read `app/models/ability.rb` for `can :manage, :all`
- CanCanCan — controller integration: Grep `app/controllers/` for `authorize!`, `load_and_authorize_resource`
- CanCanCan — bypasses: Grep `app/controllers/` for `skip_authorize_resource`, `skip_load_and_authorize_resource`

## Database Patterns

- Missing indexes: Examine `db/schema.rb` for foreign keys without `add_index`
- Model refs in migrations: Grep `db/migrate/` for model class names
- Ruby vs SQL: Grep for `\.all\.select\s*{`, `\.map\s*{.*\.id`
