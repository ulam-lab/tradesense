# C:\Projects\tradesense\src\trading_env.py

import gymnasium as gym
from gymnasium import spaces
import numpy as np
import pandas as pd
import time
from stable_baselines3 import DQN
import torch
from typing import Dict, Any, Optional, Tuple
from torch.utils.tensorboard import SummaryWriter
from src.logger import get_logger

logger = get_logger(__name__)

class TradingEnv(gym.Env):
    """
    Środowisko tradingowe z możliwością handlu long i short (z dźwignią x1) oraz limitem inwestycji 10% kapitału na świecę.
    
    Akcje:
      0: HOLD – brak zmiany pozycji.
      1: SWITCH_TO_LONG – otwarcie lub dodanie do pozycji long.
      2: SWITCH_TO_SHORT – otwarcie lub dodanie do pozycji short.
      
    Logika:
      - Gdy agent znajduje się w stanie flat (0), przy akcjach 1 lub 2 otwiera odpowiednią pozycję, inwestując min(10% * balance, 10% * balance but at least 1).
      - Gdy agent już posiada pozycję, wykonanie tej samej akcji powoduje dodanie do pozycji (aktualizacja średniej ceny wejścia przy wadze proporcjonalnej do zainwestowanej kwoty).
      - Przy zmianie kierunku (np. agent będący long wybiera SWITCH_TO_SHORT) pozycja jest zamykana – obliczany jest ROI z zastosowaniem czynnika zależnego od długości trwania transakcji (factor = max(0.1, 1 - (duration-1)/(max_duration-1))), a następnie otwierana jest pozycja przeciwna.
      - Każda operacja otwarcia lub dodania do pozycji wiąże się z odjęciem 0.5% prowizji od kwoty inwestycji.
      
    Epizod kończy się, gdy:
      - Saldo (balance) spadnie do 0 lub poniżej,
      - lub gdy przetworzone zostaną wszystkie dane.
      
    Dodatkowo:
      - Licznik świec (candles_played) jest aktualizowany przy każdym kroku,
      - Jeśli został przekazany SummaryWriter, logowane są metryki (balance, candles_played) dla TensorBoard.
    """
    metadata = {"render_modes": ["human"]}
    
    def __init__(self, data: pd.DataFrame, max_duration: int = 60, summary_writer: Optional[SummaryWriter] = None):
        super(TradingEnv, self).__init__()
        self.data = data.sort_values("ts").reset_index(drop=True)
        self.max_duration: int = max_duration  # maksymalny czas trwania transakcji (w świecach)
        self.current_step: int = 0
        self.candles_played: int = 0
        
        # Przyjmujemy, że stan to wszystkie kolumny numeryczne (pomijając 'ts')
        feature_columns = [col for col in self.data.columns if col != "ts"]
        self.feature_data: np.ndarray = self.data[feature_columns].values.astype(np.float32)
        
        self.observation_space = spaces.Box(
            low=-np.inf,
            high=np.inf,
            shape=(self.feature_data.shape[1],),
            dtype=np.float32
        )
        
        # Przestrzeń akcji: 0 = HOLD, 1 = SWITCH_TO_LONG, 2 = SWITCH_TO_SHORT
        self.action_space = spaces.Discrete(3)
        
        # Parametry finansowe
        self.initial_balance: float = 100.0
        self.balance: float = self.initial_balance

        # Używaj max 5% aktualnego salda
        self.balance_percent: float = 0.05
        self.commision_percent: float = 0.005
        
        # Pozycja: 0 = brak, 1 = long, -1 = short
        self.position: int = 0
        self.investment: float = 0.0  # Kwota zainwestowana w bieżącej pozycji
        self.avg_entry_price: Optional[float] = None
        self.entry_step: Optional[int] = None
        
        # TensorBoard writer (opcjonalnie)
        self.writer: Optional[SummaryWriter] = summary_writer

    def reset(self, seed: Optional[int] = None, options: Optional[dict] = None) -> Tuple[np.ndarray, Dict]:
        if seed is not None:
            self.seed(seed)
        self.current_step = 0
        self.candles_played = 0
        self.balance = self.initial_balance
        self.position = 0
        self.investment = 0.0
        self.avg_entry_price = None
        self.entry_step = None
        return self.feature_data[self.current_step], {}

    def step(self, action: int) -> Tuple[np.ndarray, float, bool, bool, Dict[str, Any]]:
        reward: float = 0.0
        current_price: float = self.data['close'].iloc[self.current_step]
        self.candles_played += 1

        # Obliczenie kwoty inwestycji: 10% z salda, min. 1
        invest: float = max(1.0, self.balance_percent * self.balance)
        commission: float = invest * self.commision_percent

        # Logowanie do TensorBoard, jeśli dostępny
        if self.writer is not None:
            self.writer.add_scalar("env/balance", self.balance, self.current_step)
            self.writer.add_scalar("env/candles_played", self.candles_played, self.current_step)
        
        # Logika akcji
        if action == 1:  # SWITCH_TO_LONG
            if self.position == 0:
                # Otwieramy nową pozycję long
                self.balance -= commission
                self.investment = invest
                self.avg_entry_price = current_price
                self.position = 1
                self.entry_step = self.current_step
            elif self.position == 1:
                # Dodajemy do istniejącej pozycji long
                self.balance -= commission
                total_investment = self.investment + invest
                self.avg_entry_price = (self.avg_entry_price * self.investment + current_price * invest) / total_investment
                self.investment = total_investment
            elif self.position == -1:
                # Zamykamy pozycję short i otwieramy long
                duration: int = self.current_step - self.entry_step
                roi_close: float = (self.avg_entry_price - current_price) / self.avg_entry_price
                factor: float = max(0.1, 1 - (duration - 1) / (self.max_duration - 1))
                reward = roi_close * factor
                self.balance *= (1 + roi_close)
                # Po zamknięciu short, otwieramy long
                invest = max(1.0, self.balance_percent * self.balance)
                commission = invest * self.commision_percent
                self.balance -= commission
                self.investment = invest
                self.avg_entry_price = current_price
                self.position = 1
                self.entry_step = self.current_step

        elif action == 2:  # SWITCH_TO_SHORT
            if self.position == 0:
                # Otwieramy nową pozycję short
                self.balance -= commission
                self.investment = invest
                self.avg_entry_price = current_price
                self.position = -1
                self.entry_step = self.current_step
            elif self.position == -1:
                # Dodajemy do istniejącej pozycji short
                self.balance -= commission
                total_investment = self.investment + invest
                self.avg_entry_price = (self.avg_entry_price * self.investment + current_price * invest) / total_investment
                self.investment = total_investment
            elif self.position == 1:
                # Zamykamy pozycję long i otwieramy short
                duration: int = self.current_step - self.entry_step
                roi_close: float = (current_price - self.avg_entry_price) / self.avg_entry_price
                factor: float = max(0.1, 1 - (duration - 1) / (self.max_duration - 1))
                reward = roi_close * factor
                self.balance *= (1 + roi_close)
                # Po zamknięciu long, otwieramy short
                invest = max(1.0, self.balance_percent * self.balance)
                commission = invest * self.commision_percent
                self.balance -= commission
                self.investment = invest
                self.avg_entry_price = current_price
                self.position = -1
                self.entry_step = self.current_step
        
        # Action 0: HOLD – nie zmieniamy pozycji

        self.action = action
        self.reward = reward

        self.current_step += 1

        # Zakończenie epizodu: saldo <= 0 lub brak kolejnych danych
        done: bool = self.balance <= 0 or self.current_step >= len(self.data) - 1
        next_state: np.ndarray = self.feature_data[self.current_step] if self.current_step < len(self.feature_data) else self.feature_data[-1]
        info: Dict[str, Any] = {
            "balance": self.balance,
            "candles_played": self.candles_played,
            "position": self.position,
            "investment": self.investment
        }
        # Gymnasium API: (observation, reward, terminated, truncated, info)
        terminated: bool = done
        truncated: bool = False  # Można dostosować jeżeli wystąpi limit czasowy
        return next_state, reward, terminated, truncated, info

    def render(self, mode="human", close: bool = False) -> None:
        # print(f"Step: {self.current_step}, Balance: {self.balance}, Position: {self.position}, Investment: {self.investment}, Candles played: {self.candles_played}")
        print(f"Step: {self.current_step}, Action: {self.action}, Reward: {self.reward:.20f}, Balance: {self.balance:.2f}, Candles: {self.candles_played}")
        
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
            # logger.info("not isinstance")
            obs = obs.reshape(1, -1)
        obs_tensor = torch.tensor(obs, dtype=torch.float32).to(self.device)
        with torch.no_grad():
            q_values = self.model(obs_tensor)
        # logger.info("Q-values: %s", q_values.cpu().numpy())
        action = q_values.argmax(dim=1).cpu().numpy().item()
        return action, None

