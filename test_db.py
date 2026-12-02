from app.database import engine
from sqlalchemy import text

try:
    with engine.connect() as conn:
        r = conn.execute(text("SELECT version()"))
        print("✅ Conectado:", r.scalar())
except Exception as e:
    print("❌ Error:", e)