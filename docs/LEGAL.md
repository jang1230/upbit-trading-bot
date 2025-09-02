# 법적 고려사항 및 규제 준수

## ⚖️ 한국 가상자산 규제 현황

### 1. 가상자산이용자보호법 (2024년 7월 19일 시행)

#### 주요 내용
```
✅ 핵심 규정:
1. 이용자 자산 보호
   - 고객 자산의 분리 보관 의무화
   - 콜드월렛 80% 이상 보관
   - 핫월렛 자산 100% 별도 보험/준비금

2. 불공정 거래 금지
   - 시세 조종 행위 금지
   - 내부 정보 이용 금지
   - 허위/과장 정보 유포 금지

3. 사업자 의무
   - 실명확인 입출금 계정 사용
   - 이상거래 모니터링 시스템 구축
   - 금융정보분석원(FIU) 신고 의무
```

#### 자동매매 프로그램 관련 규정
```python
class ComplianceChecker:
    """규제 준수 체크"""
    
    def __init__(self):
        self.forbidden_patterns = [
            'wash_trading',      # 가장매매
            'spoofing',          # 허수호가
            'pump_and_dump',     # 시세조종
            'front_running'      # 선행매매
        ]
    
    def validate_trading_strategy(self, strategy):
        """전략 적법성 검증"""
        for pattern in self.forbidden_patterns:
            if self.detect_pattern(strategy, pattern):
                raise ComplianceError(f"금지된 거래 패턴: {pattern}")
        return True
```

### 2. 특정금융정보법 (자금세탁방지법)

#### KYC/AML 요구사항
```
📋 실명확인 의무:
- 계좌 개설 시 실명 확인
- 1일 입출금 한도: 500만원 (K뱅크 계좌)
- 미인증 사용자: 출금 제한 (회당 $850)
- 고액 거래자: 강화된 실사 (EDD)
```

#### 의심거래 보고 (STR)
```python
class STRMonitor:
    """의심거래 모니터링"""
    
    def check_suspicious_activity(self, transaction):
        """의심거래 패턴 체크"""
        suspicious_indicators = {
            'rapid_in_out': self.check_rapid_movement(transaction),
            'unusual_pattern': self.check_unusual_pattern(transaction),
            'high_frequency': self.check_high_frequency(transaction),
            'round_amount': self.check_round_amount(transaction)
        }
        
        if any(suspicious_indicators.values()):
            self.report_to_fiu(transaction)
```

### 3. 가상자산 소득세 (2025년 1월 1일 시행 예정)

#### 과세 체계
```
💰 과세 기준:
- 기본공제: 연 250만원
- 세율: 20% (분리과세)
- 과세 대상: 양도·대여로 발생한 소득
- 손익통산: 가상자산 간에만 가능
```

#### 세무 기록 관리
```python
class TaxRecordManager:
    """세무 기록 관리"""
    
    def __init__(self):
        self.record_retention_years = 5  # 5년 보관 의무
        
    def record_transaction(self, trade):
        """거래 기록 저장"""
        record = {
            'date': trade.timestamp,
            'type': trade.type,  # 매수/매도
            'asset': trade.symbol,
            'quantity': trade.quantity,
            'price_krw': trade.price,
            'fee': trade.fee,
            'exchange': 'Upbit',
            'transaction_id': trade.id
        }
        
        # 연간 손익 계산
        if trade.type == 'SELL':
            record['profit_loss'] = self.calculate_profit_loss(trade)
            
        self.save_to_database(record)
```

## 📜 업비트 이용약관 준수

### 1. API 사용 정책

