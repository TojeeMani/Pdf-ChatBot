"""Fast tests for main.py. No API key, PDF or model download needed."""
from types import SimpleNamespace

import main


def fake_pdf(monkeypatch, page_texts):
    """Replace the PDF reader with fake pages."""
    pages = [SimpleNamespace(extract_text=lambda t=t: t) for t in page_texts]
    monkeypatch.setattr(main, "PdfReader", lambda path: SimpleNamespace(pages=pages))


def test_chunks_keep_page_numbers(monkeypatch):
    fake_pdf(monkeypatch, ["first page", "second page"])
    assert main.load_chunks("x.pdf") == [
        {"page": 1, "text": "first page"},
        {"page": 2, "text": "second page"},
    ]


def test_long_page_is_split_with_overlap(monkeypatch):
    words = [f"w{i}" for i in range(main.CHUNK_SIZE * 2)]
    fake_pdf(monkeypatch, [" ".join(words)])
    chunks = [c["text"].split() for c in main.load_chunks("x.pdf")]

    assert len(chunks) > 1
    assert all(len(c) <= main.CHUNK_SIZE for c in chunks)
    assert chunks[0][-main.OVERLAP:] == chunks[1][:main.OVERLAP]
    assert chunks[-1][-1] == words[-1]  # no text lost at the end


def test_empty_pages_give_no_chunks(monkeypatch):
    fake_pdf(monkeypatch, ["", None])
    assert main.load_chunks("x.pdf") == []


def test_search_returns_best_reranked_chunks(monkeypatch):
    chunks = [{"page": i, "text": str(i)} for i in range(10)]
    hits = [{"corpus_id": i} for i in range(10)]
    monkeypatch.setattr(main.util, "semantic_search", lambda *a, **k: [hits])
    # Fake reranker: a higher number in the text means a higher score.
    reranker = SimpleNamespace(predict=lambda pairs: [int(text) for _, text in pairs])
    monkeypatch.setattr(main, "load_reranker", lambda: reranker)
    model = SimpleNamespace(encode=lambda *a, **k: None)

    found = main.search("question", model, chunks, None)

    assert [c["page"] for c in found] == list(range(9, 9 - main.TOP_K, -1))


def test_answer_sends_question_and_notes(monkeypatch):
    sent = {}

    def create(**kwargs):
        sent.update(kwargs)
        message = SimpleNamespace(content="fake answer")
        return SimpleNamespace(choices=[SimpleNamespace(message=message)])

    client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create)))
    monkeypatch.setattr(main, "Groq", lambda: client)

    reply = main.answer("What is RAG?", [{"page": 3, "text": "RAG notes"}])

    assert reply == "fake answer"
    prompt = sent["messages"][-1]["content"]
    assert "[page 3] RAG notes" in prompt
    assert "What is RAG?" in prompt
