# 티스토리 자동화 아키텍처 제안

## 🎯 추천: 하이브리드 방식

### 아키텍처 구성
```
[웹 인터페이스] ← API → [백엔드 서버] ← → [로컬 에이전트]
                              ↓
                         [작업 큐/DB]
```

### 구현 방식

#### 1. **웹앱 프론트엔드** (React/Vue/Next.js)
- 사용자 인터페이스
- 포스트 작성/편집
- 일정 관리
- 통계 대시보드

#### 2. **백엔드 API** (FastAPI/Django)
- 작업 스케줄링
- 콘텐츠 관리
- 사용자 인증

#### 3. **로컬 에이전트** (Python)
- Playwright 실행
- 실제 티스토리 업로드
- 브라우저 컨텍스트 관리

## 🚀 단계별 구현 계획

### Phase 1: MVP (로컬 프로그램)
- Python + Playwright
- CLI 인터페이스
- 기본 자동화 기능

### Phase 2: GUI 추가
- PyQt/Tkinter GUI
- 스케줄러 기능
- 다중 블로그 관리

### Phase 3: 웹 서비스 전환
- FastAPI 백엔드
- React 프론트엔드
- Docker 배포

## 📊 기술 스택 비교

| 구분 | 웹앱 | 데스크톱 | 하이브리드 |
|------|------|----------|------------|
| 프론트엔드 | React/Vue | PyQt/Electron | React + PyQt |
| 백엔드 | FastAPI/Django | - | FastAPI |
| 자동화 | Selenium Grid | Playwright | Playwright |
| 배포 | Docker/K8s | PyInstaller | Docker + 실행파일 |
| 비용 | 높음 | 없음 | 중간 |
| 확장성 | 높음 | 낮음 | 높음 |

## 🔧 즉시 시작 가능한 옵션

### 옵션 1: Electron + Python (추천)
```javascript
// Electron 앱 (UI)
const { app, BrowserWindow } = require('electron')
const { spawn } = require('child_process')

// Python 백엔드 실행
const python = spawn('python', ['tistory_backend.py'])
```

### 옵션 2: FastAPI + Celery
```python
# 웹 API + 비동기 작업 처리
from fastapi import FastAPI
from celery import Celery

app = FastAPI()
celery = Celery('tistory', broker='redis://localhost:6379')

@app.post("/posts/schedule")
async def schedule_post(content: dict):
    task = upload_to_tistory.delay(content)
    return {"task_id": task.id}

@celery.task
def upload_to_tistory(content):
    # Playwright 실행
    pass
```

### 옵션 3: Streamlit (빠른 프로토타입)
```python
# 간단한 웹 UI
import streamlit as st
from tistory_login import TistoryLogin

st.title("티스토리 자동 포스팅")

if st.button("로그인"):
    tistory = TistoryLogin()
    # 로그인 처리

content = st.text_area("포스트 내용")
if st.button("업로드"):
    # 업로드 처리
    pass
```