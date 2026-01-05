import pytest
import pandas as pd
import asyncio
from src.modules.async_strategy_long import async_strategy_long

@pytest.mark.asyncio
async def test_async_strategy_long_returns_valid_signal():
    signal = await async_strategy_long()
    assert signal in ["BUY", "HOLD"], f"Expected signal 'BUY' or 'HOLD', got {signal}"
