"""MCP tools for the InstaKill demo, served separately from the REST API."""

from __future__ import annotations

from typing import Annotated, Literal

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.server.transport_security import TransportSecuritySettings
from mcp.types import ToolAnnotations
from pydantic import Field

from app.mcp_config import (
    MCP_ALLOWED_HOSTS,
    MCP_ALLOWED_ORIGINS,
    MCP_TUNNEL_HOST,
    MCP_USER_ID,
)
from app.services.moderation import (
    ClassifierFilter,
    InvalidLLMResponse,
    LLMClient,
    LLMUnavailable,
    check_spam as check_spam_service,
    configured_filter,
    rewrite_post,
)


def create_server(
    *,
    search_service,
    post_service,
    llm_client,
    classifier_filter,
    spam_filter,
    user_id: int = MCP_USER_ID,
) -> MCPServer:
    """Build an MCP server from services; dependency injection keeps tests local."""
    server = MCPServer("InstaKill")

    @server.tool(annotations=ToolAnnotations(read_only_hint=True))
    def search_posts(
        query: Annotated[str, Field(min_length=1, max_length=500)],
        limit: Annotated[int, Field(ge=1, le=20)],
    ) -> dict:
        """Search posts by meaning or keywords and return the best matches."""
        if not query.strip():
            raise ToolError("Query cannot be empty or whitespace.")
        try:
            results = search_service.search(query.strip(), limit)
        except Exception as exc:
            raise ToolError("Post search is temporarily unavailable.") from exc
        return {"query": query, "results": results}

    @server.tool(annotations=ToolAnnotations(read_only_hint=True))
    def get_feed(
        strategy: Literal["for_you", "chronological", "learned"] = "for_you",
        limit: Annotated[int, Field(ge=1, le=50)] = 20,
    ) -> dict:
        """Get the demo user's feed using a supported ranking strategy."""
        try:
            results = post_service.get_feed(user_id=user_id, limit=limit, strategy=strategy)
        except ValueError as exc:
            raise ToolError("The requested feed is unavailable for the demo user.") from exc
        except Exception as exc:
            raise ToolError("Feed retrieval is temporarily unavailable.") from exc
        return {"user_id": user_id, "strategy": strategy, "results": results}

    @server.tool(annotations=ToolAnnotations(read_only_hint=True))
    def funnyfy(text: Annotated[str, Field(min_length=1, max_length=500)]) -> dict:
        """Rewrite a short post to make it funnier without saving it."""
        if not text.strip():
            raise ToolError("Text cannot be empty or whitespace.")
        try:
            return rewrite_post(text, llm_client)
        except LLMUnavailable as exc:
            raise ToolError("Local LLM is unavailable.") from exc
        except InvalidLLMResponse as exc:
            raise ToolError("Local LLM did not return a valid rewrite.") from exc
        except Exception as exc:
            raise ToolError("Local LLM did not return a valid rewrite.") from exc

    @server.tool(annotations=ToolAnnotations(read_only_hint=True))
    def check_spam(text: Annotated[str, Field(min_length=1, max_length=500)]) -> dict:
        """Check a short text for spam without saving or changing it."""
        if not text.strip():
            raise ToolError("Text cannot be empty or whitespace.")
        return check_spam_service(text, classifier_filter, llm_client)

    @server.tool(annotations=ToolAnnotations(read_only_hint=False))
    def create_post(content: Annotated[str, Field(min_length=1, max_length=500)]) -> dict:
        """Create a post for the configured demo user and store its spam status."""
        if not content.strip():
            raise ToolError("Post content cannot be empty or whitespace.")
        try:
            post = post_service.create_post(
                user_id=user_id,
                content=content,
                spam_filter=spam_filter,
            )
        except ValueError as exc:
            raise ToolError("Post could not be created for the demo user.") from exc
        except Exception as exc:
            raise ToolError("Post creation is temporarily unavailable.") from exc
        if hasattr(post, "model_dump"):
            return post.model_dump(mode="json")
        return post

    return server


def _create_live_server() -> MCPServer:
    """Initialize the app services for this separate MCP process."""
    from app.adapters.encoder import SemanticEncoder
    from app.db.database import init_db
    from app.main import post_service
    from app.repositories.post_repository import PostRepository
    from app.services.model_scorer import load_model
    from app.services.search_service import SearchService

    init_db()
    load_model()
    search = SearchService(SemanticEncoder(), PostRepository())
    search.build_index()

    return create_server(
        search_service=search,
        post_service=post_service,
        llm_client=LLMClient(),
        classifier_filter=ClassifierFilter(),
        spam_filter=configured_filter(),
    )


def main() -> None:
    """Start the Streamable HTTP MCP endpoint on localhost:8001/mcp."""
    if MCP_TUNNEL_HOST == "REPLACE_WITH_TUNNEL_HOST":
        print("Configure MCP_ALLOWED_HOSTS in app/mcp_config.py with your tunnel host.")

    security = TransportSecuritySettings(
        allowed_hosts=MCP_ALLOWED_HOSTS,
        allowed_origins=MCP_ALLOWED_ORIGINS,
    )
    server = _create_live_server()
    server.run(
        transport="streamable-http",
        host="127.0.0.1",
        port=8001,
        streamable_http_path="/mcp",
        transport_security=security,
    )


if __name__ == "__main__":
    main()
