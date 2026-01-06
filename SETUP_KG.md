# 🚀 Knowledge Graph 태스크 - 협력자 설정 가이드

AgentBench의 Knowledge Graph (KG) 태스크를 로컬에서 실행하기 위한 **완전한 설정 가이드**입니다.

---

## 📋 목차

1. [사전 준비](#1-사전-준비)
2. [저장소 클론](#2-저장소-클론)
3. [가상환경 구축](#3-가상환경-구축)
4. [패키지 설치](#4-패키지-설치)
5. [Freebase 데이터 준비](#5-freebase-데이터-준비)
6. [Virtuoso DB 설정 (Docker)](#6-virtuoso-db-설정-docker)
7. [⚠️ 설정 파일 수정 (필수)](#7-️-설정-파일-수정-필수)
8. [실행](#8-실행)
9. [문제 해결](#9-문제-해결)

---

## 1. 사전 준비

### 필수 설치 항목

| 항목 | 버전 | 설치 확인 명령어 |
|------|------|------------------|
| **Python** | 3.9 이상 | `python --version` |
| **Conda** (권장) 또는 pip | - | `conda --version` |
| **Docker** | 최신 | `docker --version` |
| **Git** | 최신 | `git --version` |

### Docker 설치 방법

- **Windows**: [Docker Desktop](https://www.docker.com/products/docker-desktop/) 다운로드 및 설치
- **Mac**: [Docker Desktop](https://www.docker.com/products/docker-desktop/) 다운로드 및 설치
- **Linux**: 
  ```bash
  sudo apt-get update
  sudo apt-get install docker.io
  sudo systemctl start docker
  sudo systemctl enable docker
  ```

---

## 2. 저장소 클론

```bash
git clone https://github.com/DongjuneShin13/omnia_agentbench.git
cd omnia_agentbench
```

---

## 3. 가상환경 구축

### 방법 A: Conda 사용 (권장)

```bash
# 가상환경 생성
conda create -n agentbench python=3.9 -y

# 가상환경 활성화
conda activate agentbench
```

### 방법 B: venv 사용

```bash
# 가상환경 생성
python -m venv venv

# 가상환경 활성화
# Windows (CMD)
venv\Scripts\activate

# Windows (PowerShell)
.\venv\Scripts\Activate.ps1

# Windows (Git Bash)
source venv/Scripts/activate

# Mac/Linux
source venv/bin/activate
```

> 💡 가상환경이 활성화되면 터미널 앞에 `(agentbench)` 또는 `(venv)`가 표시됩니다.

---

## 4. 패키지 설치

```bash
# 가상환경이 활성화된 상태에서 실행
pip install -r requirements.txt
```

### 설치되는 주요 패키지

| 패키지 | 용도 |
|--------|------|
| `transformers` | LLM 관련 유틸리티 |
| `fastapi`, `uvicorn` | 태스크 서버 |
| `SPARQLWrapper` | Virtuoso SPARQL 쿼리 |
| `docker` | Docker 컨테이너 관리 |
| `requests`, `aiohttp` | HTTP 통신 |

---

## 5. Freebase 데이터 준비

### 5.1 데이터 파일 받기

팀원에게 아래 파일을 공유받으세요:

| 파일명 | 크기 | 설명 |
|--------|------|------|
| `freebase_sample_head_1M.csv` | ~25MB | 100만 트리플 (테스트용) |
| `freebase_sample_head_10M.csv` | ~1.3GB | 1000만 트리플 (권장) |

📁 다운로드 받은 파일을 **프로젝트 루트 폴더** (`omnia_agentbench/`)에 배치합니다.

### 5.2 CSV를 NT 형식으로 변환

`make_nt.py` 파일을 열어서 사용할 데이터 파일명을 확인하세요:

```python
# make_nt.py 파일 내용
in_csv = "freebase_sample_head_10M.csv"  # 입력 파일명 (필요시 수정)
out_nt = "freebase_sample_head_10M.nt"   # 출력 파일명
```

변환 실행:
```bash
python make_nt.py
```

✅ 완료 시 출력 예시:
```
wrote: freebase_sample_head_10M.nt
written triples: 9999063
skipped rows: 0
```

---

## 6. Virtuoso DB 설정 (Docker)

### 6.1 데이터 폴더 준비

```bash
# virtuoso_load 폴더 생성
mkdir -p virtuoso_load

# NT 파일 이동
mv freebase_sample_head_10M.nt virtuoso_load/
```

### 6.2 Virtuoso 컨테이너 실행

**Mac/Linux:**
```bash
docker run -d \
  --name virtuoso \
  -p 8890:8890 \
  -p 1111:1111 \
  -e DBA_PASSWORD=dba \
  -v $(pwd)/virtuoso_load:/database \
  openlink/virtuoso-opensource-7
```

**Windows (CMD/PowerShell):**
```powershell
docker run -d --name virtuoso -p 8890:8890 -p 1111:1111 -e DBA_PASSWORD=dba -v %cd%/virtuoso_load:/database openlink/virtuoso-opensource-7
```

**Windows (Git Bash):**
```bash
docker run -d --name virtuoso -p 8890:8890 -p 1111:1111 -e DBA_PASSWORD=dba -v $(pwd)/virtuoso_load:/database openlink/virtuoso-opensource-7
```

### 6.3 데이터 로드

```bash
# NT 파일을 컨테이너 내부로 복사 (Windows의 경우 필요)
docker cp virtuoso_load/freebase_sample_head_10M.nt virtuoso:/database/

# 데이터 로드 등록
docker exec virtuoso isql 1111 dba dba exec="ld_dir('/database', 'freebase_sample_head_10M.nt', 'http://freebase.com');"

# 실제 로드 실행 (약 1-2분 소요)
docker exec virtuoso isql 1111 dba dba exec="rdf_loader_run();"

# 체크포인트 저장
docker exec virtuoso isql 1111 dba dba exec="checkpoint;"
```

### 6.4 로드 확인

```bash
docker exec virtuoso isql 1111 dba dba exec="SPARQL SELECT COUNT(*) FROM <http://freebase.com> WHERE { ?s ?p ?o };"
```

✅ 성공 시 출력 예시 (숫자가 0보다 크면 성공):
```
5819037
```

### 6.5 웹 인터페이스 확인

브라우저에서 접속하여 정상 작동 확인: **http://localhost:8890/sparql**

---

## 7. ⚠️ 설정 파일 수정 (필수)

### 📁 수정할 파일: `configs/agents/http_llm.yaml`

이 파일을 열어서 **2군데**를 반드시 수정해야 합니다:

```yaml
module: src.client.agents.HTTPAgent
parameters:
  name: <% NAME %>
  
  # ============================================
  # ✏️ [수정 1] LLM 서버 URL
  # ============================================
  # 아래 부분을 자신의 LLM 서버 주소로 변경하세요
  url: "<YOUR_LLM_SERVER_URL>/model-inference"
  
  # 👉 예시:
  # url: "http://165.132.80.39:8001/model-inference"
  # ============================================
  
  headers:
    Content-Type: application/json

  body:
    user_id: "demo-user"
    session_id: "working-agent-session"
    model:
      # ============================================
      # ✏️ [수정 2] 사용할 모델명
      # ============================================
      # 아래 부분을 사용할 모델 이름으로 변경하세요
      model: "<YOUR_MODEL_NAME>"
      
      # 👉 사용 가능한 모델 예시:
      # model: "meta-llama/Llama-3.1-8B-Instruct"
      # model: "google/gemma-3-27b-it"
      # ============================================
      use_model_server: true
    invoke_kwargs:
      temperature: 0.1
      max_new_tokens: 256

  prompter:
    name: prompt_string

  return_format: "{response[completion]}"
```

### 📝 수정 요약 표

| 항목 | 현재 값 (Placeholder) | 변경 예시 |
|------|----------------------|-----------|
| **LLM 서버 URL** | `<YOUR_LLM_SERVER_URL>` | `http://165.132.80.39:8001` |
| **모델명** | `<YOUR_MODEL_NAME>` | `meta-llama/Llama-3.1-8B-Instruct` 또는 `google/gemma-3-27b-it` |

> 💡 **LLM 서버 URL과 사용 가능한 모델명은 팀원(서버 관리자)에게 문의하세요!**

---

## 8. 실행

### 8.1 태스크 서버 시작 (터미널 1)

```bash
# 가상환경 활성화 확인
conda activate agentbench  # 또는 source venv/bin/activate

# 태스크 서버 시작
python -m src.start_task -a
```

⏳ **"... 200 OK" 메시지가 나올 때까지 약 1분 정도 기다리세요**

### 8.2 Assigner 실행 (터미널 2)

**새 터미널 창을 열고** 실행합니다:

```bash
# 프로젝트 폴더로 이동
cd omnia_agentbench

# 가상환경 활성화
conda activate agentbench  # 또는 source venv/bin/activate

# KG 태스크 실행
python -m src.assigner -c configs/assignments/kg_only.yaml
```

### 8.3 결과 확인

실행 결과는 `outputs/` 폴더에 타임스탬프별로 저장됩니다:

```
outputs/
└── 2026-01-07-12-34-56/
    ├── config.yaml          # 실행 설정
    └── http_llm/
        └── kg-std/
            ├── runs.jsonl    # 상세 실행 로그
            ├── overall.json  # 전체 성능 지표 (F1, EM 등)
            └── error.jsonl   # 에러 로그 (있을 경우)
```

---

## 9. 문제 해결

### ❌ HTTP 500 Internal Server Error

**원인**: LLM 서버 연결 문제

**해결 방법**:
1. `configs/agents/http_llm.yaml`에서 URL이 올바른지 확인
2. 모델명이 정확한지 확인
3. 서버 관리자에게 서버 상태 문의

### ❌ Connection Refused (localhost:5000)

**원인**: 태스크 서버가 실행되지 않음

**해결 방법**:
```bash
# 터미널 1에서 태스크 서버 실행
python -m src.start_task -a
```

### ❌ Virtuoso 연결 오류

**원인**: Docker 컨테이너가 실행되지 않음

**해결 방법**:
```bash
# 컨테이너 상태 확인
docker ps

# 컨테이너가 목록에 없으면 시작
docker start virtuoso

# 그래도 안 되면 컨테이너 재생성 (6.2 단계부터 다시)
```

### ❌ SPARQL 쿼리 결과가 비어있음

**원인**: Freebase 데이터가 로드되지 않음

**해결 방법**:
```bash
# 데이터 로드 상태 확인
docker exec virtuoso isql 1111 dba dba exec="SPARQL SELECT COUNT(*) FROM <http://freebase.com> WHERE { ?s ?p ?o };"

# 결과가 0이면 데이터 다시 로드
docker exec virtuoso isql 1111 dba dba exec="ld_dir('/database', 'freebase_sample_head_10M.nt', 'http://freebase.com');"
docker exec virtuoso isql 1111 dba dba exec="rdf_loader_run();"
docker exec virtuoso isql 1111 dba dba exec="checkpoint;"
```

### ❌ Python 패키지 설치 오류

**해결 방법**:
```bash
pip install --upgrade pip
pip install -r requirements.txt --force-reinstall
```

### ❌ Docker 권한 오류 (Linux)

**해결 방법**:
```bash
sudo usermod -aG docker $USER
# 로그아웃 후 다시 로그인
```

---

## 📞 문의

문제가 해결되지 않으면 팀원에게 문의하세요!

| 문의 사항 | 담당 |
|----------|------|
| LLM 서버 관련 | 서버 관리자 |
| 데이터 파일 공유 | 데이터 담당자 |
| 코드 관련 | GitHub Issues |

---

## 📝 빠른 참조 (전체 명령어 요약)

```bash
# 1. 저장소 클론
git clone https://github.com/DongjuneShin13/omnia_agentbench.git
cd omnia_agentbench

# 2. 가상환경 생성 및 활성화
conda create -n agentbench python=3.9 -y
conda activate agentbench

# 3. 패키지 설치
pip install -r requirements.txt

# 4. 데이터 변환 (CSV 파일이 있어야 함)
python make_nt.py

# 5. 데이터 폴더 준비
mkdir -p virtuoso_load
mv freebase_sample_head_10M.nt virtuoso_load/

# 6. Virtuoso Docker 실행
docker run -d --name virtuoso -p 8890:8890 -p 1111:1111 -e DBA_PASSWORD=dba -v $(pwd)/virtuoso_load:/database openlink/virtuoso-opensource-7

# 7. 데이터 로드
docker cp virtuoso_load/freebase_sample_head_10M.nt virtuoso:/database/
docker exec virtuoso isql 1111 dba dba exec="ld_dir('/database', 'freebase_sample_head_10M.nt', 'http://freebase.com');"
docker exec virtuoso isql 1111 dba dba exec="rdf_loader_run();"
docker exec virtuoso isql 1111 dba dba exec="checkpoint;"

# 8. 설정 파일 수정 (직접 편집 필요!)
# configs/agents/http_llm.yaml 에서 url과 model 수정

# 9. 실행 (터미널 2개 필요)
python -m src.start_task -a                                    # 터미널 1
python -m src.assigner -c configs/assignments/kg_only.yaml     # 터미널 2
```

---

**🎉 설정이 완료되면 KG 태스크를 실행할 준비가 된 것입니다!**
