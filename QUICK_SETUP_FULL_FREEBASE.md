# 🚀 전체 Freebase DB 빠른 설정 가이드

터미널에서 한 번에 실행하는 방법입니다.

---

## Windows

### PowerShell
```powershell
cd AgentBench
.\setup_full_freebase.bat
```

### CMD
```cmd
cd AgentBench
setup_full_freebase.bat
```

### Git Bash
```bash
cd AgentBench
./setup_full_freebase.bat
```

---

## Linux/Mac

```bash
cd AgentBench
chmod +x setup_full_freebase.sh
./setup_full_freebase.sh
```

---

## 스크립트가 하는 일

1. ✅ **다운로드**: Dropbox에서 virtuoso_db.zip (53GB+) 다운로드
2. ✅ **압축 해제**: virtuoso_db 폴더 생성
3. ✅ **기존 컨테이너 정리**: 기존 Virtuoso 컨테이너 중지 및 제거
4. ✅ **새 컨테이너 시작**: 전체 Freebase DB가 포함된 Virtuoso 컨테이너 시작

---

## 실행 후 확인

### 1. 컨테이너 상태 확인
```bash
docker ps | grep virtuoso-full
```

### 2. DB 연결 테스트
```bash
# Windows (PowerShell/CMD)
docker exec virtuoso-full isql 1111 dba dba exec="SPARQL SELECT COUNT(*) FROM <http://freebase.com> WHERE { ?s ?p ?o };"

# Linux/Mac
docker exec virtuoso-full isql 1111 dba dba exec="SPARQL SELECT COUNT(*) FROM <http://freebase.com> WHERE { ?s ?p ?o };"
```

### 3. 브라우저에서 확인
http://localhost:8890/sparql

---

## 문제 해결

### PowerShell에서 "인식되지 않습니다" 오류
PowerShell에서는 `.\` 접두사를 사용해야 합니다:
```powershell
.\setup_full_freebase.bat
```

### wget이 없음 (Windows)
```powershell
# Chocolatey 설치 후
choco install wget

# 또는 브라우저에서 직접 다운로드
# https://www.dropbox.com/s/q38g0fwx1a3lz8q/virtuoso_db.zip
# 다운로드 후 스크립트를 다시 실행
```

### Docker 메모리 부족
Docker Desktop 설정에서 메모리를 16GB 이상으로 늘리세요.

### 다운로드 실패
브라우저에서 직접 다운로드:
- https://www.dropbox.com/s/q38g0fwx1a3lz8q/virtuoso_db.zip
- 다운로드 후 `virtuoso_db.zip`을 AgentBench 폴더에 배치
- 스크립트를 다시 실행 (압축 해제부터 진행)

---

## 완료 후

설정이 완료되면 `configs/tasks/kg.yaml`의 `sparql_url`이 이미 올바르게 설정되어 있으므로 바로 사용할 수 있습니다!

```yaml
kg-std:
  parameters:
    sparql_url: "http://localhost:8890/sparql"  # ✅ 이미 설정됨
```

이제 모든 test case를 실행할 수 있습니다! 🎉
