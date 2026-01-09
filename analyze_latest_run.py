"""최신 실행 결과 분석 스크립트"""
import json

runs_file = 'outputs/2026-01-09-07-44-39/http_llm/kg-std/runs.jsonl'

with open(runs_file, 'r', encoding='utf-8') as f:
    lines = [l for l in f if l.strip()]

print("=" * 60)
print("실행 결과 분석")
print("=" * 60)
print(f"\n처리된 샘플 수: {len(lines)}\n")

for i, line in enumerate(lines, 1):
    data = json.loads(line)
    index = data['index']
    status = data['output']['status']
    actions = data['output']['result']['actions']
    predict = data['output']['result'].get('predict', [])
    
    print(f"[샘플 {i}] Index: {index}, Status: {status}")
    print(f"  액션 수: {len(actions)}")
    
    # 반복된 액션 분석
    repeated = {}
    for a in actions:
        repeated[a] = repeated.get(a, 0) + 1
    repeats = {a: c for a, c in repeated.items() if c > 1}
    
    if repeats:
        print(f"  반복된 액션: {len(repeats)}개")
        for a, c in repeats.items():
            print(f"    - {a}: {c}번")
    else:
        print(f"  반복된 액션: 없음 (개선 효과!)")
    
    print(f"  예측 결과: {len(predict)}개")
    if predict:
        print(f"    - {predict[:3]}")
    print()

# 샘플 149의 액션 상세 분석
if lines:
    data = json.loads(lines[0])
    actions = data['output']['result']['actions']
    print("\n" + "=" * 60)
    print("샘플 149 액션 상세 분석")
    print("=" * 60)
    print("\n액션 목록:")
    for i, action in enumerate(actions, 1):
        print(f"  {i:2d}. {action}")
