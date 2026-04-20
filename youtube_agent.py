import sys
import json
import requests
import re
from datetime import datetime
import os
from youtube_transcript_api import YouTubeTranscriptApi
from urllib.parse import urlparse, parse_qs

# Ollama 설정 (Qwen2.5:3b 사용)
OLLAMA_API_URL = "http://127.0.0.1:11435/api/generate"
MODEL_NAME = "qwen2.5:3b"

# 기본 저장 폴더 (사용자 바탕화면의 Obsidian 폴더)
OUTPUT_DIR = "C:/Users/king0/Desktop/Obsidian_Vault/YouTube_Notes"

def extract_video_id(url):
    """유튜브 URL에서 비디오 ID를 추출합니다."""
    query = urlparse(url)
    if query.hostname == 'youtu.be':
        return query.path[1:]
    if query.hostname in ('www.youtube.com', 'youtube.com'):
        if query.path == '/watch':
            p = parse_qs(query.query)
            return p.get('v', [None])[0]
        if query.path.startswith('/embed/'):
            return query.path.split('/')[2]
        if query.path.startswith('/v/'):
            return query.path.split('/')[2]
    return None

def get_transcript(video_id):
    """비디오 ID로 자막을 가져옵니다."""
    try:
        # 먼저 한국어 자막 시도, 없으면 영어
        api = YouTubeTranscriptApi()
        transcript_list = api.list(video_id)
        transcript = transcript_list.find_transcript(['ko', 'en'])
        transcript_data = transcript.fetch()
        text = " ".join([t.text for t in transcript_data])
        return text
    except Exception as e:
        print(f"[오류] 자막을 가져오는 데 실패했습니다: {e}")
        return None

def summarize_with_qwen(text):
    """Qwen2.5 모델을 사용하여 텍스트를 요약합니다."""
    print(f"[안내] Qwen2.5:3b가 요약을 시작합니다... (텍스트 길이: {len(text)}자)")
    
    prompt = f"""다음은 유튜브 비디오의 자막입니다. 이 내용을 Obsidian 노트에 저장하기 좋게 마크다운 형식으로 잘 구조화해서 요약해주세요.
반드시 한국어로 작성해주세요.

요구사항:
1. 핵심 주제 (1-2줄)
2. 주요 내용 요약 (불릿 포인트 사용)
3. 얻을 수 있는 인사이트

자막 내용:
{text[:4000]} # 모델 컨텍스트 제한을 위해 일부 자르기 (필요시 조절)
"""

    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "stream": False
    }

    try:
        response = requests.post(OLLAMA_API_URL, json=payload, timeout=600)
        response.raise_for_status()
        result = response.json()
        return result.get('response', '')
    except Exception as e:
        print(f"[오류] Ollama API 호출 중 오류 발생: {e}")
        return None

def save_to_obsidian(video_id, url, summary):
    """요약된 내용을 마크다운 파일로 저장합니다."""
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)
        
    date_str = datetime.now().strftime("%Y-%m-%d")
    safe_title = f"YouTube_Summary_{video_id}"
    filename = f"{OUTPUT_DIR}/{date_str}_{safe_title}.md"
    
    content = f"""---
tags: [youtube, summary, qwen2.5]
date: {date_str}
url: {url}
---

# 유튜브 영상 요약 ({video_id})

원본 링크: {url}

{summary}
"""
    
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"[완료] Obsidian 노트가 생성되었습니다: {os.path.abspath(filename)}")

def send_telegram_message(message):
    """텔레그램으로 알림 메시지를 전송합니다."""
    # 환경변수 또는 직접 입력으로 토큰과 Chat ID를 설정해야 합니다.
    bot_token = os.environ.get('TELEGRAM_BOT_TOKEN', '')
    chat_id = os.environ.get('TELEGRAM_CHAT_ID', '')
    
    if not bot_token or not chat_id:
        print("[안내] 텔레그램 설정(TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID)이 없어서 알림을 보내지 않습니다.")
        return
        
    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": message,
        "parse_mode": "HTML"
    }
    
    try:
        requests.post(url, json=payload, timeout=10)
        print("[안내] 텔레그램 알림을 성공적으로 전송했습니다.")
    except Exception as e:
        print(f"[오류] 텔레그램 알림 전송 실패: {e}")

def main():
    if len(sys.argv) < 2:
        print("사용법: python youtube_agent.py <유튜브_URL1> <유튜브_URL2> ...")
        sys.exit(1)
        
    urls = sys.argv[1:]
    success_count = 0
    
    for url in urls:
        print(f"\n[안내] URL 분석 중: {url}")
        
        video_id = extract_video_id(url)
        if not video_id:
            print(f"[오류] 유효한 유튜브 URL이 아닙니다: {url}")
            continue
            
        print(f"[안내] 비디오 ID: {video_id}")
        
        transcript = get_transcript(video_id)
        if not transcript:
            continue
            
        summary = summarize_with_qwen(transcript)
        if not summary:
            continue
            
        save_to_obsidian(video_id, url, summary)
        success_count += 1
        
    # 모든 작업 완료 후 텔레그램 알림 발송
    if success_count > 0:
        send_telegram_message(f"✅ <b>유튜브 요약 작업 완료</b>\n총 {len(urls)}개의 요청 중 {success_count}개 영상의 요약본이 Obsidian에 저장되었습니다.")
    else:
        send_telegram_message(f"❌ <b>유튜브 요약 작업 실패</b>\n총 {len(urls)}개의 요청을 처리했으나 성공한 요약이 없습니다.")

if __name__ == "__main__":
    main()
