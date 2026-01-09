"""
LLM별 Action Parser 구현

분석 결과 기반:
- GPT-3.5-turbo: "Action:" 형식 사용, prompter 접두사 없음
- Llama/Gemma: "Action:" 형식 사용하지만 prompter 접두사("USER:", "AGENT:") 포함
- 일부 LLM: 번호 목록 형식("1. get_relations(...)") 사용
"""

import re
from abc import ABC, abstractmethod
from typing import List, Tuple, Optional, Dict, Any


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
        """
        응답 내용에서 action을 파싱
        
        Args:
            content: LLM 응답 내용
            
        Returns:
            ParsedAction 또는 None (파싱 실패 시)
        """
        pass
    
    def clean_content(self, content: str) -> str:
        """응답 내용 정리 (prompter 접두사 제거 등)"""
        # "USER:" 또는 "AGENT:" 접두사 제거
        lines = content.split('\n')
        cleaned_lines = []
        for line in lines:
            # 모든 중복 접두사를 재귀적으로 제거 (예: "AGENT: AGENT: AGENT:" -> "")
            prev_line = ""
            while prev_line != line:
                prev_line = line
                # "AGENT: AGENT:" 또는 "USER: USER:" 같은 중복 제거
                line = re.sub(r'^(AGENT|USER):\s*(AGENT|USER):\s*', r'\1: ', line, flags=re.IGNORECASE)
                # "AGENT:" 또는 "USER:" 접두사 제거
                line = re.sub(r'^(AGENT|USER):\s*', '', line, flags=re.IGNORECASE)
            # 빈 라인 제거하지 않음 (의도적인 빈 라인일 수 있음)
            cleaned_lines.append(line)
        return '\n'.join(cleaned_lines)
    
    def extract_function_call(self, line: str) -> Optional[Tuple[str, List[str]]]:
        """
        라인에서 함수 호출 추출
        
        Args:
            line: 파싱할 라인
            
        Returns:
            (함수명, 인자 리스트) 또는 None
        """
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
    """Action: 형식 파서 (GPT-3.5-turbo, Llama, Gemma용)"""
    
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
    """번호 목록 형식 파서 (예: "1. get_relations(...)")"""
    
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


class ParserFactory:
    """파서 팩토리 클래스"""
    
    @staticmethod
    def create_parser(parser_type: str = "mixed") -> BaseParser:
        """
        파서 타입에 따라 파서 생성
        
        Args:
            parser_type: "action_colon", "numbered_list", "mixed"
            
        Returns:
            BaseParser 인스턴스
        """
        if parser_type == "action_colon":
            return ActionColonParser()
        elif parser_type == "numbered_list":
            return NumberedListParser()
        elif parser_type == "mixed":
            return MixedFormatParser()
        else:
            raise ValueError(f"Unknown parser type: {parser_type}")
    
    @staticmethod
    def get_parser_for_model(model_name: str) -> BaseParser:
        """
        모델 이름에 따라 적절한 파서 반환
        
        Args:
            model_name: 모델 이름 (예: "gpt-3.5-turbo", "meta-llama/Llama-3.1-8B-Instruct")
            
        Returns:
            BaseParser 인스턴스
        """
        model_name_lower = model_name.lower()
        
        # GPT 모델은 Action: 형식만 사용
        if "gpt" in model_name_lower:
            return ActionColonParser()
        
        # Gemma는 깔끔한 Action: 형식 사용 (접두사 없음)
        if "gemma" in model_name_lower:
            return ActionColonParser()
        
        # Llama는 Mixed 형식 사용 (Action: 형식이지만 prompter 접두사 포함 가능)
        if "llama" in model_name_lower:
            return MixedFormatParser()
        
        # 기본값: Mixed 형식
        return MixedFormatParser()
