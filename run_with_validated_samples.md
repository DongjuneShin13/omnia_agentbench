# 검증된 샘플만 실행하는 방법

## 1. 검증 스크립트 실행 (먼저 실행 필요)

검증된 샘플 리스트를 생성합니다:

```bash
cd AgentBench
python scripts/validate_kg_samples.py
```

**주의**: SPARQLWrapper가 설치되어 있어야 합니다:
```bash
pip install SPARQLWrapper
```

**출력 파일**: `scripts/outputs/validated_samples.json`
- `validated_indices`: 검증 통과한 샘플 인덱스 리스트

## 2. 설정 파일 수정

`configs/tasks/kg.yaml` 파일에 검증된 샘플 파일 경로 추가:

```yaml
kg-std:
  parameters:
    name: "KnowledgeGraph-std"
    data_file: "data/knowledgegraph/std.json"
    sparql_url: "http://localhost:8890/sparql"
    parser_type: "mixed"  # Llama 최적화 파서
    validated_indices_file: "scripts/outputs/validated_samples.json"  # 검증된 샘플 파일
```

## 3. 실행

```bash
# 터미널 1: 태스크 서버
cd AgentBench
python -m src.start_task -a

# 터미널 2: Assigner
cd AgentBench
python -m src.assigner -c configs/assignments/kg_only.yaml
```

## 4. 검증 파일이 없는 경우

`validated_indices_file`을 지정하지 않으면 모든 샘플이 실행됩니다.
