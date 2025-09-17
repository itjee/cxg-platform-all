from pydantic_settings import BaseSettings
from typing import List, Optional
import os

class Settings(BaseSettings):
    # 기본 설정
    DEBUG: bool = False
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "AI Business Platform"
    
    # 데이터베이스
    DATABASE_URL_MGMT: str = "postgresql://admin:cxg2025!!@cxg.tplinkdns.com/mgmt"
    DATABASE_URL_TNNT: str = "postgresql://admin:cxg2025!!@cxg.tplinkdns.com/tnnt"
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379"
    
    # 보안
    SECRET_KEY: str = os.getenv("SECRET_KEY", "your-secret-key-here")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # CORS
    ALLOWED_ORIGINS: List[str] = [
        "http://localhost:3100",  # mgmt-web
        "http://localhost:3200",  # tnnt-web
        "https://mgmt.yourdomain.com",
        "https://app.yourdomain.com"
    ]
    ALLOWED_HOSTS: List[str] = ["*"]
    
    # AI/ML
    OPENAI_API_KEY: Optional[str] = None
    ANTHROPIC_API_KEY: Optional[str] = None
    PINECONE_API_KEY: Optional[str] = None
    PINECONE_ENVIRONMENT: str = "us-west1-gcp"
    
    # 멀티테넌시
    DEFAULT_SCHEMA: str = "public"
    TENANT_HEADER: str = "X-Tenant-ID"
    
    # 파일 업로드
    MAX_FILE_SIZE: int = 50 * 1024 * 1024  # 50MB
    UPLOAD_DIR: str = "uploads"
    
    # 이메일
    SMTP_TLS: bool = True
    SMTP_PORT: Optional[int] = None
    SMTP_HOST: Optional[str] = None
    SMTP_USER: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    
    # 모니터링
    PROMETHEUS_ENABLED: bool = True
    JAEGER_ENABLED: bool = True

    @property
    def async_database_url(self) -> str:
        """asyncpg 호환 데이터베이스 URL 반환"""
        return self.DATABASE_URL.replace(
            "postgresql://", "postgresql+asyncpg://"
        )
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()