"""Chat with a PDF.

Install:  python -m pip install pypdf sentence-transformers ollama
Model:    ollama pull llama3.2
Run:      python main.py notes.pdf
"""
from functools import lru_cache
from sentence_transformers import CrossEncoder, SentenceTransformer, util
import sys

from groq import Groq
from pypdf import PdfReader
from sentence_transformers import SentenceTransformer, util

CHUNK_SIZE = 180  # words; this model ignores text beyond its input limit
OVERLAP = 30      # words shared by neighbouring chunks
TOP_K = 4         # passages sent to the AI
CANDIDATES = 20   # passages checked by the reranker
LLM_MODEL = "openai/gpt-oss-20b"

@lru_cache(maxsize=1)
def load_reranker():
    """Load the reranking model only once."""
    return CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")


def load_chunks(path):
    """Step 1 and 2: read each page and split it into overlapping chunks."""
    chunks = []
    for page_number, page in enumerate(PdfReader(path).pages, start=1):
        words = (page.extract_text() or "").split()
        for start in range(0, len(words), CHUNK_SIZE - OVERLAP):
            text = " ".join(words[start:start + CHUNK_SIZE])
            chunks.append({"page": page_number, "text": text})
            if start + CHUNK_SIZE >= len(words):
                break
    return chunks


def search(question, model, chunks, embeddings):
    """Find likely passages, then rerank them."""
    query = model.encode(question, convert_to_tensor=True)
    hits = util.semantic_search(query, embeddings, top_k=CANDIDATES)[0]
    candidates = [chunks[hit["corpus_id"]] for hit in hits]

    pairs = [(question, c["text"]) for c in candidates]
    scores = load_reranker().predict(pairs)
    ranked = sorted(zip(scores, candidates), key=lambda x: x[0], reverse=True)
    return [chunk for _, chunk in ranked[:TOP_K]]


def answer(question, found):
    """Step 5: ask the AI to answer using only the retrieved chunks."""
    context = "\n\n".join(f"[page {c['page']}] {c['text']}" for c in found)
    messages = [
        {
            "role": "system",
                        "content": "You answer questions using the notes provided. "
                       "Combine information from several passages if needed. "
                       "If the notes only partly answer, share what they say "
                       "and mention what is missing. Say I don't know only "
                       "if the notes contain nothing relevant.",
        },
        {"role": "user", "content": f"Notes:\n{context}\n\nQuestion: {question}"},
    ]
    response = Groq().chat.completions.create(
        model=LLM_MODEL, messages=messages, temperature=0
    )
    return response.choices[0].message.content
   

def main():
    if len(sys.argv) != 2:
        sys.exit("Usage: python main.py <file.pdf>")

    chunks = load_chunks(sys.argv[1])
    if not chunks:
        sys.exit("No text found. A scanned PDF needs OCR first.")

    # Step 3: turn every chunk into an embedding.
    model = SentenceTransformer("multi-qa-MiniLM-L6-cos-v1")
    embeddings = model.encode([c["text"] for c in chunks], convert_to_tensor=True)
    print(f"Indexed {len(chunks)} chunks.")

    while True:
        question = input("\nQuestion (press Enter to quit): ").strip()
        if not question:
            break
        found = search(question, model, chunks, embeddings)
        print("\nThinking...")
        print("\n" + answer(question, found))
        pages = sorted({c["page"] for c in found})
        print("\nPages searched:", ", ".join(map(str, pages)))


if __name__ == "__main__":
    main()