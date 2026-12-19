# VaaniFlow-style Voice & Video controls integrated into AI HomeChef India

## What was extracted
- The VaaniFlow live WebRTC video UI and controls: room code, copy, join room, start call, mute/unmute, camera on/off, screen share and leave room.
- A VaaniFlow-style voice chat interface for HomeChef: Telugu/Hindi/English selector, speak/stop microphone, chat thread, quick prompts, send, reset and text-to-speech on/off.
- Shared VaaniFlow assistant CSS.

The HomeChef voice component calls a HomeChef endpoint through `onAsk`; it does **not** call VaaniFlow's kirana-store agent or its order/payment APIs.

## Files
- `voice_video/frontend/src/components/HomeChefVoiceAssistant.tsx`
- `voice_video/frontend/src/components/HomeChefVideoAssistant.tsx`
- `voice_video/frontend/src/components/vaaniflow-assistant.css`
- `voice_video/frontend/src/HomeChefAssistants.tsx` — React mount example
- `voice_video/backend/main.py` and `video_signaling.py` — FastAPI WebSocket signaling

## Run / connect
1. Keep the original Streamlit app (`app.py`) for the existing HomeChef screens.
2. The extracted React components are a separate React frontend integration. Install React, React DOM, TypeScript, Vite and `lucide-react` in that frontend. The VaaniFlow package uses React 19, Vite 6 and lucide-react 0.469.
3. Mount `HomeChefAssistants` in your React app and serve it from the same host as FastAPI, or change the API/WebSocket URLs for your deployment.
4. Implement `POST /api/assistant` for recipe-grounded AI answers. Request JSON: `{ "message": "...", "language": "en-IN" }`; expected response JSON: `{ "answer": "..." }`. The endpoint is an integration contract and must be connected to your selected AI/recipe service. No VaaniFlow business-agent endpoint is reused.
5. Start the video signaling service from the HomeChef project root:
   `uvicorn voice_video.backend.main:app --host 0.0.0.0 --port 8000`
6. Build/serve the React frontend so `/ws/video/{room_code}` reaches that FastAPI service.

## Important
- Browser speech recognition varies by browser. Chrome/Edge are recommended; typed input remains available.
- Camera and microphone require permission and localhost or HTTPS.
- WebRTC media is peer-to-peer; the signaling server relays setup messages only. Add authentication, private/expiring room codes, rate limits and a TURN server before public deployment.
- The existing Streamlit UI is not automatically converted into React. These extracted React components are included as a React integration layer, alongside the existing Streamlit app.
