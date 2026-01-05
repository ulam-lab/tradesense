from fastapi.testclient import TestClient
from src.api.app import app

client = TestClient(app)

def test_full_flow():
    # Sprawdź, czy endpoint /status zwraca poprawny status
    response_status = client.get("/status")
    assert response_status.status_code == 200, "Endpoint /status nie działa poprawnie"
    data_status = response_status.json()
    assert data_status.get("status") == "ok", "Status w /status nie jest 'ok'"

    # Sprawdź, czy endpoint /signal zwraca sygnał tradingowy
    response_signal = client.get("/signal")
    assert response_signal.status_code == 200, "Endpoint /signal nie działa poprawnie"
    data_signal = response_signal.json()
    assert "trading_signal" in data_signal, "Brakuje klucza 'trading_signal' w odpowiedzi"
    assert data_signal["trading_signal"] in ["BUY", "HOLD"], "Sygnał powinien być 'BUY' lub 'HOLD'"
