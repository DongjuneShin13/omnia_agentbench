import json
import re

# Load data
with open('outputs/2026-01-04-22-10-39/http_llm/kg-std/runs.jsonl', 'r', encoding='utf-8') as f:
    data2 = [json.loads(l) for l in f]

# Find zero action cases
zero_actions2 = [i for i, d in enumerate(data2) if len(d['output']['result']['actions']) == 0]

print('=== Llama가 액션을 하지 않은 이유 분석 ===\n')

# Check a few examples
for idx in zero_actions2[:3]:
    history = data2[idx]['output']['history']
    agent_msgs = [msg for msg in history if msg['role'] == 'agent']
    
    print(f'--- 인덱스 {idx} ---')
    print(f'총 agent 메시지 수: {len(agent_msgs)}')
    
    # Check last agent message
    if agent_msgs:
        last_agent_msg = agent_msgs[-1]['content']
        print(f'\n마지막 agent 메시지 (처음 500자):')
        print(last_agent_msg[:500])
        
        # Check if it matches Action: pattern
        action_pattern = re.match(r"Action.*?:", last_agent_msg, re.MULTILINE)
        if action_pattern:
            print(f'\n[OK] "Action:" 패턴 발견')
        else:
            print(f'\n[FAIL] "Action:" 패턴 없음')
            
        # Check for numbered list
        numbered_actions = re.findall(r'\d+\.\s*(\w+)\(', last_agent_msg)
        if numbered_actions:
            print(f'[OK] 번호 목록 형식의 액션 발견: {numbered_actions[:5]}')
        else:
            print(f'[FAIL] 번호 목록 형식의 액션 없음')
            
        # Check for function calls
        function_calls = re.findall(r'(\w+)\(', last_agent_msg)
        if function_calls:
            print(f'[OK] 함수 호출 발견: {function_calls[:5]}')
        else:
            print(f'[FAIL] 함수 호출 없음')
    
    print('\n' + '='*50 + '\n')
