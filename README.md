# 🎓 Smart Revision Assistant

> **AI-Powered Concept Clarity & Active Recall System for Indian Students**

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109+-green.svg)](https://fastapi.tiangolo.com/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

An intelligent educational backend that transforms passive studying into **structured active recall learning** through AI-powered content generation, smart evaluation, and adaptive difficulty management.

---

## 🌟 Why This Exists

Students across India face three critical challenges:
- **Unstructured study materials** that lead to passive reading
- **Language barriers** limiting access to quality content
- **Lack of personalized guidance** for effective revision

This system addresses these by generating structured, multilingual revision content with active recall principles baked in.

---

## ✨ Key Features

### 🧠 Intelligent Content Generation
- **Simple Explanations**: Complex topics broken down into digestible summaries
- **Structured Notes**: Key concepts, mnemonics, and real-world examples
- **Active Recall Questions**: MCQ, True/False, and Short Answer formats

### 📊 Smart Assessment
- **Automated Quiz Generation**: 5-15 questions per topic with mixed types
- **Semantic Evaluation**: Similarity matching for short answers (not just exact matches)
- **Instant Feedback**: Detailed evaluation with similarity scores

### 📈 Performance Intelligence
- **Persistent Tracking**: All quiz attempts stored with timestamps
- **Adaptive Difficulty**: Automatic adjustment based on performance (>80% = harder, <50% = easier)
- **Revision Intervals**: Spaced repetition recommendations (1/3/7 days based on scores)

### 🌐 Multilingual Ready
- Supports: English, Hindi, Hinglish, Tamil, Telugu, Bengali
- Technical terms preserved in English for clarity
- Language preferences persist across sessions

### 🏗️ Production-Grade Architecture
- **Thread-Safe Storage**: Atomic writes with file locking
- **Clean Separation**: API → Business Logic → AI Engine → Persistence
- **Type-Safe**: Full Pydantic validation
- **Extensible**: Easy to swap mock AI with real LLMs

---

## 🏛️ System Architecture

```
┌─────────────────────────────────────────────────────┐
│              FastAPI REST API Layer                 │
│  /generate-revision  /generate-quiz  /evaluate-quiz │
└─────────────────────────────────────────────────────┘
                        ↓
┌─────────────────────────────────────────────────────┐
│              Business Logic Layer                   │
│  QuizManager  │  PerformanceAnalyzer (planned)      │
└─────────────────────────────────────────────────────┘
                        ↓
        ┌───────────────┴───────────────┐
        ↓                               ↓
┌──────────────────┐          ┌──────────────────┐
│   AI Engine      │          │   Database       │
│  (Mock/LLM)      │          │  (JSON/Atomic)   │
│  - Content Gen   │          │  - Performance   │
│  - Quiz Gen      │          │  - Quizzes       │
│  - Evaluation    │          │  - Preferences   │
└──────────────────┘          └──────────────────┘
```

---

## 📂 Project Structure

```
Ai-Concept-Clarity-Assistant/
├── main.py                 # FastAPI application & endpoints
├── ai_engine.py           # Content/quiz generation & evaluation
├── quiz_manager.py        # Quiz submission & performance tracking
├── database.py            # Thread-safe JSON persistence layer
├── models.py              # Pydantic data models & enums
├── requirements.txt       # Python dependencies
├── .env.example          # Environment variables template
├── data/                 # JSON storage (auto-created)
│   ├── performance.json  # Student quiz history
│   ├── quizzes.json     # Generated quizzes
│   └── preferences.json # User settings
└── .kiro/               # Spec & design documentation
    └── specs/
        └── smart-revision-assistant/
            ├── requirements.md
            ├── design.md
            └── tasks.md
```

---

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/Manohar-asd/Ai-Concept-Clarity-Assistant.git
cd Ai-Concept-Clarity-Assistant
```

2. **Create virtual environment**
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Run the server**
```bash
uvicorn main:app --reload
```

5. **Access the API**
- **Interactive Docs**: http://127.0.0.1:8000/docs
- **Alternative Docs**: http://127.0.0.1:8000/redoc
- **Health Check**: http://127.0.0.1:8000/api/health

---

## 📡 API Reference

### 1. Generate Revision Content

**Endpoint**: `POST /api/generate-revision`

**Request Body**:
```json
{
  "topic": "Photosynthesis",
  "language": "english",
  "difficulty": "intermediate",
  "student_id": "student123"
}
```

**Response**:
```json
{
  "topic": "Photosynthesis",
  "summary": "Detailed explanation...",
  "key_concepts": ["Light reaction", "Dark reaction", "Chlorophyll"],
  "questions": [...],
  "mnemonics": ["Remember using C-A-M-A..."],
  "language": "english"
}
```

---

### 2. Generate Quiz

**Endpoint**: `POST /api/generate-quiz`

**Request Body**:
```json
{
  "topic": "Photosynthesis",
  "difficulty": "intermediate",
  "language": "english",
  "num_questions": 10,
  "student_id": "student123"
}
```

**Response**:
```json
{
  "quiz_id": "abc-123-def",
  "topic": "Photosynthesis",
  "difficulty": "intermediate",
  "language": "english",
  "questions": [
    {
      "question_id": "q1",
      "question": "What is a key concept of Photosynthesis?",
      "question_type": "mcq",
      "options": ["Core idea", "Random guess", "Irrelevant fact"],
      "correct_answer": "Core idea"
    }
  ],
  "created_at": "2024-02-14T10:30:00Z"
}
```

---

### 3. Evaluate Quiz

**Endpoint**: `POST /api/evaluate-quiz`

**Request Body**:
```json
{
  "quiz_id": "abc-123-def",
  "student_id": "student123",
  "responses": [
    {
      "question_id": "q1",
      "student_answer": "Core idea"
    },
    {
      "question_id": "q2",
      "student_answer": "False"
    }
  ]
}
```

**Response**:
```json
{
  "quiz_id": "abc-123-def",
  "student_id": "student123",
  "topic": "Photosynthesis",
  "score": 85.5,
  "total_questions": 10,
  "correct_answers": 9,
  "evaluations": [
    {
      "question_id": "q1",
      "is_correct": true,
      "feedback": "Correct!",
      "similarity_score": 1.0
    }
  ],
  "difficulty_recommendation": "advanced",
  "revision_interval_days": 7
}
```

---

## 🧪 Smart Evaluation Logic

### MCQ & True/False
- **Exact match** (case-insensitive)
- Similarity score: 1.0 (correct) or 0.0 (incorrect)

### Short Answer
- **Keyword overlap scoring**
- 50% word overlap = correct
- Similarity score: 0.0 to 1.0

**Example**:
```
Correct Answer: "Basic explanation of the concept"
Student Answer: "explanation of concept basics"
→ Similarity: 0.75 (75% overlap) → Marked Correct ✓
```

---

## 📊 Adaptive Learning Intelligence

### Difficulty Adjustment
| Score Range | Current Level | Recommendation |
|-------------|---------------|----------------|
| > 80% | Beginner | → Intermediate |
| > 80% | Intermediate | → Advanced |
| > 80% | Advanced | Stay Advanced |
| < 50% | Advanced | → Intermediate |
| < 50% | Intermediate | → Beginner |
| < 50% | Beginner | Stay Beginner |

### Revision Intervals (Spaced Repetition)
| Score Range | Next Revision |
|-------------|---------------|
| < 60% | 1 day |
| 60-80% | 3 days |
| > 80% | 7 days |

---

## 🛡️ Data Persistence

### Features
- **Thread-Safe**: Separate locks per file
- **Atomic Writes**: Temporary file + rename pattern
- **Auto-Initialize**: Creates data directory and files on startup
- **JSON Format**: Human-readable, easy to inspect

### Storage Structure
```json
// performance.json
{
  "student123": {
    "Photosynthesis": [
      {
        "quiz_id": "abc-123",
        "score": 85.5,
        "difficulty": "intermediate",
        "timestamp": "2024-02-14T10:30:00Z"
      }
    ]
  }
}
```

---

## 🔧 Configuration

### Environment Variables
Create a `.env` file (optional for future LLM integration):
```env
OPENAI_API_KEY=your_api_key_here
```

### Customization
- **Quiz Size**: Automatically constrained to 5-15 questions
- **Similarity Threshold**: Adjust in `ai_engine.py` (default: 0.5)
- **Difficulty Thresholds**: Modify in `quiz_manager.py` (80% up, 50% down)

---

## 🧩 Tech Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **Framework** | FastAPI | High-performance async API |
| **Language** | Python 3.8+ | Backend logic |
| **Validation** | Pydantic | Type-safe data models |
| **Storage** | JSON | Lightweight persistence |
| **AI Engine** | Mock (extensible) | Content generation |

---

## 🔮 Roadmap

### Phase 1: Core Foundation ✅
- [x] Revision content generation
- [x] Quiz generation with mixed types
- [x] Smart evaluation engine
- [x] Performance tracking
- [x] Adaptive difficulty logic

### Phase 2: Intelligence Layer 🚧
- [ ] Weak area identification API
- [ ] Progress statistics endpoint
- [ ] Spaced repetition scheduler
- [ ] Property-based testing suite

### Phase 3: Production Ready 📋
- [ ] Real LLM integration (OpenAI/Azure)
- [ ] PostgreSQL migration
- [ ] User authentication
- [ ] Rate limiting & caching
- [ ] Comprehensive logging

### Phase 4: Advanced Features 🌟
- [ ] Frontend dashboard (React)
- [ ] Real-time analytics
- [ ] Collaborative learning
- [ ] Mobile app integration

---

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 👨‍💻 Author

**Manohar**
- GitHub: [@Manohar-asd](https://github.com/Manohar-asd)
- Project: [Ai-Concept-Clarity-Assistant](https://github.com/Manohar-asd/Ai-Concept-Clarity-Assistant)

---

## 🙏 Acknowledgments

- Built with [FastAPI](https://fastapi.tiangolo.com/)
- Inspired by active recall and spaced repetition research
- Designed for Indian students facing language and resource barriers

---

<div align="center">

**⭐ Star this repo if you find it helpful!**

Made with ❤️ for students everywhere

</div>
