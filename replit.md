# Lab Question Generator

## Overview

This is a Python application that automatically generates unique but equivalent lab experiment questions for students using OpenAI's GPT-3.5 Turbo API and Gradio for the web interface. The system ensures each student receives a distinct question while maintaining consistent difficulty and learning objectives across all generated questions.

The application addresses the common educational challenge of creating fair assessments where students get different questions that test the same concepts. Teachers can input an experiment topic and specify the number of students, and the system will generate appropriately varied questions for each student.

## User Preferences

Preferred communication style: Simple, everyday language.
Design preferences: Professional, minimalist design with simple colors and clear text visibility in all forms and fields.
Personal branding: Include "Made with love by Jaskaranjeet Singh" signature.

## System Architecture

### Frontend Architecture
- **Gradio Blocks Interface**: Clean, responsive web UI organized into logical sections for input parameters, question display, and export functionality
- **Custom CSS Styling**: Professional theming with consistent color scheme, typography, and mobile-responsive design
- **Interactive Components**: Form inputs for topic/student count/difficulty, dynamic dropdowns for student selection, and export buttons

### Backend Architecture
- **Modular Component Design**: Separation of concerns across four main modules:
  - `QuestionGenerator`: Handles OpenAI API integration and question generation logic
  - `DataManager`: Manages in-memory storage and retrieval of generated questions
  - `ExportUtils`: Handles data export functionality to CSV format
  - `app.py`: Main application orchestrator and Gradio interface definitions

### Data Management
- **In-Memory Storage**: Questions stored temporarily in Python objects during session
- **Structured Data Format**: Questions stored as dictionaries with student_id, question text, topic, difficulty, and timestamps
- **Session-Based Persistence**: Data cleared between generations, no permanent storage

### AI Integration
- **OpenAI GPT-3.5 Turbo**: Chat completion API for generating contextually appropriate lab questions
- **Systematic Prompting**: Engineered system prompt ensures consistent difficulty while promoting question diversity
- **Batch Processing**: Sequential generation with context awareness to avoid duplicates
- **Fallback Mechanisms**: Error handling with backup question generation if API calls fail

### Question Generation Strategy
- **Uniqueness Enforcement**: Each question checked against previously generated ones to ensure diversity
- **Difficulty Consistency**: System prompt designed to maintain equal complexity across all questions
- **Context Preservation**: Questions maintain the same learning objectives while varying in approach and wording
- **Reproducibility**: Optional seed parameter for deterministic generation when needed

## External Dependencies

### AI Services
- **OpenAI API**: GPT-3.5 Turbo model for natural language generation of lab experiment questions
- **API Key Management**: Environment variable-based authentication (OPENAI_API_KEY)

### Python Libraries
- **Gradio**: Web interface framework for creating the interactive application UI
- **OpenAI Python Client**: Official SDK for OpenAI API integration
- **Built-in Libraries**: 
  - `csv` and `io` for data export functionality
  - `json` for data serialization
  - `datetime` for timestamp management
  - `random` for seed-based reproducibility
  - `os` for environment variable access

### Runtime Environment
- **Python 3.x**: Core runtime environment
- **Web Browser**: Client-side interface through Gradio's web server
- **Internet Connection**: Required for OpenAI API calls