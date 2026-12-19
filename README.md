# AI HomeChef India — PDF-only Advanced Build

This ZIP is rebuilt from the uploaded **AI HomeChef India Build 2036 submission**. It does not include or reuse the separate FoodWise project ZIP.

## Features implemented
- Ingredient-first search across a curated Indian recipe catalogue (30 starter recipes).
- Region, meal type, diet and cooking-time filters.
- Explainable pantry match score and missing-ingredient list.
- English and Telugu interface labels; common Telugu ingredient aliases.
- Recipe studio with adjustable servings and guided cooking checklist.
- Saved recipes, weekly meal planner and shopping-list generation.
- Chef-support request queue and prototype chef credential review workflow.
- SQLite persistence for saved recipes, chef requests and chef review status.
- Microphone recording, audio playback and downloadable recordings.
- Browser text-to-speech for recipe steps in English, Telugu and Hindi (device voice availability varies).
- Cooking video upload and playback.
- React Telugu/Hindi/English voice assistant source with speech recognition and speech synthesis.
- React WebRTC live consultation source with room codes, camera/mic controls and screen sharing.
- Runnable FastAPI WebSocket signalling backend for WebRTC setup messages.

## Run locally
Python 3.10+ recommended.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Demo path for judges
1. Discover → enter `rice, tomato, onion, peas` → Find my recipes.
2. Filter by region, meal and diet; compare match percentages.
3. Open a dish → adjust servings → tick guided cooking steps.
4. Save a dish; open Saved recipes.
5. Generate a weekly meal plan and shopping list.
6. Submit a cooking question in Chef support.
7. Open Admin: chef verification to review a sample chef profile and support queue.
8. Open Voice & video kitchen to record audio, play recipe narration, and upload/play a cooking video.
9. For the React voice assistant and live WebRTC calls, follow `VOICE_VIDEO_SETUP.md` and run the FastAPI signaling service.

## Honest implementation notes
This is a functional local prototype. The Streamlit app supports local recording/playback, browser text-to-speech, and cooking-video upload/playback. React source is included for browser speech recognition and live WebRTC calls; the FastAPI signaling backend is runnable. The React components are mounted in the website and the voice assistant calls the FastAPI `/api/assistant` endpoint. Public production use still needs secured authentication and authorization. Production live calls require HTTPS/WSS, authentication, TURN and end-to-end testing. No automatic transcription, AI video analysis, production chef verification, or cloud deployment is claimed.


## VaaniFlow-style voice and video controls
See `VAANIFLOW_ASSISTANTS_INTEGRATION.md`. The VaaniFlow-style React controls have been added under `voice_video/frontend/`; they are designed to be mounted in a React frontend and use the HomeChef assistant callback, not VaaniFlow's kirana-store agent. The existing Streamlit app remains available separately.


## Full website edition
The complete React/Vite website preserving all original Build 2036 sections is at `voice_video/frontend`. Follow `voice_video/frontend/README_WEBSITE.md`. `app.py` is retained for source reference only; use the website frontend as the user interface.
