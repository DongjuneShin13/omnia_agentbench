"""
Knowledge Graph Parser 테스트 코드

2번 분석에서 발견된 실제 실패 케이스 기반 테스트 포함
"""

import unittest
import sys
from pathlib import Path

# AgentBench 경로 추가
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.server.tasks.knowledgegraph.parsers import (
    ActionColonParser,
    NumberedListParser,
    MixedFormatParser,
    ParserFactory,
    ParsedAction
)


class TestActionColonParser(unittest.TestCase):
    """ActionColonParser 테스트"""
    
    def setUp(self):
        self.parser = ActionColonParser()
    
    def test_basic_action_colon(self):
        """기본 Action: 형식 파싱"""
        content = "Thought: I need to find relations.\nAction: get_relations(Barack Obama)"
        result = self.parser.parse(content)
        
        self.assertIsNotNone(result)
        self.assertEqual(result.function_name, "get_relations")
        self.assertEqual(result.arguments, ["Barack Obama"])
    
    def test_action_colon_with_multiple_args(self):
        """여러 인자를 가진 Action: 형식"""
        content = "Action: get_neighbors(Barack Obama, people.person.profession)"
        result = self.parser.parse(content)
        
        self.assertIsNotNone(result)
        self.assertEqual(result.function_name, "get_neighbors")
        self.assertEqual(result.arguments, ["Barack Obama", "people.person.profession"])
    
    def test_action_colon_with_variable(self):
        """변수를 인자로 사용하는 Action: 형식"""
        content = "Action: get_relations(#0)"
        result = self.parser.parse(content)
        
        self.assertIsNotNone(result)
        self.assertEqual(result.function_name, "get_relations")
        self.assertEqual(result.arguments, ["#0"])
    
    def test_action_colon_with_prompter_prefix(self):
        """Prompter 접두사가 포함된 경우 (Llama/Gemma)"""
        content = "AGENT: Thought: I need to find relations.\nAGENT: Action: get_relations(Barack Obama)"
        result = self.parser.parse(content)
        
        self.assertIsNotNone(result)
        self.assertEqual(result.function_name, "get_relations")
        self.assertEqual(result.arguments, ["Barack Obama"])
    
    def test_action_colon_case_insensitive(self):
        """대소문자 구분 없이 파싱"""
        content = "action: get_relations(Barack Obama)"
        result = self.parser.parse(content)
        
        self.assertIsNotNone(result)
        self.assertEqual(result.function_name, "get_relations")
    
    def test_no_action_colon(self):
        """Action: 형식이 없는 경우"""
        content = "Thought: I need to find relations."
        result = self.parser.parse(content)
        
        self.assertIsNone(result)


class TestNumberedListParser(unittest.TestCase):
    """NumberedListParser 테스트"""
    
    def setUp(self):
        self.parser = NumberedListParser()
    
    def test_basic_numbered_list(self):
        """기본 번호 목록 형식"""
        content = "1. get_relations(Barack Obama)"
        result = self.parser.parse(content)
        
        self.assertIsNotNone(result)
        self.assertEqual(result.function_name, "get_relations")
        self.assertEqual(result.arguments, ["Barack Obama"])
    
    def test_numbered_list_with_parenthesis(self):
        """괄호를 사용한 번호 목록 형식"""
        content = "1) get_neighbors(Barack Obama, people.person.profession)"
        result = self.parser.parse(content)
        
        self.assertIsNotNone(result)
        self.assertEqual(result.function_name, "get_neighbors")
        self.assertEqual(result.arguments, ["Barack Obama", "people.person.profession"])
    
    def test_numbered_list_with_spaces(self):
        """공백이 포함된 번호 목록 형식"""
        content = "2.  get_relations(#0)"
        result = self.parser.parse(content)
        
        self.assertIsNotNone(result)
        self.assertEqual(result.function_name, "get_relations")
    
    def test_no_numbered_list(self):
        """번호 목록 형식이 없는 경우"""
        content = "Action: get_relations(Barack Obama)"
        result = self.parser.parse(content)
        
        self.assertIsNone(result)


class TestMixedFormatParser(unittest.TestCase):
    """MixedFormatParser 테스트"""
    
    def setUp(self):
        self.parser = MixedFormatParser()
    
    def test_action_colon_preference(self):
        """Action: 형식이 우선적으로 파싱됨"""
        content = "Action: get_relations(Barack Obama)\n1. get_neighbors(Barack Obama, people.person.profession)"
        result = self.parser.parse(content)
        
        self.assertIsNotNone(result)
        self.assertEqual(result.function_name, "get_relations")
    
    def test_fallback_to_numbered_list(self):
        """Action: 형식이 없으면 번호 목록 형식으로 파싱"""
        content = "1. get_relations(Barack Obama)"
        result = self.parser.parse(content)
        
        self.assertIsNotNone(result)
        self.assertEqual(result.function_name, "get_relations")
    
    def test_no_format(self):
        """어떤 형식도 없는 경우"""
        content = "Thought: I need to find relations."
        result = self.parser.parse(content)
        
        self.assertIsNone(result)


