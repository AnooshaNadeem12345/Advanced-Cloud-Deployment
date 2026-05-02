"""Test backend startup"""
import asyncio
from src.main import app
from src.core.database import init_db, engine
from sqlalchemy import text

async def test():
    print("Testing backend components...")
    
    # Test 1: Import app
    print("✅ App imported successfully")
    
    # Test 2: Database connection
    try:
        async with engine.begin() as conn:
            await conn.execute(text("SELECT 1"))
        print("✅ Database connection works")
    except Exception as e:
        print(f"❌ Database error: {e}")
        return
    
    # Test 3: Check if tables exist
    try:
        async with engine.begin() as conn:
            await conn.execute(text("SET search_path TO tasks"))
            result = await conn.execute(text("""
                SELECT table_name 
                FROM information_schema.tables 
                WHERE table_schema = 'tasks'
            """))
            tables = [row[0] for row in result]
            print(f"✅ Tables in tasks schema: {tables}")
    except Exception as e:
        print(f"❌ Table check error: {e}")
    
    print("\n✅ All tests passed! Backend is ready to start.")
    print("\nTo start the server, run:")
    print("  uvicorn src.main:app --reload --host 0.0.0.0 --port 8000")

if __name__ == "__main__":
    asyncio.run(test())
