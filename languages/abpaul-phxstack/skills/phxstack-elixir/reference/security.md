# Elixir/Phoenix Security Reference

Quick reference for security patterns in Elixir/Phoenix.

## Iron Laws — Never Violate These

1. **VALIDATE AT BOUNDARIES** — Never trust client input. All data through changesets
2. **NEVER INTERPOLATE USER INPUT** — Use Ecto's `^` operator, never string interpolation
3. **NO String.to_atom WITH USER INPUT** — Atom exhaustion DoS. Use `to_existing_atom/1`
4. **AUTHORIZE EVERYWHERE** — Check in contexts AND re-validate in LiveView events
5. **ESCAPE BY DEFAULT** — Never use `raw/1` with untrusted content
6. **SECRETS NEVER IN CODE** — All secrets in `runtime.exs` from env vars
7. **LIVEVIEW EVENT PARAMS ARE UNTRUSTED** — Users can alter forms, hooks, and every `phx-value-*` in DevTools. Validate and authorize against server-side state before acting

# Authentication Patterns Reference

## phx.gen.auth (Recommended)

```bash
# Generate with Argon2 (recommended over bcrypt)
mix phx.gen.auth Accounts User users --hashing-lib argon2
```

## Timing-Safe Authentication

```elixir
def authenticate(email, password) do
  user = Repo.get_by(User, email: email)

  cond do
    user && Argon2.verify_pass(password, user.hashed_password) ->
      {:ok, user}

    user ->
      # Wrong password - but don't reveal user exists
      {:error, :invalid_credentials}

    true ->
      # No user - timing attack prevention
      Argon2.no_user_verify()
      {:error, :invalid_credentials}
    end
end
```

## Session Configuration

```elixir
# endpoint.ex
plug Plug.Session,
  store: :cookie,
  key: "_my_app_key",
  signing_salt: "RANDOM_SALT",
  http_only: true,
  secure: true,  # HTTPS only
  same_site: "Lax"  # Or "Strict" for more protection
```

## MFA with NimbleTOTP

```elixir
# Generate secret
secret = NimbleTOTP.secret()

# Generate QR code URI
uri = NimbleTOTP.otpauth_uri("MyApp:#{user.email}", secret, issuer: "MyApp")

# Validate code (with replay protection)
NimbleTOTP.valid?(secret, code, since: user.last_totp_at)
```

## Secrets Management

### Runtime Configuration

```elixir
# config/runtime.exs
if config_env() == :prod do
  database_url =
    System.get_env("DATABASE_URL") ||
      raise "DATABASE_URL is required"

  secret_key_base =
    System.get_env("SECRET_KEY_BASE") ||
      raise "SECRET_KEY_BASE is required (run: mix phx.gen.secret)"

  config :my_app, MyApp.Repo,
    url: database_url,
    ssl: true,
    ssl_opts: [verify: :verify_peer]

  config :my_app, MyAppWeb.Endpoint,
    secret_key_base: secret_key_base
end
```

### Sensitive Data Redaction

```elixir
defmodule MyApp.Accounts.User do
  schema "users" do
    field :email, :string
    field :hashed_password, :string, redact: true
    field :password, :string, virtual: true, redact: true
  end
end

# Filter in logs
config :phoenix, :filter_parameters, [
  "password",
  "secret",
  "token",
  "api_key",
  "credit_card"
]

# Derive for Inspect
@derive {Inspect, except: [:password_hash, :api_key]}
```

---

# Authorization Patterns Reference

## Bodyguard (Recommended)

```elixir
# In context module
defmodule MyApp.Blog do
  @behaviour Bodyguard.Policy

  # Policy callbacks
  def authorize(:view_post, _user, %Post{published: true}), do: :ok
  def authorize(:view_post, %User{id: id}, %Post{user_id: id}), do: :ok
  def authorize(:update_post, %User{id: id}, %Post{user_id: id}), do: :ok
  def authorize(:delete_post, %User{role: :admin}, _post), do: :ok
  def authorize(_, _, _), do: {:error, :unauthorized}

  # Usage in context functions
  def update_post(user, post, attrs) do
    with :ok <- Bodyguard.permit(__MODULE__, :update_post, user, post) do
      post
      |> Post.changeset(attrs)
      |> Repo.update()
    end
  end
end
```

