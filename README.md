# AI Life — ALB-001 (V0.1.1)

A standalone artificial-life learning prototype with one agent, ALB-001. It uses a small NumPy neural network trained from scratch with reward-based Q-learning. It does not call ChatGPT, Claude, OpenAI, Anthropic, a hosted LLM, or any AI API. No model-provider API key is required.

## What it does

- Runs one agent in a small home environment rendered as a browser-based 3D scene.
- Converts two objects and internal state into a 26-value numeric observation.
- Chooses among seven primitive actions: wait, move in four directions, touch, and rest.
- Uses epsilon-greedy exploration and an experience replay buffer.
- Tracks computational variables for energy, curiosity, hunger, mood valence, arousal and frustration. These are not evidence of subjective feelings.
- Allows numeric encouragement/discouragement feedback on the latest action.
- Saves neural weights, world state, episodes and transitions locally using NumPy and SQLite.

## Limits

This is a narrow learning experiment, not AGI or a human-level mind. It does not understand language, raw camera images, audio or human social life. The infant avatar is a procedural placeholder mesh, not a photorealistic rigged human model.

## Requirements

- Python 3.11+
- Node.js 20+
- npm

## Run locally

Backend terminal:

```bash
cd backend
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Frontend terminal:

```bash
cd frontend
npm install
npm run dev
```

Open the Vite URL (normally http://localhost:5173). For Windows, you can also run `setup-and-run.bat`; on macOS/Linux run `./setup-and-run.sh`.

Run backend tests:

```bash
cd backend
python -m pytest -q
```

## Data

By default, data is stored in `backend/data/`: `alb1_brain.npz` and `memory.sqlite3`. Set `AI_LIFE_DATA` to change the directory. Back up this directory to preserve learned state.

## Render Free

The repository's `render.yaml` defines one Docker web service on the Free plan in Singapore. Free services can sleep after inactivity and have ephemeral storage. SQLite records and neural checkpoints stored on the service filesystem can be lost after restarts, redeploys or sleep. This is a demo deployment, not guaranteed 24/7 autonomous operation or durable memory. No paid disk or paid compute is configured.
