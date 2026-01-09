# 파서 및 액션 반복 개선 사항

## 개선 내용

### 1. 접두사 중복 제거 개선

**문제점:**
- Llama 모델이 "AGENT: AGENT:" 또는 "AGENT: AGENT: AGENT:" 같은 중복 접두사를 생성
- 기존 `clean_content` 메서드가 한 번만 처리하여 완전히 제거되지 않음

**해결 방법:**
- 재귀적으로 모든 중복 접두사를 제거하도록 개선
- `parsers.py`의 `clean_content` 메서드 수정

```python
# 개선 전: 한 번만 처리
line = re.sub(r'^(AGENT|USER):\s*(AGENT|USER):\s*', r'\1: ', line, flags=re.IGNORECASE)

# 개선 후: 재귀적으로 모든 중복 제거
prev_line = ""
while prev_line != line:
    prev_line = line
    line = re.sub(r'^(AGENT|USER):\s*(AGENT|USER):\s*', r'\1: ', line, flags=re.IGNORECASE)
    line = re.sub(r'^(AGENT|USER):\s*', '', line, flags=re.IGNORECASE)
```

**테스트 결과:**
- "AGENT: AGENT:" → 정상 파싱 ✅
- "AGENT: AGENT: AGENT:" → 정상 파싱 ✅
- "USER: AGENT:" → 정상 파싱 ✅

### 2. 액션 반복 방지 로직 추가

**문제점:**
- 동일한 액션을 여러 번 실행하여 비효율적
- 예: `get_neighbors(New York metropolitan area, sports.sports_team_location.teams)`가 3번 실행됨

**해결 방법:**
- 최근 5개 액션을 히스토리로 추적
- 동일한 액션이 반복되면 경고 메시지 전송 및 실행 차단
- `task.py`의 `start_sample` 메서드에 로직 추가

```python
# 액션 반복 방지를 위한 최근 액션 히스토리
recent_actions = []
MAX_RECENT_ACTIONS = 5

# 액션 실행 전 반복 체크
is_repeated = action_signature in recent_actions
if is_repeated:
    execution_message = f"Warning: You just executed {action_signature} again. This action was already executed recently. Please try a different approach or check if you need to use a different variable or relation."
    session.inject({"role": "user", "content": execution_message})
    continue  # 반복된 액션은 실행하지 않음
```

**동작 방식:**
1. 액션 실행 전에 최근 5개 액션 히스토리와 비교
2. 동일한 액션이 발견되면 경고 메시지 전송
3. 반복된 액션은 실행하지 않고 다음 라운드로 진행
4. 새로운 액션이 실행되면 히스토리에 추가 (최대 5개 유지)

**테스트 결과:**
- 첫 번째 액션: 실행 허용 ✅
- 반복된 액션: 감지 및 차단 ✅

## 사용 방법

기존과 동일하게 사용하면 자동으로 개선 사항이 적용됩니다:

```bash
# 태스크 서버 실행
python -m src.start_task -a

# Assigner 실행
python -m src.assigner -c configs/assignments/kg_only.yaml
```

## 테스트

개선 사항 테스트:

```bash
python test_parser_improvements.py
```

## 기대 효과

1. **파싱 정확도 향상**: 중복 접두사가 있어도 정상적으로 액션 파싱
2. **효율성 향상**: 불필요한 액션 반복 방지로 라운드 절약
3. **에이전트 성능 향상**: 반복 경고로 더 나은 전략 수립 유도

## 참고 사항

- 액션 반복 방지는 최근 5개 액션만 추적합니다
- 동일한 액션이라도 다른 변수나 인자를 사용하면 다른 액션으로 간주됩니다
- 예: `get_neighbors(#0, relation)`과 `get_neighbors(#1, relation)`은 다른 액션입니다
