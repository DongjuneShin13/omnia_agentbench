@echo off
REM 전체 Freebase DB 다운로드 스크립트 (Windows)

echo ==========================================
echo 전체 Freebase DB 다운로드
echo ==========================================
echo.
echo ⚠️  주의: 53GB+ 디스크 공간이 필요합니다!
echo.

REM wget이 설치되어 있는지 확인
where wget >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo wget이 설치되어 있지 않습니다.
    echo.
    echo 옵션 1: Chocolatey로 wget 설치
    echo   choco install wget
    echo.
    echo 옵션 2: 브라우저에서 직접 다운로드
    echo   https://www.dropbox.com/s/q38g0fwx1a3lz8q/virtuoso_db.zip
    echo.
    pause
    exit /b 1
)

echo Dropbox에서 다운로드 중...
echo 파일 크기: 53GB+
echo.
wget --continue https://www.dropbox.com/s/q38g0fwx1a3lz8q/virtuoso_db.zip -O virtuoso_db.zip

if %ERRORLEVEL% EQU 0 (
    echo.
    echo 압축 해제 중...
    powershell -command "Expand-Archive -Path virtuoso_db.zip -DestinationPath . -Force"
    echo.
    echo ✅ 다운로드 완료!
    echo virtuoso_db 폴더가 생성되었습니다.
) else (
    echo.
    echo 다운로드 실패. 브라우저에서 직접 다운로드하세요:
    echo https://www.dropbox.com/s/q38g0fwx1a3lz8q/virtuoso_db.zip
)

pause