if __name__ == "__main__":
    import pandas as pd
    data = pd.read_csv("data/test_data_backtest_v1.csv", parse_dates=["ts"])
    env = TradingEnv(data, max_duration=60)
    obs, info = env.reset()

    logger.info("Sample observation shape: %s", obs.shape)
    input_dim = len(obs)
    output_dim = 3  # Oczekujemy 3 akcji: BUY, HOLD, SELL
    device = "cuda" if torch.cuda.is_available() else "cpu"
    #model_path = "models/dqn_trading_agent_v1_5x10.zip"  # Ścieżka do modelu DQN
    model_path = "models/student_model_3000.pt"  # Ścieżka do modelu studenta      

    if model_path.endswith(".zip"):
        model = DQN.load(model_path)
        logger.info("Loaded DQN model from '%s'", model_path)
    elif model_path.endswith(".pt"):
        model = StudentWrapper(model_path, input_dim, output_dim, device=device)
        logger.info("Loaded Student model from '%s'", model_path)

    candle_count = 0
    total_reward = 0.0
    trade_count = 0 

    done = False
    while not done:
        candle_count += 1
        action, _ = model.predict(obs)
        obs, reward, done, truncated, info = env.step(action)
        total_reward += reward
        if reward != 0:
            trade_count += 1
        env.render()
        if truncated:
            done = True
            
    print("Total reward:", total_reward)
    print("Trade count:", trade_count)
    print("Final balance:", env.balance)
    print("Final position:", env.position)
    print("Final investment:", env.investment)

    print("Final info:", info)
