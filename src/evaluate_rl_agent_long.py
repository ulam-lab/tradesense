# C:\Projects\tradesense\src\evaluate_rl_agent_long.py

import time
import argparse
import pandas as pd
import torch
from stable_baselines3 import DQN
from src.trading_env import TradingEnv
from src.logger import get_logger

logger = get_logger(__name__)

class StudentWrapper:
    def __init__(self, state_dict_path: str, input_dim: int, output_dim: int, device: str = "cpu") -> None:
        from src.train_student import StudentModel  # StudentModel musi być zdefiniowany tak, by oczekiwał podanego input_dim i output_dim
        self.device = device
        self.model = StudentModel(input_dim, output_dim).to(device)
        try:
            self.model.load_state_dict(torch.load(state_dict_path, map_location=device))
            logger.info("Student model loaded successfully from '%s'", state_dict_path)
        except Exception as e:
            logger.error("Failed to load student model from '%s': %s", state_dict_path, e, exc_info=True)
            raise

    def predict(self, obs):
        if not isinstance(obs, (list, tuple)) and obs.ndim == 1:
            obs = obs.reshape(1, -1)
        obs_tensor = torch.tensor(obs, dtype=torch.float32).to(self.device)
        with torch.no_grad():
            q_values = self.model(obs_tensor)
        # logger.info("Q-values: %s", q_values.cpu().numpy())
        action = q_values.argmax(dim=1).cpu().numpy().item()
        return action, None

def load_data(filepath: str) -> pd.DataFrame:
    try:
        data = pd.read_csv(filepath, parse_dates=["ts"])
        logger.info("Data loaded successfully from '%s'", filepath)
        return data
    except Exception as e:
        logger.error("Error loading data from '%s': %s", filepath, e)
        raise

def evaluate_agent(model_path: str, data_filepath: str, evaluate_count: int) -> None:
    data = load_data(data_filepath)
    env = TradingEnv(data)
    
    sample_obs, _ = env.reset()
    logger.info("Sample observation shape: %s", sample_obs.shape)
    input_dim = len(sample_obs)
    output_dim = 3  # Oczekujemy 3 akcji: BUY, HOLD, SELL
    device = "cuda" if torch.cuda.is_available() else "cpu"
    
    logger.info("Evaluating agent with input_dim: %d, output_dim: %d on device: %s", input_dim, output_dim, device)
    
    try:
        if model_path.endswith(".zip"):
            model = DQN.load(model_path)
            logger.info("Loaded DQN model from '%s'", model_path)
        elif model_path.endswith(".pt"):
            model = StudentWrapper(model_path, input_dim, output_dim, device=device)
            logger.info("Loaded Student model from '%s'", model_path)
        else:
            raise ValueError("Unsupported model file format")
    except Exception as e:
        logger.error("Failed to load model: %s", e, exc_info=True)
        return
    
    # Przygotowanie tabeli wyników
    results = []
    print(f"\n{'EPISODE':<10}{'REWARD':<14}{'BALANCE':<14}{'CANDLES':<14}{'TRANSACTIONS':<14}{'DURATION':<14}")
    print("-" * 80)
    
    for n in range(evaluate_count):
        start_time = time.time()
        
        obs, _ = env.reset()
        if len(obs) != input_dim:
            logger.error("Input dimension mismatch: expected %d, got %d", input_dim, len(obs))
            return
        
        done = False
        total_reward = 0.0
        candle_count = 0
        trade_count = 0
        
        while not done:
            candle_count += 1
            action, _ = model.predict(obs)
            obs, reward, done, truncated, info = env.step(action)
            total_reward += reward
            if reward != 0:
                trade_count += 1
        
        end_time = time.time()
        duration = end_time - start_time
        final_balance = info.get("balance", 0.0)
        
        # Zapis wyników do tabeli
        results.append({
            "episode": n + 1,
            "reward": total_reward,
            "balance": final_balance,
            "candles": candle_count,
            "transactions": trade_count,
            "duration": duration
        })
        
        # Wyświetlenie wiersza tabeli
        print(f"{n+1:<10}{total_reward:<14.2f}{final_balance:<14.2f}{candle_count:<14}{trade_count:<14}{duration:<14.2f}")
    
    # Podsumowanie wyników
    print("-" * 80)
    summary = {
        "reward": [r["reward"] for r in results],
        "balance": [r["balance"] for r in results],
        "candles": [r["candles"] for r in results],
        "transactions": [r["transactions"] for r in results],
        "duration": [r["duration"] for r in results]
    }
    print("Summary:")
    print(f"{'METRIC':<15}{'AVG':<14}{'MIN':<14}{'MAX':<14}")
    print("-" * 54)
    for metric, values in summary.items():
        print(f"{metric.upper():<15}{sum(values)/len(values):<14.2f}{min(values):<14.2f}{max(values):<14.2f}")
    
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Evaluate RL trading agent")
    parser.add_argument("--model", type=str, default="models/student_model.pt", help="Path to trained model")
    parser.add_argument("--data", type=str, default="data/test_data_backtest_v4.csv", help="Path to testing data CSV")
    parser.add_argument("--count", type=int, default=5, help="Number of evaluating episodes")
    args = parser.parse_args()
    
    evaluate_agent(args.model, args.data, args.count)
