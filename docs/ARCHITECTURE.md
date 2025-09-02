# 시스템 아키텍처 설계

## 🏗️ 전체 시스템 구조

```
┌─────────────────────────────────────────────────────────────┐
│                         사용자 인터페이스                      │
│  (Web Dashboard / Mobile App / Telegram Bot / CLI)          │
└─────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────┐
│                          API Gateway                         │
│              (인증, 라우팅, Rate Limiting)                    │
└─────────────────────────────────────────────────────────────┘
                                │
        ┌───────────────────────┼───────────────────────┐
        ▼                       ▼                       ▼
┌──────────────┐      ┌──────────────┐      ┌──────────────┐
│  Trading     │      │   Market     │      │  Portfolio   │
│  Engine      │◄────►│   Data       │◄────►│  Manager     │
│              │      │   Service    │      │              │
└──────────────┘      └──────────────┘      └──────────────┘
        │                       │                       │
        └───────────────────────┴───────────────────────┘
                                │
                ┌───────────────┼───────────────┐
                ▼               ▼               ▼
        ┌──────────────┐ ┌──────────────┐ ┌──────────────┐
        │   Database   │ │    Cache     │ │   Message    │
        │  (PostgreSQL)│ │   (Redis)    │ │    Queue     │
        └──────────────┘ └──────────────┘ └──────────────┘
```

## 📦 핵심 컴포넌트

### 1. Market Data Service
실시간 시장 데이터 수집 및 처리

```python
class MarketDataService:
    """시장 데이터 서비스"""
    
    def __init__(self):
        self.rest_client = UpbitRestClient()
        self.websocket_client = UpbitWebSocketClient()
        self.data_processor = DataProcessor()
        
    async def start(self):
        """서비스 시작"""
        # REST API로 초기 데이터 로드
        await self.load_initial_data()
        
        # WebSocket 실시간 구독
        await self.subscribe_to_streams()
        
        # 데이터 처리 시작
        await self.process_data_stream()
    
    async def subscribe_to_streams(self):
        """실시간 데이터 구독"""
        channels = [
            'ticker',      # 현재가
            'orderbook',   # 호가
            'trade'        # 체결
        ]
        await self.websocket_client.subscribe(channels)
```

#### 주요 기능
- **실시간 가격 수집**: WebSocket을 통한 실시간 시세 수신
- **호가창 관리**: 매수/매도 호가 실시간 업데이트
- **체결 데이터**: 실시간 거래 체결 정보
- **캔들 데이터**: 분/시간/일봉 데이터 수집
- **데이터 정규화**: 수신 데이터 검증 및 정제

### 2. Trading Engine
매매 전략 실행 및 주문 관리

```python
class TradingEngine:
    """트레이딩 엔진"""
    
    def __init__(self, strategy: BaseStrategy):
        self.strategy = strategy
        self.order_manager = OrderManager()
        self.risk_manager = RiskManager()
        
    async def execute_strategy(self):
        """전략 실행"""
        while self.is_running:
            # 시장 데이터 가져오기
            market_data = await self.get_market_data()
            
            # 전략 신호 생성
            signal = await self.strategy.generate_signal(market_data)
            
            # 리스크 체크
            if await self.risk_manager.validate(signal):
                # 주문 실행
                order = await self.order_manager.place_order(signal)
                
                # 주문 모니터링
                await self.monitor_order(order)
```

#### 주요 기능
- **전략 실행**: 다양한 매매 전략 플러그인 지원
- **주문 관리**: 주문 생성, 수정, 취소
- **포지션 추적**: 현재 보유 포지션 실시간 관리
- **손익 계산**: 실시간 수익률 계산
- **주문 최적화**: 슬리피지 최소화

### 3. Strategy Framework
매매 전략 프레임워크

```python
from abc import ABC, abstractmethod

class BaseStrategy(ABC):
    """전략 베이스 클래스"""
    
    def __init__(self, params: dict):
        self.params = params
        self.indicators = {}
        
    @abstractmethod
    async def generate_signal(self, market_data: dict) -> Signal:
        """매매 신호 생성"""
        pass
    
    @abstractmethod
    async def calculate_position_size(self, signal: Signal) -> float:
        """포지션 크기 계산"""
        pass

class MACrossStrategy(BaseStrategy):
    """이동평균 교차 전략"""
    
    async def generate_signal(self, market_data: dict) -> Signal:
        # 이동평균 계산
        ma_short = self.calculate_ma(market_data, self.params['short_period'])
        ma_long = self.calculate_ma(market_data, self.params['long_period'])
        
        # 교차 확인
        if ma_short > ma_long and self.prev_ma_short <= self.prev_ma_long:
            return Signal(type='BUY', strength=0.8)
        elif ma_short < ma_long and self.prev_ma_short >= self.prev_ma_long:
            return Signal(type='SELL', strength=0.8)
            
        return Signal(type='HOLD', strength=0.0)
```

