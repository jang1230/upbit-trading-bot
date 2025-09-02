# 개발 환경 구성 가이드

## 🖥️ 시스템 요구사항

### 최소 사양
- **OS**: Windows 10/11, macOS 10.15+, Ubuntu 20.04+
- **RAM**: 4GB 이상
- **저장공간**: 10GB 이상
- **네트워크**: 안정적인 인터넷 연결 (최소 10Mbps)
- **Python**: 3.11 이상

### 권장 사양
- **OS**: Ubuntu 22.04 LTS (서버 배포용)
- **RAM**: 8GB 이상
- **저장공간**: SSD 50GB 이상
- **네트워크**: 전용선 또는 고정 IP
- **CPU**: 4코어 이상

## 🔧 개발 환경 설정

### 1. Python 설치

#### Windows
```bash
# Python 공식 사이트에서 다운로드
# https://www.python.org/downloads/

# 설치 확인
python --version
```

#### macOS
```bash
# Homebrew 사용
brew install python@3.11

# 설치 확인
python3 --version
```

#### Linux (Ubuntu/Debian)
```bash
# 시스템 업데이트
sudo apt update && sudo apt upgrade -y

# Python 3.11 설치
sudo apt install python3.11 python3.11-venv python3-pip -y

# 설치 확인
python3.11 --version
```

### 2. 가상환경 설정

```bash
# 프로젝트 디렉토리로 이동
cd upbit-trading-bot

# 가상환경 생성
python3.11 -m venv venv

# 가상환경 활성화
# Windows
.\venv\Scripts\activate
# macOS/Linux
source venv/bin/activate

# pip 업그레이드
pip install --upgrade pip
```

### 3. 필수 패키지 설치

```bash
# requirements.txt 생성
cat > requirements.txt << EOF
# Core dependencies
python-upbit-api==1.3.5
ccxt==4.2.25
pandas==2.1.4
numpy==1.26.3
aiohttp==3.9.1
websockets==12.0

# Technical Analysis
ta==0.11.0
talib-binary==0.4.26
pandas-ta==0.3.14b0

# Database
sqlalchemy==2.0.25
psycopg2-binary==2.9.9
redis==5.0.1

# Monitoring & Logging
python-telegram-bot==20.7
discord.py==2.3.2
loguru==0.7.2

# Testing
pytest==7.4.4
pytest-asyncio==0.23.3
pytest-mock==3.12.0

# Utils
python-dotenv==1.0.0
pyyaml==6.0.1
click==8.1.7
rich==13.7.0
EOF

# 패키지 설치
pip install -r requirements.txt
```

## 📁 프로젝트 구조

```
upbit-trading-bot/
├── .env.example              # 환경변수 예제
├── .gitignore               # Git 제외 파일
├── requirements.txt         # 의존성 목록
├── config.yaml              # 설정 파일
├── README.md               # 프로젝트 소개
│
├── docs/                   # 문서
│   ├── REQUIREMENTS.md
│   ├── DEVELOPMENT.md
│   ├── ARCHITECTURE.md
│   ├── SECURITY.md
│   ├── LEGAL.md
│   └── TIMELINE.md
│
├── src/                    # 소스 코드
│   ├── __init__.py
│   ├── main.py            # 진입점
│   │
│   ├── api/               # API 연동
│   │   ├── __init__.py
│   │   ├── upbit_client.py
│   │   ├── websocket.py
│   │   └── auth.py
│   │
│   ├── strategies/        # 매매 전략
│   │   ├── __init__.py
│   │   ├── base.py
│   │   ├── ma_cross.py
│   │   ├── rsi_divergence.py
│   │   └── grid_trading.py
│   │
│   ├── utils/             # 유틸리티
│   │   ├── __init__.py
│   │   ├── indicators.py
│   │   ├── risk_manager.py
│   │   ├── notifier.py
│   │   └── logger.py
│   │
│   └── config/            # 설정
│       ├── __init__.py
│       ├── settings.py
│       └── constants.py
│
├── tests/                 # 테스트
│   ├── __init__.py
│   ├── test_api.py
│   ├── test_strategies.py
│   └── test_utils.py
│
├── scripts/               # 유틸리티 스크립트
│   ├── backtest.py
│   ├── download_data.py
│   └── deploy.sh
│
└── data/                  # 데이터
    ├── historical/
    ├── backtest/
    └── logs/
```

