🤖 MCP + GPT 통합 대시보드 (fastmcp 기반 전용)

중요 원칙

모든 호출은 fastmcp를 통해서만 진행 (직접 SDK/HTTP 호출 금지)

현재 디렉토리의 HLI_AI_DEV_TOOL/ 모듈을 MCP 도구로 래핑

테스트/프론트엔드/백엔드 모두 fastmcp 단일 진입점 사용

🚀 제공 기능
1) 🔧 MCP 서버 (fastmcp)

HLI_AI_DEV_TOOL/ 내부의 파이썬 모듈/함수를 자동 스캔하여 MCP 도구로 등록

/tools(도구 목록), /mcp(JSON-RPC) 엔드포인트 제공

모든 백엔드 기능은 MCP 도구 호출로만 접근

2) 🧪 테스트 대시보드 (Frontend)

순수 MCP 호출 탭: JSON-RPC 파라미터로 도구 직접 실행

통합 플로우 탭: GPT 호출도 MCP 도구(gpt.chat)를 통해서만 실행 (직접 OpenAI/Anthropic 호출 금지)

로그/스트리밍 보기

3) 🔍 백엔드 게이트웨이 (선택)

필요 시 Nginx 등으로 MCP 서버/프론트엔드 프록시

(단, 게이트웨이도 MCP 서버 뒤에만 위치, 직접 서비스 호출 금지)

🧱 디렉토리 구조
dev-mcp/
├── HLI_AI_DEV_TOOL/          # 반드시 현재 디렉토리에 존재 (사용자 제공 내부 코드)
│   ├── __init__.py
│   ├── toc.py                # 예: detect_toc(...)
│   ├── spans.py              # 예: parse_layout_spans(...)
│   ├── content.py            # 예: read_range(...)
│   └── ...                   # 기타 유틸/모듈
├── mcp-server/               # fastmcp 기반 MCP 서버
│   ├── app.py                # MCP 서버 엔트리 (필수)
│   ├── tool_loader.py        # HLI_AI_DEV_TOOL → MCP 도구 자동등록
│   ├── requirements.txt
│   └── .env.example
├── frontend/                 # React 대시보드 (모든 호출은 MCP 경유)
│   ├── src/
│   ├── package.json
│   └── .env.example
├── scripts/
│   ├── start-servers.ps1
│   └── start-servers.sh
├── docker-compose.yml        # (옵션) 로컬 컨테이너 실행
└── README.md                 # (본 파일)

🛠️ 설치
0) 공통 전제

Python 3.11+

Node.js 18+

(선택) Docker 24+

1) MCP 서버 의존성
cd mcp-server
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate

pip install -r requirements.txt


mcp-server/requirements.txt 예시:

fastmcp>=0.3.0
fastapi>=0.111
uvicorn>=0.30
python-dotenv>=1.0
pydantic>=2.7

2) 프론트엔드 의존성
cd frontend
npm install

🔧 환경 변수
MCP 서버 (mcp-server/.env)
# 필수: MCP 서버 ID
MCP_ID=fastmcp

# (옵션) GPT 공급자 설정도 MCP 도구(gpt.chat) 내부에서만 사용
OPENAI_API_KEY=sk-xxx
GPT_MODEL=gpt-5-mini
PORT=9000
HOST=0.0.0.0

# HLI_AI_DEV_TOOL 경로(기본=상위 디렉토리의 HLI_AI_DEV_TOOL)
HLI_AI_DEV_TOOL_PATH=../HLI_AI_DEV_TOOL

프론트엔드 (frontend/.env)
VITE_MCP_BASE_URL=http://localhost:9000

▶️ 실행
자동 실행 (PowerShell)
.\scripts\start-servers.ps1

자동 실행 (bash)
bash ./scripts/start-servers.sh

수동 실행
# MCP 서버
cd mcp-server
source .venv/bin/activate    # 또는 .venv\Scripts\activate
uvicorn app:APP --host 0.0.0.0 --port 9000 --reload

