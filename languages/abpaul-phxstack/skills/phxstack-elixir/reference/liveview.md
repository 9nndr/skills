# LiveView Patterns Reference

Reference for building with Phoenix LiveView 1.0/1.1.

## Iron Laws — Never Violate These

1. **NO UNCONDITIONAL DB QUERIES IN MOUNT** — Mount runs TWICE. Default: `assign_async`. SEO routes: `connected?` guard + cache-backed disconnected branch (crawlers read that HTML)
2. **ALWAYS USE STREAMS FOR LISTS** — Regular assigns = O(n) memory per user. Streams = O(1)
3. **CHECK connected?/1 BEFORE SUBSCRIPTIONS** — Prevents double subscriptions
4. **EXTRACT VARIABLES BEFORE assign_async CLOSURE** — Closures copy entire referenced variables
5. **LOAD PRIMARY DATA IN mount/3, PAGINATION IN handle_params/3** — handle_params runs on EVERY URL change
6. **NEVER PASS SOCKET TO BUSINESS LOGIC** — Extract data before calling contexts
7. **CHECK CHANGESET ERRORS BEFORE UI DEBUGGING** — Silent form save = check `{:error, changeset}` first, not viewport/JS
8. **HIDDEN INPUTS FOR ALL REQUIRED EMBEDDED FIELDS** — Every required field in an embedded schema MUST have a `hidden_input` if not directly editable
9. **NEVER USE `assign_new` FOR LIFECYCLE VALUES** — `assign_new` skips the function if key exists. Use `assign/3` for locale, current user, or any value refreshed every mount
10. **MATCH `{:error, %Ecto.Changeset{}}` EXPLICITLY** — Bare `{:error, _}` merges changeset and non-changeset errors; the form silently never re-renders validation errors. Handle other errors separately

# Components Reference

## Function Components

```elixir
# In core_components.ex or separate file
attr :user, :map, required: true
attr :class, :string, default: ""
attr :rest, :global, include: ~w(disabled)

slot :inner_block
slot :actions

def user_card(assigns) do
  ~H"""
  <div class={["card", @class]} {@rest}>
    <h3>{@user.name}</h3>
    <p>{@user.email}</p>
    {render_slot(@inner_block)}
    <div :if={@actions != []}>
      {render_slot(@actions)}
    </div>
  </div>
  """
end

# Usage
~H"""
<.user_card user={@user} class="mb-4">
  <:actions>
    <.button phx-click="edit">Edit</.button>
  </:actions>
</.user_card>
"""
```

## LiveComponents (Stateful)

**Key rule**: DON'T update local state - notify parent to avoid sync issues

```elixir
defmodule MyAppWeb.Components.SearchBox do
  use MyAppWeb, :live_component

  @impl true
  def mount(socket) do
    {:ok, assign(socket, query: "", results: [])}
  end

  @impl true
  def handle_event("search", %{"query" => query}, socket) do
    results = search(query)
    {:noreply, assign(socket, query: query, results: results)}
  end

  # Notify parent instead of updating shared state
  @impl true
  def handle_event("select", %{"id" => id}, socket) do
    send(self(), {:item_selected, id})
    {:noreply, socket}
  end

  @impl true
  def render(assigns) do
    ~H"""
    <div>
      <form phx-change="search" phx-target={@myself}>
        <input type="text" name="query" value={@query} />
      </form>
      <ul>
        <li :for={result <- @results} phx-click="select" phx-value-id={result.id} phx-target={@myself}>
          {result.name}
        </li>
      </ul>
    </div>
    """
  end

  defp search(query), do: # Search implementation
end

# Usage
~H"""
<.live_component module={SearchBox} id="search" />
"""
```

## Colocated Hooks (LiveView 1.1+)

```elixir
def phone_input(assigns) do
  ~H"""
  <input type="text" id="phone" phx-hook=".PhoneNumber" />
  <script :type={Phoenix.LiveView.ColocatedHook} name=".PhoneNumber">
    export default {
      mounted() {
        this.el.addEventListener("input", e => {
          // Format phone number
        })
      }
    }
  </script>
  """
end
```

## JS Commands (No Server Round-trip)

```elixir
# Chained commands
def hide_modal(js \\ %JS{}) do
  js
  |> JS.hide(transition: "fade-out", to: "#modal")
  |> JS.hide(transition: "fade-out-scale", to: "#modal-content")
end

# In template
<button phx-click={hide_modal()}>Close</button>

# Push with loading indicator
<button phx-click={JS.push("save", loading: "#form")}>Save</button>

# Focus management
<button phx-click={JS.focus(to: "#input")}>Focus Input</button>

# Toggle visibility
<button phx-click={JS.toggle(to: "#details")}>Toggle Details</button>
```

