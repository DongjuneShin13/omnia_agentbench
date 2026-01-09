# PowerShell용 Virtuoso 컨테이너 시작 스크립트

Write-Host "=========================================="
Write-Host "Virtuoso 컨테이너 시작"
Write-Host "=========================================="
Write-Host ""

# 현재 디렉토리
$currentDir = Get-Location
Write-Host "현재 디렉토리: $currentDir"
Write-Host ""

# 기존 컨테이너 정리
Write-Host "[1/2] 기존 컨테이너 정리 중..."
docker stop virtuoso-full 2>$null
docker rm virtuoso-full 2>$null
Write-Host "✅ 완료"
Write-Host ""

# 새 컨테이너 시작
Write-Host "[2/2] Virtuoso 컨테이너 시작 중..."
$virtuosoDbPath = Join-Path $currentDir "virtuoso_db"
$virtuosoDbPath = $virtuosoDbPath -replace '\\', '/'

docker run -d `
  --name virtuoso-full `
  -p 8890:8890 `
  -p 1111:1111 `
  -e DBA_PASSWORD=dba `
  -e SPARQL_UPDATE=true `
  -e DEFAULT_GRAPH=http://freebase.com `
  -v "${virtuosoDbPath}:/database" `
  --shm-size=4g `
  --memory=16g `
  openlink/virtuoso-opensource-7

if ($LASTEXITCODE -eq 0) {
    Write-Host ""
    Write-Host "✅ Virtuoso 컨테이너가 시작되었습니다!"
    Write-Host ""
    Write-Host "1-2분 후 다음 명령어로 확인하세요:"
    Write-Host '  docker exec virtuoso-full isql 1111 dba dba exec="SPARQL SELECT COUNT(*) FROM <http://freebase.com> WHERE { ?s ?p ?o };"'
    Write-Host ""
    Write-Host "또는 브라우저에서 접속:"
    Write-Host "  http://localhost:8890/sparql"
} else {
    Write-Host ""
    Write-Host "❌ 컨테이너 시작 실패"
    Write-Host "Docker가 실행 중인지 확인하세요: docker ps"
}
