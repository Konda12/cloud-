# AI HomeChef India — Audio & Video Modules

This project includes working local audio/video controls plus reusable React and FastAPI source for multilingual voice assistance and live WebRTC consultation.

## 1. Microphone recording and audio playback (Streamlit)

Open **Voice & video kitchen → Audio input**. Allow microphone access, record a cooking question, replay it, and download the WAV recording. You can also upload and play WAV, MP3, M4A or OGG files.

Recording and playback are implemented in the Streamlit app. Automatic speech-to-text is not configured in this local prototype.

## 2. Telugu, Hindi and English voice assistant source (React)

Source: `voice_video/frontend/src/components/HomeChefVoiceAssistant.tsx`

- Telugu: `te-IN`
- Hindi: `hi-IN`
- English (India): `en-IN`
- Browser speech recognition with typed-text fallback.
- Speaks the assistant response with browser speech synthesis.

Mount the component in a React frontend and provide an `onAsk` callback that calls your secured recipe/assistant API:

```tsx
<HomeChefVoiceAssistant
  onAsk={async (message, language) => {
    const response = await fetch("/api/assistant", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message, language }),
    });
    if (!response.ok) throw new Error("Assistant request failed");
    const data = await response.json();
    return data.answer;
  }}
/>
```

The `/api/assistant` endpoint is an integration contract/example, not an included live AI service. Browser speech recognition availability and language support vary by browser/device.

## 3. Text-to-speech recipe instructions

The Streamlit **Recipe audio** tab now has a language selector and Play/Stop controls using the browser's `SpeechSynthesis` API. It reads the currently selected recipe's steps in English (India), Telugu or Hindi. Available voices depend on the operating system and browser; this is not a cloud voice service.

## 4. Cooking video upload and playback

Open **Voice & video kitchen → Cooking video**. Upload MP4, MOV, WebM or M4V and play it in the app. This is playback only; automatic ingredient detection or cooking-quality analysis is not enabled.

## 5. WebRTC live video consultation source (React)

Source: `voice_video/frontend/src/components/HomeChefVideoAssistant.tsx`

Includes room codes, camera/microphone permission, local and remote video, mute/camera controls, screen sharing, and leave-room cleanup. The component expects the signaling endpoint at `/ws/video/{room_code}` on the same host (or adapt the WebSocket URL for a split frontend/backend deployment).

## 6. FastAPI video signalling backend

Runnable app: `voice_video/backend/main.py`

From the project root:

```bash
uvicorn voice_video.backend.main:app --host 0.0.0.0 --port 8000
```

Health check: `http://localhost:8000/health`

WebSocket: `ws://localhost:8000/ws/video/{room_code}` (use `wss://` behind HTTPS in deployment).

The signaling relay forwards WebRTC offer/answer/ICE/hangup messages only. Camera and microphone media flow peer-to-peer; the signaling service does not record media.

## Before real-world deployment

- Serve the frontend and backend over HTTPS/WSS.
- Add authentication and authorization for customer/chef identities, private room membership, expiring room codes and rate limits. The demo room codes are not secure access credentials.
- Configure a TURN server; the sample peer connection currently includes a public STUN server only, which is insufficient on some networks.
- Use shared signaling state if running multiple backend workers/instances.
- Add privacy notice, explicit consent, data-retention policy and operational monitoring.
- Configure and test an actual AI/STT provider before advertising automatic transcription or AI-generated answers.
- Test two browsers/devices end-to-end before using live calls with customers.
