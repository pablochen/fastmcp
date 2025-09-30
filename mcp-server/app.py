import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Any, Dict, Optional
from dotenv import load_dotenv
from tool_loader import load_tools_from_dir, create_async_wrapper

# 환경변수 로드
load_dotenv()

# 설정값들
MCP_ID = os.getenv("MCP_ID", "fastmcp")
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
HLI_PATH = os.getenv("HLI_AI_DEV_TOOL_PATH", os.path.join(BASE_DIR, "..", "HLI_AI_DEV_TOOL"))
PORT = int(os.getenv("PORT", "9000"))
HOST = os.getenv("HOST", "0.0.0.0")

# FastAPI 앱 초기화
APP = FastAPI(
    title=f"{MCP_ID} MCP Server",
    description="fastmcp 기반 MCP 서버 - HLI_AI_DEV_TOOL 통합",
    version="1.0.0"
)

# CORS 설정
APP.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 간단한 MCP 서버 대안 구현
class SimpleMCPServer:
    def __init__(self, server_id: str):
        self.server_id = server_id
        self.tools = {}

    def register_tool(self, name: str, description: str, handler):
        self.tools[name] = {
            "name": name,
            "description": description,
            "handler": handler
        }

    def list_tools(self):
        return list(self.tools.values())

    async def dispatch(self, method: str, params: Dict[str, Any] = None):
        # MCP 표준 프로토콜 메서드들 처리
        if params is None:
            params = {}

        if method == "tools/list":
            return {
                "tools": [
                    {
                        "name": tool["name"],
                        "description": tool["description"],
                        "inputSchema": {
                            "type": "object",
                            "properties": {},
                            "required": []
                        }
                    }
                    for tool in self.list_tools()
                ]
            }
        elif method == "tools/call":
            tool_name = params.get("name")
            tool_args = params.get("arguments", {})
            if tool_name not in self.tools:
                raise ValueError(f"Tool not found: {tool_name}")
            handler = self.tools[tool_name]["handler"]
            result = await handler(tool_args)
            return {
                "content": [
                    {
                        "type": "text",
                        "text": str(result)
                    }
                ]
            }
        else:
            # 일반 도구 호출 (기존 방식)
            if method not in self.tools:
                raise ValueError(f"Tool not found: {method}")
            handler = self.tools[method]["handler"]
            return await handler(params)

server = SimpleMCPServer(server_id=MCP_ID)
print(f"Simple MCP server initialized with ID: {MCP_ID}")

# HLI_AI_DEV_TOOL 도구들 로드 및 등록
tools_meta = load_tools_from_dir(HLI_PATH)

for meta in tools_meta:
    try:
        name = f"{meta['module']}.{meta['name']}"
        description = meta["doc"] or f"HLI tool {meta['module']}.{meta['name']}"
        handler = create_async_wrapper(meta["callable"])

        server.register_tool(name, description, handler)
        print(f"Registered tool: {name}")
    except Exception as e:
        print(f"Failed to register tool {meta['module']}.{meta['name']}: {e}")

# HLI 백엔드 도구들 추가
try:
    from hli_backend_tools import (
        get_health_status,
        get_users_list,
        get_users_stats,
        get_categories_list,
        get_categories_stats,
        get_guidelines_list,
        get_guidelines_stats,
        get_recent_guidelines
    )

    # HLI 백엔드 도구들 등록
    hli_tools = [
        ("hli.health_status", "HLI 백엔드 서버 헬스 상태 확인", get_health_status),
        ("hli.users.list", "HLI 백엔드에서 사용자 목록 가져오기", get_users_list),
        ("hli.users.stats", "HLI 백엔드에서 사용자 통계 가져오기", get_users_stats),
        ("hli.categories.list", "HLI 백엔드에서 카테고리 목록 가져오기", get_categories_list),
        ("hli.categories.stats", "HLI 백엔드에서 카테고리 통계 가져오기", get_categories_stats),
        ("hli.guidelines.list", "HLI 백엔드에서 가이드라인 목록 가져오기", get_guidelines_list),
        ("hli.guidelines.stats", "HLI 백엔드에서 가이드라인 통계 가져오기", get_guidelines_stats),
        ("hli.guidelines.recent", "HLI 백엔드에서 최근 가이드라인 가져오기", get_recent_guidelines),
    ]

    for name, description, handler in hli_tools:
        server.register_tool(name, description, handler)
        print(f"Registered HLI tool: {name}")

