"""Diagnosis endpoint tests (TDD red): packet/card JSON per finished episode."""

from fastapi.testclient import TestClient

from services.sim_bridge.app import app

client = TestClient(app)


def _make_episode(seed=7, faults=None, natural=True):
    body = {"seed": seed, "enable_natural_breakdown": natural}
    if faults is not None:
        body["faults"] = faults
    r = client.post("/episode", json=body)
    assert r.status_code == 200, r.text
    return r.json()["episode_id"]


def test_diagnosis_unknown_episode_404():
    r = client.get("/episode/does-not-exist/diagnosis")
    assert r.status_code == 404


def test_diagnosis_clean_episode_abstains_silent_clean():
    # Natural breakdowns off: nothing ever fires. Whatever the trigger
    # scan finds in noise, the gate must never produce a root guess.
    ep = _make_episode(seed=7, natural=False)
    r = client.get(f"/episode/{ep}/diagnosis")
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["episode_id"] == ep
    assert body["report"]["root"] is None
    assert body["report"]["abstain"] is not None
    # Abstain still ships an evidence packet (empty trace, preserved paths).
    assert body["packet"] is not None


def test_diagnosis_breakdown_episode_reports_shape():
    ep = _make_episode(
        seed=7,
        faults=[{"class": "breakdown", "origin": "C2", "t0": 150, "dur": 20}],
    )
    r = client.get(f"/episode/{ep}/diagnosis")
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["trigger"] is not None and body["trigger"] >= 100
    assert set(body.keys()) >= {
        "episode_id", "trigger", "report", "packet", "decision",
        "card", "dossier", "calibrator_source",
    }
    # Second call is served from cache, byte-identical.
    r2 = client.get(f"/episode/{ep}/diagnosis")
    assert r2.json() == body