---

# Forms and Uploads Reference

## Form Handling

```elixir
# Simple form
def mount(_params, _session, socket) do
  changeset = Accounts.change_user(%User{})
  {:ok, assign(socket, form: to_form(changeset))}
end

def handle_event("validate", %{"user" => params}, socket) do
  changeset =
    %User{}
    |> Accounts.change_user(params)
    |> Map.put(:action, :validate)  # Triggers error display

  {:noreply, assign(socket, form: to_form(changeset))}
end

def handle_event("save", %{"user" => params}, socket) do
  case Accounts.create_user(socket.assigns.current_scope, params) do
    {:ok, _user} ->
      {:noreply,
       socket
       |> put_flash(:info, "User created")
       |> push_navigate(to: ~p"/users")}

    {:error, changeset} ->
      {:noreply, assign(socket, form: to_form(changeset))}
  end
end

# Template
~H"""
<.form for={@form} phx-change="validate" phx-submit="save">
  <.input field={@form[:name]} label="Name" />
  <.input field={@form[:email]} type="email" label="Email" />
  <.button>Save</.button>
</.form>
"""
```

## Debouncing & Throttling

```elixir
# Wait until user stops typing (500ms)
<input phx-debounce="500" />

# On blur only
<input phx-debounce="blur" />

# Rate limit (immediate, then 1x/second)
<button phx-throttle="1000">+</button>
```

## Dynamic Nested Forms

```elixir
# Changeset
|> cast_assoc(:items, sort_param: :items_sort, drop_param: :items_drop)

# Template
~H"""
<.inputs_for :let={item} field={@form[:items]}>
  <input type="hidden" name="order[items_sort][]" value={item.index} />
  <.input field={item[:name]} label="Item Name" />
  <button type="button" name="order[items_drop][]" value={item.index}>
    Remove
  </button>
</.inputs_for>
<button type="button" name="order[items_sort][]" value="new">
  Add Item
</button>
"""
```

## File Uploads

```elixir
def mount(_params, _session, socket) do
  {:ok,
   socket
   |> assign(:uploaded_files, [])
   |> allow_upload(:avatar,
       accept: ~w(.jpg .jpeg .png),
       max_entries: 2,
       max_file_size: 8_000_000)}
end

def handle_event("save", _params, socket) do
  uploaded_files =
    consume_uploaded_entries(socket, :avatar, fn %{path: path}, entry ->
      dest = Path.join(["priv", "static", "uploads", entry.client_name])
      File.cp!(path, dest)
      {:ok, ~p"/uploads/#{entry.client_name}"}
    end)

  {:noreply, update(socket, :uploaded_files, &(&1 ++ uploaded_files))}
end

# Template
~H"""
<form id="upload-form" phx-submit="save" phx-change="validate">
  <.live_file_input upload={@uploads.avatar} />

  <%= for entry <- @uploads.avatar.entries do %>
    <progress value={entry.progress} max="100">{entry.progress}%</progress>

    <%= for err <- upload_errors(@uploads.avatar, entry) do %>
      <p class="error">{error_to_string(err)}</p>
    <% end %>
  <% end %>

  <.button type="submit">Upload</.button>
</form>
"""
```

## LiveView 1.0/1.1 Breaking Changes

```elixir
# ❌ REMOVED - phx-feedback-for attribute
# ✅ USE - Phoenix.Component.used_input?/1
errors = if Phoenix.Component.used_input?(field), do: field.errors, else: []

# ❌ REMOVED - live_component/2,3 helper
<%= live_component(FormComponent, id: "form") %>
# ✅ USE - component syntax
<.live_component module={FormComponent} id="form" />

# ❌ REMOVED - push_redirect
# ✅ USE - push_navigate
push_navigate(socket, to: ~p"/path")
```

---

# Async and Streams Reference

## Lifecycle Execution Order

```
[Initial HTTP Request]
     ↓
mount/3 (disconnected) → handle_params/3 → render/1
     ↓
[WebSocket Connection]
     ↓
mount/3 (connected) → handle_params/3 → render/1
     ↓
[Stateful Loop]
handle_event/3, handle_info/2, handle_async/3
```

**Critical**: Code in mount runs TWICE unless you use `assign_async` or check `connected?/1`

## Async Assigns (LiveView 1.0+)

**CRITICAL**: Extract variables BEFORE closure to avoid copying socket:

