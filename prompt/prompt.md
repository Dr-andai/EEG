# Claude AI Prompt: EEG Simulator for Learning

## Project Context
You are an expert software engineer with experience in neurophysiological applications. I need you to build a lightweight, educational EEG simulator that helps users learn to recognize different EEG patterns associated with various neurological conditions. This is a learning tool, not a diagnostic device.

## Tech Stack
- **Backend**: Python with FastAPI and WebSockets
- **Frontend**: React with modern hooks and functional components
- **Real-time Communication**: WebSockets for streaming EEG data

## Core Requirements

### 1. Basic Functionality
- Web interface with buttons for different EEG conditions (Normal, Focal Epilepsy, Generalized Epilepsy, Encephalopathy, etc.)
- When a condition is selected, the system generates and displays simulated EEG waveforms in real-time
- Multiple channels displayed (at least 4-6 channels for clarity: Fp1, Fp2, C3, C4, O1, O2)
- Simple, intuitive UI that clearly shows which condition is active

### 2. EEG Simulation Logic
- Generate realistic-looking EEG waveforms using MNE-Python or similar
- Include at least 5 initial conditions:
  - Normal (with alpha rhythm)
  - Focal Epilepsy (spike-wave discharges in temporal region)
  - Generalized Epilepsy (3Hz spike-wave)
  - Encephalopathy (generalized slowing)
  - Focal slowing (simulating stroke/tumor)
- Each condition should have distinct, recognizable patterns
- Keep it lightweight - generate in 1-second chunks for real-time streaming

### 3. Architecture
```
Backend (Port 8000):
- FastAPI app with WebSocket endpoint at /ws/eeg
- REST endpoint /conditions to list available conditions
- Simulation engine using MNE/similar
- Stream 1-second chunks of multi-channel data

Frontend (Port 3000):
- React app with clean component structure
- WebSocket connection management
- Real-time chart visualization (Canvas or Chart.js)
- Condition selection buttons
- Clean, educational UI
```

### 4. User Experience
- Immediate visual feedback when changing conditions
- Clear labeling of channels
- Ability to pause/resume streaming
- Basic description of each condition visible
- Responsive design that works on different screen sizes

## Deliverables

I need you to create a complete project structure with working code:

```
eeg-simulator/
├── backend/
│   ├── main.py              # FastAPI app with WebSocket
│   ├── simulator/
│   │   ├── engine.py        # EEG simulation logic
│   │   ├── conditions.py    # Condition definitions
│   │   └── utils.py         # Helper functions
│   ├── requirements.txt
│   └── README.md
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── components/
│   │   │   ├── EEGChart.jsx    # Waveform visualization
│   │   │   ├── ConditionButtons.jsx
│   │   │   └── StatusBar.jsx
│   │   ├── hooks/
│   │   │   └── useWebSocket.js # Custom WebSocket hook
│   │   ├── App.jsx
│   │   ├── index.jsx
│   │   └── styles.css
│   ├── package.json
│   └── README.md
└── README.md (root project overview)
```

## Technical Specifications

### Backend (Python/FastAPI)
- Use WebSocket for bi-directional real-time communication
- Generate synthetic EEG using MNE-Python or simplified numpy-based generation (keep dependencies minimal)
- Each condition modifies the base signal appropriately:
  - Alpha rhythm (8-12 Hz) for normal
  - Spike-wave complexes for epilepsy
  - Delta/Theta slowing for encephalopathy/stroke
- Stream data at ~10-20 updates per second for smooth visualization

### Frontend (React)
- Use functional components with React hooks
- Create custom `useWebSocket` hook for connection management
- Simple charting approach - either HTML5 Canvas or lightweight library like Chart.js
- Display multiple channels stacked vertically
- Each channel should have clear labeling
- Visual indicator of connection status

## Important Considerations

1. **Educational Focus**: The waveforms should clearly demonstrate the differences between conditions, even if simplified
2. **Lightweight**: Keep dependencies minimal, simulation should run smoothly
3. **Extensible**: Structure code to easily add new conditions later
4. **Real-time**: Streaming should feel responsive (low latency)
5. **Open Data Ready**: Architecture should allow future integration with real EEG datasets

## Success Criteria

The MVP should:
- Run with a single command (or two terminals)
- Allow switching between 5+ conditions
- Display recognizable EEG patterns for each condition
- Have clean, intuitive UI
- Include basic error handling for WebSocket disconnections

## Additional Context

This tool will be used by students and clinicians learning EEG interpretation. The focus is on pattern recognition, not pre
cise medical diagnosis. The simulator should make it easy to see the characteristic features of each condition.

Please provide complete, working code with clear comments. Include setup instructions in each README. The final result should be something I can run and test immediately.

## Development Approach

Start with the simplest working version:
1. Basic FastAPI server with WebSocket that generates random noise
2. React app that connects and displays random waveforms
3. Then add condition-specific patterns
4. Finally polish the UI and add descriptions

This ensures we have something working quickly, then iterate on the realism of the simulations.