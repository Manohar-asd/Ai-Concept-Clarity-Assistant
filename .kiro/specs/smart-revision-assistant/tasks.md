# Implementation Plan: Smart Revision Assistant

## Overview

This implementation plan builds upon the existing FastAPI backend to add quiz generation, evaluation, weak area identification, adaptive difficulty adjustment, and progress tracking. The implementation will use a simplified architecture where some components are merged for demo purposes, while maintaining the separation outlined in the design document.

**Implementation Notes:**
- Use JSON file-based storage for data persistence
- Merge QuizManager + PerformanceAnalyzer into a single module initially
- Integrate AdaptiveManager logic within the performance analysis module
- Focus on implementing 4-5 key property tests (Properties 1, 5, 8, 10, 13)
- Replace OpenAI integration with mock AI engine for demo purposes

## Tasks

- [ ] 1. Update data models for quiz and performance tracking
  - Add QuestionType enum (MCQ, SHORT_ANSWER, TRUE_FALSE)
  - Add Hinglish to Language enum
  - Create QuizRequest, Quiz, QuizResponse, QuizSubmission models
  - Create AnswerEvaluation, QuizResult models
  - Create PerformanceRecord, WeakArea, ProgressStats, TopicProgress models
  - Add quiz_id, question_id, and timestamp fields where needed
  - _Requirements: 3.1, 3.3, 4.1, 4.2, 5.4, 7.2_

- [ ] 2. Replace AI engine with mock implementation
  - [ ] 2.1 Implement mock content generation without OpenAI dependency
    - Remove OpenAI client initialization
    - Create template-based content generation using topic interpolation
    - Generate deterministic summaries, key concepts, and mnemonics
    - Support all languages (English, Hindi, Hinglish, Tamil, Telugu, Bengali)
    - Include English technical terms in parentheses for regional languages
    - _Requirements: 1.1, 1.4, 2.1, 2.3_
  
  - [ ] 2.2 Implement mock quiz generation
    - Generate 5-15 questions with mixed types (MCQ, short answer, true/false)
    - Create questions based on topic keywords
    - Store correct answers for each question
    - Generate questions in requested language
    - _Requirements: 3.1, 3.3, 3.4, 3.5_
  
  - [ ] 2.3 Implement semantic answer evaluation
    - Use simple string similarity for answer matching (e.g., difflib.SequenceMatcher)
    - Consider answers with >70% similarity as correct for short answers
    - Use exact matching for MCQ and true/false questions
    - _Requirements: 4.3_

- [ ]* 2.4 Write property test for revision content structure
  - **Property 1: Revision content structure completeness**
  - **Validates: Requirements 1.1, 1.4, 8.1, 8.3, 11.1**

- [ ] 3. Implement data persistence layer
  - [ ] 3.1 Create Database class with JSON file storage
    - Implement save_performance_record() and get_performance_history()
    - Implement save_preference() and get_preference()
    - Implement save_quiz() and get_quiz()
    - Use separate JSON files for performance data, preferences, and quizzes
    - Ensure thread-safe file operations
    - _Requirements: 9.1, 9.2, 9.3, 9.4_
  
  - [ ] 3.2 Add data initialization and loading on startup
    - Load existing data from JSON files on application start
    - Create default files if they don't exist
    - _Requirements: 9.4_

- [ ] 4. Implement quiz management and performance analysis
  - [ ] 4.1 Create QuizManager class
    - Implement create_quiz() method using AI engine
    - Generate unique quiz IDs
    - Store quizzes in database
    - _Requirements: 3.1, 3.2, 3.3, 3.4, 3.5_
  
  - [ ] 4.2 Implement quiz evaluation in QuizManager
    - Implement submit_quiz() method
    - Evaluate each answer using AI engine's evaluate_answer()
    - Calculate percentage score
    - Create QuizResult with evaluations and feedback
    - Store performance record in database
    - _Requirements: 4.1, 4.2, 4.3, 4.4, 4.5_
  
  - [ ]* 4.3 Write property test for quiz size constraints
    - **Property 5: Quiz size constraints**
    - **Validates: Requirements 3.3**
  
  - [ ]* 4.4 Write property test for score calculation accuracy
    - **Property 8: Score calculation accuracy**
    - **Validates: Requirements 4.2**

