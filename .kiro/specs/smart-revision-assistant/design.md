# Design Document: Smart Revision Assistant

## Overview

The Smart Revision Assistant is an AI-powered educational platform that transforms passive learning into active recall experiences. The system addresses the needs of Indian students by providing multilingual content generation, adaptive difficulty adjustment, and personalized weak area identification.

The architecture follows a layered approach with clear separation between the API layer, business logic, AI content generation, and data persistence. The system uses a mock AI engine for demonstration purposes (avoiding external API dependencies) while maintaining the flexibility to integrate real language models in production.

### Key Design Principles

1. **Active Learning First**: All content generation prioritizes recall-based questions over passive reading
2. **Language Accessibility**: Support for English, Hinglish, and regional Indian languages with technical term preservation
3. **Adaptive Personalization**: Difficulty and content adapt based on student performance data
4. **Stateful Learning**: Persistent tracking of progress, weak areas, and preferences across sessions
5. **Simplicity**: Clean API design suitable for student hackathon demonstration

## Architecture

The system follows a three-tier architecture:

```
┌─────────────────────────────────────────────────────────┐
│                     API Layer (FastAPI)                  │
│  - Content generation endpoints                          │
│  - Quiz management endpoints                             │
│  - Progress tracking endpoints                           │
└─────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────┐
│                   Business Logic Layer                   │
│  - Revision Content Generator                            │
│  - Quiz Generator & Evaluator                            │
│  - Weak Area Analyzer                                    │
│  - Adaptive Difficulty Manager                           │
│  - Progress Tracker                                      │
└─────────────────────────────────────────────────────────┘
                            │
                ┌───────────┴───────────┐
                ▼                       ▼
┌──────────────────────────┐  ┌──────────────────────────┐
│   AI Engine (Mock)       │  │   Data Persistence       │
│  - Content generation    │  │  - Performance data      │
│  - Question generation   │  │  - User preferences      │
│  - Answer evaluation     │  │  - Quiz history          │
└──────────────────────────┘  └──────────────────────────┘
```

### Component Interaction Flow

1. **Content Generation Flow**: API → Content Generator → AI Engine → Response formatting → API response
2. **Quiz Flow**: API → Quiz Generator → AI Engine → Store quiz → API response
3. **Evaluation Flow**: API → Quiz Evaluator → Semantic matching → Update performance data → Weak area analysis → API response
4. **Adaptive Flow**: Performance data → Difficulty Manager → Recommendation → Updated difficulty level

## Components and Interfaces

### 1. API Layer (main.py)

**Responsibilities:**
- Expose HTTP endpoints for all system operations
- Request validation and error handling
- Response formatting

**Endpoints:**

```python
POST /api/generate-revision
  Request: RevisionRequest
  Response: RevisionContent
  
POST /api/generate-quiz
  Request: QuizRequest
  Response: Quiz
  
POST /api/evaluate-quiz
  Request: QuizSubmission
  Response: QuizResult
  
GET /api/weak-areas/{student_id}
  Response: WeakAreasList
  
GET /api/progress/{student_id}
  Response: ProgressStats
  
GET /api/health
  Response: HealthStatus
```

### 2. AI Engine (ai_engine.py)

**Responsibilities:**
- Generate revision content with explanations, key concepts, and mnemonics
- Generate quiz questions of various types
- Provide semantic answer evaluation

**Interface:**

```python
class AIRevisionEngine:
    def generate_revision_content(self, request: RevisionRequest) -> RevisionContent:
        """Generate structured revision material for a topic"""
        
    def generate_quiz(self, request: QuizRequest) -> Quiz:
        """Generate quiz questions for a topic"""
        
    def evaluate_answer(self, question: str, student_answer: str, 
                       correct_answer: str, question_type: str) -> AnswerEvaluation:
        """Evaluate student answer using semantic matching"""
```

**Mock Implementation Strategy:**
- Use template-based content generation with topic interpolation
- Generate deterministic quiz questions based on topic keywords
- Use simple string similarity for answer evaluation (avoiding external AI APIs)
- Support all required languages through template translation

### 3. Quiz Manager (quiz_manager.py)

**Responsibilities:**
- Generate quizzes with appropriate difficulty
- Store quiz questions and answers
- Coordinate quiz evaluation

**Interface:**

```python
class QuizManager:
    def create_quiz(self, topic: str, difficulty: DifficultyLevel, 
                   language: Language, num_questions: int) -> Quiz:
        """Create a new quiz with specified parameters"""
        
    def submit_quiz(self, quiz_id: str, student_id: str, 
                   responses: List[QuizResponse]) -> QuizResult:
        """Evaluate quiz submission and update performance data"""
```

