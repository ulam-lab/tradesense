# src/database.py
from sqlalchemy.ext.asyncio import create_async_engine
import src.config

def get_async_engine():
    """
    Tworzy i zwraca nowy asynchroniczny silnik SQLAlchemy.
    (Mechanizm cache'owania został usunięty, aby silnik był tworzony z bieżącym event loopiem)
    """
    return create_async_engine(
        src.config.DATABASE_URI_ASYNC,
        echo=False,
        future=True,
        pool_size=5,       # przykładowa liczba połączeń w puli
        max_overflow=10    # przykładowa liczba dodatkowych połączeń
    )
