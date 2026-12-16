# Security Vulnerability Checklist

Reference for identifying common security vulnerabilities in Rails applications. Each entry includes detection patterns, severity, and recommended fixes. This checklist aligns with Brakeman's warning categories and should be used alongside automated Brakeman scanning.

---

## SQL Injection

**Severity:** Critical

**Detection patterns:**
- String interpolation in query methods: `where("name = '#{params[:name]}'")`
- `find_by_sql` with user input
- `order()`, `reorder()`, `select()`, `group()` with interpolated strings
- `connection.execute()` with user-supplied SQL

**Safe alternatives:**
```ruby
# Bad
User.where("name = '#{params[:name]}'")

# Good — parameterized query
User.where("name = ?", params[:name])

# Good — hash conditions
User.where(name: params[:name])

# For ORDER BY — use whitelist
ALLOWED_SORTS = %w[name created_at].freeze
sort = ALLOWED_SORTS.include?(params[:sort]) ? params[:sort] : "created_at"
User.order(sort)
```

**Audit check:** Grep for `where\(["'].*#\{`, `find_by_sql`, `.order\(["'].*#\{`

**Brakeman warning types:** `SQL`, `SQL Injection`

---

## Mass Assignment

**Severity:** Critical

**Detection patterns:**
- `params.permit!` (permits everything)
- Missing strong parameters in controllers
- `update_attributes(params)` without `require`/`permit`
- Direct assignment from params in models

**Safe alternatives:**
```ruby
# Bad
def user_params
  params.require(:user).permit!
end

# Good
def user_params
  params.require(:user).permit(:name, :email, :phone)
end
```

**Audit check:** Grep for `params\.permit!`, `update_attributes\(params`

**Brakeman warning types:** `Mass Assignment`, `Unpermitted Parameters`

---

## Cross-Site Scripting (XSS)

**Severity:** High

**Detection patterns:**
- `raw()` helper in views
- `.html_safe` called on user-supplied strings
- `<%==` (unescaped ERB output)
- `content_tag` with unescaped content
- `render inline:` with user input

**Safe alternatives:**
```erb
<!-- Bad -->
<%= raw @user.bio %>
<%= @user.bio.html_safe %>

<!-- Good — auto-escaped by ERB -->
<%= @user.bio %>

<!-- If HTML is truly needed, use sanitize with allowlist -->
<%= sanitize @user.bio, tags: %w[strong em a] %>
```

**Audit check:** Grep views for `raw\(`, `\.html_safe`, `<%==`

**Brakeman warning types:** `Cross-Site Scripting`, `XSS`

---

## Command Injection

**Severity:** Critical

**Detection patterns:**
- `system()` with user input
- Backtick execution (`` `command #{input}` ``) with user input
- `exec()` with user input
- `%x()` with user input
- `Open3` or `Process.spawn` with interpolated input
- `IO.popen` with user-supplied arguments

**Safe alternatives:**
```ruby
# Bad
system("convert #{params[:file]} output.png")

# Good — array form (avoids shell interpretation)
system("convert", params[:file], "output.png")

# Better — validate input first
validated = File.basename(params[:file])
system("convert", validated, "output.png")
```

**Audit check:** Grep for `system\(`, backtick patterns, `exec\(`, `%x\(`, `popen`

**Brakeman warning types:** `Command Injection`

---

## Path Traversal

**Severity:** High

**Detection patterns:**
- `send_file()` with user-supplied paths
- `File.read()` with user-controlled filenames
- `render file:` with user input
- File upload paths built from user input

**Safe alternatives:**
```ruby
# Bad
send_file params[:file]

# Good — use whitelisted basename
filename = File.basename(params[:file])
send_file Rails.root.join("uploads", filename)
```

**Audit check:** Grep for `send_file.*params`, `File\.read.*params`, `render file:`

**Brakeman warning types:** `File Access`, `Path Traversal`

---

## Insecure Direct Object Reference (IDOR)

**Severity:** High

**Detection patterns:**
- `Model.find(params[:id])` without authorization scope
- No ownership check after loading a record
- No policy scope when listing collections