### 4. Performance Analyzer (performance_analyzer.py)

**Responsibilities:**
- Track student quiz performance
- Identify weak areas based on performance thresholds
- Calculate progress statistics and trends

**Interface:**

```python
class PerformanceAnalyzer:
    def record_quiz_result(self, student_id: str, topic: str, 
                          score: float, difficulty: DifficultyLevel) -> None:
        """Record quiz result in performance data"""
        
    def identify_weak_areas(self, student_id: str) -> List[WeakArea]:
        """Identify topics with consistent low performance"""
        
    def calculate_progress(self, student_id: str) -> ProgressStats:
        """Calculate overall progress and improvement trends"""
        
    def should_remove_weak_area(self, student_id: str, topic: str) -> bool:
        """Check if topic performance has improved above threshold"""
```

### 5. Adaptive Difficulty Manager (adaptive_manager.py)

**Responsibilities:**
- Track difficulty levels per topic per student
- Recommend difficulty adjustments based on performance
- Enforce difficulty level boundaries

**Interface:**

```python
class AdaptiveDifficultyManager:
    def get_recommended_difficulty(self, student_id: str, topic: str) -> DifficultyLevel:
        """Get current recommended difficulty for a topic"""
        
    def update_difficulty(self, student_id: str, topic: str, 
                         quiz_score: float) -> DifficultyLevel:
        """Update difficulty based on quiz performance"""
        
    def calculate_revision_interval(self, quiz_score: float) -> int:
        """Calculate days until next revision based on score"""
```

### 6. Data Persistence Layer (database.py)

**Responsibilities:**
- Store and retrieve performance data
- Store and retrieve user preferences
- Store quiz history

**Interface:**

```python
class Database:
    def save_performance_record(self, record: PerformanceRecord) -> None:
        """Save quiz performance record"""
        
    def get_performance_history(self, student_id: str, 
                               topic: Optional[str] = None) -> List[PerformanceRecord]:
        """Retrieve performance history for a student"""
        
    def save_preference(self, student_id: str, key: str, value: Any) -> None:
        """Save user preference"""
        
    def get_preference(self, student_id: str, key: str) -> Optional[Any]:
        """Retrieve user preference"""
        
    def save_quiz(self, quiz: Quiz) -> None:
        """Store quiz questions and answers"""
        
    def get_quiz(self, quiz_id: str) -> Optional[Quiz]:
        """Retrieve stored quiz"""
```

**Implementation:** JSON file-based storage for simplicity (suitable for hackathon demo)

## Data Models

### Core Models (models.py)

```python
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

class RevisionRequest(BaseModel):
    topic: str
    language: Language = Language.ENGLISH
    difficulty: DifficultyLevel = DifficultyLevel.INTERMEDIATE
    student_id: Optional[str] = None

class RevisionContent(BaseModel):
    topic: str
    summary: str
    key_concepts: List[str]
    questions: List[Question]
    mnemonics: List[str]
    language: Language

class QuizRequest(BaseModel):
    topic: str
    difficulty: DifficultyLevel
    language: Language
    num_questions: int = 10
    student_id: str

class Question(BaseModel):
    question_id: str
    question: str
    question_type: QuestionType
    options: Optional[List[str]] = None  # For MCQ
    correct_answer: str

class Quiz(BaseModel):
    quiz_id: str
    topic: str
    difficulty: DifficultyLevel
    language: Language
    questions: List[Question]
    created_at: datetime

class QuizResponse(BaseModel):
    question_id: str
    student_answer: str

class QuizSubmission(BaseModel):
    quiz_id: str
    student_id: str
    responses: List[QuizResponse]

class AnswerEvaluation(BaseModel):
    question_id: str
    is_correct: bool
    feedback: str
    similarity_score: Optional[float] = None

class QuizResult(BaseModel):
    quiz_id: str
    student_id: str
    topic: str
    score: float  # Percentage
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

class ProgressStats(BaseModel):
    student_id: str
    total_quizzes: int
    average_score: float
    improvement_trend: float  # Positive = improving, negative = declining
    topics_studied: int
    weak_areas_count: int
    by_topic: Dict[str, TopicProgress]

class TopicProgress(BaseModel):
    topic: str
    attempts: int
    average_score: float
    current_difficulty: DifficultyLevel
    last_attempt: datetime
```


## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Content Generation Properties

**Property 1: Revision content structure completeness**
*For any* topic and difficulty level, when revision content is generated, the returned object SHALL contain non-empty summary, key_concepts list with 3-8 items, questions list, and mnemonics list.
**Validates: Requirements 1.1, 1.4, 8.1, 8.3, 11.1**

