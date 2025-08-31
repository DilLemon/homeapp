import streamlit as st
import pandas as pd
from app.init import ensure_schema
from app.seed import seed
from app.utils import list_categories, add_transaction, get_transactions, export_csv
from app.db import get_engine
from datetime import date

st.set_page_config(page_title="HomeApp (Streamlit)", layout="wide")

# Bootstrapping
ensure_schema()
seed()

# Simple login (for LAN, demo level). In prod use proper auth.
if "user" not in st.session_state:
    st.session_state.user = None

def login_form():
    st.markdown("### Вход")
    login = st.text_input("Логин", value="erik")
    pwd = st.text_input("Пароль", type="password", value="erik")
    if st.button("Войти", type="primary"):
        # naive
        if (login, pwd) in [("erik","erik"),("polina","polina")]:
            st.session_state.user = login
            st.rerun()
        else:
            st.error("Неверный логин или пароль")

if st.session_state.user is None:
    login_form()
    st.stop()

st.sidebar.success(f"Вы вошли как **{st.session_state.user}**")
if st.sidebar.button("Выйти"):
    st.session_state.user = None
    st.rerun()

tabs = st.tabs(["➕ Добавить", "📓 Транзакции", "📈 Аналитика", "⬆️ Импорт", "⬇️ Экспорт"])

# Add tab
with tabs[0]:
    st.subheader("Новая транзакция")
    cats = list_categories()
    # разделим список на расходы/доходы
    exp = [c for c in cats if c['type']=="expense"]
    inc = [c for c in cats if c['type']=="income"]
    grouped = {"Расходы": exp, "Доходы": inc}
    # красивый комбобокс с заголовками
    options = []
    for header, lst in grouped.items():
        options.append(f"── {header} ──")
        options.extend([f"{c['name']} [{c['type']}]" for c in lst])
    # карта
    name2id = {f"{c['name']} [{c['type']}]": c['id'] for c in cats}
    dt = st.date_input("Дата", date.today())
    sel = st.selectbox("Категория", options, index=1)
    while sel.startswith("──"):
        st.warning("Выбери конкретную категорию ниже заголовка")
        sel = st.selectbox("Категория", options, index=1, key="sel2")
    amount = st.number_input("Сумма (руб.)", step=1.0, format="%.2f")
    note = st.text_input("Заметка", "")
    if st.button("Сохранить транзакцию"):
        add_transaction(st.session_state.user, dt.isoformat(), name2id[sel], amount, note)
        st.success("Сохранено")
        
# Transactions tab
with tabs[1]:
    st.subheader("Транзакции")
    col1, col2 = st.columns(2)
    with col1:
        who = st.selectbox("Пользователь", ["all","erik","polina"], index=0)
    with col2:
        month = st.text_input("Месяц (YYYY-MM)", value=pd.Timestamp.today().strftime("%Y-%m"))
    df = get_transactions(user=who, month=month if month else None)
    st.dataframe(df, use_container_width=True, height=420)
    st.caption("Подсказка: фильтр по пользователю и месяцу")

# Analytics tab
with tabs[2]:
    st.subheader("Аналитика")
    df_all = get_transactions(user="all")
    if df_all.empty:
        st.info("Пока нет данных")
    else:
        # Личные/общие
        scope = st.radio("Диапазон анализа", ["Личные", "Сводный (оба)"], horizontal=True)
        if scope == "Личные":
            who = st.selectbox("Пользователь", ["erik","polina"], index=0, key="an_who")
            df = df_all[df_all["user"]==who]
            c1, c2 = st.columns(2)
            with c1:
                st.markdown(f"**Топ категорий (расходы) — {who}**")
                exp = df[df["cat_type"]=="expense"]
                if exp.empty:
                    st.info("Нет расходов")
                else:
                    pie = exp.groupby("category")["amount"].sum().sort_values(ascending=False).head(10)
                    st.plotly_chart({
                        "data": [{"type":"pie","labels":pie.index.tolist(),"values":pie.values.tolist()}],
                        "layout": {"margin":{"l":20,"r":20,"t":20,"b":20}}
                    }, use_container_width=True)
            with c2:
                st.markdown("**Тренд по месяцам (доходы/расходы)**")
                df["month"] = df["happened_at"].str.slice(0,7)
                trend = df.groupby(["month","cat_type"])["amount"].sum().reset_index()
                traces = []
                for t in ["income","expense"]:
                    sub = trend[trend["cat_type"]==t]
                    traces.append({"type":"bar","name":t,"x":sub["month"],"y":sub["amount"]})
                fig = {"data":traces, "layout":{"barmode":"group","margin":{"l":20,"r":20,"t":20,"b":40}}}
                st.plotly_chart(fig, use_container_width=True)
        else:
            # Сводный: оба пользователя
            df = df_all.copy()
            c1, c2 = st.columns(2)
            with c1:
                st.markdown("**Сводный пирог расходов по категориям (оба пользователя)**")
                exp = df[df["cat_type"]=="expense"]
                pie = exp.groupby("category")["amount"].sum().sort_values(ascending=False).head(12)
                st.plotly_chart({
                    "data": [{"type":"pie","labels":pie.index.tolist(),"values":pie.values.tolist()}],
                    "layout": {"margin":{"l":20,"r":20,"t":20,"b":20}}
                }, use_container_width=True)
            with c2:
                st.markdown("**Сравнение по категориям: Эрик vs Полина (стек столбцы)**")
                pivot = exp.pivot_table(index="category", columns="user", values="amount", aggfunc="sum").fillna(0)
                # взять топ по сумме
                pivot = pivot.assign(total=pivot.sum(axis=1)).sort_values("total", ascending=False).head(12).drop(columns=["total"])
                traces = []
                for u in ["erik","polina"]:
                    if u in pivot.columns:
                        traces.append({"type":"bar","name":u,"x":pivot.index.tolist(),"y":pivot[u].tolist()})
                fig = {"data":traces, "layout":{"barmode":"stack","margin":{"l":20,"r":20,"t":20,"b":120}}}
                st.plotly_chart(fig, use_container_width=True)


