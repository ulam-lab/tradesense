from fastapi.testclient import TestClient
from src.api.app import app

client = TestClient(app)

def test_status_endpoint():
    response = client.get("/status")
    assert response.status_code == 200, "Endpoint /status nie zwraca statusu 200"
    data = response.json()
    assert data.get("status") == "ok", "Status nie jest 'ok'"
    assert "Trading agent API is running." in data.get("message", ""), "Brak właściwej wiadomości w /status"

def test_signal_endpoint():
    response = client.get("/signal")
    assert response.status_code == 200, "Endpoint /signal nie zwraca statusu 200"
    data = response.json()
    # Zakładamy, że strategia zwraca 'BUY' lub 'HOLD'
    assert "trading_signal" in data, "Brak klucza 'trading_signal' w odpowiedzi"
    assert data["trading_signal"] in ["BUY", "HOLD"], "Wartość trading_signal musi być 'BUY' lub 'HOLD'"
