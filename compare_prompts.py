import json

# Load data
with open('gpt-3.5-turbo/kg-std/runs.jsonl', 'r', encoding='utf-8') as f:
    data1 = [json.loads(l) for l in f]

with open('outputs/2026-01-04-22-10-39/http_llm/kg-std/runs.jsonl', 'r', encoding='utf-8') as f:
    data2 = [json.loads(l) for l in f]

idx = 1

print('=== 설정 차이 분석 ===\n')

print('1. 프롬프터:')
print('   - GPT-3.5-turbo: role_content_dict (ChatGPT API 형식)')
print('   - HTTP_LLM: prompt_string (단순 텍스트 형식)')
print()

print('2. 모델 설정:')
print('   - GPT-3.5-turbo: temperature=0, max_tokens=512')
print('   - HTTP_LLM: temperature=0.1, max_new_tokens=256')
print()

print('3. 데이터셋:')
print('   - 둘 다 동일한 kg-std 데이터셋 사용')
print()

print('=== 실제 응답 형식 비교 ===\n')

# GPT의 Action 형식
h1 = data1[idx]['output']['history']
agent1 = [msg for msg in h1 if msg['role'] == 'agent' and 'Action' in msg['content']]
if agent1:
    print('GPT-3.5-turbo Action 예시:')
    print(agent1[0]['content'][:400])
    print()

# Llama의 응답 형식
h2 = data2[idx]['output']['history']
agent2 = [msg for msg in h2 if msg['role'] == 'agent']
if agent2:
    print('HTTP_LLM (Llama) 응답 예시:')
    # Action이 있는 메시지 찾기
    action_msg = None
    for msg in agent2:
        if 'get_relations' in msg['content'] or 'get_neighbors' in msg['content']:
            action_msg = msg
            break
    if action_msg:
        print(action_msg['content'][:400])
    else:
        print(agent2[-1]['content'][:400])
    print()

print('=== 결론 ===')
print('프롬프터 형식 차이로 인해:')
print('- GPT-3.5-turbo: ChatGPT API가 구조화된 응답 생성')
print('- HTTP_LLM: 단순 텍스트 프롬프트로 인해 번호 목록 형식 응답')
print()
print('max_new_tokens=256 제한도 영향을 줄 수 있음 (GPT는 512)')
