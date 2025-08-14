import os
import random
from openai import OpenAI

class QuestionGenerator:
    def __init__(self):
        """Initialize the question generator with OpenAI client"""
        self.api_key = os.getenv("OPENAI_API_KEY")
        
        if not self.api_key:
            raise ValueError("OpenAI API key not found. Please set OPENAI_API_KEY environment variable.")
        
        self.client = OpenAI(api_key=self.api_key)
        
        self.system_prompt = """You are an AI assistant generating unique lab experiment questions for students.

CRITICAL REQUIREMENTS:
- All questions must have EQUAL difficulty and cover the SAME core learning objective
- Each question must differ in wording, context, and specific details
- Avoid exact repeats or very similar phrasing
- Keep questions concise but clear (1-3 sentences)
- Ensure questions are practical and feasible for a lab setting
- Each question should test the same scientific concepts but through different approaches

Format your response as a single, clear question without additional explanation or numbering."""

    def generate_batch_questions(self, topic, num_students, difficulty, seed=None):
        """Generate a batch of unique questions for multiple students"""
        if seed is not None:
            random.seed(seed)
        
        questions = []
        existing_questions = []
        
        for i in range(num_students):
            try:
                question = self._generate_question(topic, difficulty, existing_questions, i+1, seed)
                questions.append({
                    'student_id': i + 1,
                    'question': question,
                    'topic': topic,
                    'difficulty': difficulty
                })
                existing_questions.append(question)
                
            except Exception as e:
                # If individual question fails, create a fallback
                fallback_question = self._create_fallback_question(topic, difficulty, i+1)
                questions.append({
                    'student_id': i + 1,
                    'question': fallback_question,
                    'topic': topic,
                    'difficulty': difficulty
                })
                existing_questions.append(fallback_question)
        
        return questions
    
    def generate_single_question(self, topic, difficulty, existing_questions=None, seed=None):
        """Generate a single question, avoiding existing ones"""
        if seed is not None:
            random.seed(seed)
        
        if existing_questions is None:
            existing_questions = []
        
        try:
            question = self._generate_question(topic, difficulty, existing_questions, 
                                             len(existing_questions) + 1, seed)
            return question
        except Exception as e:
            return self._create_fallback_question(topic, difficulty, len(existing_questions) + 1)
    
    def _generate_question(self, topic, difficulty, existing_questions, student_num, seed=None):
        """Internal method to generate a single question via OpenAI API"""
        
        # Create the user prompt
        user_prompt = f"""Generate a {difficulty.lower()}-level lab experiment question about: {topic}

Student number: {student_num}

Additional context for uniqueness:
- This is question #{student_num} in a series
- Ensure this question tests the same core concepts as others but with different wording
- Use different experimental approaches, measurements, or scenarios
- Vary the specific details while maintaining equivalent difficulty"""

        if existing_questions:
            user_prompt += f"\n\nPreviously generated questions to AVOID repeating:\n"
            for idx, q in enumerate(existing_questions[-5:], 1):  # Show last 5 to avoid repetition
                user_prompt += f"{idx}. {q}\n"
        
        user_prompt += f"\n\nGenerate ONE unique question that covers the same learning objectives but differs in approach and wording:"
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",  # User specifically requested GPT-3.5 Turbo
                messages=[
                    {"role": "system", "content": self.system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                max_tokens=200,
                temperature=0.8,  # Higher temperature for more variety
                top_p=0.9
            )
            
            question = response.choices[0].message.content.strip() if response.choices[0].message.content else ""
            
            # Clean up the question
            question = self._clean_question(question)
            
            # Validate the question
            if self._validate_question(question, existing_questions):
                return question
            else:
                # If validation fails, try once more with higher temperature
                return self._retry_generation(topic, difficulty, existing_questions, student_num)
                
        except Exception as e:
            raise Exception(f"OpenAI API error: {str(e)}")
    
    def _retry_generation(self, topic, difficulty, existing_questions, student_num):
        """Retry question generation with different parameters"""
        user_prompt = f"""Create a unique {difficulty.lower()}-level lab question about {topic}.
        
This is attempt #2 for student {student_num}. Be extra creative and use a completely different experimental approach.

Requirements:
- Focus on {topic}
- {difficulty} difficulty level
- Unique experimental setup or measurement approach
- Clear, concise lab question (1-2 sentences)"""
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": self.system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                max_tokens=150,
                temperature=0.9,  # Even higher temperature
                top_p=0.8
            )
            
            question = response.choices[0].message.content.strip() if response.choices[0].message.content else ""
            return self._clean_question(question)
            
        except Exception as e:
            raise Exception(f"Retry generation failed: {str(e)}")
    
    def _clean_question(self, question):
        """Clean and format the generated question"""
        # Remove any numbering or prefixes
        question = question.strip()
        
        # Remove common prefixes
        prefixes_to_remove = [
            "Question:", "Q:", "Lab Question:", "Experiment:",
            "Student Question:", "Lab Experiment:", "Question #"
        ]
        
        for prefix in prefixes_to_remove:
            if question.startswith(prefix):
                question = question[len(prefix):].strip()
        
        # Ensure question ends with appropriate punctuation
        if not question.endswith(('?', '.', '!')):
            if '?' in question or question.lower().startswith(('how', 'what', 'why', 'when', 'where', 'which')):
                question += '?'
            else:
                question += '.'
        
        return question
    
    def _validate_question(self, question, existing_questions):
        """Validate that the question is unique enough"""
        if not question or len(question.strip()) < 10:
            return False
        
        # Check for similarity with existing questions
        question_lower = question.lower()
        for existing in existing_questions:
            existing_lower = existing.lower()
            
            # Simple similarity check - if more than 60% of words are the same, it's too similar
            question_words = set(question_lower.split())
            existing_words = set(existing_lower.split())
            
            if len(question_words) > 0:
                similarity = len(question_words.intersection(existing_words)) / len(question_words.union(existing_words))
                if similarity > 0.6:
                    return False
        
        return True
    
    def _create_fallback_question(self, topic, difficulty, student_num):
        """Create a fallback question if API fails"""
        fallback_templates = {
            "Easy": [
                f"Observe and record the basic properties of {topic} in this experiment.",
                f"Measure the fundamental characteristics of {topic} and document your findings.",
                f"Conduct a simple investigation of {topic} and note your observations."
            ],
            "Medium": [
                f"Design an experiment to investigate the relationship between variables in {topic}.",
                f"Analyze the factors that affect {topic} and propose a testing method.",
                f"Investigate how changing conditions impacts {topic} through systematic measurement."
            ],
            "Hard": [
                f"Develop a comprehensive experimental protocol to test advanced principles of {topic}.",
                f"Design and execute a multi-variable analysis of {topic} with statistical validation.",
                f"Create an experimental framework to investigate complex interactions in {topic}."
            ]
        }
        
        templates = fallback_templates.get(difficulty, fallback_templates["Medium"])
        template_index = (student_num - 1) % len(templates)
        
        return templates[template_index]
