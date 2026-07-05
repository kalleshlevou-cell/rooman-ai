# Rooman Project — Knowledge Base CLI

This workspace is focused on a single command-line Knowledge Base agent that indexes company documents (TXT and PDF) and answers user queries using semantic retrieval.

Key features
- Index plain-text (`.txt`) files and extract text from `.pdf` files (cached as `.txt`).
- Lightweight RAG-style retrieval using `sentence-transformers` embeddings (embedding model: `all-MiniLM-L6-v2`).
- Simple interactive CLI: `python main.py` opens a prompt; `python main.py "your question"` answers a single query.

---

## Quickstart

1. Create and activate a virtual environment

```powershell
python -m venv venv
venv\Scripts\activate
```

2. Install dependencies

```powershell
pip install -r requirements.txt
```

3. Add documents

Place `*.txt` or `*.pdf` documents under `data/company_docs/`. PDFs will be extracted and a `.txt` cache file will be created next to each PDF on first indexing.

4. Run the Knowledge Base

```powershell
python main.py            # interactive prompt
python main.py "What is our mission?"  # single-query mode
python main.py --interactive  # explicit interactive
```

---

## Notes & Troubleshooting

- If you see HF Hub unauthenticated warnings on first model download, set `HF_TOKEN` (recommended) or silence warnings by exporting these environment variables before running:

```powershell
setx HF_HUB_DISABLE_SYMLINKS_WARNING 1
setx HF_HUB_DISABLE_IMPLICIT_TOKEN 1
setx HF_HUB_DISABLE_TELEMETRY 1
setx HF_HUB_DISABLE_UPDATE_CHECK 1
setx HF_HUB_DISABLE_PROGRESS_BARS 1
setx TQDM_DISABLE 1
setx HF_HUB_VERBOSITY error
setx TRANSFORMERS_VERBOSITY error
```

- Large PDF collections may take time to extract and index; extracted `.txt` files are written to cache to speed subsequent runs.

---

## Project Layout (trimmed)

```
.
├── main.py                # KB-only CLI entrypoint
├── requirements.txt
├── data/
│   └── company_docs/      # Put .txt or .pdf files here
├── src/
│   ├── core/
│   │   ├── rag.py
│   │   └── pdf_utils.py
│   └── ops/
│       └── knowledge_base.py
```

---

## Dependencies

See `requirements.txt`. Key packages include `sentence-transformers`, `pdfminer.six`, and `rich`.

---

If you want, I can also:
- Add a `--reindex` flag to force PDF re-extraction for all files.
- Add a small test verifying PDF extraction and indexing.
- Package the project with `pyproject.toml` and CI steps.

# rooman-ai
