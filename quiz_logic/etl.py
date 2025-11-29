import requests
import streamlit as st
from typing import List, Any
from quiz_logic.models import TriviaData, Question, API_URL, CATEGORIES

@st.cache_data(ttl=3600)
def extract_data(category_id: int, difficulty: str, amount: int) -> List[TriviaData]:
    url: str = f"{API_URL}?amount={amount}&type=multiple"

    if category_id != 0:
        url += f"&category={category_id}"

    if difficulty != "Any Difficulty":
        url += f"&difficulty={difficulty.lower()}"

    try:
        response: requests.Response = requests.get(url)
        response.raise_for_status()
        data: Any = response.json()

        if data.get("response_code") != 0:
            return []

        raw_questions: List[TriviaData] = data.get("results", [])
        return raw_questions
    except requests.exceptions.RequestException as e:
        return []
    except Exception as e:
        return []

def transform_data(raw_data: List[TriviaData]) -> List[Question]:
    transformed_questions: List[Question] = []

    for q_json in raw_data:
        question_text: str = q_json.get('question', '')
        correct: str = q_json.get('correct_answer', '')
        incorrect: List[str] = q_json.get('incorrect_answers', [])
        difficulty: str = q_json.get('difficulty', 'easy')

        if question_text and correct and incorrect and difficulty:
            transformed_questions.append(Question(question_text, correct, incorrect, difficulty))

    return transformed_questions

def load_data_to_memory(question_list: List[Question], session_state: Any) -> None:
    session_state['questions'] = question_list

    if not question_list:
        session_state['load_success'] = False
    else:
        session_state['load_success'] = True

def main_etl_process(session_state: Any, category_id: int, difficulty: str) -> None:
    raw_questions_data: List[TriviaData] = extract_data(category_id, difficulty, amount=10)

    if not raw_questions_data:
        load_data_to_memory([], session_state)
        return

    transformed_sample: List[Question] = transform_data(raw_questions_data)
    load_data_to_memory(transformed_sample, session_state)