from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from models import RevisionRequest, RevisionContent, QuizRequest, Quiz, QuizSubmission, QuizResult
from ai_engine import AIRevisionEngine
from database import Database
from quiz_manager import QuizManager
import uvicorn

app = FastAPI(title="AI Revision System")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

engine = AIRevisionEngine()
db = Database()
quiz_manager = QuizManager(engine, db)

@app.post("/api/generate-revision", response_model=RevisionContent)
async def generate_revision(request: RevisionRequest):
    """Generate personalized revision content"""
    try:
        content = engine.generate_revision_content(request)
        return content
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/generate-quiz", response_model=Quiz)
async def generate_quiz(request: QuizRequest):
    """Generate a quiz for a topic"""
    try:
        quiz = engine.generate_quiz(request)
        db.save_quiz(quiz)
        return quiz
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/evaluate-quiz", response_model=QuizResult)
async def evaluate_quiz(submission: QuizSubmission):
    """Evaluate a quiz submission and return results"""
    try:
        result = quiz_manager.submit_quiz(submission)
        return result
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
