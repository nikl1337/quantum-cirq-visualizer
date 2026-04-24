"""
Quantum Cirq Visualizer — Backend
Generates animated GIF visualizations of quantum circuits and states.
"""

import io
import math
import random
import json
import struct
import zlib
from flask import Flask, request, jsonify, send_file, send_from_directory
from flask_cors import CORS
from PIL import Image, ImageDraw, ImageFont

app = Flask(__name__, static_folder="static")
CORS(app)

# Color palette
COLORS = {
    "bg": (10, 14, 23),
    "grid": (28, 39, 61),
    "wire": (100, 116, 150),
    "h_gate": (56, 189, 248),
    "x_gate": (248, 113, 113),
    "z_gate": (129, 140, 248),
    "cx_gate": (196, 132, 252),
    "t_gate": (52, 211, 153),
    "s_gate": (251, 191, 36),
    "measure": (255, 255, 255),
    "text": (255, 255, 255),
    "text_dim": (148, 163, 184),
    "entangle": (196, 132, 252),
    "superpos": (56, 189, 248),
    "phase": (52, 211, 153),
}

GATE_DESCRIPTIONS = {
    "H": {"name": "Hadamard", "concept": "Superposition", "desc": "Creates equal superposition of |0⟩ and |1⟩"},
    "X": {"name": "Pauli-X", "concept": "Bit Flip", "desc": "Flips |0⟩ to |1⟩ and vice versa (NOT gate)"},
    "Z": {"name": "Pauli-Z", "concept": "Phase Flip", "desc": "Flips the phase of the |1⟩ state"},
    "CX": {"name": "CNOT", "concept": "Entanglement", "desc": "Flips target qubit if control is |1⟩"},
    "T": {"name": "T Gate", "concept": "Phase", "desc": "Applies π/4 phase rotation"},
    "S": {"name": "S Gate", "concept": "Phase", "desc": "Applies π/2 phase rotation"},
    "M": {"name": "Measure", "concept": "Measurement", "desc": "Collapses quantum state to classical bit"},
}

PRESET_CIRCUITS = {
    "bell_state": {
        "name": "Bell State (EPR Pair)",
        "qubits": 2,
        "gates": [
            {"gate": "H", "qubit": 0, "step": 0},
            {"gate": "CX", "qubit": 0, "target": 1, "step": 1},
            {"gate": "M", "qubit": 0, "step": 2},
            {"gate": "M", "qubit": 1, "step": 2},
        ],
        "description": "Creates maximally entangled Bell state |Φ+⟩ = (|00⟩ + |11⟩)/√2",
    },
    "ghz_state": {
        "name": "GHZ State (3-qubit entanglement)",
        "qubits": 3,
        "gates": [
            {"gate": "H", "qubit": 0, "step": 0},
            {"gate": "CX", "qubit": 0, "target": 1, "step": 1},
            {"gate": "CX", "qubit": 1, "target": 2, "step": 2},
            {"gate": "M", "qubit": 0, "step": 3},
            {"gate": "M", "qubit": 1, "step": 3},
            {"gate": "M", "qubit": 2, "step": 3},
        ],
        "description": "Creates 3-qubit GHZ state (|000⟩ + |111⟩)/√2",
    },
    "quantum_teleport": {
        "name": "Quantum Teleportation",
        "qubits": 3,
        "gates": [
            {"gate": "H", "qubit": 1, "step": 0},
            {"gate": "CX", "qubit": 1, "target": 2, "step": 1},
 -�
