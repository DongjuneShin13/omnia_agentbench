@echo off
REM AgentBench 워커 포트 종료 스크립트 (CMD용)
REM 포트 5000-5015 사용 프로세스 종료

setlocal enabledelayedexpansion

echo ========================================
echo AgentBench 워커 포트 종료
echo ========================================
echo.

set killed=0

for /L %%p in (5000,1,5015) do (
    echo 포트 %%p 확인 중...
    
    REM 포트를 사용하는 프로세스 찾기
    for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":%%p" ^| findstr "LISTENING"') do (
        set pid=%%a
        if defined pid (
            echo   프로세스 발견: PID=!pid!
            echo   종료 중...
            taskkill /F /PID !pid! >nul 2>&1
            if !errorlevel! equ 0 (
                set /a killed+=1
                echo   종료 완료!
            )
        )
    )
    echo.
)

if %killed% equ 0 (
    echo 종료할 프로세스가 없습니다.
) else (
    echo %killed% 개 프로세스 종료 완료!
)

echo.
pause
