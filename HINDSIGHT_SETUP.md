# Hindsight Cloud + AI setup

AI HomeChef uses two separate services:

- **OpenAI** generates cooking answers.
- **Hindsight Cloud** stores and retrieves optional long-term cooking memories.

Hindsight is not the chat model. Both keys are kept on the Python backend; they are never sent to the React browser.

## 1. Create the local environment file

From this project folder, copy `.env.example` to `.env` and fill in your own keys:

```env
OPENAI_API_KEY=your_openai_api_key
OPENAI_BASE_URL=
HOMECOOK_LLM_MODEL=gpt-4o-mini
OPENAI_TIMEOUT_SECONDS=45

HINDSIGHT_API_KEY=your_hindsight_cloud_api_key
HINDSIGHT_BASE_URL=https://api.hindsight.ai
HINDSIGHT_BANK_ID=ai home chef india
HINDSIGHT_TIMEOUT_SECONDS=30
```

Get the Hindsight Cloud key from your Hindsight Cloud account's connection/API-key area. Get the OpenAI key from your OpenAI API account. These are different credentials. Never paste either key into frontend source or commit `.env` to GitHub. `.gitignore` excludes `.env`; `.env.example` contains placeholders only.

## 2. Install backend packages

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

## 3. Start the backend

Run from the project root:

```bash
uvicorn voice_video.backend.main:app --reload --port 8000
```

Check `http://127.0.0.1:8000/health`. The response reports whether the OpenAI and Hindsight keys are configured; it never returns the keys.

## 4. Start the website

In a second terminal:

```bash
cd voice_video/frontend
npm install
npm run dev
```

Open the Vite URL printed by the terminal. Vite proxies `/api` calls to the FastAPI backend on port 8000.

## 5. Enable memory in the website

Open **Voice & video kitchen** or the inline assistant in **Recipe studio**. Turn on **Remember my cooking preferences with Hindsight Cloud**. The toggle is off by default. When enabled, the backend:

1. Retrieves relevant memories from the user's Hindsight bank.
2. Supplies those memories and relevant local recipe catalogue entries to the language model.
3. Generates an answer in English, Telugu or Hindi.
4. Retains the question and answer asynchronously in Hindsight.

The website creates a random profile ID in that browser's local storage and uses a separate Hindsight bank for that profile. Clearing browser storage creates a new profile/bank. This is a lightweight demo identity mechanism, **not authentication**.

## 6. Test the memory connection

With both keys set and the backend running, use the website assistant with memory enabled. Ask it to remember a durable cooking preference, then ask a related question in a later turn. Hindsight retention is asynchronous, so a new memory may take a short time to become searchable.

## Data, privacy and production requirements

- Memory is opt-in in the assistant UI. If the toggle is off, no Hindsight recall or retain call is made.
- The Hindsight bank ID is derived from `HINDSIGHT_BANK_ID` plus the browser profile ID. Do not use a shared bank for unrelated users.
- This configuration uses the existing owner bank `ai home chef india` exactly as requested. It is suitable for a single-owner/private deployment. Before public multi-user deployment, add authentication and per-user bank isolation; do not expose one shared private memory bank to unrelated users.
- Add rate limits, request-size limits, authentication, authorization, secret management, HTTPS, logging redaction, backups and monitoring before production.
- Do not enter passwords, payment data, government IDs or sensitive medical information into cooking chat. AI responses can be wrong; verify food safety and allergy decisions with qualified sources.
- Uploaded audio/video remains a browser preview in this build. This integration does not claim automatic video understanding or speech transcription.

## Troubleshooting

- `OPENAI_API_KEY is missing`: copy `.env.example` to `.env`, add your OpenAI key, restart FastAPI.
- Hindsight not configured: add `HINDSIGHT_API_KEY`, restart FastAPI, and enable memory in the assistant.
- HTTP 503 from `/api/assistant`: OpenAI key or Python dependency configuration is missing.
- HTTP 502 from `/api/assistant`: inspect the FastAPI terminal logs; check network access, model access and provider quota.
- Hindsight errors do not block an AI answer; the backend logs the memory error and continues without memory.