## Scope-Based Queries

```elixir
# Ensure users only see their own data
def list_posts(%Scope{user: user}) do
  from(p in Post, where: p.user_id == ^user.id)
  |> Repo.all()
end
```

## LiveView Authorization

```elixir
# on_mount hook for authentication
def on_mount(:require_authenticated, _params, session, socket) do
  case session["user_token"] do
    nil ->
      {:halt, socket |> put_flash(:error, "Login required") |> redirect(to: ~p"/login")}
    token ->
      user = Accounts.get_user_by_session_token(token)
      {:cont, assign(socket, :current_user, user)}
  end
end

# RE-AUTHORIZE IN EVERY EVENT HANDLER
def handle_event("delete", %{"id" => id}, socket) do
  post = Blog.get_post!(id)

  # Don't trust that mount authorized this action!
  with :ok <- Bodyguard.permit(Blog, :delete_post, socket.assigns.current_user, post) do
    Blog.delete_post(post)
    {:noreply, stream_delete(socket, :posts, post)}
  else
    _ -> {:noreply, put_flash(socket, :error, "Unauthorized")}
  end
end
```

## Anti-patterns

```elixir
# ❌ Authorization only in mount (socket state can be stale)
def mount(_params, _session, socket) do
  if authorized?(socket.assigns.user), do: {:ok, socket}
end
# User then calls handle_event without re-checking!

# ✅ Re-authorize in every event handler
def handle_event("action", params, socket) do
  with :ok <- authorize(socket.assigns.current_user, :action, resource) do
    # ... perform action
  end
end
```

---

# Input Validation Patterns Reference

## Ecto Changesets (Primary Defense)

```elixir
def registration_changeset(user, attrs) do
  user
  |> cast(attrs, [:email, :username, :password])
  |> validate_required([:email, :username, :password])
  |> validate_format(:email, ~r/^[^\s]+@[^\s]+\.[^\s]+$/)
  |> validate_length(:username, min: 3, max: 30)
  |> validate_format(:username, ~r/^[a-zA-Z0-9_]+$/)
  |> validate_exclusion(:username, @reserved_usernames)
  |> validate_length(:password, min: 12, max: 72)
  |> unique_constraint(:email)
  |> unique_constraint(:username)
  |> hash_password()
end
```

## File Upload Validation

```elixir
@max_file_size 10_000_000
@allowed_extensions ~w(.jpg .jpeg .png .gif .pdf)
@magic_bytes %{
  ".jpg" => <<0xFF, 0xD8, 0xFF>>,
  ".png" => <<0x89, 0x50, 0x4E, 0x47>>,
  ".gif" => <<0x47, 0x49, 0x46>>,
  ".pdf" => <<0x25, 0x50, 0x44, 0x46>>
}

def validate_upload(%Plug.Upload{} = upload) do
  with :ok <- validate_extension(upload.filename),
       :ok <- validate_file_size(upload.path),
       :ok <- validate_magic_bytes(upload.path, upload.filename),
       {:ok, safe_name} <- sanitize_filename(upload.filename) do
    {:ok, %{original_name: upload.filename, safe_name: safe_name}}
  end
end

defp sanitize_filename(filename) do
  # Generate random filename to prevent path traversal
  ext = Path.extname(filename) |> String.downcase()
  {:ok, "#{Ecto.UUID.generate()}#{ext}"}
end
```

## Path Traversal Prevention

```elixir
def safe_path(base_dir, user_path) do
  case Path.safe_relative(user_path, base_dir) do
    {:ok, safe_path} -> {:ok, Path.join(base_dir, safe_path)}
    :error -> {:error, :path_traversal}
  end
end
```

