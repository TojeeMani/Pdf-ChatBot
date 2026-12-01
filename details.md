# PDF ChatBot: Project Progress

| | |
|---|---|
| **Goal** | Learn AI engineering by building a "Chat with Your Notes" app |
| **Repository** | https://github.com/TojeeMani/Pdf-ChatBot |
| **Live app** | https://pdf-chatbot-ju5kyjrasnrx5hmdvjfmge.streamlit.app/ |
| **Last updated** | 1 December 2026 |
| **Code reviewed at commit** | `62b5616` |

## 1. What the project does

You upload a PDF and ask a question. The app finds the most relevant passages, sends them to a language model, and shows the answer with the source pages. This technique is called **RAG** (retrieval-augmented generation).

```text
PDF -> extract text -> split into chunks -> create embeddings
                                                  |
Question -> create embedding -> find the 20 closest chunks
                                                  |
                                 rerank and keep the best 4
                                                  |
                          chunks + question -> LLM -> answer + sources
```

## 2. Tech stack

| Part | Tool |
|---|---|
| Language | Python |
| PDF text extraction | `pypdf` |
| Embeddings and search | `sentence-transformers` (`multi-qa-MiniLM-L6-cos-v1`) |
| Reranking | `cross-encoder/ms-marco-MiniLM-L-6-v2` |
| Language model | `openai/gpt-oss-20b` through the Groq API |
| Web page | Streamlit |
| Hosting | Streamlit Community Cloud |
| Version control | Git and GitHub |

## 3. Current files

| File | Purpose |
|---|---|
| `main.py` | PDF loading, chunking, search, AI answer, and terminal chat |
| `app.py` | Web page: upload, chat history, expandable sources |
| `requirements.txt` | Libraries needed for hosting (CPU version of PyTorch requested) |
| `.devcontainer/devcontainer.json` | Dev container setup |
| `.gitignore` | Keeps `.venv`, cache files and PDFs out of new commits |
| `details.md` | This progress record |

## 4. Current settings

| Setting | Value | Meaning |
|---|---|---|
| `CHUNK_SIZE` | 180 | Words per chunk |
| `OVERLAP` | 30 | Words shared by neighbouring chunks |
| `CANDIDATES` | 20 | Chunks checked by the reranker |
| `TOP_K` | 4 | Chunks sent to the model |
| `temperature` | 0 | Reduces random variation in answers |

## 5. What I have done

### Step 1: Search a PDF by meaning
- [x] Created a virtual environment (`.venv`)
- [x] Read PDF text page by page with `pypdf`
- [x] Split text into overlapping chunks, keeping page numbers
- [x] Created embeddings and searched for the closest chunks
- [x] Tested in the terminal (my PDF produced 79 chunks)

The first embedding model was `all-MiniLM-L6-v2`.

### Step 2: Add AI answers locally
- [x] Installed Ollama and used the `llama3.2` model
- [x] Got answers in the terminal

### Step 3: Improve answers
- [x] Changed the embedding model to `multi-qa-MiniLM-L6-cos-v1`
- [x] Rewrote the instruction so the model can combine passages and give partial answers
- [x] Set `temperature` to 0

The effect of these changes has not been measured yet.

### Step 4: Build the web page
- [x] Created `app.py` with PDF upload and chat
- [x] Added an expandable **Sources** section
- [x] Cached the model and the PDF index

### Step 5: Publish and deploy
- [x] Pushed the code to GitHub
- [x] Replaced Ollama with the Groq API for hosting
- [x] Added `requirements.txt`
- [x] Deployed to Streamlit Community Cloud
- [x] Tested the live app and confirmed it works

### Step 6: Add reranking
- [x] Retrieve 20 candidate chunks by embedding similarity
- [x] Rerank them with a cross-encoder and keep the best 4
- [x] Loaded the reranker only once with `lru_cache`
- [x] Confirmed it works and pushed it to GitHub

The change in accuracy has not been measured yet.

### Repository cleanup
- [x] Added `.gitignore`
- [x] Removed `__pycache__` and `notes.pdf` from the latest version of the repository

## 6. Problems I solved

| Problem | Cause | Fix |
|---|---|---|
| `No module named 'pypdf'` | Library not installed in `.venv` | `python -m pip install pypdf sentence-transformers` |
| `No such file or directory: 'notes.pdf'` | Python could not find the PDF | Pointed the command at an existing PDF |
| `'ollama' is not recognized` | Terminal could not find Ollama | Installed Ollama or reopened the terminal |
| `model 'llama3.2' not found` | Model not downloaded | `ollama pull llama3.2` |
| "I don't know" to vague questions | "this" names no topic to search for | Ask specific questions |
| GitHub authentication failed | Password login is not supported for Git | Signed in with a supported method and pushed |
| API key not recognized in PowerShell | Quotes were missing | `$env:GROQ_API_KEY="..."` |

## 7. How to run it

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
$env:GROQ_API_KEY="your_key_here"
streamlit run app.py
```

Terminal version: `python main.py notes.pdf`

On Streamlit Cloud, the key goes in **Settings > Secrets**.

## 8. What I learned
- How RAG works: retrieve first, then generate
- Embeddings and semantic search
- Why chunk size, overlap and the number of chunks matter
- Writing instructions for a language model
- Running a model locally compared with calling a hosted API
- Deploying a Python app and keeping API keys out of code

## 9. Known limitations
- Cannot summarize a whole PDF, because only 4 chunks reach the model
- Does not use earlier questions when answering a follow-up
- Cannot read scanned pages or text inside images
- Retrieved PDF text is sent to Groq
- The free API allowance is shared by everyone using the app

## 10. To do

### Fix soon
- [ ] Revoke the Groq key that was shared in a chat, and use a new one (confirm)
- [ ] Check whether `notes.pdf` should be public. It is still in the GitHub history
- [x] Remove `__pycache__` from the repository and add a `.gitignore`
- [ ] In `devcontainer.json`, change `streamlit run main.py` to `streamlit run app.py`
- [ ] Update the text at the top of `main.py`, which still mentions Ollama
- [ ] Remove the duplicate `sentence_transformers` import in `main.py`

### Improve
- [ ] Confirm the live app says it doesn't know for a question outside the PDF
- [ ] Add a `README.md`
- [ ] Write 20 test questions and record the accuracy
- [ ] Compare `CHUNK_SIZE`, `CANDIDATES` and `TOP_K` values
- [ ] Try hybrid search
- [ ] Record a short demo video

## 11. Update log

Add an entry only after a change has been tested and works.

| Date | Change | How it was checked |
|---|---|---|
| 1 Dec 2026 | Initial project built, pushed and deployed | Terminal output during development; repository code reviewed. Live app not independently tested |
| 1 Dec 2026 | Live app confirmed working | My own test of the deployed app |
| 1 Dec 2026 | Repository cleanup | Latest repository files checked |
| 1 Dec 2026 | Added reranking (20 candidates, best 4) | My own test; code checked at commit `62b5616`. Accuracy not measured |
