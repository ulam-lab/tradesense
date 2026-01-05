cd C:\Projects\tradesense\
conda activate agent-env





uvicorn src.api.app:app --reload --port 8000

git add .
git commit -m ""

docker-compose up -d

pytest --maxfail=1



cd C:\Projects\tradesense\
conda activate agent-env39

$env:PYTHONPATH = (Get-Location).Path

tensorboard --logdir=logs/ --port=6006

mlflow ui

uvicorn src.api.app:app --reload --port 8000

pytest .\__tests__\test_async_strategy_long.py