"""Web page for chatting with a PDF. Keep this file next to main.py.

Install:  python -m pip install streamlit
Run:      streamlit run app.py
"""
from pathlib import Path
import streamlit as st
from sentence_transformers import SentenceTransformer

from main import answer, load_chunks, search


@st.cache_resource
def load_model():
    """Load the embedding model once, not on every click."""
    return SentenceTransformer("multi-qa-MiniLM-L6-cos-v1")


@st.cache_data(show_spinner="Reading your PDF...")
def index_pdf(file):
    """Split the PDF and embed it once per uploaded file."""
    chunks = load_chunks(file)
    if not chunks:
        return [], None
    texts = [c["text"] for c in chunks]
    return chunks, load_model().encode(texts, convert_to_tensor=True)


st.title("Chat with Your Notes")
agent_dir = Path(__file__).parent / "agents"
agents = {p.stem: p for p in agent_dir.glob("*.md")}
choice = st.sidebar.selectbox("Choose an agent", ["default", *sorted(agents)])
style = "" if choice == "default" else agents[choice].read_text(encoding="utf-8")
file = st.file_uploader("Upload a PDF", type="pdf")

if file is None:
    st.info("Upload a PDF to begin.")
    st.stop()

# Start a fresh chat when a different file is uploaded.
if st.session_state.get("file_id") != file.file_id:
    st.session_state.file_id = file.file_id
    st.session_state.history = []

chunks, embeddings = index_pdf(file)
if not chunks:
    st.error("No text found. A scanned PDF needs OCR first.")
    st.stop()

for message in st.session_state.history:
    with st.chat_message(message["role"]):
        st.markdown(message["text"])

question = st.chat_input("Ask about your PDF")
if question:
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            found = search(question, load_model(), chunks, embeddings)
            reply = answer(question, found, style)
        st.markdown(reply)
        with st.expander("Sources"):
            for c in found:
                st.write(f"**Page {c['page']}:** {c['text']}")

    st.session_state.history += [
        {"role": "user", "text": question},
        {"role": "assistant", "text": reply},
    ]