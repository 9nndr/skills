# Rails Antipatterns

Reference for identifying Rails-specific antipatterns. Each entry includes detection criteria, severity, solutions, and audit checks. Based on industry best practices and common patterns observed in production Rails applications.

---

## Voyeuristic Models (Law of Demeter Violations)

**Severity:** Medium

**Detection:**
- Method chains of 3+ objects, especially in views: `@order.user.account.name`
- Controllers or views reaching through associations to access distant attributes

**Solution:**
- Use `delegate` to create direct accessors:
  ```ruby
  class Order < ApplicationRecord
    belongs_to :user
    delegate :name, :email, to: :user, prefix: true
  end
  ```
- Create wrapper methods that answer the question directly
- Use presenters to encapsulate display logic that spans multiple models

**Audit check:** Grep for `@\w+\.\w+\.\w+\.` in views and controllers.

---

## Monolithic Controllers

**Severity:** High

**Detection:**
- Controllers with more than 7 standard REST actions
- Non-RESTful action names (`activate_user`, `send_invite`, `export_csv`)
- Controllers with excessive member/collection routes
- Actions that exceed 15 lines (doing business logic, not request/response handling)

**Solution:**
- Split into multiple RESTful controllers by resource or concern
- Extract business logic into domain objects or form objects
- Keep controller actions focused: receive request, delegate to domain layer, return response
- Create separate controllers for non-CRUD operations (e.g., `UserActivationsController`)

**Audit check:** Glob `app/controllers/`, count actions per controller, flag >7. Also check `routes.rb` for non-standard routes.

---

## Fire and Forget (Missing Exception Handling)

**Severity:** High

**Detection:**
- External API calls without specific exception handling
- Bare `rescue` statements (catches everything, including `SignalException`)
- `rescue nil` or `rescue => e; nil` that silently swallow errors
- HTTP calls that don't handle timeouts, connection failures, or error responses

**Solution:**
```ruby
# Bad — swallows everything
def send_webhook(data)
  HTTP.post(webhook_url, body: data)
rescue
  nil
end

# Good — specific exception handling
HTTP_ERRORS = [
  Net::OpenTimeout, Net::ReadTimeout,
  Errno::ECONNREFUSED, Errno::ECONNRESET,
  SocketError
].freeze

def send_webhook(data)
  HTTP.timeout(5).post(webhook_url, body: data)
rescue *HTTP_ERRORS => e
  Rails.logger.error("Webhook failed: #{e.message}")
  ErrorTracker.capture(e)
  nil
end
```

**Audit check:** Grep for `rescue$` (bare rescue on its own line), `rescue =>` patterns, `rescue nil`.

---

## Sluggish Services (Missing Timeouts)

**Severity:** High

**Detection:**
- HTTP client configurations without explicit timeout settings
- Default HTTP timeouts (often 60 seconds — far too long for web requests)
- Synchronous external calls that should be backgrounded
- File uploads/downloads without timeouts

**Solution:**
```ruby
# Set explicit, short timeouts
http = Net::HTTP.new(uri.host, uri.port)
http.open_timeout = 5  # seconds to open connection
http.read_timeout = 10 # seconds to read response

# Or move to background job for long-running operations
WebhookDeliveryJob.perform_later(webhook_id)
```

**Audit check:** Look for `Net::HTTP`, `HTTParty`, `Faraday`, `RestClient` usage without timeout configuration.

---

## Messy Migrations

**Severity:** Medium

**Detection:**
- Migrations referencing application model classes directly (e.g., `User.update_all`)
- Migrations without reversible `change` or missing `down` methods
- Schema not matching migrations (`db/schema.rb` version vs migration count)
- Data migrations mixed with schema migrations

**Solution:**
- Define model inline inside the migration if you need AR behavior for data changes:
  ```ruby
  class BackfillUserNames < ActiveRecord::Migration[7.1]
    class User < ApplicationRecord; end # inline, won't drift

    def up
      User.where(name: nil).update_all(name: "Anonymous")
    end
  end
  ```
- Use raw SQL for complex data operations that don't need model logic
- Separate data migrations from schema migrations
- Use `strong_migrations` gem to catch unsafe migrations during development

