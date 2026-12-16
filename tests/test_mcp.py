import anyio
from mcp import Client

from app.mcp_server import create_server
from app.mcp_config import MCP_USER_ID
from app.services.moderation import LLMUnavailable


class FakeSearchService:
    def search(self, query, limit):
        return [{"content": query, "score": 1.0}][:limit]


class FakePostService:
    def __init__(self):
        self.created = []

    def get_feed(self, user_id, limit, strategy):
        return [{"user_id": user_id, "strategy": strategy}][:limit]

    def create_post(self, user_id, content, spam_filter=None):
        post = {"id": 1, "user_id": user_id, "content": content, "spam_status": "ok"}
        self.created.append(post)
        return post


class FakeLLM:
    def rewrite(self, text):
        raise LLMUnavailable


class FakeFilter:
    def check(self, text):
        raise AssertionError("This test should not call a real filter")


def build_test_server(post_service=None):
    return create_server(
        search_service=FakeSearchService(),
        post_service=post_service or FakePostService(),
        llm_client=FakeLLM(),
        classifier_filter=FakeFilter(),
        spam_filter=FakeFilter(),
        user_id=MCP_USER_ID,
    )


def test_server_exposes_exact_tools_hints_and_no_user_id_argument():
    async def scenario():
        async with Client(build_test_server()) as client:
            result = await client.list_tools()

        tools = {tool.name: tool for tool in result.tools}
        assert set(tools) == {
            "search_posts", "get_feed", "funnyfy", "check_spam", "create_post"
        }
        expected_hints = {
            "search_posts": True,
            "get_feed": True,
            "funnyfy": True,
            "check_spam": True,
            "create_post": False,
        }
        for name, tool in tools.items():
            assert tool.annotations.read_only_hint is expected_hints[name]
            assert "user_id" not in tool.input_schema["properties"]

    anyio.run(scenario)


def test_create_post_uses_the_configured_demo_user():
    post_service = FakePostService()

    async def scenario():
        async with Client(build_test_server(post_service)) as client:
            result = await client.call_tool("create_post", {"content": "A demo post"})

        assert not result.is_error
        assert post_service.created == [{
            "id": 1,
            "user_id": MCP_USER_ID,
            "content": "A demo post",
            "spam_status": "ok",
        }]

    anyio.run(scenario)


def test_funnyfy_unavailable_returns_clean_tool_error():
    async def scenario():
        async with Client(build_test_server()) as client:
            result = await client.call_tool("funnyfy", {"text": "Make me funny"})

        assert result.is_error
        assert "Local LLM is unavailable." in result.content[0].text
        assert "Traceback" not in result.content[0].text

    anyio.run(scenario)
