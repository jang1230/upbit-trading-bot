# 보안 가이드

## 🔐 API 키 보안

### 1. API 키 생성 및 관리

#### 업비트 API 키 생성 시 권한 설정
```
✅ 권장 설정:
- 조회 권한: ✓ (필수)
- 주문 권한: ✓ (필수)
- 출금 권한: ✗ (절대 비활성화)
- IP 화이트리스트: ✓ (필수 설정)
```

#### API 키 저장 방법
```python
# ❌ 잘못된 방법 - 절대 하지 마세요!
ACCESS_KEY = "PxqZr8KNWxqZr8KNWxqZr8KNW"
SECRET_KEY = "xqZr8KNWxqZr8KNWxqZr8KNWx"

# ✅ 올바른 방법 1: 환경 변수
import os
from dotenv import load_dotenv

load_dotenv()
ACCESS_KEY = os.getenv('UPBIT_ACCESS_KEY')
SECRET_KEY = os.getenv('UPBIT_SECRET_KEY')

# ✅ 올바른 방법 2: 암호화된 설정 파일
from cryptography.fernet import Fernet

class SecureConfig:
    def __init__(self, master_key):
        self.cipher = Fernet(master_key)
    
    def encrypt_key(self, api_key: str) -> bytes:
        return self.cipher.encrypt(api_key.encode())
    
    def decrypt_key(self, encrypted_key: bytes) -> str:
        return self.cipher.decrypt(encrypted_key).decode()
```

### 2. 키 로테이션 정책
```python
class KeyRotationManager:
    """API 키 로테이션 관리"""
    
    def __init__(self):
        self.rotation_period = 90  # 90일마다 로테이션
        self.backup_keys = []  # 백업 키 리스트
        
    async def rotate_keys(self):
        """키 로테이션 실행"""
        # 1. 새 API 키 생성
        new_keys = await self.generate_new_keys()
        
        # 2. 기존 키 백업
        self.backup_current_keys()
        
        # 3. 새 키로 교체
        await self.update_keys(new_keys)
        
        # 4. 기존 키 비활성화 (24시간 후)
        await self.schedule_old_key_deactivation()
```

## 🛡️ 시스템 보안

### 1. 네트워크 보안

#### IP 화이트리스트 설정
```bash
# iptables 설정 예시
# 특정 IP만 허용
iptables -A INPUT -s 203.0.113.0/24 -p tcp --dport 443 -j ACCEPT
iptables -A INPUT -p tcp --dport 443 -j DROP

# UFW 설정 예시
ufw allow from 203.0.113.0/24 to any port 443
ufw deny 443
```

#### SSL/TLS 인증서
```python
import ssl
import certifi

class SecureAPIClient:
    """보안 API 클라이언트"""
    
    def __init__(self):
        self.ssl_context = ssl.create_default_context(cafile=certifi.where())
        self.ssl_context.check_hostname = True
        self.ssl_context.verify_mode = ssl.CERT_REQUIRED
    
    async def secure_request(self, url: str, **kwargs):
        """보안 HTTPS 요청"""
        async with aiohttp.ClientSession() as session:
            async with session.get(
                url, 
                ssl=self.ssl_context,
                **kwargs
            ) as response:
                return await response.json()
```

### 2. 2단계 인증 (2FA)

#### TOTP 구현
```python
import pyotp
import qrcode

class TwoFactorAuth:
    """2단계 인증 관리"""
    
    def __init__(self):
        self.secret = pyotp.random_base32()
        
    def generate_qr_code(self, user_email: str):
        """QR 코드 생성"""
        provisioning_uri = pyotp.totp.TOTP(self.secret).provisioning_uri(
            name=user_email,
            issuer_name='Upbit Trading Bot'
        )
        
        qr = qrcode.QRCode(version=1, box_size=10, border=5)
        qr.add_data(provisioning_uri)
        qr.make(fit=True)
        
        return qr.make_image(fill_color="black", back_color="white")
    
    def verify_token(self, token: str) -> bool:
        """토큰 검증"""
        totp = pyotp.TOTP(self.secret)
        return totp.verify(token, valid_window=1)
```

### 3. 데이터 암호화

