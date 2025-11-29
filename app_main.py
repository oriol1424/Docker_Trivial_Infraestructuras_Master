import streamlit as st
import html
import pandas as pd
from typing import List, Dict, Any, Optional
import random
from quiz_logic.models import (
    CATEGORIES, DIFFICULTIES, DEFAULT_USER, QUIZ_LIMIT_LONG, QUIZ_LIMIT_SHORT,
    APP_TITLE, GIF_CORRECTO, GIF_INCORRECTO, Question
)
from quiz_logic.database import setup_db, get_ranking, save_score
from quiz_logic.etl import main_etl_process, extract_data


def initialize_session() -> None:
    if 'name_submitted' not in st.session_state:
        st.session_state['name_submitted']: bool = False

    if 'questions' not in st.session_state:
        main_etl_process(st.session_state, category_id=0, difficulty="Any Difficulty")

    if 'current_score' not in st.session_state:
        st.session_state['current_score']: int = 0

    if 'current_q_index' not in st.session_state:
        st.session_state['current_q_index']: int = 0

    if 'username' not in st.session_state:
        st.session_state['username']: str = DEFAULT_USER

    if 'quiz_length' not in st.session_state:
        st.session_state['quiz_length']: int = QUIZ_LIMIT_LONG

    if 'category_id' not in st.session_state:
        st.session_state['category_id']: int = 0

    if 'difficulty' not in st.session_state:
        st.session_state['difficulty']: str = "Any Difficulty"


def next_question() -> None:
    if st.session_state['current_q_index'] < st.session_state['quiz_length']:
        st.session_state['current_q_index'] += 1
    st.session_state.pop('answer_status', None)


def check_answer(user_answer: str, correct_answer: str, current_q: Question) -> None:
    if user_answer == correct_answer:
        st.session_state['current_score'] += current_q.points
        st.session_state['answer_status'] = "Correcta"
        st.session_state['feedback_url'] = random.choice(GIF_CORRECTO)
    else:
        st.session_state['answer_status'] = "Incorrecta"
        st.session_state['feedback_url'] = random.choice(GIF_INCORRECTO)


def start_quiz(name: str, length: int, category_id: int, difficulty: str):
    extract_data.clear()
    st.session_state['username'] = name
    st.session_state['quiz_length'] = length
    st.session_state['category_id'] = category_id
    st.session_state['difficulty'] = difficulty
    st.session_state['name_submitted'] = True
    st.session_state['current_score'] = 0
    st.session_state['current_q_index'] = 0

    main_etl_process(st.session_state, category_id, difficulty)
    st.rerun()

def quiz_app() -> None:
    st.set_page_config(page_title=APP_TITLE, layout="wide")
    st.title(APP_TITLE)

    initialize_session()
    conn = setup_db()

    st.sidebar.header("Status and Ranking")

    if conn:
        st.sidebar.subheader("Top Scores")
        ranking = get_ranking(conn)
        if ranking:
            st.sidebar.dataframe(pd.DataFrame(ranking), hide_index=True, use_container_width=True)
        else:
            st.sidebar.info("No scores saved yet.")
    else:
        st.sidebar.warning("Database not connected. Scores will not be saved.")

    if not st.session_state['name_submitted']:
        st.subheader("Welcome to the Trivia Quiz!")
        name_input = st.text_input("Enter your name or nickname:", value=st.session_state['username'])

        category_name = st.selectbox(
            "Select Category:",
            options=list(CATEGORIES.keys())
        )
        category_id = CATEGORIES[category_name]

        difficulty_input = st.selectbox(
            "Select Difficulty:",
            options=DIFFICULTIES
        )

        quiz_type = st.radio(
            "Select quiz duration:",
            ("Short Test (5 questions)", "Long Test (10 questions)")
        )

        length = QUIZ_LIMIT_SHORT if "Short" in quiz_type else QUIZ_LIMIT_LONG

        if st.button(f"Start {quiz_type} Now"):
            if name_input.strip() and name_input.strip() != DEFAULT_USER:
                start_quiz(name_input, length, category_id, difficulty_input)
            else:
                st.warning("Please enter a name to proceed.")

        return

    questions_data = st.session_state.get('questions', [])
    total_questions: int = st.session_state['quiz_length']
    current_index: int = st.session_state['current_q_index']

    st.sidebar.markdown(f"**User:** **{st.session_state['username']}**")
    st.sidebar.markdown(f"**Current Score:** {st.session_state['current_score']}")

    if not questions_data or len(questions_data) < total_questions:
        st.error("Could not load enough questions with the selected filters.")
        if st.button("Back to Configuration"):
            st.session_state['name_submitted'] = False
            st.session_state.pop('questions', None)
            st.rerun()
        return


    if current_index >= total_questions:
        st.subheader(f"Game Over, {st.session_state['username']}!")
        final_score = st.session_state['current_score']
        st.success(f"Your final score is: {final_score} points.")

        if conn and final_score > 0:
            save_score(conn, st.session_state['username'], final_score)
            st.info("Score saved to ranking.")

        if st.button("Start New Test"):
            for key in ['current_score', 'current_q_index', 'answer_status', 'name_submitted']:
                st.session_state.pop(key, None)
            st.rerun()
        return

    current_q = questions_data[current_index]

    st.header(f"Question {current_index + 1} of {total_questions} | Value: {current_q.points} points")
    st.subheader(html.unescape(current_q.question))

    if 'answer_status' in st.session_state:
        if st.session_state['answer_status'] == "Correcta":
            st.success(f"Correct Answer! You earned {current_q.points} points. 🎉")
        else:
            st.error(
                f"Incorrect Answer. The correct answer was: **{html.unescape(current_q.correct_answer)}**")
        feedback_url = st.session_state.get('feedback_url')
        if feedback_url:
            st.image(feedback_url, width=300)
        st.button("Next Question", on_click=next_question)

    else:
        options = current_q.all_options
        cols = st.columns(len(options))

        for i, option in enumerate(options):
            if cols[i].button(html.unescape(option), key=f"btn_{current_index}_{i}"):
                check_answer(option, current_q.correct_answer, current_q)
                st.rerun()


if __name__ == "__main__":
    quiz_app()