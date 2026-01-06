# Knowledge Graph Task - Local Setup Guide

이 문서는 AgentBench의 Knowledge Graph (KG) 태스크를 로컬에서 실행하기 위한 설정 가이드입니다.

## 📋 Prerequisites

- Python 3.9+
- Docker
- Git

## 🚀 Quick Start

### 1. Clone & Install Dependencies

```bash
git clone <YOUR_REPO_URL>
cd AgentBench
pip install -r requirements.txt
```

### 2. Download Freebase Data

Freebase 데이터 파일을 다운로드하여 프로젝트 루트에 배치합니다:

| 파일명 | 설명 | 공유 방법 |
|--------|------|-----------|
| `freebase_sample_head_1M.csv` | 100만 트리플 (약 25MB) | Notion/Google Drive |
| `freebase_sample_head_10M.csv` | 1000만 트리플 (약 1.3GB) | Google Drive |

### 3. Convert CSV to NT Format

```bash
# make_nt.py의 파일명을 수정하고 실행
python make_nt.py
```

`make_nt.py` 파일에서 입력/출력 파일명 수정:
```python
in_csv = "freebase_sample_head_10M.csv"  # 또는 1M
out_nt = "freebase_sample_head_10M.nt"
```

### 4. Setup Virtuoso DB (Docker)

```bash
# Virtuoso 컨테이너 실행
docker run -d \
  --name virtuoso \
  -p 8890:8890 \
  -p 1111:1111 \
  -v $(pwd)/virtuoso_load:/database \
  openlink/virtuoso-opensource-7

# NT 파일을 컨테이너로 복사
docker cp freebase_sample_head_10M.nt virtuoso:/database/

# 데이터 로드
docker exec virtuoso isql 1111 dba dba exec="ld_dir('/database', 'freebase_sample_head_10M.nt', 'http://freebase.com');"
docker exec virtuoso isql 1111 dba dba exec="rdf_loader_run();"
docker exec virtuoso isql 1111 dba dba exec="checkpoint;"

# 로드 확인
docker exec virtuoso isql 1111 dba dba exec="SPARQL SELECT COUNT(*) FROM <http://freebase.com> WHERE { ?s ?p ?o };"
```

### 5. Configure LLM Server

`configs/agents/http_llm.yaml` 파일을 수정합니다:

```yaml
parameters:
  # ⚠️ 자신의 LLM 서버 URL로 변경
  url: "<YOUR_LLM_SERVER_URL>/model-inference"
  
  body:
    model:
      # ⚠️ 사용할 모델명으로 변경
      model: "<YOUR_MODEL_NAME>"
```

#### 사용 가능한 모델 예시:
- `meta-llama/Llama-3.1-8B-Instruct`
- `google/gemma-3-27b-it`

### 6. Run the Task

```bash
# 태스크 서버 시작 (터미널 1)
python -m src.start_task -a

# Assigner 실행 (터미널 2)
python -m src.assigner -c configs/assignments/kg_only.yaml
```

## 📁 Project Structure

```
AgentBench/
├── configs/
│   ├── agents/
│   │   └── http_llm.yaml          # ⚠️ LLM 서버 설정 (수정 필요)
│   ├── assignments/
│   │   └── kg_only.yaml           # KG 태스크 전용 설정
│   └── tasks/
│       └── kg.yaml                # Virtuoso SPARQL 엔드포인트 설정
├── data/
│   └── knowledgegraph/
│       ├── dev.json               # 개발용 데이터셋
│       └── std.json               # 표준 테스트 데이터셋
├── make_nt.py                     # CSV → NT 변환 스크립트
├── outputs/                       # 실행 결과 (gitignore)
└── virtuoso_load/                 # Virtuoso 데이터 폴더 (gitignore)
```

## ⚙️ Configuration Reference

### http_llm.yaml

| 항목 | 설명 | 예시 |
|------|------|------|
| `url` | LLM 서버 엔드포인트 | `http://YOUR_SERVER:8001/model-inference` |
| `model.model` | 모델 이름 | `meta-llama/Llama-3.1-8B-Instruct` |
| `temperature` | 생성 다양성 (0~1) | `0.1` |
| `max_new_tokens` | 최대 생성 토큰 수 | `256` |

### kg.yaml

| 항목 | 설명 | 기본값 |
|------|------|--------|
| `sparql_url` | Virtuoso SPARQL 엔드포인트 | `http://localhost:8890/sparql` |
| `round` | 최대 액션 횟수 | `15` |

## 🔧 Troubleshooting

### HTTP 500 Error
- LLM 서버 상태 확인
- 모델 이름이 올바른지 확인
- 서버 관리자에게 문의

### Virtuoso Connection Error
- Docker 컨테이너 실행 확인: `docker ps`
- 포트 8890이 열려있는지 확인

### Empty Query Results
- Freebase 데이터가 제대로 로드되었는지 확인
- 더 큰 데이터셋(10M) 사용 권장

## 👥 Contributors

- [Your Name]

## 📝 Notes

- Freebase 데이터 파일은 용량이 크므로 Git에 포함되지 않습니다
- 데이터 파일은 별도로 공유받아 사용하세요
