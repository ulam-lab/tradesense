# C:\Projects\tradesense\src\train_rl_agent.py

import argparse
import gymnasium as gym
import pandas as pd
from stable_baselines3 import DQN
from stable_baselines3.common.callbacks import BaseCallback
from src.trading_env import TradingEnv
from torch.utils.tensorboard import SummaryWriter
import torch

def load_data(filepath: str) -> pd.DataFrame:
    return pd.read_csv(filepath, parse_dates=['ts'])

class TensorboardCallback(BaseCallback):
    """
    Callback to log custom metrics to TensorBoard during training.
    """
    def __init__(self, writer: SummaryWriter, verbose: int = 0):
        super(TensorboardCallback, self).__init__(verbose)
        self.writer = writer

    def _on_step(self) -> bool:
        # Logujemy aktualny krok i wartość epsilon (eksploracji)
        self.writer.add_scalar("training/step", self.num_timesteps, self.num_timesteps)
        self.writer.add_scalar("training/epsilon", self.model.exploration_rate, self.num_timesteps)
        return True

def train_agent(data_filepath: str, model_filepath: str, timesteps: int = 10000):
    data = load_data(data_filepath)
    # Utwórz SummaryWriter dla TensorBoard
    writer = SummaryWriter(log_dir="logs/dqn_tensorboard")
    
    # Tworzymy środowisko TradingEnv z max_duration = 60 i przekazujemy writer
    env = TradingEnv(data, max_duration=60, summary_writer=writer)
    
    # Sprawdzamy, czy dostępna jest GPU
    device = "cuda" if torch.cuda.is_available() else "cpu"
    
    # Utwórz model DQN z logowaniem do TensorBoard
    model = DQN(
        "MlpPolicy",
        env,
        verbose=1,
        tensorboard_log="logs/dqn_tensorboard",
        device=device,
        exploration_fraction=0.3,     # przykładowo: 20% całkowitych timesteps na eksplorację
        exploration_final_eps=0.1     # końcowa wartość epsilon = 0.1
    )
    
    # Trenuj model z callbackiem do logowania w TensorBoard
    model.learn(total_timesteps=timesteps, callback=TensorboardCallback(writer))
    
    model.save(model_filepath)
    print(f"Wytrenowano agenta RL i zapisano model do '{model_filepath}'.")
    writer.close()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train RL trading agent")
    parser.add_argument("--data", type=str, default="data/train_data_backtest.csv", help="Path to training data CSV")
    parser.add_argument("--model", type=str, default="models/dqn_trading_agent", help="Path to save trained model")
    parser.add_argument("--timesteps", type=int, default=50000, help="Number of training timesteps")
    args = parser.parse_args()
    
    train_agent(args.data, args.model, args.timesteps)