```elixir
def mount(%{"slug" => slug}, _session, socket) do
  # Extract needed values BEFORE the closure
  scope = socket.assigns.current_scope

  {:ok,
   socket
   |> assign(:page_title, "Dashboard")
   |> assign_async(:org, fn -> {:ok, %{org: fetch_org(scope, slug)}} end)
   |> assign_async([:posts, :comments], fn ->
     {:ok, %{posts: list_posts(slug), comments: list_comments(slug)}}
   end)}
end

# In template - handle loading state
~H"""
<.async_result :let={org} assign={@org}>
  <:loading>Loading <.spinner /></:loading>
  <:failed :let={_failure}>Error loading</:failed>
  {org.name}
</.async_result>
"""
```

### Cancel Async Operations

```elixir
def handle_event("cancel_search", _, socket) do
  {:noreply, cancel_async(socket, :search_results)}
end
```

### Testing Async Operations

```elixir
test "loads data asynchronously", %{conn: conn} do
  {:ok, view, html} = live(conn, ~p"/dashboard")
  assert html =~ "Loading..."

  html = render_async(view)  # Wait for async to complete
  assert html =~ "Dashboard Data"
end
```

## stream_async (LiveView 1.1+)

```elixir
def mount(%{"slug" => slug}, _, socket) do
  {:ok, stream_async(socket, :posts, fn -> {:ok, list_posts!()} end)}
end
```

## Streams (for Lists)

### Basic Stream Operations

```elixir
# Mount - initialize stream
def mount(_params, _session, socket) do
  {:ok, stream(socket, :items, Items.list_items())}
end

# Insert item (at beginning)
def handle_event("create", params, socket) do
  {:ok, item} = Items.create_item(params)
  {:noreply, stream_insert(socket, :items, item, at: 0)}
end

# Update item
def handle_event("update", %{"id" => id} = params, socket) do
  item = Items.get_item!(id)
  {:ok, updated} = Items.update_item(item, params)
  {:noreply, stream_insert(socket, :items, updated)}
end

# Delete item
def handle_event("delete", %{"id" => id}, socket) do
  item = Items.get_item!(id)
  {:ok, _} = Items.delete_item(item)
  {:noreply, stream_delete(socket, :items, item)}
end
```

### Stream Pagination with Limit

```elixir
# Append new items, prune from top (keep last 30)
stream(socket, :posts, new_posts, at: -1, limit: -30)

# Prepend items, prune from bottom (keep first 30)
stream(socket, :posts, Enum.reverse(posts), at: 0, limit: 30)
```

### Empty Stream Handling (Use CSS)

Cannot use `Enum.empty?` on streams. Use `:only-child`:

```elixir
~H"""
<tbody id="songs" phx-update="stream">
  <tr id="songs-empty" class="only:table-row hidden">
    <td colspan="3">No songs found</td>
  </tr>
  <tr :for={{dom_id, song} <- @streams.songs} id={dom_id}>
    <td>{song.title}</td>
  </tr>
</tbody>
"""
```

### Stream Template

```elixir
~H"""
<div id="items" phx-update="stream">
  <div :for={{dom_id, item} <- @streams.items} id={dom_id}>
    {item.name}
  </div>
</div>
"""
```

## SEO Dead-Render Pattern

For public SEO-visible routes only, use a cache-backed disconnected branch because crawlers read its HTML; load fresh data after connect. Private or authenticated routes use `assign_async` instead.

```elixir
def mount(%{"slug" => slug}, _, socket) do
  if connected?(socket), do: {:ok, assign_async(socket, :post, fn -> {:ok, %{post: Blog.get_post!(slug)}} end)}, else: {:ok, assign(socket, post: Cache.get({:post, slug}))}
end
```


---

# PubSub and Navigation Reference

## PubSub Pattern

### Context Broadcasting Pattern

```elixir
defmodule MyApp.Chat do
  @topic inspect(__MODULE__)

  def subscribe(room_id) do
    Phoenix.PubSub.subscribe(MyApp.PubSub, "#{@topic}:#{room_id}")
  end

  def create_message(scope, attrs) do
    case Repo.insert(changeset) do
      {:ok, message} = result ->
        Phoenix.PubSub.broadcast(
          MyApp.PubSub,
          "#{@topic}:#{message.room_id}",
          {__MODULE__, :message_created, message}
        )
        result
      error -> error
    end
  end
end
```

### LiveView Subscription Pattern

```elixir
def mount(%{"room_id" => room_id}, _session, socket) do
  if connected?(socket), do: Chat.subscribe(room_id)
  {:ok, stream(socket, :messages, Chat.list_messages(room_id))}
end

def handle_info({Chat, :message_created, message}, socket) do
  {:noreply, stream_insert(socket, :messages, message, at: 0)}
end
```

### Message Design

- Use module-scoped topics: `@topic inspect(__MODULE__)`
- Include entity ID in topic: `"#{@topic}:#{room_id}"`
- Send tuples: `{Module, :event, data}` not maps

