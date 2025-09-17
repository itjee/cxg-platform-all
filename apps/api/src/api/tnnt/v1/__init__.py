from fastapi import APIRouter

from . import (
    auth, master_data, procurement, sales, inventory, logistics,
    customer_service, after_service, finance, analytics, workflow,
    system, ai_assistant
)

tnnt_router = APIRouter()

# 테넌트 API 라우터 등록
tnnt_router.include_router(auth.router, prefix="/auth", tags=["Auth"])
tnnt_router.include_router(adm.router, prefix="/adm", tags=["Master Data"])
tnnt_router.include_router(psm.router, prefix="/psm", tags=["Procurement"])
tnnt_router.include_router(srm.router, prefix="/srm", tags=["Sales"])
tnnt_router.include_router(ivm.router, prefix="/ivm", tags=["Inventory"])
tnnt_router.include_router(lwm.router, prefix="/lwm", tags=["Logistics"])
tnnt_router.include_router(csm.router, prefix="/csm", tags=["Customer Service"])
tnnt_router.include_router(asm.router, prefix="/asm", tags=["After Service"])
tnnt_router.include_router(fim.router, prefix="/fim", tags=["Finance"])
tnnt_router.include_router(bim.router, prefix="/bim", tags=["Analytics"])
tnnt_router.include_router(workflow.router, prefix="/workflow", tags=["Workflow"])
tnnt_router.include_router(sys.router, prefix="/sys", tags=["System"])
tnnt_router.include_router(aix.router, prefix="/aix", tags=["AI Assistant"])