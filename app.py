import gradio as gr
import os
from question_generator import QuestionGenerator
from data_manager import DataManager
from export_utils import ExportUtils

# Initialize components
generator = QuestionGenerator()
data_manager = DataManager()
export_utils = ExportUtils()

def generate_questions(topic, num_students, difficulty, seed=None):
    """Generate questions for all students"""
    if not topic.strip():
        return "Please enter a valid experiment topic.", "", ""
    
    if num_students < 1 or num_students > 50:
        return "Number of students must be between 1 and 50.", "", ""
    
    try:
        # Clear previous data
        data_manager.clear_questions()
        
        # Generate questions for each student
        questions = generator.generate_batch_questions(
            topic=topic,
            num_students=num_students,
            difficulty=difficulty,
            seed=seed
        )
        
        # Store in data manager
        data_manager.store_questions(questions)
        
        # Format output for display
        output_text = format_questions_display(questions)
        
        # Create dropdown options for regeneration
        student_options = [f"Student {i+1}" for i in range(len(questions))]
        
        return output_text, gr.Dropdown(choices=student_options, value=student_options[0] if student_options else None), ""
        
    except Exception as e:
        error_msg = f"Error generating questions: {str(e)}"
        return error_msg, gr.Dropdown(choices=[], value=None), ""

def regenerate_single_question(topic, difficulty, student_selection, seed=None):
    """Regenerate question for a specific student"""
    if not student_selection:
        return "Please select a student to regenerate question for.", ""
    
    if not topic.strip():
        return "Please enter a valid experiment topic.", ""
    
    try:
        # Extract student number
        student_num = int(student_selection.split()[-1]) - 1
        
        # Get existing questions
        existing_questions = data_manager.get_all_questions()
        if not existing_questions or student_num >= len(existing_questions):
            return "No questions found. Please generate questions first.", ""
        
        # Generate new question for this student
        new_question = generator.generate_single_question(
            topic=topic,
            difficulty=difficulty,
            existing_questions=[q['question'] for q in existing_questions],
            seed=seed
        )
        
        # Update the question
        data_manager.update_question(student_num, new_question)
        
        # Get updated questions and format display
        updated_questions = data_manager.get_all_questions()
        output_text = format_questions_display(updated_questions)
        
        return output_text, f"Successfully regenerated question for {student_selection}."
        
    except Exception as e:
        error_msg = f"Error regenerating question: {str(e)}"
        return "", error_msg

def export_csv():
    """Export questions to CSV format"""
    try:
        questions = data_manager.get_all_questions()
        if not questions:
            return None, "No questions to export. Please generate questions first."
        
        csv_content = export_utils.export_to_csv(questions)
        return csv_content, "Questions exported to CSV successfully!"
        
    except Exception as e:
        return None, f"Error exporting to CSV: {str(e)}"

def export_txt():
    """Export questions to TXT format"""
    try:
        questions = data_manager.get_all_questions()
        if not questions:
            return None, "No questions to export. Please generate questions first."
        
        txt_content = export_utils.export_to_txt(questions)
        return txt_content, "Questions exported to TXT successfully!"
        
    except Exception as e:
        return None, f"Error exporting to TXT: {str(e)}"

def format_questions_display(questions):
    """Format questions for display in the interface"""
    if not questions:
        return "No questions generated yet."
    
    formatted = []
    for i, q in enumerate(questions, 1):
        formatted.append(f"**Student {i}:** {q['question']}")
    
    return "\n\n".join(formatted)

def generate_answer_key(topic, questions_markdown, difficulty):
    """Generate answer key for the questions"""
    # Get actual questions from data manager
    questions = data_manager.get_all_questions()
    if not questions:
        return "Please generate questions first before creating an answer key.", "No questions available"
    
    if not topic.strip():
        return "Please enter a valid experiment topic.", "Invalid topic"
    
    try:
        answer_key = generator.generate_answer_key(topic, questions, difficulty)
        return answer_key, "Answer key generated successfully!"
    except Exception as e:
        return f"Error generating answer key: {str(e)}", "Error occurred"

def generate_marking_scheme(topic, questions_markdown, difficulty, total_marks=100):
    """Generate marking scheme for the questions"""
    # Get actual questions from data manager
    questions = data_manager.get_all_questions()
    if not questions:
        return "Please generate questions first before creating a marking scheme.", "No questions available"
    
    if not topic.strip():
        return "Please enter a valid experiment topic.", "Invalid topic"
    
    if total_marks < 10:
        return "Total marks must be at least 10.", "Invalid marks"
    
    try:
        marking_scheme = generator.generate_marking_scheme(topic, questions, difficulty, int(total_marks))
        return marking_scheme, "Marking scheme generated successfully!"
    except Exception as e:
        return f"Error generating marking scheme: {str(e)}", "Error occurred"