**Safe alternatives:**
```ruby
# Bad — any authenticated user can access any document
def show
  @document = Document.find(params[:id])
end

# Good — scoped to current user
def show
  @document = current_user.documents.find(params[:id])
end

# Better — use authorization framework (Pundit, CanCanCan)
def show
  @document = authorize Document.find(params[:id])
end
```

**Audit check:** Look for controllers using direct `find(params[:id])` without scoping or authorization.

**Brakeman warning types:** Not directly detected — requires manual review.

---

## Authorization Framework Audit

**Severity:** Varies (see findings below)

Authorization frameworks (Pundit, CanCanCan) control *who can do what* — distinct from authentication which controls *who you are*. A misconfigured authorization framework silently allows unauthorized access.

### Detection

First, determine which framework (if any) is in use:
- Check `Gemfile` for `pundit` or `cancancan`
- If neither: check if authorization is done manually (`current_user.posts.find(params[:id])` in controllers)
- If neither AND no manual authorization: **Critical** — every authenticated user can access every record

### Pundit Audit

1. **Policy coverage:**
   - Glob `app/policies/` and compare against models exposed via controllers
   - Each model with a controller should have a corresponding policy in `app/policies/`
   - Missing policies → Medium

2. **Policy scopes:**
   - Grep `app/policies/` for `class Scope` — every policy should define a Scope class
   - Scopes filter collections so `index` actions only show records the user can see
   - Missing scopes → **High** — collections are unfiltered in index actions
   - Read each `Scope#resolve` method — `scope.all` without conditions means everyone sees everything

3. **Controller integration:**
   - `authorize` should appear in actions that access individual records (`show`, `edit`, `update`, `destroy`)
   - `policy_scope` should appear in `index` actions to filter collections
   - Grep for manual filtering: `current_user\.\w+\.where\(`, `current_user\.\w+\.find_by` — these bypass `policy_scope`
   - Manual filtering instead of `policy_scope` → **High** (code duplication + security vulnerability)

4. **Bypass detection:**
   - `skip_authorization` — skips `authorize` check on an action
   - `skip_policy_scope` — skips `policy_scope` on an action
   - Each occurrence must be intentional and documented → **High** if unexplained

### CanCanCan Audit

1. **Ability definition:**
   - Read `app/models/ability.rb` — this is the central authorization file
   - Missing or empty → **High**
   - `can :manage, :all` → **Critical** — every user, including unauthenticated, has full system access
   - `can :manage, Model` without role/user conditions → **High**
   - Verify role-based conditions exist if the app has role distinctions (admin, manager, user)

2. **Controller integration:**
   - `authorize!` — explicit permission check on specific actions
   - `load_and_authorize_resource` — preferred pattern, loads the resource and checks authorization automatically
   - Controllers with neither → **High**

3. **Bypass detection:**
   - `skip_authorize_resource` — skips `authorize_resource`
   - `skip_load_and_authorize_resource` — skips both loading and authorization
   - Each skip must be intentional → **High** if unexplained

### Cross-reference with Routes

- Read `config/routes.rb` for namespaced routes (e.g., `namespace :admin`, `namespace :api`)
- Verify each namespace has corresponding authorization rules
- Admin namespace without admin-specific authorization → **High**

### Safe Patterns

**Pundit:**
```ruby
# app/policies/post_policy.rb
class PostPolicy < ApplicationPolicy
  class Scope < Scope
    def resolve
      if user.admin?
        scope.all
      else
        scope.where(user: user).or(scope.where(published: true))
      end
    end
  end

  def show?
    record.user == user || record.published? || user.admin?
  end
end

# In controller
def index
  @posts = policy_scope(Post)  # uses PostPolicy::Scope#resolve
end

def show
  @post = authorize Post.find(params[:id])  # uses PostPolicy#show?
end
```

**CanCanCan:**
```ruby
# app/models/ability.rb
class Ability
  include CanCan::Ability

  def initialize(user)
    user ||= User.new  # guest user

    if user.admin?
      can :manage, :all
    elsif user.persisted?
      can :read, Post, published: true
      can :manage, Post, user_id: user.id
    else
      can :read, Post, published: true
    end
  end
end
```

