# 파서를 사용한 Assigner 실행 가이드 (Git 저장소 기준)

## 📍 전제 조건

- Git 저장소 루트에서 실행 (`AgentBench/` 폴더)
- Python 가상환경 활성화 (필요시)
- 태스크 서버 실행 중 (터미널 1)
- SPARQL 서버 실행 중 (`http://localhost:8890/sparql`)
- LLM 서버 실행 중 (설정 파일에서 확인)

---

## 1. 설정 파일 확인 및 수정

### 1.1 Task 설정 파일 수정

`configs/tasks/kg.yaml` 파일에 `parser_type` 파라미터가 추가되어 있는지 확인:

```yaml
kg-std:
  parameters:
    name: "KnowledgeGraph-std"
    data_file: "data/knowledgegraph/std.json"
    sparql_url: "http://localhost:8890/sparql"
    parser_type: "mixed"  # ← 파서 타입 (이미 추가됨)
```

### 1.2 파서 타입 옵션

- `"mixed"`: MixedFormatParser (기본값, Llama용 - 접두사 처리 지원)
- `"action_colon"`: ActionColonParser (GPT, Gemma용 - 깔끔한 형식)
- `"numbered_list"`: NumberedListParser (번호 목록 형식용)

---

## 2. 실행 방법

### 2.1 태스크 서버 시작 (터미널 1)

**Git 저장소 루트에서 실행:**

```bash
# Git 저장소 루트로 이동
cd AgentBench

# 가상환경 활성화 (필요시)
# conda activate agentbench
# 또는
# source venv/bin/activate

# 태스크 서버 시작
python -m src.start_task -a
```

⏳ **"... 200 OK" 메시지가 나올 때까지 약 1분 정도 기다리세요**

### 2.2 Assigner 실행 (터미널 2)

**새 터미널 창을 열고 Git 저장소 루트에서 실행:**

```bash
# Git 저장소 루트로 이동
cd AgentBench

# 가상환경 활성화 (필요시)
# conda activate agentbench
# 또는
# source venv/bin/activate

# Assigner 실행
python -m src.assigner -c configs/assignments/kg_only.yaml
```

### 2.3 자동 재시도 옵션

실패한 샘플을 자동으로 재시도하려면:

```bash
python -m src.assigner -c configs/assignments/kg_only.yaml --auto-retry
```

---

## 3. 모델별 파서 설정

### 3.1 Llama 모델용 (MixedFormatParser)

`configs/tasks/kg.yaml`:
```yaml
kg-std:
  parameters:
    parser_type: "mixed"  # 접두사("AGENT:", "USER:") 처리 지원
```

### 3.2 Gemma 모델용 (ActionColonParser)

`configs/tasks/kg.yaml`:
```yaml
kg-std:
  parameters:
    parser_type: "action_colon"  # 깔끔한 형식
```

### 3.3 GPT 모델용 (ActionColonParser)

`configs/tasks/kg.yaml`:
```yaml
kg-std:
  parameters:
    parser_type: "action_colon"  # 깔끔한 형식
```

---

## 4. 전체 실행 흐름

### 4.1 터미널 1: 태스크 서버

```bash
cd AgentBench
python -m src.start_task -a
```

**출력 예시:**
```
Starting task controller...
Task controller started on http://localhost:5000
Starting task workers...
Task worker kg-std-1 started on http://localhost:5001
...
```

### 4.2 터미널 2: Assigner

```bash
cd AgentBench
python -m src.assigner -c configs/assignments/kg_only.yaml
```

**출력 예시:**
```
Creating kg-std client...
Starting evaluation...
Progress: [████████████████████] 100%
```

---

## 5. 결과 확인

실행 결과는 `outputs/` 폴더에 타임스탬프별로 저장됩니다:

```
AgentBench/
└── outputs/
    └── 2026-01-09-12-34-56/          # 타임스탬프
        ├── config.yaml                # 실행 설정
        └── http_llm/
            └── kg-std/
                ├── runs.jsonl         # 각 샘플별 상세 결과
                ├── overall.json       # 전체 통계
                └── error.jsonl        # 에러 로그 (있는 경우)
```

### 5.1 결과 확인 명령어

```bash
# 최신 결과 폴더 찾기
ls -t outputs/ | head -1

# overall.json 확인
cat outputs/$(ls -t outputs/ | head -1)/http_llm/kg-std/overall.json

# runs.jsonl 샘플 확인
head -1 outputs/$(ls -t outputs/ | head -1)/http_llm/kg-std/runs.jsonl | python -m json.tool
```

---

## 6. 빠른 실행 명령어 요약

### Git 저장소 루트 기준

```bash
# 터미널 1: 태스크 서버
cd AgentBench && python -m src.start_task -a

# 터미널 2: Assigner
cd AgentBench && python -m src.assigner -c configs/assignments/kg_only.yaml
```

---

## 7. 주의사항

### 7.1 필수 실행 순서

1. ✅ **태스크 서버 먼저 실행** (`src.start_task`)
2. ✅ **그 다음 Assigner 실행** (`src.assigner`)

### 7.2 필수 서버 확인

- ✅ **SPARQL 서버**: `http://localhost:8890/sparql` (Virtuoso)
- ✅ **LLM 서버**: `configs/agents/http_llm.yaml`에서 설정 확인

### 7.3 경로 주의

- 모든 명령어는 **Git 저장소 루트(`AgentBench/`)**에서 실행
- 상대 경로 사용: `configs/assignments/kg_only.yaml`
- 절대 경로 사용 시 문제 발생 가능

---

## 8. 문제 해결

### 8.1 "Module not found" 오류

```bash
# 가상환경 확인
which python
# 또는
conda info --envs

# 가상환경 활성화
conda activate agentbench
# 또는
source venv/bin/activate
```

### 8.2 "Connection refused" 오류

- 태스크 서버가 실행 중인지 확인
- 포트 충돌 확인: `netstat -an | grep 5000`

### 8.3 파서가 작동하지 않는 경우

- `configs/tasks/kg.yaml`에 `parser_type`이 있는지 확인
- 기본값은 `"mixed"`이므로 생략 가능하지만 명시 권장

---

## 9. Git 저장소 구조 참고

```
AgentBench/                    # ← Git 저장소 루트 (여기서 실행)
├── configs/
│   ├── assignments/
│   │   └── kg_only.yaml      # ← Assigner 설정
│   └── tasks/
│       └── kg.yaml           # ← Task 설정 (parser_type 포함)
├── src/
│   ├── assigner.py           # ← Assigner 모듈
│   ├── start_task.py         # ← 태스크 서버 모듈
│   └── server/
│       └── tasks/
│           └── knowledgegraph/
│               ├── task.py   # ← KnowledgeGraph Task
│               └── parsers.py # ← 파서 모듈
└── outputs/                   # ← 결과 저장 폴더
```

---

## 10. 추가 옵션

### 10.1 특정 샘플만 실행

현재는 전체 샘플 실행. 특정 샘플만 실행하려면 코드 수정 필요.

### 10.2 디버그 모드

```bash
# Python 디버그 모드
python -m pdb -m src.assigner -c configs/assignments/kg_only.yaml
```

---

**✅ 이제 Git 저장소 루트에서 파서를 사용한 Assigner를 실행할 준비가 완료되었습니다!**
