#!/bin/bash
# 다운로드 재개 스크립트

echo "=========================================="
echo "Freebase DB 다운로드 재개"
echo "=========================================="
echo ""

cd "$(dirname "$0")"

if [ -f "virtuoso_db.zip" ]; then
    echo "기존 파일 발견. 중단된 지점부터 재개합니다..."
    echo ""
else
    echo "새로 다운로드를 시작합니다..."
    echo ""
fi

# curl로 재개 다운로드
if command -v curl &> /dev/null; then
    curl -L -o virtuoso_db.zip -C - --progress-bar https://www.dropbox.com/s/q38g0fwx1a3lz8q/virtuoso_db.zip
    
    if [ $? -eq 0 ]; then
        echo ""
        echo "✅ 다운로드 완료!"
        echo ""
        echo "다음 단계: 압축 해제 및 Docker 컨테이너 시작"
        echo "  ./setup_full_freebase.sh"
    else
        echo ""
        echo "❌ 다운로드 실패. 다시 시도하세요:"
        echo "  ./resume_download.sh"
    fi
elif command -v wget &> /dev/null; then
    wget --continue --progress=bar:force https://www.dropbox.com/s/q38g0fwx1a3lz8q/virtuoso_db.zip -O virtuoso_db.zip
    
    if [ $? -eq 0 ]; then
        echo ""
        echo "✅ 다운로드 완료!"
        echo ""
        echo "다음 단계: 압축 해제 및 Docker 컨테이너 시작"
        echo "  ./setup_full_freebase.sh"
    else
        echo ""
        echo "❌ 다운로드 실패. 다시 시도하세요:"
        echo "  ./resume_download.sh"
    fi
else
    echo "❌ curl 또는 wget이 설치되어 있지 않습니다."
    exit 1
fi
