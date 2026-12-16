import Config

# Merge into config/runtime.exs; replace my_app / MyApp with the actual names.
# PostgreSQL scaffold: retain connection settings and isolate dev/test databases.
# Inspect existing url: settings and Repo.init/2 overrides before applying.
# For SQLite use distinct file paths instead. Existing data remains in old DBs.
if config_env() in [:dev, :test] do
  checkout_root = Path.expand("..", __DIR__)

  checkout_id =
    :crypto.hash(:sha256, checkout_root)
    |> Base.encode16(case: :lower)
    |> binary_part(0, 12)

  database_variable =
    if config_env() == :dev, do: "DEV_DATABASE_NAME", else: "TEST_DATABASE_NAME"

  database =
    System.get_env(database_variable) || "my_app_#{config_env()}_#{checkout_id}"

  if database == "" do
    raise "#{database_variable} must be unset or a nonempty, unique database name"
  end

  config :my_app, MyApp.Repo, database: database
end