#### 데이터베이스 암호화
```python
from sqlalchemy import create_engine
from sqlalchemy_utils import EncryptedType
from sqlalchemy_utils.types.encrypted.encrypted_type import AesEngine

class EncryptedModel(Base):
    """암호화된 데이터 모델"""
    __tablename__ = 'sensitive_data'
    
    id = Column(Integer, primary_key=True)
    
    # 민감한 데이터 암호화
    api_key = Column(
        EncryptedType(String, secret_key, AesEngine, 'pkcs5'),
        nullable=False
    )
    
    balance = Column(
        EncryptedType(Float, secret_key, AesEngine, 'pkcs5'),
        nullable=False
    )
```

#### 로그 파일 암호화
```python
import logging
from cryptography.fernet import Fernet

class EncryptedLogHandler(logging.Handler):
    """암호화된 로그 핸들러"""
    
    def __init__(self, filename, key):
        super().__init__()
        self.filename = filename
        self.cipher = Fernet(key)
        
    def emit(self, record):
        """로그 레코드 암호화 후 저장"""
        log_message = self.format(record)
        encrypted_message = self.cipher.encrypt(log_message.encode())
        
        with open(self.filename, 'ab') as f:
            f.write(encrypted_message + b'\n')
```

## 🔒 거래 보안

### 1. 주문 검증

#### 주문 서명 생성
```python
import jwt
import hashlib
import uuid
from urllib.parse import urlencode

class OrderSigner:
    """주문 서명 생성"""
    
    def create_jwt_token(self, access_key: str, secret_key: str, payload: dict):
        """JWT 토큰 생성"""
        # Nonce 추가 (재사용 방지)
        payload['nonce'] = str(uuid.uuid4())
        
        # Query string 생성
        query_string = urlencode(payload)
        
        # SHA512 해시
        m = hashlib.sha512()
        m.update(query_string.encode())
        query_hash = m.hexdigest()
        
        # JWT 페이로드
        jwt_payload = {
            'access_key': access_key,
            'nonce': str(uuid.uuid4()),
            'query_hash': query_hash,
            'query_hash_alg': 'SHA512'
        }
        
        # JWT 토큰 생성
        return jwt.encode(jwt_payload, secret_key, algorithm='HS256')
```

### 2. 거래 한도 설정

#### 일일 거래 한도
```python
class TradingLimits:
    """거래 한도 관리"""
    
    def __init__(self):
        self.daily_trade_limit = 1000000  # 100만원
        self.per_trade_limit = 100000     # 10만원
        self.max_open_positions = 5       # 최대 5개 포지션
        
    async def check_limits(self, order_amount: float) -> bool:
        """거래 한도 체크"""
        # 일일 거래량 체크
        daily_volume = await self.get_daily_volume()
        if daily_volume + order_amount > self.daily_trade_limit:
            raise Exception("일일 거래 한도 초과")
            
        # 단일 거래 한도 체크
        if order_amount > self.per_trade_limit:
            raise Exception("단일 거래 한도 초과")
            
        # 오픈 포지션 수 체크
        open_positions = await self.get_open_positions()
        if len(open_positions) >= self.max_open_positions:
            raise Exception("최대 포지션 수 초과")
            
        return True
```

### 3. 이상 거래 감지

#### 이상 패턴 감지
```python
class AnomalyDetector:
    """이상 거래 감지"""
    
    def __init__(self):
        self.normal_patterns = self.load_normal_patterns()
        
    async def detect_anomaly(self, trade_data: dict) -> bool:
        """이상 거래 패턴 감지"""
        checks = [
            self.check_unusual_volume(trade_data),
            self.check_rapid_trades(trade_data),
            self.check_unusual_time(trade_data),
            self.check_price_deviation(trade_data)
        ]
        
        if any(checks):
            await self.alert_and_freeze()
            return True
            
        return False
    
    def check_unusual_volume(self, trade_data: dict) -> bool:
        """비정상적인 거래량 체크"""
        avg_volume = self.normal_patterns['avg_volume']
        if trade_data['volume'] > avg_volume * 10:
            return True
        return False
```

## 🚨 사고 대응

### 1. 비상 정지 시스템

#### Kill Switch 구현
```python
class EmergencyStop:
    """비상 정지 시스템"""
    
    def __init__(self):
        self.emergency_triggered = False
        
    async def trigger_emergency_stop(self, reason: str):
        """비상 정지 발동"""
        self.emergency_triggered = True
        
        # 1. 모든 열린 주문 취소
        await self.cancel_all_orders()
        
        # 2. 모든 포지션 청산
        await self.close_all_positions()
        
        # 3. API 키 비활성화
        await self.disable_api_keys()
        
        # 4. 알림 전송
        await self.send_emergency_alert(reason)
        
        # 5. 시스템 종료
        await self.shutdown_system()
```

