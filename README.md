# EEG Simulator

An educational tool for learning to recognise common EEG patterns.
Select a condition, watch the simulated waveforms stream in real time, and read the pattern description.

> **Not a diagnostic device.** Waveforms are simplified simulations for pattern-recognition training only.

---

## Architecture

```
EEG/
├── backend/                  Python / FastAPI
│   ├── main.py               WebSocket + REST server
│   ├── simulator/
│   │   ├── conditions.py     Condition metadata
│   │   └── engine.py         NumPy-based signal generation
│   └── requirements.txt
├── frontend/                 React / Vite
│   ├── src/
│   │   ├── App.jsx
│   │   ├── components/
│   │   │   ├── EEGChart.jsx        Canvas strip chart
│   │   │   ├── ConditionButtons.jsx
│   │   │   └── StatusBar.jsx
│   │   └── hooks/
│   │       └── useWebSocket.js
│   └── package.json
├── main.py                   Convenience launcher for backend
└── pyproject.toml
```

## Conditions simulated

| Key | Name | Characteristic |
|---|---|---|
| `normal` | Normal EEG | Posterior alpha (8-12 Hz) |
| `focal_epilepsy` | Focal Epilepsy | ~1.5 Hz spike-waves in Fp1/Fp2 |
| `generalized_epilepsy` | Generalized Epilepsy | 3 Hz spike-wave all channels |
| `encephalopathy` | Encephalopathy | Diffuse delta/theta slowing |
| `focal_slowing` | Focal Slowing | Left-hemisphere delta (Fp1, C3, O1) |

## Quick start

### 1 — Backend

```bash
# Install deps with uv (from project root):
uv sync

# Start the backend server:
uv run uvicorn backend.main:app --reload --port 8000

# Or use the convenience launcher:
uv run python main.py
```

### 2 — Frontend

```bash
cd frontend
npm install
npm run dev
```

Open **http://localhost:3000** in your browser.

## WebSocket protocol

**Client -> Server** (JSON):
```json
{ "condition": "focal_epilepsy" }
```

**Server -> Client** (JSON, streamed every 1 second):
```json
{
  "channels": ["Fp1", "Fp2", "C3", "C4", "O1", "O2"],
  "data": [[...256 samples...], ...],
  "sample_rate": 256,
  "condition": "focal_epilepsy",
  "chunk_index": 42
}
```

## REST endpoint

```
GET http://localhost:8000/conditions
```
Returns a JSON object with condition metadata (name, description, colour).
