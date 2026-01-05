# src/api/app.py
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from prometheus_fastapi_instrumentator import Instrumentator
from src.modules.async_strategy_long import async_strategy_long
from src.logger import get_logger
from typing import Dict

logger = get_logger(__name__)

app: FastAPI = FastAPI(title="Trading Agent API", version="1.0")

# Globalny middleware obsługi błędów
@app.middleware("http")
async def global_error_handler(request: Request, call_next):
    try:
        response = await call_next(request)
        return response
    except Exception as exc:
        logger.error("Nieoczekiwany błąd podczas obsługi requestu %s %s: %s", request.method, request.url, exc, exc_info=True)
        return JSONResponse(
            status_code=500,
            content={"detail": "Wewnętrzny błąd serwera. Proszę spróbować ponownie później."},
        )

# Instrumentacja metryk – automatyczne wystawianie endpointu /metrics
Instrumentator().instrument(app).expose(app)

@app.get("/status")
def get_status() -> Dict[str, str]:
    """
    Endpoint zwracający status API.
    """
    return {"status": "ok", "message": "Trading agent API is running."}

@app.get("/signal")
async def get_trading_signal() -> Dict[str, str]:
    """
    Endpoint generujący sygnał tradingowy przy użyciu strategii long.
    """
    signal: str = await async_strategy_long()
    return {"trading_signal": signal}
