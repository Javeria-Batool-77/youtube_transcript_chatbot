"""Exercises VideoChatbot with fake models, so no API key or network is needed."""
from langchain_core.embeddings import DeterministicFakeEmbedding
from langchain_core.messages import AIMessage
from langchain_core.runnables import RunnableLambda

from chatbot import rag


def fake_chat(**kwargs):
    """Stands in for the Gemini chat model and reports token usage."""
    return RunnableLambda(lambda _: AIMessage(
        content="fake answer",
        usage_metadata={"input_tokens": 100, "output_tokens": 10, "total_tokens": 110},
    ))


def make_bot(monkeypatch):
    monkeypatch.setattr(rag, "GoogleGenerativeAIEmbeddings", lambda **kw: DeterministicFakeEmbedding(size=16))
    monkeypatch.setattr(rag, "ChatGoogleGenerativeAI", fake_chat)
    snippets = [(f"line {i} about topic {i % 3}", float(i * 5)) for i in range(120)]
    return rag.VideoChatbot(snippets, k=3)


def test_index_is_built_with_embedding_cost(monkeypatch):
    bot = make_bot(monkeypatch)
    assert bot.chunk_count > 1
    assert bot.usage.embedding_tokens > 0
    assert bot.usage.requests == 0


def test_ask_returns_answer_sources_and_tracks_usage(monkeypatch):
    bot = make_bot(monkeypatch)
    answer, docs = bot.ask("what is topic 1?", history=[("hi", "hello")])
    assert answer == "fake answer"
    assert len(docs) == 3
    assert all("start" in d.metadata for d in docs)
    assert (bot.usage.input_tokens, bot.usage.output_tokens, bot.usage.requests) == (100, 10, 1)


def test_summarize_tracks_usage(monkeypatch):
    bot = make_bot(monkeypatch)
    assert bot.summarize("some transcript") == "fake answer"
    assert bot.usage.requests == 1
