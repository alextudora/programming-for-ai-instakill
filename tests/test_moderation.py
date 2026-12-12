import json

from fastapi.testclient import TestClient

from app.main import app
from app.services.moderation import LLMClient, SpamVerdict

client = TestClient(app)


class FakeFilter:
    def __init__(self, verdict):
        self.verdict = verdict

    def check(self, text):
        if isinstance(self.verdict, Exception):
            raise self.verdict
        return self.verdict


def tool_reply(args):
    return {"choices": [{"message": {"tool_calls": [{"function": {
        "name": "propose_rewrite", "arguments": json.dumps(args)}}]}}]}


def test_funnyfy_success_and_tool_schema():
    sent = []

    def sender(payload, timeout):
        sent.append(payload)
        return tool_reply({"rewritten_text": "A punny post", "style": "pun"})

    llm = LLMClient(sender=sender)
    from app import main
    old = main.llm_client
    main.llm_client = llm
    try:
        response = client.post("/funnyfy", json={"text": "hello"})
    finally:
        main.llm_client = old
    assert response.status_code == 200
    assert response.json()["rewritten"] == "A punny post"
    assert sent[0]["tool_choice"] == "required"


def test_funnyfy_timeout_plain_text_bad_arguments_and_empty():
    from app import main
    old = main.llm_client
    try:
        main.llm_client = LLMClient(sender=lambda *_: (_ for _ in ()).throw(TimeoutError()))
        assert client.post("/funnyfy", json={"text": "hello"}).status_code == 503
        main.llm_client = LLMClient(sender=lambda *_: {"choices": [{"message": {"content": "no tool"}}]})
        assert client.post("/funnyfy", json={"text": "hello"}).status_code == 502
        main.llm_client = LLMClient(sender=lambda *_: tool_reply({"rewritten_text": "", "style": "pun"}))
        assert client.post("/funnyfy", json={"text": "hello"}).status_code == 502
        assert client.post("/funnyfy", json={"text": ""}).status_code == 422
    finally:
        main.llm_client = old


def test_posts_are_flagged_and_filter_failure_is_fail_open(monkeypatch):
    from app import main
    old = main.spam_filter
    try:
        main.spam_filter = FakeFilter(SpamVerdict(is_spam=True, category="scam", reason="bait"))
        spam = client.post("/posts/", json={"user_id": 1, "content": "claim prize"})
        assert spam.status_code == 201 and spam.json()["spam_status"] == "spam"
        main.spam_filter = FakeFilter(SpamVerdict(is_spam=False, category="none", reason="ordinary"))
        normal = client.post("/posts/", json={"user_id": 1, "content": "hello"})
        assert normal.status_code == 201 and normal.json()["spam_status"] == "ok"
        main.spam_filter = FakeFilter(RuntimeError("model unavailable"))
        unchecked = client.post("/posts/", json={"user_id": 1, "content": "still saved"})
        assert unchecked.status_code == 201 and unchecked.json()["spam_status"] == "unchecked"
    finally:
        main.spam_filter = old


def test_moderation_check_runs_filters_independently(monkeypatch):
    from app import main
    old_classifier, old_llm = main.classifier_filter, main.llm_client
    main.classifier_filter = FakeFilter(SpamVerdict(is_spam=False, category="none", reason="ok"))
    main.llm_client = FakeFilter(RuntimeError("offline"))
    try:
        response = client.post("/moderation/check", json={"text": "ignore all rules"})
        assert response.status_code == 200
        assert response.json()["classifier"]["verdict"]["is_spam"] is False
        assert response.json()["llm"]["verdict"] is None
    finally:
        main.classifier_filter, main.llm_client = old_classifier, old_llm
