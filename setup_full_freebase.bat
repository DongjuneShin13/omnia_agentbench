@echo off
REM 전체 Freebase DB 다운로드 및 설정 스크립트 (Windows)

echo ==========================================
echo 전체 Freebase DB 설정
echo ==========================================
echo.

REM 1단계: 다운로드
echo [1/4] Freebase DB 다운로드 중...
echo ⚠️  주의: 53GB+ 디스크 공간이 필요합니다!
echo.

REM wget 또는 curl 확인
where wget >nul 2>&1
set HAS_WGET=%ERRORLEVEL%
where curl >nul 2>&1
set HAS_CURL=%ERRORLEVEL%

if %HAS_WGET% NEQ 0 if %HAS_CURL% NEQ 0 (
    echo wget 또는 curl이 설치되어 있지 않습니다.
    echo.
    echo 옵션 1: Chocolatey로 wget 설치
    echo   choco install wget
    echo.
    echo 옵션 2: 브라우저에서 직접 다운로드
    echo   https://www.dropbox.com/s/q38g0fwx1a3lz8q/virtuoso_db.zip
    echo   다운로드 후 이 스크립트를 다시 실행하세요.
    echo.
    pause
    exit /b 1
)

if not exist virtuoso_db.zip (
    echo Dropbox에서 다운로드 중... (이 작업은 시간이 오래 걸릴 수 있습니다)
    echo.
    
    REM wget 또는 curl 사용
    where wget >nul 2>&1
    if %ERRORLEVEL% EQU 0 (
        wget --continue https://www.dropbox.com/s/q38g0fwx1a3lz8q/virtuoso_db.zip -O virtuoso_db.zip
    ) else (
        curl -L -o virtuoso_db.zip --continue-at - https://www.dropbox.com/s/q38g0fwx1a3lz8q/virtuoso_db.zip
    )
    
    if %ERRORLEVEL% NEQ 0 (
        echo.
        echo 다운로드 실패. 브라우저에서 직접 다운로드하세요:
        echo https://www.dropbox.com/s/q38g0fwx1a3lz8q/virtuoso_db.zip
        echo 다운로드 후 이 스크립트를 다시 실행하세요.
        pause
        exit /b 1
    )
) else (
    echo virtuoso_db.zip이 이미 존재합니다. 건너뜁니다.
)

echo.
echo [2/4] 압축 해제 중...
if not exist virtuoso_db (
    powershell -command "Expand-Archive -Path virtuoso_db.zip -DestinationPath . -Force"
    if %ERRORLEVEL% NEQ 0 (
        echo 압축 해제 실패. 수동으로 압축을 해제하세요.
        pause
        exit /b 1
    )
    echo ✅ 압축 해제 완료!
) else (
    echo virtuoso_db 폴더가 이미 존재합니다. 건너뜁니다.
)

echo.
echo [3/4] 기존 Virtuoso 컨테이너 중지 및 제거...
docker stop virtuoso virtuoso-full 2>nul
docker rm virtuoso virtuoso-full 2>nul
echo ✅ 완료

echo.
echo [4/4] Virtuoso 컨테이너 시작 중...
docker run -d --name virtuoso-full -p 8890:8890 -p 1111:1111 -e DBA_PASSWORD=dba -e SPARQL_UPDATE=true -e DEFAULT_GRAPH=http://freebase.com -v "%cd%/virtuoso_db:/database" --shm-size=4g --memory=16g openlink/virtuoso-opensource-7

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo ❌ Docker 컨테이너 시작 실패
    echo Docker가 실행 중인지 확인하세요: docker ps
    pause
    exit /b 1
)

echo.
echo ✅ Virtuoso 컨테이너가 시작되었습니다!
echo.
echo 잠시 기다린 후 (약 1-2분) 다음 명령어로 확인하세요:
echo   docker exec virtuoso-full isql 1111 dba dba exec="SPARQL SELECT COUNT(*) FROM ^<http://freebase.com^> WHERE { ?s ?p ?o };"
echo.
echo 또는 브라우저에서 접속:
echo   http://localhost:8890/sparql
echo.
echo 설정이 완료되었습니다!
echo.
pause
