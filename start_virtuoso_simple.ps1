# 간단한 Virtuoso 시작 스크립트

$virtuosoDbPath = (Resolve-Path "virtuoso_db").Path -replace "\\", "/"

Write-Host "DB 경로: $virtuosoDbPath"
Write-Host ""

# 기존 컨테이너 정리
docker stop virtuoso-full 2>$null
docker rm virtuoso-full 2>$null

# 새 컨테이너 시작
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
    Write-Host "✅ 컨테이너 시작 완료!"
    Write-Host ""
    Write-Host "1-2분 후 확인:"
    Write-Host '  docker exec virtuoso-full isql 1111 dba dba exec="SPARQL SELECT COUNT(*) FROM <http://freebase.com> WHERE { ?s ?p ?o };"'
} else {
    Write-Host "❌ 시작 실패"
}
