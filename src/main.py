#!/usr/bin/env python3
"""
Upbit Trading Bot Main Entry Point
업비트 자동매매 봇 메인 실행 파일
"""

import os
import sys
import asyncio
import logging
import signal
import argparse
import yaml
from datetime import datetime
from typing import Dict, Optional
from dotenv import load_dotenv

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.api.upbit_client import UpbitClient
from src.strategies.ma_cross import MACrossStrategy
from src.strategies.base import SignalType

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('data/logs/bot.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class TradingBot:
    """Main Trading Bot Class"""
    
    def __init__(self, config_path: str = 'config.yaml'):
        """
        Initialize Trading Bot
        
        Args:
            config_path: Path to configuration file
        """
        self.config = self.load_config(config_path)
        self.client = UpbitClient()
        self.strategy = None
        self.running = False
        self.position = None
        
        # Trading parameters
        self.trading_mode = self.config['trading']['mode']
        self.symbols = self.config['trading']['symbols']
        self.default_strategy = self.config['trading']['default_strategy']
        
        logger.info(f"Trading Bot initialized in {self.trading_mode} mode")
    
    def load_config(self, config_path: str) -> Dict:
        """Load configuration from YAML file"""
        try:
            with open(config_path, 'r') as f:
                config = yaml.safe_load(f)
            logger.info(f"Configuration loaded from {config_path}")
            return config
        except Exception as e:
            logger.error(f"Failed to load config: {e}")
            raise
    
    def initialize_strategy(self, strategy_name: str, symbol: str) -> None:
        """
        Initialize trading strategy
        
        Args:
            strategy_name: Name of the strategy
            symbol: Trading symbol
        """
        strategy_config = self.config['strategies'].get(strategy_name, {})
        strategy_config['symbol'] = symbol
        
        if strategy_name == 'ma_cross':
            self.strategy = MACrossStrategy(strategy_config)
        else:
            raise ValueError(f"Unknown strategy: {strategy_name}")
        
        logger.info(f"Strategy '{strategy_name}' initialized for {symbol}")
    
    async def fetch_market_data(self, symbol: str, interval: str = 'minutes/15', 
                               count: int = 200) -> Optional[Dict]:
        """
        Fetch market data
        
        Args:
            symbol: Trading symbol
            interval: Candle interval
            count: Number of candles
            
        Returns:
            Market data dictionary
        """
        try:
            import pandas as pd
            
            # Fetch candle data
            candles = self.client.get_candles(symbol, interval, count)
            
            if not candles:
                logger.warning(f"No candle data received for {symbol}")
                return None
            
            # Convert to DataFrame
            df = pd.DataFrame(candles)
            df['timestamp'] = pd.to_datetime(df['candle_date_time_utc'])
            df.set_index('timestamp', inplace=True)
            
            # Rename columns to standard format
            df = df.rename(columns={
                'opening_price': 'open',
                'high_price': 'high',
                'low_price': 'low',
                'trade_price': 'close',
                'candle_acc_trade_volume': 'volume'
            })
            
            # Select required columns
            df = df[['open', 'high', 'low', 'close', 'volume']]
            
            # Sort by timestamp
            df.sort_index(inplace=True)
            
            return df
            
        except Exception as e:
            logger.error(f"Failed to fetch market data: {e}")
            return None
    
    async def execute_trade(self, signal) -> bool:
        """
        Execute trade based on signal
        
        Args:
            signal: Trading signal
            
        Returns:
            True if trade executed successfully
        """
        try:
            if self.trading_mode == 'dry_run':
                logger.info(f"[DRY RUN] Would execute {signal.type.value} order for {signal.symbol} "
                          f"at {signal.price} with strength {signal.strength}")
                
                # Update position in dry run mode
                if signal.type == SignalType.BUY:
                    self.position = {
                        'symbol': signal.symbol,
                        'side': 'long',
                        'entry_price': signal.price,
                        'volume': signal.volume or 0.001,
                        'timestamp': datetime.now()
                    }
                elif signal.type in [SignalType.SELL, SignalType.CLOSE]:
                    self.position = None
                
                return True
            
            elif self.trading_mode == 'live':
                # Get account balance
                balance = self.client.get_balance('KRW')
                logger.info(f"Current KRW balance: {balance:,.0f}")
                
                if signal.type == SignalType.BUY:
                    # Calculate order amount
                    max_position = self.config['risk_management']['max_position_size']
                    order_amount = min(balance * 0.1, max_position)  # Use 10% of balance
                    
                    # Place buy order
                    order = self.client.buy_market_order(signal.symbol, order_amount)
                    logger.info(f"Buy order placed: {order}")
                    
                    # Update position
                    self.position = {
                        'symbol': signal.symbol,
                        'side': 'long',
                        'entry_price': signal.price,
                        'order_id': order['uuid'],
                        'timestamp': datetime.now()
                    }
                    
                elif signal.type == SignalType.SELL or signal.type == SignalType.CLOSE:
                    # Get coin balance
                    coin = signal.symbol.split('-')[1]
                    coin_balance = self.client.get_balance(coin)
                    
                    if coin_balance > 0:
                        # Place sell order
                        order = self.client.sell_market_order(signal.symbol, coin_balance)
                        logger.info(f"Sell order placed: {order}")
                        
                        # Clear position
                        self.position = None
                
                return True
                
        except Exception as e:
            logger.error(f"Failed to execute trade: {e}")
            return False
    
    async def run_strategy_loop(self, symbol: str):
        """
        Main strategy execution loop
        
        Args:
            symbol: Trading symbol
        """
        logger.info(f"Starting strategy loop for {symbol}")
        
        while self.running:
            try:
                # Fetch market data
                market_data = await self.fetch_market_data(symbol)
                
                if market_data is not None and len(market_data) > 0:
                    # Update strategy position
                    self.strategy.update_position(self.position)
                    
                    # Analyze market and generate signal
                    signal = self.strategy.analyze(market_data)
                    
                    if signal:
                        logger.info(f"Signal generated: {signal}")
                        
                        # Execute trade
                        success = await self.execute_trade(signal)
                        
                        if success:
                            logger.info(f"Trade executed successfully")
                        else:
                            logger.warning(f"Trade execution failed")
                
                # Wait before next iteration
                await asyncio.sleep(60)  # Check every minute
                
            except Exception as e:
                logger.error(f"Error in strategy loop: {e}")
                await asyncio.sleep(10)
    
    async def start(self):
        """Start the trading bot"""
        logger.info("Starting Trading Bot...")
        self.running = True
        
        # Initialize strategy for first symbol
        symbol = self.symbols[0]
        self.initialize_strategy(self.default_strategy, symbol)
        
        # Run strategy loop
        await self.run_strategy_loop(symbol)
    
    def stop(self):
        """Stop the trading bot"""
        logger.info("Stopping Trading Bot...")
        self.running = False
        
        # Close any open positions if in live mode
        if self.trading_mode == 'live' and self.position:
            logger.warning("Closing open position before shutdown")
            # Implement position closing logic here
    
    def signal_handler(self, signum, frame):
        """Handle shutdown signals"""
        logger.info(f"Received signal {signum}")
        self.stop()
        sys.exit(0)


def main():
    """Main function"""
    parser = argparse.ArgumentParser(description='Upbit Trading Bot')
    parser.add_argument('--config', type=str, default='config.yaml',
                       help='Path to configuration file')
    parser.add_argument('--mode', type=str, choices=['dry_run', 'live'],
                       help='Trading mode')
    parser.add_argument('--strategy', type=str,
                       help='Trading strategy to use')
    parser.add_argument('--symbol', type=str,
                       help='Trading symbol (e.g., KRW-BTC)')
    
    args = parser.parse_args()
    
    # Create data directories if they don't exist
    os.makedirs('data/logs', exist_ok=True)
    
    # Initialize bot
    bot = TradingBot(args.config)
    
    # Override config with command line arguments
    if args.mode:
        bot.trading_mode = args.mode
        logger.info(f"Trading mode set to: {args.mode}")
    
    if args.strategy:
        bot.default_strategy = args.strategy
        logger.info(f"Strategy set to: {args.strategy}")
    
    if args.symbol:
        bot.symbols = [args.symbol]
        logger.info(f"Symbol set to: {args.symbol}")
    
    # Set up signal handlers
    signal.signal(signal.SIGINT, bot.signal_handler)
    signal.signal(signal.SIGTERM, bot.signal_handler)
    
    # Run bot
    try:
        asyncio.run(bot.start())
    except KeyboardInterrupt:
        logger.info("Bot stopped by user")
    except Exception as e:
        logger.error(f"Bot crashed: {e}")
    finally:
        bot.stop()


if __name__ == "__main__":
    main()