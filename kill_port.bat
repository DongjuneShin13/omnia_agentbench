@echo off
REM 포트를 사용하는 프로세스 종료 스크립트 (CMD용)
REM 사용법: kill_port.bat 5004
REM 또는: kill_port.bat 5000,5001,5002

if "%1"=="" (
    echo 사용법: kill_port.bat [포트번호]
    echo 예: kill_port.bat 5004
    echo 예: kill_port.bat 5000,5001,5002
    pause
    exit /b 1
)

echo ========================================
echo 포트 사용 프로세스 종료
echo ========================================
echo.

setlocal enabledelayedexpansion
set ports=%1
set killed=0

REM 쉼표로 구분된 포트 처리
for %%p in (%ports%) do (
    set port=%%p
    set port=!port: =!
    echo 포트 !port! 확인 중...
    
    REM 포트를 사용하는 프로세스 찾기
    for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":!port!" ^| findstr "LISTENING"') do (
        set pid=%%a
        if defined pid (
            echo   프로세스 발견: PID=!pid!
            
            REM 프로세스 이름 확인
            for /f "tokens=1" %%n in ('tasklist /FI "PID eq !pid!" /FO LIST ^| findstr "Image Name"') do (
                set procname=%%n
            )
            
            echo   종료 중...
            taskkill /F /PID !pid! >nul 2>&1
            if !errorlevel! equ 0 (
                set /a killed+=1
                echo   종료 완료!
            ) else (
                echo   종료 실패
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
