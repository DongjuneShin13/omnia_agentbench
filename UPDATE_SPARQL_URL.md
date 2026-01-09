# 🔧 SPARQL URL 업데이트 가이드

서버에서 SPARQL URL을 발급받은 후 AgentBench 설정을 업데이트하는 방법입니다.

---

## 1. SPARQL URL 확인

서버 관리자에게 다음 정보를 요청하세요:
- **SPARQL 엔드포인트 URL**: 예) `http://164.107.116.56:3093/sparql`
- **포트 번호**: 예) `8890` 또는 `3093`
- **프로토콜**: `http` 또는 `https`

---

## 2. 설정 파일 업데이트

### 2.1 파일 위치

`AgentBench/configs/tasks/kg.yaml`

### 2.2 수정할 부분

```yaml
kg-std:
  parameters:
    name: "KnowledgeGraph-std"
    data_file: "data/knowledgegraph/std.json"
    sparql_url: "http://YOUR_SERVER_IP:PORT/sparql"  # ← 여기를 수정
    parser_type: "mixed"
```

### 2.3 예시

**예시 1: 직접 IP 사용**
```yaml
sparql_url: "http://164.107.116.56:3093/sparql"
```

**예시 2: 도메인 사용**
```yaml
sparql_url: "http://sparql.example.com:8890/sparql"
```

**예시 3: HTTPS 사용**
```yaml
sparql_url: "https://sparql.example.com/sparql"
```

---

## 3. 빠른 업데이트 스크립트

PowerShell에서:
```powershell
# SPARQL URL 입력
$sparqlUrl = Read-Host "SPARQL URL을 입력하세요 (예: http://164.107.116.56:3093/sparql)"

# 파일 수정
$configFile = "configs/tasks/kg.yaml"
$content = Get-Content $configFile -Raw
$content = $content -replace 'sparql_url: "http://localhost:8890/sparql"', "sparql_url: `"$sparqlUrl`""
Set-Content $configFile -Value $content

Write-Host "✅ SPARQL URL이 업데이트되었습니다: $sparqlUrl"
```

---

## 4. 연결 테스트

### 4.1 Python 스크립트로 테스트

```python
from SPARQLWrapper import SPARQLWrapper, JSON

sparql_url = "http://YOUR_SERVER_IP:PORT/sparql"  # 여기에 실제 URL 입력
sparql = SPARQLWrapper(sparql_url)
sparql.setReturnFormat(JSON)
sparql.setQuery("SELECT COUNT(*) as ?count WHERE { ?s ?p ?o }")
results = sparql.query().convert()
print(f"트리플 수: {results['results']['bindings'][0]['count']['value']}")
```

### 4.2 AgentBench에서 테스트

```bash
cd AgentBench
python scripts/filter_kg_samples.py
```

---

## 5. 확인

설정이 올바르게 되었는지 확인:

```bash
# config 파일 확인
cat configs/tasks/kg.yaml | grep sparql_url
```

---

**SPARQL URL을 받으시면 알려주세요. 설정 파일을 업데이트해드리겠습니다!**
