"""
파서 간단 테스트 (의존성 최소화)
"""

import sys
from pathlib import Path

# AgentBench 경로 추가
sys.path.insert(0, str(Path(__file__).parent.parent))

# parsers 모듈만 직접 import
from src.server.tasks.knowledgegraph.parsers import (
    ActionColonParser,
    NumberedListParser,
    MixedFormatParser,
    ParserFactory,
)

def test_action_colon_parser():
    """ActionColonParser 테스트"""
    parser = ActionColonParser()
    
    # 기본 테스트
    content = "Action: get_relations(Barack Obama)"
    result = parser.parse(content)
    assert result is not None, "Action: 형식 파싱 실패"
    assert result.function_name == "get_relations", f"함수명 불일치: {result.function_name}"
    assert result.arguments == ["Barack Obama"], f"인자 불일치: {result.arguments}"
    print("✓ ActionColonParser 기본 테스트 통과")
    
    # Prompter 접두사 테스트
    content = "AGENT: Action: get_relations(Barack Obama)"
    result = parser.parse(content)
    assert result is not None, "Prompter 접두사 포함 파싱 실패"
    assert result.function_name == "get_relations"
    print("✓ ActionColonParser Prompter 접두사 테스트 통과")

def test_numbered_list_parser():
    """NumberedListParser 테스트"""
    parser = NumberedListParser()
    
    # 기본 테스트
    content = "1. get_relations(Barack Obama)"
    result = parser.parse(content)
    assert result is not None, "번호 목록 형식 파싱 실패"
    assert result.function_name == "get_relations"
    print("✓ NumberedListParser 기본 테스트 통과")

def test_mixed_format_parser():
    """MixedFormatParser 테스트"""
    parser = MixedFormatParser()
    
    # Action: 형식 우선
    content = "Action: get_relations(Barack Obama)\n1. get_neighbors(Barack Obama, people.person.profession)"
    result = parser.parse(content)
    assert result is not None
    assert result.function_name == "get_relations"
    print("✓ MixedFormatParser Action: 우선 테스트 통과")
    
    # 번호 목록 형식 fallback
    content = "1. get_relations(Barack Obama)"
    result = parser.parse(content)
    assert result is not None
    assert result.function_name == "get_relations"
    print("✓ MixedFormatParser 번호 목록 fallback 테스트 통과")

def test_parser_factory():
    """ParserFactory 테스트"""
    # 파서 타입별 생성
    parser1 = ParserFactory.create_parser("action_colon")
    assert isinstance(parser1, ActionColonParser)
    print("✓ ParserFactory action_colon 생성 테스트 통과")
    
    parser2 = ParserFactory.create_parser("numbered_list")
    assert isinstance(parser2, NumberedListParser)
    print("✓ ParserFactory numbered_list 생성 테스트 통과")
    
    parser3 = ParserFactory.create_parser("mixed")
    assert isinstance(parser3, MixedFormatParser)
    print("✓ ParserFactory mixed 생성 테스트 통과")
    
    # 모델별 파서 반환
    gpt_parser = ParserFactory.get_parser_for_model("gpt-3.5-turbo")
    assert isinstance(gpt_parser, ActionColonParser)
    print("✓ ParserFactory GPT 모델 파서 반환 테스트 통과")
    
    llama_parser = ParserFactory.get_parser_for_model("meta-llama/Llama-3.1-8B-Instruct")
    assert isinstance(llama_parser, MixedFormatParser)
    print("✓ ParserFactory Llama 모델 파서 반환 테스트 통과")
    
    gemma_parser = ParserFactory.get_parser_for_model("google/gemma-3-27b-it")
    assert isinstance(gemma_parser, MixedFormatParser)
    print("✓ ParserFactory Gemma 모델 파서 반환 테스트 통과")

def test_real_world_cases():
    """실제 케이스 테스트"""
    parser = MixedFormatParser()
    
    # Llama 응답
    content = """AGENT: Thought: I need to first find NFL teams that play in the New York Metropolitan area.
Action: get_relations(New York metropolitan area)"""
    result = parser.parse(content)
    assert result is not None
    assert result.function_name == "get_relations"
    assert result.arguments == ["New York metropolitan area"]
    print("✓ 실제 Llama 응답 파싱 테스트 통과")
    
    # Gemma 응답
    content = """Thought: I need to find the location of Busch Stadium.
Action: get_relations(Busch Stadium)"""
    result = parser.parse(content)
    assert result is not None
    assert result.function_name == "get_relations"
    print("✓ 실제 Gemma 응답 파싱 테스트 통과")
    
    # 복잡한 함수 호출
    content = "Action: intersection(#0, #1)"
    result = parser.parse(content)
    assert result is not None
    assert result.function_name == "intersection"
    assert result.arguments == ["#0", "#1"]
    print("✓ 복잡한 함수 호출 파싱 테스트 통과")

if __name__ == "__main__":
    print("=== 파서 테스트 시작 ===\n")
    
    try:
        test_action_colon_parser()
        test_numbered_list_parser()
        test_mixed_format_parser()
        test_parser_factory()
        test_real_world_cases()
        
        print("\n=== 모든 테스트 통과! ===")
    except AssertionError as e:
        print(f"\n✗ 테스트 실패: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ 오류 발생: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
