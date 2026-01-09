# 빠른 실행 가이드 (Llama + 검증된 샘플)

## 현재 설정

- **파서**: `mixed` (Llama 최적화, 접두사 처리 지원)
- **모델**: `google/gemma-3-27b-it` (http_llm.yaml에서 확인)
- **검증된 샘플만 실행**: 설정 가능

## 실행 순서

### 1. 검증 스크립트 실행 (선택사항)

검증된 샘플만 실행하려면 먼저 검증 스크립트를 실행:

```bash
cd AgentBench

# SPARQLWrapper 설치 (필요시)
pip install SPARQLWrapper

# 검증 스크립트 실행
python scripts/validate_kg_samples.py
```

**출력**: `scripts/outputs/validated_samples.json`

**주의**: SPARQL 서버(`http://localhost:8890/sparql`)가 실행 중이어야 합니다.

### 2. 설정 파일 확인

`configs/tasks/kg.yaml`:
```yaml
kg-std:
  parameters:
    parser_type: "mixed"  # Llama 최적화 파서
    # validated_indices_file: "scripts/outputs/validated_samples.json"  # 검증된 샘플만 실행하려면 주석 해제
```

### 3. 실행

```bash
# 터미널 1: 태스크 서버
cd AgentBench
python -m src.start_task -a

# 터미널 2: Assigner
cd AgentBench
python -m src.assigner -c configs/assignments/kg_only.yaml
```

## 검증 스크립트 없이 실행

검증 스크립트를 실행하지 않으면 모든 샘플이 실행됩니다 (기존 동작).
