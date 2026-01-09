#!/bin/bash
# 전체 Freebase DB 다운로드 및 설정 스크립트 (Linux/Mac)

set -e

echo "=========================================="
echo "전체 Freebase DB 설정"
echo "=========================================="
echo ""

# 1단계: 다운로드
echo "[1/4] Freebase DB 다운로드 중..."
echo "⚠️  주의: 53GB+ 디스크 공간이 필요합니다!"
echo ""

if [ ! -f "virtuoso_db.zip" ]; then
    echo "Dropbox에서 다운로드 중... (이 작업은 시간이 오래 걸릴 수 있습니다)"
    echo ""
    
    # wget 또는 curl 사용
    if command -v wget &> /dev/null; then
        wget --continue --progress=bar:force https://www.dropbox.com/s/q38g0fwx1a3lz8q/virtuoso_db.zip -O virtuoso_db.zip
    elif command -v curl &> /dev/null; then
        curl -L -o virtuoso_db.zip -C - --progress-bar https://www.dropbox.com/s/q38g0fwx1a3lz8q/virtuoso_db.zip
    else
        echo ""
        echo "❌ wget 또는 curl이 설치되어 있지 않습니다."
        echo "브라우저에서 직접 다운로드하세요:"
        echo "https://www.dropbox.com/s/q38g0fwx1a3lz8q/virtuoso_db.zip"
        exit 1
    fi
    
    if [ $? -ne 0 ]; then
        echo ""
        echo "❌ 다운로드 실패"
        echo "브라우저에서 직접 다운로드하세요:"
        echo "https://www.dropbox.com/s/q38g0fwx1a3lz8q/virtuoso_db.zip"
        exit 1
    fi
else
    echo "virtuoso_db.zip이 이미 존재합니다. 건너뜁니다."
fi

# 2단계: 압축 해제
echo ""
echo "[2/4] 압축 해제 중..."
if [ ! -d "virtuoso_db" ]; then
    unzip -q virtuoso_db.zip
    if [ $? -ne 0 ]; then
        echo "❌ 압축 해제 실패"
        exit 1
    fi
    echo "✅ 압축 해제 완료!"
else
    echo "virtuoso_db 폴더가 이미 존재합니다. 건너뜁니다."
fi

# 3단계: 기존 컨테이너 중지
echo ""
echo "[3/4] 기존 Virtuoso 컨테이너 중지 및 제거..."
docker stop virtuoso virtuoso-full 2>/dev/null || true
docker rm virtuoso virtuoso-full 2>/dev/null || true
echo "✅ 완료"

# 4단계: 새 컨테이너 시작
echo ""
echo "[4/4] Virtuoso 컨테이너 시작 중..."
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

if [ $? -ne 0 ]; then
    echo ""
    echo "❌ Docker 컨테이너 시작 실패"
    echo "Docker가 실행 중인지 확인하세요: docker ps"
    exit 1
fi

echo ""
echo "✅ Virtuoso 컨테이너가 시작되었습니다!"
echo ""
echo "잠시 기다린 후 (약 1-2분) 다음 명령어로 확인하세요:"
echo "  docker exec virtuoso-full isql 1111 dba dba exec=\"SPARQL SELECT COUNT(*) FROM <http://freebase.com> WHERE { ?s ?p ?o };\""
echo ""
echo "또는 브라우저에서 접속:"
echo "  http://localhost:8890/sparql"
echo ""
echo "설정이 완료되었습니다!"
