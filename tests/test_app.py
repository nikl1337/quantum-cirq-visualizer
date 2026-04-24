"""Tests for the Quantum Cirq Visualizer backend."""

import io
import json
import pytest
from PIL import Image
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app import app, PRESET_CIRCUITS, generate_circuit_frame, generate_bloch_frame, frames_to_gif


@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


class TestPresets:
    def test_get_presets(self, client):
        res = client.get("/api/presets")
        assert res.status_code == 200
        data = res.get_json()
        assert "bell_state" in data
        assert "ghz_state" in data
        assert "quantum_teleport" in data
        assert "superposition_demo" in data
        assert "deutsch_jozsa" in data

    def test_preset_structure(self, client):
        res = client.get("/api/presets")
        data = res.get_json()
        for key, val in data.items():
            assert "name" in val
            assert "description" in val
            assert "qubits" in val
            assert "gate_count" in val

    def test_get_single_preset(self, client):
        res = client.get("/api/preset/bell_state")
        assert res.status_code == 200
        data = res.get_json()
        assert data["name"] == "Bell State (EPR Pair)"
        assert data["qubits"] == 2
        assert len(data["gates"]) > 0

    def test_get_unknown_preset(self, client):
        res = client.get("/api/preset/nonexistent")
        assert res.status_code == 404


class TestGenerate:
    def test_generate_preset_gif(self, client):
        res = client.post(
            "/api/generate",
            json={"preset": "bell_state", "frames": 6, "duration": 100},
        )
        assert res.status_code == 200
        assert res.content_type == "image/gif"
        # Validate it's a real GIF
        img = Image.open(io.BytesIO(res.data))
        assert img.format == "GIF"
        assert img.size[0] > 0

    def test_generate_ghz_gif(self, client):
        res = client.post(
            "/api/generate",
            json={"preset": "ghz_state", "frames": 6, "duration": 100},
        )
        assert res.status_code == 200
        assert res.content_type == "image/gif"

    def test_generate_bloch_gif(self, client):
        res = client.post(
            "/api/generate",
            json={"type": "bloch", "frames": 6, "duration": 100},
        )
        assert res.status_code == 200
        assert res.content_type == "image/gif"
        img = Image.open(io.BytesIO(res.data))
        assert img.format == "GIF"

    def test_generate_custom_circuit(self, client):
        custom = {
            "name": "Test Circuit",
            "qubits": 2,
            "gates": [
                {"gate": "H", "qubit": 0, "step": 0},
                {"gate": "CX", "qubit": 0, "target": 1, "step": 1},
            ],
            "description": "Test",
        }
        res = client.post("/api/generate", json={"circuit": custom, "frames": 6, "duration": 100})
        assert res.status_code == 200
        assert res.content_type == "image/gif"

    def test_generate_no_body(self, client):
        res = client.post("/api/generate", content_type="application/json")
        assert res.status_code == 400

    def test_generate_no_preset_or_circuit(self, client):
        res = client.post("/api/generate", json={"frames": 12})
        assert res.status_code == 400

    def test_generate_unknown_preset(self, client):
        res = client.post("/api/generate", json={"preset": "nonexistent"})
        assert res.status_code == 400

    def test_frame_limit(self, client):
        # frames > 60 should be capped
        res = client.post(
            "/api/generate",
            json={"preset": "bell_state", "frames": 200, "duration": 100},
        )
        assert res.status_code == 200


class TestAnalyzeImage:
    def test_analyze_with_image(self, client):
        # Create a dummy image
        img = Image.new("RGB", (100, 100), "white")
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        buf.seek(0)

        res = client.post(
            "/api/analyze-image",
            data={"image": (buf, "circuit.png")},
            content_type="multipart/form-data",
        )
        assert res.status_code == 200
        data = res.get_json()
        assert data["status"] == "success"
        assert "circuit" in data
        assert "concepts" in data

    def test_analyze_no_image(self, client):
        res = client.post("/api/analyze-image")
        assert res.status_code == 400


class TestFrameGeneration:
    def test_circuit_frame_renders(self):
        circuit = PRESET_CIRCUITS["bell_state"]
        frame = generate_circuit_frame(circuit, 0, 12)
        assert frame.mode == "RGBA"
        assert frame.size[0] == 800

    def test_circuit_frame_last(self):
        circuit = PRESET_CIRCUITS["bell_state"]
        frame = generate_circuit_frame(circuit, 11, 12)
        assert frame.mode == "RGBA"

    def test_bloch_frame_renders(self):
        frame = generate_bloch_frame(0, 12)
        assert frame.mode == "RGBA"
        assert frame.size == (400, 400)

    def test_frames_to_gif(self):
        frames = [generate_bloch_frame(i, 6) for i in range(6)]
        buf = frames_to_gif(frames, 100)
        data = buf.read()
        assert data[:3] == b"GIF"

    def test_all_presets_generate(self):
        for key, circuit in PRESET_CIRCUITS.items():
            frames = [generate_circuit_frame(circuit, i, 6) for i in range(6)]
            buf = frames_to_gif(frames, 100)
            data = buf.read()
            assert data[:3] == b"GIF", f"Failed for {key}"


class TestStaticFiles:
    def test_index_page(self, client):
        res = client.get("/")
        assert res.status_code == 200
        assert b"Quantum Cirq Visualizer" in res.data
