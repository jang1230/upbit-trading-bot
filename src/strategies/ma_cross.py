"""
Moving Average Cross Strategy
이동평균선 교차 전략
"""

import pandas as pd
import numpy as np
from typing import Dict, Optional
from .base import BaseStrategy, Signal, SignalType
import logging

logger = logging.getLogger(__name__)


class MACrossStrategy(BaseStrategy):
    """
    Moving Average Crossover Strategy
    
    Buy when short MA crosses above long MA (Golden Cross)
    Sell when short MA crosses below long MA (Death Cross)
    """
    
    def __init__(self, params: Dict = None):
        """
        Initialize MA Cross Strategy
        
        Args:
            params: Strategy parameters
                - short_period: Short MA period (default: 20)
                - long_period: Long MA period (default: 50)
                - ma_type: Type of MA ('SMA' or 'EMA', default: 'SMA')
        """
        super().__init__(params)
        
        # Strategy specific parameters
        self.short_period = self.params.get('short_period', 20)
        self.long_period = self.params.get('long_period', 50)
        self.ma_type = self.params.get('ma_type', 'SMA').upper()
        
        # Validate parameters
        if self.short_period >= self.long_period:
            raise ValueError("Short period must be less than long period")
        
        # State tracking
        self.prev_short_ma = None
        self.prev_long_ma = None
        
        logger.info(f"MA Cross Strategy initialized: "
                   f"Short={self.short_period}, Long={self.long_period}, Type={self.ma_type}")
    
    def calculate_ma(self, data: pd.Series, period: int, ma_type: str = 'SMA') -> pd.Series:
        """
        Calculate Moving Average
        
        Args:
            data: Price series
            period: MA period
            ma_type: Type of MA ('SMA' or 'EMA')
            
        Returns:
            Moving average series
        """
        if ma_type == 'SMA':
            return data.rolling(window=period).mean()
        elif ma_type == 'EMA':
            return data.ewm(span=period, adjust=False).mean()
        else:
            raise ValueError(f"Unknown MA type: {ma_type}")
    
    def calculate_indicators(self, data: pd.DataFrame) -> Dict:
        """
        Calculate MA indicators
        
        Args:
            data: Market data
            
        Returns:
            Dictionary of indicators
        """
        close_prices = data['close']
        
        # Calculate moving averages
        short_ma = self.calculate_ma(close_prices, self.short_period, self.ma_type)
        long_ma = self.calculate_ma(close_prices, self.long_period, self.ma_type)
        
        # Calculate MA difference and ratio
        ma_diff = short_ma - long_ma
        ma_ratio = short_ma / long_ma
        
        # Calculate momentum
        momentum = close_prices.pct_change(periods=10).iloc[-1]
        
        # Calculate volume MA (for confirmation)
        volume_ma = data['volume'].rolling(window=20).mean()
        volume_ratio = data['volume'] / volume_ma
        
        indicators = {
            'short_ma': short_ma,
            'long_ma': long_ma,
            'ma_diff': ma_diff,
            'ma_ratio': ma_ratio,
            'current_short_ma': float(short_ma.iloc[-1]),
            'current_long_ma': float(long_ma.iloc[-1]),
            'prev_short_ma': float(short_ma.iloc[-2]) if len(short_ma) > 1 else None,
            'prev_long_ma': float(long_ma.iloc[-2]) if len(long_ma) > 1 else None,
            'momentum': float(momentum) if not pd.isna(momentum) else 0,
            'volume_ratio': float(volume_ratio.iloc[-1])
        }
        
        return indicators
    
    def generate_signal(self, data: pd.DataFrame, indicators: Dict) -> Optional[Signal]:
        """
        Generate trading signal based on MA crossover
        
        Args:
            data: Market data
            indicators: Calculated indicators
            
        Returns:
            Trading signal or None
        """
        current_price = float(data.iloc[-1]['close'])
        symbol = self.params.get('symbol', 'KRW-BTC')
        
        # Get MA values
        current_short = indicators['current_short_ma']
        current_long = indicators['current_long_ma']
        prev_short = indicators['prev_short_ma']
        prev_long = indicators['prev_long_ma']
        
        # Check if we have previous values
        if prev_short is None or prev_long is None:
            return None
        
        # Calculate signal strength based on multiple factors
        ma_spread = abs(current_short - current_long) / current_long
        momentum = indicators['momentum']
        volume_ratio = indicators['volume_ratio']
        
        # Golden Cross - Short MA crosses above Long MA
        if prev_short <= prev_long and current_short > current_long:
            # Calculate signal strength
            strength = self.calculate_signal_strength(
                ma_spread, momentum, volume_ratio, 'bullish'
            )
            
            # Calculate position size based on strength
            volume = self.calculate_position_size(strength)
            
            logger.info(f"Golden Cross detected: Short MA ({current_short:.2f}) > Long MA ({current_long:.2f})")
            
            return Signal(
                type=SignalType.BUY,
                symbol=symbol,
                price=current_price,
                strength=strength,
                volume=volume,
                reason=f"Golden Cross: {self.ma_type}{self.short_period} crossed above {self.ma_type}{self.long_period}",
                metadata={
                    'short_ma': current_short,
                    'long_ma': current_long,
                    'ma_spread': ma_spread,
                    'momentum': momentum
                }
            )
        
        # Death Cross - Short MA crosses below Long MA
        elif prev_short >= prev_long and current_short < current_long:
            # Calculate signal strength
            strength = self.calculate_signal_strength(
                ma_spread, momentum, volume_ratio, 'bearish'
            )
            
            # Calculate position size based on strength
            volume = self.calculate_position_size(strength)
            
            logger.info(f"Death Cross detected: Short MA ({current_short:.2f}) < Long MA ({current_long:.2f})")
            
            return Signal(
                type=SignalType.SELL,
                symbol=symbol,
                price=current_price,
                strength=strength,
                volume=volume,
                reason=f"Death Cross: {self.ma_type}{self.short_period} crossed below {self.ma_type}{self.long_period}",
                metadata={
                    'short_ma': current_short,
                    'long_ma': current_long,
                    'ma_spread': ma_spread,
                    'momentum': momentum
                }
            )
        
        # Check for exit signals if in position
        elif self.position:
            exit_signal = self.check_exit_conditions(
                current_price, current_short, current_long, indicators
            )
            if exit_signal:
                return exit_signal
        
        return None
    
    def calculate_signal_strength(self, ma_spread: float, momentum: float, 
                                 volume_ratio: float, direction: str) -> float:
        """
        Calculate signal strength based on multiple factors
        
        Args:
            ma_spread: Spread between MAs
            momentum: Price momentum
            volume_ratio: Volume relative to average
            direction: 'bullish' or 'bearish'
            
        Returns:
            Signal strength (0.0 to 1.0)
        """
        # Base strength from MA spread (0.3 weight)
        spread_strength = min(ma_spread * 10, 1.0) * 0.3
        
        # Momentum confirmation (0.4 weight)
        if direction == 'bullish':
            momentum_strength = max(0, min(momentum * 20, 1.0)) * 0.4
        else:
            momentum_strength = max(0, min(-momentum * 20, 1.0)) * 0.4
        
        # Volume confirmation (0.3 weight)
        volume_strength = min(max(volume_ratio - 1.0, 0) * 0.5, 1.0) * 0.3
        
        total_strength = spread_strength + momentum_strength + volume_strength
        
        return min(max(total_strength, 0.0), 1.0)
    
    def calculate_position_size(self, signal_strength: float) -> float:
        """
        Calculate position size based on signal strength
        
        Args:
            signal_strength: Signal strength (0.0 to 1.0)
            
        Returns:
            Position size
        """
        base_position = self.params.get('base_position_size', 0.1)
        max_position = self.params.get('max_position_size', 0.3)
        
        # Scale position size with signal strength
        position_size = base_position + (max_position - base_position) * signal_strength
        
        return position_size
    
    def check_exit_conditions(self, current_price: float, short_ma: float, 
                             long_ma: float, indicators: Dict) -> Optional[Signal]:
        """
        Check for exit conditions
        
        Args:
            current_price: Current market price
            short_ma: Current short MA value
            long_ma: Current long MA value
            indicators: All indicators
            
        Returns:
            Exit signal or None
        """
        if not self.position:
            return None
        
        symbol = self.position.get('symbol', 'KRW-BTC')
        entry_price = self.position.get('entry_price', current_price)
        
        # Check stop loss
        if self.position['side'] == 'long':
            # Exit long if price falls below long MA significantly
            if current_price < long_ma * 0.98:  # 2% below long MA
                return Signal(
                    type=SignalType.CLOSE,
                    symbol=symbol,
                    price=current_price,
                    strength=0.8,
                    reason="Stop loss: Price below long MA",
                    metadata={'exit_type': 'stop_loss'}
                )
            
            # Take profit if significant gain
            profit_pct = (current_price - entry_price) / entry_price
            if profit_pct > 0.05:  # 5% profit
                return Signal(
                    type=SignalType.CLOSE,
                    symbol=symbol,
                    price=current_price,
                    strength=0.7,
                    reason=f"Take profit: {profit_pct:.2%} gain",
                    metadata={'exit_type': 'take_profit', 'profit_pct': profit_pct}
                )
        
        return None
    
    def reset(self):
        """Reset strategy state"""
        super().reset()
        self.prev_short_ma = None
        self.prev_long_ma = None