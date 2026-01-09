"""Llama와 Gemma 결과 비교 분석"""
import json
import re
from collections import defaultdict

# 파일 경로
llama_file = "outputs/2026-01-07-06-45-36/http_llm/kg-std/runs.jsonl"
gemma_file = "outputs/2026-01-08-10-39-43/http_llm/kg-std/runs.jsonl"

print("=" * 60)
print("Llama vs Gemma 결과 비교 분석")
print("=" * 60)
print()

# 데이터 로드
llama_data = []
gemma_data = []

try:
    with open(llama_file, 'r', encoding='utf-8') as f:
        for line in f:
            if line.strip():
                llama_data.append(json.loads(line))
except FileNotFoundError:
    print(f"[ERROR] {llama_file} 파일을 찾을 수 없습니다.")
    exit(1)

try:
    with open(gemma_file, 'r', encoding='utf-8') as f:
        for line in f:
            if line.strip():
                gemma_data.append(json.loads(line))
except FileNotFoundError:
    print(f"[ERROR] {gemma_file} 파일을 찾을 수 없습니다.")
    exit(1)

print(f"Llama 샘플 수: {len(llama_data)}개")
print(f"Gemma 샘플 수: {len(gemma_data)}개")
print()

# 공통 인덱스 찾기
llama_indices = {d['index'] for d in llama_data}
gemma_indices = {d['index'] for d in gemma_data}
common_indices = llama_indices & gemma_indices

print(f"공통 인덱스: {len(common_indices)}개")
print(f"Llama만: {len(llama_indices - gemma_indices)}개")
print(f"Gemma만: {len(gemma_indices - llama_indices)}개")
print()

# 공통 인덱스에서 비교
if common_indices:
    idx = list(common_indices)[0]
    llama_item = next(d for d in llama_data if d['index'] == idx)
    gemma_item = next(d for d in gemma_data if d['index'] == idx)
    
    print(f"=== 인덱스 {idx} 비교 ===")
    print()
    
    # Status 비교
    llama_status = llama_item['output']['status']
    gemma_status = gemma_item['output']['status']
    print(f"Status:")
    print(f"  Llama: {llama_status}")
    print(f"  Gemma: {gemma_status}")
    print()
    
    # Actions 비교
    llama_actions = llama_item['output']['result']['actions']
    gemma_actions = gemma_item['output']['result']['actions']
    print(f"Actions 수:")
    print(f"  Llama: {len(llama_actions)}개")
    print(f"  Gemma: {len(gemma_actions)}개")
    print()
    print(f"Llama Actions: {llama_actions[:5]}")
    print(f"Gemma Actions: {gemma_actions[:5]}")
    print()
    
    # Predict 비교
    llama_predict = llama_item['output']['result']['predict']
    gemma_predict = gemma_item['output']['result']['predict']
    print(f"Predict:")
    print(f"  Llama: {llama_predict}")
    print(f"  Gemma: {gemma_predict}")
    print()
    
    # History 길이 비교
    llama_history_len = len(llama_item['output']['history'])
    gemma_history_len = len(gemma_item['output']['history'])
    print(f"History 길이:")
    print(f"  Llama: {llama_history_len}개 메시지")
    print(f"  Gemma: {gemma_history_len}개 메시지")
    print()
    
    # Agent 응답 형식 분석
    print("=== Agent 응답 형식 분석 ===")
    print()
    
    llama_agent_msgs = [msg for msg in llama_item['output']['history'] if msg['role'] == 'agent']
    gemma_agent_msgs = [msg for msg in gemma_item['output']['history'] if msg['role'] == 'agent']
    
    llama_action_format = []
    gemma_action_format = []
    
    for msg in llama_agent_msgs:
        content = msg['content']
        if re.search(r'Action\s*:', content, re.IGNORECASE):
            llama_action_format.append('Action: 형식')
        elif re.search(r'\d+\.\s*\w+\(', content):
            llama_action_format.append('번호 목록 형식')
    
    for msg in gemma_agent_msgs:
        content = msg['content']
        if re.search(r'Action\s*:', content, re.IGNORECASE):
            gemma_action_format.append('Action: 형식')
        elif re.search(r'\d+\.\s*\w+\(', content):
            gemma_action_format.append('번호 목록 형식')
    
    print(f"Llama 응답 형식:")
    print(f"  Action: 형식: {llama_action_format.count('Action: 형식')}개")
    print(f"  번호 목록 형식: {llama_action_format.count('번호 목록 형식')}개")
    print()
    
    print(f"Gemma 응답 형식:")
    print(f"  Action: 형식: {gemma_action_format.count('Action: 형식')}개")
    print(f"  번호 목록 형식: {gemma_action_format.count('번호 목록 형식')}개")
    print()
    
    # 마지막 agent 메시지 비교
    print("=== 마지막 Agent 메시지 비교 ===")
    print()
    print("Llama 마지막 메시지:")
    if llama_agent_msgs:
        print(llama_agent_msgs[-1]['content'][:500])
    print()
    print("Gemma 마지막 메시지:")
    if gemma_agent_msgs:
        print(gemma_agent_msgs[-1]['content'][:500])
    print()