# Custom CSS for attractive styling
css = """
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700&display=swap');

.gradio-container {
    max-width: 1400px !important;
    margin: auto !important;
    font-family: 'Poppins', sans-serif !important;
    background: #f8f9fa !important;
    min-height: 100vh !important;
    padding: 20px !important;
}

.main-content {
    background: #ffffff !important;
    border-radius: 12px !important;
    box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1) !important;
    padding: 30px !important;
    margin: 20px 0 !important;
    border: 1px solid #e9ecef !important;
}

.input-section {
    background: #ffffff !important;
    padding: 25px !important;
    border-radius: 8px !important;
    margin-bottom: 25px !important;
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1) !important;
    border: 2px solid #e9ecef !important;
}

.results-section {
    background: #ffffff !important;
    padding: 25px !important;
    border-radius: 8px !important;
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1) !important;
    border: 2px solid #e9ecef !important;
    color: #2c3e50 !important;
}

.export-section {
    background: #f8f9fa !important;
    padding: 20px !important;
    border-radius: 8px !important;
    margin-top: 25px !important;
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1) !important;
    border: 2px solid #e9ecef !important;
}

.regenerate-section {
    background: #f8f9fa !important;
    padding: 20px !important;
    border-radius: 8px !important;
    margin-top: 20px !important;
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1) !important;
    border: 2px solid #e9ecef !important;
}

.title {
    text-align: center !important;
    color: #2c3e50 !important;
    margin-bottom: 40px !important;
    font-size: 2.5em !important;
    font-weight: 600 !important;
}

.section-title {
    color: #2c3e50 !important;
    font-weight: 600 !important;
    margin-bottom: 20px !important;
    font-size: 1.3em !important;
    border-left: 4px solid #007bff !important;
    padding-left: 15px !important;
}

.input-section label, .additional-features label {
    color: #2c3e50 !important;
    font-weight: 500 !important;
    margin-bottom: 8px !important;
    display: block !important;
}

.love-signature {
    text-align: center !important;
    margin-top: 30px !important;
    padding: 20px !important;
    background: #f8f9fa !important;
    border-radius: 8px !important;
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1) !important;
    border: 2px solid #e9ecef !important;
}

.love-text {
    color: #2c3e50 !important;
    font-size: 1.1em !important;
    font-weight: 500 !important;
    margin: 0 !important;
    text-shadow: 1px 1px 2px rgba(0,0,0,0.1) !important;
}

.heart {
    color: #e74c3c !important;
    font-size: 1.2em !important;
    animation: heartbeat 1.5s ease-in-out infinite !important;
}

@keyframes heartbeat {
    0% { transform: scale(1); }
    50% { transform: scale(1.1); }
    100% { transform: scale(1); }
}

/* Button Enhancements */
button {
    border-radius: 12px !important;
    font-weight: 600 !important;
    transition: all 0.3s ease !important;
    box-shadow: 0 5px 15px rgba(0,0,0,0.2) !important;
    border: none !important;
    text-transform: uppercase !important;
    letter-spacing: 1px !important;
}

button:hover {
    transform: translateY(-3px) !important;
    box-shadow: 0 8px 25px rgba(0,0,0,0.3) !important;
}

.btn-primary {
    background: #007bff !important;
    color: white !important;
    padding: 15px 30px !important;
    font-size: 1.1em !important;
    border: none !important;
}

.btn-primary:hover {
    background: #0056b3 !important;
}

.btn-secondary {
    background: #6c757d !important;
    color: white !important;
    padding: 12px 25px !important;
    border: none !important;
}

.btn-secondary:hover {
    background: #5a6268 !important;
}

/* Input Field Enhancements */
input, textarea, select {
    border-radius: 10px !important;
    border: 2px solid rgba(255,255,255,0.3) !important;
    background: rgba(255,255,255,0.9) !important;
    padding: 15px !important;
    font-size: 14px !important;
    transition: all 0.3s ease !important;
    backdrop-filter: blur(5px) !important;
}

input:focus, textarea:focus, select:focus {
    border-color: rgba(255,255,255,0.8) !important;
    box-shadow: 0 0 20px rgba(255,255,255,0.5) !important;
    outline: none !important;
    background: rgba(255,255,255,1) !important;
}

/* Mobile Responsiveness */
@media (max-width: 768px) {
    .gradio-container {
        padding: 10px !important;
    }
    
    .title {
        font-size: 2.2em !important;
    }
    
    .main-content {
        padding: 20px !important;
        margin: 10px 0 !important;
    }
    
    .input-section, .results-section, .export-section, .regenerate-section {
        padding: 20px !important;
        margin-bottom: 20px !important;
    }
}

/* Floating Animation */
.floating {
    animation: floating 3s ease-in-out infinite !important;
}

@keyframes floating {
    0% { transform: translateY(0px); }
    50% { transform: translateY(-10px); }
    100% { transform: translateY(0px); }
}

/* Glow Effect */
.glow {
    box-shadow: 0 0 20px rgba(102, 126, 234, 0.5) !important;
}

/* Additional Features Section */
.additional-features {
    background: #ffffff !important;
    padding: 25px !important;
    border-radius: 8px !important;
    margin-top: 25px !important;
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1) !important;
    border: 2px solid #e9ecef !important;
}

.additional-features .section-title {
    color: #2c3e50 !important;
    text-align: center !important;
    margin-bottom: 25px !important;
    font-size: 1.4em !important;
}

.answer-key-section, .marking-scheme-section {
    background: rgba(255, 255, 255, 0.95) !important;
    padding: 20px !important;
    border-radius: 10px !important;
    margin-top: 15px !important;
    min-height: 300px !important;
    color: #2c3e50 !important;
}

/* Tab styling */
.tab-nav button {
    background: rgba(255, 255, 255, 0.2) !important;
    color: white !important;
    border: 2px solid rgba(255, 255, 255, 0.3) !important;
    border-radius: 8px !important;
    margin-right: 10px !important;
    padding: 10px 20px !important;
    font-weight: 600 !important;
}

.tab-nav button.selected {
    background: rgba(255, 255, 255, 0.9) !important;
    color: #2c3e50 !important;
    border-color: rgba(255, 255, 255, 0.8) !important;
}

/* Improved form field visibility */
input, textarea, select {
    background: #ffffff !important;
    color: #2c3e50 !important;
    font-weight: 400 !important;
    border: 2px solid #ced4da !important;
    border-radius: 6px !important;
    padding: 12px !important;
    font-size: 14px !important;
}

input:focus, textarea:focus, select:focus {
    border-color: #007bff !important;
    box-shadow: 0 0 0 3px rgba(0, 123, 255, 0.1) !important;
    outline: none !important;
}

input::placeholder, textarea::placeholder {
    color: #6c757d !important;
    opacity: 1 !important;
}
"""