## SQL Injection Prevention

```elixir
# ✅ SAFE: Parameterized queries
from(u in User, where: u.name == ^user_input)

# ✅ SAFE: Fragment with placeholders
from(u in User, where: fragment("lower(?) = lower(?)", u.email, ^email))

# ❌ VULNERABLE: String interpolation
from(u in User, where: fragment("name = '#{user_input}'"))

# ❌ VULNERABLE: Raw SQL
Repo.query("SELECT * FROM users WHERE name = '#{user_input}'")
```

## XSS Prevention

### Template Escaping

```elixir
# ✅ SAFE: Auto-escaped
<%= @user_content %>

# ❌ VULNERABLE: Raw output
<%= raw @user_content %>
```

### HTML Sanitization

```elixir
# For user-generated HTML (comments, posts)
defmodule MyApp.ContentScrubber do
  require HtmlSanitizeEx.Scrubber.Meta
  alias HtmlSanitizeEx.Scrubber.Meta

  Meta.remove_cdata_sections_before_scrub()
  Meta.strip_comments()

  # Allow safe tags only
  for tag <- ~w(p br strong em ul ol li h1 h2 h3 blockquote code pre) do
    Meta.allow_tag_with_these_attributes(tag, [])
  end

  # Allow links with safe protocols only
  Meta.allow_tag_with_uri_attributes("a", ["href"], ["https", "mailto"])

  Meta.strip_everything_not_covered()
end

# Usage
HtmlSanitizeEx.Scrubber.scrub(user_html, MyApp.ContentScrubber)
```

## Anti-patterns

```elixir
# ❌ String.to_atom with user input
String.to_atom(user_input)  # Atom table exhaustion!

# ✅ Use existing atoms
String.to_existing_atom(user_input)

# ❌ User-provided filenames directly
File.write(user_filename, content)  # Path traversal!

# ❌ :erlang.binary_to_term with untrusted data
:erlang.binary_to_term(user_input)  # Code execution!
```

---

# OAuth Account Linking Patterns

## Security Considerations

1. **Email verification** - Only link if OAuth provider verified the email
2. **Encrypt tokens** - Use Cloak or similar for tokens at rest
3. **GDPR consent** - May need explicit consent for new accounts
4. **Token scope** - Request minimal scopes needed
5. **Refresh token rotation** - Implement rotation if provider supports it

# Rate Limiting Patterns

## Composite Key Strategy

Rate limit on multiple dimensions to prevent abuse while allowing legitimate use:

```elixir
defmodule MyApp.RateLimit do
  @moduledoc """
  Rate limiting with composite keys for different abuse scenarios.
  """

  # Magic link: limit by IP AND email hash (prevent enumeration)
  def check_magic_link(ip, email) do
    email_hash = :crypto.hash(:sha256, email) |> Base.encode16()

    with :ok <- check("magic_link:ip:#{ip}", 10, :timer.minutes(15)),
         :ok <- check("magic_link:email:#{email_hash}", 3, :timer.hours(1)) do
      :ok
    end
  end

  # API: limit by user AND global IP
  def check_api(user_id, ip) do
    with :ok <- check("api:user:#{user_id}", 100, :timer.minutes(1)),
         :ok <- check("api:ip:#{ip}", 1000, :timer.minutes(1)) do
      :ok
    end
  end

  # AI tokens: separate call limit from token limit
  def check_ai_generation(user_id, estimated_tokens) do
    with :ok <- check("ai:calls:#{user_id}", 50, :timer.hours(1)),
         :ok <- check_tokens("ai:tokens:#{user_id}", estimated_tokens, 100_000, :timer.hours(24)) do
      :ok
    end
  end

  defp check(key, limit, window) do
    case Hammer.check_rate(key, window, limit) do
      {:allow, _count} -> :ok
      {:deny, retry_after} -> {:error, {:rate_limited, retry_after}}
    end
  end

  defp check_tokens(key, tokens, limit, window) do
    case Hammer.check_rate_inc(key, window, limit, tokens) do
      {:allow, _count} -> :ok
      {:deny, retry_after} -> {:error, {:token_limit, retry_after}}
    end
  end
end
```

