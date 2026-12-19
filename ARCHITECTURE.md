# Architecture

```text
Streamlit customer UI
  ├── Ingredient parser + alias normalizer
  ├── Recipe discovery and explainable ranking
  ├── Recipe studio / cooking checklist
  ├── Saved recipes / meal planner / shopping list
  └── Chef support request workflow
           |
           v
       SQLite database
  ├── favorites
  ├── chef_requests
  └── chefs (review status)

recipes.json = curated recipe knowledge base
```

## Production extension points
- Replace the local catalogue with PostgreSQL-backed, expert-reviewed recipe records.
- Add an LLM provider behind a server-side service with structured output validation and safety policy.
- Add speech-to-text and text-to-speech adapters for supported Indian languages.
- Add authenticated chef accounts, credential verification, availability and secure chat.
- Add role-based access, audit logs, rate limiting, backups and monitoring.


## AI and Hindsight Cloud request flow

```text
React/Vite assistant (English / Telugu / Hindi)
  └── POST /api/assistant (FastAPI; user profile ID + memory opt-in)
        ├── Hindsight recall (only when user enabled memory)
        ├── Local recipe catalogue lookup (recipes.json)
        ├── OpenAI chat completion (server-side API key)
        └── Hindsight retain (question + answer, asynchronous; only when opted in)
```

`homechef_ai.py` owns provider configuration, per-profile Hindsight bank naming, retrieval, retention, recipe context lookup and prompt construction. The React client never receives provider keys. `app.py` also exposes the same assistant service for the Streamlit interface.

The browser profile ID is a convenience for a local/demo deployment, not an authentication mechanism. A public deployment must use a verified server-side account ID to isolate memory banks.
