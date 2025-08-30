# 티스토리 자동 포스팅 시스템

Playwright를 사용한 티스토리 자동 로그인 및 포스팅 시스템입니다.

## 🚀 주요 기능

- **자동 로그인**: 카카오 계정으로 티스토리 로그인
- **브라우저 컨텍스트 저장**: 한 번 로그인하면 자동으로 로그인 유지
- **단일/일괄 포스팅**: 하나씩 또는 여러 포스트 동시 업로드
- **예약 발행**: 특정 시간에 포스트 발행
- **웹 인터페이스**: Streamlit UI로 편리한 관리
- **REST API**: FastAPI 기반 프로그래매틱 접근

## 📦 설치

```bash
# 저장소 클론
git clone [repository-url]
cd auto-tistory

# 패키지 설치
pip install -r requirements.txt

# Playwright 브라우저 설치
playwright install chromium
```

## 🔧 사용 방법

### 방법 1: 실행 스크립트 사용 (추천)
```bash
./run.sh
```

### 방법 2: 개별 실행

#### 1단계: 로그인
```bash
python tistory_login.py
```
- "카카오계정으로 시작하기" 자동 클릭
- 수동으로 카카오 계정 입력
- 로그인 정보 자동 저장

#### 2단계: 포스팅

**CLI 모드:**
```bash
python tistory_auto_post.py
```

**웹 서버 모드:**
```bash
# API 서버 실행
python web_app.py

# 별도 터미널에서 UI 실행
streamlit run streamlit_ui.py
```

## 🏗️ 아키텍처

### 웹앱 vs 데스크톱 프로그램

| 구분 | 웹앱 | 데스크톱 | 현재 구현 |
|------|------|----------|-----------|
| **배포** | 서버 필요 | 로컬 실행 | 하이브리드 |
| **비용** | 서버 비용 | 무료 | 무료 (로컬) |
| **접근성** | 어디서나 | PC에서만 | 로컬 + 웹UI |
| **보안** | 서버 관리 | 로컬 저장 | 로컬 저장 |

### 현재 구현 방식의 장점

1. **로컬 실행**: 서버 비용 없음
2. **웹 UI 제공**: 편리한 인터페이스
3. **API 지원**: 프로그래매틱 접근 가능
4. **확장 가능**: 추후 서버 배포 가능

## 📂 파일 구조

```
auto-tistory/
├── tistory_login.py          # 로그인 모듈
├── tistory_auto_post.py      # 자동 포스팅 모듈
├── web_app.py                 # FastAPI 서버
├── streamlit_ui.py            # Streamlit UI
├── run.sh                     # 실행 스크립트
├── requirements.txt           # 패키지 목록
├── browser_context/           # 로그인 정보 저장
│   └── auth.json             # 브라우저 컨텍스트
└── posts_queue/              # 포스트 큐
    └── post_*.json           # 대기 중인 포스트
```

## 🔄 업그레이드 계획

### Phase 1: MVP ✅
- [x] Playwright 로그인
- [x] 자동 포스팅
- [x] 컨텍스트 저장

### Phase 2: 웹 인터페이스 ✅  
- [x] FastAPI 서버
- [x] Streamlit UI
- [x] 일괄 업로드

### Phase 3: 고급 기능 (예정)
- [ ] 스케줄러
- [ ] 이미지 업로드
- [ ] 통계 대시보드
- [ ] 다중 블로그 관리

### Phase 4: 배포 (예정)
- [ ] Docker 컨테이너
- [ ] Electron 앱
- [ ] 클라우드 배포

## ⚠️ 주의사항

1. **첫 로그인은 수동**: 보안상 카카오 계정 정보는 수동 입력
2. **브라우저 컨텍스트**: `browser_context/auth.json`에 저장됨
3. **API 제한**: 티스토리 서버 부하 방지를 위해 적절한 딜레이 필요

## 🤝 기여

이슈와 PR은 언제나 환영합니다!

## 📄 라이선스

MIT License