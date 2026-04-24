# Quantum Cirq Visualizer

An educational web application that explains Google's Cirq framework for quantum computing through interactive animated visualizations of quantum circuits.

## Features

- **Preset Circuit Library** — Bell State, GHZ State, Quantum Teleportation, Superposition Demo, Deutsch-Jozsa Algorithm
- **Animated GIF Generation** — Server-side Pillow-based animated GIF creation showing gate-by-gate circuit execution
- **Bloch Sphere Visualization** — Animated Bloch sphere showing qubit state evolution
- **Image Upload & Analysis** — Upload a quantum circuit image for (simulated) recognition and visualization
- **Quantum Concepts Education** — Detailed explanations of superposition, entanglement, and phase
- **Configurable Animation** — Adjustable frame count and speed
- **Download GIFs** — Save generated animations

## Tech Stack

- **Backend**: Python 3 + Flask + Pillow (PIL)
- **Frontend**: HTML5, Tailwind CSS (CDN), Vanilla JavaScript
- **GIF Generation**: Pillow — frames rendered server-side, assembled into animated GIF

## Project Structure

```
quantum-cirq/
├── app.py              # Flask backend with GIF generation
├── requirements.txt    # Python dependencies
├── README.md           # This file
├── static/
│   └── index.html      # Frontend SPA
└── tests/
    └── test_app.py     # Backend tests
```

## Setup & Run

```bash
cd quantum-cirq

# Install dependencies
pip install -r requirements.txt

# Run the server
python app.py

# Visit http://localhost:5000
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/presets` | List all preset circuits |
| GET | `/api/preset/<name>` | Get full circuit definition |
| POST | `/api/generate` | Generate animated GIF from circuit |
| POST | `/api/analyze-image` | Upload & analyze a circuit image |

### Generate GIF Request

```json
{
    "preset": "bell_state",
    "frames": 24,
    "duration": 120,
    "type": "circuit"
}
```

### Custom Circuit

```json
{
    "circuit": {
        "name": "My Circuit",
        "qubits": 2,
        "gates": [
            {"gate": "H", "qubit": 0, "step": 0},
            {"gate": "CX", "qubit": 0, "target": 1, "step": 1}
        ],
        "description": "Custom circuit"
    }
}
```
