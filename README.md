# CV Analyzer + Interview Coach

An AI application that analyzes your CV against a job posting, identifies gaps, and then coaches you through a personalized mock interview.

Live Demo: https://huggingface.co/spaces/olsionh/cv-coach

## How It Works

1. Upload your CV as a PDF
2. Paste any job posting
3. The AI analyzes the gap between your profile and the job requirements
4. It generates 10 personalized interview questions based on your CV and the job
5. You answer each question and receive detailed feedback with a score and an improved answer

## Features

- CV gap analysis with match score, missing skills, and specific improvement suggestions
- Personalized interview questions tailored to your CV and the job posting
- Answer evaluation with score, feedback, and a stronger example answer
- Full session report downloadable as .txt
- Built with GPT-4o for high quality analysis

## Tech Stack

- LLM: OpenAI GPT-4o
- CV Parsing: LangChain PyPDFLoader
- UI: Streamlit
- Containerization: Docker
- Deployment: Hugging Face Spaces

## Why This Is Useful

Generic interview prep tools give the same questions to everyone. This app reads your actual CV and the actual job posting and generates questions a real interviewer at that company would ask that specific candidate. The feedback is also personalized to your answer, not generic advice.

## Run Locally

    git clone https://github.com/olsionh/cv-coach.git
    cd cv-coach
    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
    streamlit run app.py

## Limitations

- Requires OpenAI API key
- Analysis quality depends on how detailed the job posting is
- Works best with structured CVs in PDF format

## Future Improvements

- Add voice interview mode
- Support multiple CV formats (docx, txt)
- Add industry specific question banks
- Track progress across multiple interview sessions
- Add LinkedIn job posting URL parser instead of manual paste
