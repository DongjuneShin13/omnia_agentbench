# 🚀 전체 Freebase DB 설정 가이드

AgentBench의 Knowledge Graph 태스크를 위해 **전체 Freebase DB**를 설정하는 가이드입니다.

---

## 📋 목차

1. [사전 준비](#1-사전-준비)
2. [Freebase 데이터 다운로드](#2-freebase-데이터-다운로드)
3. [Virtuoso DB 설정](#3-virtuoso-db-설정)
4. [데이터 로드](#4-데이터-로드)
5. [설정 파일 업데이트](#5-설정-파일-업데이트)
6. [검증](#6-검증)

---

## 1. 사전 준비

### 필수 요구사항

- **디스크 공간**: 최소 500GB 이상 (전체 Freebase DB는 매우 큼)
- **메모리**: 최소 16GB RAM 권장
- **Docker**: 설치되어 있어야 함
- **인터넷 연결**: 안정적인 연결 필요 (대용량 다운로드)

### Docker 확인

```bash
docker --version
docker ps
```

---

## 2. Freebase 데이터 다운로드

### 2.1 가장 쉬운 방법: 이미 처리된 Virtuoso DB 다운로드 (권장)

freebase-setup에서 제공하는 **이미 처리된 Virtuoso DB 파일**을 다운로드하는 것이 가장 쉽습니다.

**⚠️ 주의: 53GB+ 디스크 공간 필요**

**옵션 1: 스크립트 사용 (Linux/Mac)**
```bash
chmod +x download_full_freebase.sh
./download_full_freebase.sh
```

**옵션 2: 스크립트 사용 (Windows)**
```cmd
download_full_freebase.bat
```

**옵션 3: 직접 다운로드**
- **Dropbox**: https://www.dropbox.com/s/q38g0fwx1a3lz8q/virtuoso_db.zip
- **OneDrive**: https://buckeyemailosu-my.sharepoint.com/:u:/g/personal/su_809_osu_edu/Ed0SY7sAS_ZGqNTovDYhVCcBxEmZfhL3B-chAiuoZCrpVg?e=vpHUei

다운로드 후 압축 해제:
```bash
unzip virtuoso_db.zip  # Linux/Mac
# 또는 Windows에서 압축 해제
```

### 2.2 원본 데이터 다운로드 (고급)

원본 Freebase 데이터를 직접 처리하려면:

1. **원본 데이터 다운로드**: [Freebase Data Dumps](https://developers.google.com/freebase)
2. **형식 수정**: `freebase_setup_temp/fix_freebase_literal_format.py` 사용
3. **Virtuoso에 로드**: 아래 4단계 참고

---

## 3. Virtuoso DB 설정

### 3.1 방법 A: 이미 처리된 DB 파일 사용 (권장)

다운로드한 `virtuoso_db` 폴더를 사용합니다.

**기존 Virtuoso 컨테이너 중지 (있는 경우)**
```bash
docker stop virtuoso virtuoso-full 2>/dev/null || true
docker rm virtuoso virtuoso-full 2>/dev/null || true
```

**Virtuoso 컨테이너 생성 (이미 처리된 DB 사용)**

**Mac/Linux:**
```bash
docker run -d \
  --name virtuoso-full \
  -p 8890:8890 \
  -p 1111:1111 \
  -e DBA_PASSWORD=dba \
  -e SPARQL_UPDATE=true \
  -e DEFAULT_GRAPH=http://freebase.com \
  -v $(pwd)/virtuoso_db:/database \
  --shm-size=4g \
  --memory=16g \
  openlink/virtuoso-opensource-7
```

**Windows (Git Bash):**
```bash
docker run -d \
  --name virtuoso-full \
  -p 8890:8890 \
  -p 1111:1111 \
  -e DBA_PASSWORD=dba \
  -e SPARQL_UPDATE=true \
  -e DEFAULT_GRAPH=http://freebase.com \
  -v $(pwd)/virtuoso_db:/database \
  --shm-size=4g \
  --memory=16g \
  openlink/virtuoso-opensource-7
```

**Windows (CMD/PowerShell):**
```powershell
docker run -d --name virtuoso-full -p 8890:8890 -p 1111:1111 -e DBA_PASSWORD=dba -e SPARQL_UPDATE=true -e DEFAULT_GRAPH=http://freebase.com -v %cd%/virtuoso_db:/database --shm-size=4g --memory=16g openlink/virtuoso-opensource-7
```

**⚠️ 중요**: `virtuoso_db` 폴더에는 이미 처리된 DB 파일이 있어야 합니다. 다운로드한 zip 파일을 압축 해제하면 이 폴더가 생성됩니다.

### 3.2 방법 B: 원본 데이터에서 직접 로드

원본 Freebase 데이터를 직접 로드하려면:

**Mac/Linux:**
```bash
docker run -d \
  --name virtuoso-full \
  -p 8890:8890 \
  -p 1111:1111 \
  -e DBA_PASSWORD=dba \
  -e SPARQL_UPDATE=true \
  -e DEFAULT_GRAPH=http://freebase.com \
  -v $(pwd)/freebase_full:/database \
  -v $(pwd)/virtuoso_db_full:/var/lib/virtuoso/db \
  --shm-size=4g \
  --memory=16g \
  openlink/virtuoso-opensource-7
```

**Windows (Git Bash):**
```bash
docker run -d \
  --name virtuoso-full \
  -p 8890:8890 \
  -p 1111:1111 \
  -e DBA_PASSWORD=dba \
  -e SPARQL_UPDATE=true \
  -e DEFAULT_GRAPH=http://freebase.com \
  -v $(pwd)/freebase_full:/database \
  -v $(pwd)/virtuoso_db_full:/var/lib/virtuoso/db \
  --shm-size=4g \
  --memory=16g \
  openlink/virtuoso-opensource-7
```

---

## 4. 데이터 로드

### 4.1 방법 A: 이미 처리된 DB 사용 (권장)

이미 처리된 `virtuoso_db` 폴더를 사용하는 경우, **추가 로드 작업이 필요 없습니다!**

컨테이너가 시작되면 자동으로 DB를 인식합니다. 몇 분 기다린 후 연결을 테스트하세요.

### 4.2 방법 B: 원본 데이터에서 직접 로드

원본 Freebase 데이터를 직접 로드하려면:

**4.2.1 데이터 파일 준비**

```bash
# freebase_full 폴더에 데이터 배치
mkdir -p freebase_full
cd freebase_full
# 여기에 .nt 파일들을 배치
```

**4.2.2 데이터 로드 등록**

```bash
# 데이터 로드 등록
docker exec virtuoso-full isql 1111 dba dba exec="ld_dir('/database', '*.nt', 'http://freebase.com');"
```

**4.2.3 실제 로드 실행**

**⚠️ 주의: 전체 Freebase DB 로드는 매우 오래 걸립니다 (수 시간 ~ 수십 시간)**

```bash
# 로드 시작
docker exec virtuoso-full isql 1111 dba dba exec="rdf_loader_run();"

# 진행 상황 확인 (다른 터미널에서)
docker exec virtuoso-full isql 1111 dba dba exec="SELECT COUNT(*) FROM DB.DBA.LOAD_LIST WHERE ll_state = 0;"
```

**4.2.4 체크포인트 저장**

로드가 완료되면:

```bash
docker exec virtuoso-full isql 1111 dba dba exec="checkpoint;"
```

---

## 5. 설정 파일 업데이트

### 5.1 SPARQL URL 확인

`configs/tasks/kg.yaml` 파일이 이미 `http://localhost:8890/sparql`로 설정되어 있으면 변경할 필요 없습니다.

확인:
```yaml
kg-std:
  parameters:
    sparql_url: "http://localhost:8890/sparql"  # 이미 올바르게 설정됨
```

---

## 6. 검증

### 6.1 연결 테스트

```bash
curl http://localhost:8890/sparql
```

### 6.2 데이터 확인

```bash
# 전체 트리플 수 확인
docker exec virtuoso-full isql 1111 dba dba exec="SPARQL SELECT COUNT(*) FROM <http://freebase.com> WHERE { ?s ?p ?o };"
```

**예상 결과**: 수억 ~ 수십억 개의 트리플

### 6.3 샘플 쿼리 테스트

```bash
# 특정 entity 확인 (예: Barack Obama)
docker exec virtuoso-full isql 1111 dba dba exec="SPARQL PREFIX : <http://rdf.freebase.com/ns/> SELECT COUNT(*) WHERE { :m.02mjmr ?p ?o };"
```

### 6.4 Test Case 검증

```bash
cd AgentBench
python scripts/filter_kg_samples.py
```

이제 test case의 entity들이 DB에 있는지 확인할 수 있습니다.

---

## ⚠️ 주의사항

1. **디스크 공간**: 전체 Freebase DB는 수백 GB ~ 수 TB에 달할 수 있습니다.
2. **로드 시간**: 데이터 로드는 매우 오래 걸립니다 (수 시간 ~ 수십 시간).
3. **메모리**: Virtuoso는 많은 메모리를 사용합니다. 충분한 RAM이 필요합니다.
4. **백업**: 로드가 완료되면 데이터베이스를 백업하는 것을 권장합니다.

---

## 🔧 문제 해결

### 로드가 너무 느림

- Virtuoso 설정 파일에서 메모리 제한을 늘려보세요.
- 디스크 I/O 성능을 확인하세요 (SSD 권장).

### 메모리 부족

- Docker의 메모리 제한을 늘리세요 (`--memory=16g` 등).
- Virtuoso의 버퍼 크기를 조정하세요.

### 연결 오류

- 컨테이너가 실행 중인지 확인: `docker ps`
- 포트가 올바르게 매핑되었는지 확인: `docker port virtuoso-full`

---

## 📝 빠른 참조

```bash
# 1. 데이터 다운로드 (수동)
# freebase_full 폴더에 Freebase 데이터 배치

# 2. Virtuoso 컨테이너 실행
docker run -d --name virtuoso-full -p 8890:8890 -p 1111:1111 \
  -e DBA_PASSWORD=dba -e SPARQL_UPDATE=true \
  -v $(pwd)/freebase_full:/database \
  --shm-size=2g --memory=8g \
  openlink/virtuoso-opensource-7

# 3. 데이터 로드
docker exec virtuoso-full isql 1111 dba dba exec="ld_dir('/database', '*.nt', 'http://freebase.com');"
docker exec virtuoso-full isql 1111 dba dba exec="rdf_loader_run();"

# 4. 검증
docker exec virtuoso-full isql 1111 dba dba exec="SPARQL SELECT COUNT(*) FROM <http://freebase.com> WHERE { ?s ?p ?o };"
```

---

**🎉 전체 Freebase DB 설정이 완료되면 모든 test case를 실행할 수 있습니다!**