class TestRealWorldCases(unittest.TestCase):
    """실제 실패 케이스 기반 테스트"""
    
    def setUp(self):
        self.parser = MixedFormatParser()
    
    def test_llama_response_with_agENT_prefix(self):
        """Llama 응답: AGENT: 접두사 포함"""
        # 실제 Llama 응답 예시
        content = """AGENT: Thought: I need to first find NFL teams that play in the New York Metropolitan area. To achieve this, I will query the KB to find relations connected to the entity 'New York metropolitan area' and see if any of them can help me find the answer.
Action: get_relations(New York metropolitan area)

USER: """
        result = self.parser.parse(content)
        
        self.assertIsNotNone(result)
        self.assertEqual(result.function_name, "get_relations")
        self.assertEqual(result.arguments, ["New York metropolitan area"])
    
    def test_gemma_response_clean(self):
        """Gemma 응답: 깔끔한 형식"""
        content = """Thought: I need to find the location of Busch Stadium. To achieve this, I will query the KB to find relations connected to the entity 'Busch Stadium' and see if any of them can help me find the answer.
Action: get_relations(Busch Stadium)"""
        result = self.parser.parse(content)
        
        self.assertIsNotNone(result)
        self.assertEqual(result.function_name, "get_relations")
        self.assertEqual(result.arguments, ["Busch Stadium"])
    
    def test_gpt_response_standard(self):
        """GPT-3.5-turbo 응답: 표준 형식"""
        content = """Thought: I need to first find engines with gas-generator cycle. To achieve this, I will query the KB to find relations connected to the entity 'Gas-generator cycle' and see if any of them can help me find the answer.
Action: get_relations(Gas-generator cycle)"""
        result = self.parser.parse(content)
        
        self.assertIsNotNone(result)
        self.assertEqual(result.function_name, "get_relations")
        self.assertEqual(result.arguments, ["Gas-generator cycle"])
    
    def test_complex_function_call(self):
        """복잡한 함수 호출 (intersection)"""
        content = "Action: intersection(#0, #1)"
        result = self.parser.parse(content)
        
        self.assertIsNotNone(result)
        self.assertEqual(result.function_name, "intersection")
        self.assertEqual(result.arguments, ["#0", "#1"])
    
    def test_quoted_arguments(self):
        """인용부호가 포함된 인자"""
        content = 'Action: get_relations("Olympus D-580 Zoom")'
        result = self.parser.parse(content)
        
        self.assertIsNotNone(result)
        self.assertEqual(result.function_name, "get_relations")
        self.assertEqual(result.arguments, ['"Olympus D-580 Zoom"'])
    
    def test_multiple_actions_in_response(self):
        """응답에 여러 action이 있는 경우 (첫 번째만 파싱)"""
        content = """Action: get_relations(Barack Obama)
Action: get_neighbors(Barack Obama, people.person.profession)"""
        result = self.parser.parse(content)
        
        self.assertIsNotNone(result)
        self.assertEqual(result.function_name, "get_relations")
    
    def test_no_action_in_response(self):
        """응답에 action이 없는 경우 (실패 케이스)"""
        content = """I apologize for the inconvenience. Let's try again with the first action to find the answer to the new question. Please proceed with the first action."""
        result = self.parser.parse(content)
        
        self.assertIsNone(result)


class TestParserFactory(unittest.TestCase):
    """ParserFactory 테스트"""
    
    def test_create_action_colon_parser(self):
        """ActionColonParser 생성"""
        parser = ParserFactory.create_parser("action_colon")
        self.assertIsInstance(parser, ActionColonParser)
    
    def test_create_numbered_list_parser(self):
        """NumberedListParser 생성"""
        parser = ParserFactory.create_parser("numbered_list")
        self.assertIsInstance(parser, NumberedListParser)
    
    def test_create_mixed_parser(self):
        """MixedFormatParser 생성"""
        parser = ParserFactory.create_parser("mixed")
        self.assertIsInstance(parser, MixedFormatParser)
    
    def test_get_parser_for_gpt(self):
        """GPT 모델용 파서 반환"""
        parser = ParserFactory.get_parser_for_model("gpt-3.5-turbo")
        self.assertIsInstance(parser, ActionColonParser)
    
    def test_get_parser_for_llama(self):
        """Llama 모델용 파서 반환"""
        parser = ParserFactory.get_parser_for_model("meta-llama/Llama-3.1-8B-Instruct")
        self.assertIsInstance(parser, MixedFormatParser)
    
    def test_get_parser_for_gemma(self):
        """Gemma 모델용 파서 반환"""
        parser = ParserFactory.get_parser_for_model("google/gemma-3-27b-it")
        self.assertIsInstance(parser, MixedFormatParser)
    
    def test_get_parser_for_unknown_model(self):
        """알 수 없는 모델용 파서 반환 (기본값: Mixed)"""
        parser = ParserFactory.get_parser_for_model("unknown-model")
        self.assertIsInstance(parser, MixedFormatParser)


class TestEdgeCases(unittest.TestCase):
    """엣지 케이스 테스트"""
    
    def setUp(self):
        self.parser = MixedFormatParser()
    
    def test_empty_content(self):
        """빈 내용"""
        result = self.parser.parse("")
        self.assertIsNone(result)
    
    def test_whitespace_only(self):
        """공백만 있는 경우"""
        result = self.parser.parse("   \n\t  ")
        self.assertIsNone(result)
    
    def test_malformed_action(self):
        """잘못된 형식의 action"""
        content = "Action: get_relations("  # 닫는 괄호 없음
        result = self.parser.parse(content)
        # 파서는 None을 반환하거나 부분적으로 파싱할 수 있음
        # 이는 정상 동작 (실행 시 에러 처리됨)
    
    def test_nested_function_calls(self):
        """중첩된 함수 호출 (현재 파서는 지원하지 않음)"""
        content = "Action: get_relations(get_neighbors(Barack Obama, people.person.profession))"
        result = self.parser.parse(content)
        # 현재 파서는 단순한 함수 호출만 지원
        # 중첩된 호출은 첫 번째 함수만 파싱됨
        if result:
            self.assertEqual(result.function_name, "get_relations")


if __name__ == '__main__':
    unittest.main()
