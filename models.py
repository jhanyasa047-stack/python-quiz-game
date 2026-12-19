from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


LETTERS = ["A", "B", "C", "D"]


@dataclass
class Question:
    text: str
    answer: str
    choices: list[str] | None = None

    @property
    def is_multiple_choice(self) -> bool:
        return bool(self.choices)

    def check(self, user_answer: str) -> bool:
        cleaned = user_answer.strip()
        if not cleaned:
            return False

        expected = self.answer.strip()

        if self.is_multiple_choice:
            cleaned_upper = cleaned.upper()
            expected_upper = expected.upper()

            if cleaned_upper == expected_upper:
                return True

            if expected_upper in LETTERS and self.choices:
                idx = LETTERS.index(expected_upper)
                if idx < len(self.choices):
                    return cleaned.lower() == self.choices[idx].strip().lower()
            return False

        return cleaned.lower() == expected.lower()


@dataclass
class Deck:
    deck_id: str
    title: str
    questions: list[Question] = field(default_factory=list)

    @classmethod
    def from_dict(cls, deck_id: str, data: dict[str, Any]) -> "Deck":
        raw_questions = data.get("questions", [])
        questions = [
            Question(
                text=item["text"],
                answer=item["answer"],
                choices=item.get("choices"),
            )
            for item in raw_questions
        ]
        return cls(
            deck_id=deck_id,
            title=data.get("title", deck_id),
            questions=questions,
        )


class QuizSession:
    def __init__(self, deck: Deck, questions: list[Question] | None = None):
        self.deck = deck
        self.questions = list(questions) if questions is not None else list(deck.questions)
        self.score = 0
        self.mistakes: list[Question] = []

    def record_answer(self, question: Question, user_answer: str) -> bool:
        is_correct = question.check(user_answer)
        if is_correct:
            self.score += 1
        else:
            self.mistakes.append(question)
        return is_correct

    def finish(self) -> dict[str, Any]:
        return {
            "deck": self.deck.deck_id,
            "score": self.score,
            "total": len(self.questions),
            "date": datetime.now().isoformat(),
        }