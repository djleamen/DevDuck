# DevDuck 🦆

Rubber duck debugging is a beloved hacker tradition — just by explaining your code out loud, you often discover the solution. We asked ourselves: what if the duck could actually respond? With one of us passionate about hardware (Mechatronics Engineering) and the other passionate about AI/ML (Computer Science), we set out to bring a rubber duck to life.

DevDuck is a sentiment-aware chatbot paired with a physical duck: 

-🗣️ Hackers chat with DevDuck like they would with a debugging buddy.

-🤖 DevDuck analyzes the tone and sentiment of the conversation.

-🦆 The physical duck reacts with movements that match the mood: it dances when you sound positive, shakes its head when you sound stuck, and nods otherwise.

-💬 On top of that, DevDuck can support general coding-related discussions and is designed to expand into deeper debugging assistance.

**[Watch the demo video](https://www.youtube.com/watch?v=lXKSQ-640c8)** or see the [Devpost submission](https://devpost.com/software/devduck-t3dqzc) from Hack the North 2025.

## Features

- **Voice Listening Toggle** - Start/stop listening with a simple button
- **Conversation History** - Track all interactions in a dropdown
-  **Basic Sentiment Analysis** - Understand developer mood from keywords in text
- **Web API** - RESTful endpoints for frontend communication
- **Electron Frontend** - Clean, minimal desktop interface

## Quick Start

### 1. Install Python Dependencies

```bash
pip install -r requirements.txt
```

Create a `.env` from `.env.example`, then set:

- `DEVDUCK_API_TOKEN` to a strong random value. The API won't start without it, and every request must send it as `X-DevDuck-Token`.
- `VAPI_PUBLIC_KEY` and `VAPI_ASSISTANT_ID` from your VAPI dashboard. The desktop app reads both from `.env`.

### 2. Start the API Server

```bash
python scripts/start_api.py
```

The API will be available at: `http://localhost:8001`

### 3. Start the Frontend

```bash
cd frontend
npm install

npm start
```

### 4. Start the API gateway

```bash
ngrok http 8001
```

Set `VAPI_WEBHOOK_URL` in `.env` to your ngrok address plus `/webhook/vapi`.
If VAPI calls `/webhook/vapi`, configure a custom request header `X-DevDuck-Token`
that matches `DEVDUCK_VAPI_WEBHOOK_TOKEN` (or `DEVDUCK_API_TOKEN` if unset).

### 5. Make the duck react to your mood

```bash
pip install PyAudio   # needs PortAudio: brew install portaudio, or apt install portaudio19-dev
python -m devduck.main
```

This is a separate process from the API. It listens to your microphone, transcribes it with Google's speech service, scores the mood and moves the duck to match. The API doesn't do this: during a VAPI call the duck greets you, moves while it talks and nods, but `analyze_sentiment` only reports the mood.

### Optional settings

| Variable | Default | What it does |
|---|---|---|
| `DUCK_PORT` | auto-detected | Serial port of the Arduino |
| `DEVDUCK_API_HOST`, `DEVDUCK_API_PORT` | `127.0.0.1`, `8001` | Where the API listens. The desktop app always uses port 8001 |
| `DEVDUCK_WORKSPACE_ROOT` | current folder | The only folder `/get_code_snippet` can read from |
| `DEVDUCK_HISTORY_LIMIT` | `500` | History entries kept in memory |
| `DEVDUCK_CONTEXT_STORE_LIMIT` | `256` | Stored contexts kept in memory |

## API Endpoints

- `GET /` - Root; lists available endpoints
- `POST /listening/toggle` - Toggle listening state
- `GET /history` - Get conversation history
- `POST /history/clear` - Clear conversation history
- `GET /status` - Get current system status
- `GET /health` - Health check
- `POST /webhook/vapi` - VAPI webhook endpoint
- `POST /duck/talk/start` - Start duck talking animation
- `POST /duck/talk/stop` - Stop duck talking animation
- `POST /duck/gesture/{name}` - Trigger a gesture (`nod`, `shake`, `left`, `right`, `greet`, `goodluck`)
- `POST /get_code_snippet` - Read and return file contents
- `POST /store_context` - Store a snippet/context payload
- `POST /retrieve_context` - Retrieve a stored context by snippet id

## Project Structure

```
DevDuck/
├── arduino/                 # Arduino servo controller
│   └── devduck_controller/
│       └── devduck_controller.ino
├── devduck/                 # Python backend
│   ├── __init__.py
│   ├── main.py
│   ├── ai/
│   │   └── __init__.py      # VAPI integration hooks
│   ├── analysis/
│   │   └── __init__.py      # Sentiment analysis
│   ├── api/
│   │   ├── __init__.py
│   │   ├── assistant_config.py
│   │   └── vapi_webhook.py  # FastAPI app & endpoints
│   ├── hardware/
│   │   ├── __init__.py
│   │   └── usb_communication.py
│   └── utils/
│       ├── __init__.py
│       └── security.py
├── frontend/                # Electron desktop app
│   ├── main.js              # Electron main process
│   ├── package.json         # Frontend dependencies
│   ├── package-lock.json
│   └── renderer/            # Frontend UI files
│       ├── index.html
│       ├── renderer.js
│       └── styles.css
├── scripts/
│   └── start_api.py         # Starts FastAPI on port 8001
└── tests/                   # pytest suite; run with `python -m pytest`
```

## Hardware Setup

The Arduino controller manages servo movements for the physical duck. See `arduino/devduck_controller/` for the servo control code.

## License

MIT License - see [LICENSE](LICENSE) for details.

## Authors

- DJ Leamen
- Nahl Farhan
