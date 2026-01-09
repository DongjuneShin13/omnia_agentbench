@echo off
chcp 65001 >nul
echo ============================================
echo AgentBench 실행 스크립트 (Llama + 개선된 파서)
echo ============================================
echo.
echo 이 스크립트는 두 개의 터미널이 필요합니다.
echo.
echo [터미널 1] 태스크 서버 실행:
echo   python -m src.start_task -a
echo.
echo [터미널 2] Assigner 실행:
echo   python -m src.assigner -c configs/assignments/kg_only.yaml
echo.
echo ============================================
echo.
echo 지금 실행할 작업을 선택하세요:
echo   1. 태스크 서버 시작 (터미널 1)
echo   2. Assigner 실행 (터미널 2)
echo.
set /p choice="선택 (1 또는 2): "

if "%choice%"=="1" (
    echo.
    echo 태스크 서버를 시작합니다...
    echo.
    python -m src.start_task -a
) else if "%choice%"=="2" (
    echo.
    echo Assigner를 실행합니다...
    echo (태스크 서버가 실행 중이어야 합니다)
    echo.
    timeout /t 3 /nobreak >nul
    python -m src.assigner -c configs/assignments/kg_only.yaml
) else (
    echo 잘못된 선택입니다.
    pause
    exit /b 1
)

pause
