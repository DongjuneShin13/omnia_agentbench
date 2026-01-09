"""
파서 개선 사항 테스트 스크립트
- 접두사 중복 제거 테스트
- 액션 반복 방지 로직 테스트
"""

import sys
sys.path.insert(0, '.')

from src.server.tasks.knowledgegraph.parsers import ParserFactory

def test_prefix_cleaning():
    """접두사 중복 제거 테스트"""
    print("=" * 60)
    print("접두사 중복 제거 테스트")
    print("=" * 60)
    
    parser = ParserFactory.create_parser("mixed")
    
    test_cases = [
        ("AGENT: AGENT: Thought: ...\nAction: get_relations(New York)", "get_relations"),
        ("AGENT: AGENT: AGENT: Thought: ...\nAction: get_neighbors(#0, relation)", "get_neighbors"),
        ("USER: AGENT: Thought: ...\nAction: get_relations(Entity)", "get_relations"),
        ("AGENT: Thought: ...\nAction: get_relations(Entity)", "get_relations"),
        ("Thought: ...\nAction: get_relations(Entity)", "get_relations"),
    ]
    
    for i, (input_text, expected_func) in enumerate(test_cases, 1):
        result = parser.parse(input_text)
        if result:
            func_name = result.function_name
            status = "PASS" if func_name == expected_func else "FAIL"
            print(f"테스트 {i}: {status}")
            print(f"  입력: {input_text[:50]}...")
            print(f"  예상: {expected_func}, 실제: {func_name}")
        else:
            print(f"테스트 {i}: FAIL (파싱 실패)")
            print(f"  입력: {input_text[:50]}...")
        print()

def test_action_repetition_detection():
    """액션 반복 감지 로직 테스트 (시뮬레이션)"""
    print("=" * 60)
    print("액션 반복 감지 로직 테스트 (시뮬레이션)")
    print("=" * 60)
    
    recent_actions = []
    MAX_RECENT_ACTIONS = 5
    
    test_actions = [
        "get_relations(New York metropolitan area)",
        "get_neighbors(New York metropolitan area, sports.sports_team_location.teams)",
        "get_relations(#0)",
        "get_neighbors(New York metropolitan area, sports.sports_team_location.teams)",  # 반복
        "get_relations(#3)",
        "get_neighbors(New York metropolitan area, sports.sports_team_location.teams)",  # 또 반복
    ]
    
    for i, action in enumerate(test_actions, 1):
        is_repeated = action in recent_actions
        if is_repeated:
            print(f"액션 {i}: {action}")
            print(f"  -> 반복 감지! 경고 메시지 전송")
        else:
            print(f"액션 {i}: {action}")
            print(f"  -> 실행 허용")
            recent_actions.append(action)
            if len(recent_actions) > MAX_RECENT_ACTIONS:
                recent_actions.pop(0)
        print()

if __name__ == "__main__":
    test_prefix_cleaning()
    print("\n")
    test_action_repetition_detection()
    print("\n테스트 완료!")
