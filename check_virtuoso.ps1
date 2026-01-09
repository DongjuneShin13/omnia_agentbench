# Virtuoso DB 상태 확인 스크립트

Write-Host "=========================================="
Write-Host "Virtuoso DB 상태 확인"
Write-Host "=========================================="
Write-Host ""

# 1. 컨테이너 상태
Write-Host "[1/3] 컨테이너 상태 확인..."
docker ps | Select-String "virtuoso-full"
if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ 컨테이너가 실행 중이지 않습니다"
    exit 1
}
Write-Host "✅ 컨테이너 실행 중"
Write-Host ""

# 2. 로그 확인 (최근 10줄)
Write-Host "[2/3] 최근 로그 확인..."
docker logs virtuoso-full --tail 10
Write-Host ""

# 3. SPARQL 연결 테스트
Write-Host "[3/3] SPARQL 연결 테스트..."
try {
    $query = "SELECT COUNT(*) as ?count WHERE { ?s ?p ?o } LIMIT 1"
    $url = "http://localhost:8890/sparql?query=" + [System.Web.HttpUtility]::UrlEncode($query) + "&format=json"
    
    $response = Invoke-WebRequest -Uri $url -TimeoutSec 30 -ErrorAction Stop
    $result = $response.Content | ConvertFrom-Json
    
    if ($result.results.bindings.Count -gt 0) {
        $count = $result.results.bindings[0].count.value
        Write-Host "✅ SPARQL 서버 응답 성공!"
        Write-Host "   트리플 수: $count"
        Write-Host ""
        Write-Host "이제 test case 필터링을 실행할 수 있습니다:"
        Write-Host "  python scripts/filter_kg_samples.py"
    } else {
        Write-Host "⚠️  응답은 받았지만 데이터가 없습니다"
    }
} catch {
    Write-Host "❌ SPARQL 서버 연결 실패"
    Write-Host "   오류: $($_.Exception.Message)"
    Write-Host ""
    Write-Host "DB가 아직 완전히 시작되지 않았을 수 있습니다."
    Write-Host "잠시 후 다시 시도하세요."
}

Write-Host ""
