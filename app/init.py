from .db import get_engine, SCHEMA_SQL
from sqlalchemy import text

def ensure_schema():
    eng = get_engine()
    with eng.begin() as conn:
        for stmt in SCHEMA_SQL.split(';'):
            if stmt.strip():
                conn.exec_driver_sql(stmt + ';')