# 전체 통계
print("=" * 60)
print("전체 통계")
print("=" * 60)

llama_stats = {
    'total': len(llama_data),
    'task_limit_reached': sum(1 for d in llama_data if d['output']['status'] == 'task limit reached'),
    'completed': sum(1 for d in llama_data if d['output']['status'] == 'completed'),
    'avg_actions': sum(len(d['output']['result']['actions']) for d in llama_data) / len(llama_data) if llama_data else 0,
    'zero_actions': sum(1 for d in llama_data if len(d['output']['result']['actions']) == 0)
}

gemma_stats = {
    'total': len(gemma_data),
    'task_limit_reached': sum(1 for d in gemma_data if d['output']['status'] == 'task limit reached'),
    'completed': sum(1 for d in gemma_data if d['output']['status'] == 'completed'),
    'avg_actions': sum(len(d['output']['result']['actions']) for d in gemma_data) / len(gemma_data) if gemma_data else 0,
    'zero_actions': sum(1 for d in gemma_data if len(d['output']['result']['actions']) == 0)
}

print(f"\nLlama (meta-llama/Llama-3.1-8B-Instruct):")
print(f"  총 샘플: {llama_stats['total']}개")
print(f"  Task limit reached: {llama_stats['task_limit_reached']}개")
print(f"  Completed: {llama_stats['completed']}개")
print(f"  평균 액션 수: {llama_stats['avg_actions']:.2f}개")
print(f"  액션 0개: {llama_stats['zero_actions']}개")

print(f"\nGemma (google/gemma-3-27b-it):")
print(f"  총 샘플: {gemma_stats['total']}개")
print(f"  Task limit reached: {gemma_stats['task_limit_reached']}개")
print(f"  Completed: {gemma_stats['completed']}개")
print(f"  평균 액션 수: {gemma_stats['avg_actions']:.2f}개")
print(f"  액션 0개: {gemma_stats['zero_actions']}개")

print()
print("=" * 60)
print("주요 차이점 및 문제점")
print("=" * 60)

# 문제점 분석
print("\n1. 실행된 샘플 수:")
print(f"   - Llama: {llama_stats['total']}개 (전체 150개 중)")
print(f"   - Gemma: {gemma_stats['total']}개 (전체 150개 중)")
if gemma_stats['total'] < llama_stats['total']:
    print(f"   [WARNING] Gemma는 시간 제약으로 일부만 실행됨")

print("\n2. 액션 수 차이:")
if llama_stats['avg_actions'] != gemma_stats['avg_actions']:
    print(f"   - Llama 평균: {llama_stats['avg_actions']:.2f}개")
    print(f"   - Gemma 평균: {gemma_stats['avg_actions']:.2f}개")
    print(f"   - 차이: {abs(llama_stats['avg_actions'] - gemma_stats['avg_actions']):.2f}개")

print("\n3. 액션 형식 차이:")
print("   - Llama와 Gemma 모두 prompt_string 프롬프터 사용")
print("   - 응답 형식이 다를 수 있음 (Action: vs 번호 목록)")