#### 지원 전략
- **추세 추종**: MA Cross, Breakout, Trend Following
- **평균 회귀**: RSI Divergence, Bollinger Bands
- **차익거래**: Cross-Exchange, Triangular
- **그리드 트레이딩**: Fixed Grid, Dynamic Grid
- **마켓 메이킹**: Spread Trading, Liquidity Provision

### 4. Risk Management
리스크 관리 시스템

```python
class RiskManager:
    """리스크 관리자"""
    
    def __init__(self, config: dict):
        self.max_position_size = config['max_position_size']
        self.max_daily_loss = config['max_daily_loss']
        self.risk_per_trade = config['risk_per_trade']
        
    async def validate(self, signal: Signal) -> bool:
        """리스크 검증"""
        checks = [
            self.check_position_size(signal),
            self.check_daily_loss(),
            self.check_correlation(),
            self.check_market_conditions()
        ]
        
        return all(await asyncio.gather(*checks))
    
    async def calculate_stop_loss(self, entry_price: float) -> float:
        """손절가 계산"""
        atr = await self.calculate_atr()
        return entry_price - (atr * 2)  # 2 ATR 손절
```

#### 주요 기능
- **포지션 크기 관리**: Kelly Criterion, Fixed Fractional
- **손절매 설정**: ATR 기반, 고정 비율, Trailing Stop
- **리스크 한도**: 일일/주간/월간 손실 한도
- **상관관계 분석**: 포트폴리오 리스크 분산
- **마진 관리**: 레버리지 제한

### 5. Portfolio Manager
포트폴리오 관리

```python
class PortfolioManager:
    """포트폴리오 관리자"""
    
    def __init__(self):
        self.positions = {}
        self.balance_tracker = BalanceTracker()
        self.performance_analyzer = PerformanceAnalyzer()
        
    async def rebalance(self):
        """포트폴리오 리밸런싱"""
        target_weights = await self.calculate_target_weights()
        current_weights = await self.get_current_weights()
        
        trades = self.calculate_rebalancing_trades(
            current_weights, 
            target_weights
        )
        
        for trade in trades:
            await self.execute_rebalancing_trade(trade)
```

#### 주요 기능
- **자산 배분**: 동적 가중치 조정
- **리밸런싱**: 주기적 포트폴리오 조정
- **성과 분석**: 샤프 비율, 최대 낙폭
- **분산 투자**: 여러 암호화폐 동시 거래

## 🔄 데이터 플로우

### 1. 실시간 데이터 파이프라인
```
Upbit WebSocket → Data Receiver → Data Validator → Data Processor 
    ↓                                                      ↓
Redis Cache ← Data Aggregator ← Technical Indicators ← Normalizer
    ↓
Strategy Engine → Signal Generator → Risk Validator → Order Executor
```

### 2. 주문 실행 플로우
```
Signal Generated → Risk Check → Position Sizing → Order Creation
                                                        ↓
                                               Order Placement
                                                        ↓
                                               Order Monitoring
                                                        ↓
                                            Fill Confirmation
                                                        ↓
                                            Position Update
                                                        ↓
                                              P&L Tracking
```

## 💾 데이터 스토리지

