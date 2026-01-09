#!/usr/bin/env python3
"""
Llama 파서 테스트 스크립트

실제 Llama 응답 데이터를 사용하여 파서가 제대로 작동하는지 테스트
"""

import sys
import json
import re
from pathlib import Path

# AgentBench 경로 추가
sys.path.insert(0, str(Path(__file__).parent))

# UTF-8 출력 설정
if sys.stdout.encoding != 'utf-8':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')

from src.server.tasks.knowledgegraph.parsers import MixedFormatParser, ActionColonParser

def test_parser_on_llama_responses():
    """실제 Llama 응답으로 파서 테스트"""
    
    # Llama runs.jsonl 로드
    llama_file = Path("outputs/2026-01-07-06-45-36/http_llm/kg-std/runs.jsonl")
    
    if not llama_file.exists():
        print(f"❌ 파일을 찾을 수 없습니다: {llama_file}")
        return
    
    print("=" * 70)
    print("Llama 파서 테스트")
    print("=" * 70)
    print()
    
    # 데이터 로드
    with open(llama_file, 'r', encoding='utf-8') as f:
        llama_data = [json.loads(l) for l in f if l.strip()]
    
    print(f"총 {len(llama_data)}개 샘플 로드됨")
    print()
    
    # 파서 초기화
    parser = MixedFormatParser()
    action_colon_parser = ActionColonParser()
    
    # 통계
    total_agent_messages = 0
    parsed_successfully = 0
    parsed_with_action_colon = 0
    parsed_with_mixed = 0
    failed_to_parse = 0
    
    # 실패 케이스 저장
    failed_cases = []
    
    # 각 샘플 분석
    for sample_idx, sample in enumerate(llama_data):
        history = sample.get('output', {}).get('history', [])
        agent_messages = [msg for msg in history if msg.get('role') == 'agent']
        
        for msg_idx, msg in enumerate(agent_messages):
            total_agent_messages += 1
            content = msg.get('content', '')
            
            # Action이 포함된 메시지만 테스트
            if 'Action' in content or re.search(r'\d+\.\s*\w+\(', content):
                # MixedFormatParser로 파싱
                result = parser.parse(content)
                
                if result:
                    parsed_successfully += 1
                    parsed_with_mixed += 1
                    
                    # ActionColonParser로도 시도
                    action_colon_result = action_colon_parser.parse(content)
                    if action_colon_result:
                        parsed_with_action_colon += 1
                else:
                    failed_to_parse += 1
                    failed_cases.append({
                        'sample_idx': sample.get('index', sample_idx),
                        'msg_idx': msg_idx,
                        'content_preview': content[:200]
                    })
    
    # 결과 출력
    print("=" * 70)
    print("테스트 결과")
    print("=" * 70)
    print(f"총 agent 메시지: {total_agent_messages}개")
    print(f"Action 포함 메시지: {parsed_successfully + failed_to_parse}개")
    print()
    print(f"✅ 파싱 성공: {parsed_successfully}개")
    print(f"   - MixedFormatParser: {parsed_with_mixed}개")
    print(f"   - ActionColonParser: {parsed_with_action_colon}개")
    print(f"❌ 파싱 실패: {failed_to_parse}개")
    print()
    
    if parsed_successfully + failed_to_parse > 0:
        success_rate = parsed_successfully / (parsed_successfully + failed_to_parse) * 100
        print(f"성공률: {success_rate:.1f}%")
        print()
    
    # 실패 케이스 상세 분석
    if failed_cases:
        print("=" * 70)
        print("파싱 실패 케이스 분석 (처음 5개)")
        print("=" * 70)
        print()
        
        for i, case in enumerate(failed_cases[:5]):
            print(f"--- 실패 케이스 {i+1} ---")
            print(f"샘플 인덱스: {case['sample_idx']}")
            print(f"메시지 인덱스: {case['msg_idx']}")
            print(f"내용 (처음 200자):")
            print(case['content_preview'])
            print()
            
            # 패턴 분석
            content = case['content_preview']
            has_action_colon = bool(re.search(r'Action\s*:', content, re.IGNORECASE))
            has_numbered = bool(re.search(r'\d+\.\s*\w+\(', content))
            has_agent_prefix = bool(re.search(r'^(AGENT|USER):', content, re.MULTILINE | re.IGNORECASE))
            
            print(f"패턴 분석:")
            print(f"  - Action: 형식: {'✓' if has_action_colon else '✗'}")
            print(f"  - 번호 목록 형식: {'✓' if has_numbered else '✗'}")
            print(f"  - AGENT/USER 접두사: {'✓' if has_agent_prefix else '✗'}")
            print()
    
    # 실제 응답 예시 테스트
    print("=" * 70)
    print("실제 응답 예시 테스트")
    print("=" * 70)
    print()
    
    # 첫 번째 샘플의 agent 메시지들 테스트
    if llama_data:
        first_sample = llama_data[0]
        history = first_sample.get('output', {}).get('history', [])
        agent_messages = [msg for msg in history if msg.get('role') == 'agent']
        
        print(f"샘플 인덱스: {first_sample.get('index', 0)}")
        print(f"Agent 메시지 수: {len(agent_messages)}")
        print()
        
        for i, msg in enumerate(agent_messages[:10]):  # 처음 10개만
            content = msg.get('content', '')
            
            # Action이 포함된 메시지만
            if 'Action' in content or re.search(r'\d+\.\s*\w+\(', content):
                print(f"--- 메시지 {i+1} ---")
                print(f"원본 (처음 300자):")
                print(content[:300])
                print()
                
                # 파싱 시도
                result = parser.parse(content)
                
                if result:
                    print(f"✅ 파싱 성공!")
                    print(f"   함수명: {result.function_name}")
                    print(f"   인자: {result.arguments}")
                    print(f"   원본 라인: {result.original_line[:100]}...")
                else:
                    print(f"❌ 파싱 실패")
                
                print()
                print("-" * 70)
                print()

if __name__ == "__main__":
    test_parser_on_llama_responses()
