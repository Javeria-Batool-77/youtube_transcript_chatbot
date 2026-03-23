"""Builds the vector index and answers questions about one video."""
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from langchain_core.prompts import PromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings

from . import config
from .chunking import chunk_snippets
from .formatting import format_history
from .usage import UsageTracker, estimate_tokens, message_text

QA_PROMPT = PromptTemplate(
    template="""
You are a helpful assistant analyzing a YouTube video.
Answer ONLY from the provided transcript context.
If the context is insufficient, just say "I don't know based on the video."

Previous conversation:
{history}

Context:
{context}

Question: {question}
""",
    input_variables=["history", "context", "question"],
)

SUMMARY_PROMPT = PromptTemplate(
    template="""
Summarize the following YouTube video transcript.
Give a 2-3 sentence overview, then 4-6 bullet points with the key ideas.

Transcript:
{transcript}
""",
    input_variables=["transcript"],
)


class VideoChatbot:
    """Holds the retriever and LLM for a single processed video."""

    def __init__(self, snippets, k=config.DEFAULT_TOP_K):
        chunks = chunk_snippets(snippets, config.CHUNK_SIZE, config.CHUNK_OVERLAP)
        docs = [Document(page_content=text, metadata={"start": start})
                for text, start in chunks]
        embeddings = GoogleGenerativeAIEmbeddings(model=config.EMBEDDING_MODEL)
        self.vector_store = FAISS.from_documents(docs, embeddings)
        self.retriever = self.vector_store.as_retriever(
            search_type="similarity", search_kwargs={"k": k}
        )
        self.llm = ChatGoogleGenerativeAI(
            model=config.CHAT_MODEL, temperature=config.TEMPERATURE
        )
        self.chunk_count = len(docs)
        # Embedding APIs don't report usage, so indexing cost is estimated.
        self.usage = UsageTracker()
        self.usage.add_embedding(sum(estimate_tokens(text) for text, _ in chunks))

    def _run(self, prompt, **values):
        """Call the model and record its token usage."""
        message = (prompt | self.llm).invoke(values)
        self.usage.add_message(message, prompt.format(**values))
        return message_text(message)

    def ask(self, question, history=()):
        """Answer a question. Returns (answer, source_documents)."""
        docs = self.retriever.invoke(question)
        context = "\n\n".join(doc.page_content for doc in docs)
        answer = self._run(
            QA_PROMPT,
            history=format_history(list(history), config.HISTORY_TURNS),
            context=context,
            question=question,
        )
        return answer, docs

    def summarize(self, transcript):
        """Short summary of the whole video."""
        return self._run(
            SUMMARY_PROMPT, transcript=transcript[: config.SUMMARY_MAX_CHARS]
        )
