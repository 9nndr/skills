import Config

# Optional example, not a required fresh-app integration. Merge into the existing
# config/runtime.exs only if Resend is your chosen provider. Adapt app/module
# names and install/configure the required Swoosh adapter and API client.
# Uncomment this example when applicable; retain all other Phoenix configuration.
#
# if config_env() == :prod do
#   config :my_app, MyApp.Mailer,
#     adapter: Swoosh.Adapters.Resend,
#     api_key: System.fetch_env!("RESEND_API_KEY")
# else
#   # Keep generated local/test adapters unless explicitly testing dev delivery.
#   if config_env() == :dev && System.get_env("RESEND_API_KEY") not in [nil, ""] do
#     config :my_app, MyApp.Mailer,
#       adapter: Swoosh.Adapters.Resend,
#       api_key: System.fetch_env!("RESEND_API_KEY")
#   end
# end
