#!/bin/bash

echo "🚀 FastMCP 시스템 시작 스크립트"
echo "================================"

# 색상 정의
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 현재 디렉토리 확인
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

echo -e "${BLUE}프로젝트 루트: $PROJECT_ROOT${NC}"

# Python 가상환경 확인 및 생성
setup_python_env() {
    echo -e "\n${YELLOW}[1] Python 환경 설정...${NC}"

    cd "$PROJECT_ROOT/mcp-server"

    if [ ! -d ".venv" ]; then
        echo "Python 가상환경 생성 중..."
        python3 -m venv .venv
    fi

    echo "가상환경 활성화..."
    source .venv/bin/activate

    echo "의존성 설치..."
    pip install -r requirements.txt

    echo -e "${GREEN}✅ Python 환경 설정 완료${NC}"
}

# Node.js 환경 설정
setup_node_env() {
    echo -e "\n${YELLOW}[2] Node.js 환경 설정...${NC}"

    cd "$PROJECT_ROOT/frontend"

    if [ ! -d "node_modules" ]; then
        echo "Node.js 의존성 설치 중..."
        npm install
    else
        echo "Node.js 의존성이 이미 설치되어 있습니다."
    fi

    echo -e "${GREEN}✅ Node.js 환경 설정 완료${NC}"
}

# 환경 변수 파일 복사
setup_env_files() {
    echo -e "\n${YELLOW}[3] 환경 변수 파일 설정...${NC}"

    # MCP 서버 환경 변수
    if [ ! -f "$PROJECT_ROOT/mcp-server/.env" ]; then
        cp "$PROJECT_ROOT/mcp-server/.env.example" "$PROJECT_ROOT/mcp-server/.env"
        echo "MCP 서버 .env 파일이 생성되었습니다."
        echo -e "${YELLOW}필요시 $PROJECT_ROOT/mcp-server/.env 파일을 수정하세요.${NC}"
    fi

    # 프론트엔드 환경 변수
    if [ ! -f "$PROJECT_ROOT/frontend/.env" ]; then
        cp "$PROJECT_ROOT/frontend/.env.example" "$PROJECT_ROOT/frontend/.env"
        echo "프론트엔드 .env 파일이 생성되었습니다."
    fi

    echo -e "${GREEN}✅ 환경 변수 파일 설정 완료${NC}"
}

# MCP 서버 시작
start_mcp_server() {
    echo -e "\n${YELLOW}[4] MCP 서버 시작...${NC}"

    cd "$PROJECT_ROOT/mcp-server"
    source .venv/bin/activate

    echo "MCP 서버를 백그라운드에서 시작합니다..."
    python app.py &
    MCP_PID=$!
    echo "MCP 서버 PID: $MCP_PID"
    echo $MCP_PID > .mcp_server.pid

    # 서버 시작 대기
    echo "MCP 서버 시작 대기 중..."
    sleep 5

    # 헬스 체크
    if curl -s http://localhost:9000/health > /dev/null; then
        echo -e "${GREEN}✅ MCP 서버가 성공적으로 시작되었습니다! (http://localhost:9000)${NC}"
    else
        echo -e "${RED}❌ MCP 서버 시작에 실패했습니다.${NC}"
        return 1
    fi
}

# 프론트엔드 시작
start_frontend() {
    echo -e "\n${YELLOW}[5] 프론트엔드 시작...${NC}"

    cd "$PROJECT_ROOT/frontend"

    echo "프론트엔드를 백그라운드에서 시작합니다..."
    npm run dev &
    FRONTEND_PID=$!
    echo "프론트엔드 PID: $FRONTEND_PID"
    echo $FRONTEND_PID > .frontend.pid

    echo -e "${GREEN}✅ 프론트엔드가 시작되었습니다! (http://localhost:3000)${NC}"
}

# 메인 실행 함수
main() {
    echo -e "${BLUE}시작 시간: $(date)${NC}"

    setup_python_env
    setup_node_env
    setup_env_files
    start_mcp_server

    if [ $? -eq 0 ]; then
        start_frontend

        echo -e "\n${GREEN}🎉 모든 서비스가 시작되었습니다!${NC}"
        echo -e "${BLUE}📊 대시보드: http://localhost:3000${NC}"
        echo -e "${BLUE}🔧 MCP API: http://localhost:9000${NC}"
        echo -e "${BLUE}📚 API 문서: http://localhost:9000/docs${NC}"
        echo ""
        echo -e "${YELLOW}서비스를 중지하려면 다음 명령을 사용하세요:${NC}"
        echo -e "${YELLOW}./scripts/stop-servers.sh${NC}"
        echo ""
        echo -e "${YELLOW}실시간 로그를 보려면:${NC}"
        echo -e "${YELLOW}tail -f mcp-server/app.log${NC}"
    else
        echo -e "${RED}❌ MCP 서버 시작에 실패하여 프론트엔드를 시작하지 않습니다.${NC}"
        exit 1
    fi
}

# Ctrl+C 처리
cleanup() {
    echo -e "\n${YELLOW}서비스 종료 중...${NC}"
    ./scripts/stop-servers.sh
    exit 0
}

trap cleanup INT

# 실행
main

# 백그라운드 프로세스 대기
wait