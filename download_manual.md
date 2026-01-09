# 수동 다운로드 가이드

wget이나 curl이 없는 경우 브라우저에서 직접 다운로드하는 방법입니다.

## 1. 다운로드

브라우저에서 다음 링크를 열어서 다운로드하세요:

**Dropbox 링크:**
https://www.dropbox.com/s/q38g0fwx1a3lz8q/virtuoso_db.zip

**OneDrive 링크 (대안):**
https://buckeyemailosu-my.sharepoint.com/:u:/g/personal/su_809_osu_edu/Ed0SY7sAS_ZGqNTovDYhVCcBxEmZfhL3B-chAiuoZCrpVg?e=vpHUei

⚠️ **주의**: 파일 크기가 53GB+ 이므로 다운로드에 시간이 오래 걸립니다.

## 2. 파일 배치

다운로드한 `virtuoso_db.zip` 파일을 다음 위치에 배치하세요:

```
AgentBench/virtuoso_db.zip
```

## 3. 압축 해제

### Windows (PowerShell)
```powershell
cd AgentBench
Expand-Archive -Path virtuoso_db.zip -DestinationPath . -Force
```

### Windows (CMD)
```cmd
cd AgentBench
powershell -command "Expand-Archive -Path virtuoso_db.zip -DestinationPath . -Force"
```

### Git Bash / Linux / Mac
```bash
cd AgentBench
unzip virtuoso_db.zip
```

## 4. Docker 컨테이너 시작

압축 해제가 완료되면 (virtuoso_db 폴더가 생성됨):

### Windows (PowerShell/CMD)
```cmd
cd AgentBench
docker stop virtuoso virtuoso-full 2>nul
docker rm virtuoso virtuoso-full 2>nul
docker run -d --name virtuoso-full -p 8890:8890 -p 1111:1111 -e DBA_PASSWORD=dba -e SPARQL_UPDATE=true -e DEFAULT_GRAPH=http://freebase.com -v "%cd%/virtuoso_db:/database" --shm-size=4g --memory=16g openlink/virtuoso-opensource-7
```

### Git Bash / Linux / Mac
```bash
cd AgentBench
docker stop virtuoso virtuoso-full 2>/dev/null || true
docker rm virtuoso virtuoso-full 2>/dev/null || true
docker run -d --name virtuoso-full -p 8890:8890 -p 1111:1111 -e DBA_PASSWORD=dba -e SPARQL_UPDATE=true -e DEFAULT_GRAPH=http://freebase.com -v "$(pwd)/virtuoso_db:/database" --shm-size=4g --memory=16g openlink/virtuoso-opensource-7
```

## 5. 확인

1-2분 후 다음 명령어로 확인:

```bash
docker exec virtuoso-full isql 1111 dba dba exec="SPARQL SELECT COUNT(*) FROM <http://freebase.com> WHERE { ?s ?p ?o };"
```

또는 브라우저에서:
http://localhost:8890/sparql