**Property 2: Language preservation**
*For any* supported language (English, Hindi, Hinglish, Tamil, Telugu, Bengali), when content is requested in that language, the returned content SHALL have its language field set to the requested language.
**Validates: Requirements 2.1, 2.4, 3.4**

**Property 3: Regional language technical term formatting**
*For any* regional language (Hindi, Tamil, Telugu, Bengali), when content is generated, technical terms SHALL be accompanied by English translations in parentheses.
**Validates: Requirements 2.3**

### Quiz Generation Properties

**Property 4: Quiz question diversity**
*For any* quiz generation request, the returned quiz SHALL contain questions of at least two different question types (MCQ, short_answer, or true_false).
**Validates: Requirements 3.1**

**Property 5: Quiz size constraints**
*For any* quiz generation request, the number of questions in the returned quiz SHALL be between 5 and 15 inclusive.
**Validates: Requirements 3.3**

**Property 6: Quiz answer storage**
*For any* generated quiz, every question SHALL have a non-empty correct_answer field.
**Validates: Requirements 3.5**

### Quiz Evaluation Properties

**Property 7: Complete evaluation coverage**
*For any* quiz submission, the quiz result SHALL contain exactly one answer evaluation for each submitted response.
**Validates: Requirements 4.1, 4.4**

**Property 8: Score calculation accuracy**
*For any* quiz submission, the calculated percentage score SHALL equal (correct_answers / total_questions) × 100, and SHALL be between 0 and 100 inclusive.
**Validates: Requirements 4.2**

**Property 9: Performance data persistence**
*For any* completed quiz evaluation, querying the performance data for that student and topic SHALL return a record containing the quiz_id, score, and timestamp.
**Validates: Requirements 4.5, 7.1, 9.2**

### Adaptive Difficulty Properties

**Property 10: Difficulty adjustment with boundaries**
*For any* quiz result:
- IF score > 80% AND current difficulty < advanced, THEN recommended difficulty SHALL be one level higher
- IF score < 50% AND current difficulty > beginner, THEN recommended difficulty SHALL be one level lower
- IF score > 80% AND current difficulty = advanced, THEN recommended difficulty SHALL remain advanced
- IF score < 50% AND current difficulty = beginner, THEN recommended difficulty SHALL remain beginner
**Validates: Requirements 6.1, 6.2, 6.5**

**Property 11: Topic-specific difficulty tracking**
*For any* student and topic, after updating the difficulty level, subsequent queries for that student-topic pair SHALL return the updated difficulty level.
**Validates: Requirements 6.3, 6.4**

**Property 12: Revision interval calculation**
*For any* quiz result:
- IF score < 60%, THEN revision_interval_days SHALL be 1
- IF 60% ≤ score ≤ 80%, THEN revision_interval_days SHALL be 3
- IF score > 80%, THEN revision_interval_days SHALL be 7
**Validates: Requirements 11.4**

### Weak Area Identification Properties

**Property 13: Weak area classification**
*For any* student with performance data, a topic SHALL appear in the weak areas list IF AND ONLY IF:
- The topic has 2 or more quiz attempts, AND
- The average score across all attempts is below 60%
**Validates: Requirements 5.1, 5.2**

**Property 14: Weak area ranking**
*For any* weak areas list, the topics SHALL be ordered by average score in ascending order (lowest scores first).
**Validates: Requirements 5.3**

**Property 15: Weak area structure**
*For any* weak area in the response, it SHALL contain attempt_count, average_score, and last_attempt fields.
**Validates: Requirements 5.4**

**Property 16: Weak area removal on improvement**
*For any* topic currently in a student's weak areas list, if a new quiz result with score > 70% is recorded AND the new average score becomes ≥ 60%, THEN that topic SHALL no longer appear in the weak areas list.
**Validates: Requirements 5.5**

### Progress Tracking Properties

**Property 17: Progress statistics completeness**
*For any* student with quiz history, the progress stats SHALL contain total_quizzes, average_score, improvement_trend, topics_studied, weak_areas_count, and by_topic fields.
**Validates: Requirements 7.2**

**Property 18: Topic grouping in progress**
*For any* student progress stats, the by_topic dictionary SHALL contain an entry for every unique topic the student has attempted.
**Validates: Requirements 7.4**

**Property 19: Recall success rate tracking**
*For any* topic with quiz attempts in performance data, the system SHALL be able to calculate and return the success rate (percentage of correct answers across all attempts).
**Validates: Requirements 11.3**

### Data Persistence Properties

**Property 20: Session data persistence**
*For any* student data (language preference, performance records, difficulty preferences), after saving and restarting the system, querying for that data SHALL return the same values that were saved.
**Validates: Requirements 9.1, 9.2, 9.3, 9.4**

