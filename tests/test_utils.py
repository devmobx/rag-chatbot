from app.core.embeddings import chunk_text


def test_chunk_text_splits_correctly():
    text = "a" * 600
    chunks = chunk_text(text, chunk_size=500, overlap=50)
    assert len(chunks) == 2


def test_chunk_text_filters_short_chunks():
    chunks = chunk_text("short", chunk_size=500, overlap=50)
    assert chunks == []


def test_chunk_text_overlap():
    text = "a" * 1000
    chunks = chunk_text(text, chunk_size=500, overlap=100)
    assert len(chunks) == 3
