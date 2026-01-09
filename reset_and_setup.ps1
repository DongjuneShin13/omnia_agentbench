# 기존 DB 삭제 및 재설정 스크립트

Write-Host "=========================================="
Write-Host "기존 DB 삭제 및 재설정"
Write-Host "=========================================="
Write-Host ""

$currentDir = Get-Location
Write-Host "현재 디렉토리: $currentDir"
Write-Host ""

# 1. 기존 컨테이너 정리
Write-Host "[1/4] 기존 Docker 컨테이너 정리 중..."
docker stop virtuoso-full virtuoso 2>$null
docker rm virtuoso-full virtuoso 2>$null
Write-Host "✅ 완료"
Write-Host ""

# 2. 기존 virtuoso_db 폴더 백업 또는 삭제
Write-Host "[2/4] 기존 virtuoso_db 폴더 처리 중..."
if (Test-Path "virtuoso_db") {
    $backupName = "virtuoso_db_backup_$(Get-Date -Format 'yyyyMMdd_HHmmss')"
    Write-Host "기존 폴더를 백업합니다: $backupName"
    Rename-Item -Path "virtuoso_db" -NewName $backupName -ErrorAction SilentlyContinue
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✅ 백업 완료: $backupName"
    } else {
        Write-Host "⚠️  백업 실패. 수동으로 삭제하세요."
    }
} else {
    Write-Host "기존 virtuoso_db 폴더가 없습니다."
}
Write-Host ""

# 3. virtuoso_db.zip 확인
Write-Host "[3/4] virtuoso_db.zip 파일 확인 중..."
if (Test-Path "virtuoso_db.zip") {
    $fileSize = (Get-Item "virtuoso_db.zip").Length / 1GB
    Write-Host "✅ virtuoso_db.zip 발견 (크기: $([math]::Round($fileSize, 2)) GB)"
    Write-Host ""
    Write-Host "압축 해제 중..."
    Expand-Archive -Path "virtuoso_db.zip" -DestinationPath "." -Force
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✅ 압축 해제 완료"
    } else {
        Write-Host "❌ 압축 해제 실패"
        exit 1
    }
} else {
    Write-Host "⚠️  virtuoso_db.zip 파일이 없습니다."
    Write-Host "새로운 virtuoso_db.zip 파일을 이 폴더에 배치하세요."
    Write-Host ""
    $continue = Read-Host "계속하시겠습니까? (y/n)"
    if ($continue -ne "y") {
        exit 0
    }
}
Write-Host ""

# 4. 새 컨테이너 시작
Write-Host "[4/4] Virtuoso 컨테이너 시작 중..."
if (Test-Path "virtuoso_db") {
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
    } else {
        Write-Host ""
        Write-Host "❌ 컨테이너 시작 실패"
    }
} else {
    Write-Host "❌ virtuoso_db 폴더가 없습니다. 압축 해제를 먼저 해주세요."
}

Write-Host ""
Write-Host "완료!"
