#!/bin/bash
# Virtuoso DB 상태 확인 스크립트

echo "=========================================="
echo "Virtuoso DB 상태 확인"
echo "=========================================="
echo ""

# 1. 컨테이너 상태
echo "[1/3] 컨테이너 상태 확인..."
if docker ps | grep -q virtuoso-full; then
    echo "✅ 컨테이너 실행 중"
    docker ps | grep virtuoso-full
else
    echo "❌ 컨테이너가 실행 중이지 않습니다"
    exit 1
fi
echo ""

# 2. 로그 확인
echo "[2/3] 최근 로그 확인..."
docker logs virtuoso-full --tail 10
echo ""

# 3. SPARQL 연결 테스트
echo "[3/3] SPARQL 연결 테스트..."
python3 << 'EOF'
from SPARQLWrapper import SPARQLWrapper, JSON
import sys

try:
    sparql = SPARQLWrapper("http://localhost:8890/sparql")
    sparql.setReturnFormat(JSON)
    sparql.setTimeout(30)
    sparql.setQuery("SELECT COUNT(*) as ?count WHERE { ?s ?p ?o } LIMIT 1")
    result = sparql.query().convert()
    
    if result['results']['bindings']:
        count = result['results']['bindings'][0]['count']['value']
        print(f"✅ SPARQL 서버 응답 성공!")
        print(f"   트리플 수: {count}")
        print("")
        print("이제 test case 필터링을 실행할 수 있습니다:")
        print("  python scripts/filter_kg_samples.py")
        sys.exit(0)
    else:
        print("⚠️  응답은 받았지만 데이터가 없습니다")
        sys.exit(1)
except Exception as e:
    print(f"❌ SPARQL 서버 연결 실패")
    print(f"   오류: {e}")
    print("")
    print("DB가 아직 완전히 시작되지 않았을 수 있습니다.")
    print("잠시 후 다시 시도하세요.")
    sys.exit(1)
EOF
