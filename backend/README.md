# MindCare AI Backend

FastAPI backend for the MindCare AI final-year project. It provides
authentication, chat, mood and journal APIs, PostgreSQL persistence, three
text-classification models, and a retrieval-augmented chat pipeline.

## Architecture

```text
Streamlit frontend
    -> FastAPI routes (JSON over HTTP)
    -> services (auth, chat, privacy, crisis handling)
    -> PostgreSQL and/or AI components

Chat AI:
message -> crisis checks -> privacy redaction -> classifiers
        -> FAISS retrieval -> language-specific prompt -> local Ollama LLM
```

The frontend does not connect directly to PostgreSQL. It sends HTTP requests to
this backend. Speech recognition is handled by the frontend; the backend receives
the recognized text through `/chat`. There is no backend `/voice` endpoint.

## Main folders

- `app/api/`: FastAPI route handlers and authentication dependencies.
- `app/core/`: Environment configuration and password/JWT helpers.
- `app/database/`: PostgreSQL connection pool and Pydantic request schemas.
- `app/services/`: Authentication, chat/RAG orchestration, crisis support, and
  privacy helpers.
- `app/ai/`: Production inference, RAG/LLM components, and development/evaluation
  utilities.
- `models/`: Local exported classifier weights and tokenizer files loaded at
  runtime. These are large binary artifacts and are not recreated by starting
  FastAPI.
- `datasets/`: Local classifier splits and CounselChat data used for training,
  evaluation, or RAG preparation.
- `knowledge_base/`: RAG reference PDFs, URLs, and the saved FAISS index.
- `notebooks/`: Colab training/model-comparison notebooks.
- `evaluation/`: Model comparison reports and chat latency/evaluation results.
- `scripts/`: Explicit dataset-download and vector-store-rebuild commands.
- `tests/`: Backend API and utility tests.

## Production classifiers

The live predictors load local artifacts; they do not train models during API
requests.

| Task | Production model | Artifact directory | Selection evidence |
| --- | --- | --- | --- |
| Emotion (6 classes) | DAIR-AI DistilBERT | `models/emotion_dair_ai_production_model/` | Highest validation Macro-F1 (0.9136) |
| Stress (2 classes) | DeBERTa-v3-base | `models/stress_production_model/` | Highest validation Macro-F1 (0.8437) |
| Depression (2 classes) | RoBERTa-base | `models/depression_production_model/` | Highest validation Macro-F1 (0.9826) |

The active stress inference file is `app/ai/stress_detection/predict.py`. The
stress comparison and training work is retained in
`notebooks/stress_3_model_comparison.ipynb`; obsolete local training and
data-preparation helpers were removed because they were not used by the API.
These evaluation scores are dataset results, not clinical validation or
diagnoses.

## Requirements and setup

Use Python 3.10, PostgreSQL, and a local Ollama installation. From the `backend`
directory, create and activate a virtual environment, then install dependencies:

```powershell
py -3.10 -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Create/configure the PostgreSQL database and ensure the application's base tables
(`users`, `messages`, `mood`, and `journal`) exist. `schema.sql` is an additive
migration for conversations, reset/verification records, foreign keys, and
indexes; it is not a complete fresh-database schema.

Create a local `.env` based on `.env.example`. Set at least the database
connection values and a stable, long random `JWT_SECRET_KEY`. Configure
`SENDER_EMAIL` and `SENDER_PASSWORD` for SMTP password-reset email. Do not commit
real credentials. The current development JWT fallback is not a substitute for
a configured stable secret.

The chat service expects the local Ollama model configured in
`app/ai/llm/llm.py` (`llama3.2:1b`). Install/start Ollama and make that model
available before using chat. To load chat models during FastAPI startup, set
`CHAT_PRELOAD_MODELS=1`; otherwise, the chat stack loads on the first chat
request and that first request may take longer.

## Run and inspect the API

Run commands from the `backend` directory:

```powershell
uvicorn app.main:app --reload
```

- API base URL: `http://127.0.0.1:8000`
- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

Docker Compose is not required for Swagger or for starting FastAPI. The former
`docker-compose.yml` was empty and had no project references; it has been removed.

See [API_DOCUMENTATION.md](API_DOCUMENTATION.md) for routes, authentication
requirements, and request examples.

## Rebuild the RAG index

The runtime loads the saved FAISS index from `knowledge_base/vector_store/`.
Rebuild it explicitly when reference material changes:

```powershell
python scripts/rebuild_vector_store.py
```

That script indexes PDFs and URLs. The modular pipeline in
`app/ai/rag/pipeline.py` can also include processed CounselChat documents.
Only rebuild from trusted files because the saved LangChain store includes
Python-serialized metadata.

## Tests

From the `backend` directory:

```powershell
python -m pytest
```

## Safety and scope

The classifiers produce text-based predictions, not medical diagnoses or
clinically validated risk scores. Crisis handling uses phrase-based rules and
prewritten support information; it is not a crisis service or a replacement for
professional care.
