"""Every fixed path must reach its own endpoint, not a "/{id}" route declared before it."""
import os
import sys
from pathlib import Path

import pytest
from starlette.routing import Match

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
os.environ.setdefault("OLLAMA_BASE_URL", "http://localhost:11434")
os.environ.setdefault("GEMMA3N_API_URL", "http://localhost:8444")

from routes import (  # noqa: E402
    ai_routes,
    audio_routes,
    auth_routes,
    consultation_routes,
    discharge_routes,
    history_routes,
    lab_routes,
    nursing_routes,
    patient_routes,
)

MODULES = [
    ai_routes,
    audio_routes,
    auth_routes,
    consultation_routes,
    discharge_routes,
    history_routes,
    lab_routes,
    nursing_routes,
    patient_routes,
]
ROUTES = [route for module in MODULES for route in module.router.routes]
FIXED = [(method, route) for route in ROUTES if "{" not in route.path for method in route.methods]


@pytest.mark.parametrize("method, route", FIXED, ids=[f"{m} {r.path}" for m, r in FIXED])
def test_fixed_path_reaches_its_own_endpoint(method, route):
    scope = {"type": "http", "method": method, "path": route.path, "root_path": ""}
    first = next(r for r in ROUTES if r.matches(scope)[0] == Match.FULL)
    assert first is route
