# YouTube Summarization Agent

## 프로젝트 소개
이 프로젝트는 유튜브 영상의 자막을 추출하고, LLM을 활용하여 요약한 뒤 Obsidian Vault에 마크다운(.md) 형식으로 자동 저장하는 에이전트입니다. 완료 시 텔레그램으로 알림을 전송합니다.

## 시스템 아키텍처 (노트북/데스크탑 분산 처리)
- **노트북 (현재 환경)**: 유튜브 자막 추출 및 Obsidian 파일 생성, 텔레그램 알림 전송 (가벼운 작업 위주)
- **데스크탑**: 데스크탑의 Antigravity 에이전트가 이 리포지토리를 참조하여, 고성능 GPU를 활용해 모델 분석 및 무거운 작업을 수행할 수 있도록 MCP 연동.

## 파일 구성
- `youtube_agent.py`: 핵심 파이썬 스크립트. 유튜브 자막을 가져오고, LLM API(현재 Ollama 로컬)를 호출하여 요약한 뒤 Obsidian에 저장합니다.
- `requirements.txt`: 의존성 패키지 목록.

## MCP 연동 가이드 (데스크탑 참조용)
데스크탑의 Antigravity가 노트북과 동일한 MCP 환경을 구성하려면 다음의 단계가 필요합니다.

### 1. 전제 조건
- 데스크탑에 Node.js 및 npm 설치 필요
- Ollama 또는 클라우드 LLM API 접근 권한 (노트북이 아닌 데스크탑 GPU 활용 권장)

### 2. MCP 서버 설정 (`mcp_config.json` 등)
안티그래비티 MCP 설정에 다음 사항들이 포함되어야 합니다 (필요에 따라 데스크탑 환경에 맞게 경로 수정):

- **Obsidian 연동 (파일 시스템 MCP)**
  Obsidian Vault에 접근하여 문서를 읽고 쓰기 위한 설정입니다.
  ```json
  "obsidian-vault": {
    "command": "npx",
    "args": [
      "-y",
      "@modelcontextprotocol/server-filesystem",
      "C:/Users/king0/Desktop/Obsidian_Vault"
    ]
  }
  ```

- **Telegram 연동 (선택적)**
  봇 토큰과 Chat ID가 설정된 환경 변수를 통해 알림을 보냅니다. (이 스크립트는 직접 HTTP 요청을 사용하므로 텔레그램용 별도 MCP가 필수는 아닙니다.)

### 3. 스크립트 실행 방법
1. 가상환경 활성화 및 패키지 설치:
   ```bash
   pip install -r requirements.txt
   ```
2. 환경 변수 설정 (.env 파일 생성 또는 시스템 변수 등록):
   ```env
   TELEGRAM_BOT_TOKEN="your_bot_token"
   TELEGRAM_CHAT_ID="your_chat_id"
   OBSIDIAN_VAULT_PATH="C:/Users/king0/Desktop/Obsidian_Vault"
   ```
3. 에이전트 실행:
   ```bash
   python youtube_agent.py
   ```

## 향후 개선 목표
- 노트북의 제한된 CPU 자원 대신, 클라우드 또는 데스크탑 GPU를 직접 호출하도록 LLM 엔드포인트 변경.
- 데스크탑 안티그래비티가 이 코드를 지속적으로 풀(Pull) 받아 최신화 및 기능 확장을 할 수 있도록 함.
