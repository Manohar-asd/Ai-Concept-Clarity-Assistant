from datetime import datetime
from models import (
    QuizResult,
    AnswerEvaluation,
    PerformanceRecord,
    DifficultyLevel,
    QuizSubmission,
)
from database import Database
from ai_engine import AIRevisionEngine


class QuizManager:
    def __init__(self, engine: AIRevisionEngine, db: Database):
        self.engine = engine
        self.db = db
    
    def submit_quiz(self, submission: QuizSubmission) -> QuizResult:
        """Evaluate quiz submission and calculate results"""
        quiz = self.db.get_quiz(submission.quiz_id)
        if not quiz:
            raise ValueError(f"Quiz not found: {submission.quiz_id}")
        
        evaluations = []
        correct_count = 0
        
        # Create question lookup map
        question_map = {q.question_id: q for q in quiz.questions}
        
        # Evaluate each response
        for response in submission.responses:
            question = question_map.get(response.question_id)
            if not question:
                continue
            
            # Get evaluation from AI engine
            evaluation = self.engine.evaluate_answer(
                question.question,
                response.student_answer,
                question.correct_answer,
                question.question_type
            )
            
            # Set the question_id
            evaluation.question_id = question.question_id
            
            if evaluation.is_correct:
                correct_count += 1
            
            evaluations.append(evaluation)
        
        # Calculate score
        total_questions = len(quiz.questions)
        score = (correct_count / total_questions) * 100 if total_questions else 0
        
        # Adaptive Difficulty Recommendation
        new_difficulty = quiz.difficulty
        if score > 80 and quiz.difficulty != DifficultyLevel.ADVANCED:
            if quiz.difficulty == DifficultyLevel.BEGINNER:
                new_difficulty = DifficultyLevel.INTERMEDIATE
            else:
                new_difficulty = DifficultyLevel.ADVANCED
        elif score < 50 and quiz.difficulty != DifficultyLevel.BEGINNER:
            if quiz.difficulty == DifficultyLevel.ADVANCED:
                new_difficulty = DifficultyLevel.INTERMEDIATE
            else:
                new_difficulty = DifficultyLevel.BEGINNER
        
        # Revision Interval Calculation
        if score < 60:
            revision_interval = 1
        elif score <= 80:
            revision_interval = 3
        else:
            revision_interval = 7
        
        # Save performance record
        record = PerformanceRecord(
            student_id=submission.student_id,
            topic=quiz.topic,
            quiz_id=quiz.quiz_id,
            score=score,
            difficulty=quiz.difficulty,
            timestamp=datetime.utcnow()
        )
        self.db.save_performance_record(record)
        
        return QuizResult(
            quiz_id=quiz.quiz_id,
            student_id=submission.student_id,
            topic=quiz.topic,
            score=round(score, 2),
            total_questions=total_questions,
            correct_answers=correct_count,
            evaluations=evaluations,
            difficulty_recommendation=new_difficulty,
            revision_interval_days=revision_interval
        )
