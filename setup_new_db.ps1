# 새로운 DB 설정 스크립트

Write-Host "=========================================="
Write-Host "새로운 Freebase DB 설정"
Write-Host "=========================================="
Write-Host ""

$currentDir = Get-Location

# 1. 기존 컨테이너 정리
Write-Host "[1/5] 기존 컨테이너 정리..."
docker stop virtuoso-full 2>$null
docker rm virtuoso-full 2>$null
Write-Host "✅ 완료"
Write-Host ""

# 2. 기존 DB 백업
Write-Host "[2/5] 기존 DB 백업..."
if (Test-Path "virtuoso_db") {
    $backupName = "virtuoso_db_backup_$(Get-Date -Format 'yyyyMMdd_HHmmss')"
    Rename-Item -Path "virtuoso_db" -NewName $backupName -Force
    Write-Host "✅ 백업 완료: $backupName"
} else {
    Write-Host "기존 DB 없음"
}
Write-Host ""

# 3. 새로운 virtuoso_db.zip 확인
Write-Host "[3/5] 새로운 DB 파일 확인..."
if (Test-Path "virtuoso_db.zip") {
    $fileSize = [math]::Round((Get-Item "virtuoso_db.zip").Length / 1GB, 2)
    Write-Host "✅ virtuoso_db.zip 발견 (크기: $fileSize GB)"
    Write-Host ""
    
    Write-Host "압축 해제 중... (시간이 걸릴 수 있습니다)"
    Expand-Archive -Path "virtuoso_db.zip" -DestinationPath "." -Force
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✅ 압축 해제 완료"
    } else {
        Write-Host "❌ 압축 해제 실패"
        exit 1
    }
} else {
    Write-Host "❌ virtuoso_db.zip 파일이 없습니다!"
    Write-Host ""
    Write-Host "새로운 전체 Freebase DB 파일(virtuoso_db.zip)을 이 폴더에 배치하세요."
    Write-Host "그 다음 이 스크립트를 다시 실행하세요."
    exit 1
}
Write-Host ""

# 4. virtuoso_db 폴더 확인
Write-Host "[4/5] DB 폴더 확인..."
if (Test-Path "virtuoso_db") {
    $dbSize = [math]::Round((Get-ChildItem "virtuoso_db" -Recurse | Measure-Object -Property Length -Sum).Sum / 1GB, 2)
    Write-Host "✅ virtuoso_db 폴더 확인 (크기: $dbSize GB)"
} else {
    Write-Host "❌ virtuoso_db 폴더가 없습니다"
    exit 1
}
Write-Host ""

# 5. 컨테이너 시작
Write-Host "[5/5] Virtuoso 컨테이너 시작..."
$virtuosoDbPath = (Join-Path $currentDir "virtuoso_db") -replace '\\', '/'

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
    Write-Host "또는 브라우저에서:"
    Write-Host "  http://localhost:8890/sparql"
} else {
    Write-Host ""
    Write-Host "❌ 컨테이너 시작 실패"
    exit 1
}

Write-Host ""
Write-Host "🎉 설정 완료!"
