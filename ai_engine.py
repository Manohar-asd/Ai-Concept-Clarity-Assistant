import random
import uuid
from datetime import datetime
from models import (
    RevisionContent,
    Question,
    Quiz,
    QuestionType,
    Language,
    DifficultyLevel,
    AnswerEvaluation,
)


class AIRevisionEngine:
    def __init__(self):
        pass

    def generate_revision_content(self, request):
        topic = request.topic
        difficulty = request.difficulty
        language = request.language

        # ---------------------------
        # Mock Explanation
        # ---------------------------
        explanation = f"""
### {topic} - Simplified Explanation ({difficulty.value})

{topic} is an important concept explained at {difficulty.value} level.

- Beginner: Focus on basic understanding.
- Intermediate: Connect theory with application.
- Advanced: Explore deeper mechanisms and edge cases.

Real-world Example:
Think of {topic} as something practical you see in daily life.
"""

        # ---------------------------
        # Mock Key Concepts (3-5 items)
        # ---------------------------
        key_concepts = [
            f"Core concept of {topic}",
            f"Applications of {topic}",
            f"Common mistakes in {topic}",
            f"Advanced thinking in {topic}",
        ]

        # ---------------------------
        # Mock Mnemonics (List!)
        # ---------------------------
        mnemonics = [
            f"Remember {topic} using C-A-M-A (Concept, Application, Mistakes, Advanced)"
        ]

        # ---------------------------
        # Mock Questions (Active Recall)
        # ---------------------------
        questions = []

        # MCQ
        questions.append(
            Question(
                question_id=str(uuid.uuid4()),
                question=f"What is the main idea behind {topic}?",
                question_type=QuestionType.MCQ,
                options=[
                    "Concept understanding",
                    "Random guess",
                    "Irrelevant detail",
                    "Memorization only",
                ],
                correct_answer="Concept understanding",
            )
        )

        # True/False
        questions.append(
            Question(
                question_id=str(uuid.uuid4()),
                question=f"{topic} only matters for exams.",
                question_type=QuestionType.TRUE_FALSE,
                options=["True", "False"],
                correct_answer="False",
            )
        )

        # Short Answer
        questions.append(
            Question(
                question_id=str(uuid.uuid4()),
                question=f"Explain {topic} in one sentence.",
                question_type=QuestionType.SHORT_ANSWER,
                options=None,
                correct_answer="Concept understanding explanation",
            )
        )

        return RevisionContent(
            topic=topic,
            summary=explanation.strip(),
            key_concepts=key_concepts,
            questions=questions,
            mnemonics=mnemonics,
            language=language,
        )

    def generate_quiz(self, request):
        """Generate a quiz with mixed question types"""
        topic = request.topic
        difficulty = request.difficulty
        language = request.language
        num_questions = max(5, min(request.num_questions, 15))

        questions = []

        for i in range(num_questions):
            question_type = random.choice(
                [QuestionType.MCQ, QuestionType.TRUE_FALSE, QuestionType.SHORT_ANSWER]
            )

            if question_type == QuestionType.MCQ:
                questions.append(
                    Question(
                        question_id=str(uuid.uuid4()),
                        question=f"What is a key concept of {topic}?",
                        question_type=QuestionType.MCQ,
                        options=[
                            "Core idea",
                            "Random guess",
                            "Irrelevant fact",
                            "Memorization only",
                        ],
                        correct_answer="Core idea",
                    )
                )

            elif question_type == QuestionType.TRUE_FALSE:
                questions.append(
                    Question(
                        question_id=str(uuid.uuid4()),
                        question=f"{topic} is only theoretical.",
                        question_type=QuestionType.TRUE_FALSE,
                        options=["True", "False"],
                        correct_answer="False",
                    )
                )

            else:  # SHORT_ANSWER
                questions.append(
                    Question(
                        question_id=str(uuid.uuid4()),
                        question=f"Explain {topic} briefly.",
                        question_type=QuestionType.SHORT_ANSWER,
                        options=None,
                        correct_answer="Basic explanation of the concept",
                    )
                )

        return Quiz(
            quiz_id=str(uuid.uuid4()),
            topic=topic,
            difficulty=difficulty,
            language=language,
            questions=questions,
            created_at=datetime.utcnow(),
        )

    def evaluate_answer(self, question, student_answer, correct_answer, question_type):
        """Smart evaluation logic with semantic matching"""
        from models import AnswerEvaluation
        
        # Handle empty answers
        if not student_answer or not student_answer.strip():
            return AnswerEvaluation(
                question_id="",  # Will be set by caller
                is_correct=False,
                feedback="No answer provided",
                similarity_score=0.0
            )
        
        student_answer = student_answer.strip().lower()
        correct_answer = correct_answer.strip().lower()
        
        # MCQ and TRUE_FALSE → strict match
        if question_type in [QuestionType.MCQ, QuestionType.TRUE_FALSE, "mcq", "true_false"]:
            is_correct = student_answer == correct_answer
            similarity_score = 1.0 if is_correct else 0.0
            feedback = "Correct!" if is_correct else f"Incorrect. Expected: {correct_answer}"
        
        # SHORT_ANSWER → similarity matching
        else:
            # Simple word overlap scoring
            student_words = set(student_answer.split())
            correct_words = set(correct_answer.split())
            
            if not correct_words:
                similarity_score = 0.0
            else:
                common_words = student_words & correct_words
                similarity_score = len(common_words) / len(correct_words)
            
            is_correct = similarity_score >= 0.5  # 50% overlap threshold
            
            if is_correct:
                feedback = f"Good answer! (Similarity: {similarity_score:.0%})"
            else:
                feedback = f"Needs improvement. Expected key concepts: {correct_answer}"
        
        return AnswerEvaluation(
            question_id="",  # Will be set by caller
            is_correct=is_correct,
            feedback=feedback,
            similarity_score=round(similarity_score, 2)
        )