### 1. PostgreSQL Schema
```sql
-- 주문 테이블
CREATE TABLE orders (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    symbol VARCHAR(20) NOT NULL,
    side VARCHAR(10) NOT NULL,
    order_type VARCHAR(20) NOT NULL,
    price DECIMAL(20, 8),
    quantity DECIMAL(20, 8) NOT NULL,
    status VARCHAR(20) NOT NULL,
    strategy_id VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    filled_at TIMESTAMP,
    metadata JSONB
);

-- 포지션 테이블
CREATE TABLE positions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    symbol VARCHAR(20) NOT NULL,
    side VARCHAR(10) NOT NULL,
    entry_price DECIMAL(20, 8) NOT NULL,
    quantity DECIMAL(20, 8) NOT NULL,
    current_price DECIMAL(20, 8),
    unrealized_pnl DECIMAL(20, 8),
    realized_pnl DECIMAL(20, 8),
    stop_loss DECIMAL(20, 8),
    take_profit DECIMAL(20, 8),
    opened_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    closed_at TIMESTAMP,
    status VARCHAR(20) DEFAULT 'OPEN'
);

-- 성과 테이블
CREATE TABLE performance (
    id SERIAL PRIMARY KEY,
    date DATE NOT NULL,
    total_value DECIMAL(20, 8),
    daily_return DECIMAL(10, 4),
    sharpe_ratio DECIMAL(10, 4),
    max_drawdown DECIMAL(10, 4),
    win_rate DECIMAL(10, 4),
    profit_factor DECIMAL(10, 4),
    metadata JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### 2. Redis 캐싱 전략
```python
# 캐시 키 구조
cache_keys = {
    'ticker': 'market:ticker:{symbol}',          # TTL: 1초
    'orderbook': 'market:orderbook:{symbol}',    # TTL: 1초
    'candle': 'market:candle:{symbol}:{interval}', # TTL: 60초
    'balance': 'account:balance:{currency}',     # TTL: 5초
    'position': 'position:{symbol}',             # TTL: 5초
}
```

## 🔐 보안 아키텍처

### 1. API 키 관리
```python
class SecureKeyManager:
    """보안 키 관리자"""
    
    def __init__(self):
        self.cipher = Fernet(self.load_master_key())
        
    def encrypt_api_key(self, api_key: str) -> bytes:
        """API 키 암호화"""
        return self.cipher.encrypt(api_key.encode())
        
    def decrypt_api_key(self, encrypted_key: bytes) -> str:
        """API 키 복호화"""
        return self.cipher.decrypt(encrypted_key).decode()
```

### 2. 접근 제어
- **IP 화이트리스트**: 허용된 IP만 접근
- **2FA 인증**: TOTP 기반 2단계 인증
- **역할 기반 접근**: Admin, Trader, Viewer 권한 분리

## 🚦 모니터링 시스템

### 1. 메트릭 수집
```python
metrics = {
    'system': {
        'cpu_usage': 'gauge',
        'memory_usage': 'gauge',
        'api_latency': 'histogram'
    },
    'trading': {
        'orders_placed': 'counter',
        'orders_filled': 'counter',
        'pnl': 'gauge',
        'positions': 'gauge'
    },
    'market': {
        'price': 'gauge',
        'volume': 'counter',
        'spread': 'gauge'
    }
}
```

### 2. 알림 시스템
```python
class AlertManager:
    """알림 관리자"""
    
    async def send_alert(self, level: str, message: str):
        """알림 전송"""
        if level == 'CRITICAL':
            await self.send_telegram(message)
            await self.send_email(message)
            await self.send_sms(message)
        elif level == 'WARNING':
            await self.send_telegram(message)
            await self.send_discord(message)
```

## 🔧 확장성 고려사항

### 1. 수평 확장
- **마이크로서비스**: 각 컴포넌트 독립 배포
- **로드 밸런싱**: 다중 인스턴스 운영
- **메시지 큐**: RabbitMQ/Kafka를 통한 비동기 처리

### 2. 성능 최적화
- **비동기 처리**: asyncio 기반 동시성
- **연결 풀링**: 데이터베이스 연결 재사용
- **메모리 캐싱**: 자주 사용되는 데이터 캐싱
- **배치 처리**: 대량 데이터 효율적 처리

## 📊 백테스팅 아키텍처

```python
class BacktestEngine:
    """백테스팅 엔진"""
    
    def __init__(self, strategy: BaseStrategy):
        self.strategy = strategy
        self.data_loader = HistoricalDataLoader()
        self.simulator = MarketSimulator()
        self.analyzer = PerformanceAnalyzer()
        
    async def run_backtest(self, start_date, end_date):
        """백테스트 실행"""
        # 과거 데이터 로드
        historical_data = await self.data_loader.load(start_date, end_date)
        
        # 시뮬레이션 실행
        results = await self.simulator.run(
            self.strategy,
            historical_data
        )
        
        # 성과 분석
        performance = await self.analyzer.analyze(results)
        
        return performance
```