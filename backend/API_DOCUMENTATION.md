# MindCare AI Backend API

Base URL: `http://127.0.0.1:8000`

Start the backend from the `backend` directory:

```powershell
uvicorn app.main:app --reload
```

Interactive API documentation is provided by FastAPI at
`http://127.0.0.1:8000/docs`; ReDoc is at `http://127.0.0.1:8000/redoc`.
Use Swagger's **Authorize** control and enter the access token returned by
`POST /auth/login` or `POST /auth/register` to call protected routes.

## Authentication

Protected endpoints require:

```http
Authorization: Bearer <access_token>
```

### `POST /auth/register` — public

Request:

```json
{
  "username": "Alex",
  "email": "alex@example.com",
  "password": "at-least-8-characters"
}
```

Creates an account and returns the user fields plus `access_token`. Passwords
must contain at least eight characters. A duplicate email returns `409`. The
backend route itself does not verify a signup email code.

### `POST /auth/login` — public

Request:

```json
{
  "email": "alex@example.com",
  "password": "at-least-8-characters"
}
```

Returns the user fields and a JWT access token. Invalid credentials return `401`.

### `POST /auth/forgot-password` — public

Request: `{"email": "alex@example.com"}`. Creates a time-limited reset code and
sends it using backend SMTP configuration.

### `POST /auth/reset-password` — public

Request:

```json
{
  "email": "alex@example.com",
  "code": "123456",
  "new_password": "a-new-password"
}
```

The new password must have at least eight characters. Invalid or expired codes
return `400`.

### `GET /auth/me` — public placeholder

Currently returns a message directing the frontend to use its authenticated
session. It does not return the current user's details.

### `GET /auth/user?email=...` — currently public

Returns basic account fields (`id`, `username`, `email`, `is_admin`) for the
matching email. This route currently has no authentication dependency.

## Health and classifier routes

| Method and path | Authentication | Purpose |
| --- | --- | --- |
| `GET /` | Public | Basic backend-running message |
| `GET /health` | Public | Returns `{"status": "ok"}` |
| `GET /v1/models` | Public | Compatibility/health probe; returns a fixed model-list entry |
| `POST /predict` | Public | Runs emotion, stress, and depression classifiers |

### `POST /predict`

Request:

```json
{
  "text": "I feel worried and overwhelmed."
}
```

Response shape:

```json
{
  "emotion": "fear",
  "emotion_confidence": 80.0,
  "stress": "Stress",
  "stress_confidence": 80.0,
  "depression": "No Depression",
  "depression_confidence": 80.0
}
```

The values above illustrate the response format only. Confidence values are
model outputs, not calibrated clinical probabilities.

## Chat routes

### `POST /chat` — JWT required

Runs crisis checks, privacy redaction, text classifiers, RAG retrieval, and the
local LLM. Optional conversation history is a list of `{role, content}` objects.

Request:

```json
{
  "message": "I am worried about my exams.",
  "history": [
    {"role": "user", "content": "My exams are next week."},
    {"role": "assistant", "content": "Which subject worries you most?"}
  ]
}
```

Normal responses include `response`, `crisis`, `severity`, and classifier labels
and confidence fields. For crisis responses, classifier labels are `null` and
confidence values are `0`; the LLM is bypassed.

### `POST /demo/chat` — public

Uses the shared chat pipeline without a signed-in user or personal mood/journal
context. It accepts the same `message` and optional `history` shape. Response:

```json
{
  "response": "A generated reply.",
  "crisis": false,
  "severity": null
}
```

There is no backend `/voice` route. Send recognized speech as text to `/chat` or
`/demo/chat`.

## User data routes — JWT required

| Method and path | Request or result |
| --- | --- |
| `POST /mood` | Body `{"mood": "Happy"}`; creates a mood record |
| `GET /mood` | Returns the signed-in user's mood records |
| `POST /journal` | Body `{"entry": "..."}`; creates a journal entry |
| `GET /journal` | Returns the signed-in user's journal entries |
| `POST /activity` | Body `{"action_type": "...", "page_name": "...", "details": ""}` |
| `POST /conversations` | Body `{"title": "New Chat"}`; title is optional |
| `GET /conversations` | Lists the signed-in user's conversations |
| `POST /conversations/{conversation_id}/messages` | Body `{"role": "user", "content": "..."}`; stores a message |
| `GET /conversations/{conversation_id}/messages` | Lists messages for that conversation |
| `GET /history/messages` | Lists the signed-in user's messages across conversations |
| `POST /conversations/{conversation_id}/rename` | Body `{"title": "Updated title"}` |
| `DELETE /conversations/{conversation_id}` | Deletes the signed-in user's conversation |

The backend redacts common email, phone, and CNIC-like patterns before storing
message and activity text. Redaction is best-effort, not guaranteed anonymization.

## Admin and user-record routes

These routes require a valid JWT. `GET /admin/users` additionally requires the
admin claim. The user-specific message, mood, journal, and activity routes allow
the record owner or an administrator.

| Method and path | Purpose |
| --- | --- |
| `GET /admin/users` | Lists account summaries; admin only |
| `GET /admin/messages?user_id={id}` | Reads a user's messages |
| `GET /admin/moods?user_id={id}` | Reads a user's mood records |
| `GET /admin/journals?user_id={id}` | Reads a user's journal records |
| `GET /admin/activity?user_id={id}&limit=50` | Reads activity records; default limit is 50 |

## Common errors and operational notes

- `400`: invalid reset request, password, or reset code.
- `401`: missing, invalid, or expired JWT; or invalid login credentials.
- `403`: the authenticated user lacks permission for the requested record.
- `404`: requested account or conversation was not found.
- `409`: signup email already exists.
- `422`: request JSON does not match the required schema.

The backend requires an available PostgreSQL database and the local model files.
Chat also requires the configured local Ollama model. Set a stable
`JWT_SECRET_KEY`; do not rely on the generated development fallback for tokens
that need to remain valid across requests or restarts.

The chat crisis guardrail is phrase-based and the classifiers are not medical
diagnostic tools. Use the responses as wellbeing support, not clinical advice.
