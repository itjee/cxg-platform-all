from fastapi import APIRouter

from . import auth, tenants, users, billing, monitoring, support, analytics, settings

mgmt_router = APIRouter()

# 관리자 API 라우터 등록
mgmt_router.include_router(auth.router, prefix="/auth", tags=["Auth"])
mgmt_router.include_router(tenants.router, prefix="/tenants", tags=["Tenants"])
mgmt_router.include_router(users.router, prefix="/users", tags=["Users"])
mgmt_router.include_router(billing.router, prefix="/billing", tags=["Billing"])
mgmt_router.include_router(monitoring.router, prefix="/monitoring", tags=["Monitoring"])
mgmt_router.include_router(support.router, prefix="/support", tags=["Support"])
mgmt_router.include_router(analytics.router, prefix="/analytics", tags=["Analytics"])
mgmt_router.include_router(settings.router, prefix="/settings", tags=["Settings"])