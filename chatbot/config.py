"""Central settings. Secrets are read from a local .env file, never hardcoded."""
import os

from dotenv import load_dotenv

load_dotenv()  # reads GOOGLE_API_KEY from a .env file in the project root

EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "models/gemini-embedding-001")
CHAT_MODEL = os.getenv("CHAT_MODEL", "gemini-2.5-flash")
TEMPERATURE = 0.2

CHUNK_SIZE = 1000      # characters per transcript chunk
CHUNK_OVERLAP = 200    # characters shared between neighbouring chunks
DEFAULT_TOP_K = 4      # chunks retrieved per question
HISTORY_TURNS = 3      # previous Q&A pairs sent along with a new question
SUMMARY_MAX_CHARS = 30000  # transcript length sent to the summariser

# Estimated prices in USD per 1 million tokens. These are only estimates for
# the on-screen cost display; check Google's pricing page and override them in
# .env if they change.
PRICE_INPUT_PER_M = float(os.getenv("PRICE_INPUT_PER_M", "0.30"))
PRICE_OUTPUT_PER_M = float(os.getenv("PRICE_OUTPUT_PER_M", "2.50"))
PRICE_EMBEDDING_PER_M = float(os.getenv("PRICE_EMBEDDING_PER_M", "0.15"))
