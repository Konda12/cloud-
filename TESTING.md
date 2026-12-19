# Validation status

- `app.py`, `voice_video/backend/main.py`, and `voice_video/backend/video_signaling.py` pass Python syntax compilation (`py_compile`).
- FastAPI app import smoke test passes; app title is `AI HomeChef India Video Signaling`.
- Streamlit microphone, browser TTS, audio/video playback require interactive browser testing on the user's machine.
- React TypeScript components are included as source but a React package manifest/build pipeline is not bundled in this Streamlit-first ZIP; integrate them into a React frontend and run a frontend build before deployment.
- Two-party WebRTC calls have not been end-to-end tested. Configure TURN, HTTPS/WSS and authentication before public use.


## AI / Hindsight integration checks

- `homechef_ai.py` compiles and includes deterministic tests for bank ID sanitization and local recipe retrieval.
- FastAPI `/health` exposes provider configuration booleans without exposing secrets.
- FastAPI `/api/assistant` now invokes OpenAI in a worker thread and returns a clear 503 when the OpenAI key is not configured.
- Hindsight recall/retain are only called when the user enables the memory checkbox; memory failures are logged and do not prevent an otherwise successful AI answer.
- A live cloud test requires valid OpenAI and Hindsight Cloud keys in a local `.env`; no keys are bundled in this ZIP.
