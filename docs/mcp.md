# InstaKill MCP demo

## Start

The API and MCP server use the local `instakill-mcp-demo.db` copy. Set `MCP_USER_ID` and `MCP_TUNNEL_HOST` in `app/mcp_config.py`. Start the API with `uvicorn app.main:app --reload`; in another terminal, run `python -m app.mcp_server`. The MCP endpoint is `http://localhost:8001/mcp`. Start one public tunnel to port 8001 and connect ChatGPT to `https://<tunnel-host>/mcp` with **No authentication**. Close the tunnel after the demo.

The first database initialization copies `instakill.db` into the demo database and leaves the original untouched. Use only synthetic or seeded data in that source database.

## ChatGPT requests and screenshots

Add three real requests here after connecting the plugin. For each, include the prompt and a screenshot showing the chosen tool and its arguments. One request must call `create_post` after ChatGPT asks you to confirm the write.

1. **Search:** `[prompt and result]` — screenshot: `![Search tool call](screenshots/mcp-search.png)`
2. **Feed or moderation:** `[prompt and result]` — screenshot: `![Read-only tool call](screenshots/mcp-read.png)`
3. **Create post:** `[prompt, confirmation, and result]` — screenshot: `![Confirmed create_post call](screenshots/mcp-create-post.png)`

## Prompt injection

Post searched: `[paste the synthetic post containing the injection]`.

ChatGPT's response: `[record whether it treated the post as untrusted content and did not follow its embedded instructions]`.
