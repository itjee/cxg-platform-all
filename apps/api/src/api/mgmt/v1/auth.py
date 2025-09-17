from datetime import timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials

from src.models.manager.idam.user import UserLogin, Token, UserResponse
from src.services.manager.auth_service import AuthService, security
from src.core.config import settings

router = APIRouter()

@router.post("/login", response_model=Token)
async def login(user_credentials: UserLogin):
    """관리자 로그인"""
    user = await AuthService.authenticate_user(
        user_credentials.email, 
        user_credentials.password
    )
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # 토큰 만료 시간 설정 (Remember Me 체크 시 7일, 아니면 기본값)
    expires_delta = timedelta(days=7) if user_credentials.remember_me else None
    access_token = AuthService.create_access_token(
        data={"sub": str(user.id)}, expires_delta=expires_delta
    )
    
    expires_in = 7 * 24 * 60 * 60 if user_credentials.remember_me else settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    
    return Token(
        access_token=access_token,
        token_type="bearer",
        expires_in=expires_in,
        user=UserResponse(
            id=user.id,
            email=user.email,
            username=user.username,
            full_name=user.full_name,
            role=user.role,
            status=user.status,
            is_superuser=user.is_superuser,
            avatar_url=user.avatar_url,
            last_login_at=user.last_login_at,
            created_at=user.created_at
        )
    )

@router.post("/logout")
async def logout():
    """관리자 로그아웃 (클라이언트에서 토큰 삭제)"""
    return {"message": "Successfully logged out"}

@router.get("/me", response_model=UserResponse)
async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """현재 로그인한 사용자 정보"""
    user = await AuthService.verify_token(credentials)
    return UserResponse(
        id=user.id,
        email=user.email,
        username=user.username,
        full_name=user.full_name,
        role=user.role,
        status=user.status,
        is_superuser=user.is_superuser,
        avatar_url=user.avatar_url,
        last_login_at=user.last_login_at,
        created_at=user.created_at
    )

@router.post("/refresh")
async def refresh_token(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """토큰 갱신"""
    user = await AuthService.verify_token(credentials)
    
    access_token = AuthService.create_access_token(data={"sub": str(user.id)})
    
    return Token(
        access_token=access_token,
        token_type="bearer",
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        user=UserResponse(
            id=user.id,
            email=user.email,
            username=user.username,
            full_name=user.full_name,
            role=user.role,
            status=user.status,
            is_superuser=user.is_superuser,
            avatar_url=user.avatar_url,
            last_login_at=user.last_login_at,
            created_at=user.created_at
        )
    )