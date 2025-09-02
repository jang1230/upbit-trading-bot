# 🤖 업비트 자동매매 트레이딩 봇

> 업비트(Upbit) 거래소 API를 활용한 암호화폐 자동매매 프로그램

[![Python](https://img.shields.io/badge/Python-3.11%2B-blue)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)
[![Status](https://img.shields.io/badge/Status-Development-orange)](https://github.com)

## 📖 프로젝트 소개

이 프로젝트는 업비트 거래소의 Open API를 활용하여 암호화폐 자동매매를 수행하는 트레이딩 봇입니다. 다양한 기술적 분석 지표와 매매 전략을 지원하며, 리스크 관리 및 포트폴리오 관리 기능을 포함합니다.

### 주요 특징

- 🔄 **실시간 데이터**: WebSocket을 통한 실시간 시세 및 호가 데이터
- 📈 **다양한 전략**: MA Cross, RSI, Bollinger Bands 등 여러 매매 전략
- 🛡️ **리스크 관리**: 손절매, 포지션 사이징, 최대 손실 한도 설정
- 📊 **백테스팅**: 과거 데이터를 활용한 전략 검증
- 🖥️ **웹 대시보드**: 실시간 모니터링 및 제어
- 🔔 **알림 시스템**: Telegram, Discord, Email 알림 지원
- 🔐 **보안**: API 키 암호화, 2FA 지원

## 🚀 빠른 시작

### 사전 요구사항

- Python 3.11 이상
- 업비트 계정 및 API 키
- PostgreSQL (선택사항)
- Redis (선택사항)

### 설치

```bash
# 저장소 클론
git clone https://github.com/yourusername/upbit-trading-bot.git
cd upbit-trading-bot

# 가상환경 생성 및 활성화
python3.11 -m venv venv
source venv/bin/activate  # Windows: .\venv\Scripts\activate

# 의존성 설치
pip install -r requirements.txt

# 환경 변수 설정
cp .env.example .env
# .env 파일을 열어 API 키 설정
```

### 실행

```bash
# Dry-run 모드로 실행 (실제 거래 없음)
python src/main.py --mode dry_run

# 실전 거래 실행
python src/main.py --mode live --strategy ma_cross --symbol KRW-BTC
```

## 📚 문서

상세한 문서는 [`docs`](./docs) 디렉토리에서 확인할 수 있습니다:

- [사전 필요 지식](./docs/REQUIREMENTS.md) - 개발에 필요한 기술 스택 및 지식
- [개발 환경 가이드](./docs/DEVELOPMENT.md) - 개발 환경 설정 방법
- [시스템 아키텍처](./docs/ARCHITECTURE.md) - 시스템 설계 및 구조
- [보안 가이드](./docs/SECURITY.md) - 보안 best practices
- [법적 고려사항](./docs/LEGAL.md) - 규제 및 법적 사항
- [개발 일정](./docs/TIMELINE.md) - 프로젝트 타임라인

## 🏗️ 프로젝트 구조

```
upbit-trading-bot/
├── docs/                # 문서
├── src/                 # 소스 코드
│   ├── api/            # API 클라이언트
│   ├── strategies/     # 매매 전략
│   ├── utils/          # 유틸리티
│   └── config/         # 설정
├── tests/              # 테스트 코드
├── scripts/            # 유틸리티 스크립트
└── data/               # 데이터 저장
```

## 🔧 설정

### 기본 설정 (config.yaml)

```yaml
trading:
  mode: dry_run          # dry_run | live
  symbol: KRW-BTC        # 거래 페어
  strategy: ma_cross     # 사용할 전략
  
risk:
  max_position_size: 100000  # 최대 포지션 크기 (KRW)
  stop_loss: 0.02            # 손절매 비율 (2%)
  daily_loss_limit: 0.05     # 일일 최대 손실 (5%)

api:
  rate_limit: 10             # 초당 API 요청 제한
```

## 📈 지원 전략

| 전략 | 설명 | 리스크 |
|------|------|--------|
| MA Cross | 이동평균선 교차 | 낮음 |
| RSI Divergence | RSI 다이버전스 | 중간 |
| Bollinger Bands | 볼린저 밴드 | 중간 |
| Grid Trading | 그리드 트레이딩 | 낮음 |
| Breakout | 브레이크아웃 | 높음 |

## 🧪 백테스팅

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

## 📊 성과 지표

백테스팅 및 실전 거래 시 다음 지표들을 추적합니다:

- **수익률** (Return)
- **샤프 비율** (Sharpe Ratio)
- **최대 낙폭** (Max Drawdown)
- **승률** (Win Rate)
- **손익비** (Profit Factor)

## 🔔 알림 설정

### Telegram 봇 설정

1. BotFather를 통해 봇 생성
2. 토큰 획득 후 `.env` 파일에 추가
3. 채팅방 ID 확인 후 설정

```env
TELEGRAM_BOT_TOKEN=your_bot_token
TELEGRAM_CHAT_ID=your_chat_id
```

## 🐳 Docker 배포

```bash
# Docker 이미지 빌드
docker build -t upbit-trading-bot .

# 컨테이너 실행
docker run -d \
  --name trading-bot \
  --env-file .env \
  -v $(pwd)/data:/app/data \
  upbit-trading-bot
```

## ⚠️ 주의사항

> **투자 위험 경고**
> 
> - 암호화폐 투자는 원금 손실의 위험이 있습니다
> - 과거 수익률이 미래 수익을 보장하지 않습니다
> - 실제 자금 투자 전 충분한 테스트를 진행하세요
> - 투자 결정과 손실에 대한 책임은 사용자에게 있습니다

## 📜 라이선스

이 프로젝트는 MIT 라이선스 하에 배포됩니다. 자세한 내용은 [LICENSE](LICENSE) 파일을 참조하세요.

## 🤝 기여하기

프로젝트 기여를 환영합니다! 다음 절차를 따라주세요:

1. Fork the Project
2. Create your Feature Branch (`git checkout -b feature/AmazingFeature`)
3. Commit your Changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the Branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📞 지원

- 이슈 트래커: [GitHub Issues](https://github.com/yourusername/upbit-trading-bot/issues)
- 이메일: support@example.com
- 디스코드: [Join our server](https://discord.gg/example)

## 🙏 감사의 말

- [Upbit Open API](https://docs.upbit.com) - API 제공
- [python-upbit](https://github.com/sharebook-kr/pyupbit) - Python 래퍼
- [TA-Lib](https://github.com/mrjbq7/ta-lib) - 기술적 분석 라이브러리

## 📈 프로젝트 상태

- [x] 기본 API 연동
- [x] 매매 전략 프레임워크
- [x] 백테스팅 엔진
- [x] 리스크 관리
- [ ] 웹 대시보드 (개발 중)
- [ ] 머신러닝 전략 (계획 중)
- [ ] 멀티 거래소 지원 (계획 중)

---

**면책조항**: 이 소프트웨어는 교육 및 연구 목적으로 제공됩니다. 실제 거래에 사용할 경우 발생하는 모든 손실에 대해 개발자는 책임지지 않습니다.