## 🔑 환경 변수 설정

### .env 파일 생성
```bash
# .env.example 복사
cp .env.example .env
```

### .env 파일 내용
```env
# Upbit API Keys
UPBIT_ACCESS_KEY=your_access_key_here
UPBIT_SECRET_KEY=your_secret_key_here

# Database
DATABASE_URL=postgresql://user:password@localhost:5432/trading_bot
REDIS_URL=redis://localhost:6379/0

# Trading Settings
TRADING_MODE=dry_run  # dry_run | live
MAX_POSITION_SIZE=100000  # KRW
RISK_LIMIT_DAILY=0.02  # 2% daily risk limit

# Monitoring
TELEGRAM_BOT_TOKEN=your_telegram_bot_token
TELEGRAM_CHAT_ID=your_chat_id
DISCORD_WEBHOOK_URL=your_discord_webhook

# Logging
LOG_LEVEL=INFO
LOG_FILE_PATH=./data/logs/bot.log

# API Rate Limits
API_RATE_LIMIT_PER_SECOND=10
WEBSOCKET_RECONNECT_DELAY=5
```

## 🗄️ 데이터베이스 설정

### PostgreSQL 설치

#### Docker 사용 (권장)
```bash
# PostgreSQL 컨테이너 실행
docker run --name upbit-postgres \
  -e POSTGRES_USER=trader \
  -e POSTGRES_PASSWORD=secure_password \
  -e POSTGRES_DB=trading_bot \
  -p 5432:5432 \
  -v postgres_data:/var/lib/postgresql/data \
  -d postgres:15

# Redis 컨테이너 실행
docker run --name upbit-redis \
  -p 6379:6379 \
  -v redis_data:/data \
  -d redis:7-alpine
```

#### 로컬 설치
```bash
# Ubuntu/Debian
sudo apt install postgresql postgresql-contrib redis-server -y

# macOS
brew install postgresql redis
brew services start postgresql
brew services start redis
```

### 데이터베이스 초기화
```sql
-- 데이터베이스 생성
CREATE DATABASE trading_bot;

-- 테이블 생성
CREATE TABLE trades (
    id SERIAL PRIMARY KEY,
    symbol VARCHAR(20) NOT NULL,
    side VARCHAR(10) NOT NULL,
    price DECIMAL(20, 8) NOT NULL,
    quantity DECIMAL(20, 8) NOT NULL,
    fee DECIMAL(20, 8),
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE balances (
    id SERIAL PRIMARY KEY,
    currency VARCHAR(10) NOT NULL,
    balance DECIMAL(20, 8) NOT NULL,
    locked DECIMAL(20, 8) DEFAULT 0,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE signals (
    id SERIAL PRIMARY KEY,
    strategy VARCHAR(50) NOT NULL,
    symbol VARCHAR(20) NOT NULL,
    signal_type VARCHAR(10) NOT NULL,
    strength DECIMAL(5, 2),
    metadata JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## 🧪 테스트 환경

### 단위 테스트 실행
```bash
# 전체 테스트
pytest

# 특정 파일 테스트
pytest tests/test_api.py

# 커버리지 확인
pytest --cov=src tests/
```

### 백테스팅 환경
```bash
# 과거 데이터 다운로드
python scripts/download_data.py --symbol KRW-BTC --days 365

# 백테스트 실행
python scripts/backtest.py \
  --strategy ma_cross \
  --symbol KRW-BTC \
  --start 2024-01-01 \
  --end 2024-12-31
```

### Dry-run 모드
```python
# config.yaml
trading:
  mode: dry_run  # 실제 거래 없이 시뮬레이션
  initial_balance: 1000000  # 가상 초기 자금 (KRW)
  
