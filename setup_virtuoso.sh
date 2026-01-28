#!/bin/bash

# Virtuoso DB 설정 스크립트

echo "🚀 Virtuoso DB 설정을 시작합니다..."

# Docker 데몬 확인
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker 데몬이 실행되지 않았습니다."
    echo "   Docker Desktop을 시작한 후 다시 실행해주세요."
    exit 1
fi

# 기존 컨테이너가 있으면 제거
if docker ps -a | grep -q virtuoso; then
    echo "⚠️  기존 virtuoso 컨테이너를 제거합니다..."
    docker stop virtuoso 2>/dev/null
    docker rm virtuoso 2>/dev/null
fi

# 컨테이너 실행
echo "📦 Virtuoso 컨테이너를 시작합니다..."
cd "$(dirname "$0")"
docker run -d \
  --name virtuoso \
  -p 8890:8890 \
  -p 1111:1111 \
  -e DBA_PASSWORD=dba \
  -v $(pwd)/virtuoso_load:/database \
  openlink/virtuoso-opensource-7

# 컨테이너가 시작될 때까지 대기
echo "⏳ 컨테이너가 시작될 때까지 기다리는 중..."
sleep 10

# NT 파일 확인
NT_FILE="virtuoso_load/freebase_sample_head_1M.nt"
if [ ! -f "$NT_FILE" ]; then
    echo "❌ NT 파일을 찾을 수 없습니다: $NT_FILE"
    exit 1
fi

# 데이터 로드
echo "📥 데이터를 로드합니다..."
docker exec virtuoso isql 1111 dba dba exec="ld_dir('/database', 'freebase_sample_head_1M.nt', 'http://freebase.com');"

echo "🔄 데이터 로딩을 실행합니다 (약 1-2분 소요)..."
docker exec virtuoso isql 1111 dba dba exec="rdf_loader_run();"

echo "💾 체크포인트를 저장합니다..."
docker exec virtuoso isql 1111 dba dba exec="checkpoint;"

# 로드 확인
echo "✅ 데이터 로드 확인 중..."
docker exec virtuoso isql 1111 dba dba exec="SPARQL SELECT COUNT(*) FROM <http://freebase.com> WHERE { ?s ?p ?o };"

echo ""
echo "🎉 Virtuoso DB 설정이 완료되었습니다!"
echo "🌐 웹 인터페이스: http://localhost:8890/sparql"





