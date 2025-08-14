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

# Custom CSS for styling
css = """
.gradio-container {
    max-width: 1200px !important;
    margin: auto !important;
}

.input-section {
    background: #f8f9fa;
    padding: 20px;
    border-radius: 10px;
    margin-bottom: 20px;
}

.results-section {
    background: #ffffff;
    padding: 20px;
    border-radius: 10px;
    border: 1px solid #e9ecef;
}

.export-section {
    background: #e8f5e8;
    padding: 15px;
    border-radius: 10px;
    margin-top: 20px;
}

.regenerate-section {
    background: #fff3cd;
    padding: 15px;
    border-radius: 10px;
    margin-top: 15px;
}

.title {
    text-align: center;
    color: #2c3e50;
    margin-bottom: 30px;
}

.section-title {
    color: #34495e;
    font-weight: bold;
    margin-bottom: 15px;
}
"""

# Create Gradio interface
with gr.Blocks(css=css, title="Lab Question Generator") as app:
    gr.HTML("<h1 class='title'>🧪 Lab Experiment Question Generator</h1>")
    gr.HTML("<p style='text-align: center; color: #7f8c8d;'>Generate unique but equivalent lab experiment questions for each student using AI</p>")
    
    with gr.Row():
        with gr.Column(scale=1):
            gr.HTML("<h3 class='section-title'>📝 Input Parameters</h3>")
            with gr.Group(elem_classes=["input-section"]):
                topic_input = gr.Textbox(
                    label="Experiment Topic",
                    placeholder="e.g., Pendulum Motion, Chemical Reactions, Optics...",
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
                
                generate_btn = gr.Button("🚀 Generate Questions", variant="primary", size="lg")
        
        with gr.Column(scale=2):
            gr.HTML("<h3 class='section-title'>📋 Generated Questions</h3>")
            with gr.Group(elem_classes=["results-section"]):
                questions_output = gr.Markdown(
                    value="Click 'Generate Questions' to create unique lab questions for your students.",
                    elem_classes=["results-section"]
                )
    
    # Regeneration section
    with gr.Group(elem_classes=["regenerate-section"]):
        gr.HTML("<h3 class='section-title'>🔄 Regenerate Individual Question</h3>")
        with gr.Row():
            student_dropdown = gr.Dropdown(
                label="Select Student",
                choices=[],
                value=None
            )
            regenerate_btn = gr.Button("🔄 Regenerate", variant="secondary")
        
        regenerate_status = gr.Textbox(
            label="Regeneration Status",
            interactive=False,
            visible=False
        )
    
    # Export section
    with gr.Group(elem_classes=["export-section"]):
        gr.HTML("<h3 class='section-title'>💾 Export Options</h3>")
        with gr.Row():
            export_csv_btn = gr.Button("📊 Export as CSV", variant="secondary")
            export_txt_btn = gr.Button("📄 Export as TXT", variant="secondary")
        
        with gr.Row():
            csv_download = gr.File(label="CSV Download", visible=False)
            txt_download = gr.File(label="TXT Download", visible=False)
        
        export_status = gr.Textbox(
            label="Export Status",
            interactive=False,
            visible=False
        )
    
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

if __name__ == "__main__":
    app.launch(
        server_name="0.0.0.0",
        server_port=5000,
        share=False,
        show_error=True
    )
