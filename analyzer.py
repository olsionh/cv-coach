import os
from langchain_community.document_loaders import PyPDFLoader
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage
import tempfile

def get_llm():
    return ChatOpenAI(model="gpt-4o", temperature=0)

def extract_cv_text(pdf_bytes: bytes) -> str:
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
        tmp.write(pdf_bytes)
        tmp_path = tmp.name
    loader = PyPDFLoader(tmp_path)
    pages = loader.load()
    return "\n".join(page.page_content for page in pages)

def analyze_gap(cv_text: str, job_posting: str) -> str:
    prompt = f"""
You are an expert career coach and recruiter.

Analyze this CV against the job posting and provide:

1. MATCH SCORE: Give a percentage (0-100%) of how well the CV matches the job
2. MATCHING SKILLS: List skills and experience the candidate has that match the job
3. MISSING SKILLS: List skills and requirements the candidate lacks
4. CV IMPROVEMENTS: Give 5 specific, actionable suggestions to improve this CV for this job
5. VERDICT: One paragraph summary of the candidate's chances and what to focus on

CV:
{cv_text}

JOB POSTING:
{job_posting}
"""
    response = get_llm().invoke([HumanMessage(content=prompt)])
    return response.content

def generate_questions(cv_text: str, job_posting: str) -> list:
    prompt = f"""
You are an experienced technical interviewer.

Based on this CV and job posting, generate exactly 10 interview questions this company would most likely ask this specific candidate.

Mix of:
- Technical questions based on the job requirements
- Behavioral questions
- Questions about gaps or weaknesses in the CV
- Questions about specific experience mentioned in the CV

Return ONLY a numbered list of questions, nothing else.

CV:
{cv_text}

JOB POSTING:
{job_posting}
"""
    response = get_llm().invoke([HumanMessage(content=prompt)])
    questions = []
    for line in response.content.strip().split("\n"):
        line = line.strip()
        if line and line[0].isdigit():
            question = line.split(".", 1)[-1].strip()
            questions.append(question)
    return questions[:10]

def evaluate_answer(question: str, answer: str, job_posting: str) -> str:
    prompt = f"""
You are an experienced technical interviewer evaluating a candidate's answer.

Job context: {job_posting[:500]}

Question: {question}
Candidate's answer: {answer}

Provide:
1. SCORE: Rate the answer 1-10
2. WHAT WAS GOOD: What worked well in this answer
3. WHAT WAS MISSING: What should have been included
4. IMPROVED ANSWER: Show them a stronger version of their answer

Be direct and constructive.
"""
    response = get_llm().invoke([HumanMessage(content=prompt)])
    return response.content
