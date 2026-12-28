from app import app, eventos_processados, dlq

def setup_function():
    eventos_processados.clear()
    dlq.clear()

def test_health():
    client = app.test_client()
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.get_json()["projeto_id"] == "4494"

def test_validacao_400_e_dlq():
    client = app.test_client()
    resp = client.post("/eventos", json={"sensor": "s1"})
    assert resp.status_code == 400
    assert len(dlq) == 1

def test_idempotencia():
    client = app.test_client()
    payload = {"event_id": "evt-4494-01", "temperatura": 25.5}
    r1 = client.post("/eventos", json=payload)
    r2 = client.post("/eventos", json=payload)
    assert r1.status_code == 201
    assert r2.status_code == 200
    assert r2.get_json()["status"] == "duplicado_ignorado"
    assert len(eventos_processados) == 1
