from db.session import engine
from sqlalchemy import text

conn = engine.connect()
conn.execute(text("UPDATE alembic_version SET version_num = 'da4b625725cc'"))
conn.commit()
conn.close()
print("OK")