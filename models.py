from pydantic import BaseModel
from typing import List, Optional, Dict
from enum import Enum
from datetime import datetime


# -------------------------
# ENUMS
# -------------------------

class Language(str, Enum):
    ENGLISH = "english"
    HINDI = "hindi"
    HINGLISH = "hinglish"
    TAMIL = "tamil"
    TELUGU = "telugu"
    BENGALI = "bengali"


class DifficultyLevel(str, Enum):
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"


class QuestionType(str, Enum):
    MCQ = "mcq"
    SHORT_ANSWER = "short_answer"
    TRUE_FALSE = "true_false"


# -------------------------
# REQUEST MODELS
# -------------------------

class RevisionRequest(BaseModel):
    topic: str
    language: Language = Language.ENGLISH
    difficulty: DifficultyLevel = DifficultyLevel.INTERMEDIATE
    student_id: Optional[str] = None


class QuizRequest(BaseModel):
    topic: str
    difficulty: DifficultyLevel
    language: Language
    num_questions: int = 10
    student_id: str


class QuizResponse(BaseModel):
    question_id: str
    student_answer: str


class QuizSubmission(BaseModel):
    quiz_id: str
    student_id: str
    responses: List[QuizResponse]


# -------------------------
# CORE MODELS
# -------------------------

class Question(BaseModel):
    question_id: str
    question: str
    question_type: QuestionType
    options: Optional[List[str]] = None  # For MCQ
    correct_answer: str


class RevisionContent(BaseModel):
    topic: str
    summary: str
    key_concepts: List[str]
    questions: List[Question]
    mnemonics: List[str]
    language: Language


class Quiz(BaseModel):
    quiz_id: str
    topic: str
    difficulty: DifficultyLevel
    language: Language
    questions: List[Question]
    created_at: datetime


class AnswerEvaluation(BaseModel):
    question_id: str
    is_correct: bool
    feedback: str
    similarity_score: Optional[float] = None


class QuizResult(BaseModel):
    quiz_id: str
    student_id: str
    topic: str
    score: float
    total_questions: int
    correct_answers: int
    evaluations: List[AnswerEvaluation]
    difficulty_recommendation: Optional[DifficultyLevel] = None
    revision_interval_days: int


class PerformanceRecord(BaseModel):
    student_id: str
    topic: str
    quiz_id: str
    score: float
    difficulty: DifficultyLevel
    timestamp: datetime


class WeakArea(BaseModel):
    topic: str
    average_score: float
    attempt_count: int
    last_attempt: datetime


class TopicProgress(BaseModel):
    topic: str
    attempts: int
    average_score: float
    current_difficulty: DifficultyLevel
    last_attempt: datetime


class ProgressStats(BaseModel):
    student_id: str
    total_quizzes: int
    average_score: float
    improvement_trend: float
    topics_studied: int
    weak_areas_count: int
    by_topic: Dict[str, TopicProgress]
