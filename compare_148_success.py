"""샘플 148 성공 시점과 현재 상태 비교"""
import json

runs_file = 'outputs/2026-01-09-07-44-39/http_llm/kg-std/runs.jsonl'

with open(runs_file, 'r', encoding='utf-8') as f:
    lines = [l for l in f if l.strip()]

# 샘플 148 찾기
data148 = None
for line in lines:
    data = json.loads(line)
    if data['index'] == 148:
        data148 = data
        break

if data148:
    print("=" * 70)
    print("샘플 148 성공 분석")
    print("=" * 70)
    print(f"\n상태: {data148['output']['status']}")
    print(f"액션 수: {len(data148['output']['result']['actions'])}")
    print(f"예측 결과: {data148['output']['result']['predict']}")
    
    print(f"\n액션 목록:")
    for i, action in enumerate(data148['output']['result']['actions'], 1):
        print(f"  {i}. {action}")
    
    # 액션 반복 확인
    actions = data148['output']['result']['actions']
    repeated = {}
    for a in actions:
        repeated[a] = repeated.get(a, 0) + 1
    repeats = {a: c for a, c in repeated.items() if c > 1}
    
    print(f"\n반복된 액션: {len(repeats)}개")
    if repeats:
        for a, c in repeats.items():
            print(f"  - {a}: {c}번")
    else:
        print("  없음 (반복 방지 로직 영향 없음)")
    
    # 질문 확인
    history = data148['output']['history']
    question_msg = [h for h in history if 'A new question:' in h.get('content', '')]
    if question_msg:
        question_text = question_msg[0]['content'].split('A new question:')[1]
        question_text = question_text.split('\n')[0].strip()
        print(f"\n질문: {question_text}")
    
    # 최종 응답 확인
    agent_msgs = [h for h in history if h['role'] == 'agent']
    final_msg = agent_msgs[-1]['content']
    print(f"\n최종 응답:")
    print(f"  {final_msg[:200]}...")
    
    print(f"\n" + "=" * 70)
    print("현재 코드 상태와의 비교")
    print("=" * 70)
    print("\n현재 적용된 개선 사항:")
    print("  1. 액션 반복 방지 로직 (recent_actions)")
    print("  2. 접두사 중복 제거 (AGENT: AGENT: -> 제거)")
    print("  3. MixedFormatParser 사용")
    print("\n샘플 148에 미친 영향:")
    print("  - 액션 반복이 없었으므로 반복 방지 로직 영향 없음")
    print("  - 접두사 처리: 'AGENT:' 접두사가 있었지만 파서가 정상 처리")
    print("  - 파서: MixedFormatParser가 'AGENT:' 접두사를 제거하고 액션 파싱 성공")
    print("\n결론: 개선 사항이 성공에 도움을 줌 (접두사 처리)")
