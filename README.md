# YouTube Transcript RAG Chatbot

Chat with any YouTube video. Paste a link and the app downloads the video's
captions, indexes them, and answers your questions using **only** what was said
in the video, with timestamped sources so you can jump to the exact moment.

## Features

- **Ask questions about a video** — answers come only from the transcript; if it isn't covered, the bot says "I don't know based on the video."
- **Timestamped sources** — every answer shows the transcript passages it used, each linking to that point in the video.
- **Conversation memory** — follow-up questions understand the earlier chat.
- **One-click summary** — a short overview and key points of the whole video.
- **Many link formats** — `watch?v=`, `youtu.be`, `/shorts/`, `/embed/`, `/live/`, or a bare video ID.
- **Language dropdown** — pick the caption language (English, Hindi, Urdu, Arabic, Spanish, French, German and more) before processing.
- **Downloads** — save the transcript (.txt) or the chat (.md).
- **Per-video cost display** — the sidebar shows tokens used and an estimated cost for the current video, updating after every answer.
- **Adjustable retrieval** — choose how many transcript chunks feed each answer.

## How it works

1. **Fetch** the video's captions with `youtube-transcript-api`.
2. **Chunk** the transcript into overlapping pieces, remembering each piece's start time.
3. **Embed** the chunks with Gemini embeddings and store them in a FAISS vector index.
4. **Retrieve** the chunks most similar to your question.
5. **Answer** with Gemini, using the retrieved chunks and recent chat as context.

## About the cost estimate

Chat and summary token counts come from the model's own usage data. Embedding
tokens aren't reported by the API, so indexing is estimated at ~4 characters per
token. Prices are set in `chatbot/config.py` (Gemini 2.5 Flash and Gemini
embedding rates) and can be overridden in `.env` with `PRICE_INPUT_PER_M`,
`PRICE_OUTPUT_PER_M` and `PRICE_EMBEDDING_PER_M`. Treat the figure as an
estimate; check Google's pricing page for current rates.

## Setup

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env     # then add your Gemini API key
streamlit run app.py
```

Get a free Gemini API key at [aistudio.google.com](https://aistudio.google.com/app/apikey).
The video must have captions (auto-generated ones work).

## Run the tests

```bash
pytest
```

## Project structure

```
app.py                  # Streamlit interface
chatbot/
├── config.py           # settings, prices and .env loading
├── languages.py        # caption language dropdown options
├── transcript.py       # fetch captions from YouTube
├── rag.py              # vector index, answering and summaries
├── usage.py            # token counting and cost estimates
├── urls.py             # video ID parsing
├── chunking.py         # timestamped transcript chunks
└── formatting.py       # timestamps, history and chat export
tests/                  # unit tests (the RAG test uses fake models, no API key)
```
