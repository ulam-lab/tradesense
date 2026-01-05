import cProfile
import pstats
import asyncio
from src.async_etl_pipeline import async_etl_pipeline

async def run_etl_pipeline():
    await async_etl_pipeline()

def profile_etl_pipeline():
    # Tworzymy profil cProfile dla asynchronicznego ETL pipeline
    # Używamy asyncio.run, aby uruchomić naszą funkcję asynchroniczną
    cProfile.runctx("asyncio.run(run_etl_pipeline())", globals(), locals(), "etl_profile.prof")

if __name__ == "__main__":
    profile_etl_pipeline()
    # Aby wyświetlić wyniki w konsoli:
    stats = pstats.Stats("etl_profile.prof")
    stats.strip_dirs().sort_stats("cumulative").print_stats(10)
