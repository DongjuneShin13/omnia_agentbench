import json
import re

# Load data
with open('gpt-3.5-turbo/kg-std/runs.jsonl', 'r', encoding='utf-8') as f:
    data1 = [json.loads(l) for l in f]

with open('outputs/2026-01-04-22-10-39/http_llm/kg-std/runs.jsonl', 'r', encoding='utf-8') as f:
    data2 = [json.loads(l) for l in f]

zero_actions2 = [i for i, d in enumerate(data2) if len(d['output']['result']['actions']) == 0]

print('=' * 60)
print('Llama가 액션을 하지 않은 이유 분석')
print('=' * 60)
print()

print('1. 설정 차이:')
print('   - 프롬프터:')
print('     * GPT-3.5-turbo: role_content_dict (ChatGPT API 구조화 형식)')
print('     * HTTP_LLM: prompt_string (단순 텍스트 형식)')
print()
print('   - 모델 파라미터:')
print('     * GPT-3.5-turbo: temperature=0, max_tokens=512')
print('     * HTTP_LLM: temperature=0.1, max_new_tokens=256')
print()
print('   - 데이터셋: 동일 (kg-std)')
print()

print('2. 실제 응답 패턴:')
print('   - 초반: 둘 다 "Action:" 형식 사용')
print('   - 후반: Llama가 번호 목록 형식으로 변경')
print()

# 통계 확인
action_format_issues = 0
for idx in zero_actions2[:10]:
    h2 = data2[idx]['output']['history']
    agent2_msgs = [msg for msg in h2 if msg['role'] == 'agent']
    if agent2_msgs:
        last_msg = agent2_msgs[-1]['content']
        if re.search(r'\d+\.\s*\w+\(', last_msg) and not re.search(r'Action\s*:', last_msg):
            action_format_issues += 1

print(f'3. 문제 발생 패턴:')
print(f'   - 액션 0개인 작업 중 {action_format_issues}/10개가 번호 목록 형식 사용')
print()

print('4. 원인 분석:')
print('   [주요 원인] 프롬프터 형식 차이 + max_new_tokens 제한')
print('   - prompt_string은 단순 텍스트로, 모델이 형식을 유지하기 어려움')
print('   - max_new_tokens=256 제한으로 응답이 잘리면서 형식이 깨짐')
print('   - 모델 성능 차이도 영향 (GPT-3.5-turbo가 형식 준수에 더 강함)')
print()
print('   [데이터셋은 동일] 같은 kg-std 데이터셋 사용')
print()

print('=' * 60)
print('결론: LLM 성능 + 설정 차이 (프롬프터, 토큰 제한)')
print('=' * 60)
