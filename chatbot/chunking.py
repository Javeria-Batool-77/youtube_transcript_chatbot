"""Splitting a transcript into overlapping, timestamped chunks."""


def chunk_snippets(snippets, chunk_size=1000, overlap=200):
    """Group transcript snippets into chunks, remembering where each starts.

    `snippets` is a list of (text, start_seconds). Returns a list of
    (chunk_text, start_seconds). Neighbouring chunks share roughly `overlap`
    characters so an answer split across a boundary is still retrievable.
    """
    chunks = []
    current = []  # list of (text, start)
    length = 0
    fresh = 0  # snippets added since the last chunk was emitted
    for text, start in snippets:
        text = text.strip()
        if not text:
            continue
        current.append((text, start))
        length += len(text) + 1
        fresh += 1
        if length >= chunk_size:
            chunks.append((" ".join(t for t, _ in current), current[0][1]))
            # keep the tail of this chunk as the start of the next one
            kept, kept_len = [], 0
            for item in reversed(current):
                if kept_len >= overlap:
                    break
                kept.insert(0, item)
                kept_len += len(item[0]) + 1
            current, length, fresh = kept, kept_len, 0
    if fresh:
        chunks.append((" ".join(t for t, _ in current), current[0][1]))
    return chunks
