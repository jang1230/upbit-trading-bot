"""
Base Strategy Class
모든 매매 전략의 베이스 클래스
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import logging
import pandas as pd
import numpy as np

logger = logging.getLogger(__name__)


class SignalType(Enum):
    """매매 신호 타입"""
    BUY = "BUY"
    SELL = "SELL"
    HOLD = "HOLD"
    CLOSE = "CLOSE"  # Close position


@dataclass
class Signal:
    """매매 신호"""
    type: SignalType
    symbol: str
    price: float
    strength: float  # 0.0 to 1.0
    volume: Optional[float] = None
    reason: str = ""
    stop_loss: Optional[float] = None
    take_profit: Optional[float] = None
    metadata: Dict = None


class BaseStrategy(ABC):
    """
    Base class for all trading strategies
    """
    
    def __init__(self, params: Dict = None):
        """
        Initialize strategy
        
        Args:
            params: Strategy parameters
        """
        self.params = params or {}
        self.name = self.__class__.__name__
        self.indicators = {}
        self.signals_history = []
        self.position = None
        
        # Default parameters
        self.timeframe = self.params.get('timeframe', '15m')
        self.lookback_period = self.params.get('lookback_period', 100)
        self.min_signal_strength = self.params.get('min_signal_strength', 0.5)
        
        logger.info(f"Initialized strategy: {self.name}")
    
    @abstractmethod
    def calculate_indicators(self, data: pd.DataFrame) -> Dict:
        """
        Calculate technical indicators
        
        Args:
            data: Market data (OHLCV)
            
        Returns:
            Dictionary of indicators
        """
        pass
    
    @abstractmethod
    def generate_signal(self, data: pd.DataFrame, indicators: Dict) -> Optional[Signal]:
        """
        Generate trading signal based on indicators
        
        Args:
            data: Market data
            indicators: Calculated indicators
            
        Returns:
            Trading signal or None
        """
        pass
    
    def analyze(self, market_data: pd.DataFrame) -> Optional[Signal]:
        """
        Main analysis method
        
        Args:
            market_data: Market data DataFrame with columns [open, high, low, close, volume]
            
        Returns:
            Trading signal or None
        """
        try:
            # Validate data
            if not self.validate_data(market_data):
                logger.warning("Invalid market data")
                return None
            
            # Calculate indicators
            self.indicators = self.calculate_indicators(market_data)
            
            # Generate signal
            signal = self.generate_signal(market_data, self.indicators)
            
            # Validate signal
            if signal and self.validate_signal(signal):
                # Apply risk management
                signal = self.apply_risk_management(signal, market_data)
                
                # Store signal history
                self.signals_history.append(signal)
                
                logger.info(f"Generated signal: {signal.type.value} for {signal.symbol} "
                          f"at {signal.price} with strength {signal.strength}")
                
                return signal
            
            return None
            
        except Exception as e:
            logger.error(f"Strategy analysis failed: {e}")
            return None
    
    def validate_data(self, data: pd.DataFrame) -> bool:
        """
        Validate market data
        
        Args:
            data: Market data DataFrame
            
        Returns:
            True if data is valid
        """
        required_columns = ['open', 'high', 'low', 'close', 'volume']
        
        # Check columns
        if not all(col in data.columns for col in required_columns):
            logger.error(f"Missing required columns. Required: {required_columns}")
            return False
        
        # Check data length
        if len(data) < self.lookback_period:
            logger.error(f"Insufficient data. Required: {self.lookback_period}, Got: {len(data)}")
            return False
        
        # Check for NaN values
        if data[required_columns].isnull().any().any():
            logger.error("Data contains NaN values")
            return False
        
        return True
    
    def validate_signal(self, signal: Signal) -> bool:
        """
        Validate trading signal
        
        Args:
            signal: Trading signal
            
        Returns:
            True if signal is valid
        """
        # Check signal strength
        if signal.strength < self.min_signal_strength:
            logger.debug(f"Signal strength too low: {signal.strength} < {self.min_signal_strength}")
            return False
        
        # Check if we already have a position
        if self.position:
            if signal.type == SignalType.BUY and self.position['side'] == 'long':
                logger.debug("Already in long position")
                return False
            elif signal.type == SignalType.SELL and self.position['side'] == 'short':
                logger.debug("Already in short position")
                return False
        
        return True
    
    def apply_risk_management(self, signal: Signal, data: pd.DataFrame) -> Signal:
        """
        Apply risk management to signal
        
        Args:
            signal: Original signal
            data: Market data
            
        Returns:
            Signal with risk management applied
        """
        current_price = float(data.iloc[-1]['close'])
        
        # Calculate stop loss if not provided
        if not signal.stop_loss:
            if signal.type == SignalType.BUY:
                # Use ATR or percentage-based stop loss
                atr = self.calculate_atr(data)
                signal.stop_loss = current_price - (atr * 2)  # 2 ATR stop loss
            elif signal.type == SignalType.SELL:
                atr = self.calculate_atr(data)
                signal.stop_loss = current_price + (atr * 2)
        
        # Calculate take profit if not provided
        if not signal.take_profit:
            risk = abs(current_price - signal.stop_loss)
            reward_ratio = self.params.get('risk_reward_ratio', 2.0)
            
            if signal.type == SignalType.BUY:
                signal.take_profit = current_price + (risk * reward_ratio)
            elif signal.type == SignalType.SELL:
                signal.take_profit = current_price - (risk * reward_ratio)
        
        return signal
    
    def calculate_atr(self, data: pd.DataFrame, period: int = 14) -> float:
        """
        Calculate Average True Range
        
        Args:
            data: Market data
            period: ATR period
            
        Returns:
            ATR value
        """
        high = data['high']
        low = data['low']
        close = data['close']
        
        # Calculate True Range
        tr1 = high - low
        tr2 = abs(high - close.shift())
        tr3 = abs(low - close.shift())
        
        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        
        # Calculate ATR
        atr = tr.rolling(window=period).mean().iloc[-1]
        
        return float(atr)
    
    def update_position(self, position: Optional[Dict]):
        """
        Update current position
        
        Args:
            position: Position details or None
        """
        self.position = position
    
    def get_performance_metrics(self) -> Dict:
        """
        Get strategy performance metrics
        
        Returns:
            Performance metrics dictionary
        """
        if not self.signals_history:
            return {}
        
        total_signals = len(self.signals_history)
        buy_signals = sum(1 for s in self.signals_history if s.type == SignalType.BUY)
        sell_signals = sum(1 for s in self.signals_history if s.type == SignalType.SELL)
        
        return {
            'total_signals': total_signals,
            'buy_signals': buy_signals,
            'sell_signals': sell_signals,
            'avg_signal_strength': np.mean([s.strength for s in self.signals_history])
        }
    
    def reset(self):
        """Reset strategy state"""
        self.indicators = {}
        self.signals_history = []
        self.position = None
        logger.info(f"Strategy {self.name} reset")