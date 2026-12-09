# AI Mock Interview Coach

AI Mock Interview Coach is an AI-powered web application built using Streamlit. It helps users practice technical interviews through personalized questions generated from their resumes, coding challenges, and AI-based feedback.

## Features

- **User Authentication:** Sign up, login, logout, and password recovery using Supabase Authentication.
- **Resume Analysis:** Upload a PDF resume and extract relevant skills.
- **Personalized Interview Questions:** Generate interview questions based on resume content and selected interview settings using Groq and LangChain.
- **Coding Practice:** Practice coding questions using a curated LeetCode problem dataset.
- **Code Execution:** Run Python code for coding challenges.
- **AI-Based Feedback:** Receive feedback on technical knowledge, communication, problem-solving, and confidence.
- **Interview History:** Store interview records and related questions in Supabase PostgreSQL.
- **Token Usage Tracking:** Track LLM token usage during interview generation and feedback.

## Technology Stack

| Category | Technologies |
|---|---|
| Frontend | Streamlit |
| Programming Language | Python |
| LLM | Groq |
| LLM Framework | LangChain |
| Authentication | Supabase Auth |
| Database | Supabase PostgreSQL |
| Data Processing | Pandas, NumPy |
| PDF Processing | PyPDF |
| Speech Input | SpeechRecognition, Streamlit Mic Recorder |
| Configuration | Python dotenv |

## Project Structure

```text
AI-Mock-Interview-Coach/
│
├── app.py
├── auth_service.py
├── supabase_client.py
├── postgres_database.py
├── database.py
├── config.py
├── question_generator.py
├── feedback_generator.py
├── overall_feedback.py
├── interview_agent.py
│
├── data/
│   ├── leetcode_test_questions.json
│   └── merged_problems.json
│
├── utils/
│   ├── code_runner.py
│   ├── interview_question_builder.py
│   ├── interview_question_selector.py
│   ├── leetcode.py
│   ├── leetcode_runner.py
│   ├── resume_parser.py
│   ├── skill_extractor.py
│   └── speech_to_text.py
│
├── requirements.txt
├── README.md
└── .gitignore
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/huskyduskycode/AI-Mock-Interview-Coach.git
cd AI-Mock-Interview-Coach
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root directory and add:

```env
GROQ_API_KEY=your_groq_api_key
SUPABASE_URL=your_supabase_project_url
SUPABASE_KEY=your_supabase_api_key
DATABASE_URL=your_postgresql_connection_string
```

Replace the placeholder values with your own credentials.

**Never commit or share your `.env` file.**

### 5. Run the application

```bash
streamlit run app.py
```

Open the local application at:

```text
http://localhost:8501
```

## Database and Security

- Supabase Authentication manages user login and sessions.
- PostgreSQL stores user profiles, interview records, and questions.
- Row Level Security (RLS) policies help isolate user data.
- Database credentials and API keys are configured through environment variables.

## Future Improvements

- Public cloud deployment.
- Enhanced interview analytics and progress tracking.
- Additional interview categories and coding challenges.
- Improved performance and error monitoring.

## Author

Developed as an AI-powered interview preparation project using Python, Streamlit, Groq, LangChain, and Supabase.
