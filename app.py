import streamlit as st
import os
from analyzer import extract_cv_text, analyze_gap, generate_questions, evaluate_answer

st.set_page_config(page_title="CV Analyzer + Interview Coach", page_icon="🎯")
st.title("🎯 CV Analyzer + Interview Coach")

# Session state
if "cv_text" not in st.session_state:
    st.session_state.cv_text = None
if "job_posting" not in st.session_state:
    st.session_state.job_posting = None
if "questions" not in st.session_state:
    st.session_state.questions = []
if "current_question" not in st.session_state:
    st.session_state.current_question = 0
if "answers" not in st.session_state:
    st.session_state.answers = {}
if "mode" not in st.session_state:
    st.session_state.mode = "setup"

# Sidebar
with st.sidebar:
    st.header("Setup")
    openai_key = st.text_input("OpenAI API Key", type="password")
    if openai_key:
        os.environ["OPENAI_API_KEY"] = openai_key

    st.divider()
    st.header("Navigation")
    if st.button("Start Over"):
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        st.rerun()

# --- Mode: Setup ---
if st.session_state.mode == "setup":
    st.subheader("Step 1 — Upload your CV")
    uploaded_cv = st.file_uploader("Upload your CV as PDF", type="pdf")

    st.subheader("Step 2 — Paste the Job Posting")
    job_posting = st.text_area("Paste the full job posting here", height=300)

    if st.button("Analyze", type="primary"):
        if not openai_key:
            st.warning("Please enter your OpenAI API key in the sidebar.")
        elif not uploaded_cv:
            st.warning("Please upload your CV.")
        elif not job_posting:
            st.warning("Please paste a job posting.")
        else:
            with st.spinner("Reading your CV..."):
                cv_text = extract_cv_text(uploaded_cv.getvalue())
                st.session_state.cv_text = cv_text
                st.session_state.job_posting = job_posting

            with st.spinner("Analyzing gap between your CV and the job..."):
                analysis = analyze_gap(cv_text, job_posting)
                st.session_state.analysis = analysis

            with st.spinner("Generating interview questions..."):
                questions = generate_questions(cv_text, job_posting)
                st.session_state.questions = questions

            st.session_state.mode = "analysis"
            st.rerun()

# --- Mode: Analysis ---
elif st.session_state.mode == "analysis":
    st.subheader("Gap Analysis")
    st.markdown(st.session_state.analysis)

    st.divider()
    st.download_button(
        label="Download Analysis",
        data=st.session_state.analysis,
        file_name="cv_analysis.txt",
        mime="text/plain"
    )

    st.divider()
    if st.button("Start Interview Practice", type="primary"):
        st.session_state.mode = "interview"
        st.session_state.current_question = 0
        st.rerun()

# --- Mode: Interview ---
elif st.session_state.mode == "interview":
    questions = st.session_state.questions
    current = st.session_state.current_question
    total = len(questions)

    st.progress((current) / total)
    st.caption(f"Question {current + 1} of {total}")

    if current < total:
        question = questions[current]
        st.subheader(f"Q{current + 1}: {question}")

        answer = st.text_area("Your answer", height=200, key=f"answer_{current}")

        if st.button("Submit Answer", type="primary"):
            if not answer.strip():
                st.warning("Please write an answer before submitting.")
            else:
                with st.spinner("Evaluating your answer..."):
                    evaluation = evaluate_answer(
                        question,
                        answer,
                        st.session_state.job_posting
                    )
                st.session_state.answers[current] = {
                    "question": question,
                    "answer": answer,
                    "evaluation": evaluation
                }
                st.session_state.mode = "feedback"
                st.rerun()

# --- Mode: Feedback ---
elif st.session_state.mode == "feedback":
    current = st.session_state.current_question
    data = st.session_state.answers[current]

    st.subheader(f"Feedback on Q{current + 1}")
    st.markdown(f"**Your answer:** {data['answer']}")
    st.divider()
    st.markdown(data["evaluation"])

    st.divider()
    total = len(st.session_state.questions)

    if current + 1 < total:
        if st.button("Next Question", type="primary"):
            st.session_state.current_question += 1
            st.session_state.mode = "interview"
            st.rerun()
    else:
        st.success("You completed all interview questions!")

        # Build full report
        full_report = "CV ANALYSIS\n\n"
        full_report += st.session_state.analysis
        full_report += "\n\nINTERVIEW PRACTICE\n\n"
        for i, data in st.session_state.answers.items():
            full_report += f"Q{i+1}: {data['question']}\n"
            full_report += f"Your answer: {data['answer']}\n"
            full_report += f"Feedback:\n{data['evaluation']}\n\n"

        st.download_button(
            label="Download Full Report",
            data=full_report,
            file_name="interview_report.txt",
            mime="text/plain"
        )

        if st.button("Start Over"):
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()