api:
  use_testnet: false  # Upbit은 테스트넷 미지원
  mock_responses: true  # API 응답 모킹
```

## 🚀 개발 서버 실행

### 기본 실행
```bash
# 메인 봇 실행
python src/main.py

# 특정 전략으로 실행
python src/main.py --strategy grid_trading --symbol KRW-BTC
```

### Docker로 실행
```bash
# Dockerfile 생성
cat > Dockerfile << EOF
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["python", "src/main.py"]
EOF

# Docker 이미지 빌드
docker build -t upbit-trading-bot .

# 컨테이너 실행
docker run -d \
  --name trading-bot \
  --env-file .env \
  -v $(pwd)/data:/app/data \
  upbit-trading-bot
```

## 📊 모니터링 도구

### 로그 모니터링
```bash
# 실시간 로그 확인
tail -f data/logs/bot.log

# 에러 로그만 필터링
grep ERROR data/logs/bot.log

# 로그 로테이션 설정
cat > /etc/logrotate.d/trading-bot << EOF
/path/to/data/logs/*.log {
    daily
    rotate 30
    compress
    delaycompress
    notifempty
    create 644 root root
}
EOF
```

### 성능 모니터링
```python
# src/utils/monitor.py
import psutil
import GPUtil

def get_system_stats():
    return {
        'cpu_percent': psutil.cpu_percent(interval=1),
        'memory_percent': psutil.virtual_memory().percent,
        'disk_usage': psutil.disk_usage('/').percent,
        'network_io': psutil.net_io_counters()
    }
```

## 🛠️ IDE 설정

### VS Code 권장 확장
```json
{
  "recommendations": [
    "ms-python.python",
    "ms-python.vscode-pylance",
    "ms-python.black-formatter",
    "ms-toolsai.jupyter",
    "njpwerner.autodocstring",
    "donjayamanne.githistory",
    "eamodio.gitlens",
    "yzhang.markdown-all-in-one"
  ]
}
```

### PyCharm 설정
```
1. File > Settings > Project > Python Interpreter
2. Add Interpreter > Existing Environment
3. Select: ./venv/bin/python
4. Enable: Scientific Mode for data visualization
```

## 🔄 CI/CD 파이프라인

### GitHub Actions 예제
```yaml
# .github/workflows/test.yml
name: Test

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.11'
    
    - name: Install dependencies
      run: |
        pip install -r requirements.txt
        pip install pytest pytest-cov
    
    - name: Run tests
      run: pytest --cov=src tests/
    
    - name: Lint with black
      run: black --check src/
```

## 📝 개발 규칙

### 코드 스타일
- **PEP 8** 준수
- **Black** 포매터 사용
- **Type hints** 적극 활용
- **Docstring** 작성 필수

### 커밋 메시지
```
feat: 새로운 기능 추가
fix: 버그 수정
docs: 문서 수정
style: 코드 포매팅
refactor: 코드 리팩토링
test: 테스트 추가
chore: 빌드 업무 수정
```

## 🆘 트러블슈팅

### 일반적인 문제 해결

#### TA-Lib 설치 오류
```bash
# Windows
# https://www.lfd.uci.edu/~gohlke/pythonlibs/#ta-lib 에서 다운로드

# macOS
brew install ta-lib
pip install ta-lib

# Linux
sudo apt-get install ta-lib
pip install ta-lib
```

#### WebSocket 연결 끊김
```python
# 자동 재연결 구현
async def connect_with_retry(self, max_retries=5):
    for attempt in range(max_retries):
        try:
            await self.connect()
            break
        except Exception as e:
            if attempt < max_retries - 1:
                await asyncio.sleep(2 ** attempt)
            else:
                raise
```

#### Rate Limit 처리
```python
# 429 에러 핸들링
def handle_rate_limit(func):
    def wrapper(*args, **kwargs):
        max_retries = 3
        for i in range(max_retries):
            try:
                return func(*args, **kwargs)
            except HTTPError as e:
                if e.response.status_code == 429:
                    time.sleep(2 ** i)
                else:
                    raise
    return wrapper
```