## Navigation Decision Tree

```
Same LiveView, different params? → patch / push_patch
Different LiveView, same live_session? → navigate / push_navigate
Different live_session or non-LiveView? → href / redirect
```

| Template | Server | Behavior |
|----------|--------|----------|
| `<.link patch={url}>` | `push_patch` | Same LV, calls handle_params |
| `<.link navigate={url}>` | `push_navigate` | New LV, keeps layout |
| `<.link href={url}>` | `redirect` | Full page reload |


---

# Channels and Presence Reference

## When to Use Channels vs LiveView

| Need | Use |
|------|-----|
| Interactive UI, server-rendered HTML | LiveView |
| Custom binary protocol, gaming | Channels |
| Mobile/desktop native client | Channels |
| Bidirectional data sync (no HTML) | Channels |
| Online user tracking | Presence (with either) |

**Default to LiveView** for web apps. Use Channels when you need
non-HTML communication or native client support.

## Channel Architecture

### Topic Routing

```elixir
# In UserSocket
channel "room:*", MyAppWeb.RoomChannel
channel "notifications:*", MyAppWeb.NotificationChannel
```

Topics use `"topic:subtopic"` convention with wildcard matching.

### Core Callbacks

```elixir
defmodule MyAppWeb.RoomChannel do
  use MyAppWeb, :channel

  # Authorization on join
  def join("room:lobby", _message, socket) do
    {:ok, socket}
  end

  def join("room:" <> _private, _params, _socket) do
    {:error, %{reason: "unauthorized"}}
  end

  # Handle incoming events
  def handle_in("new_msg", %{"body" => body}, socket) do
    broadcast!(socket, "new_msg", %{body: body})
    {:noreply, socket}
  end

  # Intercept outgoing (per-client filtering)
  intercept ["user_joined"]

  def handle_out("user_joined", msg, socket) do
    if ignoring_user?(socket.assigns[:user], msg.user_id) do
      {:noreply, socket}
    else
      push(socket, "user_joined", msg)
      {:noreply, socket}
    end
  end
end
```

### Token Authentication

```elixir
# 1. Endpoint config
socket "/socket", MyAppWeb.UserSocket,
  websocket: true,
  longpoll: false,
  auth_token: true

# 2. Generate token (in conn pipeline)
token = Phoenix.Token.sign(conn, "user socket", user.id)
assign(conn, :user_token, token)

# 3. Verify in Socket.connect/3
def connect(_params, socket, connect_info) do
  case Phoenix.Token.verify(
    socket, "user socket",
    connect_info[:auth_token],
    max_age: 1_209_600  # 2 weeks
  ) do
    {:ok, user_id} ->
      {:ok, assign(socket, :current_user, user_id)}
    {:error, _reason} ->
      :error
  end
end
```

## Presence

Track online users with CRDT-based conflict resolution.

### Lifecycle Requirements

- Track a presence only after successful join authorization.
- Untrack on process exit; consume `presence_diff` to keep clients synchronized.
- Treat presence as ephemeral state, not a source of durable truth.
### Presence with LiveView

```elixir
def mount(_params, _session, socket) do
  if connected?(socket) do
    MyAppWeb.Presence.track(self(), "room:lobby",
      socket.assigns.current_user.id,
      %{joined_at: DateTime.utc_now()})

    Phoenix.PubSub.subscribe(MyApp.PubSub, "room:lobby")
  end

  {:ok, assign(socket, :presences,
    MyAppWeb.Presence.list("room:lobby"))}
end

def handle_info(%Phoenix.Socket.Broadcast{event: "presence_diff",
  payload: diff}, socket) do
  {:noreply, update(socket, :presences, fn presences ->
    presences
    |> MyAppWeb.Presence.merge(diff)
  end)}
end
```

## Reliability Patterns

### Message Delivery

Phoenix Channels provide **at-most-once** delivery. For stronger
guarantees, implement persistence:

```elixir
# Recovery: last-seen ID pattern
def join("rooms:" <> id, params, socket) do
  messages = fetch_messages_since(params["last_seen_id"])
  {:ok, %{messages: messages}, socket}
end
```

### Scaling

- Millions of subscribers per node with reasonable latency
- PubSub handles cluster broadcasts automatically
- One message per additional node for distributed broadcasts

## Anti-patterns

| Wrong | Right |
|-------|-------|
| Channel for HTML UI | Use LiveView |
| No auth in `join/3` | Always verify in join |
| Atom keys in payloads | String keys only |
| No token expiry | Set `max_age` on tokens |
| Sync DB calls in handle_in | Use async Task or Oban |
