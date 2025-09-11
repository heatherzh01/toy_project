# Sex Education Bot (Offline-first, LGBTQ+ friendly)

MVP that runs fully offline with open-source models.

## Quickstart

1. Install Python 3.11+
2. Create env:
```bash
python -m venv .venv && source .venv/bin/activate
pip install -e .[llama,embeddings]
```
3. Prepare models:
- Put GGUF models in `./models` (e.g., `models/llama-3.2-1b.gguf`)
- Embeddings run via `sentence-transformers` locally

4. Start Chroma and API (Docker):
```bash
docker compose -f container/docker-compose.yml up --build
```
Or locally:
```bash
uvicorn server:app --host 0.0.0.0 --port 8000 --reload
```

## Ingest
```bash
bash scripts/ingest_example.sh
```

## Chat
POST `/chat` with JSON:
```json
{"session_id":"s1","user_msg":"What is consent?","offline_first":true}
```

Response includes `answer`, `citations`, `safety_flags`, `model_info`.

## Privacy & Safety
- No medical diagnosis. Offline-first. Local encrypted storage.
- Safety routing for minors and crisis indicators.

## Roadmap
- Switch to pgvector/Postgres
- Add WebAuthn/Passkeys
- Dashboard for evaluations
