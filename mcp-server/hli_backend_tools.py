"""
HLI 백엔드 API를 호출하는 MCP 도구들
"""
import requests
import json
from typing import Dict, Any, List

HLI_BACKEND_URL = "http://localhost:8000"

async def get_health_status(params: Dict[str, Any]) -> Dict[str, Any]:
    """
    HLI 백엔드 서버의 헬스 상태를 확인합니다.
    """
    try:
        response = requests.get(f"{HLI_BACKEND_URL}/health", timeout=5)
        return {
            "status": "success",
            "data": response.json(),
            "api_status": "online" if response.status_code == 200 else "offline"
        }
    except Exception as e:
        return {
            "status": "error",
            "error": str(e),
            "api_status": "offline"
        }

async def get_users_list(params: Dict[str, Any]) -> Dict[str, Any]:
    """
    HLI 백엔드에서 사용자 목록을 가져옵니다.
    """
    try:
        response = requests.get(f"{HLI_BACKEND_URL}/api/users", timeout=10)
        response.raise_for_status()
        return {
            "status": "success",
            "data": response.json()
        }
    except Exception as e:
        return {
            "status": "error",
            "error": str(e),
            "data": []
        }

async def get_users_stats(params: Dict[str, Any]) -> Dict[str, Any]:
    """
    HLI 백엔드에서 사용자 통계를 가져옵니다.
    """
    try:
        # 실제 통계 API가 있다면 해당 엔드포인트 호출
        # 현재는 사용자 목록을 가져와서 통계 계산
        response = requests.get(f"{HLI_BACKEND_URL}/api/users", timeout=10)
        response.raise_for_status()
        users = response.json()

        if isinstance(users, list):
            total_users = len(users)
            active_users = len([u for u in users if u.get('is_active', False)])
            admin_users = len([u for u in users if u.get('role') == 'admin'])
            internal_dev_users = len([u for u in users if u.get('role') == 'internal_dev'])
            contractor_users = len([u for u in users if u.get('role') == 'contractor'])
        else:
            total_users = active_users = admin_users = internal_dev_users = contractor_users = 0

        return {
            "status": "success",
            "data": {
                "total_users": total_users,
                "active_users": active_users,
                "admin_users": admin_users,
                "internal_dev_users": internal_dev_users,
                "contractor_users": contractor_users
            }
        }
    except Exception as e:
        return {
            "status": "error",
            "error": str(e),
            "data": {
                "total_users": 0,
                "active_users": 0,
                "admin_users": 0,
                "internal_dev_users": 0,
                "contractor_users": 0
            }
        }

async def get_categories_list(params: Dict[str, Any]) -> Dict[str, Any]:
    """
    HLI 백엔드에서 카테고리 목록을 가져옵니다.
    """
    try:
        response = requests.get(f"{HLI_BACKEND_URL}/api/categories", timeout=10)
        response.raise_for_status()
        return {
            "status": "success",
            "data": response.json()
        }
    except Exception as e:
        return {
            "status": "error",
            "error": str(e),
            "data": []
        }

async def get_categories_stats(params: Dict[str, Any]) -> Dict[str, Any]:
    """
    HLI 백엔드에서 카테고리 통계를 가져옵니다.
    """
    try:
        response = requests.get(f"{HLI_BACKEND_URL}/api/categories", timeout=10)
        response.raise_for_status()
        categories = response.json()

        if isinstance(categories, list):
            total_categories = len(categories)
            active_categories = len([c for c in categories if c.get('is_active', True)])
        else:
            total_categories = active_categories = 0

        return {
            "status": "success",
            "data": {
                "total_categories": total_categories,
                "active_categories": active_categories
            }
        }
    except Exception as e:
        return {
            "status": "error",
            "error": str(e),
            "data": {
                "total_categories": 0,
                "active_categories": 0
            }
        }

async def get_guidelines_list(params: Dict[str, Any]) -> Dict[str, Any]:
    """
    HLI 백엔드에서 가이드라인 목록을 가져옵니다.
    """
    try:
        response = requests.get(f"{HLI_BACKEND_URL}/api/guidelines", timeout=10)
        response.raise_for_status()
        return {
            "status": "success",
            "data": response.json()
        }
    except Exception as e:
        return {
            "status": "error",
            "error": str(e),
            "data": []
        }

async def get_guidelines_stats(params: Dict[str, Any]) -> Dict[str, Any]:
    """
    HLI 백엔드에서 가이드라인 통계를 가져옵니다.
    """
    try:
        response = requests.get(f"{HLI_BACKEND_URL}/api/guidelines", timeout=10)
        response.raise_for_status()
        guidelines = response.json()

        if isinstance(guidelines, list):
            total_guidelines = len(guidelines)
            active_guidelines = len([g for g in guidelines if g.get('status') == 'active'])
            draft_guidelines = len([g for g in guidelines if g.get('status') == 'draft'])
        else:
            total_guidelines = active_guidelines = draft_guidelines = 0

        return {
            "status": "success",
            "data": {
                "total_guidelines": total_guidelines,
                "active_guidelines": active_guidelines,
                "draft_guidelines": draft_guidelines
            }
        }
    except Exception as e:
        return {
            "status": "error",
            "error": str(e),
            "data": {
                "total_guidelines": 0,
                "active_guidelines": 0,
                "draft_guidelines": 0
            }
        }

async def get_recent_guidelines(params: Dict[str, Any]) -> Dict[str, Any]:
    """
    HLI 백엔드에서 최근 가이드라인을 가져옵니다.
    """
    try:
        limit = params.get('limit', 5)
        response = requests.get(f"{HLI_BACKEND_URL}/api/guidelines", timeout=10)
        response.raise_for_status()
        guidelines = response.json()

        if isinstance(guidelines, list):
            # 업데이트 시간순으로 정렬하고 limit만큼 가져오기
            sorted_guidelines = sorted(
                guidelines,
                key=lambda x: x.get('updated_at', ''),
                reverse=True
            )[:limit]

            # 필요한 필드만 추출
            recent_guidelines = []
            for g in sorted_guidelines:
                recent_guidelines.append({
                    "id": g.get('id'),
                    "title": g.get('title'),
                    "status": g.get('status'),
                    "category_name": g.get('category_name'),
                    "updated_at": g.get('updated_at')
                })
        else:
            recent_guidelines = []

        return {
            "status": "success",
            "data": recent_guidelines
        }
    except Exception as e:
        return {
            "status": "error",
            "error": str(e),
            "data": []
        }