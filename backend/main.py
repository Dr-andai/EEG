"""FastAPI EEG Simulator backend.

Endpoints:
  GET  /conditions    — list available EEG conditions
  WS   /ws/eeg        — stream EEG chunks; receive {"condition": "<key>"} to switch
"""

import asyncio
import json
import sys
from pathlib import Path

# Ensure this file's directory is on sys.path so `simulator` is importable
# regardless of where uvicorn is launched from.
sys.path.insert(0, str(Path(__file__).parent))

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from simulator.conditions import CONDITIONS
from simulator.engine import generate_chunk

app = FastAPI(title="EEG Simulator API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/conditions")
def get_conditions():
    """Return metadata for all available EEG conditions."""
    return CONDITIONS


@app.websocket("/ws/eeg")
async def eeg_websocket(websocket: WebSocket):
    await websocket.accept()

    condition = "normal"
    chunk_index = 0

    async def receive_loop():
        """Listen for condition-change messages from the client."""
        nonlocal condition, chunk_index
        try:
            while True:
                raw = await websocket.receive_text()
                msg = json.loads(raw)
                if "condition" in msg and msg["condition"] in CONDITIONS:
                    condition = msg["condition"]
                    chunk_index = 0  # restart chunk counter for clean phase
        except (WebSocketDisconnect, Exception):
            pass

    async def send_loop():
        """Stream one 1-second EEG chunk per second."""
        nonlocal chunk_index
        try:
            while True:
                chunk = generate_chunk(condition, chunk_index)
                await websocket.send_json(chunk)
                chunk_index += 1
                await asyncio.sleep(1.0)
        except (WebSocketDisconnect, Exception):
            pass

    receive_task = asyncio.create_task(receive_loop())
    send_task = asyncio.create_task(send_loop())

    done, pending = await asyncio.wait(
        [receive_task, send_task],
        return_when=asyncio.FIRST_COMPLETED,
    )
    for task in pending:
        task.cancel()