- [ ] 5. Implement adaptive difficulty and weak area identification
  - [ ] 5.1 Create PerformanceAnalyzer class
    - Implement record_quiz_result() method
    - Implement identify_weak_areas() method (topics with <60% avg across 2+ attempts)
    - Implement calculate_progress() method with statistics
    - Implement should_remove_weak_area() method (check if avg score ≥60% after improvement)
    - _Requirements: 5.1, 5.2, 5.3, 5.4, 5.5, 7.2, 7.3, 7.4_
  
  - [ ] 5.2 Add adaptive difficulty logic to PerformanceAnalyzer
    - Implement get_recommended_difficulty() method
    - Implement update_difficulty() method (increase if >80%, decrease if <50%)
    - Enforce difficulty boundaries (beginner to advanced)
    - Track difficulty per student-topic pair
    - _Requirements: 6.1, 6.2, 6.3, 6.4, 6.5_
  
  - [ ] 5.3 Implement revision interval calculation
    - Add calculate_revision_interval() method (1 day if <60%, 3 days if 60-80%, 7 days if >80%)
    - Include revision_interval_days in QuizResult
    - _Requirements: 11.4, 11.5_
  
  - [ ]* 5.4 Write property test for difficulty adjustment with boundaries
    - **Property 10: Difficulty adjustment with boundaries**
    - **Validates: Requirements 6.1, 6.2, 6.5**
  
  - [ ]* 5.5 Write property test for weak area classification
    - **Property 13: Weak area classification**
    - **Validates: Requirements 5.1, 5.2**

- [ ] 6. Add new API endpoints
  - [ ] 6.1 Add POST /api/generate-quiz endpoint
    - Accept QuizRequest (topic, difficulty, language, num_questions, student_id)
    - Call QuizManager.create_quiz()
    - Return Quiz object
    - _Requirements: 3.1, 3.2, 3.3, 3.4_
  
  - [ ] 6.2 Add POST /api/evaluate-quiz endpoint
    - Accept QuizSubmission (quiz_id, student_id, responses)
    - Call QuizManager.submit_quiz()
    - Return QuizResult with score, evaluations, and difficulty recommendation
    - _Requirements: 4.1, 4.2, 4.4, 6.1, 6.2_
  
  - [ ] 6.3 Add GET /api/weak-areas/{student_id} endpoint
    - Call PerformanceAnalyzer.identify_weak_areas()
    - Return list of WeakArea objects ranked by score
    - _Requirements: 5.1, 5.2, 5.3, 5.4_
  
  - [ ] 6.4 Add GET /api/progress/{student_id} endpoint
    - Call PerformanceAnalyzer.calculate_progress()
    - Return ProgressStats with all statistics
    - _Requirements: 7.2, 7.3, 7.4_
  
  - [ ] 6.5 Update existing /api/generate-revision endpoint
    - Add student_id to RevisionRequest
    - Check for weak areas and prioritize them in content
    - Save language preference for student
    - _Requirements: 2.4, 11.2_

- [ ] 7. Add error handling
  - Add try-catch blocks for AI engine failures with descriptive errors
  - Add validation for malformed requests with error messages
  - Add 404 handling for non-existent quiz IDs
  - Add error logging without exposing sensitive data
  - _Requirements: 1.5, 10.3_

- [ ] 8. Checkpoint - Ensure all tests pass
  - Run all property tests and verify they pass
  - Test all API endpoints manually or with integration tests
  - Verify data persistence works across application restarts
  - Ask the user if questions arise

- [ ]* 9. Write unit tests for specific scenarios
  - Test Hinglish formatting example (verify mixed Hindi-English with parentheses)
  - Test improvement trend calculation with specific score sequence
  - Test semantic similarity for short answers (similar wording marked correct)
  - Test error handling (AI engine failure, malformed requests, invalid quiz_id)
  - Test data persistence (save preferences, restart, verify restored)
  - _Requirements: 2.2, 4.3, 7.3, 9.1, 9.2, 9.3_

- [ ] 10. Final integration and documentation
  - [ ] 10.1 Test end-to-end flow
    - Generate revision content → Generate quiz → Submit quiz → Check weak areas → Check progress
    - Verify adaptive difficulty changes based on scores
    - Verify language preferences persist
    - _Requirements: All_
  
  - [ ] 10.2 Update README with API documentation
    - Document all endpoints with request/response examples
    - Include setup instructions
    - Add example usage scenarios

## Notes

- Tasks marked with `*` are optional and can be skipped for faster MVP
- Focus on implementing Properties 1, 5, 8, 10, and 13 for core validation
- The mock AI engine avoids external API dependencies for demo purposes
- JSON file storage is simple and sufficient for hackathon demonstration
- Component merging (QuizManager + PerformanceAnalyzer) simplifies initial implementation
- All property tests should run minimum 100 iterations with hypothesis library
- Each property test must include a comment: `# Feature: smart-revision-assistant, Property {N}: {description}`
