"""Run the Flask app on any machine: rpi_ws281x is replaced with a stub whose strip fails to
begin(), which puts CubeController into its own mock mode (no LEDs, no root needed)."""

import sys
import types
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


class _StubStrip:
    def __init__(self, *args, **kwargs):
        pass

    def begin(self):
        raise RuntimeError("no WS281x hardware in tests")


def _color(r, g, b):
    return (int(r) << 16) | (int(g) << 8) | int(b)


_stub = types.ModuleType("rpi_ws281x")
_stub.PixelStrip = _StubStrip
_stub.Color = _color
sys.modules["rpi_ws281x"] = _stub


@pytest.fixture
def client():
    import app as app_module
    from cube_controller import cube

    app_module.app.config["TESTING"] = True
    with app_module.app.test_client() as c:
        yield c
    cube.stop_animation()