---

## Missing Authentication

**Severity:** Critical

**Detection patterns:**
- Controllers with no `before_action :authenticate_user!` (or equivalent)
- Individual actions missing authentication checks
- API endpoints without token/auth validation
- Admin namespaces accessible without authentication

**Safe alternatives:**
```ruby
# Ensure all controllers that need auth have it
class AdminController < ApplicationController
  before_action :authenticate_user!
  before_action :require_admin!
end
```

**Audit check:** Glob controllers, check for missing `before_action :authenticate` in non-public controllers. Pay special attention to API controllers.

**Brakeman warning types:** `Authentication`, `Missing Authentication`

---

## Sensitive Data Exposure

**Severity:** High

**Detection patterns:**
- Logging passwords, tokens, or PII
- Exposing full objects in JSON responses (instead of serialized views)
- Secrets in source code (API keys, credentials)
- `.env` files committed to repository
- `config/credentials.yml.enc` not used for secrets
- Debug mode enabled in production

**Safe alternatives:**
```ruby
# Bad — exposes all user attributes
render json: @user

# Good — explicit serialization
render json: { id: @user.id, name: @user.name }

# Use Rails credentials for secrets
Rails.application.credentials.stripe[:secret_key]
```

**Audit check:** Check for `.env` in git, hardcoded keys, `render json:` without serialization, `consider_all_requests_local = true` in production config.

**Brakeman warning types:** `File Access` (config files), `Unscoped Find`

---

## Weak Cryptography

**Severity:** High

**Detection patterns:**
- MD5 or SHA1 used for password hashing
- Custom encryption implementations
- Hardcoded encryption keys
- Using `bcrypt` with insufficient cost factor

**Safe alternatives:**
```ruby
# Use bcrypt via has_secure_password (built into Rails)
class User < ApplicationRecord
  has_secure_password
end

# For general encryption, use ActiveSupport::MessageEncryptor
crypt = ActiveSupport::MessageEncryptor.new(key)
encrypted = crypt.encrypt_and_sign("secret data")
```

**Audit check:** Grep for `MD5`, `SHA1`, `Digest::`, `OpenSSL::` in non-library code.

**Brakeman warning types:** `Weak Hash`, `Insufficient Key Length`

---

## Session Security

**Severity:** Medium

**Detection patterns:**
- Missing `secure: true` on session cookies (HTTPS only)
- Missing `httponly: true` (prevents JS cookie access)
- Missing `same_site: :lax` or `:strict`
- Long session timeouts
- Storing objects (not just IDs) in session

**Safe configuration:**
```ruby
# config/initializers/session_store.rb
Rails.application.config.session_store :cookie_store,
  key: '_app_session',
  secure: Rails.env.production?,
  httponly: true,
  same_site: :lax,
  expire_after: 2.weeks
```

**Audit check:** Check `session_store.rb` for cookie flags, Grep for `session\[.*\] =` to check what's stored.

---

## CSRF Protection

**Severity:** High

**Detection patterns:**
- `skip_before_action :verify_authenticity_token` anywhere
- `protect_from_forgery with: :null_session` missing in `ApplicationController`
- API controllers that don't use token-based auth
- Manual `<form>` tags without CSRF tokens

**Safe configuration:**
```ruby
class ApplicationController < ActionController::Base
  protect_from_forgery with: :exception
end
```

**Audit check:** Grep for `skip_before_action.*verify_authenticity_token`, `<form` in views (should use `form_with`/`form_for` instead).

**Brakeman warning types:** `CSRF`, `Cross-Site Request Forgery`

---

## Redirect Security

**Severity:** Medium

**Detection patterns:**
- `redirect_to params[:return_to]` without validation
- `redirect_to request.referer` without checking domain
- User-controllable redirect destinations

**Safe alternatives:**
```ruby
# Bad — open redirect
redirect_to params[:return_to]

# Good — validate the redirect path
def safe_redirect_path(path)
  return root_path unless path
  uri = URI.parse(path)
  uri.host.blank? ? path : root_path
rescue URI::InvalidURIError
  root_path
end

redirect_to safe_redirect_path(params[:return_to])
```

