from fastapi import HTTPException, Request
from typing import Optional
import asyncio
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_db_session
from src.models.manager.tnnt.tenant import Tenant

class TenantResolver:
    """테넌트 해결자 - 요청에서 테넌트 정보를 추출하고 검증"""
    
    @staticmethod
    async def get_tenant_from_request(request: Request) -> Optional[Tenant]:
        """요청에서 테넌트 정보 추출"""
        # 헤더에서 테넌트 ID 추출
        tenant_id = request.headers.get("X-Tenant-ID")
        if not tenant_id:
            # 서브도메인에서 추출 (예: tenant1.yourdomain.com)
            host = request.headers.get("host", "")
            if "." in host:
                subdomain = host.split(".")[0]
                tenant_id = subdomain
        
        if not tenant_id:
            return None
            
        # 데이터베이스에서 테넌트 검증
        async with get_db_session("manager") as db:
            tenant = await db.get(Tenant, tenant_id)
            if not tenant or not tenant.is_active:
                raise HTTPException(
                    status_code=404,
                    detail="Tenant not found or inactive"
                )
            return tenant
    
    @staticmethod
    def get_tenant_schema(tenant_id: str) -> str:
        """테넌트 스키마명 생성"""
        return f"tenant_{tenant_id}"