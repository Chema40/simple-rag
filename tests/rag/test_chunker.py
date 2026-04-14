from app.rag.chunker import TextChunker


def test_chunker_splits_text_with_overlap():
    chunker = TextChunker(chunk_size=10, chunk_overlap=2)
    text = "abcdefghijklmnopqrstuvwxyz"

    chunks = chunker.split(document_id="doc-1", text=text)

    assert len(chunks) == 4
    assert chunks[0].text == "abcdefghij"
    assert chunks[1].text.startswith("ijkl")
    assert chunks[0].metadata["end"] > chunks[1].metadata["start"]


def test_chunker_is_stable_for_same_input():
    chunker = TextChunker(chunk_size=12, chunk_overlap=3)
    text = "texto estable para validar ids"

    left = chunker.split(document_id="doc-1", text=text)
    right = chunker.split(document_id="doc-1", text=text)

    assert [chunk.chunk_id for chunk in left] == [chunk.chunk_id for chunk in right]
