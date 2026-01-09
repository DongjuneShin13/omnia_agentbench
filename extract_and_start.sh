#!/bin/bash
# 압축 해제 및 Docker 컨테이너 시작 스크립트

echo "=========================================="
echo "Freebase DB 압축 해제 및 Docker 시작"
echo "=========================================="
echo ""

cd "$(dirname "$0")"

# 1. 압축 해제
if [ ! -d "virtuoso_db" ]; then
    echo "[1/3] 압축 해제 중..."
    if [ -f "virtuoso_db.zip" ]; then
        unzip -q virtuoso_db.zip
        if [ $? -eq 0 ]; then
            echo "✅ 압축 해제 완료!"
        else
            echo "❌ 압축 해제 실패"
            exit 1
        fi
    else
        echo "❌ virtuoso_db.zip 파일을 찾을 수 없습니다."
        exit 1
    fi
else
    echo "[1/3] virtuoso_db 폴더가 이미 존재합니다. 건너뜁니다."
fi

# 2. 기존 컨테이너 정리
echo ""
echo "[2/3] 기존 Virtuoso 컨테이너 중지 및 제거..."
docker stop virtuoso virtuoso-full 2>/dev/null || true
docker rm virtuoso virtuoso-full 2>/dev/null || true
echo "✅ 완료"

# 3. 새 컨테이너 시작
echo ""
echo "[3/3] Virtuoso 컨테이너 시작 중..."
docker run -d \
  --name virtuoso-full \
  -p 8890:8890 \
  -p 1111:1111 \
  -e DBA_PASSWORD=dba \
  -e SPARQL_UPDATE=true \
  -e DEFAULT_GRAPH=http://freebase.com \
  -v "$(pwd)/virtuoso_db:/database" \
  --shm-size=4g \
  --memory=16g \
  openlink/virtuoso-opensource-7

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Virtuoso 컨테이너가 시작되었습니다!"
    echo ""
    echo "잠시 기다린 후 (약 1-2분) 다음 명령어로 확인하세요:"
    echo "  docker exec virtuoso-full isql 1111 dba dba exec=\"SPARQL SELECT COUNT(*) FROM <http://freebase.com> WHERE { ?s ?p ?o };\""
    echo ""
    echo "또는 브라우저에서 접속:"
    echo "  http://localhost:8890/sparql"
    echo ""
    echo "🎉 설정이 완료되었습니다!"
else
    echo ""
    echo "❌ Docker 컨테이너 시작 실패"
    echo "Docker가 실행 중인지 확인하세요: docker ps"
    exit 1
fi
