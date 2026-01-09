# AgentBench 워커 포트 종료 스크립트
# 기본 포트: 5000-5015
# 사용법: powershell -ExecutionPolicy Bypass -File .\kill_all_workers.ps1

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "AgentBench 워커 포트 종료" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

$ports = 5000..5015
$killed = 0

foreach ($port in $ports) {
    $connections = Get-NetTCPConnection -LocalPort $port -ErrorAction SilentlyContinue
    
    if ($connections) {
        $pids = $connections | Select-Object -ExpandProperty OwningProcess -Unique
        
        foreach ($pid in $pids) {
            try {
                $process = Get-Process -Id $pid -ErrorAction SilentlyContinue
                if ($process) {
                    Write-Host "포트 $port : PID=$pid ($($process.ProcessName)) 종료 중..." -ForegroundColor Yellow
                    Stop-Process -Id $pid -Force -ErrorAction SilentlyContinue
                    $killed++
                }
            } catch {
                # 무시
            }
        }
    }
}

if ($killed -eq 0) {
    Write-Host "종료할 프로세스가 없습니다." -ForegroundColor Gray
} else {
    Write-Host ""
    Write-Host "$killed 개 프로세스 종료 완료!" -ForegroundColor Green
}

Write-Host ""
