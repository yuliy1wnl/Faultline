# Faultline

> Paste a traceback. Get the root cause, location, and fix — instantly.

![Faultline Demo](demo.gif)

**[Try it live →](https://faultline-nine.vercel.app)**

---

## What it does

Faultline is a bug localization agent for public Python repositories. Give it a GitHub URL and a Python traceback — it indexes the codebase, retrieves the relevant code, and tells you exactly where the bug is and why it's happening.

It doesn't just explain the error type. It finds the specific function, the specific line, and gives you a concrete fix.

---

## How it works

```
GitHub URL + Traceback
        ↓
   Parse traceback → extract files, functions, error type
        ↓
   Query Qdrant → filtered search on crash file + broad semantic search
        ↓
   GPT-4o reasons over retrieved chunks
        ↓
   Needs more context? → re-query with follow-up (max 3 iterations)
        ↓
   Root cause · Location · Explanation · Fix
```

**Indexing pipeline:**
- Clones the public repo via git
- Walks all `.py` files
- Chunks using AST parsing via tree-sitter — function and class boundaries, not arbitrary line splits
- Embeds with Azure OpenAI `text-embedding-3-small`
- Stores in Qdrant Cloud with deterministic chunk IDs — re-indexing is idempotent, no duplicates

**Agent loop (LangGraph):**
- Parses traceback to extract symbols — file names, function names, error type
- Retrieves relevant chunks via hybrid search — file-filtered + broad semantic
- GPT-4o analyzes retrieved context and traceback
- If more context is needed, agent generates a follow-up query and retrieves again
- Stops when confident or after 3 iterations

---

## Tech stack

| Layer | Technology |
|---|---|
| Agent | LangGraph, GPT-4o (Azure OpenAI) |
| Embeddings | text-embedding-3-small (Azure OpenAI) |
| Vector DB | Qdrant Cloud |
| AST Chunking | tree-sitter |
| Backend | FastAPI |
| Frontend | Next.js |
| Hosting | Render (backend) · Vercel (frontend) |

---

## Evaluation

Evaluated against 5 synthetic bugs — correctly identified file, line number, root cause, and fix in all cases.

| # | Error Type | File | Line | Root Cause | Fix |
|---|---|---|---|---|---|
| 1 | ZeroDivisionError | ✓ | ✓ | ✓ | ✓ |
| 2 | KeyError | ✓ | ✓ | ✓ | ✓ |
| 3 | AttributeError | ✓ | ✓ | ✓ | ✓ |
| 4 | IndexError | ✓ | ✓ | ✓ | ✓ |
| 5 | TypeError | ✓ | ✓ | ✓ | ✓ |

---

## Limitations

- **Public repos only** — private repo access requires OAuth and introduces security concerns that are out of scope
- **Python only** — AST chunking uses tree-sitter Python grammar; other languages need separate grammars and traceback parsers
- **Single-file bugs** — works best when the crashing code is in the indexed repo; validation errors or framework-level bugs without user code in the traceback will produce general explanations rather than precise localization
- **Indexing is synchronous** — large repos may take several minutes to index; async job processing is a planned improvement

---

## Run locally

**Backend:**
```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Create `.env` in `backend/`:
```
AZURE_OPENAI_API_KEY=
AZURE_OPENAI_ENDPOINT=
AZURE_OPENAI_EMBEDDING_DEPLOYMENT=
AZURE_OPENAI_DEPLOYMENT=
QDRANT_URL=
QDRANT_API_KEY=
```

```bash
python -m uvicorn main:app --reload
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

Update `API` in `frontend/app/analyze/page.tsx` to `http://localhost:8000`.

---

## Author

**yuliy1wnl** · [GitHub](https://github.com/yuliy1wnl)
