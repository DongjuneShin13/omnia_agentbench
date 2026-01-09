import json
import re

# Load data
with open('gpt-3.5-turbo/kg-std/runs.jsonl', 'r', encoding='utf-8') as f:
    data1 = [json.loads(l) for l in f]

with open('outputs/2026-01-04-22-10-39/http_llm/kg-std/runs.jsonl', 'r', encoding='utf-8') as f:
    data2 = [json.loads(l) for l in f]

# Find zero action cases
zero_actions2 = [i for i, d in enumerate(data2) if len(d['output']['result']['actions']) == 0]

print('=== 상세 분석 ===\n')

# Check first few agent messages for both
idx = zero_actions2[0]  # 인덱스 1

h1 = data1[idx]['output']['history']
h2 = data2[idx]['output']['history']

print(f'인덱스 {idx} 비교:\n')

# GPT의 agent 메시지들
agent1_msgs = [msg for msg in h1 if msg['role'] == 'agent']
print(f'GPT-3.5-turbo agent 메시지 수: {len(agent1_msgs)}')
print('처음 3개 agent 메시지:')
for i, msg in enumerate(agent1_msgs[:3]):
    content = msg['content'][:200] + '...' if len(msg['content']) > 200 else msg['content']
    print(f'{i+1}. {content}')
    print()

# Llama의 agent 메시지들
agent2_msgs = [msg for msg in h2 if msg['role'] == 'agent']
print(f'HTTP_LLM agent 메시지 수: {len(agent2_msgs)}')
print('처음 3개 agent 메시지:')
for i, msg in enumerate(agent2_msgs[:3]):
    content = msg['content'][:200] + '...' if len(msg['content']) > 200 else msg['content']
    print(f'{i+1}. {content}')
    print()

# Action 형식 확인
print('=== Action 형식 분석 ===\n')
print('GPT-3.5-turbo의 Action 패턴:')
action_patterns1 = []
for msg in agent1_msgs:
    if re.search(r'Action\s*:', msg['content'], re.IGNORECASE):
        action_patterns1.append('Action: 형식')
    elif re.search(r'\d+\.\s*\w+\(', msg['content']):
        action_patterns1.append('번호 목록 형식')
print(f'  Action: 형식: {action_patterns1.count("Action: 형식")}개')
print(f'  번호 목록 형식: {action_patterns1.count("번호 목록 형식")}개')

print('\nHTTP_LLM의 Action 패턴:')
action_patterns2 = []
for msg in agent2_msgs:
    if re.search(r'Action\s*:', msg['content'], re.IGNORECASE):
        action_patterns2.append('Action: 형식')
    elif re.search(r'\d+\.\s*\w+\(', msg['content']):
        action_patterns2.append('번호 목록 형식')
print(f'  Action: 형식: {action_patterns2.count("Action: 형식")}개')
print(f'  번호 목록 형식: {action_patterns2.count("번호 목록 형식")}개')

# 마지막 메시지 확인
print('\n=== 마지막 agent 메시지 비교 ===\n')
print('GPT-3.5-turbo 마지막 메시지:')
print(agent1_msgs[-1]['content'][:500])
print('\nHTTP_LLM 마지막 메시지:')
print(agent2_msgs[-1]['content'][:500])
