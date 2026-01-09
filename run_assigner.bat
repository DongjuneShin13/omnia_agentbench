@echo off
REM Assigner 실행 스크립트 (Windows)

echo ==========================================
echo AgentBench Assigner 실행
echo ==========================================
echo.

REM AgentBench 폴더로 이동
cd /d "%~dp0"

REM 설정 파일 확인
set CONFIG_FILE=configs\assignments\kg_only.yaml
if not exist "%CONFIG_FILE%" (
    echo [ERROR] 설정 파일을 찾을 수 없습니다: %CONFIG_FILE%
    exit /b 1
)

echo [OK] 설정 파일: %CONFIG_FILE%
echo.

REM 태스크 서버 확인
echo [WARNING] 태스크 서버가 실행 중인지 확인하세요!
echo    터미널 1에서 실행: python -m src.start_task -a
echo.
set /p CONFIRM="태스크 서버가 실행 중입니까? (y/n): "

if /i not "%CONFIRM%"=="y" (
    echo [ERROR] 태스크 서버를 먼저 실행해주세요.
    exit /b 1
)

echo.
echo [START] Assigner 실행 중...
echo.

REM Assigner 실행
python -m src.assigner -c %CONFIG_FILE% %*

echo.
echo [OK] 실행 완료!
echo    결과는 outputs\ 폴더에 저장됩니다.
echo.

pause
