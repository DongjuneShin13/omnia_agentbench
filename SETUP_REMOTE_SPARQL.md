# 🌐 원격 SPARQL 서버 설정 가이드

전체 Freebase DB를 서버에 업로드하고 SPARQL URL을 발급받는 방법입니다.

---

## 1. 서버에 Virtuoso DB 업로드

### 1.1 전체 Freebase DB 준비

로컬에서 전체 Freebase DB를 준비합니다:
- `virtuoso_db.zip` 파일 (53GB+)
- 또는 `virtuoso_db` 폴더 전체

### 1.2 서버에 업로드

**방법 1: SCP 사용 (Linux/Mac)**
```bash
# virtuoso_db.zip 업로드
scp virtuoso_db.zip user@server:/path/to/destination/

# 또는 virtuoso_db 폴더 전체 업로드
scp -r virtuoso_db user@server:/path/to/destination/
```

**방법 2: SFTP 사용**
```bash
sftp user@server
put virtuoso_db.zip /path/to/destination/
```

**방법 3: rsync 사용 (대용량 파일 권장)**
```bash
rsync -avz --progress virtuoso_db.zip user@server:/path/to/destination/
```

**방법 4: 클라우드 스토리지 사용**
- Google Drive, Dropbox, AWS S3 등에 업로드
- 서버에서 다운로드

---

## 2. 서버에서 Virtuoso 설정

### 2.1 서버에 접속

```bash
ssh user@server
```

### 2.2 Virtuoso 설치 (Docker 사용)

```bash
# Docker가 설치되어 있다면
docker pull openlink/virtuoso-opensource-7

# 또는 직접 설치
# https://github.com/openlink/virtuoso-opensource 참고
```

### 2.3 DB 파일 준비

```bash
# 업로드한 파일 압축 해제
cd /path/to/destination
unzip virtuoso_db.zip

# 또는 이미 압축 해제된 경우
# virtuoso_db 폴더 확인
ls -la virtuoso_db/
```

### 2.4 Virtuoso 컨테이너 시작

```bash
docker run -d \
  --name virtuoso-full \
  -p 8890:8890 \
  -p 1111:1111 \
  -e DBA_PASSWORD=dba \
  -e SPARQL_UPDATE=true \
  -e DEFAULT_GRAPH=http://freebase.com \
  -v /path/to/destination/virtuoso_db:/database \
  --shm-size=4g \
  --memory=16g \
  --restart unless-stopped \
  openlink/virtuoso-opensource-7
```

### 2.5 방화벽 설정

```bash
# 포트 8890 열기 (SPARQL 엔드포인트)
sudo ufw allow 8890/tcp

# 또는 iptables 사용
sudo iptables -A INPUT -p tcp --dport 8890 -j ACCEPT
```

---

## 3. SPARQL URL 확인

### 3.1 서버 IP 확인

```bash
# 서버 IP 주소 확인
hostname -I
# 또는
ip addr show
```

### 3.2 SPARQL 엔드포인트 테스트

```bash
# 서버에서 테스트
curl http://localhost:8890/sparql

# 외부에서 테스트 (서버 IP 사용)
curl http://YOUR_SERVER_IP:8890/sparql
```

### 3.3 SPARQL 쿼리 테스트

```bash
# 서버에서
docker exec virtuoso-full isql 1111 dba dba exec="SPARQL SELECT COUNT(*) FROM <http://freebase.com> WHERE { ?s ?p ?o };"

# 또는 브라우저에서
http://YOUR_SERVER_IP:8890/sparql
```

---

## 4. AgentBench 설정 업데이트

### 4.1 SPARQL URL 설정

`configs/tasks/kg.yaml` 파일을 수정합니다:

```yaml
kg-std:
  parameters:
    name: "KnowledgeGraph-std"
    data_file: "data/knowledgegraph/std.json"
    sparql_url: "http://YOUR_SERVER_IP:8890/sparql"  # 여기를 수정
    parser_type: "mixed"
```

### 4.2 예시

```yaml
# 예시 1: 직접 IP 사용
sparql_url: "http://164.107.116.56:3093/sparql"

# 예시 2: 도메인 사용
sparql_url: "http://sparql.example.com:8890/sparql"

# 예시 3: HTTPS 사용 (SSL 설정된 경우)
sparql_url: "https://sparql.example.com/sparql"
```

---

## 5. 연결 테스트

### 5.1 Python으로 테스트

```python
from SPARQLWrapper import SPARQLWrapper, JSON

sparql = SPARQLWrapper("http://YOUR_SERVER_IP:8890/sparql")
sparql.setReturnFormat(JSON)
sparql.setQuery("SELECT COUNT(*) as ?count WHERE { ?s ?p ?o }")
results = sparql.query().convert()
print(results)
```

### 5.2 AgentBench에서 테스트

```bash
cd AgentBench
python scripts/filter_kg_samples.py
```

이제 test case의 entity들이 DB에 있는지 확인할 수 있습니다.

---

## 6. 보안 고려사항

### 6.1 인증 설정 (선택사항)

Virtuoso에 인증을 추가하려면:

```bash
# Virtuoso 설정 파일 수정
# virtuoso.ini에서 인증 설정
```

### 6.2 HTTPS 설정 (권장)

Nginx나 Apache를 리버스 프록시로 사용하여 HTTPS 설정:

```nginx
# Nginx 예시
server {
    listen 443 ssl;
    server_name sparql.example.com;
    
    location /sparql {
        proxy_pass http://localhost:8890/sparql;
    }
}
```

---

## 7. 문제 해결

### 연결 실패

1. 방화벽 확인: `sudo ufw status`
2. 포트 확인: `netstat -tuln | grep 8890`
3. Docker 컨테이너 확인: `docker ps | grep virtuoso`

### 성능 문제

1. 메모리 증가: `--memory=32g` (더 많은 메모리 할당)
2. 공유 메모리 증가: `--shm-size=8g`
3. 서버 리소스 확인: `htop`, `free -h`

---

## 📝 체크리스트

- [ ] 전체 Freebase DB 파일 준비
- [ ] 서버에 업로드 완료
- [ ] 서버에서 압축 해제 완료
- [ ] Virtuoso 컨테이너 시작 완료
- [ ] 포트 8890 방화벽 오픈
- [ ] SPARQL URL 테스트 성공
- [ ] `configs/tasks/kg.yaml` 업데이트 완료
- [ ] AgentBench에서 연결 테스트 성공

---

**🎉 설정이 완료되면 전체 Freebase DB를 사용하여 모든 test case를 실행할 수 있습니다!**
