from .db import get_engine
from sqlalchemy import text

EXPENSE_CATS = [
"Алкоголь","Здоровье, красота, гигиена","Кино, театры, музеи","Одежда","Подарки",
"Продукты","Прочее","Рестораны","Связь","Творчество, книги, обучение","Транспорт",
"Кредит","ЖКХ","Еда в офисе","Накопления","Фастфуд","Бензин","Бытовуха","Штрафы",
"Платные дороги","Wildberries","Ozon","Яндекс Маркет","Парковка","Техника"
]

INCOME_CATS = [
"Аванс","Зарплата","Премия","Дивиденды","Отпускные","Кэшбэк","Возврат долга",
"Выплата по командировке","Wildberries"
]

DEFAULT_HABITS = ["Чтение","Заполнение бюджета","Внесение калорий"]

def seed():
    eng = get_engine()
    with eng.begin() as conn:
        # users
        conn.exec_driver_sql("INSERT OR IGNORE INTO users (id, email, login, password, role) VALUES (1,'erik@example','erik','erik','user')")
        conn.exec_driver_sql("INSERT OR IGNORE INTO users (id, email, login, password, role) VALUES (2,'polina@example','polina','polina','user')")
        # categories
        for name in EXPENSE_CATS:
            conn.exec_driver_sql("INSERT OR IGNORE INTO categories (name,type) VALUES (?, 'expense')", (name,))
        for name in INCOME_CATS:
            conn.exec_driver_sql("INSERT OR IGNORE INTO categories (name,type) VALUES (?, 'income')", (name,))
        # habits for both users
        for u in ['erik','polina']:
            for h in DEFAULT_HABITS:
                conn.exec_driver_sql("INSERT OR IGNORE INTO habits (user,title,periodicity,target_per_period) VALUES (?,?, 'daily', 1)", (u,h))