except ImportError as e:
    print(f"Warning: HLI backend tools not loaded: {e}")
except Exception as e:
    print(f"Error loading HLI backend tools: {e}")

# GPT 호출 도구 추가 (선택사항)
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
GPT_MODEL = os.getenv("GPT_MODEL", "gpt-4o-mini")

if OPENAI_API_KEY:
    try:
        from openai import OpenAI
        client = OpenAI(api_key=OPENAI_API_KEY)

        async def gpt_chat(params: Dict[str, Any]) -> Dict[str, Any]:
            """
            GPT 채팅 도구
            params: {
                "messages": [{"role":"user","content":"..."}],
                "temperature": 0.7,
                "max_tokens": 1000
            }
            """
            messages = params.get("messages", [])
            temperature = float(params.get("temperature", 0.7))
            max_tokens = params.get("max_tokens", 1000)

            if not messages:
                raise ValueError("messages parameter is required")

            try:
                resp = client.chat.completions.create(
                    model=GPT_MODEL,
                    messages=messages,
                    temperature=temperature,
                    max_tokens=max_tokens,
                    stream=False,
                )
                return {
                    "content": resp.choices[0].message.content,
                    "usage": resp.usage.model_dump() if resp.usage else None
                }
            except Exception as e:
                raise HTTPException(status_code=500, detail=f"GPT API error: {str(e)}")

        server.register_tool(
            "gpt.chat",
            "Chat via GPT (MCP only)",
            gpt_chat
        )
        print("GPT chat tool registered")
    except ImportError:
        print("Warning: OpenAI not installed. GPT functionality disabled.")

# API 모델 정의
class MCPRequest(BaseModel):
    method: str
    params: Optional[Dict[str, Any]] = None

class HealthResponse(BaseModel):
    status: str
    server_id: str
    tools_count: int
    hli_path: str

# API 엔드포인트들
@APP.get("/", tags=["System"])
async def root():
    """루트 엔드포인트"""
    return {
        "message": f"Welcome to {MCP_ID} MCP Server",
        "docs": "/docs",
        "tools": "/tools",
        "mcp": "/mcp"
    }

@APP.get("/health", response_model=HealthResponse, tags=["System"])
async def health_check():
    """헬스 체크"""
    tools_count = len(server.list_tools()) if server else 0
    return HealthResponse(
        status="healthy",
        server_id=MCP_ID,
        tools_count=tools_count,
        hli_path=HLI_PATH
    )

@APP.get("/tools", tags=["MCP"])
async def list_tools():
    """등록된 도구 목록 조회"""
    if not server:
        raise HTTPException(status_code=500, detail="MCP server not initialized")

    tools = []
    for tool in server.list_tools():
        tools.append({
            "name": tool["name"],
            "description": tool["description"]
        })

    return {
        "server_id": MCP_ID,
        "tools": tools,
        "count": len(tools)
    }

@APP.post("/mcp", tags=["MCP"])
async def mcp_dispatch(req: MCPRequest):
    """MCP 도구 호출"""
    if not server:
        raise HTTPException(status_code=500, detail="MCP server not initialized")

    try:
        result = await server.dispatch(req.method, req.params or {})
        return {
            "method": req.method,
            "result": result,
            "success": True
        }
    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail={
                "error": str(e),
                "method": req.method,
                "params": req.params,
                "success": False
            }
        )

# 서버 실행을 위한 엔트리포인트
if __name__ == "__main__":
    import uvicorn
    print(f"Starting MCP server on {HOST}:{PORT}")
    print(f"HLI_AI_DEV_TOOL path: {HLI_PATH}")
    print(f"Docs available at: http://{HOST}:{PORT}/docs")

    uvicorn.run(
        "app:APP",
        host=HOST,
        port=PORT,
        reload=True,
        log_level="info"
    )