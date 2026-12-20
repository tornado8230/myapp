# ЖУРНАЛ ЗАДАЧ — шаг 3: карточки задач и статусы
# Каждая задача в своей рамке, её можно отметить выполненной и вернуть в работу.
import json
from datetime import date
from pathlib import Path
from uuid import uuid4

import streamlit as st


DATA_FILE = Path.home() / ".task_journal" / "tasks.json"
CATEGORIES = ["Учёба", "Личное", "Проекты","Спорт", "Другое"]


def load_tasks():
    try:
        return json.loads(DATA_FILE.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return []


def save_tasks(tasks):
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    DATA_FILE.write_text(json.dumps(tasks, ensure_ascii=False, indent=2), encoding="utf-8")


def save_and_refresh(tasks):
    save_tasks(tasks)
    st.rerun()


def task_status(task, today):
    if task["completed_on"]:
        return "Выполнено"
    if task["due"] and task["due"] < today.isoformat():   # строки ГГГГ-ММ-ДД сравниваются как даты
        return "Просрочено"
    return "Открыто"


def show_add_form(tasks):
    st.subheader("Новая задача")
    with st.form("add_task", clear_on_submit=True):
        title = st.text_input("Название", max_chars=120, placeholder="Например, решить три задачи по физике")
        left, right = st.columns(2)
        category = left.selectbox("Категория", CATEGORIES)
        due = right.date_input("Срок (необязательно)", value=None, format="DD.MM.YYYY")
        submitted = st.form_submit_button("Добавить задачу", type="primary")

    if submitted:
        if not title.strip():
            st.warning("Введите название задачи.")
            return
        task = {
            "id": uuid4().hex,
            "title": title.strip(),
            "category": category,
            "due": due.isoformat() if due else None,
            "completed_on": None,
        }
        save_and_refresh([*tasks, task])


def show_task(task, tasks, today):
    status = task_status(task, today)
    task_id = task["id"]
    due = date.fromisoformat(task["due"]) if task["due"] else None
    deadline = due.strftime("%d.%m.%Y") if due else "Без срока"
    completed = task["completed_on"] is not None

    with st.container(border=True):
        st.text(task["title"])
        st.caption(f"{task['category']} · {deadline} · {status}")
        button_label = "Вернуть в работу" if completed else "Отметить выполненной"
        # key должен быть уникальным: у каждой задачи своя кнопка
        if st.button(button_label, key=f"status_{task_id}"):
            task["completed_on"] = None if completed else today.isoformat()
            save_and_refresh(tasks)

        with st.expander("изменить задачу"):
            with st.form(f"edit_{task_id}"):
                title = st.text_input("Название",value=task["title"],max_chars=120)
                category = st.selectbox("Категория", CATEGORIES,index=CATEGORIES.index(task["category"]))
                new_due = st.date_input("Срок (необязательно)", value=due, format="DD.MM.YYYY")  
                edited=st.form_submit_button("cохранить изменения")
            if edited:
                if title.strip():
                    task["title"]=title.strip()
                    task["category"]=category
                    task["due"]=new_due.isoformat() if new_due else None
                    save_and_refresh(tasks)
                else:
                    st.warning("введите название")
            confirm=st.checkbox("потверждаю удаление",key=f"confirm_{task_id}")
            if st.button("удалить задачу",key=f"delete_{task_id}",disabled=not confirm):
                save_and_refresh([item for item in tasks if item["id"]!=task_id])
                #ОСтановилься здесь


def show_tasks_tab():
    tasks = load_tasks()
    today = date.today()
    show_add_form(tasks)

    st.subheader("Список задач")
    if not tasks:
        st.caption("Добавьте первую задачу в форме выше.")
        return
    left,right =st.columns(2)
    selected_status=left.selectbox("статус",["Открытые","Просроченные","Выполненные","Все"])
    selected_category=right.selectbox("категория",[*CATEGORIES,"Все"])
    visible=[]
    
    
    for task in tasks:
        status=task_status(task,today)
        if selected_category!="Все"and task["category"]!=selected_category:
            continue
        if selected_status=="Открытые"and status=="Выполнено":
            continue
        if selected_status=="Просроченные" and status!="Просрочено":
            continue
        if selected_status=="Выполненные" and status !="Выполнено":
            continue
        visible.append(task)
        
    if not visible:
        st.caption("По этому филтру задачь нет")
    for task in visible:
        show_task(task, tasks, today)        


st.set_page_config(page_title="Журнал задач", page_icon="📋", layout="centered")
st.title("Журнал задач")

tasks_tab, = st.tabs(["Задачи"])
with tasks_tab:
    show_tasks_tab()
