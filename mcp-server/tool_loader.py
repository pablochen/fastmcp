import importlib.util
import inspect
import os
import sys
from typing import Callable, Dict, Any, List
import asyncio


def load_tools_from_dir(base_path: str) -> List[Dict[str, Any]]:
    """
    HLI_AI_DEV_TOOL/ 에 있는 *.py 모듈을 스캔하고,
    '도구로 노출할 함수'들을 자동 수집해 MCP 도구 메타로 반환.
    공개 규칙:
      - 함수에 _mcp_expose = True 속성이 있거나
      - 함수명이 mcp_ 로 시작하면 도구로 등록
    """
    tools = []

    if not os.path.exists(base_path):
        print(f"Warning: HLI_AI_DEV_TOOL path does not exist: {base_path}")
        return tools

    # HLI_AI_DEV_TOOL을 Python path에 추가
    if base_path not in sys.path:
        sys.path.insert(0, base_path)

    # 재귀적으로 모든 Python 파일 탐색
    for root, dirs, files in os.walk(base_path):
        # __pycache__ 등의 디렉토리 제외
        dirs[:] = [d for d in dirs if not d.startswith('__') and not d.startswith('.')]

        for file in files:
            if not file.endswith(".py") or file.startswith("_"):
                continue

            file_path = os.path.join(root, file)
            relative_path = os.path.relpath(file_path, base_path)

            # 모듈 이름 생성 (경로의 / 를 . 으로 변경)
            module_name = relative_path[:-3].replace(os.sep, ".")

            try:
                spec = importlib.util.spec_from_file_location(module_name, file_path)
                if spec is None or spec.loader is None:
                    continue

                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)

                # 모듈의 모든 함수 검사
                for name, obj in inspect.getmembers(module, inspect.isfunction):
                    # MCP 도구로 노출할 함수인지 확인
                    qualify = (
                        getattr(obj, "_mcp_expose", False) or
                        name.startswith("mcp_")
                    )

                    if not qualify:
                        continue

                    # 함수 시그니처 정보 수집
                    sig = inspect.signature(obj)
                    doc = inspect.getdoc(obj) or ""

                    tools.append({
                        "module": module_name,
                        "name": name,
                        "callable": obj,
                        "doc": doc,
                        "signature": sig,
                        "file_path": file_path,
                    })

                    print(f"Loaded MCP tool: {module_name}.{name}")

            except Exception as e:
                print(f"Error loading module {module_name} from {file_path}: {e}")
                continue

    print(f"Total tools loaded: {len(tools)}")
    return tools


def create_async_wrapper(func: Callable) -> Callable:
    """동기 함수를 비동기 함수로 래핑"""
    if asyncio.iscoroutinefunction(func):
        return func

    async def async_wrapper(params: Dict[str, Any]) -> Any:
        try:
            # 함수 시그니처에 맞게 파라미터 전달
            sig = inspect.signature(func)
            bound_args = sig.bind_partial(**params)
            bound_args.apply_defaults()

            # 동기 함수를 스레드풀에서 실행
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(None, func, *bound_args.args, **bound_args.kwargs)
            return result
        except Exception as e:
            print(f"Error executing function {func.__name__}: {e}")
            raise

    return async_wrapper