### 2. 백업 및 복구

#### 자동 백업 시스템
```python
import shutil
import datetime

class BackupManager:
    """백업 관리자"""
    
    def __init__(self):
        self.backup_dir = "/secure/backups/"
        
    async def create_backup(self):
        """백업 생성"""
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # 데이터베이스 백업
        await self.backup_database(f"db_backup_{timestamp}.sql")
        
        # 설정 파일 백업
        await self.backup_configs(f"config_backup_{timestamp}.tar.gz")
        
        # 로그 파일 백업
        await self.backup_logs(f"logs_backup_{timestamp}.tar.gz")
        
        # 암호화
        await self.encrypt_backup(timestamp)
        
    async def restore_from_backup(self, backup_id: str):
        """백업에서 복구"""
        # 백업 파일 복호화
        backup_files = await self.decrypt_backup(backup_id)
        
        # 데이터베이스 복구
        await self.restore_database(backup_files['database'])
        
        # 설정 복구
        await self.restore_configs(backup_files['configs'])
```

## 📋 보안 체크리스트

### 개발 단계
- [ ] API 키 하드코딩 제거
- [ ] .env 파일 .gitignore에 추가
- [ ] 민감 정보 로깅 제거
- [ ] SQL 인젝션 방지 코드 적용
- [ ] XSS 방지 코드 적용
- [ ] CSRF 토큰 구현

### 배포 단계
- [ ] HTTPS 인증서 설치
- [ ] 방화벽 규칙 설정
- [ ] IP 화이트리스트 설정
- [ ] 2FA 활성화
- [ ] 로그 암호화 설정
- [ ] 백업 시스템 구성

### 운영 단계
- [ ] 정기적인 보안 패치
- [ ] API 키 정기 로테이션
- [ ] 접근 로그 모니터링
- [ ] 이상 거래 감지 시스템 가동
- [ ] 정기적인 백업 검증
- [ ] 침입 테스트 실시

## 🔍 보안 모니터링

### 1. 실시간 모니터링

```python
class SecurityMonitor:
    """보안 모니터링"""
    
    def __init__(self):
        self.alert_manager = AlertManager()
        
    async def monitor(self):
        """실시간 모니터링"""
        while True:
            # 로그인 시도 모니터링
            await self.check_login_attempts()
            
            # API 사용률 모니터링
            await self.check_api_usage()
            
            # 비정상 패턴 감지
            await self.check_anomalies()
            
            # 시스템 리소스 모니터링
            await self.check_system_resources()
            
            await asyncio.sleep(60)  # 1분마다 체크
```

### 2. 보안 로그 분석

```python
import re
from collections import Counter

class SecurityLogAnalyzer:
    """보안 로그 분석"""
    
    def analyze_access_logs(self, log_file: str):
        """접근 로그 분석"""
        ip_pattern = r'\d+\.\d+\.\d+\.\d+'
        failed_login_pattern = r'Failed login attempt'
        
        with open(log_file, 'r') as f:
            logs = f.readlines()
            
        # 실패한 로그인 시도 분석
        failed_attempts = Counter()
        for log in logs:
            if failed_login_pattern in log:
                ip = re.findall(ip_pattern, log)
                if ip:
                    failed_attempts[ip[0]] += 1
        
        # 브루트포스 공격 감지
        for ip, count in failed_attempts.items():
            if count > 5:
                self.block_ip(ip)
                self.alert_admin(f"Brute force attack from {ip}")
```

## 📚 보안 참고 자료

### 보안 표준
- **OWASP Top 10**: 웹 애플리케이션 보안 위협
- **CIS Controls**: 사이버 보안 통제
- **ISO 27001**: 정보 보안 관리 시스템

### 보안 도구
- **Vault**: 시크릿 관리
- **Fail2ban**: 브루트포스 방어
- **OSSEC**: 침입 탐지 시스템
- **Metasploit**: 침투 테스트

### 암호화 라이브러리
- **cryptography**: Python 암호화 라이브러리
- **pycryptodome**: 암호화 알고리즘 모음
- **bcrypt**: 패스워드 해싱