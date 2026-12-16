from dotenv import load_dotenv
load_dotenv()
import json
import streamlit as st
import pandas as pd
from agent import process_message, load_knowledge_base
from logger import log_event, read_events
from groq_client import is_groq_configured

st.set_page_config(page_title="Помощник первокурсника", page_icon="🎓", layout="wide")
st.title("🎓 Помощник первокурсника")
st.caption("Информационный помощник по типовым вопросам адаптации в университете.")
st.info("Это учебный прототип. Он не заменяет официальные ответы сотрудников и не знает правил конкретного вуза.")
st.caption("ИИ: Groq API подключён" if is_groq_configured() else "ИИ: не настроен — доступны ответы локальной базы знаний")

tab_chat, tab_kb, tab_report = st.tabs(["Чат с помощником", "База знаний", "Журнал и отчёт"])

with tab_chat:
    st.subheader("Задай свой вопрос")
    with st.form("question_form", clear_on_submit=True):
        message = st.text_area("Сообщение", placeholder="Например: где посмотреть расписание?", height=100)
        submitted = st.form_submit_button("Отправить")
    if submitted:
        if not message.strip():
            st.warning("Сначала введи вопрос.")
        else:
            result = process_message(message.strip())
            log_event(result)
            st.markdown(f"**Категория обращения:** {result['category']}")
            st.caption({"knowledge_base": "Источник: локальная база знаний", "groq": "Источник: Groq AI", "escalation": "Передача человеку", "fallback": "Локальный резервный ответ"}.get(result.get("source"), ""))
            st.markdown(result["answer"])
            if result["escalated"]:
                st.warning("Нужна помощь сотрудника. Не отправляй сюда пароли и другие секретные данные.")
            else:
                st.success("Ответ подготовлен.")
    st.caption("Примеры: «Как получить студенческий билет?», «Где найти аудиторию?», «Как оформить академический отпуск?»")

with tab_kb:
    st.subheader("База знаний")
    st.write("Ответы являются общими рекомендациями. Факты конкретного университета нужно проверять по официальным источникам.")
    kb = load_knowledge_base()
    st.write(f"Записей в базе: **{len(kb)}**")
    st.dataframe(pd.DataFrame([{"Вопрос": x["question"], "Ответ": x["answer"]} for x in kb]), use_container_width=True, hide_index=True)
    st.download_button("Скачать базу знаний JSON", data=json.dumps(kb, ensure_ascii=False, indent=2), file_name="knowledge_base.json", mime="application/json")

with tab_report:
    st.subheader("Журнал обращений")
    events = read_events()
    if not events:
        st.write("Пока обращений нет. Задай вопрос во вкладке «Чат с помощником».")
    else:
        df = pd.DataFrame(events)
        st.metric("Всего обращений", len(df))
        col1, col2 = st.columns(2)
        col1.metric("Передано сотруднику", int(df["escalated"].sum()))
        col2.metric("Найден ответ", int(df["matched"].sum()))
        if "source" in df.columns:
            st.write("Источники ответов")
            st.bar_chart(df["source"].value_counts())
        st.write("Распределение по категориям")
        st.bar_chart(df["category"].value_counts())
        st.dataframe(df.sort_values("timestamp", ascending=False), use_container_width=True, hide_index=True)
        st.download_button("Скачать журнал CSV", data=df.to_csv(index=False).encode("utf-8-sig"), file_name="events.csv", mime="text/csv")
