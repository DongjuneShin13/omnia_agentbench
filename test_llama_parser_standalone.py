#!/usr/bin/env python3
"""
Llama 파서 테스트 스크립트 (독립 실행)

의존성 없이 파서만 테스트
"""

import json
import re
from pathlib import Path
from typing import List, Tuple, Optional
from abc import ABC, abstractmethod

# UTF-8 출력 설정
import sys
if sys.stdout.encoding != 'utf-8':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')


# 파서 클래스 직접 정의 (의존성 없이)
class ParsedAction:
    """파싱된 액션 정보"""
    def __init__(self, function_name: str, arguments: List[str], original_line: str):
        self.function_name = function_name
        self.arguments = arguments
        self.original_line = original_line
    
    def __repr__(self):
        return f"ParsedAction({self.function_name}({', '.join(self.arguments)}))"


class BaseParser(ABC):
    """파서 기본 추상 클래스"""
    
    @abstractmethod
    def parse(self, content: str) -> Optional[ParsedAction]:
        pass
    
    def clean_content(self, content: str) -> str:
        """응답 내용 정리 (prompter 접두사 제거 등)"""
        lines = content.split('\n')
        cleaned_lines = []
        for line in lines:
            # "AGENT: AGENT:" 같은 중복 제거
            line = re.sub(r'^(AGENT|USER):\s*(AGENT|USER):\s*', r'\1: ', line, flags=re.IGNORECASE)
            # "AGENT:" 또는 "USER:" 접두사 제거
            line = re.sub(r'^(AGENT|USER):\s*', '', line, flags=re.IGNORECASE)
            cleaned_lines.append(line)
        return '\n'.join(cleaned_lines)
    
    def extract_function_call(self, line: str) -> Optional[Tuple[str, List[str]]]:
        """라인에서 함수 호출 추출"""
        # 함수명 추출
        function_match = re.search(r'(\w+)\s*\(', line)
        if not function_match:
            return None
        
        function_name = function_match.group(1)
        
        # 인자 추출 (괄호 안의 내용)
        args_match = re.search(r'{}\((.+?)\)'.format(re.escape(function_name)), line)
        if not args_match:
            return None
        
        args_str = args_match.group(1)
        # 쉼표로 분리 (인용부호 안의 쉼표는 제외)
        arguments = []
        current_arg = ""
        in_quotes = False
        quote_char = None
        paren_depth = 0
        
        for char in args_str:
            if char in ['"', "'"] and (not in_quotes or char == quote_char):
                in_quotes = not in_quotes
                quote_char = char if in_quotes else None
                current_arg += char
            elif char == '(':
                paren_depth += 1
                current_arg += char
            elif char == ')':
                paren_depth -= 1
                current_arg += char
            elif char == ',' and not in_quotes and paren_depth == 0:
                arguments.append(current_arg.strip())
                current_arg = ""
            else:
                current_arg += char
        
        if current_arg.strip():
            arguments.append(current_arg.strip())
        
        return function_name, arguments


class ActionColonParser(BaseParser):
    """Action: 형식 파서"""
    
    def parse(self, content: str) -> Optional[ParsedAction]:
        """Action: 형식 파싱"""
        content = self.clean_content(content)
        lines = content.split('\n')
        
        for line in lines:
            # "Action:" 또는 "Action :" 형식 매칭
            if re.match(r"Action\s*:", line, re.IGNORECASE):
                result = self.extract_function_call(line)
                if result:
                    function_name, arguments = result
                    return ParsedAction(function_name, arguments, line)
        
        return None


class NumberedListParser(BaseParser):
    """번호 목록 형식 파서"""
    
    def parse(self, content: str) -> Optional[ParsedAction]:
        """번호 목록 형식 파싱"""
        content = self.clean_content(content)
        lines = content.split('\n')
        
        for line in lines:
            # "1. get_relations(...)" 또는 "1) get_relations(...)" 형식 매칭
            match = re.match(r'\d+[\.\)]\s*(\w+)\(', line)
            if match:
                result = self.extract_function_call(line)
                if result:
                    function_name, arguments = result
                    return ParsedAction(function_name, arguments, line)
        
        return None


class MixedFormatParser(BaseParser):
    """여러 형식 자동 감지 파서"""
    
    def __init__(self):
        self.action_colon_parser = ActionColonParser()
        self.numbered_list_parser = NumberedListParser()
    
    def parse(self, content: str) -> Optional[ParsedAction]:
        """여러 형식 시도"""
        # 1. Action: 형식 시도
        result = self.action_colon_parser.parse(content)
        if result:
            return result
        
        # 2. 번호 목록 형식 시도
        result = self.numbered_list_parser.parse(content)
        if result:
            return result
        
        return None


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
    action_messages = 0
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
                action_messages += 1
                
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
                        'content': content
                    })
    
    # 결과 출력
    print("=" * 70)
    print("테스트 결과")
    print("=" * 70)
    print(f"총 agent 메시지: {total_agent_messages}개")
    print(f"Action 포함 메시지: {action_messages}개")
    print()
    print(f"✅ 파싱 성공: {parsed_successfully}개")
    print(f"   - MixedFormatParser: {parsed_with_mixed}개")
    print(f"   - ActionColonParser: {parsed_with_action_colon}개")
    print(f"❌ 파싱 실패: {failed_to_parse}개")
    print()
    
    if action_messages > 0:
        success_rate = parsed_successfully / action_messages * 100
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
            print(f"내용 (처음 300자):")
            print(case['content'][:300])
            print()
            
            # 패턴 분석
            content = case['content']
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
