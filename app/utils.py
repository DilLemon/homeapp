import pandas as pd
from sqlalchemy import text
from .db import get_engine

def list_categories():
    eng = get_engine()
    with eng.begin() as c:
        res = c.exec_driver_sql("SELECT id,name,type FROM categories ORDER BY type,name").mappings().all()
    return res

def add_transaction(user, dt, category_id, amount, note):
    eng = get_engine()
    with eng.begin() as c:
        c.exec_driver_sql(
            "INSERT INTO transactions (user,happened_at,category_id,amount,note) VALUES (?,?,?,?,?)",
            (user, dt, category_id, amount, note))
        
def get_transactions(user=None, month=None):
    eng = get_engine()
    sql = "SELECT t.id,t.user,t.happened_at,t.amount,t.note,c.name as category,c.type as cat_type FROM transactions t LEFT JOIN categories c ON c.id=t.category_id WHERE 1=1"
    params = []
    if user and user != "all":
        sql += " AND t.user=?"
        params.append(user)
    if month:
        sql += " AND substr(t.happened_at,1,7)=?"
        params.append(month)
    sql += " ORDER BY t.happened_at DESC, t.id DESC"
    with eng.begin() as c:
        rows = c.exec_driver_sql(sql, tuple(params)).mappings().all()
    return pd.DataFrame(rows)

# removed(habit_id, date, value=1, comment=None):
    eng = get_engine()
    with eng.begin() as c:
        c.exec_driver_sql(
            "INSERT INTO habit_entries (habit_id,date,value,comment) VALUES (?,?,?,?)",
            (habit_id, date, value, comment))

# removed(user):
    eng = get_engine()
    with eng.begin() as c:
        rows = c.exec_driver_sql("SELECT id,title,periodicity,target_per_period FROM habits WHERE user=? ORDER BY id", (user,)).mappings().all()
    return rows

def export_csv():
    eng = get_engine()
    with eng.begin() as c:
        tx = c.exec_driver_sql("SELECT * FROM transactions").mappings().all()
        cats = c.exec_driver_sql("SELECT * FROM categories").mappings().all()
        return pd.DataFrame(tx), pd.DataFrame(cats)
