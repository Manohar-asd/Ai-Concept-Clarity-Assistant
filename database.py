import json
import os
from typing import List, Optional, Any, Dict
from threading import Lock
from datetime import datetime
from models import PerformanceRecord, Quiz
from pathlib import Path


class Database:
    """Thread-safe JSON-based database with atomic writes"""
    
    def __init__(self, data_dir: str = "data"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
        
        # File paths
        self.performance_file = self.data_dir / "performance.json"
        self.quizzes_file = self.data_dir / "quizzes.json"
        self.preferences_file = self.data_dir / "preferences.json"
        
        # Thread locks for each file
        self.performance_lock = Lock()
        self.quizzes_lock = Lock()
        self.preferences_lock = Lock()
        
        # Initialize files if they don't exist
        self._initialize_files()
    
    def _initialize_files(self):
        """Create empty JSON files if they don't exist"""
        for file_path in [self.performance_file, self.quizzes_file, self.preferences_file]:
            if not file_path.exists():
                self._atomic_write(file_path, {})
    
    def _atomic_write(self, file_path: Path, data: dict):
        """Write JSON data atomically using a temporary file"""
        temp_path = file_path.with_suffix('.tmp')
        try:
            with open(temp_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False, default=str)
            # Atomic rename
            temp_path.replace(file_path)
        except Exception as e:
            if temp_path.exists():
                temp_path.unlink()
            raise e
    
    def _read_json(self, file_path: Path) -> dict:
        """Read JSON file safely"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return {}
    
    # Performance Records
    
    def save_performance_record(self, record: PerformanceRecord) -> None:
        """Save a quiz performance record"""
        with self.performance_lock:
            data = self._read_json(self.performance_file)
            
            # Structure: {student_id: {topic: [records]}}
            if record.student_id not in data:
                data[record.student_id] = {}
            
            if record.topic not in data[record.student_id]:
                data[record.student_id][record.topic] = []
            
            # Convert record to dict
            record_dict = {
                "quiz_id": record.quiz_id,
                "score": record.score,
                "difficulty": record.difficulty.value,
                "timestamp": record.timestamp.isoformat()
            }
            
            data[record.student_id][record.topic].append(record_dict)
            self._atomic_write(self.performance_file, data)
    
    def get_performance_history(
        self, 
        student_id: str, 
        topic: Optional[str] = None
    ) -> List[PerformanceRecord]:
        """Retrieve performance history for a student"""
        with self.performance_lock:
            data = self._read_json(self.performance_file)
            
            if student_id not in data:
                return []
            
            records = []
            student_data = data[student_id]
            
            if topic:
                # Get records for specific topic
                topic_records = student_data.get(topic, [])
                for rec in topic_records:
                    records.append(self._dict_to_performance_record(student_id, topic, rec))
            else:
                # Get all records for student
                for topic_name, topic_records in student_data.items():
                    for rec in topic_records:
                        records.append(self._dict_to_performance_record(student_id, topic_name, rec))
            
            return records
    
    def _dict_to_performance_record(self, student_id: str, topic: str, rec: dict) -> PerformanceRecord:
        """Convert dict to PerformanceRecord"""
        from models import DifficultyLevel
        return PerformanceRecord(
            student_id=student_id,
            topic=topic,
            quiz_id=rec["quiz_id"],
            score=rec["score"],
            difficulty=DifficultyLevel(rec["difficulty"]),
            timestamp=datetime.fromisoformat(rec["timestamp"])
        )
    
    # Quiz Storage
    
    def save_quiz(self, quiz: Quiz) -> None:
        """Store a quiz with questions and answers"""
        with self.quizzes_lock:
            data = self._read_json(self.quizzes_file)
            
            # Convert quiz to dict
            quiz_dict = quiz.model_dump(mode='json')
            data[quiz.quiz_id] = quiz_dict
            
            self._atomic_write(self.quizzes_file, data)
    
    def get_quiz(self, quiz_id: str) -> Optional[Quiz]:
        """Retrieve a stored quiz"""
        with self.quizzes_lock:
            data = self._read_json(self.quizzes_file)
            
            if quiz_id not in data:
                return None
            
            return Quiz(**data[quiz_id])
    
    # Preferences
    
    def save_preference(self, student_id: str, key: str, value: Any) -> None:
        """Save a user preference"""
        with self.preferences_lock:
            data = self._read_json(self.preferences_file)
            
            if student_id not in data:
                data[student_id] = {}
            
            data[student_id][key] = value
            self._atomic_write(self.preferences_file, data)
    
    def get_preference(self, student_id: str, key: str) -> Optional[Any]:
        """Retrieve a user preference"""
        with self.preferences_lock:
            data = self._read_json(self.preferences_file)
            
            if student_id not in data:
                return None
            
            return data[student_id].get(key)
    
    def get_all_preferences(self, student_id: str) -> Dict[str, Any]:
        """Get all preferences for a student"""
        with self.preferences_lock:
            data = self._read_json(self.preferences_file)
            return data.get(student_id, {})
