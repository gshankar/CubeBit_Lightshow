"""Smoke test: every route answers with the hardware library stubbed out."""

from cube_controller import cube


def test_index_renders(client):
    resp = client.get("/")
    assert resp.status_code == 200
    assert b"<html" in resp.data.lower()


def test_controller_is_in_mock_mode(client):
    assert cube._hardware_available is False


def test_off(client):
    resp = client.post("/api/off")
    assert resp.status_code == 200
    assert resp.get_json()["status"] == "success"


def test_color(client):
    resp = client.post("/api/color", json={"r": 255, "g": 0, "b": 0})
    assert resp.status_code == 200
    assert resp.get_json()["status"] == "success"


def test_animate_known_animation_starts_and_stops(client):
    resp = client.post("/api/animate/rainbow")
    assert resp.status_code == 200
    assert resp.get_json() == {"status": "success", "animation": "rainbow"}
    assert cube.running is True
    cube.stop_animation()
    assert cube.running is False


def test_animate_unknown_animation_is_rejected(client):
    resp = client.post("/api/animate/not_a_real_animation")
    assert resp.status_code == 400
    assert resp.get_json()["status"] == "error"
    assert cube.running is False


def test_controls(client):
    resp = client.post("/api/controls", json={"speed": 10, "brightness": 20})
    assert resp.status_code == 200
    assert cube.speed_multiplier == 0.1
    client.post("/api/controls", json={"speed": 5})
    assert cube.speed_multiplier == 1.0


def test_paint(client):
    resp = client.post("/api/paint", json={"x": 1, "y": 2, "z": 3, "r": 0, "g": 255, "b": 0})
    assert resp.status_code == 200
    assert resp.get_json()["status"] == "success"


def test_text_starts_scroller(client):
    resp = client.post("/api/text", json={"text": "HI"})
    assert resp.status_code == 200
    assert resp.get_json()["status"] == "success"


def test_text_without_text_is_rejected(client):
    resp = client.post("/api/text", json={"text": ""})
    assert resp.status_code == 400
