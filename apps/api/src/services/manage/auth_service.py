from datetime import datetime, timedelta
from typing import Optional
from fastapi import HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from passlib.context import CryptContext
from jose import JWTError, jwt
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update

from src.core.config import settings
from src.models.manager.idam.user import User, UserLogin, UserStatus
from src.core.database import get_db_session

# 패스워드 해싱
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
security = HTTPBearer()

class AuthService:
    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        """비밀번호 검증"""
        return pwd_context.verify(plain_password, hashed_password)
    
    @staticmethod
    def get_password_hash(password: str) -> str:
        """비밀번호 해싱"""
        return pwd_context.hash(password)
    
    @staticmethod
    def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
        """JWT 토큰 생성"""
        to_encode = data.copy()
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
        return encoded_jwt
    
    @staticmethod
    async def authenticate_user(email: str, password: str) -> Optional[User]:
        """사용자 인증"""
        async with get_db_session("manager") as db:
            # 사용자 조회
            stmt = select(User).where(User.email == email)
            result = await db.execute(stmt)
            user = result.scalar_one_or_none()
            
            if not user:
                return None
            
            # 계정 잠금 확인
            if user.locked_until and user.locked_until > datetime.utcnow():
                raise HTTPException(
                    status_code=status.HTTP_423_LOCKED,
                    detail="Account is locked due to multiple failed login attempts"
                )
            
            # 비밀번호 검증
            if not AuthService.verify_password(password, user.hashed_password):
                # 실패 횟수 증가
                await AuthService._increment_failed_attempts(db, user)
                return None
            
            # 계정 상태 확인
            if user.status != UserStatus.ACTIVE:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Account is not active"
                )
            
            # 로그인 성공 처리
            await AuthService._reset_failed_attempts(db, user)
            await AuthService._update_last_login(db, user)
            
            return user
    
    @staticmethod
    async def _increment_failed_attempts(db: AsyncSession, user: User):
        """실패 횟수 증가"""
        failed_attempts = user.failed_login_attempts + 1
        locked_until = None
        
        # 5회 실패 시 30분 잠금
        if failed_attempts >= 5:
            locked_until = datetime.utcnow() + timedelta(minutes=30)
        
        stmt = update(User).where(User.id == user.id).values(
            failed_login_attempts=failed_attempts,
            locked_until=locked_until,
            updated_at=datetime.utcnow()
        )
        await db.execute(stmt)
        await db.commit()
    
    @staticmethod
    async def _reset_failed_attempts(db: AsyncSession, user: User):
        """실패 횟수 초기화"""
        if user.failed_login_attempts > 0:
            stmt = update(User).where(User.id == user.id).values(
                failed_login_attempts=0,
                locked_until=None,
                updated_at=datetime.utcnow()
            )
            await db.execute(stmt)
            await db.commit()
    
    @staticmethod
    async def _update_last_login(db: AsyncSession, user: User):
        """마지막 로그인 시간 업데이트"""
        stmt = update(User).where(User.id == user.id).values(
            last_login_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        await db.execute(stmt)
        await db.commit()
    
    @staticmethod
    async def verify_token(credentials: HTTPAuthorizationCredentials) -> User:
        """JWT 토큰 검증"""
        try:
            payload = jwt.decode(credentials.credentials, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
            user_id: str = payload.get("sub")
            if user_id is None:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Could not validate credentials"
                )
        except JWTError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials"
            )
        
        async with get_db_session("manager") as db:
            user = await db.get(User, user_id)
            if user is None or user.status != UserStatus.ACTIVE:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Could not validate credentials"
                )
            return user