## Strategies by Use Case

| Use case | Key strategy |
|----------|--------------|
| Authentication | Account and IP |
| Public API | API key and IP |
| Expensive actions | Account, IP, and resource |

Return an explicit failure with `Retry-After`; use a shared distributed store when requests span nodes.
# Security Headers Reference

## Content Security Policy

```elixir
# In endpoint.ex or plug
plug :put_secure_headers

defp put_secure_headers(conn, _opts) do
  nonce = :crypto.strong_rand_bytes(16) |> Base.encode64()

  conn
  |> assign(:csp_nonce, nonce)
  |> put_resp_header("content-security-policy", """
    default-src 'self';
    script-src 'self' 'nonce-#{nonce}';
    style-src 'self' 'nonce-#{nonce}';
    img-src 'self' data:;
    connect-src 'self' wss:;
    frame-ancestors 'self';
  """)
end
```

## CSRF Protection

Phoenix enables CSRF protection by default:

```elixir
# router.ex - browser pipeline
pipeline :browser do
  # ...
  plug :protect_from_forgery
  plug :put_secure_browser_headers
end
```

Forms automatically include token:

```elixir
<.form for={@form} action={~p"/users"}>
  <!-- CSRF token automatically included -->
</.form>
```


## Security Headers

```elixir
plug :put_secure_browser_headers, %{
  "x-frame-options" => "SAMEORIGIN",
  "x-content-type-options" => "nosniff",
  "x-xss-protection" => "1; mode=block",
  "referrer-policy" => "strict-origin-when-cross-origin"
}

# HSTS (if using SSL)
plug Plug.SSL,
  hsts: true,
  expires: 31_536_000,
  preload: true
```

## Security Audit Tools

```bash
# Static analysis
mix sobelow --exit medium

# Dependency audit
mix deps.audit
mix hex.audit

# Add to CI/CD
```

# Advanced Security Patterns

Extends core security skill with SSRF prevention, secrets management, and supply chain security.


## SSRF Prevention (Server-Side Request Forgery)

For user-controlled URLs, restrict schemes and hosts with an allowlist; block loopback, private, link-local, and metadata addresses. Revalidate every redirect target and resolve/check the connection target to prevent DNS rebinding. Do not use a home-grown resolver or range matcher.
## Supply Chain Security

### Dependency Auditing

```bash
# Check for known vulnerabilities
mix deps.audit

# Check for retired packages
mix hex.audit

# Both in CI
mix deps.audit && mix hex.audit || exit 1
```

### Lock File Verification

```bash
# Verify mix.lock matches mix.exs
mix deps.get --check-locked
```


## CORS Configuration

```elixir
# SAFE: Explicit origin allowlist
plug CORSPlug, origin: [
  "https://app.example.com",
  "https://admin.example.com"
]

# VULNERABLE: Overly broad regex
# plug CORSPlug, origin: ~r/^https?:\/\/.*example\.com/
# Matches: https://evil-example.com (attacker domain!)
```

## Safe Deserialization

```elixir
# VULNERABLE: arbitrary term execution
:erlang.binary_to_term(user_data)

# SAFE: non-executable binary_to_term
Plug.Crypto.non_executable_binary_to_term(user_data)
```

## File Upload Content-Type Validation

```elixir
# Validate BOTH extension and magic bytes
def validate_image(upload) do
  case File.read(upload.path) do
    {:ok, <<0xFF, 0xD8, 0xFF, _::binary>>} -> :jpg
    {:ok, <<0x89, 0x50, 0x4E, 0x47, _::binary>>} -> :png
    _ -> {:error, :invalid_content_type}
  end
end
```

Without content-type validation, attackers can upload HTML files
with `.jpg` extension that execute XSS when served.
