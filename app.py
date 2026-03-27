import streamlit as st

from chatbot import config
from chatbot.rag import VideoChatbot
from chatbot.transcript import TranscriptError, fetch_snippets, snippets_to_text
from chatbot.formatting import chat_to_markdown, format_timestamp, timestamp_link
from chatbot.languages import DEFAULT_LANGUAGE, LANGUAGES, language_codes
from chatbot.urls import get_video_id

st.set_page_config(page_title="YouTube AI Assistant", page_icon="📺")
st.title("📺 YouTube Video AI Chatbot")
st.write("Paste a YouTube link below to chat with the video!")

# Session state keeps the processed video and chat across Streamlit reruns.
for key, default in {
    "bot": None,
    "video_id": None,
    "video_url": "",
    "transcript": "",
    "history": [],   # list of (question, answer)
    "sources": [],   # source chunks for each answer
    "summary": None,
}.items():
    st.session_state.setdefault(key, default)

# --- SIDEBAR ---
with st.sidebar:
    st.header("Settings")
    usage_box = None
    language = st.selectbox(
        "Transcript language",
        list(LANGUAGES),
        index=list(LANGUAGES).index(DEFAULT_LANGUAGE),
        help="Language of the captions to download. Choose before clicking Process Video.",
    )
    top_k = st.slider("Transcript chunks per answer", 2, 8, config.DEFAULT_TOP_K)
    if st.session_state.bot:
        st.caption(f"Indexed {st.session_state.bot.chunk_count} transcript chunks.")
        st.subheader("Usage for this video")
        usage_box = st.empty()  # filled at the end so it includes the latest answer
        if st.button("Clear chat"):
            st.session_state.history = []
            st.session_state.sources = []
            st.rerun()
        if st.session_state.history:
            st.download_button(
                "Download chat (.md)",
                chat_to_markdown(st.session_state.history, st.session_state.video_url),
                file_name="youtube_chat.md",
            )

# --- VIDEO INPUT ---
youtube_url = st.text_input("YouTube Video URL:")

if st.button("Process Video"):
    video_id = get_video_id(youtube_url) if youtube_url else None
    if not video_id:
        st.error("Invalid YouTube URL. Please check the link.")
    else:
        try:
            with st.spinner("Downloading transcript and analyzing video..."):
                snippets = fetch_snippets(video_id, language_codes(language))
                bot = VideoChatbot(snippets, k=top_k)
        except TranscriptError as exc:
            st.error(str(exc))
        except Exception as exc:  # e.g. missing or invalid API key
            st.error(f"An error occurred: {exc}")
        else:
            st.session_state.update(
                bot=bot,
                video_id=video_id,
                video_url=youtube_url,
                transcript=snippets_to_text(snippets),
                history=[],
                sources=[],
                summary=None,
            )
            st.success("Video processed successfully! You can now ask questions below.")

if st.session_state.bot:
    st.video(st.session_state.video_url)
    st.session_state.bot.retriever.search_kwargs["k"] = top_k

    col1, col2 = st.columns(2)
    with col1:
        if st.button("Summarize video"):
            with st.spinner("Summarizing..."):
                st.session_state.summary = st.session_state.bot.summarize(
                    st.session_state.transcript
                )
    if st.session_state.summary:
        st.markdown(st.session_state.summary)
    with st.expander("Show Raw Transcript"):
        st.write(st.session_state.transcript)
        with col2:
            st.download_button(
                "Download transcript (.txt)",
                st.session_state.transcript,
                file_name=f"{st.session_state.video_id}_transcript.txt",
            )
elif youtube_url:
    st.info("👆 Click 'Process Video' to initialize the chatbot.")

# --- CHAT INTERFACE ---
st.divider()


def show_sources(docs):
    with st.expander("Sources from the video"):
        for doc in docs:
            start = doc.metadata.get("start", 0)
            link = timestamp_link(st.session_state.video_id, start)
            st.markdown(f"**[{format_timestamp(start)}]({link})** — {doc.page_content[:300]}…")


if st.session_state.bot:
    # replay earlier messages
    for (question, answer), docs in zip(st.session_state.history, st.session_state.sources):
        st.chat_message("user").write(question)
        with st.chat_message("ai"):
            st.write(answer)
            show_sources(docs)

    user_question = st.chat_input("Ask a question about the video...")
    if user_question:
        st.chat_message("user").write(user_question)
        with st.chat_message("ai"):
            with st.spinner("Thinking..."):
                try:
                    answer, docs = st.session_state.bot.ask(
                        user_question, st.session_state.history
                    )
                except Exception as exc:
                    st.error(f"Could not get an answer: {exc}")
                else:
                    st.write(answer)
                    show_sources(docs)
                    st.session_state.history.append((user_question, answer))
                    st.session_state.sources.append(docs)

# --- USAGE / COST (drawn last so it includes this run's model calls) ---
if usage_box is not None and st.session_state.bot:
    usage = st.session_state.bot.usage
    with usage_box.container():
        st.metric("Estimated cost", usage.cost_label())
        st.caption(
            f"{usage.total_tokens:,} tokens · {usage.requests} model calls "
            f"({usage.embedding_tokens:,} embedding, {usage.input_tokens:,} in, "
            f"{usage.output_tokens:,} out). Estimate only; see README."
        )
