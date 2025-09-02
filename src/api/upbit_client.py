"""
Upbit API Client
업비트 거래소 REST API 클라이언트
"""

import os
import jwt
import uuid
import hashlib
import requests
from typing import Dict, List, Optional, Any
from urllib.parse import urlencode, unquote
from dotenv import load_dotenv
import time
import logging

load_dotenv()

logger = logging.getLogger(__name__)


class UpbitClient:
    """업비트 REST API 클라이언트"""
    
    BASE_URL = "https://api.upbit.com/v1"
    
    def __init__(self, access_key: Optional[str] = None, secret_key: Optional[str] = None):
        """
        Initialize Upbit API Client
        
        Args:
            access_key: Upbit API access key
            secret_key: Upbit API secret key
        """
        self.access_key = access_key or os.getenv('UPBIT_ACCESS_KEY')
        self.secret_key = secret_key or os.getenv('UPBIT_SECRET_KEY')
        
        if not self.access_key or not self.secret_key:
            raise ValueError("API keys are required. Set UPBIT_ACCESS_KEY and UPBIT_SECRET_KEY")
        
        self.session = requests.Session()
        self.last_request_time = 0
        self.rate_limit_per_second = int(os.getenv('API_RATE_LIMIT_PER_SECOND', 10))
        
    def _create_jwt_token(self, payload: Optional[Dict] = None) -> str:
        """
        Create JWT token for authentication
        
        Args:
            payload: Request parameters
            
        Returns:
            JWT token string
        """
        jwt_payload = {
            'access_key': self.access_key,
            'nonce': str(uuid.uuid4()),
        }
        
        if payload:
            query_string = unquote(urlencode(payload, doseq=True))
            m = hashlib.sha512()
            m.update(query_string.encode())
            query_hash = m.hexdigest()
            
            jwt_payload['query_hash'] = query_hash
            jwt_payload['query_hash_alg'] = 'SHA512'
        
        return jwt.encode(jwt_payload, self.secret_key, algorithm='HS256')
    
    def _rate_limit(self):
        """Apply rate limiting"""
        current_time = time.time()
        time_since_last_request = current_time - self.last_request_time
        min_interval = 1.0 / self.rate_limit_per_second
        
        if time_since_last_request < min_interval:
            time.sleep(min_interval - time_since_last_request)
        
        self.last_request_time = time.time()
    
    def _request(self, method: str, endpoint: str, params: Optional[Dict] = None, 
                 auth_required: bool = True) -> Dict:
        """
        Make HTTP request to Upbit API
        
        Args:
            method: HTTP method (GET, POST, DELETE)
            endpoint: API endpoint
            params: Request parameters
            auth_required: Whether authentication is required
            
        Returns:
            API response as dictionary
        """
        self._rate_limit()
        
        url = f"{self.BASE_URL}{endpoint}"
        headers = {}
        
        if auth_required:
            jwt_token = self._create_jwt_token(params)
            headers['Authorization'] = f'Bearer {jwt_token}'
        
        try:
            if method == 'GET':
                response = self.session.get(url, params=params, headers=headers)
            elif method == 'POST':
                response = self.session.post(url, json=params, headers=headers)
            elif method == 'DELETE':
                response = self.session.delete(url, json=params, headers=headers)
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")
            
            response.raise_for_status()
            
            # Check for rate limit headers
            if 'Remaining-Req' in response.headers:
                remaining = response.headers['Remaining-Req']
                logger.debug(f"API Rate Limit - Remaining: {remaining}")
            
            return response.json()
            
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 429:
                logger.warning("Rate limit exceeded. Waiting before retry...")
                time.sleep(2)
                raise
            else:
                logger.error(f"API request failed: {e}")
                raise
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
            raise
    
    # Account APIs
    def get_accounts(self) -> List[Dict]:
        """Get all account balances"""
        return self._request('GET', '/accounts')
    
    def get_account(self, currency: str) -> Optional[Dict]:
        """Get specific currency balance"""
        accounts = self.get_accounts()
        for account in accounts:
            if account['currency'] == currency:
                return account
        return None
    
    # Order APIs
    def get_orders(self, market: Optional[str] = None, state: str = 'wait',
                   page: int = 1, limit: int = 100) -> List[Dict]:
        """
        Get list of orders
        
        Args:
            market: Market ID (e.g., 'KRW-BTC')
            state: Order state (wait, done, cancel)
            page: Page number
            limit: Number of items per page
            
        Returns:
            List of orders
        """
        params = {
            'state': state,
            'page': page,
            'limit': limit
        }
        if market:
            params['market'] = market
            
        return self._request('GET', '/orders', params)
    
    def get_order(self, uuid: str) -> Dict:
        """Get specific order details"""
        params = {'uuid': uuid}
        return self._request('GET', '/order', params)
    
    def place_order(self, market: str, side: str, volume: Optional[float] = None,
                   price: Optional[float] = None, ord_type: str = 'limit') -> Dict:
        """
        Place a new order
        
        Args:
            market: Market ID (e.g., 'KRW-BTC')
            side: Order side ('bid' for buy, 'ask' for sell)
            volume: Order volume
            price: Order price (for limit orders)
            ord_type: Order type ('limit', 'price', 'market')
            
        Returns:
            Order details
        """
        params = {
            'market': market,
            'side': side,
            'ord_type': ord_type
        }
        
        if ord_type == 'limit':
            if not volume or not price:
                raise ValueError("Volume and price are required for limit orders")
            params['volume'] = str(volume)
            params['price'] = str(price)
        elif ord_type == 'price' and side == 'bid':
            if not price:
                raise ValueError("Price is required for market buy orders")
            params['price'] = str(price)
        elif ord_type == 'market' and side == 'ask':
            if not volume:
                raise ValueError("Volume is required for market sell orders")
            params['volume'] = str(volume)
        
        return self._request('POST', '/orders', params)
    
    def cancel_order(self, uuid: str) -> Dict:
        """Cancel an order"""
        params = {'uuid': uuid}
        return self._request('DELETE', '/order', params)
    
    # Market APIs (Public - No authentication required)
    def get_markets(self) -> List[Dict]:
        """Get all available markets"""
        return self._request('GET', '/market/all', auth_required=False)
    
    def get_ticker(self, markets: List[str]) -> List[Dict]:
        """
        Get current ticker for markets
        
        Args:
            markets: List of market IDs
            
        Returns:
            List of ticker data
        """
        params = {'markets': ','.join(markets)}
        return self._request('GET', '/ticker', params, auth_required=False)
    
    def get_orderbook(self, markets: List[str]) -> List[Dict]:
        """
        Get orderbook for markets
        
        Args:
            markets: List of market IDs
            
        Returns:
            List of orderbook data
        """
        params = {'markets': ','.join(markets)}
        return self._request('GET', '/orderbook', params, auth_required=False)
    
    def get_candles(self, market: str, interval: str = 'minutes/1',
                   count: int = 200, to: Optional[str] = None) -> List[Dict]:
        """
        Get candle data
        
        Args:
            market: Market ID
            interval: Candle interval (minutes/1, minutes/3, etc.)
            count: Number of candles
            to: End time (UTC)
            
        Returns:
            List of candle data
        """
        endpoint = f'/candles/{interval}'
        params = {
            'market': market,
            'count': count
        }
        if to:
            params['to'] = to
            
        return self._request('GET', endpoint, params, auth_required=False)
    
    def get_trades(self, market: str, count: int = 100) -> List[Dict]:
        """
        Get recent trades
        
        Args:
            market: Market ID
            count: Number of trades
            
        Returns:
            List of trade data
        """
        params = {
            'market': market,
            'count': count
        }
        return self._request('GET', '/trades/ticks', params, auth_required=False)
    
    # Helper methods
    def buy_limit_order(self, market: str, volume: float, price: float) -> Dict:
        """Place a limit buy order"""
        return self.place_order(market, 'bid', volume, price, 'limit')
    
    def sell_limit_order(self, market: str, volume: float, price: float) -> Dict:
        """Place a limit sell order"""
        return self.place_order(market, 'ask', volume, price, 'limit')
    
    def buy_market_order(self, market: str, price: float) -> Dict:
        """Place a market buy order (buy with KRW amount)"""
        return self.place_order(market, 'bid', price=price, ord_type='price')
    
    def sell_market_order(self, market: str, volume: float) -> Dict:
        """Place a market sell order"""
        return self.place_order(market, 'ask', volume=volume, ord_type='market')
    
    def get_balance(self, currency: str = 'KRW') -> float:
        """Get available balance for a currency"""
        account = self.get_account(currency)
        if account:
            return float(account['balance'])
        return 0.0
    
    def get_current_price(self, market: str) -> float:
        """Get current price for a market"""
        ticker = self.get_ticker([market])
        if ticker:
            return float(ticker[0]['trade_price'])
        return 0.0


# Example usage
if __name__ == "__main__":
    # Initialize client
    client = UpbitClient()
    
    # Get account info
    accounts = client.get_accounts()
    print("Accounts:", accounts)
    
    # Get market info
    ticker = client.get_ticker(['KRW-BTC'])
    print("BTC Price:", ticker[0]['trade_price'] if ticker else "N/A")