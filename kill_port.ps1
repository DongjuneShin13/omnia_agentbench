# 포트를 사용하는 프로세스 종료 스크립트
# 사용법: powershell -ExecutionPolicy Bypass -File .\kill_port.ps1 -Port 5004
# 또는: powershell -ExecutionPolicy Bypass -File .\kill_port.ps1 -Port 5000,5001,5002,5003,5004

param(
    [Parameter(Mandatory=$true)]
    [string]$Port
)

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "포트 사용 프로세스 종료 스크립트" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# 포트를 쉼표로 구분된 리스트로 처리
$ports = $Port -split ',' | ForEach-Object { $_.Trim() }

foreach ($portNum in $ports) {
    Write-Host "포트 $portNum 확인 중..." -ForegroundColor Yellow
    
    # 포트를 사용하는 프로세스 찾기
    $connections = Get-NetTCPConnection -LocalPort $portNum -ErrorAction SilentlyContinue
    
    if ($connections) {
        $pids = $connections | Select-Object -ExpandProperty OwningProcess -Unique
        
        foreach ($pid in $pids) {
            try {
                $process = Get-Process -Id $pid -ErrorAction SilentlyContinue
                if ($process) {
                    Write-Host "  프로세스 발견: PID=$pid, 이름=$($process.ProcessName)" -ForegroundColor Green
                    Write-Host "  종료 중..." -ForegroundColor Yellow
                    Stop-Process -Id $pid -Force -ErrorAction SilentlyContinue
                    Write-Host "  종료 완료!" -ForegroundColor Green
                }
            } catch {
                Write-Host "  오류: $($_.Exception.Message)" -ForegroundColor Red
            }
        }
    } else {
        Write-Host "  포트 $portNum 사용 중인 프로세스 없음" -ForegroundColor Gray
    }
    Write-Host ""
}

Write-Host "완료!" -ForegroundColor Cyan
