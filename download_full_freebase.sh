#!/bin/bash
# 전체 Freebase DB 다운로드 스크립트

echo "=========================================="
echo "전체 Freebase DB 다운로드"
echo "=========================================="
echo ""
echo "⚠️  주의: 53GB+ 디스크 공간이 필요합니다!"
echo ""

# 다운로드 옵션 선택
echo "다운로드 방법을 선택하세요:"
echo "1. Dropbox 링크 (권장, 빠름)"
echo "2. OneDrive 링크"
echo "3. 원본 Freebase 데이터 (직접 처리 필요)"
echo ""
read -p "선택 (1-3): " choice

case $choice in
  1)
    echo ""
    echo "Dropbox에서 다운로드 중..."
    echo "파일 크기: 53GB+"
    echo ""
    wget --continue https://www.dropbox.com/s/q38g0fwx1a3lz8q/virtuoso_db.zip -O virtuoso_db.zip
    echo ""
    echo "압축 해제 중..."
    unzip virtuoso_db.zip
    echo ""
    echo "✅ 다운로드 완료!"
    echo "virtuoso_db 폴더가 생성되었습니다."
    ;;
  2)
    echo ""
    echo "OneDrive 링크:"
    echo "https://buckeyemailosu-my.sharepoint.com/:u:/g/personal/su_809_osu_edu/Ed0SY7sAS_ZGqNTovDYhVCcBxEmZfhL3B-chAiuoZCrpVg?e=vpHUei"
    echo ""
    echo "브라우저에서 위 링크를 열어서 다운로드하세요."
    echo "다운로드 후 virtuoso_db.zip을 이 폴더에 배치하고 압축을 해제하세요."
    ;;
  3)
    echo ""
    echo "원본 Freebase 데이터 다운로드:"
    echo "https://developers.google.com/freebase"
    echo ""
    echo "다운로드 후 fix_freebase_literal_format.py를 사용하여 처리하세요."
    ;;
  *)
    echo "잘못된 선택입니다."
    exit 1
    ;;
esac