# 프론트엔드
cd frontend
npm run dev

🌐 접속 주소

MCP Server: http://localhost:9000

GET /tools : 도구 목록

POST /mcp : JSON-RPC (예: {"method": "toc.detect_toc", "params": {...}})

Frontend: http://localhost:3000

🧩 MCP 서버 구현(핵심 코드)

절대 원칙: HLI_AI_DEV_TOOL/의 함수/모듈은 직접 호출 금지.
반드시 fastmcp로 도구 등록 → JSON-RPC 호출 흐름으로만 접근.

mcp-server/tool_loader.py
import importlib.util
import inspect
import os
from typing import Callable, Dict, Any, List

def load_tools_from_dir(base_path: str) -> List[Dict[str, Any]]:
    """
    HLI_AI_DEV_TOOL/ 에 있는 *.py 모듈을 스캔하고,
    '도구로 노출할 함수'들을 자동 수집해 MCP 도구 메타로 반환.
    공개 규칙 예:
      - 함수에 _mcp_expose = True 속성이 있거나
      - 함수명이 mcp_ 로 시작하면 도구로 등록
    """
    tools = []
    for fn in os.listdir(base_path):
        if not fn.endswith(".py") or fn.startswith("_"):
            continue
        mod_name = fn[:-3]
        mod_path = os.path.join(base_path, fn)

        spec = importlib.util.spec_from_file_location(mod_name, mod_path)
        module = importlib.util.module_from_spec(spec)  # type: ignore
        assert spec and spec.loader
        spec.loader.exec_module(module)                 # type: ignore

        for name, obj in inspect.getmembers(module, inspect.isfunction):
            qualify = getattr(obj, "_mcp_expose", False) or name.startswith("mcp_")
            if not qualify:
                continue
            # 간단한 시그니처 수집
            tools.append({
                "module": mod_name,
                "name": name,
                "callable": obj,
                "doc": inspect.getdoc(obj) or "",
            })
    return tools

mcp-server/app.py
import os
from fastapi import FastAPI
from pydantic import BaseModel
from typing import Any, Dict
from dotenv import load_dotenv
from tool_loader import load_tools_from_dir

# 1) 환경변수 로드
load_dotenv()
MCP_ID = os.getenv("MCP_ID", "fastmcp")
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
HLI_PATH = os.getenv("HLI_AI_DEV_TOOL_PATH", os.path.join(BASE_DIR, "..", "HLI_AI_DEV_TOOL"))

# 2) fastmcp 임포트
from fastmcp import MCPServer, Tool

APP = FastAPI(title=f"{MCP_ID} MCP Server")
server = MCPServer(server_id=MCP_ID)

# 3) HLI_AI_DEV_TOOL → fastmcp 도구 등록
tools_meta = load_tools_from_dir(HLI_PATH)

def _wrap_call(func):
    # 필요한 경우 입력 검증/예외 처리/타임아웃 래핑
    async def _runner(params: Dict[str, Any]) -> Any:
        return func(**(params or {}))
    return _runner

for meta in tools_meta:
    tool = Tool(
        name=f"{meta['module']}.{meta['name']}",  # 예: toc.mcp_detect
        description=meta["doc"] or f"HLI tool {meta['module']}.{meta['name']}",
        # fastmcp는 callable을 async로 기대 → 래퍼로 감쌈
        handler=_wrap_call(meta["callable"])
    )
    server.register_tool(tool)

# 4) (선택) GPT 호출도 MCP 도구로만 허용
from fastmcp import Tool
import os
from openai import OpenAI

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
GPT_MODEL = os.getenv("GPT_MODEL", "gpt-5-mini")

if OPENAI_API_KEY:
    client = OpenAI(api_key=OPENAI_API_KEY)

    async def gpt_chat(params: Dict[str, Any]) -> Dict[str, Any]:
        """
        { "messages": [{"role":"user","content":"..."}], "temperature":0 }
        """
        messages = params.get("messages", [])
        temperature = float(params.get("temperature", 0))
        resp = client.chat.completions.create(
            model=GPT_MODEL,
            messages=messages,
            temperature=temperature,
            stream=False,
        )
        return {"content": resp.choices[0].message.content}

    server.register_tool(Tool(name="gpt.chat", description="Chat via GPT (MCP only)", handler=gpt_chat))

