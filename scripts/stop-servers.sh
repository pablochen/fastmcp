#!/bin/bash

echo "🛑 FastMCP 시스템 종료 스크립트"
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

# MCP 서버 종료
stop_mcp_server() {
    echo -e "\n${YELLOW}MCP 서버 종료 중...${NC}"

    if [ -f "$PROJECT_ROOT/mcp-server/.mcp_server.pid" ]; then
        MCP_PID=$(cat "$PROJECT_ROOT/mcp-server/.mcp_server.pid")
        if ps -p $MCP_PID > /dev/null 2>&1; then
            kill $MCP_PID
            echo "MCP 서버 (PID: $MCP_PID) 종료됨"
        else
            echo "MCP 서버 프로세스가 이미 종료되었습니다."
        fi
        rm -f "$PROJECT_ROOT/mcp-server/.mcp_server.pid"
    else
        echo "MCP 서버 PID 파일이 없습니다."
    fi

    # 포트 9000을 사용하는 프로세스 강제 종료
    PORT_PROCESS=$(lsof -ti:9000)
    if [ ! -z "$PORT_PROCESS" ]; then
        echo "포트 9000을 사용하는 프로세스 종료: $PORT_PROCESS"
        kill -9 $PORT_PROCESS 2>/dev/null || true
    fi

    echo -e "${GREEN}✅ MCP 서버 종료 완료${NC}"
}

# 프론트엔드 종료
stop_frontend() {
    echo -e "\n${YELLOW}프론트엔드 종료 중...${NC}"

    if [ -f "$PROJECT_ROOT/frontend/.frontend.pid" ]; then
        FRONTEND_PID=$(cat "$PROJECT_ROOT/frontend/.frontend.pid")
        if ps -p $FRONTEND_PID > /dev/null 2>&1; then
            kill $FRONTEND_PID
            echo "프론트엔드 (PID: $FRONTEND_PID) 종료됨"
        else
            echo "프론트엔드 프로세스가 이미 종료되었습니다."
        fi
        rm -f "$PROJECT_ROOT/frontend/.frontend.pid"
    else
        echo "프론트엔드 PID 파일이 없습니다."
    fi

    # 포트 3000을 사용하는 프로세스 강제 종료
    PORT_PROCESS=$(lsof -ti:3000)
    if [ ! -z "$PORT_PROCESS" ]; then
        echo "포트 3000을 사용하는 프로세스 종료: $PORT_PROCESS"
        kill -9 $PORT_PROCESS 2>/dev/null || true
    fi

    echo -e "${GREEN}✅ 프론트엔드 종료 완료${NC}"
}

# 관련 프로세스 정리
cleanup_processes() {
    echo -e "\n${YELLOW}관련 프로세스 정리 중...${NC}"

    # Python uvicorn 프로세스 찾기 및 종료
    UVICORN_PIDS=$(pgrep -f "uvicorn.*app:APP" || true)
    if [ ! -z "$UVICORN_PIDS" ]; then
        echo "Uvicorn 프로세스 종료: $UVICORN_PIDS"
        echo $UVICORN_PIDS | xargs kill -9 2>/dev/null || true
    fi

    # Node.js 개발 서버 프로세스 찾기 및 종료
    NODE_PIDS=$(pgrep -f "vite.*dev" || true)
    if [ ! -z "$NODE_PIDS" ]; then
        echo "Node.js 개발 서버 종료: $NODE_PIDS"
        echo $NODE_PIDS | xargs kill -9 2>/dev/null || true
    fi

    echo -e "${GREEN}✅ 프로세스 정리 완료${NC}"
}

# 상태 확인
check_status() {
    echo -e "\n${YELLOW}서비스 상태 확인...${NC}"

    # 포트 9000 확인
    if lsof -ti:9000 > /dev/null 2>&1; then
        echo -e "${RED}❌ 포트 9000이 아직 사용 중입니다.${NC}"
    else
        echo -e "${GREEN}✅ 포트 9000이 해제되었습니다.${NC}"
    fi

    # 포트 3000 확인
    if lsof -ti:3000 > /dev/null 2>&1; then
        echo -e "${RED}❌ 포트 3000이 아직 사용 중입니다.${NC}"
    else
        echo -e "${GREEN}✅ 포트 3000이 해제되었습니다.${NC}"
    fi
}

# 메인 실행 함수
main() {
    echo -e "${BLUE}종료 시간: $(date)${NC}"

    stop_mcp_server
    stop_frontend
    cleanup_processes

    # 잠시 대기 후 상태 확인
    sleep 2
    check_status

    echo -e "\n${GREEN}🎉 모든 서비스가 종료되었습니다!${NC}"
}

# 실행
main