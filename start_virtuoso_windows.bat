@echo off
REM Windows에서 Virtuoso 컨테이너 시작 (절대 경로 사용)

echo Virtuoso 컨테이너 시작 중...
echo.

REM 현재 디렉토리의 절대 경로 가져오기
cd /d %~dp0
set CURRENT_DIR=%CD%

echo 현재 디렉토리: %CURRENT_DIR%
echo.

REM 기존 컨테이너 정리
docker stop virtuoso-full 2>nul
docker rm virtuoso-full 2>nul

REM 새 컨테이너 시작 (Windows 경로 사용)
docker run -d ^
  --name virtuoso-full ^
  -p 8890:8890 ^
  -p 1111:1111 ^
  -e DBA_PASSWORD=dba ^
  -e SPARQL_UPDATE=true ^
  -e DEFAULT_GRAPH=http://freebase.com ^
  -v "%CURRENT_DIR%\virtuoso_db:/database" ^
  --shm-size=4g ^
  --memory=16g ^
  openlink/virtuoso-opensource-7

if %ERRORLEVEL% EQU 0 (
    echo.
    echo ✅ Virtuoso 컨테이너가 시작되었습니다!
    echo.
    echo 1-2분 후 다음 명령어로 확인하세요:
    echo   docker exec virtuoso-full isql 1111 dba dba exec="SPARQL SELECT COUNT(*) FROM ^<http://freebase.com^> WHERE { ?s ?p ?o };"
) else (
    echo.
    echo ❌ 컨테이너 시작 실패
)

pause