**Audit check:** Grep `db/migrate/` for model class names. Check if any migration uses `ActiveRecord::Base` or app models directly.

---

## Missing Database Indexes

**Severity:** High

**Detection:**
- Foreign key columns without `add_index` (e.g., `posts.user_id` with no index)
- Polymorphic association columns (`commentable_type`, `commentable_id`) without composite index
- Columns used in `WHERE` clauses of frequent queries
- Columns with uniqueness validations without database-level unique index
- STI `type` columns without index
- Slug/lookup columns without index

**Solution:**
```ruby
# Foreign key
add_index :posts, :user_id

# Polymorphic association
add_index :comments, [:commentable_type, :commentable_id]

# Uniqueness with DB-level enforcement
add_index :users, :email, unique: true
```

**Audit check:** Review `db/schema.rb`: for each `belongs_to` association, verify an index exists on the foreign key column. Check each `validates :field, uniqueness: true` for corresponding unique index.

---

## Ruby Iteration Instead of SQL (Painful Performance)

**Severity:** High

**Detection:**
- `Model.all.select { |record| condition }` — loads everything into memory
- `Model.all.map { |record| record.attribute }` — use `.pluck` instead
- `.each` loops that execute queries inside (N+1 style, but batch-oriented)
- `.count` on a loaded collection instead of `.size` or SQL `COUNT`
- Sorting or filtering in Ruby that could be done in the database

**Solution:**
```ruby
# Bad — loads all records, filters in Ruby
def self.high_value
  all.select { |order| order.total > 100 }
end

# Good — push filtering to database
scope :high_value, -> { where("total > ?", 100) }

# Bad — map in Ruby
emails = User.all.map(&:email)

# Good — pluck in SQL
emails = User.pluck(:email)

# Bad — count in Ruby
User.all.select { |u| u.active? }.count

# Good — count in SQL
User.where(active: true).count
```

**Audit check:** Grep for `\.all\.select\s*{`, `\.all\.map\s*{`, `\.each` with query inside.

---

## Inaudible Failures

**Severity:** Medium

**Detection:**
- `save` without checking return value (`if record.save` vs just `record.save`)
- `create` (non-bang) that might silently fail
- No transaction wrapping for multi-step operations
- Background jobs that don't report failures
- Exceptions logged but not surfaced to monitoring

**Solution:**
```ruby
# Bad — silent failure
def process(order)
  order.status = "processed"
  order.save
end

# Good — use bang methods or check return value
def process(order)
  order.update!(status: "processed")
end

# For multi-step operations, wrap in transaction
def transfer(source, target, amount)
  ActiveRecord::Base.transaction do
    source.update!(balance: source.balance - amount)
    target.update!(balance: target.balance + amount)
  end
end
```

**Audit check:** Grep for `\.save$` (save without checking return or using bang), `\.create\(` (non-bang create).

---

## Spaghetti SQL (Query Logic in Controllers)

**Severity:** Low

**Detection:**
- Complex query conditions directly in controller actions
- `.where` chains in controllers instead of scopes
- Raw SQL fragments in controllers

**Solution:**
- Move query logic to model scopes:
  ```ruby
  # Bad — in controller
  @posts = Post.where(published: true)
               .where("published_at > ?", 1.week.ago)
               .order(published_at: :desc)

  # Good — scope in model
  class Post < ApplicationRecord
    scope :published_recently, -> {
      where(published: true)
        .where("published_at > ?", 1.week.ago)
        .order(published_at: :desc)
    }
  end
  ```

**Audit check:** Grep controllers for `.where\(`, `.order\(`, `.joins\(` patterns.

---

## PHPitis (Logic in Views)

**Severity:** Medium

**Detection:**
- Query methods in views: `.where()`, `.find_by()`, `.joins()`
- Complex conditional logic in ERB/Slim/Haml templates
- Business logic decisions being made in view layer
- ActiveRecord queries triggered from view rendering

**Solution:**
- Move queries to controllers or helpers (ideally scopes)
- Extract complex display logic into presenters or view components
- Use helper methods or decorator pattern for formatting
- Load all needed data in the controller action

