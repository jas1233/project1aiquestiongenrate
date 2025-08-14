import csv
import io
import json
from datetime import datetime
from typing import List, Dict

class ExportUtils:
    def __init__(self):
        """Initialize export utilities"""
        pass
    
    def export_to_csv(self, questions: List[Dict]) -> str:
        """Export questions to CSV format and return as string"""
        if not questions:
            raise ValueError("No questions to export")
        
        # Create CSV content in memory
        output = io.StringIO()
        
        # Define CSV headers
        fieldnames = [
            'Student_ID',
            'Student_Name',
            'Question',
            'Topic',
            'Difficulty',
            'Generated_At',
            'Updated_At'
        ]
        
        writer = csv.DictWriter(output, fieldnames=fieldnames)
        writer.writeheader()
        
        # Write question data
        for question in questions:
            row = {
                'Student_ID': question['student_id'],
                'Student_Name': f"Student {question['student_id']}",
                'Question': question['question'],
                'Topic': question.get('topic', ''),
                'Difficulty': question.get('difficulty', ''),
                'Generated_At': question.get('generated_at', ''),
                'Updated_At': question.get('updated_at', '')
            }
            writer.writerow(row)
        
        # Add metadata row
        writer.writerow({})  # Empty row for separation
        writer.writerow({
            'Student_ID': 'METADATA',
            'Student_Name': 'Export Information',
            'Question': f'Exported on {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}',
            'Topic': f'Total Questions: {len(questions)}',
            'Difficulty': '',
            'Generated_At': '',
            'Updated_At': ''
        })
        
        csv_content = output.getvalue()
        output.close()
        
        # Save to file for download
        filename = f"lab_questions_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        with open(filename, 'w', newline='', encoding='utf-8') as f:
            f.write(csv_content)
        
        return filename
    
    def export_to_txt(self, questions: List[Dict]) -> str:
        """Export questions to TXT format and return as string"""
        if not questions:
            raise ValueError("No questions to export")
        
        # Create TXT content
        txt_lines = []
        
        # Header
        txt_lines.append("=" * 60)
        txt_lines.append("LAB EXPERIMENT QUESTIONS")
        txt_lines.append("=" * 60)
        txt_lines.append("")
        
        # Metadata
        if questions:
            topic = questions[0].get('topic', 'Unknown Topic')
            difficulty = questions[0].get('difficulty', 'Unknown Difficulty')
            txt_lines.append(f"Topic: {topic}")
            txt_lines.append(f"Difficulty Level: {difficulty}")
            txt_lines.append(f"Total Students: {len(questions)}")
            txt_lines.append(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            txt_lines.append("")
        
        txt_lines.append("-" * 60)
        txt_lines.append("QUESTIONS")
        txt_lines.append("-" * 60)
        txt_lines.append("")
        
        # Questions
        for question in questions:
            txt_lines.append(f"Student {question['student_id']}:")
            txt_lines.append(f"{question['question']}")
            txt_lines.append("")
            
            # Add update info if available
            if question.get('updated_at'):
                txt_lines.append(f"   (Updated: {question['updated_at']})")
                txt_lines.append("")
        
        # Footer
        txt_lines.append("-" * 60)
        txt_lines.append("END OF QUESTIONS")
        txt_lines.append("=" * 60)
        
        txt_content = "\n".join(txt_lines)
        
        # Save to file for download
        filename = f"lab_questions_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(txt_content)
        
        return filename
    
    def export_to_json(self, questions: List[Dict]) -> str:
        """Export questions to JSON format (bonus feature)"""
        if not questions:
            raise ValueError("No questions to export")
        
        # Create structured JSON data
        export_data = {
            "metadata": {
                "export_date": datetime.now().isoformat(),
                "total_questions": len(questions),
                "topic": questions[0].get('topic', '') if questions else '',
                "difficulty": questions[0].get('difficulty', '') if questions else ''
            },
            "questions": questions
        }
        
        # Save to file for download
        filename = f"lab_questions_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(export_data, f, indent=2, ensure_ascii=False)
        
        return filename
    
    def create_printable_format(self, questions: List[Dict]) -> str:
        """Create a printer-friendly format"""
        if not questions:
            raise ValueError("No questions to export")
        
        lines = []
        
        # Header for printing
        lines.append("\n" + "=" * 80)
        lines.append("LAB EXPERIMENT QUESTIONS".center(80))
        lines.append("=" * 80)
        
        if questions:
            topic = questions[0].get('topic', 'Unknown Topic')
            difficulty = questions[0].get('difficulty', 'Unknown Difficulty')
            lines.append(f"\nTopic: {topic}")
            lines.append(f"Difficulty Level: {difficulty}")
            lines.append(f"Date: {datetime.now().strftime('%Y-%m-%d')}")
            lines.append(f"Total Students: {len(questions)}")
        
        lines.append("\n" + "-" * 80 + "\n")
        
        # Questions with spacing for answers
        for i, question in enumerate(questions, 1):
            lines.append(f"Student {i}:")
            lines.append(f"Question: {question['question']}")
            lines.append("\nAnswer:")
            lines.append("_" * 60)
            lines.append("\n" + "-" * 40 + "\n")
        
        return "\n".join(lines)
    
    def validate_export_data(self, questions: List[Dict]) -> Dict:
        """Validate data before export"""
        issues = []
        warnings = []
        
        if not questions:
            issues.append("No questions provided for export")
            return {"valid": False, "issues": issues, "warnings": warnings}
        
        # Check for required fields
        required_fields = ['student_id', 'question']
        for i, question in enumerate(questions):
            for field in required_fields:
                if field not in question or not question[field]:
                    issues.append(f"Question {i+1}: Missing required field '{field}'")
        
        # Check for empty questions
        for i, question in enumerate(questions):
            if not question.get('question', '').strip():
                issues.append(f"Question {i+1}: Empty question text")
        
        # Check for very short questions (potential issues)
        for i, question in enumerate(questions):
            if len(question.get('question', '').strip()) < 10:
                warnings.append(f"Question {i+1}: Very short question (less than 10 characters)")
        
        return {
            "valid": len(issues) == 0,
            "issues": issues,
            "warnings": warnings,
            "total_questions": len(questions)
        }
