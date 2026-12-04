# WebRAG Assistant — Source-Aware Retrieval API

A lexical retrieval component over text chunks that have already been extracted from web pages. It ranks relevant passages and returns source identifiers, URLs, and matched terms.

## Implemented

- Validate non-empty text chunks and absolute HTTP(S) source URLs.
- Reject duplicate source IDs and unsafe URL schemes.
- Tokenize question and passage text and rank by query-term coverage.
- Return top-k passages with matched terms and source metadata.
- Expose question and top-k controls through FastAPI.

The current service does not fetch arbitrary websites, parse HTML, create embeddings, use FAISS or LangChain, or generate LLM answers. It searches only text supplied by the caller.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
pytest -q
```

## Run the API

```bash
uvicorn webrag_url_qa_assistant.api:app --reload
```

Open http://127.0.0.1:8000/docs.

## Example

POST /analyze accepts records with source_id, url, and text, plus question and top_k.

## Limitations

No live URL fetching, HTML extraction, chunking, embeddings, reranking, answer generation, citation validation, or retrieval benchmark is included. Example content is synthetic.

## License

MIT