#### Rate Limit 준수
```python
class RateLimitManager:
    """API 사용량 관리"""
    
    def __init__(self):
        self.limits = {
            'rest_api': {
                'per_second': 10,
                'per_minute': 600
            },
            'websocket': {
                'connections': 5,
                'subscriptions_per_connection': 1024
            }
        }
        
    async def check_rate_limit(self):
        """Rate Limit 체크"""
        current_rate = await self.get_current_rate()
        
        if current_rate >= self.limits['rest_api']['per_second']:
            await asyncio.sleep(1)
            
        # 429 에러 시 지수 백오프
        if self.last_error == 429:
            await self.exponential_backoff()
```

#### 금지 행위
```
❌ 업비트 금지사항:
1. 시스템 부하 유발 행위
2. 역공학 시도
3. 봇을 이용한 대량 계정 생성
4. API 키 공유/판매
5. 서비스 방해 행위
```

### 2. 계정 관리 정책

```python
class AccountCompliance:
    """계정 규정 준수"""
    
    def validate_account_usage(self):
        """계정 사용 검증"""
        rules = {
            'single_account_per_person': True,
            'no_account_sharing': True,
            'no_automated_account_creation': True,
            'real_name_verification': True
        }
        
        for rule, required in rules.items():
            if not self.check_rule(rule):
                raise ComplianceError(f"규정 위반: {rule}")
```

## 🏢 판매용 프로그램 관련 법적 사항

### 1. 소프트웨어 라이선스

#### 오픈소스 라이선스 준수
```
📋 주요 라이선스 유형:
- MIT: 상업적 사용 가능, 저작권 표시 필요
- Apache 2.0: 상업적 사용 가능, 특허권 부여
- GPL: 소스코드 공개 의무, 동일 라이선스 적용
- BSD: 상업적 사용 가능, 보증 부인
```

#### 라이선스 명시
```python
"""
Upbit Trading Bot
Copyright (c) 2025 Your Company Name

This software is provided under the following license:
[License Type]

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND...
"""
```

### 2. 이용약관 및 면책조항

#### 필수 포함 사항
```markdown
# 이용약관

## 1. 서비스 이용
- 본 소프트웨어는 정보 제공 목적으로만 제공됩니다
- 투자 조언이 아니며, 투자 결정은 이용자 책임입니다

## 2. 위험 고지
- 가상자산 투자는 원금 손실 위험이 있습니다
- 과거 수익률이 미래 수익을 보장하지 않습니다
- 시스템 오류로 인한 손실 가능성이 있습니다

## 3. 책임 제한
- 개발자는 직간접적 손실에 대해 책임지지 않습니다
- 기술적 오류, 해킹, 천재지변 등 불가항력 면책

## 4. 개인정보 보호
- 수집하는 개인정보 항목 명시
- 개인정보 이용 목적 및 보관 기간
- 제3자 제공 여부
```

### 3. 전자상거래 관련 규정

#### 전자상거래법 준수
```python
class CommerceCompliance:
    """전자상거래 규정 준수"""
    
    def generate_purchase_agreement(self):
        """구매 계약서 생성"""
        return {
            'seller_info': {
                'company_name': '회사명',
                'business_number': '사업자등록번호',
                'address': '사업장 주소',
                'contact': '연락처'
            },
            'product_info': {
                'name': '업비트 자동매매 봇',
                'price': '판매가격',
                'description': '상품 설명'
            },
            'refund_policy': {
                'period': '7일',
                'conditions': '프로그램 실행 전',
                'process': '환불 절차'
            }
        }
```

## 🌍 국제 규제 고려사항

### 1. 지역별 규제

```python
class RegionalCompliance:
    """지역별 규제 확인"""
    
    RESTRICTED_COUNTRIES = [
        'US',  # 미국 - 엄격한 증권법
        'CN',  # 중국 - 가상자산 거래 금지
        'JP',  # 일본 - 라이선스 필요
        'IN'   # 인도 - 규제 불확실성
    ]
    
    def check_regional_compliance(self, user_country):
        """지역별 규제 체크"""
        if user_country in self.RESTRICTED_COUNTRIES:
            return False, f"제한된 국가: {user_country}"
        return True, "허용"
```

