from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
import uvicorn

from .core.config import settings
from apps.api.src.core.middleware import (
    TenantMiddleware,
    LoggingMiddleware,
    SecurityMiddleware
)
from .api.mgmt.v1 import mgmt_router
from .api.tnnt.v1 import tnnt_router

# FastAPI 애플리케이션 생성
app = FastAPI(
    title="AI Business Platform API",
    description="통합 AI 기반 업무지원 플랫폼 API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# 미들웨어 설정
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(TrustedHostMiddleware, allowed_hosts=settings.ALLOWED_HOSTS)
app.add_middleware(TenantMiddleware)
app.add_middleware(LoggingMiddleware)
app.add_middleware(SecurityMiddleware)

# 라우터 등록
app.include_router(
    mgmt_router,
    prefix="/api/mgmt/v1",
    tags=["Management"]
)

app.include_router(
    tnnt_router,
    prefix="/api/tnnt/v1",
    tags=["Tenant"]
)

@app.get("/")
async def root():
    return {"message": "AI Business Platform API"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    uvicorn.run(
        "apps.api.src.main:app",
        host="0.0.0.0",
        port=8100,
        reload=settings.DEBUG
    )