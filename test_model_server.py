"""모델 서버 연결 테스트 스크립트"""
import requests
import json
import time

# 모델 서버 설정
url = "http://165.132.80.39:8001/model-inference"
headers = {"Content-Type": "application/json"}

# 테스트 데이터 (prompt_string 형식)
body = {
    "user_id": "demo-user",
    "session_id": "test-session",
    "model": {
        "model": "google/gemma-3-27b-it",
        "use_model_server": True
    },
    "invoke_kwargs": {
        "temperature": 0.1,
        "max_new_tokens": 20
    },
    "prompt": "USER: Say hello in one word.\n\nAGENT:"
}

print("=" * 60)
print("모델 서버 연결 테스트")
print("=" * 60)
print(f"URL: {url}")
print(f"Model: {body['model']['model']}")
print(f"Max tokens: {body['invoke_kwargs']['max_new_tokens']}")
print(f"Prompt: {body['prompt']}")
print()

try:
    print("요청 전송 중...")
    start_time = time.time()
    
    # 요청 전송 (타임아웃 180초 - Gemma 모델은 더 오래 걸릴 수 있음)
    response = requests.post(
        url, 
        json=body, 
        headers=headers, 
        timeout=180
    )
    
    elapsed_time = time.time() - start_time
    
    print("=" * 60)
    print(f"응답 수신 완료 (소요 시간: {elapsed_time:.2f}초)")
    print("=" * 60)
    print(f"Status Code: {response.status_code}")
    print()
    
    if response.status_code == 200:
        try:
            result = response.json()
            print("응답 JSON:")
            print(json.dumps(result, indent=2, ensure_ascii=False))
            print()
            
            # completion 추출
            if 'completion' in result:
                print(f"Completion: {result['completion']}")
            else:
                print("응답 구조:")
                print(json.dumps(result, indent=2, ensure_ascii=False)[:500])
            
            print()
            print("[OK] 모델 서버가 정상적으로 동작합니다!")
        except json.JSONDecodeError:
            print(f"응답 텍스트: {response.text[:500]}")
            print("⚠ JSON 파싱 실패 (하지만 서버는 응답함)")
    else:
        print(f"응답 텍스트: {response.text[:500]}")
        print(f"[WARNING] HTTP {response.status_code} 오류")
        
except requests.exceptions.Timeout:
    print("=" * 60)
    print("[ERROR] 타임아웃 오류")
    print("=" * 60)
    print("서버가 180초 내에 응답하지 않았습니다.")
    print("서버가 다운되었거나 네트워크 문제가 있을 수 있습니다.")
    
except requests.exceptions.ConnectionError as e:
    print("=" * 60)
    print("[ERROR] 연결 오류")
    print("=" * 60)
    print(f"서버에 연결할 수 없습니다: {e}")
    
except Exception as e:
    print("=" * 60)
    print("[ERROR] 오류 발생")
    print("=" * 60)
    print(f"Error type: {type(e).__name__}")
    print(f"Error message: {str(e)}")
    import traceback
    traceback.print_exc()
