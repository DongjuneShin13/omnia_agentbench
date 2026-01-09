#!/bin/bash
# Assigner 실행 스크립트

echo "=========================================="
echo "AgentBench Assigner 실행"
echo "=========================================="
echo ""

# AgentBench 폴더로 이동
cd "$(dirname "$0")"

# 설정 파일 확인
CONFIG_FILE="configs/assignments/kg_only.yaml"
if [ ! -f "$CONFIG_FILE" ]; then
    echo "❌ 설정 파일을 찾을 수 없습니다: $CONFIG_FILE"
    exit 1
fi

echo "✅ 설정 파일: $CONFIG_FILE"
echo ""

# 태스크 서버 확인
echo "⚠️  태스크 서버가 실행 중인지 확인하세요!"
echo "   터미널 1에서 실행: python -m src.start_task -a"
echo ""
read -p "태스크 서버가 실행 중입니까? (y/n): " -n 1 -r
echo ""

if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "❌ 태스크 서버를 먼저 실행해주세요."
    exit 1
fi

echo ""
echo "🚀 Assigner 실행 중..."
echo ""

# Assigner 실행
python -m src.assigner -c "$CONFIG_FILE" "$@"

echo ""
echo "✅ 실행 완료!"
echo "   결과는 outputs/ 폴더에 저장됩니다."