### API Properties

**Property 21: JSON format consistency**
*For any* API endpoint, when a valid JSON request is sent with Content-Type: application/json, the response SHALL be valid JSON with Content-Type: application/json.
**Validates: Requirements 10.2**

## Error Handling

### Error Scenarios

1. **AI Engine Failure**
   - When the AI engine fails to generate content, return HTTP 500 with descriptive error message
   - Log the error with full context for debugging
   - Validates: Requirements 1.5

2. **Malformed API Requests**
   - When request JSON is invalid or missing required fields, return HTTP 400 with field-specific error messages
   - Validates: Requirements 10.3

3. **Invalid Quiz Submission**
   - When quiz_id doesn't exist, return HTTP 404 with "Quiz not found" message
   - When student submits responses for non-existent questions, ignore those responses and evaluate valid ones

4. **Data Persistence Failures**
   - When database write fails, return HTTP 500 and log error
   - Implement retry logic for transient failures
   - Ensure atomic operations for quiz evaluation (all or nothing)

5. **Language Not Supported**
   - When an unsupported language is requested, return HTTP 400 with list of supported languages

### Error Response Format

```python
class ErrorResponse(BaseModel):
    error: str
    detail: str
    timestamp: datetime
```

## Testing Strategy

### Dual Testing Approach

The system will be validated through both unit tests and property-based tests, which are complementary and necessary for comprehensive coverage:

- **Unit tests**: Verify specific examples, edge cases, and error conditions
- **Property tests**: Verify universal properties across all inputs

### Unit Testing Focus

Unit tests should focus on:
- Specific examples that demonstrate correct behavior (e.g., Hinglish formatting example, specific improvement trend calculation)
- Integration points between components (e.g., API → Quiz Manager → AI Engine flow)
- Edge cases and error conditions (e.g., AI engine failure, malformed requests, empty performance data)
- Persistence operations (e.g., save and restore data across restarts)

Avoid writing too many unit tests for scenarios that property-based tests will cover through randomization.

### Property-Based Testing

**Library**: Use `hypothesis` for Python property-based testing

**Configuration**:
- Each property test MUST run minimum 100 iterations
- Each test MUST reference its design document property in a comment
- Tag format: `# Feature: smart-revision-assistant, Property {number}: {property_text}`

**Property Test Coverage**:

Each correctness property listed above MUST be implemented as a SINGLE property-based test:

1. **Property 1** - Generate random topics/difficulties, verify structure completeness
2. **Property 2** - Generate random language selections, verify language field matches
3. **Property 3** - Generate content in random regional languages, verify parenthetical English terms
4. **Property 4** - Generate random quizzes, verify question type diversity
5. **Property 5** - Generate random quizzes, verify question count in range [5, 15]
6. **Property 6** - Generate random quizzes, verify all questions have correct answers
7. **Property 7** - Generate random quiz submissions, verify evaluation count matches response count
8. **Property 8** - Generate random quiz submissions, verify score calculation formula
9. **Property 9** - Submit random quizzes, verify performance data contains records
10. **Property 10** - Generate random quiz scores and difficulties, verify adjustment logic with boundaries
11. **Property 11** - Set random difficulty levels, verify retrieval returns correct values
12. **Property 12** - Generate random quiz scores, verify revision interval calculation
13. **Property 13** - Generate random performance histories, verify weak area classification logic
14. **Property 14** - Generate random weak areas, verify sorting by score
15. **Property 15** - Generate random weak areas, verify required fields present
16. **Property 16** - Create weak area then add high score, verify removal logic
17. **Property 17** - Generate random quiz histories, verify progress stats structure
18. **Property 18** - Generate random quiz histories, verify all topics appear in by_topic
19. **Property 19** - Generate random quiz attempts, verify success rate calculation
20. **Property 20** - Save random data, restart, verify data intact (round-trip property)
21. **Property 21** - Send random valid requests to random endpoints, verify JSON response format

### Integration Testing

Integration tests should verify:
- End-to-end flows: content generation → quiz generation → quiz submission → weak area identification
- API endpoint accessibility and response formats
- Database persistence across application restarts
- Error handling propagation through layers

### Test Data Generation

For property-based tests, generate:
- Random topics (strings of varying length)
- Random difficulty levels (beginner, intermediate, advanced)
- Random languages (all supported languages)
- Random quiz scores (0-100)
- Random performance histories (varying attempt counts and scores)
- Random student IDs

### Performance Testing

While not part of correctness properties, verify:
- Content generation completes within 10 seconds (Requirement 8.5, Non-functional)
- Quiz evaluation completes within 5 seconds (Non-functional)
- System handles 100 concurrent requests (Non-functional)
