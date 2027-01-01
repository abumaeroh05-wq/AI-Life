from __future__ import annotations

import asyncio
from pathlib import Path
import os
import time
from threading import RLock

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from .brain import ReplayMemory, TinyQBrain, Transition
from .environment import HomeEnvironment
from .store import MemoryStore

BASE = Path(__file__).resolve().parents[1]
DATA = Path(os.getenv("AI_LIFE_DATA", str(BASE / "data")))
CHECKPOINT = DATA / "alb1_brain.npz"
DB_PATH = DATA / "memory.sqlite3"
INPUT_SIZE = 26
ACTION_SIZE = 7
AGENT_ID = "ALB-001"
SAVE_EVERY_TICKS = 5
SIMULATION_INTERVAL = max(0.1, float(os.getenv("SIMULATION_INTERVAL", "0.45")))

app = FastAPI(title="AI Life — ALB-1", version="0.1.1",
              description="Standalone artificial-life prototype. Custom neural learner; no external AI APIs.")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
                   allow_credentials=False, allow_methods=["GET", "POST"], allow_headers=["Content-Type"])

world = HomeEnvironment()
brain = TinyQBrain(INPUT_SIZE, ACTION_SIZE)
loaded = brain.load(CHECKPOINT)
replay = ReplayMemory()
store = MemoryStore(DB_PATH)
for saved in store.load_transitions():
    if saved["state"].shape == (INPUT_SIZE,) and saved["next_state"].shape == (INPUT_SIZE,):
        replay.add(Transition(**saved))
paused = False
last_transition: Transition | None = None
last_reward = 0.0
last_loss = 0.0
loop_task: asyncio.Task | None = None
state_lock = RLock()


class PlayerFeedback(BaseModel):
    reward: float = Field(ge=-1.0, le=1.0)
    reason: str = Field(default="player_feedback", max_length=120)


def _persist() -> None:
    brain.save(CHECKPOINT)
    store.save_meta("world_snapshot", world.snapshot())
    store.save_meta("agent_profile", {"agent_id": AGENT_ID, "brain_version": "alb1-0.1.1"})


def one_tick(explore: bool = True) -> dict:
    global last_reward, last_loss, last_transition
    with state_lock:
        state = world.observe()
        action = brain.choose_action(state, explore=explore)
        reward, done, detail = world.step(action)
        next_state = world.observe()
        last_transition = Transition(state, action, reward, next_state, done)
        replay.add(last_transition)
        store.remember_transition(state, action, reward, next_state, done)
        last_loss = brain.learn(replay.sample(24))
        last_reward = reward
        store.remember(world.ticks, detail["action"], reward, detail)
        if world.ticks % SAVE_EVERY_TICKS == 0:
            _persist()
        return {"tick": world.ticks, "action": detail["action"], "reward": reward,
                "loss": last_loss, "discovery": detail["new_discovery"]}


async def simulation_loop() -> None:
    while True:
        if not paused:
            one_tick()
        await asyncio.sleep(SIMULATION_INTERVAL)


@app.on_event("startup")
async def start_simulation() -> None:
    global loop_task
    snapshot = store.load_meta("world_snapshot")
    if snapshot:
        world.restore(snapshot)
    loop_task = asyncio.create_task(simulation_loop())


@app.on_event("shutdown")
async def stop_simulation() -> None:
    global loop_task
    with state_lock:
        _persist()
    if loop_task:
        loop_task.cancel()
        try:
            await loop_task
        except asyncio.CancelledError:
            pass


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "project": "AI Life", "agent_id": AGENT_ID, "version": app.version,
            "external_ai_api": False, "persistent_store": str(DATA)}


@app.get("/api/state")
def get_state() -> dict:
    with state_lock:
        return {"agent_id": AGENT_ID, "world": world.public(),
                "brain": {"epsilon": brain.epsilon, "last_reward": last_reward, "last_loss": last_loss,
                          "checkpoint_loaded": loaded, "replay_size": len(replay), "training": not paused},
                "memory": store.stats(), "recent_memories": store.recent(8), "server_time": time.time()}


@app.post("/api/pause")
def pause() -> dict:
    global paused
    with state_lock:
        paused = True
        _persist()
    return {"paused": True}


@app.post("/api/resume")
def resume() -> dict:
    global paused
    with state_lock:
        paused = False
    return {"paused": False}


@app.post("/api/step")
def manual_step() -> dict:
    global paused
    with state_lock:
        paused = True
    return {"paused": True, "result": one_tick()}


@app.post("/api/feedback")
def player_feedback(payload: PlayerFeedback) -> dict:
    global last_loss
    with state_lock:
        if last_transition is None:
            raise HTTPException(status_code=409, detail="No agent action is available to rate yet.")
        adjusted = Transition(last_transition.state.copy(), last_transition.action,
                              last_transition.reward + float(payload.reward),
                              last_transition.next_state.copy(), last_transition.done)
        replay.add(adjusted)
        store.remember_transition(adjusted.state, adjusted.action, adjusted.reward,
                                  adjusted.next_state, adjusted.done)
        last_loss = brain.learn([adjusted])
        store.remember(world.ticks, "player_feedback", float(payload.reward),
                       {"reason": payload.reason, "rated_action": world.last_action})
        _persist()
        return {"accepted": True, "reward_signal": float(payload.reward), "rated_action": world.last_action}


STATIC_DIR = BASE / "static"
if STATIC_DIR.exists():
    assets_dir = STATIC_DIR / "assets"
    if assets_dir.exists():
        app.mount("/assets", StaticFiles(directory=assets_dir), name="assets")

    @app.get("/{full_path:path}")
    def serve_frontend(full_path: str):
        candidate = (STATIC_DIR / full_path).resolve()
        if full_path and candidate.is_file() and STATIC_DIR.resolve() in candidate.parents:
            return FileResponse(candidate)
        return FileResponse(STATIC_DIR / "index.html")
