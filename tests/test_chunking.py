from chatbot.chunking import chunk_snippets


def test_chunk_snippets_tracks_start_and_overlap():
    snippets = [(f"sentence number {i} " * 3, float(i * 10)) for i in range(30)]
    chunks = chunk_snippets(snippets, chunk_size=300, overlap=100)
    assert len(chunks) > 1
    assert chunks[0][1] == 0.0
    starts = [s for _, s in chunks]
    assert starts == sorted(starts)
    # overlap: last words of one chunk reappear at the start of the next
    tail = chunks[0][0].split()[-3:]
    assert " ".join(tail) in chunks[1][0]


def test_chunk_snippets_small_input_single_chunk():
    chunks = chunk_snippets([("hello world", 5.0)], chunk_size=1000, overlap=200)
    assert chunks == [("hello world", 5.0)]


def test_chunk_snippets_skips_blank_and_empty():
    assert chunk_snippets([]) == []
    assert chunk_snippets([("   ", 1.0)]) == []
