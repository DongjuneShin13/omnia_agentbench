import json

# Load data
with open('gpt-3.5-turbo/kg-std/runs.jsonl', 'r', encoding='utf-8') as f:
    data1 = [json.loads(l) for l in f]

with open('outputs/2026-01-04-22-10-39/http_llm/kg-std/runs.jsonl', 'r', encoding='utf-8') as f:
    data2 = [json.loads(l) for l in f]

# Find zero action cases
zero_actions1 = [i for i, d in enumerate(data1) if len(d['output']['result']['actions']) == 0]
zero_actions2 = [i for i, d in enumerate(data2) if len(d['output']['result']['actions']) == 0]

print('=== 액션 0개인 작업 통계 ===')
print(f'GPT-3.5-turbo: {len(zero_actions1)}개')
print(f'HTTP_LLM (Llama): {len(zero_actions2)}개')
print(f'\nHTTP_LLM 액션 0개인 인덱스 (처음 20개): {zero_actions2[:20]}')

# Check example
if zero_actions2:
    idx = zero_actions2[0]
    print(f'\n=== 액션 0개인 작업 예시 (인덱스 {idx}) ===')
    print(f'상태: {data2[idx]["output"]["status"]}')
    print(f'히스토리 길이: {len(data2[idx]["output"]["history"])}')
    print(f'\n마지막 메시지:')
    last_msg = data2[idx]['output']['history'][-1] if data2[idx]['output']['history'] else None
    if last_msg:
        content = last_msg['content'][:300] if len(last_msg['content']) > 300 else last_msg['content']
        print(f"{last_msg['role']}: {content}")

# Compare same indices
print(f'\n=== 같은 인덱스에서 GPT vs Llama 비교 ===')
for idx in zero_actions2[:5]:
    gpt_actions = len(data1[idx]['output']['result']['actions'])
    llama_actions = len(data2[idx]['output']['result']['actions'])
    print(f'인덱스 {idx}: GPT={gpt_actions}개 액션, Llama={llama_actions}개 액션')

# Check why Llama has no actions
print(f'\n=== Llama가 액션을 하지 않은 이유 분석 ===')
idx = zero_actions2[0]
history = data2[idx]['output']['history']
print(f'\n인덱스 {idx}의 히스토리:')
print(f'총 메시지 수: {len(history)}')
print(f'\n처음 3개 메시지:')
for i, msg in enumerate(history[:3]):
    content = msg['content'][:150] + '...' if len(msg['content']) > 150 else msg['content']
    print(f'{i+1}. {msg["role"]}: {content}')
print(f'\n마지막 3개 메시지:')
for i, msg in enumerate(history[-3:]):
    content = msg['content'][:200] + '...' if len(msg['content']) > 200 else msg['content']
    print(f'{len(history)-2+i}. {msg["role"]}: {content}')
