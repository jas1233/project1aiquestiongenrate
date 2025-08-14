import json
from typing import List, Dict, Optional

class DataManager:
    def __init__(self):
        """Initialize the data manager with empty storage"""
        self.questions_data = []
        self.topic = ""
        self.difficulty = ""
        self.generation_timestamp = None
    
    def store_questions(self, questions: List[Dict]):
        """Store the generated questions data"""
        self.questions_data = questions.copy()
        if questions:
            self.topic = questions[0].get('topic', '')
            self.difficulty = questions[0].get('difficulty', '')
        
        # Add timestamp
        import datetime
        self.generation_timestamp = datetime.datetime.now().isoformat()
    
    def get_all_questions(self) -> List[Dict]:
        """Retrieve all stored questions"""
        return self.questions_data.copy()
    
    def get_question_by_student_id(self, student_id: int) -> Optional[Dict]:
        """Get a specific question by student ID"""
        for question in self.questions_data:
            if question['student_id'] == student_id:
                return question.copy()
        return None
    
    def update_question(self, student_index: int, new_question: str):
        """Update a question for a specific student by index"""
        if 0 <= student_index < len(self.questions_data):
            self.questions_data[student_index]['question'] = new_question
            # Update timestamp for this specific question
            import datetime
            self.questions_data[student_index]['updated_at'] = datetime.datetime.now().isoformat()
    
    def clear_questions(self):
        """Clear all stored question data"""
        self.questions_data = []
        self.topic = ""
        self.difficulty = ""
        self.generation_timestamp = None
    
    def get_questions_count(self) -> int:
        """Get the number of stored questions"""
        return len(self.questions_data)
    
    def get_summary(self) -> Dict:
        """Get a summary of the current data"""
        return {
            'total_questions': len(self.questions_data),
            'topic': self.topic,
            'difficulty': self.difficulty,
            'generation_timestamp': self.generation_timestamp,
            'student_ids': [q['student_id'] for q in self.questions_data]
        }
    
    def export_data(self) -> Dict:
        """Export all data in a structured format"""
        return {
            'metadata': {
                'topic': self.topic,
                'difficulty': self.difficulty,
                'generation_timestamp': self.generation_timestamp,
                'total_questions': len(self.questions_data)
            },
            'questions': self.questions_data.copy()
        }
    
    def validate_data_integrity(self) -> Dict:
        """Validate the integrity of stored data"""
        issues = []
        
        # Check for missing student IDs
        expected_ids = set(range(1, len(self.questions_data) + 1))
        actual_ids = set(q['student_id'] for q in self.questions_data)
        
        if expected_ids != actual_ids:
            issues.append("Student IDs are not consecutive or missing")
        
        # Check for empty questions
        empty_questions = [q['student_id'] for q in self.questions_data if not q.get('question', '').strip()]
        if empty_questions:
            issues.append(f"Empty questions found for students: {empty_questions}")
        
        # Check for duplicate questions
        questions_text = [q['question'] for q in self.questions_data]
        if len(questions_text) != len(set(questions_text)):
            issues.append("Duplicate questions detected")
        
        return {
            'is_valid': len(issues) == 0,
            'issues': issues,
            'total_questions': len(self.questions_data)
        }
