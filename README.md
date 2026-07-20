# Study Cards API

FastAPI service that turns study material into editable flashcard decks and schedules reviews with the SM-2 algorithm. It is a clean rebuild of a collaborative university prototype: the original repository proved the idea, while this version replaces committed keys, stored user uploads and tightly coupled GPT calls with a small, testable architecture.

The current API is intentionally single-user: it has no authentication or tenant ownership checks and should not be exposed as a public service without them.

## What changed

- uploaded PDF and DOCX files are parsed in memory and are never written to disk;
- generation is behind a provider interface;
- the default heuristic provider works offline and makes the test suite deterministic;
- the optional OpenAI adapter uses the Responses API with structured output;
- database models have ownership-neutral deck/card/progress boundaries;
- review scheduling is isolated from HTTP and persistence;
- configuration comes from environment variables; no private keys or credentials are required for local use.

## Run locally

```bash
cp .env.example .env
docker compose up --build
```

Open `http://localhost:8000/docs`.

Generate a deck without an API key:

```bash
curl -X POST http://localhost:8000/api/v1/decks \
  -H "Content-Type: application/json" \
  -d '{"title":"Spark joins","source_text":"A broadcast join sends a small table to every executor. A sort-merge join shuffles and sorts both sides.","card_count":2}'
```

To use OpenAI, set `FLASHCARDS_GENERATOR=openai` and `OPENAI_API_KEY`. The model is configurable through `OPENAI_MODEL`; the example defaults to `gpt-5.6-luna`, the cost-sensitive GPT-5.6 tier. Tests never call an external model.

## API

- `POST /api/v1/decks` — generate from plain text;
- `POST /api/v1/decks/from-file` — generate from PDF or DOCX, maximum 5 MB;
- `GET /api/v1/decks/{deck_id}` — return a deck and its cards;
- `POST /api/v1/cards/{card_id}/review` — submit quality `0..5` and update the review schedule;
- `GET /health` — readiness check.

## Development

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
python -m pip install -e ".[dev]"
pytest
ruff check .
```

SQLite tables are bootstrapped on startup for the local demo. A long-lived deployment should replace that convenience path with versioned database migrations.

The project does not contain the old database dump, uploaded documents, RSA keys or API credentials. The original contributor history remains in the academic prototype; this repository presents the later clean-room rebuild by Alim Narmamatov and describes its origin explicitly.