### 2. GDPR 준수 (EU)

```python
class GDPRCompliance:
    """GDPR 준수"""
    
    def __init__(self):
        self.consent_required = True
        self.data_portability = True
        self.right_to_be_forgotten = True
        
    def handle_user_data(self, user_data):
        """사용자 데이터 처리"""
        # 명시적 동의 확인
        if not user_data.get('consent'):
            raise Exception("GDPR: 명시적 동의 필요")
            
        # 데이터 최소화
        return self.minimize_data(user_data)
```

## 📝 계약서 템플릿

### 1. 소프트웨어 라이선스 계약서

```markdown
# 소프트웨어 라이선스 계약서

본 계약은 [구매자]와 [판매자] 간에 체결됩니다.

## 제1조 (라이선스 부여)
판매자는 구매자에게 다음과 같은 라이선스를 부여합니다:
- 비독점적 사용권
- 개인/상업적 사용 가능
- 양도 불가

## 제2조 (사용 제한)
- 역공학 금지
- 소스코드 수정 금지 (별도 계약 제외)
- 재판매 금지

## 제3조 (지원 및 업데이트)
- 1년간 무료 업데이트
- 이메일 기술 지원
- 버그 수정

## 제4조 (보증 및 면책)
- 30일 환불 보증
- 투자 손실 면책
- 간접 손해 면책
```

### 2. 개인정보 처리방침

```markdown
# 개인정보 처리방침

## 1. 수집하는 개인정보
- 이메일 주소
- 거래소 API 키 (암호화 저장)
- 거래 내역 (통계 목적)

## 2. 개인정보 이용 목적
- 서비스 제공
- 기술 지원
- 법적 의무 준수

## 3. 개인정보 보관 기간
- 서비스 이용 기간 + 5년 (세법상 의무)

## 4. 이용자 권리
- 열람권
- 수정권
- 삭제권
- 처리정지권
```

## ⚠️ 리스크 관리

### 1. 법적 리스크 체크리스트

```python
class LegalRiskAssessment:
    """법적 리스크 평가"""
    
    def assess_risks(self):
        """리스크 평가"""
        risks = {
            'regulatory_compliance': self.check_regulatory_compliance(),
            'license_compliance': self.check_license_compliance(),
            'tax_compliance': self.check_tax_compliance(),
            'consumer_protection': self.check_consumer_protection(),
            'data_privacy': self.check_data_privacy()
        }
        
        risk_score = sum(1 for r in risks.values() if not r) / len(risks)
        
        if risk_score > 0.3:
            self.consult_legal_advisor()
            
        return risks
```

### 2. 보험 고려사항

```
💼 권장 보험:
1. 전문인 배상책임보험
   - 소프트웨어 오류로 인한 손해 배상
   - 보상 한도: 1억원 이상 권장

2. 사이버 보험
   - 해킹, 데이터 유출 대비
   - 개인정보 유출 시 손해배상

3. 일반 배상책임보험
   - 제3자 피해 보상
```

## 📞 관련 기관 연락처

### 규제 기관
- **금융위원회**: 02-2100-2500
- **금융정보분석원(FIU)**: 02-2100-1700
- **한국인터넷진흥원(KISA)**: 118

### 법률 자문
- **대한변호사협회**: 02-3476-4000
- **한국소비자원**: 1372
- **개인정보보호 상담**: 118

## 🔍 정기 검토 사항

### 월간 검토
- [ ] API 사용 정책 변경 확인
- [ ] 업비트 이용약관 업데이트
- [ ] 규제 동향 모니터링

### 분기별 검토
- [ ] 법적 리스크 재평가
- [ ] 이용약관 업데이트
- [ ] 개인정보 처리방침 검토

### 연간 검토
- [ ] 전체 규제 준수 감사
- [ ] 라이선스 갱신
- [ ] 보험 갱신 및 보상 한도 검토