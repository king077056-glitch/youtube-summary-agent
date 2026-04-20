# Antigravity Environment Sync (Notebook to Desktop)

이 리포지토리는 노트북에 구축된 **Antigravity MCP 전체 환경** 및 **유튜브 요약 에이전트** 코드를 데스크탑 환경과 완벽하게 동기화하기 위해 생성되었습니다.

데스크탑 안티그래비티는 이 가이드를 읽고 데스크탑 `mcp_config.json`을 노트북과 동일하게 구축해야 합니다.

## 1. 종합 MCP 서버 설정 (`mcp_config.json`)
데스크탑의 `mcp_config.json`에 다음 서버들을 모두 동일하게 추가해야 합니다.
**(주의: API 키, 토큰 및 절대 경로는 데스크탑 환경에 맞게 입력/수정해야 합니다.)**

```json
{
  "mcpServers": {
    "firebase": {
      "command": "C:\\Program Files\\nodejs\\npx.cmd",
      "args": ["-y", "@gannonh/firebase-mcp"],
      "env": {
        "SERVICE_ACCOUNT_KEY_PATH": "C:/Users/king0/.../serviceAccountKey.json", 
        "FIREBASE_PROJECT_ID": "novapilot-kd",
        "FIREBASE_STORAGE_BUCKET": "novapilot-kd.firebasestorage.app"
      }
    },
    "nanobanana": {
      "command": "python.exe",
      "args": ["-m", "nanobanana_mcp_server.server"],
      "env": {
        "GEMINI_API_KEY": "데스크탑에_설정할_GEMINI_API_KEY"
      }
    },
    "notebooklm-mcp": {
      "command": "python.exe",
      "args": ["-m", "notebooklm_mcp.server", "c:/mcp_data/notebooklm-config.json"],
      "env": {
        "NOTEBOOKLM_CONFIG": "c:/mcp_data/notebooklm-config.json",
        "PLAYWRIGHT_BROWSERS_PATH": "C:\\Users\\king0\\AppData\\Local\\ms-playwright",
        "PYTHONIOENCODING": "utf-8"
      }
    },
    "paypal-mcp-server": {
      "command": "C:\\Program Files\\nodejs\\npx.cmd",
      "args": [
        "-y",
        "@paypal/mcp",
        "--tools=all",
        "--access-token": "데스크탑에_가져올_PAYPAL_ACCESS_TOKEN"
      ],
      "env": {
        "PAYPAL_ENVIRONMENT": "sandbox"
      }
    },
    "stitch": {
      "serverUrl": "https://stitch.googleapis.com/mcp",
      "headers": {
        "X-Goog-Api-Key": "데스크탑에_가져올_STITCH_API_KEY"
      }
    },
    "notion": {
      "command": "C:\\Program Files\\nodejs\\npx.cmd",
      "args": ["-y", "@notionhq/notion-mcp-server"],
      "env": {
        "OPENAPI_MCP_HEADERS": "{\"Authorization\": \"Bearer 데스크탑에_가져올_NOTION_TOKEN\"}"
      }
    }
  }
}
```

### 각 MCP별 데스크탑 체크리스트
1. **Firebase**: `serviceAccountKey.json` 파일이 데스크탑의 해당 경로에 존재하는지 확인.
2. **NotebookLM**: `c:/mcp_data/notebooklm-config.json` 설정 파일 및 브라우저 세션 데이터가 데스크탑에도 구성되어 있어야 함. Playwright 브라우저 경로 일치 확인.
3. **Notion / PayPal / Stitch / Nanobanana**: API 키가 유효한지 확인하고 정확히 붙여넣기. (GitHub 공개 방지를 위해 이 문서에는 실제 키를 적지 않았습니다. 노트북의 `mcp_config.json` 원본 파일 내용을 데스크탑으로 직접 복사해주세요.)

## 2. 유튜브 요약 에이전트 스크립트 실행 환경 (선택)
- `youtube_agent.py` 실행 시 필요한 `requirements.txt` 설치
- 환경 변수 `.env`에 `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`, `OBSIDIAN_VAULT_PATH` 등록.