# Create Gradio interface
with gr.Blocks(css=css, title="Lab Question Generator - AI-Powered Education Tool") as app:
    with gr.Group(elem_classes=["main-content", "floating"]):
        gr.HTML("""
        <div class='title'>
            Lab Experiment Question Generator
        </div>
        """)
        gr.HTML("""
        <p style='text-align: center; color: #6c757d; font-size: 1.1em; margin-bottom: 30px; font-weight: 400;'>
            Generate unique but equivalent lab experiment questions for each student using AI
        </p>
        """)
        
        with gr.Row():
            with gr.Column(scale=1):
                with gr.Group(elem_classes=["input-section"]):
                    gr.HTML("<h3 class='section-title'>Input Parameters</h3>")
                    topic_input = gr.Textbox(
                        label="Experiment Topic",
                        placeholder="e.g., Pendulum Motion, Chemical Reactions, Optics, Electromagnetics...",
                        lines=2
                    )
                    
                    with gr.Row():
                        num_students_input = gr.Number(
                            label="Number of Students",
                            value=5,
                            minimum=1,
                            maximum=50,
                            precision=0
                        )
                        difficulty_input = gr.Dropdown(
                            label="Difficulty Level",
                            choices=["Easy", "Medium", "Hard"],
                            value="Medium"
                        )
                    
                    seed_input = gr.Number(
                        label="Seed (optional, for reproducibility)",
                        value=None,
                        precision=0
                    )
                    
                    generate_btn = gr.Button("Generate Questions", variant="primary", size="lg", elem_classes=["btn-primary"])
            
            with gr.Column(scale=2):
                with gr.Group(elem_classes=["results-section"]):
                    gr.HTML("<h3 class='section-title'>Generated Questions</h3>")
                    questions_output = gr.Markdown(
                        value="Click 'Generate Questions' to create unique lab questions for your students.",
                        elem_classes=["results-section"]
                    )
        
        # Answer Key and Marking Scheme Section
        with gr.Group(elem_classes=["additional-features"]):
            gr.HTML("<h3 class='section-title'>Professional Assessment Tools</h3>")
            
            with gr.Row():
                with gr.Column():
                    total_marks_input = gr.Number(
                        label="Total Marks",
                        value=100,
                        minimum=10,
                        maximum=500,
                        precision=0
                    )
                    
                with gr.Column():
                    with gr.Row():
                        answer_key_btn = gr.Button("Generate Answer Key", variant="secondary", elem_classes=["btn-secondary"])
                        marking_scheme_btn = gr.Button("Generate Marking Scheme", variant="secondary", elem_classes=["btn-secondary"])
            
            with gr.Tabs():
                with gr.TabItem("Answer Key"):
                    answer_key_output = gr.Markdown(
                        value="Generate questions first, then click 'Generate Answer Key' to create detailed solutions and teaching notes.",
                        elem_classes=["answer-key-section"]
                    )
                
                with gr.TabItem("Marking Scheme"):
                    marking_scheme_output = gr.Markdown(
                        value="Generate questions first, then click 'Generate Marking Scheme' to create a comprehensive grading rubric.",
                        elem_classes=["marking-scheme-section"]
                    )
            
            assessment_status = gr.Textbox(
                label="Assessment Tools Status",
                interactive=False,
                visible=False
            )
    
        # Regeneration section
        with gr.Group(elem_classes=["regenerate-section"]):
            gr.HTML("<h3 class='section-title'>Regenerate Individual Question</h3>")
            with gr.Row():
                student_dropdown = gr.Dropdown(
                    label="Select Student",
                    choices=[],
                    value=None
                )
                regenerate_btn = gr.Button("Regenerate Question", variant="secondary", elem_classes=["btn-secondary"])
            
            regenerate_status = gr.Textbox(
                label="Regeneration Status",
                interactive=False,
                visible=False
            )
        
        # Export section
        with gr.Group(elem_classes=["export-section"]):
            gr.HTML("<h3 class='section-title'>Export Options</h3>")
            with gr.Row():
                export_csv_btn = gr.Button("Export as CSV", variant="secondary", elem_classes=["btn-secondary"])
                export_txt_btn = gr.Button("Export as TXT", variant="secondary", elem_classes=["btn-secondary"])
            
            with gr.Row():
                csv_download = gr.File(label="CSV Download", visible=False)
                txt_download = gr.File(label="TXT Download", visible=False)
            
            export_status = gr.Textbox(
                label="Export Status",
                interactive=False,
                visible=False
            )
        
        # Love signature
        with gr.Group(elem_classes=["love-signature"]):
            gr.HTML("""
            <div class='love-text'>
                Made with <span class='heart'>❤️</span> by <strong>Jaskaranjeet Singh</strong>
                <br>
                <small style='opacity: 0.8;'>Empowering education through AI innovation</small>
            </div>
            """)
    
    # Event handlers
    generate_btn.click(
        fn=generate_questions,
        inputs=[topic_input, num_students_input, difficulty_input, seed_input],
        outputs=[questions_output, student_dropdown, regenerate_status]
    )
    
    regenerate_btn.click(
        fn=regenerate_single_question,
        inputs=[topic_input, difficulty_input, student_dropdown, seed_input],
        outputs=[questions_output, regenerate_status]
    ).then(
        lambda: gr.update(visible=True),
        outputs=[regenerate_status]
    )
    
    export_csv_btn.click(
        fn=export_csv,
        outputs=[csv_download, export_status]
    ).then(
        lambda x, y: (gr.update(visible=True if x else False), gr.update(visible=True)),
        inputs=[csv_download, export_status],
        outputs=[csv_download, export_status]
    )
    
    export_txt_btn.click(
        fn=export_txt,
        outputs=[txt_download, export_status]
    ).then(
        lambda x, y: (gr.update(visible=True if x else False), gr.update(visible=True)),
        inputs=[txt_download, export_status],
        outputs=[txt_download, export_status]
    )
    
    # Answer key and marking scheme event handlers
    answer_key_btn.click(
        fn=generate_answer_key,
        inputs=[topic_input, questions_output, difficulty_input],
        outputs=[answer_key_output, assessment_status]
    ).then(
        lambda: gr.update(visible=True),
        outputs=[assessment_status]
    )
    
    marking_scheme_btn.click(
        fn=generate_marking_scheme,
        inputs=[topic_input, questions_output, difficulty_input, total_marks_input],
        outputs=[marking_scheme_output, assessment_status]
    ).then(
        lambda: gr.update(visible=True),
        outputs=[assessment_status]
    )

if __name__ == "__main__":
    app.launch(
        server_name="0.0.0.0",
        server_port=5000,
        share=False,
        show_error=True
    )