**Audit check:** Grep for `redirect_to.*params`, `redirect_to.*request\.`

**Brakeman warning types:** `Redirect`, `Unvalidated Redirect`

---

## Content Security Policy (CSP)

**Severity:** High

**Detection patterns:**
- No `config/initializers/content_security_policy.rb` file
- CSP not set up at all
- CSP with `script-src 'unsafe-inline'` or overly permissive directives
- `nonce` not used for inline scripts

**Recommendation:**
Use Rails' built-in CSP support:
```ruby
# config/initializers/content_security_policy.rb
Rails.application.config.content_security_policy do |policy|
  policy.default_src :self, :https
  policy.font_src    :self, :https, :data
  policy.img_src     :self, :https, :data
  policy.object_src  :none
  policy.script_src  :self, :https
  policy.style_src   :self, :https
end
```

**Audit check:** Check for `content_security_policy.rb` existence. Check response headers for `Content-Security-Policy` on a running instance.

---

## Environment Variables in Repository

**Severity:** High

**Detection patterns:**
- `.env`, `.env.production`, `.env.staging` files tracked by git
- `master.key` or credentials files committed
- API keys, secrets, or tokens in committed configuration files

**Recommendation:**
- Add `.env*` to `.gitignore`
- Use Rails credentials (`rails credentials:edit`) for secrets
- Use environment variables set at the infrastructure level
- Rotate any keys that were exposed in the repository

**Audit check (use exact commands — avoid false positives):**

IMPORTANT: `git ls-files <path>` always exits 0 regardless of match — do NOT chain with `&&`/`||` to decide if a file is tracked.

Use these correct commands:
1. **Is the file gitignored?** `git check-ignore -v config/master.key` — exit 0 = ignored (safe), exit 1 = not ignored (potentially tracked)
2. **Is the file tracked?** `git ls-files --error-unmatch config/master.key` — exit 0 = tracked, exit 1 = not tracked
3. **Was it ever committed?** `git log --all -- config/master.key` — empty output = never committed (safe), any output = exists in history (Critical)

Check these specific files: `config/master.key`, `.env`, `.env.production`, `.env.staging`, `*.pem`, `*.p12`, `credentials.json`, `service-account.json`. Also check Gitleaks output for secrets in source files.

---

## Audit Checklist Summary

Use this checklist during manual code review:

### Authentication
- [ ] All non-public controllers have `before_action :authenticate_*`
- [ ] API endpoints use token-based authentication
- [ ] Admin areas require elevated privileges

### Authorization
- [ ] Authorization framework detected and configured (Pundit / CanCanCan / manual)
- [ ] If Pundit: every model with a controller has a corresponding policy
- [ ] If Pundit: every policy defines a `Scope` class (not missing scopes)
- [ ] If Pundit: `authorize` used in individual-record actions, `policy_scope` in collection actions
- [ ] If Pundit: no `skip_authorization` / `skip_policy_scope` without documented justification
- [ ] If Pundit: no manual collection filtering bypassing `policy_scope`
- [ ] If CanCanCan: `ability.rb` exists and has role-based conditions
- [ ] If CanCanCan: no `can :manage, :all` without admin restriction
- [ ] If CanCanCan: `authorize!` or `load_and_authorize_resource` used in controllers
- [ ] Admin/elevated-privilege namespaces covered by authorization rules
- [ ] Direct object references validated (no IDOR)

### Input Validation
- [ ] Strong parameters used in all controllers (no `permit!`)
- [ ] SQL queries use parameterized form (no string interpolation)

### Output Encoding
- [ ] Views use auto-escaping (no `raw`/`html_safe` on user input)
- [ ] CSP header configured
- [ ] JSON responses use explicit serialization

### Configuration
- [ ] Secrets in Rails credentials, not files
- [ ] CSRF protection enabled
- [ ] Session cookies use secure/httpOnly/same_site flags
- [ ] Force SSL in production

### Dependencies
- [ ] bundle-audit shows no known vulnerabilities
- [ ] Brakeman reports no high-confidence warnings
- [ ] Gitleaks shows no secrets in git history
