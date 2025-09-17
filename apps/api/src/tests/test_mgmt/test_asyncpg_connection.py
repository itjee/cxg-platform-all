import asyncio
import asyncpg
from src.core.config import settings

async def test_asyncpg_connection():
    try:
        # 직접 asyncpg로 연결
        conn = await asyncpg.connect(settings.DATABASE_URL)
        
        # 버전 확인
        version = await conn.fetchval("SELECT version()")
        print(f"✅ PostgreSQL 연결 성공!")
        print(f"📋 버전: {version}")
        
        # 간단한 테스트 쿼리
        result = await conn.fetchval("SELECT 1 + 1")
        print(f"🧮 테스트 쿼리 결과: {result}")
        
        await conn.close()
        print("✅ 연결 테스트 완료!")
        
    except Exception as e:
        print(f"❌ 연결 실패: {e}")
        print("💡 확인사항:")
        print("   - 리눅스 PC PostgreSQL 실행 여부")
        print("   - IP 주소 및 포트 번호")
        print("   - 방화벽 설정")

if __name__ == "__main__":
    asyncio.run(test_asyncpg_connection())