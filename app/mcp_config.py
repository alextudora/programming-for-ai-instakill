"""Local configuration for the public demo MCP server."""

# Choose an existing user from instakill-mcp-demo.db. This is deliberately
# application configuration: the model never gets to choose a user ID.
MCP_USER_ID = 1

# Replace this one value after starting your tunnel. Keep the two local
# entries so the MCP Inspector can connect during local development.
MCP_TUNNEL_HOST = "new-fog-xgbh4nm.euw"
MCP_ALLOWED_HOSTS = [
    "localhost:*",
    "127.0.0.1:*",
    MCP_TUNNEL_HOST,
    f"{MCP_TUNNEL_HOST}:*",
]

# Usually leave this empty. If the server logs a 403 Invalid Origin header,
# add the exact origin shown in that log, including its scheme.
MCP_ALLOWED_ORIGINS: list[str] = []
