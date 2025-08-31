from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
import os

DB_PATH = os.getenv("HOMEAPP_DB", "/data/homeapp.sqlite3")

def get_engine() -> Engine:
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    eng = create_engine(f"sqlite:///{DB_PATH}", future=True)
    return eng

SCHEMA_SQL = '''
PRAGMA journal_mode=WAL;
PRAGMA foreign_keys=ON;

CREATE TABLE IF NOT EXISTS users (
  id INTEGER PRIMARY KEY,
  email TEXT UNIQUE,
  login TEXT UNIQUE,
  password TEXT,
  role TEXT DEFAULT 'user'
);

CREATE TABLE IF NOT EXISTS categories (
  id INTEGER PRIMARY KEY,
  name TEXT NOT NULL,
  type TEXT CHECK(type in ('income','expense')) NOT NULL,
  UNIQUE(name, type)
);

CREATE TABLE IF NOT EXISTS transactions (
  id INTEGER PRIMARY KEY,
  user TEXT NOT NULL,
  happened_at TEXT NOT NULL,
  category_id INTEGER,
  amount REAL NOT NULL,
  note TEXT,
  FOREIGN KEY(category_id) REFERENCES categories(id)
);

CREATE TABLE IF NOT EXISTS habits (
  id INTEGER PRIMARY KEY,
  user TEXT NOT NULL,
  title TEXT NOT NULL,
  periodicity TEXT DEFAULT 'daily',
  target_per_period REAL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS habit_entries (
  id INTEGER PRIMARY KEY,
  habit_id INTEGER NOT NULL,
  date TEXT NOT NULL,
  value REAL DEFAULT 1,
  comment TEXT,
  FOREIGN KEY(habit_id) REFERENCES habits(id)
);
'''