# 5) FastAPI 라우팅
@APP.get("/tools")
async def list_tools():
    return {"server_id": MCP_ID, "tools": [t.name for t in server.list_tools()]}

class MCPRequest(BaseModel):
    method: str
    params: Dict[str, Any] | None = None

@APP.post("/mcp")
async def mcp_post(req: MCPRequest):
    # 모든 호출은 fastmcp 서버로 위임
    return await server.dispatch(req.method, req.params or {})


포인트

직접 HLI_AI_DEV_TOOL 함수 호출 금지 → 반드시 server.register_tool(...)로 등록 후 dispatch

GPT 호출도 반드시 gpt.chat MCP 도구로만 사용 (프론트/백엔드에서 직접 OpenAI 호출 금지)

🧪 테스트 시나리오
1) 도구 목록 확인
curl http://localhost:9000/tools
# {"server_id":"fastmcp","tools":["toc.mcp_detect","spans.mcp_parse_layout_spans","content.mcp_read_range","gpt.chat", ...]}

2) 특정 도구 호출 (예: toc.mcp_detect)
curl -X POST http://localhost:9000/mcp \
  -H "Content-Type: application/json" \
  -d '{"method":"toc.mcp_detect","params":{"doc_id":"hanwha_001","window":[0,1,2,3,4]}}'

3) GPT 호출도 MCP 경유
curl -X POST http://localhost:9000/mcp \
  -H "Content-Type: application/json" \
  -d '{"method":"gpt.chat","params":{"messages":[{"role":"user","content":"요약해줘"}]}}'

4) 프론트엔드에서 MCP 호출

VITE_MCP_BASE_URL 기준으로

도구 목록: GET /tools

호출: POST /mcp

“순수 MCP”, “복합 통합” 탭 모두 /mcp만 사용하도록 구현

🖥️ 프론트엔드 사용법

상단에서 OpenAI API 키 입력 UI 제거 (또는 비활성화)
→ GPT는 gpt.chat MCP 도구로만 호출

탭 안내

🔧 순수 MCP: method/params 입력 → /mcp 호출

🚀 복합 통합: 워크플로우 버튼 → 내부적으로 여러 MCP 도구 순차 호출

🐛 디버그: 요청/응답 JSON 실시간 출력

🧯 문제 해결

도구가 안 보임:

HLI_AI_DEV_TOOL/ 안의 함수에 func._mcp_expose = True 부여하거나 이름을 mcp_로 시작하도록 수정

HLI_AI_DEV_TOOL_PATH 경로 확인

직접 호출 흔적:

PR 리뷰 체크리스트에 “fastmcp 외 직접 호출 금지” 항목 추가

프론트엔드에서 OpenAI SDK/직접 REST 제거 (전부 /mcp만 사용)

JSON 파싱 오류:

프론트엔드 요청 payload를 그대로 디버그 패널에서 확인

✅ 체크리스트 (필수 준수)

 모든 기능 호출은 /mcp로만 (백엔드·프론트엔드 공통)

 HLI_AI_DEV_TOOL/ → fastmcp 도구 등록 후 사용

 GPT 호출도 gpt.chat MCP 도구로만

 /tools로 등록 현황 상시 확인

 테스트 탭은 직접 SDK 호출 없음

🤝 기여

HLI_AI_DEV_TOOL에 새 함수를 추가할 때:

def mcp_<name>(...) 혹은 func._mcp_expose = True

Docstring에 파라미터/예시 JSON 명시 → 프론트 자동 힌트로 활용

📄 라이선스

MIT (단, 내부 HLI_AI_DEV_TOOL/ 라이선스 정책은 사내 규정 준수)