# Import
with tabs[3]:
    st.subheader("Импорт из Excel/CSV")
    st.write("Ваш формат поддержан: **отдельные колонки для Дохода/Категории дохода** и **Расхода/Категории расхода** на одном листе.")
    f = st.file_uploader("Загрузите файл", type=["xlsx","xls","csv"])
    if f is not None:
        try:
            # 1) Читаем файл
            if f.name.endswith(".csv"):
                df = pd.read_csv(f)
                header_info = "CSV"
            else:
                xls = pd.ExcelFile(f)
                sheet = st.selectbox("Лист Excel", xls.sheet_names)
                header_row = st.number_input("Строка заголовков (0 = нет заголовков)", min_value=0, max_value=100, value=1)
                use_header = None if header_row == 0 else header_row - 1
                df = pd.read_excel(xls, sheet_name=sheet, header=use_header)
                if header_row == 0:
                    df.columns = [chr(65+i) for i in range(len(df.columns))]  # A,B,C...
                header_info = f"Лист: {sheet}"
            st.write("Обнаружены колонки:", list(df.columns))

            # 2) Мэппинг колонок
            cols = list(df.columns)
            c1, c2 = st.columns(2)
            with c1:
                col_date = st.selectbox("Колонка с Датой", options=cols)
                col_inc_amt = st.selectbox("Колонка с Суммой дохода", options=["", *cols])
                col_inc_cat = st.selectbox("Колонка с Категорией дохода", options=["", *cols])
            with c2:
                col_exp_amt = st.selectbox("Колонка с Суммой расхода", options=["", *cols])
                col_exp_cat = st.selectbox("Колонка с Категорией расхода", options=["", *cols])
                col_note = st.selectbox("Колонка с Примечанием (необязательно)", options=["", *cols])

            st.caption("Можно заполнять только доходную или только расходную часть — пустые поля будут пропущены.")

            # 3) Импорт
            if st.button("Импортировать строки как транзакции"):
                from app.utils import list_categories
                cats = list_categories()
                # Разрешаем выбирать категории по имени без типа; если не найдена — Прочее соответствующего типа
                name_to_id_income = {c["name"]: c["id"] for c in cats if c["type"]=="income"}
                name_to_id_expense = {c["name"]: c["id"] for c in cats if c["type"]=="expense"}

                imported = 0
                eng = get_engine()
                with eng.begin() as c:
                    for _, row in df.iterrows():
                        dt = pd.to_datetime(row[col_date]).date().isoformat()
                        note = str(row[col_note]) if col_note else ""

                        # Доход
                        if col_inc_amt and col_inc_amt != "":
                            try:
                                amt = float(row[col_inc_amt])
                                if abs(amt) > 0:
                                    cat_name = str(row[col_inc_cat]).strip() if col_inc_cat else ""
                                    if cat_name not in name_to_id_income:
                                        cat_name = "Прочее"  # если нет явной — в Прочее
                                        # если нет Прочее в доходах, fallback: первая доходная
                                        if cat_name not in name_to_id_income and name_to_id_income:
                                            cat_id = list(name_to_id_income.values())[0]
                                        else:
                                            cat_id = name_to_id_income.get(cat_name)
                                    else:
                                        cat_id = name_to_id_income[cat_name]
                                    c.exec_driver_sql(
                                        "INSERT INTO transactions (user,happened_at,category_id,amount,note) VALUES (?,?,?,?,?)",
                                        (st.session_state.user, dt, cat_id, amt, note)
                                    )
                                    imported += 1
                            except Exception:
                                pass

                        # Расход
                        if col_exp_amt and col_exp_amt != "":
                            try:
                                amt = float(row[col_exp_amt])
                                if abs(amt) > 0:
                                    cat_name = str(row[col_exp_cat]).strip() if col_exp_cat else ""
                                    if cat_name not in name_to_id_expense:
                                        cat_name = "Прочее"
                                        if cat_name not in name_to_id_expense and name_to_id_expense:
                                            cat_id = list(name_to_id_expense.values())[0]
                                        else:
                                            cat_id = name_to_id_expense.get(cat_name)
                                    else:
                                        cat_id = name_to_id_expense[cat_name]
                                    c.exec_driver_sql(
                                        "INSERT INTO transactions (user,happened_at,category_id,amount,note) VALUES (?,?,?,?,?)",
                                        (st.session_state.user, dt, cat_id, amt, note)
                                    )
                                    imported += 1
                            except Exception:
                                pass

                st.success(f"Импортировано записей: {imported}")
        except Exception as e:
            st.error(f"Ошибка импорта: {e}")
# Export
with tabs[4]:
    st.subheader("Экспорт")
    tx, cats = export_csv()
    c1, c2 = st.columns(2)
    with c1:
        st.download_button("Экспорт транзакций (CSV)", data=tx.to_csv(index=False).encode("utf-8"), file_name="transactions.csv", mime="text/csv")
    with c2:
        st.download_button("Экспорт категорий (CSV)", data=cats.to_csv(index=False).encode("utf-8"), file_name="categories.csv", mime="text/csv")
