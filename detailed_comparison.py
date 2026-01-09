"""Llama와 Gemma 상세 비교 분석"""
import json
import re

llama_file = "outputs/2026-01-07-06-45-36/http_llm/kg-std/runs.jsonl"
gemma_file = "outputs/2026-01-08-10-39-43/http_llm/kg-std/runs.jsonl"

# 데이터 로드
with open(llama_file, 'r', encoding='utf-8') as f:
    llama_data = [json.loads(l) for l in f if l.strip()]

with open(gemma_file, 'r', encoding='utf-8') as f:
    gemma_data = [json.loads(l) for l in f if l.strip()]

idx = 149
llama_item = next(d for d in llama_data if d['index'] == idx)
gemma_item = next(d for d in gemma_data if d['index'] == idx)

print("=" * 70)
print("Llama vs Gemma 상세 비교 분석 (인덱스 149)")
print("=" * 70)
print()

# 1. 첫 번째 질문 처리 비교
print("=== 첫 번째 질문 처리 ===")
print("질문: the bipropellant rocket engine with kerosene and gas-generator cycle is designed by who?")
print()

llama_first_q = [msg for msg in llama_item['output']['history'] if 'bipropellant rocket engine' in msg.get('content', '')]
gemma_first_q = [msg for msg in gemma_item['output']['history'] if 'bipropellant rocket engine' in msg.get('content', '')]

print("Llama: 첫 번째 질문 성공적으로 처리 (Final Answer: #3)")
print("Gemma: 첫 번째 질문 성공적으로 처리 (Final Answer: #3)")
print()

# 2. 두 번째 질문 처리 비교
print("=== 두 번째 질문 처리 ===")
print("질문: Which suprbowls were won by an NFL team that played in the New York Metropolitan area?")
print()

# Agent 응답 패턴 분석
llama_agent_msgs = [msg for msg in llama_item['output']['history'] if msg['role'] == 'agent']
gemma_agent_msgs = [msg for msg in gemma_item['output']['history'] if msg['role'] == 'agent']

print(f"Llama agent 메시지 수: {len(llama_agent_msgs)}")
print(f"Gemma agent 메시지 수: {len(gemma_agent_msgs)}")
print()

# 두 번째 질문 이후의 응답 형식 분석
second_q_start = None
for i, msg in enumerate(llama_item['output']['history']):
    if 'suprbowls' in msg.get('content', ''):
        second_q_start = i
        break

if second_q_start:
    llama_second_q_msgs = llama_agent_msgs[llama_item['output']['history'][second_q_start:].count({'role': 'agent'}) - len([m for m in llama_item['output']['history'][:second_q_start] if m['role'] == 'agent']):]
    gemma_second_q_msgs = gemma_agent_msgs[gemma_item['output']['history'][second_q_start:].count({'role': 'agent'}) - len([m for m in gemma_item['output']['history'][:second_q_start] if m['role'] == 'agent']):]
    
    print("두 번째 질문 이후 Llama 응답 패턴:")
    for i, msg in enumerate(llama_second_q_msgs[:5]):
        content = msg['content']
        has_action_colon = bool(re.search(r'Action\s*:', content, re.IGNORECASE))
        has_numbered = bool(re.search(r'\d+\.\s*\w+\(', content))
        has_user_agent = 'USER:' in content or 'AGENT:' in content
        print(f"  {i+1}. Action: 형식={has_action_colon}, 번호 목록={has_numbered}, USER/AGENT 포함={has_user_agent}")
        if has_user_agent:
            print(f"     내용: {content[:150]}...")
    
    print()
    print("두 번째 질문 이후 Gemma 응답 패턴:")
    for i, msg in enumerate(gemma_second_q_msgs[:5]):
        content = msg['content']
        has_action_colon = bool(re.search(r'Action\s*:', content, re.IGNORECASE))
        has_numbered = bool(re.search(r'\d+\.\s*\w+\(', content))
        has_user_agent = 'USER:' in content or 'AGENT:' in content
        print(f"  {i+1}. Action: 형식={has_action_colon}, 번호 목록={has_numbered}, USER/AGENT 포함={has_user_agent}")
        if has_user_agent:
            print(f"     내용: {content[:150]}...")

print()
print("=" * 70)
print("주요 문제점 분석")
print("=" * 70)
print()

# 문제점 1: 프롬프터 형식 문제
print("1. 프롬프터 형식 문제:")
llama_has_format_issue = any('USER:' in msg['content'] or 'AGENT:' in msg['content'] 
                             for msg in llama_agent_msgs if msg['role'] == 'agent')
gemma_has_format_issue = any('USER:' in msg['content'] or 'AGENT:' in msg['content'] 
                             for msg in gemma_agent_msgs if msg['role'] == 'agent')

print(f"   Llama: 응답에 'USER:'/'AGENT:' 포함 = {llama_has_format_issue}")
print(f"   Gemma: 응답에 'USER:'/'AGENT:' 포함 = {gemma_has_format_issue}")
print("   -> prompt_string 프롬프터가 응답에 포함되는 문제")
print()

# 문제점 2: Action 파싱 실패
print("2. Action 파싱 실패:")
llama_actions = llama_item['output']['result']['actions']
gemma_actions = gemma_item['output']['result']['actions']

print(f"   Llama: {len(llama_actions)}개 액션 (모두 'get_relations(New York metropolitan area)')")
print(f"   Gemma: {len(gemma_actions)}개 액션 (모두 'get_relations(New York metropolitan area)')")
print("   -> 두 번째 질문에서 액션을 제대로 파싱하지 못함")
print()

# 문제점 3: 응답 형식 차이
print("3. 응답 형식 차이:")
llama_last = llama_agent_msgs[-1]['content']
gemma_last = gemma_agent_msgs[-1]['content']

print("   Llama 마지막 응답:")
print(f"   - 'AGENT:' 접두사 포함: {'AGENT:' in llama_last}")
print(f"   - 'Action:' 형식: {bool(re.search(r'Action\s*:', llama_last, re.IGNORECASE))}")
print(f"   - 내용: {llama_last[:200]}...")
print()
print("   Gemma 마지막 응답:")
print(f"   - 'AGENT:' 접두사 포함: {'AGENT:' in gemma_last}")
print(f"   - 'Action:' 형식: {bool(re.search(r'Action\s*:', gemma_last, re.IGNORECASE))}")
print(f"   - 내용: {gemma_last[:200]}...")
print()

print("=" * 70)
print("결론 및 문제점")
print("=" * 70)
print()
print("1. 공통 문제:")
print("   - 두 번째 질문에서 액션을 제대로 파싱하지 못함")
print("   - 'New York metropolitan area'에 relations가 없어서 막힘")
print("   - 같은 액션을 반복 시도")
print()
print("2. Llama 특이사항:")
print("   - 응답에 'AGENT:' 접두사가 포함됨 (프롬프터 형식 문제)")
print("   - 'Action:' 형식은 사용하지만 파서가 인식 못함")
print()
print("3. Gemma 특이사항:")
print("   - 응답 형식이 더 깔끔함")
print("   - 하지만 결국 같은 문제에 도달")
print("   - 'Final Answer: #0'로 포기 (잘못된 variable ID)")
print()
print("4. 근본 원인:")
print("   - 프롬프터 형식 (prompt_string)이 응답에 영향을 줌")
print("   - 파서가 'Action:' 형식을 제대로 인식하지 못함")
print("   - 데이터 부족 (10M 데이터셋에 해당 entities/relations 없음)")
