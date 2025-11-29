import random
from typing import List, Dict, Any
import html

# --- CONSTANTS ---
API_URL: str = "https://opentdb.com/api.php?amount=10&type=multiple"
APP_TITLE: str = "Trivia Quiz"
DEFAULT_USER: str = "Guest"
QUIZ_LIMIT_LONG: int = 10
QUIZ_LIMIT_SHORT: int = 5

DIFFICULTY_SCORES: Dict[str, int] = {
    "easy": 1,
    "medium": 2,
    "hard": 3
}

CATEGORIES: Dict[str, int] = {
    "Any Category": 0,
    "General Knowledge": 9,
    "Books": 10,
    "Films": 11,
    "Music": 12,
    "Sports": 21,
    "Geography": 22,
    "History": 23,
    "Science: Computers": 18,
    "Science: Gadgets": 30
}
DIFFICULTIES: List[str] = ["Any Difficulty", "easy", "medium", "hard"]

GIF_CORRECTO: List[str] = [
    "https://media0.giphy.com/media/v1.Y2lkPTc5MGI3NjExbHQ4cmV6bHl5ZWFndnk2cmNlZnRoN3lkMnh2eHdxcW5sbmIwdGpwayZlcD12MV9pbnRlcm5hbF9naWZfYnlfaWQmY3Q9Zw/20NMlHuEw1UcsJYgAA/giphy.gif",
    "https://media1.giphy.com/media/v1.Y2lkPTc5MGI3NjExbGNlc3ZjYWYwcGoxZW1nbWNpemY5NDQ3anQ0bG9qYzE3N2QzdDR5eiZlcD12MV9pbnRlcm5hbF9naWZfYnlfaWQmY3Q9Zw/NEvPzZ8bd1V4Y/giphy.gif",
    "https://media2.giphy.com/media/v1.Y2lkPTc5MGI3NjExMTVkM3RtcTFuZ3d5YmNwaWhlbzNmaWZndHZrend3d3NxcGw5Y2xrYSZlcD12MV9pbnRlcm5hbF9naWZfYnlfaWQmY3Q9Zw/pNpONEEg3pLIQ/giphy.gif",
    "https://media2.giphy.com/media/v1.Y2lkPTc5MGI3NjExMTVkM3RtcTFuZ3d5YmNwaWhlbzNmaWZndHZrend3d3NxcGw5Y2xrYSZlcD12MV9pbnRlcm5hbF9naWZfYnlfaWQmY3Q9Zw/pNpONEEg3pLIQ/giphy.gif",
    "https://media.giphy.com/media/v1.Y2lkPWVjZjA1ZTQ3OWJoeTVqanZscTVjdWpkZXoyemVzMWc5MXRlNmprMW45MHY1d2RncSZlcD12MV9naWZzX3NlYXJjaCZjdD1n/RLW9YEaSBfBMt79fm4/giphy.gif",
    "https://media.giphy.com/media/v1.Y2lkPWVjZjA1ZTQ3aWV6aGxxbXZjZzVxMXNmZXo0NWpsNnhqa2VpOWw0dWwxbG5yNWtlayZlcD12MV9naWZzX3NlYXJjaCZjdD1n/2wYYlHuEw1UcsJYgAA/giphy.gif",

    ]

GIF_INCORRECTO: List[str] = [
    "https://media.giphy.com/media/v1.Y2lkPTc5MGI3NjExNXVvcmhnZml4dHR3dDV2OTZraWFydWplMmhxdGJ4anI1am40cmY3bSZlcD12MV9naWZzX3NlYXJjaCZjdD1n/3oEjHW05hqOnZaRQ0o/giphy.gif",
    "https://media.giphy.com/media/v1.Y2lkPWVjZjA1ZTQ3ZTN3bm9xa2lsaWJuMW54bnpmczI1ZG8zOHlwOW50dXpnbDd5NjZsZCZlcD12MV9naWZzX3NlYXJjaCZjdD1n/ox0XTZD6N4SIg/giphy.gif",
    "https://media.giphy.com/media/v1.Y2lkPTc5MGI3NjExMW5mamJ1d3VhbWV3aGh5YnMyc2tldWwwNHM5ejFrbGdzZW1ucGRtYiZlcD12MV9naWZzX3NlYXJjaCZjdD1n/dJYoOVAWf2QkU/giphy.gif",
    "https://media.giphy.com/media/v1.Y2lkPTc5MGI3NjExMW5mamJ1d3VhbWV3aGh5YnMyc2tldWwwNHM5ejFrbGdzZW1ucGRtYiZlcD12MV9naWZzX3NlYXJjaCZjdD1n/l22ysLe54hZP0wubek/giphy.gif",
    "https://media.giphy.com/media/v1.Y2lkPTc5MGI3NjExNGZmcW94MGJtd2tvazh1cHg2aDE1a3d3aWx5NmczZTU5eXVzemI1NCZlcD12MV9naWZzX3NlYXJjaCZjdD1n/JYZ397GsFrFtu/giphy.gif",
    "https://media.giphy.com/media/v1.Y2lkPWVjZjA1ZTQ3emVibGpvMXM1c3FmdWsycXJzYWU5YnB6dDRnY3I4N2h4cGRueGJ2bSZlcD12MV9naWZzX3NlYXJjaCZjdD1n/wofftnAdDtx4s/giphy.gif",
]

TriviaData = Dict[str, Any]


class Question:
    def __init__(self, question: str, correct_answer: str, incorrect_answers: List[str], difficulty: str):
        self.question: str = question
        self.correct_answer: str = correct_answer
        self.all_options: List[str] = incorrect_answers + [correct_answer]
        random.shuffle(self.all_options)

        self.difficulty: str = difficulty
        self.points: int = DIFFICULTY_SCORES.get(difficulty, 1)

    def __repr__(self) -> str:
        return f"Question(Q: '{html.unescape(self.question[:60])}...', Pts: {self.points})"