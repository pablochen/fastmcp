# FastMCP 시스템 시작 스크립트 (PowerShell)

Write-Host "🚀 FastMCP 시스템 시작 스크립트" -ForegroundColor Blue
Write-Host "================================" -ForegroundColor Blue

# 현재 디렉토리 확인
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$ProjectRoot = Split-Path -Parent $ScriptDir

Write-Host "프로젝트 루트: $ProjectRoot" -ForegroundColor Cyan

# Python 가상환경 설정
function Setup-PythonEnv {
    Write-Host "`n[1] Python 환경 설정..." -ForegroundColor Yellow

    Set-Location "$ProjectRoot\mcp-server"

    if (!(Test-Path ".venv")) {
        Write-Host "Python 가상환경 생성 중..."
        python -m venv .venv
    }

    Write-Host "가상환경 활성화..."
    & ".\.venv\Scripts\Activate.ps1"

    Write-Host "의존성 설치..."
    pip install -r requirements.txt

    Write-Host "✅ Python 환경 설정 완료" -ForegroundColor Green
}

# Node.js 환경 설정
function Setup-NodeEnv {
    Write-Host "`n[2] Node.js 환경 설정..." -ForegroundColor Yellow

    Set-Location "$ProjectRoot\frontend"

    if (!(Test-Path "node_modules")) {
        Write-Host "Node.js 의존성 설치 중..."
        npm install
    } else {
        Write-Host "Node.js 의존성이 이미 설치되어 있습니다."
    }

    Write-Host "✅ Node.js 환경 설정 완료" -ForegroundColor Green
}

# 환경 변수 파일 설정
function Setup-EnvFiles {
    Write-Host "`n[3] 환경 변수 파일 설정..." -ForegroundColor Yellow

    # MCP 서버 환경 변수
    if (!(Test-Path "$ProjectRoot\mcp-server\.env")) {
        Copy-Item "$ProjectRoot\mcp-server\.env.example" "$ProjectRoot\mcp-server\.env"
        Write-Host "MCP 서버 .env 파일이 생성되었습니다."
        Write-Host "필요시 $ProjectRoot\mcp-server\.env 파일을 수정하세요." -ForegroundColor Yellow
    }

    # 프론트엔드 환경 변수
    if (!(Test-Path "$ProjectRoot\frontend\.env")) {
        Copy-Item "$ProjectRoot\frontend\.env.example" "$ProjectRoot\frontend\.env"
        Write-Host "프론트엔드 .env 파일이 생성되었습니다."
    }

    Write-Host "✅ 환경 변수 파일 설정 완료" -ForegroundColor Green
}

# MCP 서버 시작
function Start-MCPServer {
    Write-Host "`n[4] MCP 서버 시작..." -ForegroundColor Yellow

    Set-Location "$ProjectRoot\mcp-server"
    & ".\.venv\Scripts\Activate.ps1"

    Write-Host "MCP 서버를 백그라운드에서 시작합니다..."
    $mcpProcess = Start-Process -FilePath "python" -ArgumentList "app.py" -PassThru -WindowStyle Hidden
    $mcpProcess.Id | Out-File -FilePath ".mcp_server.pid" -Encoding utf8

    Write-Host "MCP 서버 PID: $($mcpProcess.Id)"

    # 서버 시작 대기
    Write-Host "MCP 서버 시작 대기 중..."
    Start-Sleep -Seconds 5

    # 헬스 체크
    try {
        $response = Invoke-WebRequest -Uri "http://localhost:9000/health" -UseBasicParsing -TimeoutSec 5
        if ($response.StatusCode -eq 200) {
            Write-Host "✅ MCP 서버가 성공적으로 시작되었습니다! (http://localhost:9000)" -ForegroundColor Green
            return $true
        }
    } catch {
        Write-Host "❌ MCP 서버 시작에 실패했습니다." -ForegroundColor Red
        return $false
    }
}

# 프론트엔드 시작
function Start-Frontend {
    Write-Host "`n[5] 프론트엔드 시작..." -ForegroundColor Yellow

    Set-Location "$ProjectRoot\frontend"

    Write-Host "프론트엔드를 백그라운드에서 시작합니다..."
    $frontendProcess = Start-Process -FilePath "npm" -ArgumentList "run", "dev" -PassThru -WindowStyle Hidden
    $frontendProcess.Id | Out-File -FilePath ".frontend.pid" -Encoding utf8

    Write-Host "프론트엔드 PID: $($frontendProcess.Id)"
    Write-Host "✅ 프론트엔드가 시작되었습니다! (http://localhost:3000)" -ForegroundColor Green
}

# 메인 실행 함수
function Main {
    Write-Host "시작 시간: $(Get-Date)" -ForegroundColor Cyan

    Setup-PythonEnv
    Setup-NodeEnv
    Setup-EnvFiles

    $mcpStarted = Start-MCPServer

    if ($mcpStarted) {
        Start-Frontend

        Write-Host "`n🎉 모든 서비스가 시작되었습니다!" -ForegroundColor Green
        Write-Host "📊 대시보드: http://localhost:3000" -ForegroundColor Cyan
        Write-Host "🔧 MCP API: http://localhost:9000" -ForegroundColor Cyan
        Write-Host "📚 API 문서: http://localhost:9000/docs" -ForegroundColor Cyan
        Write-Host ""
        Write-Host "서비스를 중지하려면 다음 명령을 사용하세요:" -ForegroundColor Yellow
        Write-Host ".\scripts\stop-servers.ps1" -ForegroundColor Yellow
        Write-Host ""
        Write-Host "아무 키나 누르면 스크립트가 종료됩니다..."
        $null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
    } else {
        Write-Host "❌ MCP 서버 시작에 실패하여 프론트엔드를 시작하지 않습니다." -ForegroundColor Red
        exit 1
    }
}

# 실행
Main