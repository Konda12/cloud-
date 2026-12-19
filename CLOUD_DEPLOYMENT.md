# Cloud deployment (no local Python installation)

This build is configured for a single Render web service: Render builds the React/Vite frontend and runs the FastAPI backend. FastAPI serves the built website and `/api` from the same origin. SQLite is stored on the Render persistent disk at `/var/data/homechef.db`.

## Deploy
1. Push this folder to a **new private GitHub repository** (do not overwrite an older prototype repository).
2. In Render, choose **New + → Blueprint** and connect that repository.
3. Render reads `render.yaml`. Create the service.
4. In the Render service's Environment settings, add the new `OPENAI_API_KEY` and `HINDSIGHT_API_KEY` values. Do not put keys in GitHub or in frontend variables.
5. Wait for the build and deploy to finish. Open the `onrender.com` URL shown by Render.
6. Open `/health` on that URL. Confirm `status` is `ok` and `ai.hindsight_configured` is true. Then test a cooking conversation with the remember checkbox enabled.

Notes: The Render Starter service and persistent disk may incur charges. Keep the API keys private. This is a demo deployment scaffold, not a production-secured multi-user launch; admin endpoints currently need authentication before public use.