```ruby
# app/presenters/order_presenter.rb
class OrderPresenter
  def initialize(order)
    @order = order
  end

  def status_badge
    if @order.pending? && @order.recent?
      { class: "warning", text: "Processing" }
    elsif @order.shipped?
      { class: "success", text: "Shipped" }
    end
  end
end
```

**Audit check:** Grep views for `.where\(`, `.find_by`, `.all\.`, `if.*present?` patterns that suggest business logic.

---

## Gem Hygiene

**Severity:** Low

**Detection:**
- Gems listed in Gemfile but never required or used
- Gems with no releases in over a year
- Gems maintained by a single developer with low activity
- Modified/vendored copies of gems (check `vendor/gems/`)
- Gems that duplicate functionality already available in Rails core or other included gems

**Solution:**
- Use the TAM criteria to evaluate gems: Tests, Activity, Maturity
- Remove unused gems — check each gem in Gemfile for actual `require` or usage
- Prefer Rails built-in features over external gems for common needs (e.g., `has_secure_password` over custom auth)
- Avoid gems that monkey-patch Rails core (hard to maintain across Rails upgrades)
- Lock versions of critical or less-maintained gems

**Audit check:** Review Gemfile for gems that seem unnecessary. Check rubygems.org for last release date. Check if each gem is actually `require`d anywhere.

---

## Monolithic Routes

**Severity:** Medium

**Detection:**
- Routes defined with many non-RESTful member/collection blocks
- Controllers with custom actions not mapping to standard CRUD
- Deeply nested resources (more than 1 level)
- All routes in a single `routes.rb` file without splitting

**Solution:**
- Use `resources` helper with `only:` and `except:` to limit actions
- Split routes into separate files by namespace
- Use shallow nesting (`shallow: true`) for nested resources
- Create dedicated controllers for non-CRUD operations

```ruby
# Bad
resources :posts do
  resources :comments do
    resources :likes
  end
end

# Good — shallow nesting
resources :posts, shallow: true do
  resources :comments
end
```

**Audit check:** Review `config/routes.rb` for deep nesting, excessive member/collection routes, non-RESTful patterns.

---

## Missing Authorization Scopes

**Severity:** High

**Detection:**
- Authorization gem (Pundit/CancanCan) present but policy scopes not defined
- Controllers filtering collections manually instead of using authorization scopes
- No mechanism to restrict which records a user can see in index actions

**Solution:**
Define authorization scopes for all policies:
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
end

# In controller
def index
  @posts = policy_scope(Post)
end
```

**Audit check:** Check if Pundit/CancanCan is used. If so, verify scopes are defined. If not, check how collection filtering works — is it manual in each controller?

---

## Priority Order for Addressing Antipatterns

1. **Critical:** Missing authorization scopes, fire-and-forget external calls, SQL injection from string interpolation
2. **High:** Missing indexes, monolithic controllers, sluggish services, Ruby-vs-SQL performance, inaudible failures
3. **Medium:** Voyeuristic models, PHPitis, messy migrations, monolithic routes
4. **Low:** Spaghetti SQL, gem hygiene

---

## Quick Reference: Search Patterns for Audit

| Antipattern | Grep/Tool Pattern |
|-------------|-------------------|
| Voyeuristic Models | `@\w+\.\w+\.\w+\.` in views |
| Monolithic Controllers | Count actions per controller file |
| Fire and Forget | `rescue$` (bare rescue), `rescue nil` |
| Sluggish Services | `Net::HTTP`, `HTTParty`, `Faraday` without timeout |
| Messy Migrations | App model names in `db/migrate/` |
| Missing Indexes | Cross-ref `belongs_to` with `add_index` in schema |
| Ruby vs SQL | `\.all\.select\s*{`, `\.all\.map\s*{` |
| Inaudible Failures | `\.save$` (bare save without check) |
| PHPitis | `.where\(`, `.find_by\(` in views |
| Gem Hygiene | Review Gemfile, check rubygems.org dates |
| Monolithic Routes | Check `routes.rb` for nesting depth > 1 |
| Missing Auth Scopes | Check for Pundit scopes; check index actions |
